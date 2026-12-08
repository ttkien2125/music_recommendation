"""Real API for the demo app — contract docs/app/API.md, same as scripts/app/mock_server.py.

Needs the repo's .venv and cache/app_model.pkl (build: .venv\\Scripts\\python -m scripts.app.recommender).
Standard library HTTP server, no extra dependency. Feedback is appended to md/results/online_feedback.jsonl.

From 08/12: the new catalogue (Deezer, recent music; scripts/app/new_catalog.py) shares the id space
(song_id >= n_items, artist_id >= n_artists for artists only in it), /api/recommend also returns the 5-song
"Bài mới" shelf, /api/preview/{song_id} gives a fresh 30 s Deezer preview, and every list shown is logged to
md/results/online_impressions.jsonl. Only song/artist names and Deezer ids are sent to Deezer.

Run (from the repo root):
    .venv\\Scripts\\python -m scripts.app.api_server            # http://localhost:8000
    .venv\\Scripts\\python -m scripts.app.api_server --port 8001
"""

import argparse
import json
import random
import time
import traceback
import urllib.parse
import urllib.request
import uuid
from collections import Counter
from http.server import BaseHTTPRequestHandler
from threading import BoundedSemaphore, Lock
from urllib.parse import parse_qs, urlparse

import numpy as np

from scripts.app.mock_server import ApiError, DualStackServer, blind, int_arg
from scripts.app.new_catalog import fold
from scripts.app.testers import Testers, check_survey, key as tester_key
from scripts.app.recommender import load
from scripts.bench.data import ROOT

SAMPLE_USERS_FILE = ROOT / "docs" / "app" / "mock" / "users.json"
FEEDBACK_LOG = ROOT / "md" / "results" / "online_feedback.jsonl"
LISTEN_LOG = ROOT / "md" / "results" / "online_listen.jsonl"      # play / progress / end events (tester, seconds)
IMPRESSION_LOG = ROOT / "md" / "results" / "online_impressions.jsonl"   # every list shown (main + shelf)
TESTER_LOG = ROOT / "md" / "results" / "online_testers.jsonl"   # self-chosen tester names, only to tell testers apart
PREVIEW_LOG = ROOT / "md" / "results" / "online_preview.jsonl"   # per song: preview / cover found or not
SURVEY_LOG = ROOT / "md" / "results" / "online_survey.jsonl"     # end-of-pilot questionnaire, one row per tester
SHELF_K = 5
PREVIEW_TTL = 600            # seconds a Deezer preview link is reused (links expire after about 15 min)
DEEZER = "https://api.deezer.com"
MODEL_VERSION = "v2"
MODES = ("accurate", "balanced", "explore")   # 10 + 0, 7 + 3, 2 + 8 (places for artists the user does not know)
# Pilot design "mix" (08/12, replaces the A/B of balanced vs explore): one list of 10 for every tester =
# 5 songs of the main model + 2 of artists the tester does not know (old catalogue) + 3 new-catalogue songs
# (all 3 from the shelf's "model" list, by taste: the popular list is the same for everyone, so it repeated and was
# off-taste), shuffled; each item is logged with its `slot`. A pilot list never repeats a song shown to the tester
# in an earlier round (shown_before).
MIX = {"main": 5, "discover": 2, "new": 3}
MIX_MAX_PER_ARTIST = 2         # at most 2 songs of one artist in a pilot list (the main model alone often gave 5)
MIX_NEW_POOL = 12              # taste candidates drawn for the 3 new places, before the per-artist cap
MIN_TRANSLATE_LISTENERS = 30   # a form artist only in the new catalogue maps to old artists with this many listeners
# 2000s K-pop in the old catalogue (checked by song titles, 08/12); K-pop artists only in the new catalogue map here
KPOP_OLD = ("Boa", "이효리", "Wonder Girls", "Se7En", "Super Junior")

REC = None
NC = None                    # new catalogue (scripts/app/new_catalog.NewCatalog)
SAMPLE_USERS = []
PREVIEW_CACHE = {}           # song_id -> (time, response)
TESTERS = None               # scripts.app.testers.Testers, loaded in main()
KPOP_CODES = []              # kpop_codes(), set in main()
LOCK = Lock()     # numpy/implicit calls are not re-entrant-safe enough to share one model across threads
LOG_LOCK = Lock()            # preview log: not under LOCK, so a preview never waits for a recommendation
DEEZER_SLOTS = BoundedSemaphore(4)


