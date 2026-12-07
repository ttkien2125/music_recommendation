"""Online recommender for the demo app: the locked hybrid of md/results/step7_params.json, scored for one
request (history + current session of 0–9 songs, or cold-start seeds) instead of a batch of benchmark queries.

score(u, i) is exactly scripts/bench/hybrid.Hybrid.score (checked by scripts/app/check_equivalence.py):
    als_w · z(u_t·v_i) + art_w · log(aff(artist(i)) + 1e-5) + knn_w · Σ_ctx sim(j, i) + mk_w · log(1 + T[last, i])
    u_t = (1-λ)(1-γ)… as in Hybrid.user_vectors; aff = hist + art_recent·recent sessions + art_prefix·current session
Session length 0 uses the parameters of scenario A, 1–9 those of scenario B (decision 05/12/2026).

v2 (07/12/2026): + Deezer similar artists (beta, art_eps) + genre profile (gen_w) + at most max_per_artist songs per
artist; cold-start users (form) get their own parameters (Acold/Bcold, md/results/v2_params.json). Sessions have no
length limit: the last MAX_SESSION songs are the current session, older songs of the session join the history.
Form answers: a chosen artist = its SEED_TRACKS_PER_ARTIST top songs heard once, a chosen song = heard w_song times;
the seeds are the history and the last session (scripts/bench/cold.py). Needs cache/v2_signals.npz.

The app model learns on the WHOLE log (train + val + test) with the locked hyper-parameters: it is the deployed
model, not the benchmark one; benchmark numbers come from scripts/run_experiments.py only.

Build once (≈ 3–5 min, writes cache/app_model.pkl):
    .venv\\Scripts\\python -m scripts.app.recommender
"""

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import json
import pickle
import time
from dataclasses import dataclass, field

import numpy as np
import pandas as pd
import scipy.sparse as sp

from scripts.bench.data import CACHE_DIR, N_SLOTS, ROOT, estimate_utc_offset, load_dataset
from scripts.bench.hybrid import DEFAULTS, _z, artist_terms, session_structures, signals
from scripts.bench.models import ALS, make_context

MODEL_FILE = CACHE_DIR / "app_model.pkl"
PARAMS_FILE = ROOT / "md" / "results" / "step7_params.json"
V2_PARAMS_FILE = ROOT / "md" / "results" / "v2_params.json"
BASE_ALS = dict(factors=64, reg=0.01, alpha=10)
SEED_TRACKS_PER_ARTIST = 5     # cold start: a chosen artist counts as having heard its top tracks
EXPLORE_MAX_KNOWN = 2          # explore mode: at most this many songs of known artists in the top-k (chosen on validation,
                               # scripts/explore_curve.py) and at most one song per new artist
MAX_SESSION = 9
DISCOVER = 3                   # "balanced" mode: the last DISCOVER of the k places go to artists the user does not know,
                               # chosen with the similar-artist / genre knobs of Acold (decision 07/12, "7 + 3";
                               # cost and gain on validation: md/results/discover_slots.json)
DISCOVER_KEYS = ("beta", "art_eps", "gen_w", "gen_var")
# modes (decision 07/12): accurate = the locked v2 list (10 + 0); balanced = 7 + 3 (similar artists);
# explore = 2 + 8 (similar artists); explore_popular (API only) = 2 + 8 with the new artists ranked by the main score
EXPLORE_SIMILAR = True         # explore mode = "2 + 8": first EXPLORE_MAX_KNOWN songs of the main list + the best songs
                               # of unknown artists by the similar-artist score (same as the DISCOVER places);
                               # False = explore as chosen on 06/12 (new artists ranked by the main score)


@dataclass
class Request:
    """Everything the scorer reads for one recommendation. Arrays hold item / artist codes."""
    hist_items: np.ndarray                 # listening history before the current session (oldest first)
    hist_artists: np.ndarray
    hist_slots: np.ndarray                 # slot×weekend code per history row, or None (no D5)
    recent_items: np.ndarray               # rows of the N sessions before the current one
    recent_artists: np.ndarray
    session_items: np.ndarray              # current session (0–9 songs, in order)
    session_artists: np.ndarray
    user_vec: np.ndarray                   # long-term ALS vector (learned, or folded in for cold start)
    query_slot: int = None                 # slot×weekend code of the prediction time, None = no D5
    exclude: np.ndarray = field(default_factory=lambda: np.zeros(0, np.int64))
    session_slots: np.ndarray = None       # slot code per session song (default: query_slot)
    markov_from_history: bool = True       # empty session: Markov from the last history song (False for form users)
    seed_items: np.ndarray = None          # form users: weighted seed songs (fold-in, history, last session)


