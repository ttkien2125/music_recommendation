"""Build mock data for the demo app (docs/app/mock/*.json) from the real dataset.

The mock lets the frontend be built before the real API exists. Song/artist names, user
histories and listener counts are real; recommendation lists and scores are NOT model output
(rule-based placeholders: unheard songs of known artists / of co-listened artists).

Run:
    .venv\\Scripts\\python -m scripts.app.make_mock
"""

import json
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
import scipy.sparse as sp

from scripts.bench.data import ROOT, load_dataset, read_raw

OUT = ROOT / "docs" / "app" / "mock"
N_ARTISTS = 300          # artists offered in the cold-start form
TRACKS_PER_ARTIST = 10
N_RELATED = 10
HISTORY_LEN = 50
K = 10


def display_names(ds):
    """Most frequent original spelling for each lower-cased artist / 'artist||track' key."""
    raw = read_raw()
    a = raw["artist_name"].str.strip()
    t = raw["track_name"].str.strip()
    keep = (raw["user_id"].str.strip() != "") & (a != "") & (t != "")
    a, t = a[keep], t[keep]
    df = pd.DataFrame({"a": a, "t": t, "ak": a.str.lower(), "tk": t.str.lower()})
    art = df.groupby(["ak", "a"]).size().reset_index(name="n").sort_values("n").drop_duplicates("ak", keep="last")
    art_name = dict(zip(art["ak"], art["a"]))
    trk = (df.groupby(["ak", "tk", "t"]).size().reset_index(name="n").sort_values("n")
           .drop_duplicates(["ak", "tk"], keep="last"))
    trk_name = {f"{r.ak}||{r.tk}": r.t for r in trk.itertuples()}
    return art_name, trk_name


