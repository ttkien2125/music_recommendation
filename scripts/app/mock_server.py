"""Mock API for the demo app — same contract as the real API (docs/app/API.md).

Needs only Python 3.9+ (standard library). Data: docs/app/mock/*.json.
Recommendation lists are placeholders, NOT model output; names and histories are real.

Run (from the repo root):
    python scripts/app/mock_server.py            # http://localhost:8000
    python scripts/app/mock_server.py --port 8001
"""

import argparse
import contextlib
import json
import random
import socket
import threading
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

MOCK = Path(__file__).resolve().parents[2] / "docs" / "app" / "mock"


def load(name):
    return json.loads((MOCK / name).read_text(encoding="utf-8"))


USERS = load("users.json")["users"]
USER_IDS = {u["user_id"] for u in USERS}
HISTORIES = load("histories.json")
RECS = load("recommendations.json")
_A = load("artists.json")
ARTISTS = _A["artists"]
ARTIST_BY_ID = {a["artist_id"]: a for a in ARTISTS}
EXTRA_TRACKS = {int(k): v for k, v in _A["extra_tracks"].items()}
EXTRA_NAMES = {int(k): v for k, v in _A["extra_names"].items()}
ARTIST_ID_BY_NAME = {a["artist"]: a["artist_id"] for a in ARTISTS}
ARTIST_ID_BY_NAME.update({v: k for k, v in EXTRA_NAMES.items()})
SONGS = load("songs.json")["songs"]
SONG_BY_ID = {s["song_id"]: s for s in SONGS}
FEEDBACK_LOG = MOCK.parent / "feedback_mock.jsonl"


class DualStackServer(ThreadingHTTPServer):
    """Listens on IPv6 and IPv4. On Windows, 'localhost' tries IPv6 first: an IPv4-only server
    makes every request from a browser wait ~2 s before falling back."""
    address_family = socket.AF_INET6
    # Python's default backlog is 5: with ~30 testers, and the app asking 10 covers at once, connections beyond it are
    # refused (the vite proxy answers 502).
    request_queue_size = 128
    daemon_threads = True

    def server_bind(self):
        with contextlib.suppress(Exception):
            self.socket.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 0)
        return super().server_bind()


class ApiError(Exception):
    def __init__(self, status, code, message):
        super().__init__(message)
        self.status, self.code, self.message = status, code, message


def song_out(s):
    return {"song_id": s["song_id"], "track": s["track"], "artist": s["artist"]}


def artist_name(a):
    return ARTIST_BY_ID[a]["artist"] if a in ARTIST_BY_ID else EXTRA_NAMES.get(a, str(a))


def tracks_of(a):
    return ARTIST_BY_ID[a]["top_tracks"] if a in ARTIST_BY_ID else EXTRA_TRACKS.get(a, [])


def related_of(a):
    return ARTIST_BY_ID[a]["related_artist_ids"] if a in ARTIST_BY_ID else []


def int_arg(qs, name, default, lo, hi):
    try:
        v = int(qs.get(name, [default])[0])
    except ValueError:
        raise ApiError(400, "INVALID_INPUT", f"'{name}' phải là số nguyên")
    return max(lo, min(hi, v))


def search(items, key, q, limit):
    q = q.strip().lower()
    hits = [x for x in items if q in key(x).lower()] if q else list(items)
    starts = [x for x in hits if key(x).lower().startswith(q)]
    rest = [x for x in hits if not key(x).lower().startswith(q)]
    return (starts + rest)[:limit]


def _session_items(a_ids, exclude, mode, k, why_known, skip_artists=()):
    """Songs driven by a list of artists: their top tracks (accurate) or related artists (explore)."""
    items, used = [], set(exclude)
    if mode == "accurate":
        lists = [(a, [t for t in tracks_of(a) if t["song_id"] not in used]) for a in a_ids]
        depth = 0
        while len(items) < k and any(depth < len(l) for _, l in lists):
            for a, l in lists:
                if depth < len(l) and len(items) < k and l[depth]["song_id"] not in used:
                    used.add(l[depth]["song_id"])
                    items.append(dict(song_out(l[depth]), known_artist=True,
                                      reasons=[{"type": "artist", "text": why_known(a)}]))
            depth += 1
    else:
        seen = set(a_ids) | set(skip_artists)
        for a in a_ids:
            for r in related_of(a):
                if r in seen or not tracks_of(r):
                    continue
                seen.add(r)
                t = tracks_of(r)[0]
                if t["song_id"] in used:
                    continue
                used.add(t["song_id"])
                items.append(dict(song_out(t), known_artist=False, reasons=[
                    {"type": "session", "text": f"Người nghe {artist_name(a)} cũng hay nghe {artist_name(r)}"}]))
    return items[:k]