def user_info(user_id):
    u = REC.user_code[user_id]
    lo, hi = REC.user_start[u], REC.user_start[u + 1]
    items, artists = REC.ev_item[lo:hi], REC.ev_artist[lo:hi]
    top = np.bincount(artists, minlength=REC.n_artists).argsort()[::-1][:5]
    return {"user_id": user_id, "listening_events": int(hi - lo), "distinct_songs": int(len(np.unique(items))),
            "first_played_at": str(np.datetime_as_string(REC.ev_ts[lo], unit="s")),
            "last_played_at": str(np.datetime_as_string(REC.ev_ts[hi - 1], unit="s")),
            "top_artists": [str(REC.artist_name[a]) for a in top]}


def n_songs():
    return REC.n_items + (NC.n if NC is not None else 0)


def song_any(i):
    """Song object of either catalogue."""
    i = int(i)
    if i >= REC.n_items:
        return NC.song(i - REC.n_items)
    return {**REC.song(i), "catalog": "old"}


def check_song_ids(ids, name):
    if not isinstance(ids, list) or not all(isinstance(x, int) for x in ids):
        raise ApiError(400, "INVALID_INPUT", f"'{name}' phải là danh sách song_id (số nguyên)")
    bad = [x for x in ids if not 0 <= x < n_songs()]
    if bad:
        raise ApiError(400, "INVALID_INPUT", f"song_id không tồn tại: {bad[:3]}")


def shown_before(tester):
    """Song ids of every pilot list already shown to this tester (read from the impression log, so a restart of the
    API keeps it). Without this the songs rated but not picked with + come back next round and are rated twice."""
    if not isinstance(tester, str) or not IMPRESSION_LOG.exists():
        return []
    want, ids = tester_key(tester), set()
    with IMPRESSION_LOG.open(encoding="utf-8") as fh:
        for line in fh:
            if '"pilot": true' not in line:
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError:         # a line cut by a crash mid-write
                continue
            if isinstance(row.get("tester"), str) and tester_key(row["tester"]) == want:
                ids.update(it["song_id"] for part in ("main", "shelf") for it in row.get(part, []))
    return sorted(ids)


def split_ids(ids):
    """(old-catalogue song ids, new-catalogue local indices)."""
    old = [x for x in ids if x < REC.n_items]
    new = [x - REC.n_items for x in ids if x >= REC.n_items]
    return old, new


def new_song_old_artists(new_local):
    """Old-catalogue artist codes of new songs whose artist is in the old catalogue (group A)."""
    codes = NC.art_code[NC.item_artist[np.asarray(new_local, np.int64)]] if new_local else np.zeros(0, np.int64)
    return codes[codes >= 0].astype(np.int64)


def translatable():
    """Old artists a new-only artist may be translated to: scorable by the old model, enough listeners."""
    return REC.art_has & (REC.artist_listeners >= MIN_TRANSLATE_LISTENERS)


def kpop_codes():
    """Old-catalogue codes of the 2000s K-pop artists in KPOP_OLD that the old model can score, most listened first
    (exact names: "Bôa" is a British band, "Bigbang" a Norwegian one)."""
    want = set(KPOP_OLD)
    codes = [c for c, n in enumerate(REC.artist_name) if str(n) in want and REC.art_has[c]]
    n_songs_art = np.bincount(REC.item_artist, minlength=REC.n_artists)
    return sorted(codes, key=lambda c: (-int(REC.artist_listeners[c]), -int(n_songs_art[c])))


def translate_old(a):
    """Up to 3 old artists for new-only artist `a` (form pick or session song). K-pop artists go to the 2000s K-pop
    of the old catalogue: Deezer's genre "Asian Music" puts J-pop and K-pop together, and every old K-pop artist has
    fewer than MIN_TRANSLATE_LISTENERS listeners, so the genre fallback gave the same J-pop artists to everyone (08/12)."""
    if NC.art_region[a] == "kpop" and KPOP_CODES:
        return KPOP_CODES[:3]
    return NC.translate(a, 3, translatable(), REC.artist_listeners)


