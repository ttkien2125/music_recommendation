"""Real API for the demo app — contract docs/app/API.md, same as scripts/app/mock_server.py.

Needs the repo's .venv and cache/app_model.pkl (build: .venv\\Scripts\\python -m scripts.app.recommender).
Standard library HTTP server, no extra dependency. Feedback is appended to md/results/online_feedback.jsonl.

Run (from the repo root):
    .venv\\Scripts\\python -m scripts.app.api_server            # http://localhost:8000
    .venv\\Scripts\\python -m scripts.app.api_server --port 8001
"""

import argparse
import json
import random
import time
import uuid
from http.server import BaseHTTPRequestHandler
from threading import Lock
from urllib.parse import parse_qs, urlparse

import numpy as np

from scripts.app.mock_server import ApiError, DualStackServer, int_arg, team_draft
from scripts.app.recommender import load
from scripts.bench.data import ROOT

SAMPLE_USERS_FILE = ROOT / "docs" / "app" / "mock" / "users.json"
FEEDBACK_LOG = ROOT / "md" / "results" / "online_feedback.jsonl"
LISTEN_LOG = ROOT / "md" / "results" / "online_listen.jsonl"      # play / progress / end events (tester, seconds)

REC = None
SAMPLE_USERS = []
LOCK = Lock()     # numpy/implicit calls are not re-entrant-safe enough to share one model across threads


def user_info(user_id):
    u = REC.user_code[user_id]
    lo, hi = REC.user_start[u], REC.user_start[u + 1]
    items, artists = REC.ev_item[lo:hi], REC.ev_artist[lo:hi]
    top = np.bincount(artists, minlength=REC.n_artists).argsort()[::-1][:5]
    return {"user_id": user_id, "listening_events": int(hi - lo), "distinct_songs": int(len(np.unique(items))),
            "first_played_at": str(np.datetime_as_string(REC.ev_ts[lo], unit="s")),
            "last_played_at": str(np.datetime_as_string(REC.ev_ts[hi - 1], unit="s")),
            "top_artists": [str(REC.artist_name[a]) for a in top]}


def check_song_ids(ids, name):
    if not isinstance(ids, list) or not all(isinstance(x, int) for x in ids):
        raise ApiError(400, "INVALID_INPUT", f"'{name}' phải là danh sách song_id (số nguyên)")
    bad = [x for x in ids if not 0 <= x < REC.n_items]
    if bad:
        raise ApiError(400, "INVALID_INPUT", f"song_id không tồn tại: {bad[:3]}")


