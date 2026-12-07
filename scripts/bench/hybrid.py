"""Bước 6: ALS + D1–D5 + session CF, one scorer for scenarios A, B, C.

score(u, i) = als_w   · z(u_t · v_i)                      ALS; u_t = (1-λ-γ)u + λ u_sess (D3a) + γ u_slot (D5)
            + cfart_w · z(u_t · v_artist(i))              D2: CF over artists (finds artists new to the user)
            + art_w   · log(aff(artist(i)) + 1e-5)        artist affinity: history + recent sessions + prefix
            + knn_w   · Σ_{j ∈ context} sim(j, i)         D3b: ItemKNN over learning sessions
            + mk_w    · log(1 + T[last, i])               D3c: transitions "last song → i" in learning sessions
            + rep_w   · log(1 + listens of i by the user) repeat (scenario C only; A/B remove heard songs)
            + pop_w   · log(1 + pop(i))                   popularity; negative = long-tail penalty (β)
Items without learning data use δ · u_t · v_artist(i) (D2) for the ALS term.
With every extra weight at 0 the ranking equals the base ALS.

v2 (07/12/2026), both off by default so the locked v1 scores are unchanged:
  artist term uses aff′ = aff + beta · aff·S (S: Deezer similar artists) and log(aff′ + art_eps);
  + gen_w · cos(aff·G, G[artist(i)])      genre profile of the user (G: v2_signals, variant gen_var)
  max_per_artist (in evaluate.recommend) caps the songs of one artist in the top-k.

Context of a query = rows of ds.ev before its cut (hi): `prefix` rows [s_start, hi) of the current
session and the N sessions before s_start. Nothing at or after hi is ever read.
"""

from dataclasses import dataclass

import numpy as np
import scipy.sparse as sp

from .data import count_matrix, local_context
from .paper_split import session_first_row

DEFAULTS = dict(als_w=1.0, lam=0.0, gamma=0.0, N=1, delta=0.0, cfart_w=0.0, art_w=0.0, art_recent=0.0,
                art_prefix=0.0, knn_w=0.0, mk_w=0.0, rep_w=0.0, pop_w=0.0,
                beta=0.0, art_eps=1e-5, gen_w=0.0, gen_var="coarse", max_per_artist=0)
_SIGNALS = None


def signals():
    """v2 artist signals (cache/v2_signals.npz), loaded once."""
    global _SIGNALS
    if _SIGNALS is None:
        from .v2_signals import load
        _SIGNALS = load()
    return _SIGNALS


# ---------------------------------------------------------------- session structures (D3b, D3c)

def prune_rows(M, k):
    """Keep the k largest entries of each row."""
    M = M.tocsr()
    keep = np.zeros(M.nnz, bool)
    ptr = M.indptr
    lens = np.diff(ptr)
    keep[np.repeat(lens <= k, lens)] = True
    for r in np.flatnonzero(lens > k):
        a, b = ptr[r], ptr[r + 1]
        keep[a + np.argpartition(-M.data[a:b], k)[:k]] = True
    rows = np.repeat(np.arange(M.shape[0]), lens)[keep]
    return sp.csr_matrix((M.data[keep], (rows, M.indices[keep])), shape=M.shape)


def session_structures(ds, learn, topk=100):
    """ItemKNN (cosine over learning sessions, top-k neighbours per song) and transition counts.
    Only learning rows are used; pairs never cross a session boundary."""
    items = ds.ev["item"].values
    s_lo, _ = session_first_row(ds.ev)
    rows = np.arange(len(items))
    sid = np.cumsum(s_lo == rows) - 1
    L = np.flatnonzero(learn)
    S = sp.csr_matrix((np.ones(len(L), np.float32), (sid[L], items[L])), shape=(sid[-1] + 1, ds.n_items))
    S.data[:] = 1.0
    C = (S.T @ S).tocsr()
    C.setdiag(0)
    C.eliminate_zeros()
    n = np.asarray(S.sum(axis=0)).ravel()
    inv = np.zeros_like(n)
    inv[n > 0] = 1 / np.sqrt(n[n > 0])
    KNN = prune_rows(sp.diags(inv) @ C @ sp.diags(inv), topk)
    a = L[L + 1 < len(items)]
    a = a[learn[a + 1] & (s_lo[a + 1] == s_lo[a])]
    TR = count_matrix(items[a], items[a + 1], ds.n_items, ds.n_items)
    return KNN, TR, s_lo


# ---------------------------------------------------------------- query view

@dataclass
class View:
    user: np.ndarray
    lo: np.ndarray            # first row of the user in ds.ev
    hi: np.ndarray            # cut: rows < hi are known
    s_start: np.ndarray       # first row of the current session (= hi for scenario A)
    t: np.ndarray             # prediction time
    exclude: list = None      # A/B: songs to remove (history); C: None (repeats allowed)

    def __len__(self):
        return len(self.user)


