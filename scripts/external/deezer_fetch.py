"""Fetch Deezer metadata for the catalogue artists (v2: similar artists and genres).

Only artist names are sent to Deezer (public API, no key). Output, one JSON line per artist, resumable:
    cache/deezer/catalog_artists.jsonl   {code, name, query, deezer: {id, name, nb_fan} | null,
                                          related: [{id, name, nb_fan}], albums: [{id, genre_id, release_date,
                                          record_type, fans}]}
    cache/deezer/genres.json             Deezer genre list

Also `newcat`: the new catalogue for the online shelf (cache/deezer/new_catalog.jsonl): group A = songs on albums
released from 2010 by catalogue artists still active, group B = recent artists outside the catalogue by region
(US-UK, V-pop, K-pop) and popularity tier (see the block comment above `PLAYLISTS`). Resumable; Deezer allows ~10 requests/s
per machine in total, so use --rate 2 while `catalog` runs.

Run (from the repo root, ~1.5–2 h for 16k artists at ~8 requests/s):
    .venv\\Scripts\\python -m scripts.external.deezer_fetch catalog --min-listeners 3
"""

import argparse
import json
import pickle
import re
import threading
import time
import unicodedata
import urllib.parse
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from scripts.bench.data import CACHE_DIR

OUT_DIR = CACHE_DIR / "deezer"
API = "https://api.deezer.com/"
RATE = 8.0                      # requests per second (Deezer allows 50 per 5 s)
FEAT = re.compile(r"\s+(feat\.?|ft\.?|featuring|with|vs\.?|&|and|x)\s+.*$", re.I)


def norm(s):
    """Name key used to match catalogue and Deezer names."""
    s = unicodedata.normalize("NFKD", str(s).lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = s.replace("&", "and")
    s = re.sub(r"^the\s+", "", s)
    return re.sub(r"\W", "", s)


class Limiter:
    def __init__(self, rate):
        self.gap, self.next, self.lock = 1.0 / rate, time.monotonic(), threading.Lock()

    def wait(self):
        with self.lock:
            now = time.monotonic()
            t = max(now, self.next)
            self.next = t + self.gap
        time.sleep(max(0.0, t - now))


LIMIT = Limiter(RATE)


def get(path):
    url = API + path
    for attempt in range(5):
        LIMIT.wait()
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "student-recsys-project"})
            with urllib.request.urlopen(req, timeout=20) as r:
                d = json.load(r)
        except Exception:
            time.sleep(2 * (attempt + 1))
            continue
        err = d.get("error") if isinstance(d, dict) else None
        if err:
            if err.get("code") == 4:            # quota exceeded
                time.sleep(5)
                continue
            return {}
        return d
    return {}


def find_artist(name):
    """Exact match on the normalised name (most fans wins); retry with the main artist of a 'feat.' name."""
    for q in dict.fromkeys([str(name), FEAT.sub("", str(name)).strip()]):
        if not q:
            continue
        data = get("search/artist?limit=10&q=" + urllib.parse.quote(q)).get("data", [])
        hit = [x for x in data if norm(x.get("name", "")) == norm(q)]
        if hit:
            a = max(hit, key=lambda x: x.get("nb_fan", 0))
            return q, {"id": a["id"], "name": a["name"], "nb_fan": a.get("nb_fan", 0)}
    return str(name), None


def fetch_artist(code, name):
    query, a = find_artist(name)
    rec = {"code": int(code), "name": str(name), "query": query, "deezer": a, "related": [], "albums": []}
    if a:
        rel = get(f"artist/{a['id']}/related?limit=20").get("data", [])
        rec["related"] = [{"id": x["id"], "name": x["name"], "nb_fan": x.get("nb_fan", 0)} for x in rel]
        alb = get(f"artist/{a['id']}/albums?limit=50").get("data", [])
        rec["albums"] = [{"id": x["id"], "genre_id": x.get("genre_id"), "release_date": x.get("release_date"),
                          "record_type": x.get("record_type"), "fans": x.get("fans", 0)} for x in alb]
    return rec


def catalog(min_listeners, workers):
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "genres.json").write_text(json.dumps(get("genre").get("data", []), ensure_ascii=False),
                                         encoding="utf-8")
    with open(CACHE_DIR / "app_model.pkl", "rb") as f:
        m = pickle.load(f)
    names, listeners = m["artist_name"], m["artist_listeners"]
    order = [int(a) for a in np.argsort(-listeners, kind="stable") if listeners[a] >= min_listeners]
    out = OUT_DIR / "catalog_artists.jsonl"
    done = set()
    if out.exists():
        for line in out.read_text(encoding="utf-8").splitlines():
            done.add(json.loads(line)["code"])
    todo = [a for a in order if a not in done]
    print(f"{len(order)} artists with >= {min_listeners} listeners, {len(done)} done, {len(todo)} to fetch",
          flush=True)
    lock, t0, n, hit = threading.Lock(), time.time(), 0, 0
    with open(out, "a", encoding="utf-8") as fh, ThreadPoolExecutor(workers) as pool:
        for rec in pool.map(lambda a: fetch_artist(a, names[a]), todo):
            with lock:
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
                n += 1
                hit += rec["deezer"] is not None
                if n % 200 == 0:
                    fh.flush()
                    el = time.time() - t0
                    print(f"{n}/{len(todo)}  matched {hit / n:.1%}  {el / 60:.0f} min, "
                          f"~{el / n * (len(todo) - n) / 60:.0f} min left", flush=True)
    print(f"done: {n} fetched, matched {hit}/{n}", flush=True)


