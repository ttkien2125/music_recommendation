"""Data layer (Bước 2): events, ids, temporal split, learning data, local time, sparse matrices.

Protocol: md/REPORT.md chương 3 (scripts/report_text/protocol.md).

Run (builds cache/dataset.pkl and checks Mốc kiểm tra 1):
    .venv\\Scripts\\python -m scripts.bench.data
"""

import json
import pickle
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
import scipy.sparse as sp

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CSV = (ROOT / "dataset" / "MMMR-Data-LLM" / "MMMR-Data-LLM" / "Completion Ratio"
               / "user_sessions_with_completion.csv")
CACHE_DIR = ROOT / "cache"
QUANTILES = (0.70, 0.85)
TRAIN, VAL, TEST, CROSS = 0, 1, 2, 3
PHASE_NAMES = {TRAIN: "train", VAL: "val", TEST: "test", CROSS: "cross"}
MODES = ("tune", "final")      # tune: learn on train; final: learn on train + val (D1)
TROUGH_LOCAL_HOUR = 5          # assumed local hour of a user's least active time (D5)
N_SLOTS = 4                    # 0: 0-5h, 1: 6-11h, 2: 12-17h, 3: 18-23h local


@dataclass
class Dataset:
    ev: pd.DataFrame           # one row per listen, sorted by (user, ts)
    users: np.ndarray          # user id string per user code
    items: np.ndarray          # "artist||track" per item code (whole library)
    artists: np.ndarray        # artist string per artist code
    item_artist: np.ndarray    # artist code per item code
    t1: pd.Timestamp
    t2: pd.Timestamp
    user_start: np.ndarray     # first row of each user's block in ev (len n_users + 1)

    @property
    def n_users(self):
        return len(self.users)

    @property
    def n_items(self):
        return len(self.items)

    @property
    def n_artists(self):
        return len(self.artists)


def read_raw(path=DEFAULT_CSV):
    return pd.read_csv(path, usecols=["user_id", "timestamp", "session_id", "artist_name", "track_name"],
                       dtype={"user_id": str, "session_id": "int64", "artist_name": str, "track_name": str},
                       keep_default_na=False)


def build_dataset(raw):
    user = raw["user_id"].str.strip()
    artist = raw["artist_name"].str.strip().str.lower()
    track = raw["track_name"].str.strip().str.lower()
    keep = (user != "") & (artist != "") & (track != "")
    user, artist, track = user[keep], artist[keep], track[keep]
    item_key = artist + "||" + track

    u_codes, users = pd.factorize(user, sort=True)
    i_codes, items = pd.factorize(item_key, sort=True)
    a_codes, artists = pd.factorize(artist, sort=True)
    item_artist = np.empty(len(items), dtype=np.int32)
    item_artist[i_codes] = a_codes

    ev = pd.DataFrame({
        "user": u_codes.astype(np.int32),
        "ts": pd.to_datetime(raw.loc[keep, "timestamp"]).values,
        "sess": raw.loc[keep, "session_id"].values,
        "item": i_codes.astype(np.int32),
        "artist": a_codes.astype(np.int32),
    })
    ev.sort_values(["user", "ts"], kind="stable", inplace=True)
    ev.reset_index(drop=True, inplace=True)
    g = ev.groupby(["user", "sess"])["ts"]
    ev["sess_start"] = g.transform("min")
    ev["sess_end"] = g.transform("max")
    # New to the user in a session = user's first ever listen of the item is not before session start.
    ev["new"] = ev.groupby(["user", "item"])["ts"].transform("min") >= ev["sess_start"]

    phase, t1, t2 = temporal_split(ev)
    ev["phase"] = phase
    user_start = np.searchsorted(ev["user"].values, np.arange(len(users) + 1)).astype(np.int64)
    return Dataset(ev, np.asarray(users), np.asarray(items), np.asarray(artists), item_artist,
                   t1, t2, user_start)


def temporal_split(ev, quantiles=QUANTILES):
    """Global cut points at session-start quantiles; a session is never split."""
    starts = ev.groupby(["user", "sess"])["sess_start"].first()
    t1, t2 = (pd.Timestamp(x) for x in starts.quantile(list(quantiles)).tolist())
    phase = np.select(
        [ev["sess_end"] < t1, (ev["sess_start"] >= t1) & (ev["sess_end"] < t2), ev["sess_start"] >= t2],
        [TRAIN, VAL, TEST], default=CROSS).astype(np.int8)
    return phase, t1, t2


def load_dataset(csv=DEFAULT_CSV, use_cache=True):
    # Fields are pickled as a plain dict so the cache does not depend on the class's module path.
    path = CACHE_DIR / "dataset.pkl"
    if use_cache and path.exists():
        with open(path, "rb") as f:
            obj = pickle.load(f)
        if isinstance(obj, dict):
            return Dataset(**obj)
    ds = build_dataset(read_raw(csv))
    CACHE_DIR.mkdir(exist_ok=True)
    with open(path, "wb") as f:
        pickle.dump(dict(vars(ds)), f, protocol=pickle.HIGHEST_PROTOCOL)
    return ds