def main():
    ds = load_dataset()
    ev = ds.ev
    print("dataset loaded:", len(ev), "events")
    art_name, trk_name = display_names(ds)

    def song(i):
        key = ds.items[i]
        ak = key.split("||", 1)[0]
        return {"song_id": int(i), "track": trk_name.get(key, key.split("||", 1)[1]),
                "artist": art_name.get(ak, ak)}

    # listeners per song / artist (whole log: mock only, the real API uses learning data)
    ui = sp.csr_matrix((np.ones(len(ev)), (ev["user"], ev["item"])), shape=(ds.n_users, ds.n_items))
    ui.data[:] = 1
    ua = sp.csr_matrix((np.ones(len(ev)), (ev["user"], ev["artist"])), shape=(ds.n_users, ds.n_artists))
    ua.data[:] = 1
    ua = ua.tocsr()
    song_listeners = np.asarray(ui.sum(0)).ravel()
    artist_listeners = np.asarray(ua.sum(0)).ravel()
    plays = np.bincount(ev["item"], minlength=ds.n_items)

    # top tracks per artist (by plays)
    order = np.lexsort((-plays, ds.item_artist))
    top_tracks = {}
    starts = np.searchsorted(ds.item_artist[order], np.arange(ds.n_artists + 1))
    def tracks_of(a, n):
        if a not in top_tracks:
            top_tracks[a] = order[starts[a]:starts[a + 1]][:50]
        return top_tracks[a][:n]

    co = (ua.T @ ua).tocsr()   # artist x artist co-listening (users)

    def related(a, n=N_RELATED):
        row = co.getrow(a)
        idx, val = row.indices, row.data
        m = idx != a
        idx, val = idx[m], val[m] / np.sqrt(artist_listeners[idx[m]] + 1)
        return [int(x) for x in idx[np.argsort(-val)][:n]]

    # ---- artists for the cold-start form
    top_art = np.argsort(-artist_listeners)[:N_ARTISTS]
    artists = []
    for a in top_art:
        artists.append({
            "artist": art_name.get(ds.artists[a], ds.artists[a]),
            "artist_id": int(a),
            "listeners": int(artist_listeners[a]),
            "top_tracks": [dict(song(i), listeners=int(song_listeners[i])) for i in tracks_of(a, TRACKS_PER_ARTIST)],
            "related_artist_ids": related(a),
        })
    related_needed = {r for x in artists for r in x["related_artist_ids"]} - set(int(a) for a in top_art)
    extra_tracks = {int(a): [dict(song(i), listeners=int(song_listeners[i])) for i in tracks_of(a, TRACKS_PER_ARTIST)]
                    for a in related_needed}
    extra_names = {int(a): art_name.get(ds.artists[a], ds.artists[a]) for a in related_needed}

    # ---- sample users: spread over activity levels
    n_ev = np.diff(ds.user_start)
    qs = np.quantile(n_ev, [0.1, 0.25, 0.4, 0.5, 0.6, 0.75, 0.9, 0.98])
    sample = []
    for q in qs:
        u = int(np.argmin(np.abs(n_ev - q) + np.isin(np.arange(ds.n_users), sample) * 1e9))
        sample.append(u)

    users, histories, recs = [], {}, {}
    for u in sample:
        blk = ev.iloc[ds.user_start[u]:ds.user_start[u + 1]]
        heard = set(blk["item"].tolist())
        heard_art = Counter(blk["artist"].tolist())
        uid = str(ds.users[u])
        users.append({
            "user_id": uid,
            "listening_events": int(len(blk)),
            "distinct_songs": int(len(heard)),
            "first_played_at": pd.Timestamp(blk["ts"].iloc[0]).isoformat(),
            "last_played_at": pd.Timestamp(blk["ts"].iloc[-1]).isoformat(),
            "top_artists": [art_name.get(ds.artists[a], ds.artists[a]) for a, _ in heard_art.most_common(5)],
        })
        last = blk.iloc[::-1].head(HISTORY_LEN)
        histories[uid] = [dict(song(r.item), played_at=pd.Timestamp(r.ts).isoformat(), session_id=int(r.sess))
                          for r in last.itertuples()]
        last_sess = blk[blk["sess"] == blk["sess"].iloc[-1]]
        prefix = last_sess["item"].tolist()[:3]

        def pick_known(art_counts, n):
            out = []
            for a, cnt in art_counts:
                for i in tracks_of(a, 50):
                    if i not in heard and i not in {x[0] for x in out}:
                        out.append((int(i), a, cnt))
                        break
                if len(out) >= n:
                    break
            if len(out) < n:   # second pass: more songs per artist
                for a, cnt in art_counts:
                    for i in tracks_of(a, 50):
                        if i not in heard and i not in {x[0] for x in out}:
                            out.append((int(i), a, cnt))
                            if len(out) >= n:
                                break
                    if len(out) >= n:
                        break
            return out[:n]

        def pick_explore(seed_artists, n):
            out, seen_a = [], set(heard_art)
            for a in seed_artists:
                for r in related(a, 30):
                    if r in seen_a:
                        continue
                    seen_a.add(r)
                    for i in tracks_of(r, 5):
                        if i not in heard:
                            out.append((int(i), r, a))
                            break
                    if len(out) >= n:
                        return out
            return out[:n]

        def items_known(lst, reason):
            res = []
            for rank, (i, a, cnt) in enumerate(lst, 1):
                res.append(dict(song(i), rank=rank, score=round(1 - 0.05 * rank, 3), known_artist=True,
                                reasons=[{"type": "artist", "text": reason(a, cnt)}]))
            return res

        def items_explore(lst):
            res = []
            for rank, (i, r, a) in enumerate(lst, 1):
                res.append(dict(song(i), rank=rank, score=round(0.9 - 0.05 * rank, 3), known_artist=False,
                                reasons=[{"type": "session",
                                          "text": f"Người nghe {art_name.get(ds.artists[a], ds.artists[a])} "
                                                  f"cũng hay nghe {art_name.get(ds.artists[r], ds.artists[r])}"}]))
            return res

        top_known = heard_art.most_common(20)
        prefix_art = Counter(ds.item_artist[prefix].tolist()).most_common()
        prefix_counts = [(a, heard_art.get(a, 0)) for a, _ in prefix_art] + top_known
        prefix_set = {a for a, _ in prefix_art}

        def reason_b(a, c):
            name = art_name.get(ds.artists[a], ds.artists[a])
            if a in prefix_set:
                return f"Cùng nghệ sĩ với bài bạn vừa nghe trong phiên: {name}"
            return f"Bạn đã nghe {c} lượt của {name}"

        recs[uid] = {
            "default_session_prefix": [song(i) for i in prefix],
            "A": {
                "accurate": items_known(pick_known(top_known, K),
                                        lambda a, c: f"Bạn đã nghe {c} lượt của {art_name.get(ds.artists[a], ds.artists[a])}"),
                "explore": items_explore(pick_explore([a for a, _ in top_known], K)),
            },
            "B": {
                "accurate": items_known(pick_known(prefix_counts, K), reason_b),
                "explore": items_explore(pick_explore([a for a, _ in prefix_art] + [a for a, _ in top_known], K)),
            },
        }

    # ---- searchable songs: form artists' top tracks + everything shown for sample users
    pool = {}
    for x in artists:
        for t in x["top_tracks"]:
            pool[t["song_id"]] = t
    for lst in extra_tracks.values():
        for t in lst:
            pool[t["song_id"]] = t
    for uid in histories:
        for h in histories[uid]:
            pool.setdefault(h["song_id"], dict(song(h["song_id"]), listeners=int(song_listeners[h["song_id"]])))
    songs = sorted(pool.values(), key=lambda s: -s["listeners"])

    OUT.mkdir(parents=True, exist_ok=True)
    files = {
        "users.json": {"users": users},
        "histories.json": histories,
        "artists.json": {"artists": artists, "extra_tracks": extra_tracks, "extra_names": extra_names},
        "songs.json": {"songs": songs},
        "recommendations.json": recs,
    }
    for name, obj in files.items():
        (OUT / name).write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8")
        print(name, (OUT / name).stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