def recommend(body):
    mode = body.get("mode", "accurate")
    k = body.get("k", 10)
    session = body.get("session", [])
    if mode not in ("accurate", "explore", "interleave"):
        raise ApiError(400, "INVALID_INPUT", "'mode' phải là 'accurate', 'explore' hoặc 'interleave'")
    if not isinstance(k, int) or not 1 <= k <= 50:
        raise ApiError(400, "INVALID_INPUT", "'k' phải là số nguyên 1–50")
    check_song_ids(session, "session")          # any length: the model uses the last MAX_SESSION songs
    disliked = body.get("disliked", [])
    check_song_ids(disliked, "disliked")
    user_id, seeds = body.get("user_id"), body.get("seeds")
    if bool(user_id) == bool(seeds):
        raise ApiError(400, "INVALID_INPUT", "Gửi đúng một trong hai: 'user_id' hoặc 'seeds'")
    seed_artists = ()
    if user_id:
        if user_id not in REC.user_code:
            raise ApiError(404, "USER_NOT_FOUND", f"Không có user '{user_id}'")
        req, p = REC.user_request(user_id, session)
        source = "user"
    else:
        a_ids, s_ids = seeds.get("artist_ids", []), seeds.get("song_ids", [])
        if not isinstance(a_ids, list) or not all(isinstance(a, int) and 0 <= a < REC.n_artists for a in a_ids):
            raise ApiError(400, "INVALID_INPUT", "'seeds.artist_ids' phải là danh sách artist_id hợp lệ")
        check_song_ids(s_ids, "seeds.song_ids")
        if not a_ids and not s_ids:
            raise ApiError(400, "INVALID_INPUT", "'seeds' cần ít nhất 1 nghệ sĩ hoặc 1 bài")
        req, p = REC.cold_request(a_ids, s_ids, session)
        seed_artists = tuple(a_ids) + tuple(int(REC.item_artist[s]) for s in s_ids)
        source = "cold_start"
    req.exclude = np.unique(np.concatenate([req.exclude, np.asarray(disliked, np.int64)]))
    request_id = uuid.uuid4().hex[:12]
    if mode == "interleave":
        a = REC.recommend(req, p, k, "accurate", seed_artists)
        b = REC.recommend(req, p, k, "explore", seed_artists)
        items = team_draft(a, b, k, random.Random(request_id))
    else:
        items = REC.recommend(req, p, k, mode, seed_artists)
    return {"request_id": request_id, "source": source, "user_id": user_id or None, "mode": mode,
            "session": [REC.song(i) for i in session], "items": items}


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
                return self._send(200, {"status": "ok", "backend": "model"})
            if method == "GET" and p == ["users"]:
                return self._send(200, {"users": SAMPLE_USERS})
            if method == "GET" and len(p) == 3 and p[0] == "users" and p[2] == "history":
                if p[1] not in REC.user_code:
                    raise ApiError(404, "USER_NOT_FOUND", f"Không có user '{p[1]}'")
                return self._send(200, {"user_id": p[1], "events": REC.history(p[1], int_arg(qs, "limit", 50, 1, 200))})
            if method == "GET" and p == ["artists"]:
                return self._send(200, {"artists": REC.search_artists(qs.get("q", [""])[0],
                                                                      int_arg(qs, "limit", 20, 1, 100))})
            if method == "GET" and p == ["songs"]:
                return self._send(200, {"songs": REC.search_songs(qs.get("q", [""])[0],
                                                                  int_arg(qs, "limit", 20, 1, 100))})
            if method == "POST" and p == ["listen"]:
                n = int(self.headers.get("Content-Length", 0))
                try:
                    body = json.loads(self.rfile.read(n) or b"{}")
                except json.JSONDecodeError:
                    raise ApiError(400, "INVALID_JSON", "Body không phải JSON hợp lệ")
                if not isinstance(body.get("song_id"), int) or not 0 <= body["song_id"] < REC.n_items:
                    raise ApiError(400, "INVALID_INPUT", "'song_id' không hợp lệ")
                if body.get("event") not in ("play", "progress", "end"):
                    raise ApiError(400, "INVALID_INPUT", "'event' phải là 'play', 'progress' hoặc 'end'")
                body["received_at"] = time.strftime("%Y-%m-%dT%H:%M:%S")
                with LOCK, LISTEN_LOG.open("a", encoding="utf-8") as fh:
                    fh.write(json.dumps(body, ensure_ascii=False) + "\n")
                return self._send(200, {"ok": True})
            if method == "POST" and p in (["recommend"], ["feedback"]):
                n = int(self.headers.get("Content-Length", 0))
                try:
                    body = json.loads(self.rfile.read(n) or b"{}")
                except json.JSONDecodeError:
                    raise ApiError(400, "INVALID_JSON", "Body không phải JSON hợp lệ")
                if p == ["recommend"]:
                    with LOCK:
                        return self._send(200, recommend(body))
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

    def do_GET(self):
        self._handle("GET")

    def do_POST(self):
        self._handle("POST")


def main():
    global REC, SAMPLE_USERS
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8000)
    args = ap.parse_args()
    t0 = time.time()
    REC = load()
    ids = [u["user_id"] for u in json.loads(SAMPLE_USERS_FILE.read_text(encoding="utf-8"))["users"]]
    SAMPLE_USERS = [user_info(u) for u in ids]
    print(f"Model loaded in {time.time() - t0:.0f}s. API: http://localhost:{args.port}/api/health  (Ctrl+C để dừng)",
          flush=True)
    DualStackServer(("::", args.port), Handler).serve_forever()


if __name__ == "__main__":
    main()
