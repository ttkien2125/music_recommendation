"""Scenario C (Bước 2c): reproduction of the paper's protocol — md/REPORT.md §3.11.

Paper: Kandagatla et al., arXiv:2606.00125, §5.1. Next-song prediction inside a session, repeats allowed.
- T_C = 90th percentile of listen timestamps; sessions starting >= T_C are test.
- Validation: ~10% of users (81, seed 42); per user, cut at the 90th percentile of their listens before
  T_C; their sessions starting after that cut (and ending before T_C) are validation.
- Sessions crossing a cut are excluded everywhere.

Run (prints split statistics next to the paper's 638 / 60 / 638 users):
    .venv\\Scripts\\python -m scripts.bench.paper_split
"""

import json
from dataclasses import dataclass

import numpy as np
import pandas as pd

from .data import load_dataset

LEARN, VAL_C, TEST_C, EXCL = 0, 1, 2, -1
N_VAL_USERS = 81
TOP_N = 50_029
QUANTILE = 0.90
SEED = 42


@dataclass
class PaperSplit:
    t_c: pd.Timestamp
    role: np.ndarray           # per ev row: LEARN / VAL_C / TEST_C / EXCL
    val_users: np.ndarray      # user codes sampled for validation
    user_cut: np.ndarray       # per user: personal validation cut (NaT for non-val users)
    s_lo: np.ndarray           # per ev row: row of the first event of its session
    sess_len: np.ndarray       # per ev row: number of events of its session
    val_cross: np.ndarray      # per ev row: session before T_C crossing a personal validation cut

    def learn_mask(self, mode):
        """tune: learn rows only; final: every row of a session that ends before T_C."""
        if mode == "tune":
            return self.role == LEARN
        if mode == "final":
            return (self.role == LEARN) | (self.role == VAL_C) | self.val_cross
        raise ValueError(mode)


def session_first_row(ev):
    u, s = ev["user"].values, ev["sess"].values
    nb = np.ones(len(ev), bool)
    nb[1:] = (u[1:] != u[:-1]) | (s[1:] != s[:-1])
    starts = np.flatnonzero(nb)
    idx = np.cumsum(nb) - 1
    lens = np.diff(np.append(starts, len(ev)))
    return starts[idx], lens[idx]


def build_split(ds, n_val_users=N_VAL_USERS, quantile=QUANTILE, seed=SEED):
    ev = ds.ev
    ts = ev["ts"].values
    t_c = pd.Timestamp(np.quantile(ts.astype("int64"), quantile, method="lower"))
    start, end = ev["sess_start"].values, ev["sess_end"].values
    pre = end < t_c.to_datetime64()
    test = start >= t_c.to_datetime64()

    rng = np.random.default_rng(seed)
    val_users = np.sort(rng.choice(ds.n_users, size=min(n_val_users, ds.n_users), replace=False))
    is_val_user = np.zeros(ds.n_users, bool)
    is_val_user[val_users] = True
    user_cut = np.full(ds.n_users, np.datetime64("NaT"), dtype="datetime64[ns]")
    users = ev["user"].values
    for u in val_users:
        lo, hi = ds.user_start[u], ds.user_start[u + 1]
        t_u = ts[lo:hi][ts[lo:hi] < t_c.to_datetime64()]
        if len(t_u):
            user_cut[u] = np.quantile(t_u.astype("int64"), quantile, method="lower").astype("datetime64[ns]")
    cut_row = user_cut[users]
    has_cut = ~np.isnat(cut_row)
    val = pre & has_cut & (start >= cut_row)
    val_cross = pre & has_cut & (start < cut_row) & (end >= cut_row)

    role = np.full(len(ev), EXCL, np.int8)
    role[pre & ~val & ~val_cross] = LEARN
    role[val] = VAL_C
    role[test] = TEST_C
    s_lo, sess_len = session_first_row(ev)
    return PaperSplit(t_c, role, val_users, user_cut, s_lo, sess_len, val_cross)


def top_catalog(ds, mask, n=TOP_N):
    """The n most played songs in the learning rows (ties broken by item code)."""
    plays = np.bincount(ds.ev["item"].values[mask], minlength=ds.n_items)
    order = np.lexsort((np.arange(ds.n_items), -plays))
    return np.sort(order[:min(n, int((plays > 0).sum()))])


@dataclass
class NextQueries:
    role: int
    variant: str               # "last" (event 10 given 1-9) or "all" (every position 2..10)
    target_row: np.ndarray     # ev row of the song to predict
    s_lo: np.ndarray           # first row of the session (prefix = rows s_lo .. target_row-1)
    user: np.ndarray
    target: np.ndarray         # item code to predict

    def __len__(self):
        return len(self.target_row)


def build_next_queries(ds, sp, role, variant="last"):
    rows = np.flatnonzero((sp.role == role) & (sp.s_lo == np.arange(len(sp.role))) & (sp.sess_len >= 2))
    lens = sp.sess_len[rows]
    if variant == "last":
        tgt = rows + lens - 1
        lo = rows
    elif variant == "all":
        lo = np.repeat(rows, lens - 1)
        tgt = lo + np.concatenate([np.arange(1, k) for k in lens])
    else:
        raise ValueError(variant)
    ev = ds.ev
    return NextQueries(role, variant, tgt, lo, ev["user"].values[tgt], ev["item"].values[tgt])


def summarize(ds, sp):
    ev = ds.ev
    out = {"T_C": str(sp.t_c), "events": {}, "sessions": {}, "users": {}}
    for name, code in (("learn_tune", LEARN), ("val", VAL_C), ("test", TEST_C), ("excluded", EXCL)):
        m = sp.role == code
        out["events"][name] = int(m.sum())
        out["sessions"][name] = int((m & (sp.s_lo == np.arange(len(m)))).sum())
        out["users"][name] = int(np.unique(ev["user"].values[m]).size)
    out["paper_users_train_val_test"] = [638, 60, 638]
    out["users"]["final_learn"] = int(np.unique(ev["user"].values[sp.learn_mask("final")]).size)
    # Repeat = the user heard the target song at an earlier row.
    first_row = ev.assign(r=np.arange(len(ev))).groupby(["user", "item"])["r"].transform("min").values
    for mode in ("tune", "final"):
        cat = top_catalog(ds, sp.learn_mask(mode))
        role = VAL_C if mode == "tune" else TEST_C
        hist_any = {}
        for variant in ("last", "all"):
            q = build_next_queries(ds, sp, role, variant)
            in_cat = np.isin(q.target, cat)
            rep = first_row[q.target_row] < q.target_row
            hist_any[variant] = {"queries": len(q), "target_in_top50k": round(float(in_cat.mean()), 4),
                                 "target_is_repeat": round(float(rep.mean()), 4)}
        out[f"{'val' if mode == 'tune' else 'test'}_queries"] = hist_any
    return out


if __name__ == "__main__":
    ds = load_dataset()
    print(json.dumps(summarize(ds, build_split(ds)), indent=2, ensure_ascii=False))