def session_translations(new_local):
    """{new-only artist index: up to 3 old artist codes} for the session's new songs whose artist is not in the old
    catalogue. Without it a "+" on such a song changes only the 3 new-catalogue places: the 7 old-catalogue songs
    would stay the same round after round. Same translation as a picked artist of the form (3 old artists each, Q9),
    so a new-only song weighs 3 entries of the session artist profile, as a picked new-only artist weighs 3 seed
    artists. Only the old model gets them (the new-catalogue shelf reads the real artist), and only for form users
    with no old-catalogue artist among their picks (recommend())."""
    out = {}
    for j in new_local:
        a = int(NC.item_artist[j])
        if NC.art_code[a] < 0 and a not in out:
            out[a] = translate_old(a)
    return out


def recommend(body):
    mode = body.get("mode", "accurate")
    k = body.get("k", 10)
    session = body.get("session", [])
    pilot = mode == "pilot"                     # pilot: the tester's design, kept on the server (scripts/app/testers.py)
    if pilot:
        TESTERS.arm(body.get("tester"))         # only checks the tester is registered (TESTER_NOT_FOUND)
        mode = "mix"                            # every tester gets 5 + 2 + 3, also those registered under the old A/B
    mix = pilot and mode == "mix"
    if mode not in MODES + ("explore_popular", "interleave") and not mix:
        raise ApiError(400, "INVALID_INPUT",
                       "'mode' phải là 'accurate', 'balanced', 'explore', 'interleave' hoặc 'pilot'")
    if not isinstance(k, int) or not 1 <= k <= 50:
        raise ApiError(400, "INVALID_INPUT", "'k' phải là số nguyên 1–50")
    check_song_ids(session, "session")          # any length: the model uses the last MAX_SESSION songs
    disliked = body.get("disliked", [])
    check_song_ids(disliked, "disliked")
    discover = None if pilot else body.get("discover")   # optional override of the places for new artists
    if discover is not None and (not isinstance(discover, int) or not 0 <= discover <= k):
        raise ApiError(400, "INVALID_INPUT", "'discover' phải là số nguyên 0–k")
    user_id, seeds = body.get("user_id"), body.get("seeds")
    if bool(user_id) == bool(seeds):
        raise ApiError(400, "INVALID_INPUT", "Gửi đúng một trong hai: 'user_id' hoặc 'seeds'")
    sess_old, sess_new = split_ids(session)
    dis_old, dis_new = split_ids(disliked)
    seen_old, seen_new = split_ids(shown_before(body.get("tester"))) if pilot else ([], [])
    seed_artists, translated, new_seed_arts, real_seed_art, s_new = (), {}, [], None, []
    extra = new_song_old_artists(sess_new)        # new songs of old artists count in the artist profile
    sess_tr, n_old_seed = {}, None
    if user_id:
        if user_id not in REC.user_code:
            raise ApiError(404, "USER_NOT_FOUND", f"Không có user '{user_id}'")
        # a + on a new song of an old artist starts the session too (session parameters B, not A)
        req, p = REC.user_request(user_id, sess_old, n_session=len(sess_old) + len(extra))
        source = "user"
    else:
        a_ids, s_ids = seeds.get("artist_ids", []), seeds.get("song_ids", [])
        n_art_all = REC.n_artists + (NC.n_art if NC is not None else 0)
        if not isinstance(a_ids, list) or not all(isinstance(a, int) and 0 <= a < n_art_all for a in a_ids):
            raise ApiError(400, "INVALID_INPUT", "'seeds.artist_ids' phải là danh sách artist_id hợp lệ")
        check_song_ids(s_ids, "seeds.song_ids")
        if not a_ids and not s_ids:
            raise ApiError(400, "INVALID_INPUT", "'seeds' cần ít nhất 1 nghệ sĩ hoặc 1 bài")
        s_old, s_new = split_ids(s_ids)
        a_old = [a for a in a_ids if a < REC.n_artists]
        a_old += [int(c) for c in new_song_old_artists(s_new) if c not in a_old]      # new song, old artist
        new_seed_arts = [NC.api_to_art[a] for a in a_ids if a >= REC.n_artists and a in NC.api_to_art]
        new_seed_arts += [int(NC.item_artist[j]) for j in s_new if NC.art_code[NC.item_artist[j]] < 0]
        real_seed_art = np.asarray(a_old + [int(REC.item_artist[x]) for x in s_old], np.int64)   # shelf profile
        n_old_seed = len(np.unique(real_seed_art))   # old-catalogue artists among the form's picks (logged)
        if n_old_seed == 0:
            # nothing picked is in the old catalogue: the 7 old songs already follow translated artists, so new songs
            # of new-only artists in the session steer them the same way. Not with >= 1 real old artist: the genre
            # translation (all K-pop -> the same J-pop artists) would override it (team's choice, 08/12)
            sess_tr = session_translations(sess_new)
        for k_art in new_seed_arts:              # Q9: artists only in the new catalogue -> similar old artists
            tr = translate_old(k_art)
            translated[NC.art_name[k_art]] = [str(REC.artist_name[c]) for c in tr]
            a_old += [c for c in tr if c not in a_old]
        if not a_old and not s_old:                # nothing usable: most listened artists of the old catalogue
            a_old = [int(a) for a in REC.artists_by_listeners[:3]]
            translated["(không có nghệ sĩ tương tự)"] = [str(REC.artist_name[c]) for c in a_old]
        # songs the old model hears of: a + on a new song starts the session too (session parameters B, not A)
        n_sess = len(sess_old) + len(extra) + sum(bool(sess_tr.get(int(NC.item_artist[j]))) for j in sess_new)
        req, p = REC.cold_request(a_old, s_old, sess_old, n_session=n_sess)
        seed_artists = tuple(a_old) + tuple(int(REC.item_artist[s]) for s in s_old)
        source = "cold_start"
    tr_codes = np.asarray([c for j in sess_new for c in sess_tr.get(int(NC.item_artist[j]), [])], np.int64)
    if len(extra) or len(tr_codes):
        req.session_artists = np.concatenate([req.session_artists, extra, tr_codes])
    req.exclude = np.unique(np.concatenate([req.exclude, np.asarray(dis_old + seen_old, np.int64)]))
    request_id = uuid.uuid4().hex[:12]
    if mode == "interleave":
        lists = {m: REC.recommend(req, p, k, m, seed_artists) for m in MODES}
        items = multileave(lists, k, random.Random(request_id))
    elif mix:
        # 5 + 2: the main model's best 5 and 2 songs of artists the tester does not know (as the balanced mode)
        items = REC.recommend(req, {**p, "max_per_artist": MIX_MAX_PER_ARTIST}, MIX["main"] + MIX["discover"],
                              "balanced", seed_artists, discover=MIX["discover"])
        for it in items:
            it["slot"] = it["list"] = "discover" if it.get("discover") else "main"
    else:
        items = REC.recommend(req, p, k, mode, seed_artists, discover=discover)
        if pilot:
            for it in items:
                it["list"] = mode                # the arm, logged; blind() drops it from the response
    via = {name: orig for orig, names in translated.items() for name in names}
    sess_via = {str(REC.artist_name[c]): NC.art_name[a] for a, cs in sess_tr.items() for c in cs}
    real_sess = {str(REC.artist_name[c]) for c in np.concatenate([REC.item_artist[np.asarray(sess_old, np.int64)],
                                                                   extra]).tolist()} if len(sess_old) or len(extra) else set()
    for it in items:
        it["catalog"] = "old"
        for r in it["reasons"]:                  # a translated seed is not an artist the tester chose
            if r["type"] != "artist":
                continue
            if it["artist"] in sess_via and it["artist"] not in real_sess and r["text"].startswith("Cùng nghệ sĩ"):
                r["text"] = f"{it['artist']} gần với {sess_via[it['artist']]}, nghệ sĩ của bài bạn vừa thêm"
            elif it["artist"] in via:
                r["text"] = f"{it['artist']} gần với {via[it['artist']]}, nghệ sĩ bạn đã chọn"
    shelf = []
    if NC is not None and (body.get("shelf", True) or mix):
        hist_art = (np.concatenate([req.hist_artists, req.recent_artists]).astype(np.int64) if real_seed_art is None
                    else real_seed_art)
        sess_art = REC.item_artist[np.asarray(sess_old, np.int64)] if sess_old else np.zeros(0, np.int64)
        P, g = NC.profile(hist_art, np.concatenate([sess_art, extra]), sess_new, new_seed_arts)
        sp_ = REC.params.get("Acold", p)
        sp_ = {"art_w": sp_.get("art_w", 1.0) or 1.0, "beta": sp_.get("beta", 1.0), "gen_w": sp_.get("gen_w", 0.5),
               "art_eps": sp_.get("art_eps", 1e-3)}
        picked, reserve = [], []
        if mix and real_seed_art is not None:    # artists the tester picked in the form (not translated ones)
            picked = sorted(set(new_seed_arts) | {NC.code_to_art[int(c)] for c in real_seed_art
                                                 if int(c) in NC.code_to_art})
            full = Counter(fold(it["artist"]) for it in items)       # already twice among the 7 old songs
            reserve = [a for a in picked if full[fold(NC.art_name[a])] < MIX_MAX_PER_ARTIST]
        shelf = NC.shelf(P, g, sp_, set(sess_new) | set(dis_new) | set(s_new) | set(seen_new), MIX_NEW_POOL if mix else SHELF_K,
                         random.Random(request_id + "s"), REC.artist_name,
                         quota={"model": MIX_NEW_POOL} if mix else None,
                         extra=NC.picked_candidates(picked), reserve=reserve)
        if mix:                                  # 3 new songs, none of an artist already twice in the list
            count = Counter(fold(it["artist"]) for it in items)
            keep = []
            for it in shelf:
                a = fold(it["artist"])
                if count[a] < MIX_MAX_PER_ARTIST:
                    keep.append(it)
                    count[a] += 1
                if len(keep) == MIX["new"]:
                    break
            shelf = keep
        for it in shelf:                         # artist among the tester's picks or session (as items[].known_artist)
            it["known_artist"] = bool(P[NC.item_artist[it["song_id"] - NC.base_item]] > 0)
    if mix:                                      # the 3 new-catalogue songs join the list; `list` stays model / popular
        for it in shelf:
            it["slot"] = "new"
        items, shelf = items + shelf, []
    if pilot:
        # random order, so the places of new artists / new songs are not always last (L8 position bias): every kind
        # of place is then compared at the same positions on average
        random.Random(request_id + "p").shuffle(items)
        for rank, it in enumerate(items, 1):
            it["rank"] = rank
    out = {"request_id": request_id, "source": source, "user_id": user_id or None, "mode": mode, "pilot": pilot,
           "session": [song_any(i) for i in session], "items": items}
    if translated:
        out["translated_seeds"] = translated
    if sess_tr:
        out["translated_session"] = {NC.art_name[a]: [str(REC.artist_name[c]) for c in cs] for a, cs in sess_tr.items()}
    out["old_seed_artists"] = n_old_seed
    if NC is not None and body.get("shelf", True) and not mix:
        out["shelf"] = shelf
    log_impression(body, out)
    out.pop("old_seed_artists", None)            # logged only
    if pilot:
        out.pop("translated_session", None)      # logged only: the pilot hides how the list was made
    return out