# ---------------------------------------------------------------- new catalogue (kệ "Bài mới", online only)
# Decided 07/12/2026: pilot testers are 18–30, so most of the new catalogue is RECENT artists outside the old
# catalogue, popular and less popular. Song quotas: group A (catalogue artists still active) 30k; group B US-UK 110k,
# V-pop 30k, K-pop 30k, each split head 40% / mid 35% / tail 25% by Deezer fans with per-region thresholds (Deezer
# is small in VN and KR: Sơn Tùng M-TP has 26k fans, Billie Eilish 9.3M). Songs per artist 25 / 15 / 8, so the tail
# brings many artists. Recent = a release from ACTIVE_FROM and a first release from DEBUT_FROM; head artists that
# debuted earlier (not in the old catalogue) pass when EXEMPT_HEAD, with songs from EXEMPT_SONGS_FROM.
# Unused quota spills head → mid → tail, and V-pop / K-pop → US-UK when their pools run dry.
# Candidates per region: playlists found by keyword (+2 per track), related artists of fetched new artists
# (+1 × rank weight), related artists of the catalogue (+0.25 × rank weight, US-UK).

PLAYLISTS = {
    "usuk": ["us uk hits", "billboard hot 100", "uk top 40", "top hits 2025", "top hits 2024", "top hits 2023",
             "today's top hits", "pop hits 2020s", "indie 2020s", "indie pop hits", "alternative hits 2020s",
             "rock hits 2020s", "rap hits 2020s", "hip hop hits", "r&b hits 2020s", "edm hits", "dance hits 2024",
             "tiktok viral", "tiktok hits", "gen z hits", "acoustic hits", "chill hits", "country hits 2024",
             "sad songs", "love songs 2020s", "bedroom pop", "pop punk 2020s",
             # less popular, recent
             "fresh finds", "new music friday", "rising artists", "emerging artists", "new indie", "indie discoveries",
             "hyperpop", "underground hip hop", "alt pop", "indie folk 2020s", "lofi indie", "new alternative"],
    "vpop": ["vpop", "v-pop hits", "nhac viet", "nhạc việt", "nhac tre", "nhạc trẻ", "rap viet", "indie viet",
             "vpop 2024", "vpop 2025", "nhac viet hot", "ballad viet", "lofi viet", "edm viet", "nhạc trẻ hay nhất",
             "indie việt", "underground việt", "rap underground", "nhạc indie", "chill việt"],
    "kpop": ["kpop", "k-pop hits", "kpop 2024", "kpop 2025", "kpop girl group", "kpop boy group", "k-rnb",
             "k-indie", "kpop dance", "kdrama ost", "kpop ballad",
             "korean indie", "kpop rookies", "5th gen kpop", "4th gen kpop", "k-hiphop", "korean r&b"],
}
# "intl" (decided 07/12 17:40): non-English, non-Asian artists (Latin, Brazilian, French/German rap…), head tier only,
# at most 10% of the catalogue; filled as a by-product of fetches, never spilled into.
QUOTA = {"A": 30000, "usuk": 110000, "vpop": 30000, "kpop": 30000, "intl": 20000}
TIERS = ("head", "mid", "tail")
TIER_SHARE = {"head": 0.40, "mid": 0.35, "tail": 0.25}
# V-pop floor 20 (decided 07/12 17:05): Deezer is tiny in Vietnam (Negav 119 fans, Jack - J97 377), the Vietnamese
# letters + recency rules keep out the noise. K-pop floor 100 (07/12 17:40) then 10 (07/12 18:05, sweep K-pop) now
# that K-pop needs Hangul, Asian Music albums or a K-pop playlist.
NEVER = 10 ** 12
TIER_FANS = {"usuk": (300_000, 20_000, 1_000), "kpop": (200_000, 10_000, 10), "vpop": (5_000, 1_000, 20),
             "intl": (300_000, NEVER, NEVER)}
# language of an artist from its song titles: common words per language + letters English does not use
_EN = set("the you me my i love your we it in of to and on is all be for don't i'm it's with baby night girl heart "
          "know like what no up down out time life feel way can't go want need get got back this that one never ever "
          "just let make man are at from oh yeah over away tonight dance forever world home good bad say stay run "
          "fire light dream remember wanna gonna better".split())