def view_from_queries(ds, q):
    f = q.frame
    hi = f["hist_hi"].values.astype(np.int64)
    return View(f["user"].values, f["hist_lo"].values.astype(np.int64), hi, hi - q.prefix_len,
                f["t"].values, q.history)


def view_from_next(ds, q):
    return View(q.user, ds.user_start[q.user].astype(np.int64), q.target_row.astype(np.int64),
                q.s_lo.astype(np.int64), ds.ev["ts"].values[q.target_row], None)


def recent_rows(v, i, s_lo, n):
    """Rows of the n sessions before the current session of query i (newest first)."""
    out, r = [], v.s_start[i]
    for _ in range(n):
        if r <= v.lo[i]:
            break
        s = s_lo[r - 1]
        out.append(np.arange(s, r))
        r = s
    return np.concatenate(out) if out else np.zeros(0, np.int64)


# ---------------------------------------------------------------- features (independent of weights)

ALL_PARTS = frozenset({"ctx", "hist", "art", "mk", "slot"})


def parts_needed(p):
    """Feature groups a parameter setting actually reads (to save memory on large query sets)."""
    p = {**DEFAULTS, **p}
    need = set()
    if p["lam"] > 0 or p["knn_w"]:
        need.add("ctx")
    if p["rep_w"]:
        need.add("hist")
    if p["art_w"] or p["gen_w"]:
        need.add("art")
    if p["mk_w"]:
        need.add("mk")
    if p["gamma"] > 0:
        need.add("slot")
    return frozenset(need)


class Features:
    """Per-query context features for one View and one N; cached across weight settings.
    parts: subset of ALL_PARTS to compute (default all)."""

    def __init__(self, ds, v, s_lo, KNN, TR, N, slot_code=None, parts=ALL_PARTS):
        items, artists = ds.ev["item"].values, ds.ev["artist"].values
        nq, NI, NA = len(v), ds.n_items, ds.n_artists
        want = lambda k: k in parts
        ctx_r, ctx_c, last, hist_r, hist_c, hist_a = [], [], [], [], [], []
        rec_r, rec_c, pre_r, pre_c = [], [], [], []
        slot_r, slot_c = [], []
        use_slot = want("slot") and slot_code is not None
        for i in range(nq):
            lo, hi, ss = v.lo[i], v.hi[i], v.s_start[i]
            if want("ctx") or want("art"):
                rec = recent_rows(v, i, s_lo, N)
            if want("ctx"):
                ctx = np.concatenate([np.arange(ss, hi), rec])
                ctx_r.append(np.full(len(ctx), i)); ctx_c.append(items[ctx])
            if want("hist") or want("art"):
                hist_r.append(np.full(hi - lo, i))
            if want("hist"):
                hist_c.append(items[lo:hi])
            if want("art"):
                hist_a.append(artists[lo:hi])
                rec_r.append(np.full(len(rec), i)); rec_c.append(artists[rec])
                pre_r.append(np.full(hi - ss, i)); pre_c.append(artists[ss:hi])
            last.append(items[hi - 1] if hi > lo else -1)
            if use_slot:
                code = slot_code["query"][i]
                hr = np.arange(lo, hi)
                hr = hr[slot_code["rows"][hr] == code]
                slot_r.append(np.full(len(hr), i)); slot_c.append(items[hr])
        cat = lambda x: np.concatenate(x) if x else np.zeros(0, np.int64)
        empty = lambda n: sp.csr_matrix((nq, n), dtype=np.float32)
        self.ctx = count_matrix(cat(ctx_r), cat(ctx_c), nq, NI) if want("ctx") else empty(NI)
        self.hist = count_matrix(cat(hist_r), cat(hist_c), nq, NI) if want("hist") else empty(NI)
        if want("ctx"):
            ctx_bin = self.ctx.copy(); ctx_bin.data[:] = 1
            self.knn = (ctx_bin @ KNN).tocsr()
        else:
            self.knn = empty(NI)
        last = np.asarray(last)
        has = last >= 0
        self.mk = empty(NI)
        if want("mk") and has.any():
            sel = sp.csr_matrix((np.ones(has.sum(), np.float32), (np.flatnonzero(has), last[has])), shape=(nq, NI))
            self.mk = (sel @ TR).tocsr()
        if want("art"):
            self.art_hist = _row_normalize(count_matrix(cat(hist_r), cat(hist_a), nq, NA))
            self.art_rec = _row_normalize(count_matrix(cat(rec_r), cat(rec_c), nq, NA))
            self.art_pre = _row_normalize(count_matrix(cat(pre_r), cat(pre_c), nq, NA))
        else:
            self.art_hist = self.art_rec = self.art_pre = empty(NA)
        self.slot = count_matrix(cat(slot_r), cat(slot_c), nq, NI) if use_slot else None


def subset_view(v, idx):
    return View(v.user[idx], v.lo[idx], v.hi[idx], v.s_start[idx], v.t[idx],
                None if v.exclude is None else [v.exclude[i] for i in idx])