def multileave(lists, k, rng):
    """Team-draft multileaving (Schuth et al. 2014; 2 lists = team-draft interleaving of Radlinski et al. 2008):
    each round the lists pick in a random order, each adds its best song not yet taken. Items carry `list`."""
    out, taken, pos = [], set(), {m: 0 for m in lists}
    while len(out) < k and any(pos[m] < len(lst) for m, lst in lists.items()):
        order = list(lists)
        rng.shuffle(order)
        for m in order:
            if len(out) >= k:
                break
            lst, i = lists[m], pos[m]
            while i < len(lst) and lst[i]["song_id"] in taken:
                i += 1
            if i < len(lst):
                taken.add(lst[i]["song_id"])
                out.append(dict(lst[i], list=m))
                i += 1
            pos[m] = i
    for rank, it in enumerate(out, 1):
        it["rank"] = rank
    return out


def log_impression(body, out):
    row = {"request_id": out["request_id"], "at": time.strftime("%Y-%m-%dT%H:%M:%S"), "tester": body.get("tester"),
           "source": out["source"], "user_id": out["user_id"], "mode": out["mode"], "pilot": out.get("pilot", False),
           "model": MODEL_VERSION,
           "session": body.get("session", []), "disliked": body.get("disliked", []),
           "seeds": body.get("seeds"), "translated_seeds": out.get("translated_seeds"),
           "translated_session": out.get("translated_session"), "old_seed_artists": out.get("old_seed_artists"),
           "main": [{"song_id": it["song_id"], "rank": it["rank"], "list": it.get("list"), "slot": it.get("slot"),
                     "catalog": it.get("catalog"), "known_artist": it.get("known_artist"),
                     "discover": it.get("discover", False)}
                    for it in out["items"]],
           "shelf": [{"song_id": it["song_id"], "rank": it["rank"], "list": it["list"], "score": it["score"],
                      "cold": it["cold"], "known_artist": it.get("known_artist")} for it in out.get("shelf", [])]}
    with IMPRESSION_LOG.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")