class Recommender:
    def __init__(self, obj):
        self.__dict__.update(obj)
        self.n_items = len(self.item_artist)
        self.n_artists = len(self.artist_name)
        self.user_code = {u: i for i, u in enumerate(self.users)}
        self._track_lc = np.char.lower(self.track_name.astype(str))
        self._artist_lc = np.char.lower(self.artist_name.astype(str))
        self._song_text = np.char.add(np.char.add(self._track_lc, " "), self._artist_lc[self.item_artist])

    # ------------------------------------------------------------------ scoring (= Hybrid.score)

    def score(self, r: Request, p):
        p = {**DEFAULTS, **p}
        NI, NA = self.n_items, self.n_artists
        ctx_items = np.concatenate([r.session_items, r.recent_items]).astype(np.int64)
        ctx = sp.csr_matrix((np.ones(len(ctx_items), np.float32), (np.zeros(len(ctx_items), int), ctx_items)),
                            shape=(1, NI))
        ctx.sum_duplicates()
        U = r.user_vec[None, :].astype(np.float32)
        if p["lam"] > 0:
            U = (1 - p["lam"]) * U + p["lam"] * self.als.fold_in(ctx)
        if p["gamma"] > 0 and r.query_slot is not None and r.hist_slots is not None:
            items_all = np.concatenate([r.hist_items, r.session_items]).astype(np.int64)
            sess_slots = (np.full(len(r.session_items), r.query_slot) if r.session_slots is None
                          else r.session_slots)
            slots_all = np.concatenate([r.hist_slots, sess_slots])
            sel = items_all[slots_all == r.query_slot]
            slot = sp.csr_matrix((np.ones(len(sel), np.float32), (np.zeros(len(sel), int), sel)), shape=(1, NI))
            slot.sum_duplicates()
            U = (1 - p["gamma"]) * U + p["gamma"] * self.als.fold_in(slot)
        parts = {}
        s = np.zeros((1, NI), np.float32)
        if p["als_w"]:
            a = U @ self.als.V.T
            a = _z(a, self.has)
            a[:, ~self.has] = a[:, self.has].min(axis=1, keepdims=True)
            parts["als"] = p["als_w"] * a[0]
            s += p["als_w"] * a
        if p["art_w"] or p["gen_w"]:
            hist_a = np.concatenate([r.hist_artists, r.session_artists]).astype(np.int64)
            aff = (_dist(hist_a, NA) + p["art_recent"] * _dist(r.recent_artists, NA)
                   + p["art_prefix"] * _dist(r.session_artists, NA))
            t_art = artist_terms(aff[None, :], {**p, "gen_w": 0.0})[0]
            t_gen = artist_terms(aff[None, :], {**p, "art_w": 0.0})[0]
            s += (t_art + t_gen)[self.item_artist]
            if p["art_w"]:
                parts["art"] = (t_art - p["art_w"] * np.log(p["art_eps"]))[self.item_artist]   # gain over never heard
            if p["gen_w"]:
                parts["gen"] = t_gen[self.item_artist]
            parts["aff"] = aff
        if p["knn_w"]:
            b = ctx.copy()
            b.data[:] = 1
            k = (b @ self.KNN).toarray()
            parts["knn"] = p["knn_w"] * k[0]
            s += p["knn_w"] * k
        last = (r.session_items[-1] if len(r.session_items) else
                (r.hist_items[-1] if len(r.hist_items) and r.markov_from_history else -1))
        if p["mk_w"] and last >= 0:
            m = self.TR.getrow(int(last)).toarray()
            parts["mk"] = p["mk_w"] * np.log1p(m[0])
            s += p["mk_w"] * np.log1p(m)
        uses_artist = p["delta"] > 0 or p["art_w"] > 0 or p["cfart_w"] > 0 or p["gen_w"] > 0
        scorable = self.has | (uses_artist & self.art_has[self.item_artist])
        s[:, ~scorable] = -np.inf
        return s[0], parts, int(last)

    # ------------------------------------------------------------------ requests

    def params_for(self, session_len, cold=False):
        key = ("A" if session_len == 0 else "B") + ("cold" if cold else "")
        return self.params.get(key) or self.params["A" if session_len == 0 else "B"]

    def user_request(self, user_id, session, now=None, n_session=None):
        """n_session: songs in the session counting those the model cannot score (new catalogue), which still say
        the session has started; their artists are added to session_artists by the caller. Default len(session)."""
        u = self.user_code[user_id]
        lo, hi = self.user_start[u], self.user_start[u + 1]
        items, artists, sess = self.ev_item[lo:hi], self.ev_artist[lo:hi], self.ev_sess[lo:hi]
        all_sess = np.asarray(session, np.int64)
        older, sess_items = all_sess[:-MAX_SESSION], all_sess[-MAX_SESSION:]
        p = self.params_for(len(all_sess) if n_session is None else n_session)
        rec = _last_sessions(sess, p.get("N", 1))
        now = pd.Timestamp.utcnow().tz_localize(None) if now is None else pd.Timestamp(now)
        q_slot = _slot_code(np.array([now.to_datetime64()]), self.offset[u])[0]
        h_items = np.concatenate([items, older])
        h_slots = np.concatenate([self.ev_slot[lo:hi], np.full(len(older), q_slot, np.int8)])
        return Request(h_items, self.item_artist[h_items], h_slots, items[rec], artists[rec], sess_items,
                       self.item_artist[sess_items], self.als.U[u], int(q_slot),
                       exclude=np.unique(np.concatenate([items, all_sess]))), p

    def cold_request(self, artist_ids, song_ids, session, n_session=None):
        all_sess = np.asarray(session, np.int64)
        older, sess_items = all_sess[:-MAX_SESSION], all_sess[-MAX_SESSION:]
        p = self.params_for(len(all_sess) if n_session is None else n_session, cold=True)
        w_song = int(round(p.get("w_song", 1)))
        seed = [t for a in artist_ids for t in self.top_tracks(a, SEED_TRACKS_PER_ARTIST).tolist()]
        seed += [s for s in song_ids for _ in range(w_song)]
        seed = np.asarray(seed, np.int64)
        counts = sp.csr_matrix((np.ones(len(seed), np.float32), (np.zeros(len(seed), int), seed)),
                               shape=(1, self.n_items))
        counts.sum_duplicates()
        user_vec = self.als.fold_in(counts)[0]
        h_items = np.concatenate([seed, older])
        return Request(h_items, self.item_artist[h_items], None, seed, self.item_artist[seed], sess_items,
                       self.item_artist[sess_items], user_vec, None,
                       exclude=np.unique(np.concatenate([np.asarray(song_ids, np.int64), all_sess])),
                       markov_from_history=False, seed_items=seed), p

    def discover_params(self, p):
        src = self.params.get("Acold", {})
        return {**p, **{key: src[key] for key in DISCOVER_KEYS if key in src}}

    def recommend(self, r: Request, p, k=10, mode="accurate", seed_artists=(), discover=None):
        """discover: places for unknown artists in accurate mode (None = 0; "balanced" = DISCOVER)."""
        if mode == "balanced":
            mode, discover = "accurate", DISCOVER if discover is None else discover
        discover = discover or 0
        s, parts, last = self.score(r, p)
        s = s.copy()
        s[r.exclude] = -np.inf
        known = np.zeros(self.n_artists, bool)
        known[np.concatenate([r.hist_artists, r.session_artists]).astype(np.int64)] = True
        known[list(seed_artists)] = True
        disc, parts2 = np.zeros(0, np.int64), None
        by_main = mode == "explore_popular"      # new artists ranked by the main score (popular new artists)
        if mode == "explore_popular" or (mode == "explore" and EXPLORE_SIMILAR and "Acold" in self.params):
            mode, discover = "accurate", k - EXPLORE_MAX_KNOWN
        if mode == "accurate" and discover > 0 and ("Acold" in self.params or by_main):
            # "7 + 3": best songs of artists the user does not know, one per artist, by the similar-artist score
            # (explore_popular: by the main score)
            s2, parts2, _ = self.score(r, p if by_main else self.discover_params(p))
            s2 = s2.copy()
            s2[r.exclude] = -np.inf
            s2[known[self.item_artist]] = -np.inf
            disc = _best_per_artist(s2, self.item_artist, discover)
            k_main = k - len(disc)
        if mode == "explore":
            # at most EXPLORE_MAX_KNOWN songs of known artists; the rest are the best songs of new artists
            known_item = known[self.item_artist]
            top_known = _top(np.where(known_item, s, -np.inf), EXPLORE_MAX_KNOWN)
            cand = _top(np.where(known_item, -np.inf, s), 50 * k)      # one song per new artist
            _, first = np.unique(self.item_artist[cand], return_index=True)
            top_new = cand[np.sort(first)][:k - len(top_known)]
            if len(top_known) + len(top_new) < k:            # not enough new artists: fill with known ones
                more = _top(np.where(known_item, s, -np.inf), k - len(top_new))
                top_known = more
            top = np.concatenate([top_known, top_new]).astype(np.int64)
            top = top[np.argsort(-s[top], kind="stable")][:k]
        elif p.get("max_per_artist"):
            from scripts.bench.evaluate import cap_per_artist
            top = cap_per_artist(_top(s, 50 * k), self.item_artist, k, int(p["max_per_artist"]))
            top = top[top >= 0]
        else:
            top = _top(s, k)
        if len(disc):
            dset = set(disc.tolist())
            top = np.concatenate([[i for i in top if i not in dset][:k_main], disc]).astype(np.int64)
        ctx_items = np.concatenate([r.session_items, r.recent_items]).astype(np.int64)
        items = []
        dset = set(disc.tolist())
        for rank, i in enumerate(top, 1):
            pr = parts2 if i in dset else parts
            sc = s2[i] if i in dset else s[i]
            items.append({**self.song(i), "rank": rank, "score": round(float(sc), 4), "discover": i in dset,
                          "known_artist": bool(known[self.item_artist[i]]),
                          "reasons": self.reasons(i, r, pr, last, ctx_items, seed_artists)})
        return items

    # ------------------------------------------------------------------ explanations

    def reasons(self, i, r, parts, last, ctx_items, seed_artists):
        a = self.item_artist[i]
        art = self.artist_name[a]
        cand = []
        if parts.get("mk") is not None and parts["mk"][i] > 0:
            n = int(self.TR[last, i])
            cand.append((parts["mk"][i], "next", f"Thường được nghe ngay sau “{self.track_name[last]}” ({n} lần)"))
        if parts.get("knn") is not None and parts["knn"][i] > 0 and len(ctx_items):
            sims = np.asarray(self.KNN[ctx_items][:, i].todense()).ravel()
            j = ctx_items[int(np.argmax(sims))]
            where = "trong phiên" if j in set(r.session_items.tolist()) else "gần đây"
            cand.append((parts["knn"][i], "session",
                         f"Hay được nghe cùng phiên với “{self.track_name[j]}” ({self.artist_name[self.item_artist[j]]}), "
                         f"bài bạn nghe {where}"))
        heard = parts.get("aff") is None or parts["aff"][a] > 0
        if parts.get("art") is not None and parts["art"][i] > 1e-6 and heard:
            if a in set(r.session_artists.tolist()):
                text = f"Cùng nghệ sĩ với bài bạn vừa nghe trong phiên: {art}"
            elif a in set(seed_artists):
                text = f"{art} là nghệ sĩ bạn đã chọn"
            elif a in set(r.recent_artists.tolist()):
                text = f"Bạn vừa nghe {art} ở phiên gần nhất"
            else:
                n = int((r.hist_artists == a).sum())
                text = f"Bạn đã nghe {n} lượt của {art}" if r.hist_slots is not None else f"Gần với nghệ sĩ bạn đã chọn: {art}"
            cand.append((parts["art"][i], "artist", text))
        aff = parts.get("aff")
        if aff is not None and aff[a] == 0 and parts.get("art") is not None and parts["art"][i] > 1e-6:
            S = signals()["S"]                           # unheard artist lifted by a similar artist you listen to
            row = S.getrow(int(a))
            if row.nnz:
                j = row.indices[int(np.argmax(row.data * aff[row.indices]))]
                if aff[j] > 0:
                    cand.append((parts["art"][i], "similar_artist",
                                 f"{art} giống {self.artist_name[j]}, nghệ sĩ bạn đang nghe"))
        if parts.get("gen") is not None and parts["gen"][i] > 0:
            names = signals()["coarse_names"]
            g = int(np.argmax(signals()["G"]["coarse"][a])) if signals()["G"]["coarse"][a].any() else None
            if g is not None:
                cand.append((parts["gen"][i] * 0.5, "genre", f"Cùng dòng nhạc {names[g]} với các bài bạn nghe"))
        if parts.get("als") is not None and parts["als"][i] > 0:
            cand.append((parts["als"][i], "similar_users", "Người có gu nghe giống bạn hay nghe bài này"))
        cand.sort(key=lambda x: -x[0])
        out = [{"type": t, "text": txt} for _, t, txt in cand[:3]]
        return out or [{"type": "popular", "text": "Bài được nhiều người nghe"}]

    # ------------------------------------------------------------------ catalogue helpers

    def song(self, i):
        i = int(i)
        return {"song_id": i, "track": str(self.track_name[i]), "artist": str(self.artist_name[self.item_artist[i]])}

    def top_tracks(self, a, n):
        lo, hi = self.artist_tracks_ptr[a], self.artist_tracks_ptr[a + 1]
        return self.artist_tracks[lo:hi][:n]

    def history(self, user_id, limit):
        u = self.user_code[user_id]
        lo, hi = self.user_start[u], self.user_start[u + 1]
        rows = np.arange(hi - 1, max(lo, hi - limit) - 1, -1)
        return [{**self.song(self.ev_item[j]), "played_at": pd.Timestamp(self.ev_ts[j]).isoformat(),
                 "session_id": int(self.ev_sess[j])} for j in rows]

    def search_songs(self, q, limit):
        q = q.strip().lower()
        if not q:
            idx = self.songs_by_listeners[:limit]
        else:
            hit = np.flatnonzero(np.char.find(self._song_text, q) >= 0)
            starts = np.char.startswith(self._track_lc[hit], q)
            hit = hit[np.lexsort((-self.listeners[hit], ~starts))][:limit]
            idx = hit
        return [{**self.song(i), "listeners": int(self.listeners[i])} for i in idx]

    def search_artists(self, q, limit):
        q = q.strip().lower()
        if not q:
            idx = self.artists_by_listeners[:limit]
        else:
            hit = np.flatnonzero(np.char.find(self._artist_lc, q) >= 0)
            starts = np.char.startswith(self._artist_lc[hit], q)
            idx = hit[np.lexsort((-self.artist_listeners[hit], ~starts))][:limit]
        return [{"artist_id": int(a), "artist": str(self.artist_name[a]), "listeners": int(self.artist_listeners[a]),
                 "top_tracks": [{**self.song(i), "listeners": int(self.listeners[i])} for i in self.top_tracks(a, 10)]}
                for a in idx]


