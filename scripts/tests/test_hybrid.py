"""Bước 6 checks: session structures, no leakage of the target, zero weights = base ALS.
Run: .venv\\Scripts\\python -m pytest scripts/tests -q"""

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import numpy as np
import pandas as pd
import pytest
import scipy.sparse as sp

from scripts.bench.data import CROSS, TEST, TRAIN, VAL, build_dataset
from scripts.bench.evaluate import next_item_metrics, next_item_ranks, recommend
from scripts.bench.hybrid import (Features, Hybrid, prune_rows, session_structures, view_from_next,
                                  view_from_queries)
from scripts.bench.models import ALS, make_context, recency_weights
from scripts.bench.paper_split import TEST_C, build_next_queries, build_split
from scripts.bench.queries import build_queries
from scripts.tests.test_data import make_raw


def toy():
    rows, rng = [], np.random.default_rng(1)
    for k in range(6):
        for d in range(1, 25):
            tracks = rng.choice(12 + 2 * d, 4, replace=False)      # new songs keep appearing
            for j, t in enumerate(tracks):
                rows.append((f"u{k}", d, 8 + k, d, "AB"[t % 2], f"t{t}"))
    d = build_dataset(make_raw(rows))
    d.t1, d.t2 = pd.Timestamp("2005-01-15"), pd.Timestamp("2005-01-20")
    ev = d.ev
    ev["phase"] = np.select([ev["sess_end"] < d.t1, (ev["sess_start"] >= d.t1) & (ev["sess_end"] < d.t2),
                             ev["sess_start"] >= d.t2], [TRAIN, VAL, TEST], default=CROSS)
    return d


@pytest.fixture(scope="module")
def ds():
    return toy()


def test_session_structures_use_learning_rows_within_sessions(ds):
    ev = ds.ev
    learn = (ev["phase"] == TRAIN).values
    KNN, TR, s_lo = session_structures(ds, learn)
    assert KNN.diagonal().sum() == 0
    items = ev["item"].values
    # every transition counted must be a consecutive pair inside one learning session
    expect = {}
    for r in range(len(ev) - 1):
        if learn[r] and learn[r + 1] and s_lo[r] == s_lo[r + 1]:
            expect[(items[r], items[r + 1])] = expect.get((items[r], items[r + 1]), 0) + 1
    got = {(i, j): v for i, j, v in zip(*sp.find(TR))}
    assert got == expect
    # co-occurrence only between songs sharing a learning session
    pairs = set()
    for s in np.unique(s_lo[learn]):
        its = set(items[s:s + 4])
        pairs |= {(a, b) for a in its for b in its if a != b}
    assert {(i, j) for i, j, _ in zip(*sp.find(KNN))} <= pairs


def test_prune_rows_keeps_top_k():
    M = sp.csr_matrix(np.array([[0, 3, 1, 2], [5, 0, 0, 0]], np.float32))
    P = prune_rows(M, 2).toarray()
    assert list(P[0]) == [0, 3, 0, 2] and list(P[1]) == [5, 0, 0, 0]


def test_context_never_reads_target_or_later(ds):
    sp_ = build_split(ds, n_val_users=2)
    q = build_next_queries(ds, sp_, TEST_C, "all")
    v = view_from_next(ds, q)
    learn = sp_.learn_mask("tune")
    KNN, TR, s_lo = session_structures(ds, learn)
    f = Features(ds, v, s_lo, KNN, TR, N=2)
    items = ds.ev["item"].values
    for i in range(len(v)):
        known = set(items[v.lo[i]:v.hi[i]])
        assert set(f.ctx[i].indices) <= known and set(f.hist[i].indices) <= known
        assert v.hi[i] == q.target_row[i]
    # Markov row = transitions from the song just before the target
    i = 0
    assert np.allclose(f.mk[i].toarray(), TR[items[q.target_row[i] - 1]].toarray())