_OTHER = set(
    "que el los las mi tu te amor corazón yo una por para con sin más quiero noche mía eres como todo cuando bailar "
    "baila nada vida ti se lo le del si nunca você não meu minha pra saudade coração eu sem mais quero tudo ela ele "
    "nós tá vivo je les des est pas moi toi et mon ma ton ta dans sur pour avec qui c'est j'ai ne tout nous vous "
    "ich und nicht du die der das ein eine mein mit auf für ist wir sie es zu im wie kein che il non sei mio per "
    "tutto amore sono di della".split())
_NON_EN_LETTERS = re.compile(r"[çãõñáéíóúàèìòùâêîôûäëïöüßœ¿¡]", re.I)
NON_ENGLISH_GENRES = {197, 75, 2, 81}       # Latin, Brazilian, African, Indian music


def is_english(titles, albums):
    """False for artists whose titles read as Spanish/Portuguese/French/German/Italian or whose albums are mostly
    Latin/Brazilian/African/Indian; True otherwise (English titles often have no stopwords, so no signal = English)."""
    if albums:
        share = sum(a.get("genre_id") in NON_ENGLISH_GENRES for a in albums) / len(albums)
        if share >= 0.4:
            return False
    text = " ".join(str(t) for t in titles).lower()
    words = re.findall(r"[a-zà-ÿ']+", text)
    en = sum(w in _EN for w in words)
    other = sum(w in _OTHER and w not in _EN for w in words) + min(len(_NON_EN_LETTERS.findall(text)), 10)
    return not (other >= 2 and other > en)
SONGS = {"head": 25, "mid": 15, "tail": 8}
SONGS_A = 20
NEW_FROM = "2010-01-01"           # group A / recent artists: songs on albums released from this date
ACTIVE_FROM = "2022-01-01"        # still active: a release from this date
DEBUT_FROM = "2010-01-01"         # recent artist: first release from this date
EXEMPT_HEAD = True                # head artists that debuted earlier pass (decided 07/12)
EXEMPT_SONGS_FROM = "2015-01-01"
TITLE_JUNK = re.compile(r"\s*[\(\[].*?[\)\]]")
HANGUL = re.compile(r"[가-힯ᄀ-ᇿ㄰-㆏]")
# Vietnamese-only letters: đ (Serbo-Croatian) and ẹ ọ (Yoruba) are left out, Vietnamese text has others too
VIET = re.compile(r"[ăơưạảấầẩẫậắằẳẵặẻẽếềểễệỉịỏốồổỗộớờởỡợụủứừửữựỳỵỷỹ]", re.I)
OTHER_ASIAN = re.compile(r"[぀-ヿ一-鿿]")
# re-releases of old songs carry new dates: skip compilations and remaster / live / anniversary editions
REISSUE = re.compile(r"remaster|anniversary|deluxe|expanded|edition|greatest|best of|collection|anthology|"
                     r"essential|[(-]\s*live\b|\blive (at|in|from)\b|in concert|unplugged|\bdemo\b|"
                     r"re-?record|version", re.I)


def title_key(t):
    t = TITLE_JUNK.sub("", str(t)).split(" - ")[0]
    return norm(t)


def region_of(texts, default):
    """kpop / vpop from Hangul / Vietnamese letters in names or titles; None for other Asian scripts."""
    joined = " ".join(str(t) for t in texts)
    if HANGUL.search(joined):
        return "kpop"
    if VIET.search(joined):
        return "vpop"
    if OTHER_ASIAN.search(joined):
        return None
    return default


def tier_of(region, fans):
    """head / mid / tail by Deezer fans, None below the region's floor (or unknown region)."""
    if region not in TIER_FANS or fans is None:
        return None
    head, mid, floor = TIER_FANS[region]
    return "head" if fans >= head else "mid" if fans >= mid else "tail" if fans >= floor else None


def debut_of(albums):
    """First release date. Deezer merges namesakes (V-pop 'Bích Phương' from 2013 with a folk singer's 1993–2000
    albums) and has placeholder dates: after a gap of more than 8 years that leaves at least 2/3 of the releases
    behind it, the debut is counted from the gap."""
    dates = sorted(a["release_date"] for a in albums if a.get("release_date") and a["release_date"] > "1900")
    for i in range(1, len(dates)):
        if int(dates[i][:4]) - int(dates[i - 1][:4]) > 8 and len(dates) - i >= 2 * len(dates) / 3:
            return dates[i]
    return dates[0] if dates else None


def recency(albums, tier):
    """Songs-from date if the artist counts as recent (or an exempt head artist), else None."""
    dates = [a["release_date"] for a in albums if a.get("release_date") and a["release_date"] > "1900"]
    if not dates or max(dates) < ACTIVE_FROM:
        return None
    if debut_of(albums) >= DEBUT_FROM:
        return NEW_FROM
    return EXEMPT_SONGS_FROM if EXEMPT_HEAD and tier == "head" else None


def _track(t, release=None):
    al = t.get("album") or {}
    return {"id": t["id"], "title": t.get("title"), "rank": t.get("rank", 0), "duration": t.get("duration"),
            "album_id": al.get("id"), "album_title": al.get("title"), "cover": al.get("cover_medium"),
            "release_date": release, "readable": t.get("readable", True), "explicit": t.get("explicit_lyrics")}