def _deezer(path, params=None):
    """Deezer JSON. Deezer reports errors inside an HTTP 200 body: "no data" (code 800, the track is gone) is an
    answer and is returned; any other error (quota, code 4: ~50 requests / 5 s per IP) raises, so preview() does not
    cache an empty result. A quota error waits 1 s and retries once. At most DEEZER_SLOTS calls at the same time:
    30 testers each opening a list of 10 is a few hundred calls at once."""
    url = DEEZER + path + ("?" + urllib.parse.urlencode(params) if params else "")
    req = urllib.request.Request(url, headers={"User-Agent": "music-recsys-demo"})
    for attempt in range(2):
        with DEEZER_SLOTS, urllib.request.urlopen(req, timeout=4) as r:
            data = json.loads(r.read().decode("utf-8"))
        err = data.get("error") if isinstance(data, dict) else None
        if not err or (isinstance(err, dict) and err.get("code") == 800):
            return data
        if attempt == 0 and isinstance(err, dict) and err.get("code") == 4:
            time.sleep(1.0)
            continue
        raise RuntimeError(f"Deezer error: {err}")


def log_preview(out, error):
    """One line per fresh preview lookup (not cache hits): which songs the testers could hear and see a cover for,
    by catalogue. Old songs are found by name and sometimes have no preview; new songs always do. Needed to tell
    this apart from taste when comparing the parts of the pilot list."""
    row = {"at": time.strftime("%Y-%m-%dT%H:%M:%S"), "song_id": out["song_id"],
           "catalog": "new" if out["song_id"] >= REC.n_items else "old", "preview": bool(out["preview_url"]),
           "cover": bool(out["cover"]), "error": error}
    with LOG_LOCK, PREVIEW_LOG.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")