# ---------------------------------------------------------------------- helpers

def _top(s, k):
    """Indices of the k largest finite scores, best first."""
    if k <= 0:
        return np.zeros(0, np.int64)
    k = min(k, len(s))
    idx = np.argpartition(-s, k - 1)[:k]
    idx = idx[np.isfinite(s[idx])]
    return idx[np.argsort(-s[idx], kind="stable")]


def _best_per_artist(s, item_artist, n):
    """The n best-scored songs with at most one song per artist, over every finite score (best first)."""
    idx = np.flatnonzero(np.isfinite(s))
    order = idx[np.argsort(-s[idx], kind="stable")]
    _, first = np.unique(item_artist[order], return_index=True)
    return order[np.sort(first)][:n].astype(np.int64)


def _dist(codes, n):
    """Normalised count vector (as Features._row_normalize of a count row)."""
    v = np.bincount(np.asarray(codes, np.int64), minlength=n).astype(np.float32)
    s = v.sum()
    return v / s if s > 0 else v


def _last_sessions(sess, n):
    """Row positions of the last n sessions of a history block (sessions are contiguous)."""
    if n <= 0 or len(sess) == 0:
        return np.zeros(0, np.int64)
    change = np.flatnonzero(np.r_[True, sess[1:] != sess[:-1]])
    start = change[-n] if len(change) >= n else 0
    return np.arange(start, len(sess))


