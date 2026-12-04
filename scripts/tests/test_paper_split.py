"""Scenario C split (Bước 2c). Run: .venv\\Scripts\\python -m pytest scripts/tests -q"""

import numpy as np
import pytest

from scripts.bench.data import build_dataset
from scripts.bench.paper_split import (EXCL, LEARN, TEST_C, VAL_C, build_next_queries, build_split,
                                       top_catalog)
from scripts.tests.test_data import make_raw

USERS = ["u1", "u2", "u3", "u4", "u5"]


def toy_events():
    rows = []
    for k, u in enumerate(USERS):
        for d in range(1, 21):                                  # 20 daily sessions of 3 events
            for j in range(3):
                track = f"t{(d + j) % 7}"
                if d >= 19 and j == 2:
                    track = "hot_in_test"                        # popular only after T_C
                rows.append((u, d, 8 + k, d, "X", track))
    return rows


@pytest.fixture(scope="module")
def setup():
    ds = build_dataset(make_raw(toy_events()))
    sp = build_split(ds, n_val_users=2)
    return ds, sp


def test_roles_respect_cutoffs(setup):
    ds, sp = setup
    ev = ds.ev
    t_c = sp.t_c.to_datetime64()
    assert (ev["ts"].values[sp.role == LEARN] < t_c).all()
    assert (ev["sess_start"].values[sp.role == TEST_C] >= t_c).all()
    assert (sp.role == TEST_C).any() and (sp.role == VAL_C).any()
    # a session never mixes roles
    roles = ev.assign(role=sp.role).groupby(["user", "sess"])["role"].nunique()
    assert (roles == 1).all()
    # validation only for sampled users, after their personal cut, before T_C
    vu = ev["user"].values[sp.role == VAL_C]
    assert set(vu) <= set(sp.val_users) and len(sp.val_users) == 2
    assert (ev["sess_start"].values[sp.role == VAL_C] >= sp.user_cut[vu]).all()
    assert (ev["sess_end"].values[sp.role == VAL_C] < t_c).all()


def test_learning_modes(setup):
    ds, sp = setup
    tune, final = sp.learn_mask("tune"), sp.learn_mask("final")
    assert not (tune & (sp.role != LEARN)).any()
    assert final[sp.role == VAL_C].all() and not final[sp.role == TEST_C].any()
    assert (ds.ev["ts"].values[final] < sp.t_c.to_datetime64()).all()


def test_next_queries(setup):
    ds, sp = setup
    last = build_next_queries(ds, sp, TEST_C, "last")
    every = build_next_queries(ds, sp, TEST_C, "all")
    n_sess = int(((sp.role == TEST_C) & (sp.s_lo == np.arange(len(sp.role)))).sum())
    assert len(last) == n_sess and len(every) == 2 * n_sess          # sessions of 3 events
    for q in (last, every):
        assert (q.target_row > q.s_lo).all()                         # prefix strictly before target
        assert (sp.s_lo[q.target_row] == q.s_lo).all()               # same session
        assert (q.target == ds.ev["item"].values[q.target_row]).all()
    assert (last.target_row == last.s_lo + 2).all()


def test_top_catalog_uses_learning_rows_only(setup):
    ds, sp = setup
    hot = int(np.where(ds.items == "x||hot_in_test")[0][0])
    assert (ds.ev["item"].values[sp.role == TEST_C] == hot).any()
    assert hot not in top_catalog(ds, sp.learn_mask("tune"), n=3)
    assert len(top_catalog(ds, sp.learn_mask("tune"), n=3)) == 3