def _pick(tracks, skip_keys, n):
    out, seen = [], set(skip_keys)
    tracks = [t for t in tracks if not REISSUE.search(f"{t['title']} {t.get('album_title') or ''}")]
    for t in sorted(tracks, key=lambda x: -(x.get("rank") or 0)):
        k = title_key(t["title"])
        if k and k not in seen:
            seen.add(k)
            out.append(t)
            if len(out) == n:
                break
    return out


def _album_tracks(dz_id, albums, since, n, have, skip_keys):
    """Deezer's artist/top returns a single track for some artists: top up from their most-fanned albums."""
    tr = list(have)
    albums = [a for a in albums if (a.get("release_date") or since) >= since and a.get("record_type") != "compile"]
    for a in sorted(albums, key=lambda a: -(a["fans"] or 0))[:12]:    # singles: one song each (V-pop)
        if len(_pick(tr, skip_keys, n)) >= n:
            break
        al = get(f"album/{a['id']}")
        info = {"id": al.get("id"), "title": al.get("title"), "cover_medium": al.get("cover_medium")}
        for t in (al.get("tracks") or {}).get("data", []):
            if (t.get("artist") or {}).get("id") == dz_id:
                tr.append(_track(dict(t, album=info), al.get("release_date")))
    return _pick(tr, skip_keys, n)


def _own(data, dz_id):
    return [t for t in data if (t.get("artist") or {}).get("id") == dz_id]


def fetch_group_a(code, dz, new_albums, albums, old_keys):
    data = _own(get(f"artist/{dz['id']}/top?limit=50").get("data", []), dz["id"])
    tr = [_track(t, new_albums.get((t.get("album") or {}).get("id"))) for t in data
          if (t.get("album") or {}).get("id") in new_albums]
    albums = [a for a in albums if a["id"] in new_albums]
    return {"group": "A", "region": "A", "tier": None, "artist": dz, "catalog_code": code, "source": "catalog",
            "tracks": _album_tracks(dz["id"], albums, NEW_FROM, SONGS_A, tr, old_keys)}


KPOP_SOURCES = {"playlist:" + q for q in PLAYLISTS["kpop"]}


def final_region(name, titles, albums, region, fans, source=""):
    """Region after the songs are known (rules of 07/12 17:40).
    V-pop: Vietnamese letters. K-pop: Hangul, or at least 30% Asian-music albums, or found in a K-pop playlist
    (Deezer romanises K-pop titles; related-artist lists drift to Western acts, so they are not enough).
    Everything else: US-UK if the titles read as English, else "intl"; romanised J/C-pop reached from US-UK: skip."""
    r = region_of([name] + titles, region)
    if r is None:
        return None
    asian = sum(a.get("genre_id") == 16 for a in albums) / max(1, len(albums))
    texts = " ".join([name] + titles)
    if r == "vpop" and not VIET.search(texts):
        r = "usuk"
    if r == "kpop" and not (HANGUL.search(texts) or asian >= 0.3 or source in KPOP_SOURCES):
        r = "usuk"
    if r in ("usuk", "intl"):
        if asian >= 0.5:
            return None
        r = "usuk" if is_english(titles, albums) else "intl"
    return r


def fetch_group_b(dz_id, name, region, source, fans):
    """Record with tracks if the artist passes the fan floor and recency; `related` filled for every recent one."""
    if fans is None:
        fans = get(f"artist/{dz_id}").get("nb_fan", 0)
    rec = {"group": "B", "region": region, "tier": None, "artist": {"id": dz_id, "name": name, "nb_fan": fans},
           "catalog_code": None, "source": source, "debut": None, "tracks": [], "albums": [], "related": []}
    tier = tier_of(region, fans)
    if tier is None and region != "usuk":
        tier = tier_of("vpop", fans)                # may still be V-pop (lowest floor) once titles are seen
    if tier is None:
        return rec
    alb = get(f"artist/{dz_id}/albums?limit=100").get("data", [])
    rec["albums"] = [{"id": x["id"], "genre_id": x.get("genre_id"), "release_date": x.get("release_date"),
                      "record_type": x.get("record_type"), "fans": x.get("fans", 0)} for x in alb]
    rec["debut"] = debut_of(rec["albums"])
    if recency(rec["albums"], "head") is None:
        return rec                                  # not active, or old and not even head: no songs
    rel_date = {a["id"]: a["release_date"] for a in rec["albums"] if a["record_type"] != "compile"}
    data = _own(get(f"artist/{dz_id}/top?limit=50").get("data", []), dz_id)
    compiled = {a["id"] for a in rec["albums"] if a["record_type"] == "compile"}
    tr = [_track(t, rel_date.get((t.get("album") or {}).get("id"))) for t in data
          if (t.get("album") or {}).get("id") not in compiled]
    rec["region"] = final_region(name, [t["title"] for t in tr], rec["albums"], region, fans, source)
    rec["tier"] = tier_of(rec["region"], fans)
    since = recency(rec["albums"], rec["tier"]) if rec["tier"] else None
    if since is None:
        return rec
    tr = [t for t in tr if (t["release_date"] or since) >= since]
    rec["tracks"] = _album_tracks(dz_id, rec["albums"], since, SONGS[rec["tier"]], tr, ())
    rel = get(f"artist/{dz_id}/related?limit=20").get("data", [])
    rec["related"] = [{"id": x["id"], "name": x["name"], "nb_fan": x.get("nb_fan", 0)} for x in rel]
    return rec