def preview(song_id):
    """Fresh 30 s Deezer preview (an excerpt chosen by Deezer, not always the start); YouTube search link otherwise."""
    now = time.time()
    hit = PREVIEW_CACHE.get(song_id)
    if hit and now - hit[0] < PREVIEW_TTL:
        return hit[1]
    s = song_any(song_id)
    yt = "https://www.youtube.com/results?search_query=" + urllib.parse.quote(f"{s['artist']} {s['track']}")
    out = {"song_id": song_id, "track": s["track"], "artist": s["artist"], "preview_url": None,
           "cover": s.get("cover"), "deezer_url": None, "youtube_url": yt, "source": None,
           "attribution": "Nghe thử: Deezer"}
    try:
        if song_id >= REC.n_items:
            t = _deezer(f"/track/{int(NC.track_dz[song_id - REC.n_items])}")
            cands = [t] if "id" in t else []
        else:
            q = f'artist:"{s["artist"]}" track:"{s["track"]}"'
            cands = _deezer("/search", {"q": q, "limit": 5}).get("data", [])
            if not cands:
                cands = _deezer("/search", {"q": f'{s["artist"]} {s["track"]}', "limit": 5}).get("data", [])
        for t in cands:
            if t.get("readable", True) and t.get("preview"):
                out.update(preview_url=t["preview"], deezer_url=t.get("link"), source="deezer",
                           cover=out["cover"] or (t.get("album") or {}).get("cover_medium"))
                break
        if not out["cover"] and cands:            # cover for every song the app lists, even without a preview
            out["cover"] = (cands[0].get("album") or {}).get("cover_medium")
    except Exception:                             # network error / timeout / quota: the YouTube link still works;
        out["retry"] = True                       # not cached here, and the app asks again (api.ts)
        log_preview(out, True)
        return out
    PREVIEW_CACHE[song_id] = (now, out)
    log_preview(out, False)
    return out