@pytest.mark.parametrize("prefix", [0, 3])
def test_zero_weights_equal_base_als(ds, prefix):
    ctx = make_context(ds, "tune")
    als = ALS(factors=4, iterations=3).fit(ctx)
    q = build_queries(ds, VAL, "tune", prefix=prefix)
    assert len(q) > 0
    v = view_from_queries(ds, q)
    KNN, TR, s_lo = session_structures(ds, ctx.mask)
    h = Hybrid(ds, als, ctx, Features(ds, v, s_lo, KNN, TR, N=1), {})
    a = recommend(lambda idx: als.score(q, idx), q)
    b = recommend(lambda idx: h.score(v, idx), q)
    assert (a == b).all()


def test_all_components_run(ds):
    from scripts.bench.data import estimate_utc_offset
    from scripts.bench.hybrid import slot_codes
    ctx = make_context(ds, "tune", tau_days=30)
    als = ALS(factors=4, iterations=3, w_artist=0.5).fit(ctx)
    assert als.V_art.shape == (ds.n_artists, 4)
    q = build_queries(ds, VAL, "tune", prefix=3)
    v = view_from_queries(ds, q)
    KNN, TR, s_lo = session_structures(ds, ctx.mask)
    f = Features(ds, v, s_lo, KNN, TR, N=2, slot_code=slot_codes(ds, v, estimate_utc_offset(ds, ctx.mask)))
    p = dict(lam=0.3, gamma=0.2, delta=0.5, cfart_w=0.5, art_w=1, art_recent=1, art_prefix=5, knn_w=1,
             mk_w=1, pop_w=-0.1)
    h = Hybrid(ds, als, ctx, f, p)
    s = h.score(v, np.arange(len(v)))
    assert np.isfinite(s[:, h.scorable]).all() and np.isneginf(s[:, ~h.scorable]).all()
    recs = recommend(lambda idx: h.score(v, idx), q)
    for i in range(len(q)):
        assert not set(recs[i]) & set(q.history[i])


def test_scenario_b_view_cuts_after_prefix(ds):
    q = build_queries(ds, VAL, "tune", prefix=3)
    v = view_from_queries(ds, q)
    assert len(q) > 0 and (v.hi - v.s_start == 3).all()
    assert (ds.ev["ts"].values[v.hi - 1] < v.t).all()                 # prefix strictly before t
    assert (ds.ev["ts"].values[v.hi] == v.t).all()                    # t = time of event 4


def test_next_item_ranks_pessimistic_ties_and_catalog():
    scores = np.array([[3, 1, 1, 0], [2, 2, 2, 2]], np.float32)
    cat = np.array([True, True, True, False])
    r = next_item_ranks(lambda idx: scores[idx], 2, np.array([2, 3]), cat)
    assert r[0] == 3 and np.isinf(r[1])                    # tie with item 1 -> rank 3; item 3 not in catalog
    m = next_item_metrics(r, ks=(5,))
    assert m["recall@5"] == 0.5 and m["ndcg@5"] == pytest.approx(0.5 / np.log2(4))


def test_sparse_ranks_equal_dense_ranks():
    from scripts.bench.evaluate import sparse_next_item_ranks
    rng = np.random.default_rng(3)
    n, m = 40, 300
    S = sp.random(n, m, density=0.05, random_state=4, format="csr", dtype=np.float64)
    S.data = np.round(S.data * 4) / 4                              # create ties on purpose
    base = np.round(rng.random(m) * 3) / 3                         # ties in the base too
    cat = rng.random(m) < 0.7
    target = rng.integers(0, m, n)
    dense = S.toarray() + base
    for pw in (1.0, 0.0):
        b = pw * base
        d = S.toarray() + b
        r_dense = next_item_ranks(lambda idx: d[idx], n, target, cat)
        r_sparse = sparse_next_item_ranks(S, b, target, cat)
        assert np.array_equal(r_dense, r_sparse)
    assert dense.shape == (n, m)


def test_recency_weights(ds):
    assert recency_weights(ds, ds.t1, None) is None
    w = recency_weights(ds, ds.t1, 10)
    age = (np.datetime64(ds.t1) - ds.ev["ts"].values) / np.timedelta64(1, "D")
    assert np.allclose(w, np.exp(-np.maximum(age, 0) / 10), atol=1e-6)