def _artists_of(song_ids):
    out = []
    for s in song_ids:
        if s in SONG_BY_ID:
            a = ARTIST_ID_BY_NAME.get(SONG_BY_ID[s]["artist"])
            if a is not None and a not in out:
                out.append(a)
    return out


# cover / release_date / region / cold: only new-catalogue songs have them, so in the pilot's mixed list (5 + 2 + 3)
# they would single out the new songs (and a cover draws likes by itself); so would artist_id and catalog;
# slot: the kind of place.
BLIND_FIELDS = ("reasons", "known_artist", "discover", "score", "slot", "cover", "release_date", "region", "cold",
                "artist_id", "catalog")


def blind(out):
    """Pilot (mode = pilot or interleave): drop every per-song field that could tell a tester which mode, list or
    kind of place a song came from (reasons such as "X giống Y", the new-artist flag, scores, covers), and the
    tester's design. The server logs them before this."""
    if out.pop("pilot", False):
        out["mode"] = "pilot"
        for it in out.get("items", []):          # list = arm / slot / model-popular; the analysis reads the log
            it.pop("list", None)
    elif out.get("mode") != "interleave":
        return out
    # also the echo of the session: a new-catalogue song picked with + would come back with catalog / cover
    for it in out.get("items", []) + out.get("shelf", []) + [s for s in out.get("session", []) if isinstance(s, dict)]:
        for f in BLIND_FIELDS:
            it.pop(f, None)
    return out


def team_draft(a, b, k, rng):
    """Team-draft interleaving (Radlinski et al. 2008): each round a coin decides which list picks first;
    each list adds its best song not yet taken. Every item is tagged with the list that contributed it."""
    out, taken, ia, ib = [], set(), 0, 0
    while len(out) < k and (ia < len(a) or ib < len(b)):
        order = (("accurate", a), ("explore", b)) if rng.random() < 0.5 else (("explore", b), ("accurate", a))
        for name, lst in order:
            if len(out) >= k:
                break
            i = ia if name == "accurate" else ib
            while i < len(lst) and lst[i]["song_id"] in taken:
                i += 1
            if i < len(lst):
                taken.add(lst[i]["song_id"])
                out.append(dict(lst[i], list=name))
                i += 1
            if name == "accurate":
                ia = i
            else:
                ib = i
    for rank, it in enumerate(out, 1):
        it["rank"] = rank
    return out


TESTER_LOCK = threading.Lock()
_TESTERS = []


def _testers():
    """Tester names, in memory only (the real API keeps them in a file)."""
    if not _TESTERS:
        from scripts.app.testers import Testers   # imported here: testers imports this module
        _TESTERS.append(Testers())
    return _TESTERS[0]