# ---------------------------------------------------------------- learning data

def learn_phases(mode):
    if mode == "tune":
        return (TRAIN,)
    if mode == "final":
        return (TRAIN, VAL)
    raise ValueError(mode)


def learn_mask(ds, mode):
    """Rows the model may learn from in this mode (train, or train + val for D1)."""
    return ds.ev["phase"].isin(learn_phases(mode)).values


def cutoff(ds, mode):
    return ds.t1 if mode == "tune" else ds.t2


def count_matrix(rows, cols, n_rows, n_cols, weights=None):
    """Sum of weights (default: listen counts) per (row, col) as float32 CSR."""
    data = np.ones(len(rows), np.float32) if weights is None else np.asarray(weights, np.float32)
    m = sp.csr_matrix((data, (rows, cols)), shape=(n_rows, n_cols), dtype=np.float32)
    m.sum_duplicates()
    return m


def user_item_matrix(ds, mask, weights=None):
    ev = ds.ev[mask]
    w = None if weights is None else np.asarray(weights)[mask]
    return count_matrix(ev["user"].values, ev["item"].values, ds.n_users, ds.n_items, w)


def user_artist_matrix(ds, mask, weights=None):
    ev = ds.ev[mask]
    w = None if weights is None else np.asarray(weights)[mask]
    return count_matrix(ev["user"].values, ev["artist"].values, ds.n_users, ds.n_artists, w)


def item_popularity(ds, mask):
    """Listen count per item in the learning data (used for β and long-tail buckets)."""
    return np.bincount(ds.ev.loc[mask, "item"].values, minlength=ds.n_items)


def item_user_support(ds, mask):
    """Distinct listeners per item in the learning data."""
    ev = ds.ev.loc[mask, ["user", "item"]].drop_duplicates()
    return np.bincount(ev["item"].values, minlength=ds.n_items)


# ---------------------------------------------------------------- local time (D5)

def estimate_utc_offset(ds, mask):
    """Signed hour offset per user (local = UTC + offset), assuming the least active 5-hour
    window is centred on TROUGH_LOCAL_HOUR. Only learning rows are used; users without
    learning data get 0."""
    ev = ds.ev[mask]
    hist = np.zeros((ds.n_users, 24))
    np.add.at(hist, (ev["user"].values, ev["ts"].dt.hour.values), 1)
    smooth = sum(np.roll(hist, k, axis=1) for k in range(-2, 3))
    trough = smooth.argmin(axis=1)
    offset = ((TROUGH_LOCAL_HOUR - trough + 12) % 24) - 12
    offset[hist.sum(axis=1) == 0] = 0
    return offset.astype(np.int8)


def local_context(ts, users, offset):
    """(local hour, slot 0-3, weekend flag) for timestamps of the given user codes."""
    local = pd.to_datetime(ts) + pd.to_timedelta(offset[np.asarray(users)].astype(np.int64), unit="h")
    local = pd.DatetimeIndex(local)
    hour = local.hour.values
    return hour, (hour // (24 // N_SLOTS)).astype(np.int8), (local.dayofweek.values >= 5)


# ---------------------------------------------------------------- Mốc kiểm tra 1

def checkpoint_1(ds):
    ev = ds.ev
    out = {"T1": str(ds.t1), "T2": str(ds.t2), "events": len(ev), "users": ds.n_users,
           "items": ds.n_items, "artists": ds.n_artists, "parts": {}}
    for code, name in PHASE_NAMES.items():
        part = ev[ev["phase"] == code]
        out["parts"][name] = {"events": len(part), "sessions": int(part.groupby(["user", "sess"]).ngroups),
                              "users": int(part["user"].nunique()), "items": int(part["item"].nunique())}
    for mode in MODES:
        m = user_item_matrix(ds, learn_mask(ds, mode))
        out[f"matrix_{mode}"] = {"users_with_data": int((m.getnnz(axis=1) > 0).sum()),
                                 "items_with_data": int((m.getnnz(axis=0) > 0).sum()), "nnz": int(m.nnz)}
    assert sum(p["events"] for p in out["parts"].values()) == 4_213_960 == len(ev)

    ref_path = ROOT / "md" / "statistics" / "cf" / "summary.json"
    if ref_path.exists():
        ref = json.loads(ref_path.read_text(encoding="utf-8"))["split"]
        assert pd.Timestamp(ref["T1"]) == ds.t1 and pd.Timestamp(ref["T2"]) == ds.t2
        for name in PHASE_NAMES.values():
            for k in ("events", "sessions", "users", "items"):
                assert ref["parts"][name][k] == out["parts"][name][k], (name, k)
        mt = out["matrix_tune"]
        assert (mt["users_with_data"], mt["items_with_data"]) == (ref["parts"]["train"]["users"],
                                                                   ref["parts"]["train"]["items"])
        assert mt["nnz"] == ref["parts"]["train"]["pairs"]
        out["matches_summary_json"] = True
    return out


if __name__ == "__main__":
    dataset = load_dataset()
    print(json.dumps(checkpoint_1(dataset), indent=2, ensure_ascii=False))