class Pools:
    """Per-region candidate scores for group B; fans known from related lists, unknown (None) from playlists."""

    POOL_REGIONS = ("usuk", "kpop", "vpop")     # "intl" has no pool: its artists come out of US-UK fetches

    def __init__(self, cat_norm):
        self.cat_norm = cat_norm
        self.score = {r: defaultdict(float) for r in self.POOL_REGIONS}
        self.fans, self.name, self.source, self.done = {}, {}, {}, set()
        self.rejected_old = set()                # turned down under the rules before 07/12 17:40 (K-pop retried)

    def add(self, dz_id, name, region, pts, source, fans=None):
        if not dz_id or norm(name) in self.cat_norm or dz_id in self.done:
            return
        region = region_of([name], "usuk" if region == "intl" else region)
        if region is None or (dz_id in self.rejected_old and region != "kpop"):
            return
        if fans is not None:
            self.fans[dz_id] = max(self.fans.get(dz_id) or 0, fans)
        else:
            self.fans.setdefault(dz_id, None)
        self.score[region][dz_id] += pts
        self.name.setdefault(dz_id, name)
        self.source.setdefault(dz_id, source)

    def open(self, region, tier):
        """Candidates not fetched yet whose known fans put them in `tier` (tier None = fans unknown)."""
        return [d for d in self.score[region] if d not in self.done
                and (self.fans[d] is None if tier is None else
                     self.fans[d] is not None and tier_of(region, self.fans[d]) == tier)]

    def take(self, region, tier, n):
        sc = self.score[region]
        cand = sorted(self.open(region, tier), key=lambda d: sc[d], reverse=True)[:n]
        self.done.update(cand)
        return cand

    def expand(self, rec):
        for rank, x in enumerate(rec["related"], 1):
            self.add(x["id"], x["name"], rec["region"], 1 - (rank - 1) / 20, "related_new", x["nb_fan"])


def tier_quotas():
    q = {(r, t): round(QUOTA[r] * TIER_SHARE[t]) for r in TIER_FANS for t in TIERS if r != "intl"}
    q.update({("intl", "head"): QUOTA["intl"], ("intl", "mid"): 0, ("intl", "tail"): 0})
    return q