def search_songs(q, limit):
    old = [{**x, "catalog": "old"} for x in REC.search_songs(q, limit)]
    new = NC.search_songs(q, limit) if NC is not None else []
    return _alternate(old, new, limit)


def search_artists(q, limit):
    old = [{**x, "catalog": "old", "top_tracks": [{**t, "catalog": "old"} for t in x["top_tracks"]]}
           for x in REC.search_artists(q, limit)]
    new = NC.search_artists(q, limit) if NC is not None else []
    return _alternate(old, new, limit)


def _alternate(a, b, limit):
    out = []
    for i in range(max(len(a), len(b))):
        out += ([a[i]] if i < len(a) else []) + ([b[i]] if i < len(b) else [])
    return out[:limit]


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def _send(self, status, obj):
        data = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.end_headers()
        self.wfile.write(data)

    def do_OPTIONS(self):
        self._send(204, {})

    def _handle(self, method):
        url = urlparse(self.path)
        qs = parse_qs(url.query)
        parts = [x for x in url.path.split("/") if x]
        try:
            if not parts or parts[0] != "api":
                raise ApiError(404, "NOT_FOUND", "Đường dẫn phải bắt đầu bằng /api")
            p = parts[1:]
            if method == "GET" and p == ["health"]:
                return self._send(200, {"status": "ok", "backend": "model", "model": MODEL_VERSION,
                                        "new_catalog_songs": NC.n if NC is not None else 0, "testers": len(TESTERS)})
            if method == "GET" and p == ["users"]:
                return self._send(200, {"users": SAMPLE_USERS})
            if method == "GET" and len(p) == 3 and p[0] == "users" and p[2] == "history":
                if p[1] not in REC.user_code:
                    raise ApiError(404, "USER_NOT_FOUND", f"Không có user '{p[1]}'")
                return self._send(200, {"user_id": p[1], "events": REC.history(p[1], int_arg(qs, "limit", 50, 1, 200))})
            if method == "GET" and p == ["artists"]:
                return self._send(200, {"artists": search_artists(qs.get("q", [""])[0],
                                                                  int_arg(qs, "limit", 20, 1, 100))})
            if method == "GET" and p == ["songs"]:
                return self._send(200, {"songs": search_songs(qs.get("q", [""])[0],
                                                              int_arg(qs, "limit", 20, 1, 100))})
            if method == "GET" and len(p) == 2 and p[0] == "preview":
                try:
                    sid = int(p[1])
                except ValueError:
                    raise ApiError(400, "INVALID_INPUT", "song_id phải là số nguyên")
                if not 0 <= sid < n_songs():
                    raise ApiError(404, "NOT_FOUND", f"Không có song_id {sid}")
                return self._send(200, preview(sid))
            if method == "POST" and p in (["register"], ["login"]):
                body = self._body()
                with LOCK:
                    out = TESTERS.register(body) if p == ["register"] else TESTERS.login(body)
                return self._send(201 if out["created"] else 200, out)
            if method == "POST" and p == ["survey"]:      # end-of-pilot questionnaire (testers.check_survey)
                body = self._body()
                row = check_survey(body)
                with LOCK:
                    TESTERS.arm(row["tester"])            # registered tester only (TESTER_NOT_FOUND)
                    with SURVEY_LOG.open("a", encoding="utf-8") as fh:
                        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
                return self._send(200, {"ok": True})
            if method == "POST" and p == ["listen"]:
                body = self._body()
                if not isinstance(body.get("song_id"), int) or not 0 <= body["song_id"] < n_songs():
                    raise ApiError(400, "INVALID_INPUT", "'song_id' không hợp lệ")
                if body.get("event") not in ("play", "progress", "end"):
                    raise ApiError(400, "INVALID_INPUT", "'event' phải là 'play', 'progress' hoặc 'end'")
                body["received_at"] = time.strftime("%Y-%m-%dT%H:%M:%S")
                with LOCK, LISTEN_LOG.open("a", encoding="utf-8") as fh:
                    fh.write(json.dumps(body, ensure_ascii=False) + "\n")
                return self._send(200, {"ok": True})
            if method == "POST" and p in (["recommend"], ["feedback"]):
                body = self._body()
                if p == ["recommend"]:
                    with LOCK:
                        return self._send(200, blind(recommend(body)))       # after logging
                for f in ("request_id", "song_id", "action"):
                    if f not in body:
                        raise ApiError(400, "INVALID_INPUT", f"Thiếu '{f}'")
                if body["action"] not in ("like", "dislike"):
                    raise ApiError(400, "INVALID_INPUT", "'action' phải là 'like' hoặc 'dislike'")
                body["received_at"] = time.strftime("%Y-%m-%dT%H:%M:%S")
                with LOCK, FEEDBACK_LOG.open("a", encoding="utf-8") as fh:
                    fh.write(json.dumps(body, ensure_ascii=False) + "\n")
                return self._send(200, {"ok": True})
            raise ApiError(404, "NOT_FOUND", f"Không có {method} {url.path}")
        except ApiError as e:
            self._send(e.status, {"error": {"code": e.code, "message": e.message}})
        except Exception:                        # a bug or odd input must still answer, not drop the connection
            traceback.print_exc()
            self._send(500, {"error": {"code": "INTERNAL", "message": "Lỗi server, thử lại"}})

    def _body(self):
        try:
            n = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(n) or b"{}")
        except (ValueError, json.JSONDecodeError):
            raise ApiError(400, "INVALID_JSON", "Body không phải JSON hợp lệ")
        if not isinstance(body, dict):
            raise ApiError(400, "INVALID_JSON", "Body phải là một object JSON")
        return body

    def do_GET(self):
        self._handle("GET")

    def do_POST(self):
        self._handle("POST")