def _row_normalize(M):
    s = np.asarray(M.sum(axis=1)).ravel()
    inv = np.zeros_like(s)
    inv[s > 0] = 1 / s[s > 0]
    return (sp.diags(inv.astype(np.float32)) @ M).tocsr()


def slot_codes(ds, v, offset):
    """D5 context code (slot × weekend) of every ev row and of every query time."""
    ev = ds.ev
    _, s_rows, w_rows = local_context(ev["ts"].values, ev["user"].values, offset)
    _, s_q, w_q = local_context(v.t, v.user, offset)
    return {"rows": s_rows.astype(np.int8) * 2 + w_rows, "query": s_q.astype(np.int8) * 2 + w_q}


# ---------------------------------------------------------------- scorer

def artist_terms(aff, p):
    """Per-artist score (n, n_artists) of the artist affinity term and the v2 genre term.
    aff: dense (n, n_artists) affinity. With beta = gen_w = 0 and art_eps = 1e-5 this is v1."""
    out = np.zeros_like(aff, dtype=np.float32)
    if p["art_w"]:
        a = aff
        if p["beta"]:
            a = aff + p["beta"] * np.asarray((signals()["S"].T @ aff.T).T)
        out += p["art_w"] * np.log(a + p["art_eps"])
    if p["gen_w"]:
        G = signals()["G"][p["gen_var"]]
        prof = aff @ G
        n = np.linalg.norm(prof, axis=1, keepdims=True)
        prof = np.divide(prof, n, out=np.zeros_like(prof), where=n > 0)
        out += p["gen_w"] * (prof @ G.T)
    return out


def _z(x, mask):
    m = x[:, mask]
    mu, sd = m.mean(axis=1, keepdims=True), m.std(axis=1, keepdims=True) + 1e-9
    return (x - mu) / sd


class Hybrid:
    name = "Hybrid"

    def __init__(self, ds, als, ctx, feats, params, catalog=None):
        """als: fitted models.ALS; ctx: models.Context (support/pop); feats: Features;
        catalog: bool mask of items allowed (C); None = items the model can score (A/B)."""
        self.p = {**DEFAULTS, **params}
        self.params = self.p
        self.ds, self.als, self.f = ds, als, feats
        self.ia = ds.item_artist
        self.logpop = np.log1p(ctx.pop).astype(np.float32)
        has = ctx.support > 0
        art_has = np.zeros(ds.n_artists, bool)
        art_has[self.ia[has]] = True
        p = self.p
        uses_artist = p["delta"] > 0 or p["art_w"] > 0 or p["cfart_w"] > 0 or p["gen_w"] > 0
        self.has = has
        self.scorable = has | (uses_artist & art_has[self.ia]) if catalog is None else catalog
        self.fallback = (~has) & art_has[self.ia] & (p["delta"] > 0) & (als.V_art is not None)

    def user_vectors(self, idx, users):
        p = self.p
        U0 = getattr(self.f, "U0", None)          # cold-start simulation: vectors folded in from the seeds
        U = self.als.U[users] if U0 is None else U0[idx]
        if p["lam"] > 0:
            U = (1 - p["lam"]) * U + p["lam"] * self.als.fold_in(self.f.ctx[idx])
        if p["gamma"] > 0 and self.f.slot is not None:
            U = (1 - p["gamma"]) * U + p["gamma"] * self.als.fold_in(self.f.slot[idx])
        return U

    def score(self, view, idx):
        p, f = self.p, self.f
        users = view.user[idx]
        U = self.user_vectors(idx, users)
        s = np.zeros((len(idx), self.ds.n_items), np.float32)
        if p["als_w"]:
            a = U @ self.als.V.T
            if self.fallback.any():
                a[:, self.fallback] = p["delta"] * (U @ self.als.V_art.T)[:, self.ia[self.fallback]]
            known = self.has | self.fallback
            a = _z(a, known)
            a[:, ~known] = a[:, known].min(axis=1, keepdims=True) if known.any() else 0
            s += p["als_w"] * a
        if p["cfart_w"] and self.als.V_art is not None:
            s += p["cfart_w"] * _z(U @ self.als.V_art.T, np.ones(self.ds.n_artists, bool))[:, self.ia]
        if p["art_w"] or p["gen_w"]:
            aff = (f.art_hist[idx] + p["art_recent"] * f.art_rec[idx] + p["art_prefix"] * f.art_pre[idx]).toarray()
            s += artist_terms(aff, p)[:, self.ia]
        if p["knn_w"]:
            s += p["knn_w"] * f.knn[idx].toarray()
        if p["mk_w"]:
            m = f.mk[idx]
            m.data = np.log1p(m.data)
            s += p["mk_w"] * m.toarray()
        if p["rep_w"]:
            h = f.hist[idx]
            h.data = np.log1p(h.data)
            s += p["rep_w"] * h.toarray()
        if p["pop_w"]:
            s += p["pop_w"] * self.logpop
        s[:, ~self.scorable] = -np.inf
        return s