def recommend(body):
    mode = body.get("mode", "accurate")
    if mode == "pilot":                         # as the real API: the tester's design ("mix", or an older A/B arm)
        with TESTER_LOCK:
            _testers().arm(body.get("tester"))     # checks registration; every tester gets 5 + 2 + 3
            arm = "mix"
        if arm == "mix":                        # 5 + 2 + 3; the mock has no new catalogue: the 3 "new" are stand-ins
            a = recommend({**body, "mode": "accurate"})
            b = recommend({**body, "mode": "explore"})
            items = [{**x, "slot": "main", "list": "main"} for x in a["items"][:5]]
            taken = {x["song_id"] for x in items}
            rest = [x for x in b["items"] if x["song_id"] not in taken]
            items += [{**x, "slot": "discover", "list": "discover", "discover": True} for x in rest[:2]]
            items += [{**x, "slot": "new", "list": "model", "catalog": "new"}
                      for i, x in enumerate(rest[2:5])]
            out = {**a, "mode": "mix", "items": items}
        else:
            out = recommend({**body, "mode": arm})
            for it in out["items"]:
                it["list"] = arm
        random.Random(out["request_id"] + "p").shuffle(out["items"])     # as the real API: random order
        for rank, it in enumerate(out["items"], 1):
            it["rank"] = rank
        return {**out, "pilot": True}
    if mode == "interleave":
        k = body.get("k", 10)
        a = recommend({**body, "mode": "accurate"})
        b = recommend({**body, "mode": "explore"})
        rng = random.Random(a["request_id"])
        return {**a, "mode": "interleave", "items": team_draft(a["items"], b["items"], k, rng)}
    if mode == "balanced":                      # as the real API: 7 songs of the main list, then 3 of explore
        k = body.get("k", 10)
        a = recommend({**body, "mode": "accurate"})
        b = recommend({**body, "mode": "explore"})
        keep = a["items"][:max(k - 3, 0)]
        taken = {x["song_id"] for x in keep}
        extra = [{**x, "discover": True} for x in b["items"] if x["song_id"] not in taken][:k - len(keep)]
        items = keep + extra
        for rank, it in enumerate(items, 1):
            it["rank"], it["score"] = rank, round(1 - 0.05 * rank, 3)
        return {**a, "mode": "balanced", "items": items}
    k = body.get("k", 10)
    session = body.get("session", [])
    if mode not in ("accurate", "explore"):
        raise ApiError(400, "INVALID_INPUT", "'mode' phải là 'accurate', 'balanced', 'explore' hoặc 'interleave'")
    if not isinstance(k, int) or not 1 <= k <= 50:
        raise ApiError(400, "INVALID_INPUT", "'k' phải là số nguyên 1–50")
    if not isinstance(session, list) or not all(isinstance(x, int) for x in session):
        raise ApiError(400, "INVALID_INPUT", "'session' phải là danh sách song_id (số nguyên)")
    session = session[-9:]                      # as the real API: the last 9 songs are the current session
    user_id, seeds = body.get("user_id"), body.get("seeds")
    if bool(user_id) == bool(seeds):
        raise ApiError(400, "INVALID_INPUT", "Gửi đúng một trong hai: 'user_id' hoặc 'seeds'")
    out = {"request_id": uuid.uuid4().hex[:12], "mode": mode, "mock": True,
           "session": [song_out(SONG_BY_ID[i]) if i in SONG_BY_ID else {"song_id": i, "track": "?", "artist": "?"}
                       for i in session]}
    sess_art = _artists_of(session)

    if user_id:
        if user_id not in USER_IDS:
            raise ApiError(404, "USER_NOT_FOUND", f"Không có user '{user_id}'")
        base = RECS[user_id]["A"][mode]
        items = _session_items(sess_art, session, mode, k,
                               lambda a: f"Cùng nghệ sĩ với bài bạn vừa nghe trong phiên: {artist_name(a)}")
        taken = {x["song_id"] for x in items} | set(session)
        items += [dict(x) for x in base if x["song_id"] not in taken][:k - len(items)]
        source = "user"
    else:
        a_ids = [int(a) for a in seeds.get("artist_ids", [])]
        s_ids = [int(s) for s in seeds.get("song_ids", [])]
        if not a_ids and not s_ids:
            raise ApiError(400, "INVALID_INPUT", "'seeds' cần ít nhất 1 nghệ sĩ hoặc 1 bài")
        seed_all = a_ids + _artists_of(s_ids)
        items = _session_items(sess_art, set(session) | set(s_ids), mode, k,
                               lambda a: f"Cùng nghệ sĩ với bài bạn vừa nghe trong phiên: {artist_name(a)}",
                               skip_artists=seed_all)
        taken = {x["song_id"] for x in items} | set(session) | set(s_ids)
        seed_art = [a for a in seed_all if a not in sess_art]
        items += _session_items(seed_art, taken, mode, k - len(items),
                                lambda a: f"Bài được nghe nhiều của {artist_name(a)}, nghệ sĩ bạn đã chọn",
                                skip_artists=sess_art)
        if mode == "explore":
            items = [x for x in items if ARTIST_ID_BY_NAME.get(x["artist"]) not in set(seed_all) | set(sess_art)]
        source = "cold_start"
    items = items[:k]
    for rank, it in enumerate(items, 1):
        it["rank"], it["score"] = rank, round(1 - 0.05 * rank, 3)
    out.update(source=source, user_id=user_id or None, items=items)
    return out


