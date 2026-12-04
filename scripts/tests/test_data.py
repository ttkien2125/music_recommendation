"""Leakage and correctness tests for the data layer.
Run: .venv\\Scripts\\python -m pytest scripts/tests -q
"""

import numpy as np
import pandas as pd
import pytest

from scripts.bench.data import (CROSS, TEST, TRAIN, VAL, build_dataset, count_matrix, estimate_utc_offset,
                                learn_mask, local_context, user_item_matrix)
from scripts.bench.queries import build_queries

# (user, day, hour, session, artist, track). Days in Jan 2005.
EVENTS = [
    # train sessions
    ("u1", 1, 10, 1, "X", "A"), ("u1", 1, 10, 1, "X", "B"),
    ("u2", 2, 10, 1, "Y", "C"), ("u2", 2, 10, 1, " y ", " c "),
    ("u3", 3, 10, 1, "X", "A"),
    ("u1", 4, 10, 2, "Y", "C"),
    ("u2", 5, 10, 2, "X", "A"),
    # val sessions
    ("u1", 10, 10, 3, "X", "A"), ("u1", 10, 10, 3, "Z", "E"),
    ("u4", 11, 10, 1, "Z", "E"), ("u4", 11, 10, 1, "Y", "D"),
    ("u2", 12, 10, 3, "Y", "D"),
    # test sessions
    ("u1", 20, 10, 4, "X", "A"),                                   # repeat only: not a query session
    ("u1", 21, 10, 5, "X", "B"), ("u1", 21, 10, 5, "Y", "D"),      # first test session with a new song
    ("u1", 22, 10, 6, "Q", "Q"),                                   # later session: ignored
    ("u4", 23, 10, 2, "Y", "C"),
    ("u3", 24, 10, 2, "W", "W"),
]


def make_raw(events):
    rows = []
    for i, (u, d, h, s, a, t) in enumerate(events):
        rows.append({"user_id": u, "timestamp": f"2005-01-{d:02d}T{h:02d}:{i % 60:02d}:00",
                     "session_id": s, "artist_name": a, "track_name": t})
    return pd.DataFrame(rows)


@pytest.fixture(scope="module")
def ds():
    d = build_dataset(make_raw(EVENTS))
    # Force cut points between the blocks above so the test does not depend on quantiles.
    ev = d.ev
    d.t1, d.t2 = pd.Timestamp("2005-01-08"), pd.Timestamp("2005-01-18")
    ev["phase"] = np.select([ev["sess_end"] < d.t1, (ev["sess_start"] >= d.t1) & (ev["sess_end"] < d.t2),
                             ev["sess_start"] >= d.t2], [TRAIN, VAL, TEST], default=CROSS)
    return d


def code(d, key):
    return int(np.where(d.items == key)[0][0])


def test_item_identity_normalized(ds):
    assert "y||c" in set(ds.items) and len(ds.items) == 7
    assert ds.artists[ds.item_artist[code(ds, "x||b")]] == "x"


def test_rows_partitioned(ds):
    counts = ds.ev["phase"].value_counts()
    assert counts.sum() == len(EVENTS)
    assert counts[TRAIN] == 7 and counts[VAL] == 5 and counts[TEST] == 6


def test_learning_matrix_respects_cutoff(ds):
    m = user_item_matrix(ds, learn_mask(ds, "tune"))
    assert m.sum() == 7
    u2 = int(np.where(ds.users == "u2")[0][0])
    assert m[u2, code(ds, "y||c")] == 2          # two listens summed
    assert m[u2, code(ds, "y||d")] == 0          # val listen not in tune data
    m_final = user_item_matrix(ds, learn_mask(ds, "final"))
    assert m_final.sum() == 12 and m_final[u2, code(ds, "y||d")] == 1


def test_count_matrix_weights():
    m = count_matrix(np.array([0, 0, 1]), np.array([1, 1, 0]), 2, 2, weights=[0.5, 0.25, 2])
    assert m[0, 1] == pytest.approx(0.75) and m[1, 0] == 2


def test_queries_no_leakage(ds):
    for phase, mode in ((VAL, "tune"), (TEST, "tune"), (TEST, "final")):
        q = build_queries(ds, phase, mode)
        ts = ds.ev["ts"].values
        for i, r in q.frame.iterrows():
            hist_rows = ds.ev.iloc[r.hist_lo:r.hist_hi]
            assert (hist_rows["user"] == r.user).all()
            assert (ts[r.hist_lo:r.hist_hi] < r.t).all()                      # history strictly before t
            assert not set(q.targets[i]) & set(q.history[i])                  # targets are new songs
            assert len(q.targets[i]) == r.n_targets > 0
            for items in q.recent[i]:
                assert set(items) <= set(q.history[i])


def test_query_selection(ds):
    q = build_queries(ds, TEST, "tune")
    f = q.frame.set_index(ds.users[q.frame["user"]])
    # u4 has no train data -> skipped in tune mode; u3 and u1 are queries.
    assert set(f.index) == {"u1", "u3"} and q.skipped_users == 1
    i = list(f.index).index("u1")
    assert f.loc["u1", "sess"] == 5                                            # first session with a new song
    assert {ds.items[c] for c in q.targets[i]} == {"y||d"}                     # x||b was heard in train
    # History of the u1 test query includes the val session (rule: everything before t).
    assert code(ds, "z||e") in q.history[i]
    assert [list(ds.items[r]) for r in q.recent[i][:2]] == [["x||a"], ["x||a", "z||e"]]

    q_final = build_queries(ds, TEST, "final")
    assert "u4" in set(ds.users[q_final.frame["user"]]) and q_final.skipped_users == 0