def main():
    global REC, NC, SAMPLE_USERS, TESTERS, KPOP_CODES
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--no-new", action="store_true", help="without the new catalogue and the shelf")
    ap.add_argument("--logs", help="folder for the online logs (default md/results; use another one when testing)")
    args = ap.parse_args()
    if args.logs:
        global FEEDBACK_LOG, LISTEN_LOG, IMPRESSION_LOG, TESTER_LOG, PREVIEW_LOG, SURVEY_LOG
        from pathlib import Path
        d = Path(args.logs)
        d.mkdir(parents=True, exist_ok=True)
        FEEDBACK_LOG, LISTEN_LOG, IMPRESSION_LOG, TESTER_LOG, PREVIEW_LOG, SURVEY_LOG = (
            d / x.name for x in (FEEDBACK_LOG, LISTEN_LOG, IMPRESSION_LOG, TESTER_LOG, PREVIEW_LOG, SURVEY_LOG))
    TESTERS = Testers(TESTER_LOG)
    t0 = time.time()
    REC = load()
    if not args.no_new:
        from scripts.app.new_catalog import NewCatalog
        from scripts.bench.hybrid import signals
        NC = NewCatalog(REC.n_items, REC.n_artists, REC.artist_name, signals()["G"]["coarse"])
        KPOP_CODES = kpop_codes()
        print(f"New catalogue: {NC.n} songs, {NC.n_art} artists; K-pop translation: "
              f"{[str(REC.artist_name[c]) for c in KPOP_CODES]}", flush=True)
    ids = [u["user_id"] for u in json.loads(SAMPLE_USERS_FILE.read_text(encoding="utf-8"))["users"]]
    SAMPLE_USERS = [user_info(u) for u in ids]
    print(f"Model loaded in {time.time() - t0:.0f}s. API: http://localhost:{args.port}/api/health  (Ctrl+C để dừng)",
          flush=True)
    DualStackServer(("::", args.port), Handler).serve_forever()


if __name__ == "__main__":
    main()