def newcat(workers, batch=200, only=None, total_cap=None):
    """only: regions still filled (others frozen at what is already there, no spill into US-UK);
    total_cap: stop once the catalogue (A + B) reaches this many songs (07/12 18:00: 150k, only K-pop and V-pop)."""
    with open(CACHE_DIR / "app_model.pkl", "rb") as f:
        m = pickle.load(f)
    names, ia, tracks = m["artist_name"], m["item_artist"], m["track_name"]
    cat_norm = {norm(n) for n in names}
    old_keys = {}
    for i, t in enumerate(tracks):
        old_keys.setdefault(int(ia[i]), set()).add(title_key(t))
    stage1 = [json.loads(l) for l in (OUT_DIR / "catalog_artists.jsonl").read_text(encoding="utf-8").splitlines()]
    out = OUT_DIR / "new_catalog.jsonl"
    pools = Pools(cat_norm)
    q = tier_quotas()
    n = {k: 0 for k in q}
    n_a = 0
    done_a, seen_tracks = set(), set()
    old = []
    for line in (out.read_text(encoding="utf-8").splitlines() if out.exists() else []):
        try:
            old.append(json.loads(line))
        except json.JSONDecodeError:                # last line cut by a shutdown mid-write: refetched later
            pass
    # artists already fetched and turned down (not recent, below the floor, no new songs): skipped on resume.
    # The first file holds rejections under the rules before 07/12 17:40: K-pop ones are retried (lower floor).
    old_rejected = OUT_DIR / "new_catalog_rejected.txt"
    rejected_file = OUT_DIR / "new_catalog_rejected2.txt"
    # rejected2 is retried for K-pop too when the K-pop floor drops (07/12 18:05: 100 → 10)
    for path, target in ((old_rejected, pools.rejected_old), (rejected_file, pools.rejected_old)):
        for line in (path.read_text(encoding="utf-8").split() if path.exists() else []):
            grp, _, dz = line.partition(":")
            (done_a if grp == "A" else target).add(int(dz))
    for r in old:
        if r["group"] == "A":
            done_a.add(r["artist"]["id"])
            n_a += len(r["tracks"])
        else:
            pools.done.add(r["artist"]["id"])
            n[(r["region"], r["tier"])] += len(r["tracks"])
        seen_tracks.update(t["id"] for t in r["tracks"])
    if only:                                    # freeze the other regions (and group A) at their current size
        for (r, t) in q:
            if r not in only:
                q[(r, t)] = n[(r, t)]
        QUOTA["A"] = n_a
    # group A: catalogue artists still active, most fans first
    a_tasks = []
    for r in sorted((r for r in stage1 if r["deezer"]), key=lambda r: -r["deezer"]["nb_fan"]):
        if r["deezer"]["id"] in done_a or not any((a.get("release_date") or "") >= ACTIVE_FROM for a in r["albums"]):
            continue
        new_albums = {a["id"]: a["release_date"] for a in r["albums"]
                      if (a.get("release_date") or "") >= NEW_FROM and a.get("record_type") != "compile"}
        done_a.add(r["deezer"]["id"])                       # spelling variants share one Deezer id
        a_tasks.append((r["code"], r["deezer"], new_albums, r["albums"]))
    # group B candidates
    for r in stage1:
        for rank, x in enumerate(r["related"], 1):
            pools.add(x["id"], x["name"], "usuk", 0.25 * (1 - (rank - 1) / 20), "related_catalog", x["nb_fan"])
    for region, queries in PLAYLISTS.items():
        for qq in queries:
            for pl in get("search/playlist?limit=5&q=" + urllib.parse.quote(qq)).get("data", []):
                for t in get(f"playlist/{pl['id']}/tracks?limit=100").get("data", []):
                    a = t.get("artist") or {}
                    pools.add(a.get("id"), a.get("name", ""), region, 2.0, "playlist:" + qq)
    for r in old:
        if r["group"] == "B":
            pools.expand(r)
    print(f"group A tasks {len(a_tasks)}; candidates " + ", ".join(f"{k} {len(v)}" for k, v in pools.score.items())
          + f"; already A {n_a}, B {sum(n.values())}", flush=True)
    t0 = time.time()
    with open(out, "a", encoding="utf-8") as fh, open(rejected_file, "a", encoding="utf-8") as rej, \
            ThreadPoolExecutor(workers) as pool:
        while True:
            jobs = []
            if n_a < QUOTA["A"] and a_tasks:
                k = batch // 5
                jobs += [lambda t=t: fetch_group_a(t[0], t[1], t[2], t[3], old_keys.get(t[0], ())) for t in a_tasks[:k]]
                a_tasks = a_tasks[k:]
            if not a_tasks and n_a < QUOTA["A"]:                      # unused A quota goes to US-UK
                for t in TIERS:
                    q[("usuk", t)] += round((QUOTA["A"] - n_a) * TIER_SHARE[t])
                QUOTA["A"] = n_a
            left = {k: max(0, q[k] - n[k]) for k in q}
            total = sum(v for (r, _), v in left.items() if r in Pools.POOL_REGIONS) or 1
            slots = batch - len(jobs)
            for (r, t), need in left.items():
                if not need or r not in Pools.POOL_REGIONS:
                    continue
                share = max(1, round(slots * need / total))
                # half the slots for candidates with unknown fans (playlists), their tier is found on fetch
                cand = pools.take(r, t, share - share // 2) + pools.take(r, None, share // 2)
                jobs += [lambda d=d, r=r: fetch_group_b(d, pools.name[d], r, pools.source[d], pools.fans[d])
                         for d in cand]
            if not jobs or (total_cap and n_a + sum(n.values()) >= total_cap):
                break
            for rec in pool.map(lambda j: j(), jobs):
                if rec["group"] == "B" and rec["related"]:
                    pools.expand(rec)                                 # recent artists widen the pool either way
                key = "A" if rec["group"] == "A" else (rec["region"], rec["tier"])
                if key != "A" and key not in q:
                    rej.write(f"B:{rec['artist']['id']}\n")           # below floor or not recent
                    continue
                if key != "A" and n[key] >= q[key]:
                    continue                                          # tier full
                rec["tracks"] = [t for t in rec["tracks"] if t["id"] not in seen_tracks]
                if not rec["tracks"]:
                    rej.write(f"{rec['group']}:{rec['artist']['id']}\n")
                    continue
                seen_tracks.update(t["id"] for t in rec["tracks"])
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
                if key == "A":
                    n_a += len(rec["tracks"])
                else:
                    n[key] += len(rec["tracks"])
            fh.flush()
            rej.flush()
            per = {r: "/".join(f"{n[(r, t)] // 1000}k" for t in TIERS) for r in TIER_FANS}
            print(f"A {n_a}  " + "  ".join(f"{r} {v}" for r, v in per.items())
                  + f"  total {n_a + sum(n.values())}  ({(time.time() - t0) / 60:.0f} min)", flush=True)
            # spill: a tier with no candidates left (known or unknown fans) passes its remainder down; the tail of
            # V-pop / K-pop passes to US-UK
            for r in Pools.POOL_REGIONS:
                for i, t in enumerate(TIERS):
                    rest = q[(r, t)] - n[(r, t)]
                    if rest <= 0 or pools.open(r, t) or pools.open(r, None):
                        continue
                    nxt = (r, TIERS[i + 1]) if i + 1 < len(TIERS) else (
                        ("usuk", "tail") if r != "usuk" and not only else None)
                    if nxt:
                        q[nxt] += rest
                        q[(r, t)] = n[(r, t)]
    print(f"done: A {n_a}, B {n}, total {n_a + sum(n.values())}", flush=True)


def relabel():
    """Re-assign regions of the records already fetched with the rules of 07/12 17:40 (language of the titles,
    stricter K-pop, "intl" head-only ≤ QUOTA["intl"]). Keeps a backup and writes the records that no longer fit
    (e.g. a Western act labelled K-pop whose fans are below the US-UK floor) to new_catalog_dropped.jsonl."""
    out = OUT_DIR / "new_catalog.jsonl"
    backup = OUT_DIR / "new_catalog_before_relabel.jsonl"
    if not backup.exists():
        backup.write_bytes(out.read_bytes())
    keep, dropped, intl = [], [], []
    moves = defaultdict(int)
    for line in backup.read_text(encoding="utf-8").splitlines():
        try:
            r = json.loads(line)
        except json.JSONDecodeError:
            continue
        if r["group"] == "A":
            keep.append(r)
            continue
        fans = r["artist"].get("nb_fan") or 0
        titles = [t["title"] for t in r["tracks"]]
        new = final_region(r["artist"]["name"], titles, r.get("albums") or [], r["region"], fans, r.get("source", ""))
        tier = tier_of(new, fans)
        moves[(r["region"], new if tier else "dropped")] += len(r["tracks"])
        r["region_before"], r["region"], r["tier"] = r["region"], new, tier
        (intl if new == "intl" and tier else keep if tier else dropped).append(r)
    intl.sort(key=lambda r: -(r["artist"].get("nb_fan") or 0))
    room = QUOTA["intl"]
    for r in intl:
        (keep if len(r["tracks"]) <= room else dropped).append(r)
        if len(r["tracks"]) <= room:
            room -= len(r["tracks"])
    out.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in keep), encoding="utf-8")
    (OUT_DIR / "new_catalog_dropped.jsonl").write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in dropped), encoding="utf-8")
    counts = defaultdict(int)
    for r in keep:
        counts[r["region"]] += len(r["tracks"])
    print("moves (from, to): songs")
    for k, v in sorted(moves.items(), key=lambda kv: -kv[1]):
        print(f"  {k}: {v}")
    print(f"kept {sum(counts.values())} songs {dict(counts)}; dropped {sum(len(r['tracks']) for r in dropped)}")


