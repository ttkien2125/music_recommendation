"""Models (Bước 5): MostPop, Implicit ALS (baseline), BPR. Extended with D2–D5 in Bước 6.

Every model exposes fit(ctx) and score(queries, idx) -> float32 (len(idx), n_items), with -inf for
items it cannot score. Items heard by the user are removed by evaluate.recommend (implicit's own
filter is never used).
"""

import time
from dataclasses import dataclass

import numpy as np
import scipy.sparse as sp

from .data import item_popularity, item_user_support, learn_mask, user_item_matrix

SEED = 42


@dataclass
class Context:
    """Learning data of one mode (tune: train; final: train + val)."""
    mode: str
    R: sp.csr_matrix          # user × item listen counts (D4: recency-weighted)
    support: np.ndarray       # distinct listeners per item
    pop: np.ndarray           # listens per item
    n_items: int
    A: sp.csr_matrix = None   # user × artist listen counts (D2)
    item_artist: np.ndarray = None
    mask: np.ndarray = None   # learning rows of ds.ev


def recency_weights(ds, t_cut, tau_days):
    """D4: exp(-(t_cut - t) / tau) per ev row; tau None = no decay."""
    if tau_days is None:
        return None
    age = (np.datetime64(t_cut) - ds.ev["ts"].values) / np.timedelta64(1, "D")
    return np.exp(-np.maximum(age, 0) / tau_days).astype(np.float32)


def make_context(ds, mode, mask=None, t_cut=None, tau_days=None):
    """mask: learning rows (default: protocol A/B mode); t_cut needed when tau_days is set."""
    from .data import cutoff, user_artist_matrix
    mask = learn_mask(ds, mode) if mask is None else mask
    if tau_days is not None and t_cut is None:
        t_cut = cutoff(ds, mode)
    w = recency_weights(ds, t_cut, tau_days)
    return Context(mode, user_item_matrix(ds, mask, w), item_user_support(ds, mask),
                   item_popularity(ds, mask), ds.n_items, user_artist_matrix(ds, mask, w),
                   ds.item_artist, mask)


class MostPop:
    name = "MostPop"

    def __init__(self):
        self.params = {}

    def fit(self, ctx):
        s = ctx.support.astype(np.float32)
        s[ctx.support == 0] = -np.inf
        self.s, self.scorable = s, ctx.support > 0
        return self

    def score(self, queries, idx):
        return np.tile(self.s, (len(idx), 1))


class _Factor:
    """Shared scoring for factor models: s(u, i) = U[u] · V[i]; items without data = -inf."""

    def score(self, queries, idx):
        users = queries.frame["user"].values[idx]
        s = self.U[users] @ self.V.T
        s[:, ~self.scorable] = -np.inf
        return s


class ALS(_Factor):
    """Implicit ALS (Hu et al. 2008) with confidence c = 1 + alpha * log(1 + r).
    D2 (w_artist > 0): learns on [user×item | w_artist · user×artist]; V_art = artist vectors."""
    name = "ALS"

    def __init__(self, factors=64, reg=0.1, alpha=10.0, iterations=15, w_artist=0.0):
        self.params = dict(factors=factors, reg=reg, alpha=alpha, iterations=iterations)
        if w_artist:
            self.params["w_artist"] = w_artist

    def confidence(self, R):
        C = R.copy().astype(np.float32)
        C.data = 1.0 + self.params["alpha"] * np.log1p(C.data)
        return C

    def fit(self, ctx):
        from implicit.cpu.als import AlternatingLeastSquares
        p = self.params
        t0 = time.time()
        m = AlternatingLeastSquares(factors=p["factors"], regularization=p["reg"], alpha=1.0,
                                    iterations=p["iterations"], random_state=SEED)
        w = p.get("w_artist", 0.0)
        X = self.confidence(ctx.R)
        if w:
            Ca = self.confidence(ctx.A)
            Ca.data *= w
            X = sp.hstack([X, Ca], format="csr")
        m.fit(X, show_progress=False)
        self.model, self.U = m, m.user_factors
        self.V = m.item_factors[:ctx.n_items]
        self.V_art = m.item_factors[ctx.n_items:] if w else None
        self.item_artist = ctx.item_artist
        self.scorable = ctx.support > 0
        self.fit_seconds = time.time() - t0
        return self

    def fold_in(self, counts):
        """Recompute user vectors from a (n, n_items) count matrix without changing item vectors."""
        C = self.confidence(counts)
        if self.V_art is not None:            # D2: artist columns of the context, as in training
            n_art = len(self.V_art)
            P = sp.csr_matrix((np.ones(len(self.item_artist), np.float32),
                               (np.arange(len(self.item_artist)), self.item_artist)),
                              shape=(len(self.item_artist), n_art))
            Ca = self.confidence(sp.csr_matrix(counts @ P))
            Ca.data *= self.params["w_artist"]
            C = sp.hstack([C, Ca], format="csr")
        return self.model.recalculate_user(np.arange(C.shape[0]), C)


class BPR(_Factor):
    """BPR (Rendle et al. 2009) on binary interactions; listen counts are ignored."""
    name = "BPR"

    def __init__(self, factors=64, lr=0.05, reg=0.01, iterations=100):
        self.params = dict(factors=factors, lr=lr, reg=reg, iterations=iterations)

    def fit(self, ctx):
        from implicit.cpu.bpr import BayesianPersonalizedRanking
        p = self.params
        t0 = time.time()
        X = ctx.R.copy()
        X.data[:] = 1.0
        m = BayesianPersonalizedRanking(factors=p["factors"], learning_rate=p["lr"],
                                        regularization=p["reg"], iterations=p["iterations"],
                                        random_state=SEED, num_threads=1)
        m.fit(X, show_progress=False)
        # user_factors carries a constant 1 column and item_factors the item bias.
        self.model, self.U, self.V = m, m.user_factors, m.item_factors
        self.scorable = ctx.support > 0
        self.fit_seconds = time.time() - t0
        return self