def test_prefix0_equals_scenario_a(ds):
    # Scenario A labels = songs of the query session flagged "new" relative to the session start.
    ev = ds.ev
    for phase, mode in ((VAL, "tune"), (TEST, "tune"), (TEST, "final")):
        q = build_queries(ds, phase, mode, prefix=0)
        assert q.scenario == "A"
        for i, r in q.frame.iterrows():
            sess = ev[(ev["user"] == r.user) & (ev["sess"] == r.sess)]
            assert r.t == sess["ts"].min()
            assert set(q.targets[i]) == set(sess.loc[sess["new"], "item"])
            assert len(q.prefix[i]) == 0


# Scenario B fixture: every session has exactly 10 events (as in the real data).
T = [f"t{k}" for k in range(10)]


def _sess(user, day, hour, s, tracks):
    # Songs "t*" belong to artist X (heard in train), songs "n*" to artist N.
    return [(user, day, hour, s, "X" if x.startswith("t") else "N", x) for x in tracks]


B_EVENTS = (
    _sess("b", 1, 10, 1, T)                                                       # train
    + _sess("b", 10, 10, 2, ["n1", "t0", "n2", "t1", "n3", "n2", "n3", "n4", "t2", "t3"])   # val
    #                          1     2     3  |  4     5     6     7     8     9    10  (position)
    + _sess("c", 2, 11, 1, T)                                                     # train
    + _sess("c", 11, 11, 2, ["n5", "n6", "n7"] + T[:7])                           # new only in prefix
    + _sess("c", 12, 11, 3, ["t0", "t1", "t2", "n8", "n5", "t3", "t4", "n9", "t5", "t6"])
)


@pytest.fixture(scope="module")
def ds_b():
    d = build_dataset(make_raw(B_EVENTS))
    ev = d.ev
    d.t1, d.t2 = pd.Timestamp("2005-01-08"), pd.Timestamp("2005-01-18")
    ev["phase"] = np.select([ev["sess_end"] < d.t1, (ev["sess_start"] >= d.t1) & (ev["sess_end"] < d.t2),
                             ev["sess_start"] >= d.t2], [TRAIN, VAL, TEST], default=CROSS)
    return d


def _names(d, codes):
    return {d.items[c].split("||")[1] for c in codes}


def test_b_labels_exclude_prefix_and_history_stops_at_event_3(ds_b):
    q = build_queries(ds_b, VAL, "tune", prefix=3)
    assert q.scenario == "B"
    f = q.frame.set_index(ds_b.users[q.frame["user"]])
    i = list(f.index).index("b")
    r = f.loc["b"]
    # n2 heard at event 3 and repeated at event 6 is not a label; t1 was heard in train.
    assert _names(ds_b, q.targets[i]) == {"n3", "n4"} and r.n_targets == 2
    assert _names(ds_b, q.prefix[i]) == {"n1", "t0", "n2"}
    sess = ds_b.ev[(ds_b.ev["user"] == r.user) & (ds_b.ev["sess"] == r.sess)]
    assert r.hist_hi == sess.index[0] + 3                     # history = before session + 3 events
    assert r.t == sess["ts"].iloc[3]                          # t = time of event 4
    hist = ds_b.ev.iloc[r.hist_lo:r.hist_hi]
    assert (hist["ts"].values < r.t).all()
    assert not set(q.targets[i]) & set(hist["item"])          # labels never in history
    assert {"n1", "n2"} <= _names(ds_b, q.history[i])         # prefix songs are excluded from output
    assert _names(ds_b, q.recent[i][0]) == set(T)             # past sessions exclude the prefix


def test_b_session_chosen_independently_of_a(ds_b):
    qa = build_queries(ds_b, VAL, "tune", prefix=0)
    qb = build_queries(ds_b, VAL, "tune", prefix=3)
    a = dict(zip(ds_b.users[qa.frame["user"]], qa.frame["sess"]))
    b = dict(zip(ds_b.users[qb.frame["user"]], qb.frame["sess"]))
    # c's session 2 has new songs only in events 1-3 -> A query, but no B label -> B uses session 3.
    assert a["c"] == 2 and b["c"] == 3
    i = list(ds_b.users[qb.frame["user"]]).index("c")
    assert _names(ds_b, qb.targets[i]) == {"n8", "n9"}        # n5 was heard in session 2


def test_utc_offset_signed():
    # User a: quiet around 03 UTC -> offset +2; user b: quiet around 10 UTC -> offset -5.
    rows = []
    for d in range(1, 15):
        for h in range(24):
            if abs(h - 3) > 2:                       # silent exactly 01-05 UTC
                rows.append(("a", d, h, d, "X", f"t{h}"))
            if abs(h - 10) > 2:                      # silent exactly 08-12 UTC
                rows.append(("b", d, h, d, "X", f"t{h}"))
    raw = make_raw([r for r in rows])
    raw["timestamp"] = [f"2005-01-{d:02d}T{h:02d}:00:00" for (_, d, h, _, _, _) in rows]
    d = build_dataset(raw)
    off = estimate_utc_offset(d, np.ones(len(d.ev), bool))
    assert list(off) == [2, -5]
    hour, slot, weekend = local_context(np.array(["2005-01-01T01:00"], dtype="datetime64[ns]"), [1], off)
    # 01:00 UTC on Sat 1/1/2005 is 20:00 on Fri 31/12/2004 for user b -> evening, weekday.
    assert hour[0] == 20 and slot[0] == 3 and not weekend[0]
