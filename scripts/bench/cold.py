"""Cold-start simulation (v2, 07/12/2026): a validation/test user of scenario A or B as if they had just
filled in the app's form.

The user's history is hidden. Seeds = favourite artists and songs taken from the history BEFORE the current
session (most played artists, most replayed songs), entered exactly as the app enters form answers:
  - a seed artist counts as having heard its SEED_TRACKS most popular songs (learning data), weight 1 each;
  - a seed song counts with weight w_song;
  - the seeds are the user's history AND their "last session" (artist affinity, ItemKNN context, fold-in);
  - no D5 (no listening times), Markov only from songs of the current session.
Targets and excluded songs are those of scenario A/B (songs new to the user), so the metric is unchanged.
"""

import numpy as np
import scipy.sparse as sp

from .data import count_matrix

SEED_TRACKS = 5
VARIANTS = {               # name: (n_artists, n_songs, pick[, rng seed])
    "top3": (3, 3, "top"),
    "rand3": (3, 3, "rand"),
    "artists3": (3, 0, "top"),
    "top5": (5, 3, "top"),
}
EXTRA_VARIANTS = {         # robustness, extended 07/12/2026 (validation only)
    **{f"rand3_s{s}": (3, 3, "rand", s) for s in (1, 2, 3, 4, 5)},   # rand3 with other random draws
    "full10": (10, 10, "top"),                                       # form filled to the maximum
    "a3s10": (3, 10, "top"),                                         # few artists, many songs
    "randall3": (3, 3, "randall"),                                   # any artist / song of the history
}
ALL_VARIANTS = {**VARIANTS, **EXTRA_VARIANTS}


def artist_top_tracks(ds, pop, n=SEED_TRACKS):
    """artist code -> its n most listened songs in the learning data."""
    ia = ds.item_artist
    ok = np.flatnonzero(pop > 0)
    order = ok[np.lexsort((-pop[ok], ia[ok]))]
    ptr = np.searchsorted(ia[order], np.arange(ds.n_artists + 1))
    return lambda a: order[ptr[a]:ptr[a + 1]][:n]


def pick_seeds(items, artists, n_art, n_song, pick, rng):
    """Most played artists / most replayed songs (ties: most recent first); 'rand' = random among the top 10;
    'randall' = random among everything in the history (stated taste that does not match the habits)."""
    def ranked(codes):
        if len(codes) == 0:
            return np.zeros(0, np.int64)
        u, last, cnt = np.unique(codes[::-1], return_index=True, return_counts=True)
        return u[np.lexsort((last, -cnt))]
    a, s = ranked(artists), ranked(items)
    if pick == "rand":
        a = rng.permutation(a[:10])
        s = rng.permutation(s[:10])
    elif pick == "randall":
        a = rng.permutation(a)
        s = rng.permutation(s)
    return a[:n_art], s[:n_song]


class ColdFeatures:
    """Same attributes as hybrid.Features (ctx, hist, knn, mk, art_*, slot) plus U0 (folded-in seed vectors)."""

    def __init__(self, ds, v, KNN, TR, pop, als, variant="top3", w_song=3.0, seed=42):
        n_art, n_song, pick, *rest = ALL_VARIANTS[variant]
        items, artists = ds.ev["item"].values, ds.ev["artist"].values
        nq, NI, NA = len(v), ds.n_items, ds.n_artists
        top = artist_top_tracks(ds, pop)
        rng = np.random.default_rng(rest[0] if rest else seed)
        sr, sc, sw, pr, pc, last = [], [], [], [], [], []
        self.seeds = []
        for i in range(nq):
            lo, ss, hi = v.lo[i], v.s_start[i], v.hi[i]
            a_seed, s_seed = pick_seeds(items[lo:ss], artists[lo:ss], n_art, n_song, pick, rng)
            seed_items = [t for a in a_seed for t in top(a)]
            w = [1.0] * len(seed_items) + [w_song] * len(s_seed)
            seed_items += list(s_seed)
            sr += [i] * len(seed_items); sc += seed_items; sw += w
            pr += [i] * (hi - ss); pc += list(items[ss:hi])
            last.append(items[hi - 1] if hi > ss else -1)
            self.seeds.append((a_seed, s_seed))
        sr, sc, sw = np.asarray(sr, np.int64), np.asarray(sc, np.int64), np.asarray(sw, np.float32)
        pr, pc = np.asarray(pr, np.int64), np.asarray(pc, np.int64)
        seed_m = sp.csr_matrix((sw, (sr, sc)), shape=(nq, NI))
        seed_m.sum_duplicates()
        pre_m = count_matrix(pr, pc, nq, NI)
        self.ctx = (seed_m + pre_m).tocsr()                 # current session + seeds as the last session
        self.hist = sp.csr_matrix((nq, NI), dtype=np.float32)
        b = self.ctx.copy(); b.data[:] = 1
        self.knn = (b @ KNN).tocsr()
        last = np.asarray(last)
        has = last >= 0
        self.mk = sp.csr_matrix((nq, NI), dtype=np.float32)
        if has.any():
            sel = sp.csr_matrix((np.ones(has.sum(), np.float32), (np.flatnonzero(has), last[has])), shape=(nq, NI))
            self.mk = (sel @ TR).tocsr()
        P = sp.csr_matrix((np.ones(NI, np.float32), (np.arange(NI), ds.item_artist)), shape=(NI, NA))
        self.art_hist = _row_normalize((seed_m + pre_m) @ P)      # history includes the current session (as Features)
        self.art_rec = _row_normalize(seed_m @ P)
        self.art_pre = _row_normalize(pre_m @ P)
        self.slot = None
        self.U0 = als.fold_in(seed_m)


def _row_normalize(M):
    M = sp.csr_matrix(M, dtype=np.float32)
    s = np.asarray(M.sum(axis=1)).ravel()
    inv = np.zeros_like(s)
    inv[s > 0] = 1 / s[s > 0]
    return (sp.diags(inv.astype(np.float32)) @ M).tocsr()