# ---------------------------------------------------------------- V-pop top-up (approved 07/12/2026)
# Deezer is small in Vietnam: the main run found only ~110 V-pop artists from playlists. This pass seeds the pool with
# well-known V-pop names searched directly, plus more playlist keywords, then widens through related artists. Same
# tiers, floors and recency rules; writes a separate file (the main run may still be writing its own), skipping
# artists and tracks already in new_catalog.jsonl.

VPOP_SEEDS = [
    "HIEUTHUHAI", "MONO", "ERIK", "Đức Phúc", "Hòa Minzy", "Bích Phương", "SOOBIN", "Binz", "Hoàng Dũng",
    "Vũ Cát Tường", "Noo Phước Thịnh", "Đông Nhi", "Jack - J97", "K-ICM", "Orange", "Hà Anh Tuấn", "Trúc Nhân",
    "Tóc Tiên", "Văn Mai Hương", "Quân A.P", "Bùi Anh Tuấn", "Hương Tràm", "Suboi", "Karik", "JustaTee", "Rhymastic",
    "Obito", "Wxrdie", "Andree Right Hand", "Negav", "Pháp Kiều", "Dương Domic", "Captain Boy", "Quang Hùng MasterD",
    "HURRYKNG", "Isaac", "Lou Hoàng", "Chi Pu", "Mỹ Anh", "Kai Đinh", "Lăng LD", "Phương Ly", "Juky San", "Thùy Chi",
    "Trịnh Thăng Bình", "Khắc Việt", "Lê Bảo Bình", "Đạt G", "Masew", "Hoàng Tôn", "Bảo Anh", "Da LAB", "Kiên Ứng",
    "Hồ Ngọc Hà", "Đàm Vĩnh Hưng", "Hà Nhi", "Uyên Linh", "Quốc Thiên", "Vũ Thảo My", "Myra Trần", "Tlinh", "MCK",
    "Low G", "Grey D", "Mỹ Tâm", "Thịnh Suy", "Madihu", "Hoàng Thùy Linh", "Sơn Tùng M-TP", "Đen", "Vũ.",
]
VPOP_PLAYLISTS = ["nhạc trẻ 2024", "nhạc trẻ 2023", "nhạc trẻ 2025", "rap việt 2024", "indie việt 2024", "vpop chill",
                  "nhạc buồn", "ballad việt 2024", "nhạc hot tiktok việt", "top vpop", "nhạc việt mới", "vinahouse",
                  "nhạc việt gen z", "nhạc acoustic việt", "nhạc tình yêu việt", "underground rap việt",
                  "nhạc lofi việt", "v-pop", "nhac tre 2024", "nhac viet moi", "rap viet underground"]