class Handler(BaseHTTPRequestHandler):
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
        parts = [p for p in url.path.split("/") if p]
        try:
            if not parts or parts[0] != "api":
                raise ApiError(404, "NOT_FOUND", "Đường dẫn phải bắt đầu bằng /api")
            p = parts[1:]
            if method == "GET" and p == ["health"]:
                return self._send(200, {"status": "ok", "backend": "mock"})
            if method == "GET" and p == ["users"]:
                return self._send(200, {"users": USERS})
            if method == "GET" and len(p) == 3 and p[0] == "users" and p[2] == "history":
                if p[1] not in USER_IDS:
                    raise ApiError(404, "USER_NOT_FOUND", f"Không có user '{p[1]}'")
                limit = int_arg(qs, "limit", 50, 1, 200)
                return self._send(200, {"user_id": p[1], "events": HISTORIES[p[1]][:limit]})
            if method == "GET" and p == ["artists"]:
                limit = int_arg(qs, "limit", 20, 1, 100)
                hits = search(ARTISTS, lambda a: a["artist"], qs.get("q", [""])[0], limit)
                return self._send(200, {"artists": [{k: a[k] for k in ("artist_id", "artist", "listeners", "top_tracks")}
                                                    for a in hits]})
            if method == "GET" and p == ["songs"]:
                limit = int_arg(qs, "limit", 20, 1, 100)
                q = qs.get("q", [""])[0]
                hits = search(SONGS, lambda s: f"{s['track']} {s['artist']}", q, limit)
                return self._send(200, {"songs": hits})
            if method == "POST" and p in (["register"], ["login"]):
                n = int(self.headers.get("Content-Length", 0))
                try:
                    body = json.loads(self.rfile.read(n) or b"{}")
                except json.JSONDecodeError:
                    raise ApiError(400, "INVALID_JSON", "Body không phải JSON hợp lệ")
                with TESTER_LOCK:
                    out = _testers().register(body) if p == ["register"] else _testers().login(body)
                return self._send(201 if out["created"] else 200, out)
            if method == "POST" and p == ["survey"]:      # end-of-pilot questionnaire; kept in memory only
                from scripts.app.testers import check_survey
                n = int(self.headers.get("Content-Length", 0))
                try:
                    body = json.loads(self.rfile.read(n) or b"{}")
                except json.JSONDecodeError:
                    raise ApiError(400, "INVALID_JSON", "Body không phải JSON hợp lệ")
                if not isinstance(body, dict):
                    raise ApiError(400, "INVALID_JSON", "Body phải là một object JSON")
                row = check_survey(body)
                with TESTER_LOCK:
                    _testers().arm(row["tester"])
                return self._send(200, {"ok": True})
            if method == "POST" and p in (["recommend"], ["feedback"]):
                n = int(self.headers.get("Content-Length", 0))
                try:
                    body = json.loads(self.rfile.read(n) or b"{}")
                except json.JSONDecodeError:
                    raise ApiError(400, "INVALID_JSON", "Body không phải JSON hợp lệ")
                if p == ["recommend"]:
                    return self._send(200, blind(recommend(body)))
                for f in ("request_id", "song_id", "action"):
                    if f not in body:
                        raise ApiError(400, "INVALID_INPUT", f"Thiếu '{f}'")
                if body["action"] not in ("like", "dislike"):
                    raise ApiError(400, "INVALID_INPUT", "'action' phải là 'like' hoặc 'dislike'")
                body["received_at"] = time.strftime("%Y-%m-%dT%H:%M:%S")
                with FEEDBACK_LOG.open("a", encoding="utf-8") as fh:
                    fh.write(json.dumps(body, ensure_ascii=False) + "\n")
                return self._send(200, {"ok": True})
            raise ApiError(404, "NOT_FOUND", f"Không có {method} {url.path}")
        except ApiError as e:
            self._send(e.status, {"error": {"code": e.code, "message": e.message}})

    def do_GET(self):
        self._handle("GET")

    def do_POST(self):
        self._handle("POST")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8000)
    args = ap.parse_args()
    print(f"Mock API: http://localhost:{args.port}/api/health  (Ctrl+C để dừng)")
    DualStackServer(("::", args.port), Handler).serve_forever()


if __name__ == "__main__":
    main()