def _slot_code(ts, offset):
    local = pd.DatetimeIndex(pd.to_datetime(ts) + pd.to_timedelta(int(offset), unit="h"))
    return ((local.hour.values // (24 // N_SLOTS)) * 2 + (local.dayofweek.values >= 5)).astype(np.int8)


def build(learn=None, t_cut=None, als=None):
    """learn: bool mask of ev rows to learn from (default: all rows); returns the pickled dict."""
    from scripts.app.make_mock import display_names
    t0 = time.time()
    ds = load_dataset()
    ev = ds.ev
    learn = np.ones(len(ev), bool) if learn is None else learn
    t_cut = ev["ts"].max() if t_cut is None else t_cut
    locked = json.loads(PARAMS_FILE.read_text(encoding="utf-8"))
    params = {sc: locked[sc]["params"] for sc in ("A", "B")}
    if V2_PARAMS_FILE.exists():                 # v2 replaces v1 (v2 contains v1; decision 07/12/2026)
        v2 = json.loads(V2_PARAMS_FILE.read_text(encoding="utf-8"))
        params.update({sc: v2[sc]["params"] for sc in ("A", "B", "Acold", "Bcold") if sc in v2})
    assert params["A"]["tau"] == params["B"]["tau"] and params["A"]["w_artist"] == params["B"]["w_artist"] == 0
    ctx = make_context(ds, "final", mask=learn, t_cut=t_cut, tau_days=params["A"]["tau"])
    if als is None:
        als = ALS(**BASE_ALS).fit(ctx)
        print(f"ALS fitted in {time.time() - t0:.0f}s", flush=True)
    KNN, TR, _ = session_structures(ds, learn)
    offset = estimate_utc_offset(ds, learn)
    support = ctx.support
    has = support > 0
    art_has = np.zeros(ds.n_artists, bool)
    art_has[ds.item_artist[has]] = True
    art_name, trk_name = display_names(ds)
    track_name = np.array([trk_name.get(k, k.split("||", 1)[1]) for k in ds.items], dtype=object)
    artist_name = np.array([art_name.get(a, a) for a in ds.artists], dtype=object)
    plays = np.bincount(ev["item"].values[learn], minlength=ds.n_items)
    played = np.flatnonzero(plays > 0)          # form seeds use an artist's most played songs in the learning data
    order = played[np.lexsort((-plays[played], ds.item_artist[played]))]
    ptr = np.searchsorted(ds.item_artist[order], np.arange(ds.n_artists + 1))
    ua = ev[["user", "artist"]].drop_duplicates()
    artist_listeners = np.bincount(ua["artist"].values, minlength=ds.n_artists)
    listeners = np.bincount(ev[["user", "item"]].drop_duplicates()["item"].values, minlength=ds.n_items)
    users = ev["user"].values
    obj = dict(
        params=params, users=ds.users, user_start=ds.user_start, item_artist=ds.item_artist,
        ev_item=ev["item"].values, ev_artist=ev["artist"].values, ev_sess=ev["sess"].values,
        ev_ts=ev["ts"].values, ev_slot=_slot_code_rows(ev["ts"].values, users, offset),
        offset=offset, als=als, KNN=KNN, TR=TR, has=has, art_has=art_has,
        track_name=track_name, artist_name=artist_name, artist_tracks=order, artist_tracks_ptr=ptr,
        listeners=listeners, artist_listeners=artist_listeners,
        songs_by_listeners=np.argsort(-listeners)[:200], artists_by_listeners=np.argsort(-artist_listeners)[:300],
    )
    print(f"model built in {time.time() - t0:.0f}s", flush=True)
    return obj


def _slot_code_rows(ts, users, offset):
    local = pd.DatetimeIndex(pd.to_datetime(ts) + pd.to_timedelta(offset[users].astype(np.int64), unit="h"))
    return ((local.hour.values // (24 // N_SLOTS)) * 2 + (local.dayofweek.values >= 5)).astype(np.int8)


def load():
    with open(MODEL_FILE, "rb") as f:
        return Recommender(pickle.load(f))


if __name__ == "__main__":
    obj = build()
    with open(MODEL_FILE, "wb") as f:
        pickle.dump(obj, f, protocol=pickle.HIGHEST_PROTOCOL)
    print(MODEL_FILE, MODEL_FILE.stat().st_size // 2**20, "MB")
