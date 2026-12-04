"""Model checks (Bước 5). Run: .venv\\Scripts\\python -m pytest scripts/tests -q"""

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import numpy as np
import pytest

from scripts.bench.evaluate import recommend
from scripts.bench.models import ALS, BPR, Context, MostPop
from scripts.bench.data import count_matrix


@pytest.fixture(scope="module")
def ctx():
    rng = np.random.default_rng(0)
    n_users, n_items = 30, 50                       # items 40..49 have no learning data
    rows = rng.integers(0, n_users, 600)
    cols = rng.integers(0, 40, 600)
    R = count_matrix(rows, cols, n_users, n_items)
    support = np.asarray((R > 0).sum(axis=0)).ravel()
    pop = np.asarray(R.sum(axis=0)).ravel()
    return Context("tune", R, support, pop, n_items)


class Q:
    def __init__(self, users, history):
        import pandas as pd
        self.frame = pd.DataFrame({"user": users})
        self.history = [np.array(h, np.int64) for h in history]
        self.targets = [np.zeros(0, np.int64) for _ in users]

    def __len__(self):
        return len(self.frame)


@pytest.mark.parametrize("make", [lambda: ALS(factors=8, iterations=5), lambda: BPR(factors=8, iterations=20),
                                  MostPop])
def test_shapes_unscorable_and_history(ctx, make):
    m = make().fit(ctx)
    q = Q([0, 1, 2], [[0, 1, 2], [], [5]])
    s = m.score(q, np.arange(3))
    assert s.shape == (3, ctx.n_items)
    assert np.isneginf(s[:, 40:]).all() and np.isfinite(s[:, :40]).all()
    recs = recommend(lambda idx: m.score(q, idx), q)
    assert not set(recs[0]) & {0, 1, 2} and 5 not in recs[2]
    assert (recs < 40).all()


@pytest.mark.parametrize("make", [lambda: ALS(factors=8, iterations=5), lambda: BPR(factors=8, iterations=20)])
def test_reproducible_with_seed(ctx, make):
    a, b = make().fit(ctx), make().fit(ctx)
    assert np.allclose(a.U, b.U) and np.allclose(a.V, b.V)


def test_als_confidence(ctx):
    C = ALS(alpha=10).confidence(ctx.R)
    r = ctx.R.data
    assert np.allclose(C.data, 1 + 10 * np.log1p(r))
