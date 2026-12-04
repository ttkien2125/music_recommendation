"""Evaluation queries (Bước 2, 2b) — protocol md/REPORT.md §3.5.

One query per eligible user. A user is eligible if they have learning data in the given mode.

- Scenario A (prefix=0): the user's first session in the target phase with at least one song new
  to the user; t = session start; labels = distinct new songs of the session.
- Scenario B (prefix=k, protocol uses k=3): the user's first session in the target phase with at
  least one label, where labels = distinct songs at positions k+1..10 not heard before position
  k+1 (positions by event order). t = time of event k+1; history includes the first k events.

History = ds.ev rows hist_lo:hist_hi (the user's rows before the cut, in event order).

Run (prints query counts for both scenarios):
    .venv\\Scripts\\python -m scripts.bench.queries
"""

import json
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from .data import TEST, VAL, estimate_utc_offset, learn_mask, load_dataset, local_context

N_RECENT = 5   # most recent past sessions kept per query (D3a/D3b use up to this many)
PREFIX_B = 3   # scenario B: number of known events at the start of the session


@dataclass
class Queries:
    phase: int
    mode: str
    frame: pd.DataFrame        # user, sess, t, hist_lo, hist_hi, n_targets, hour, slot, weekend
    targets: list              # np.ndarray of item codes (distinct labels) per query
    history: list              # np.ndarray of distinct item codes listened before t per query
    recent: list               # list of np.ndarray (items of a past session), newest first
    skipped_users: int         # users with a candidate session but no learning data
    prefix_len: int = 0        # 0 = scenario A, 3 = scenario B
    prefix: list = field(default_factory=list)   # np.ndarray of items in the known prefix (B)

    def __len__(self):
        return len(self.frame)

    @property
    def scenario(self):
        return "A" if self.prefix_len == 0 else "B"


def build_queries(ds, phase, mode, n_recent=N_RECENT, prefix=0):
    ev = ds.ev
    learn = learn_mask(ds, mode)
    eligible = np.zeros(ds.n_users, bool)
    eligible[ev.loc[learn, "user"].unique()] = True

    users, sess_col, items = ev["user"].values, ev["sess"].values, ev["item"].values
    ts = ev["ts"].values
    row = np.arange(len(ev))
    # First row of each (user, sess) block and position of each event inside its session.
    s_lo = _session_first_row(ev)
    pos = row - s_lo
    # Row of the user's first-ever listen of each item (event order).
    first_row = ev.assign(r=row).groupby(["user", "item"], sort=False)["r"].transform("min").values

    # Label rows: in the target phase, at position >= prefix, item first heard at or after the cut.
    is_label = (ev["phase"].values == phase) & (pos >= prefix) & (first_row >= s_lo + prefix)
    cand = pd.DataFrame({"user": users[is_label], "sess": sess_col[is_label], "s_lo": s_lo[is_label]})
    first = (cand.drop_duplicates(["user", "sess"]).sort_values(["user", "s_lo"])
             .groupby("user").head(1).reset_index(drop=True))
    skipped = int((~eligible[first["user"].values]).sum())
    first = first[eligible[first["user"].values]].reset_index(drop=True)

    offset = estimate_utc_offset(ds, learn)
    rows, targets, history, recent, prefixes = [], [], [], [], []
    for u, s, start in zip(first["user"].values, first["sess"].values, first["s_lo"].values):
        lo = ds.user_start[u]
        end = start
        while end < ds.user_start[u + 1] and sess_col[end] == s:
            end += 1
        cut = start + prefix
        hist_items = items[lo:cut]
        hist_set = np.unique(hist_items)
        tgt = np.setdiff1d(np.unique(items[cut:end]), hist_set, assume_unique=True)
        past_items, past_sess = items[lo:start], sess_col[lo:start]
        order = pd.unique(past_sess[::-1])[:n_recent]
        recent.append([np.unique(past_items[past_sess == x]) for x in order])
        prefixes.append(np.unique(items[start:cut]))
        targets.append(tgt)
        history.append(hist_set)
        rows.append((u, s, ts[cut], lo, cut, len(tgt)))
    frame = pd.DataFrame(rows, columns=["user", "sess", "t", "hist_lo", "hist_hi", "n_targets"])
    frame = frame.astype({"user": np.int64, "sess": np.int64, "t": "datetime64[ns]", "hist_lo": np.int64,
                          "hist_hi": np.int64, "n_targets": np.int64})
    hour, slot, weekend = local_context(frame["t"].values, frame["user"].values, offset)
    frame["hour"], frame["slot"], frame["weekend"] = hour, slot, weekend
    return Queries(phase, mode, frame, targets, history, recent, skipped, prefix, prefixes)


def _session_first_row(ev):
    """Row index of the first event of each row's (user, sess) block (ev sorted by user, ts)."""
    n = len(ev)
    u, s = ev["user"].values, ev["sess"].values
    new_block = np.ones(n, bool)
    new_block[1:] = (u[1:] != u[:-1]) | (s[1:] != s[:-1])
    starts = np.flatnonzero(new_block)
    return starts[np.cumsum(new_block) - 1]


def summarize(q):
    f = q.frame
    return {"queries": len(q), "skipped_users_without_learning_data": q.skipped_users,
            "targets_total": int(f["n_targets"].sum()), "targets_per_query_median": float(f["n_targets"].median()),
            "history_items_median": float(np.median([len(h) for h in q.history])),
            "slot_share": {int(k): round(float(v), 3) for k, v in f["slot"].value_counts(normalize=True).sort_index().items()},
            "weekend_share": round(float(f["weekend"].mean()), 3)}


if __name__ == "__main__":
    ds = load_dataset()
    out = {}
    for name, k in (("A", 0), ("B", PREFIX_B)):
        for phase, mode in ((VAL, "tune"), (TEST, "tune"), (TEST, "final")):
            key = f"{name}_{'val' if phase == VAL else 'test'}_{mode}"
            out[key] = summarize(build_queries(ds, phase, mode, prefix=k))
    print(json.dumps(out, indent=2, ensure_ascii=False))