def vpop_topup(workers, batch=60):
    with open(CACHE_DIR / "app_model.pkl", "rb") as f:
        cat_norm = {norm(n) for n in pickle.load(f)["artist_name"]}
    main_file, out = OUT_DIR / "new_catalog.jsonl", OUT_DIR / "new_catalog_vpop.jsonl"
    pools = Pools(cat_norm)
    q = {("vpop", t): round(QUOTA["vpop"] * TIER_SHARE[t]) for t in TIERS}
    n = {k: 0 for k in q}
    seen_tracks = set()
    for path in (main_file, out):
        if not path.exists():
            continue
        for line in path.read_text(encoding="utf-8").splitlines():
            try:
                r = json.loads(line)
            except json.JSONDecodeError:            # the main run may be mid-write on its last line
                continue
            pools.done.add(r["artist"]["id"])
            seen_tracks.update(t["id"] for t in r["tracks"])
            if (r["region"], r.get("tier")) in n:
                n[(r["region"], r["tier"])] += len(r["tracks"])
    for name in VPOP_SEEDS:
        _, a = find_artist(name)
        if a:
            pools.add(a["id"], a["name"], "vpop", 3.0, "seed", a["nb_fan"])
    for qq in VPOP_PLAYLISTS + PLAYLISTS["vpop"]:
        for pl in get("search/playlist?limit=5&q=" + urllib.parse.quote(qq)).get("data", []):
            for t in get(f"playlist/{pl['id']}/tracks?limit=100").get("data", []):
                a = t.get("artist") or {}
                pools.add(a.get("id"), a.get("name", ""), "vpop", 2.0, "playlist:" + qq)
    print(f"vpop candidates {len(pools.score['vpop'])}; already {n}", flush=True)
    t0 = time.time()
    with open(out, "a", encoding="utf-8") as fh, ThreadPoolExecutor(workers) as pool:
        while True:
            left = {k: max(0, q[k] - n[k]) for k in q}
            jobs = []
            for (r, t), need in left.items():
                if need:
                    share = max(1, round(batch * need / max(1, sum(left.values()))))
                    cand = pools.take(r, t, share - share // 2) + pools.take(r, None, share // 2)
                    jobs += [lambda d=d: fetch_group_b(d, pools.name[d], "vpop", pools.source[d], pools.fans[d])
                             for d in cand]
            if not jobs:
                break
            for rec in pool.map(lambda j: j(), jobs):
                if rec["related"]:
                    pools.expand(rec)
                key = (rec["region"], rec["tier"])
                if key not in q or n[key] >= q[key]:
                    continue                    # not V-pop (the main run covers the rest), below floor, or full
                rec["tracks"] = [t for t in rec["tracks"] if t["id"] not in seen_tracks]
                if not rec["tracks"]:
                    continue
                seen_tracks.update(t["id"] for t in rec["tracks"])
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
                n[key] += len(rec["tracks"])
            fh.flush()
            print(f"vpop {[n[('vpop', t)] for t in TIERS]}  ({(time.time() - t0) / 60:.0f} min)", flush=True)
            for i, t in enumerate(TIERS[:-1]):                     # head → mid → tail when a tier runs dry
                rest = q[("vpop", t)] - n[("vpop", t)]
                if rest > 0 and not pools.open("vpop", t) and not pools.open("vpop", None):
                    q[("vpop", TIERS[i + 1])] += rest
                    q[("vpop", t)] = n[("vpop", t)]
    print(f"done: vpop {n}", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rate", type=float, default=RATE, help="requests per second for this process")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("catalog")
    c.add_argument("--min-listeners", type=int, default=3)
    c.add_argument("--workers", type=int, default=6)
    n = sub.add_parser("newcat")
    n.add_argument("--workers", type=int, default=4)
    n.add_argument("--only", default="", help="comma-separated regions still filled, e.g. kpop,vpop")
    n.add_argument("--total", type=int, default=0, help="stop at this many songs in the catalogue")
    v = sub.add_parser("vpop")
    v.add_argument("--workers", type=int, default=2)
    sub.add_parser("relabel")
    args = ap.parse_args()
    LIMIT.gap = 1.0 / args.rate
    if args.cmd == "catalog":
        catalog(args.min_listeners, args.workers)
    elif args.cmd == "newcat":
        newcat(args.workers, only=set(filter(None, args.only.split(","))) or None, total_cap=args.total or None)
    elif args.cmd == "vpop":
        vpop_topup(args.workers)
    elif args.cmd == "relabel":
        relabel()


if __name__ == "__main__":
    main()
