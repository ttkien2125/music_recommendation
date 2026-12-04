"""Run with: python scripts/test_cf_statistics.py"""

import pandas as pd

from cf_statistics import (gini, mark_known_artist, prepare, session_targets, temporal_split)

# (user, day, session, artist, track). Artist X sings A/B, artist Y sings C/D.
events = [
    ("u1", 1, 1, "X", "A"), ("u1", 1, 1, "X", "B"),
    ("u2", 2, 1, "Y", "C"),
    ("u1", 10, 2, " x ", " a "), ("u1", 10, 2, "Y", "C"),
    ("u2", 11, 2, "Y", "D"), ("u2", 11, 2, "X", "A"),
]
raw = pd.DataFrame([{
    "user_id": u, "timestamp": f"2005-01-{d:02d}T10:{i:02d}:00", "session_id": s,
    "artist_name": a, "track_name": t, "track_id": f"{a}{t}", "completion_ratio": 1.0,
} for i, (u, d, s, a, t) in enumerate(events)])

df = prepare(raw)
assert df["item"].nunique() == 4  # " x "/" a " normalizes to x||a
new = df.set_index(["user", "sess", "item"])["new_to_user"]
assert new[("u1", 1, "x||a")] and not new[("u1", 2, "x||a")]  # repeat is not a target
assert new[("u1", 2, "y||c")] and new[("u2", 2, "x||a")]

phase, t1, t2 = temporal_split(df, (0.5, 0.75))
by_sess = df.assign(phase=phase).groupby(["user", "sess"])["phase"].first()
assert by_sess[("u1", 1)] == "train" and by_sess[("u2", 1)] == "train"
assert by_sess[("u1", 2)] == "val" and by_sess[("u2", 2)] == "test"

train = df[phase == "train"]
item_users = train.groupby("item")["user"].nunique()
rank = train.groupby("item").size().rank(ascending=False, method="first")
tgt, per_sess = session_targets(df, phase, "test", item_users, rank)
assert set(tgt["item"]) == {"y||d", "x||a"}
assert per_sess.loc[("u2", 2), "new"] == 2 and per_sess.loc[("u2", 2), "in_train"] == 1
assert per_sess.loc[("u2", 2), "support2"] == 0
tgt = mark_known_artist(df, tgt).set_index("item")
assert tgt.loc["y||d", "artist_known"] and not tgt.loc["x||a", "artist_known"]

val_tgt, _ = session_targets(df, phase, "val", item_users, rank)
assert list(val_tgt["item"]) == ["y||c"]  # x||a was heard in u1's train session

assert gini([1, 1, 1, 1]) == 0
assert abs(gini([0, 0, 0, 1]) - 0.75) < 1e-9
print("All checks passed: identity, new-to-user targets, temporal split, support, known artist, gini.")
