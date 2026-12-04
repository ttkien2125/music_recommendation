"""Recompute interaction statistics for a collaborative-filtering benchmark that
recommends only songs new to each user (instructor requirement).

Run:  python scripts/cf_statistics.py [CSV] [--out md/statistics/cf]
Test: python scripts/test_cf_statistics.py
"""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CSV = (ROOT / "dataset" / "MMMR-Data-LLM" / "MMMR-Data-LLM" / "Completion Ratio"
               / "user_sessions_with_completion.csv")
QUANTILES = (0.70, 0.85)
SUPPORT_BINS = [-1, 0, 1, 4, 9, 49, np.inf]
SUPPORT_LABELS = ["0 (không có trong train)", "1", "2-4", "5-9", "10-49", ">=50"]


def describe(values):
    v = pd.Series(values, dtype="float64")
    if v.empty:
        return {}
    q = v.quantile([0.25, 0.5, 0.75, 0.9, 0.95, 0.99])
    return {"min": v.min(), "p25": q[0.25], "median": q[0.5], "mean": v.mean(),
            "p75": q[0.75], "p90": q[0.9], "p95": q[0.95], "p99": q[0.99], "max": v.max()}


def gini(values):
    x = np.sort(np.asarray(values, dtype="float64"))
    n = len(x)
    if n == 0 or x.sum() == 0:
        return None
    return float((2 * np.arange(1, n + 1) - n - 1).dot(x) / (n * x.sum()))


def load(path):
    raw = pd.read_csv(path, dtype={"user_id": str, "session_id": "int64", "artist_name": str,
                                   "track_name": str, "track_id": str}, keep_default_na=False,
                      na_values={"track_index": [""], "song_duration_seconds": [""],
                                 "user_listening_duration_seconds": [""], "completion_ratio": [""]})
    return raw


def prepare(raw):
    """Item = normalized (artist, track) pair, consistent with the earlier EDA."""
    artist = raw["artist_name"].str.strip().str.lower()
    track = raw["track_name"].str.strip().str.lower()
    df = pd.DataFrame({
        "user": raw["user_id"].str.strip(),
        "ts": pd.to_datetime(raw["timestamp"]),
        "sess": raw["session_id"],
        "artist": artist,
        "item": artist + "||" + track,
        "tid": raw["track_id"].str.strip(),
        "cr": raw["completion_ratio"],
    })
    df = df[(df["user"] != "") & (artist != "") & (track != "")].copy()
    df.sort_values(["user", "ts"], kind="stable", inplace=True)
    df.reset_index(drop=True, inplace=True)
    df["sess_start"] = df.groupby(["user", "sess"])["ts"].transform("min")
    df["sess_end"] = df.groupby(["user", "sess"])["ts"].transform("max")
    # A song is new to the user in a session if the user's first ever listen of it is
    # at or after that session's start.
    df["pair_first"] = df.groupby(["user", "item"])["ts"].transform("min")
    df["new_to_user"] = df["pair_first"] >= df["sess_start"]
    return df


def quality(raw, df):
    raw_keys = raw.groupby(["artist_name", "track_name"]).ngroups
    ids_per_key = df.groupby("item")["tid"].nunique()
    keys_per_id = df.groupby("tid")["item"].nunique()
    missing = {c: int(raw[c].isna().sum() + (raw[c].astype(str).str.strip() == "").sum())
               for c in raw.columns}
    return {
        "rows": len(raw), "rows_kept": len(df), "rows_dropped_missing_user_artist_track": len(raw) - len(df),
        "missing_per_column": missing,
        "duplicate_full_rows": int(raw.duplicated().sum()),
        "duplicate_user_ts_item": int(df.duplicated(["user", "ts", "item"]).sum()),
        "duplicate_user_ts_any_item": int(df.duplicated(["user", "ts"]).sum()),
        "raw_artist_track_keys": raw_keys, "normalized_keys": int(df["item"].nunique()),
        "track_ids": int(keys_per_id.size),
        "keys_with_multiple_track_ids": int((ids_per_key > 1).sum()),
        "track_ids_with_multiple_keys": int((keys_per_id > 1).sum()),
    }


def overview(df):
    users, items, artists = df["user"].nunique(), df["item"].nunique(), df["artist"].nunique()
    pairs = df.groupby(["user", "item"]).size()
    artist_pairs = df.groupby(["user", "artist"]).ngroups
    return {
        "users": users, "items": items, "artists": artists, "events": len(df),
        "pairs": len(pairs), "cells": users * items,
        "density": len(pairs) / (users * items), "sparsity": 1 - len(pairs) / (users * items),
        "events_beyond_first_listen": 1 - len(pairs) / len(df),
        "artist_level_density": artist_pairs / (users * artists),
        "first_ts": str(df["ts"].min()), "last_ts": str(df["ts"].max()),
        "sessions": int(df.groupby(["user", "sess"]).ngroups),
    }, pairs


def distributions(df, pairs):
    by_user = df.groupby("user")
    by_item = df.groupby("item")
    by_artist = df.groupby("artist")
    span = (by_user["ts"].max() - by_user["ts"].min()).dt.days
    active_days = by_user["ts"].apply(lambda s: s.dt.normalize().nunique())
    user_events, user_items = by_user.size(), by_user["item"].nunique()
    return {
        "user_events": describe(user_events),
        "user_items": describe(user_items),
        "user_artists": describe(by_user["artist"].nunique()),
        "user_repeat_share": describe(1 - user_items / user_events),
        "user_span_days": describe(span),
        "user_active_days": describe(active_days),
        "item_events": describe(by_item.size()),
        "item_users": describe(by_item["user"].nunique()),
        "artist_users": describe(by_artist["user"].nunique()),
        "pair_play_count": describe(pairs.values),
        "pair_play_count_buckets": {
            label: float(share) for label, share in
            pd.Series(pd.cut(pairs.values, [0, 1, 4, 9, np.inf], labels=["1", "2-4", "5-9", ">=10"]))
            .value_counts(normalize=True).sort_index().items()},
    }


def long_tail(df):
    item_events = df.groupby("item").size().sort_values(ascending=False)
    item_users = df.groupby("item")["user"].nunique()
    total, n = item_events.sum(), len(item_events)
    cum = item_events.cumsum() / total

    def top_share(frac):
        return float(item_events.iloc[:max(1, int(np.ceil(n * frac)))].sum() / total)

    buckets = pd.cut(item_users, [0, 1, 4, 9, 49, np.inf], labels=["1", "2-4", "5-9", "10-49", ">=50"])
    table = pd.DataFrame({"items": buckets.value_counts().sort_index(),
                          "events": item_events.groupby(buckets.reindex(item_events.index),
                                                        observed=False).sum()})
    return {
        "gini_item_events": gini(item_events.values),
        "gini_item_users": gini(item_users.values),
        "top_1pct_items_event_share": top_share(0.01),
        "top_10pct_items_event_share": top_share(0.10),
        "top_20pct_items_event_share": top_share(0.20),
        "items_for_50pct_events": int((cum < 0.5).sum() + 1),
        "items_for_80pct_events": int((cum < 0.8).sum() + 1),
        "users_per_item_buckets": {k: {"items": int(r["items"]), "item_share": r["items"] / n,
                                       "events": int(r["events"]), "event_share": r["events"] / total}
                                   for k, r in table.iterrows()},
    }, item_events


def sessions(df):
    s = df.groupby(["user", "sess"]).agg(start=("ts", "min"), end=("ts", "max"), size=("ts", "size"),
                                         items=("item", "nunique"), new=("new_to_user", "sum"))
    s = s.sort_values(["user", "start"])
    s["gap_min"] = (s["start"] - s.groupby(level="user")["end"].shift()).dt.total_seconds() / 60
    gaps = s["gap_min"].dropna()
    duration = (s["end"] - s["start"]).dt.total_seconds() / 60
    return {
        "size_counts": {int(k): int(v) for k, v in s["size"].value_counts().items()},
        "distinct_items_per_session": describe(s["items"]),
        "duration_minutes": describe(duration),
        "gap_to_previous_session_minutes": describe(gaps),
        "gap_le_20min_share": float((gaps <= 20).mean()),
        "new_to_user_events_per_session": describe(s["new"]),
        "sessions_without_new_song_share": float((s["new"] == 0).mean()),
    }


def monthly(df):
    month = df["ts"].dt.to_period("M")
    first_global = df.groupby("item")["ts"].transform("min").dt.to_period("M")
    m = pd.DataFrame({
        "events": df.groupby(month).size(),
        "active_users": df.groupby(month)["user"].nunique(),
        "first_listen_events": df[df["ts"] == df["pair_first"]].groupby(month).size(),
        "new_items_global": df[first_global == month].groupby(month)["item"].nunique(),
    }).fillna(0)
    m["first_listen_share"] = m["first_listen_events"] / m["events"]
    m.index = m.index.astype(str)
    return m


def completion(df):
    cr = df["cr"]
    v = cr.dropna()
    first = df["ts"] == df["pair_first"]
    return {
        "missing_share": float(cr.isna().mean()),
        "observed": describe(v),
        "eq_1_share_of_observed": float((v >= 0.999).mean()),
        "lt_0_2_share_of_observed": float((v < 0.2).mean()),
        "lt_0_5_share_of_observed": float((v < 0.5).mean()),
        "mean_first_listen": float(df.loc[first, "cr"].mean()),
        "mean_repeat_listen": float(df.loc[~first, "cr"].mean()),
    }


def temporal_split(df, quantiles=QUANTILES):
    """Global cut points from session-start quantiles; sessions never split."""
    starts = df.groupby(["user", "sess"])["sess_start"].first()
    t1, t2 = starts.quantile(list(quantiles)).tolist()
    phase = np.select(
        [df["sess_end"] < t1, (df["sess_start"] >= t1) & (df["sess_end"] < t2), df["sess_start"] >= t2],
        ["train", "val", "test"], default="cross")
    return pd.Series(phase, index=df.index), t1, t2


def session_targets(df, phase, phase_name, train_item_users, train_rank):
    """Per evaluation session: distinct songs new to the user and how much train support
    each target has (others' train listeners) — CF can only score items seen in train."""
    ev = df[phase == phase_name]
    tgt = ev[ev["new_to_user"]].drop_duplicates(["user", "sess", "item"]).copy()
    tgt["support"] = tgt["item"].map(train_item_users).fillna(0).astype(int)
    tgt["rank"] = tgt["item"].map(train_rank)
    per_sess = ev.groupby(["user", "sess"]).agg(start=("ts", "min"), items=("item", "nunique"))
    t = tgt.groupby(["user", "sess"]).agg(new=("item", "size"),
                                          in_train=("support", lambda s: int((s > 0).sum())),
                                          support2=("support", lambda s: int((s >= 2).sum())))
    per_sess = per_sess.join(t).fillna(0)
    return tgt, per_sess


def target_summary(tgt, per_sess, users_with_train):
    first = per_sess.reset_index().sort_values("start").groupby("user").head(1).set_index(["user", "sess"])
    first_has_train = first[first.index.get_level_values("user").isin(users_with_train)]

    def sess_block(p):
        n = len(p)
        return {"sessions": n, "users": int(p.index.get_level_values("user").nunique()),
                "share_with_new_target": float((p["new"] > 0).mean()) if n else None,
                "share_with_train_catalog_target": float((p["in_train"] > 0).mean()) if n else None,
                "share_with_support2_target": float((p["support2"] > 0).mean()) if n else None,
                "new_targets_per_session": describe(p["new"]),
                "train_catalog_targets_per_session": describe(p["in_train"])}

    n = len(tgt)
    buckets = pd.cut(tgt["support"], SUPPORT_BINS, labels=SUPPORT_LABELS).value_counts().sort_index()
    ranked = tgt["rank"].dropna()
    return {
        "all_sessions": sess_block(per_sess),
        "first_session_per_user_with_train_history": sess_block(first_has_train),
        "new_targets": n,
        "target_train_support_buckets": {k: {"targets": int(v), "share": v / n if n else None}
                                         for k, v in buckets.items()},
        "target_in_train_popular_top": {str(k): float((ranked <= k).sum() / n) if n else None
                                        for k in (10, 100, 1000, 10000)},
        "target_artist_known_share": float(tgt["artist_known"].mean()) if n else None,
    }


def mark_known_artist(df, tgt):
    """Did the user listen to the target's artist before the target session started?"""
    first_artist = df.groupby(["user", "artist"])["ts"].min().rename("artist_first")
    tgt = tgt.join(first_artist, on=["user", "artist"])
    tgt["artist_known"] = tgt["artist_first"] < tgt["sess_start"]
    return tgt


def split_report(df):
    phase, t1, t2 = temporal_split(df)
    train = df[phase == "train"]
    train_item_users = train.groupby("item")["user"].nunique()
    train_rank = train.groupby("item").size().rank(ascending=False, method="first")
    users_with_train = set(train["user"].unique())
    parts = {}
    for name in ("train", "val", "test", "cross"):
        part = df[phase == name]
        u, i = part["user"].nunique(), part["item"].nunique()
        pairs = part.groupby(["user", "item"]).ngroups
        parts[name] = {"events": len(part), "sessions": int(part.groupby(["user", "sess"]).ngroups),
                       "users": u, "items": i, "pairs": pairs,
                       "sparsity": 1 - pairs / (u * i) if u and i else None}
    report = {"T1": str(t1), "T2": str(t2), "parts": parts,
              "train_items_support": describe(train_item_users),
              "train_items_with_ge2_users": int((train_item_users >= 2).sum()),
              "train_items_with_ge5_users": int((train_item_users >= 5).sum())}
    for name in ("val", "test"):
        tgt, per_sess = session_targets(df, phase, name, train_item_users, train_rank)
        tgt = mark_known_artist(df, tgt)
        users = set(df.loc[phase == name, "user"])
        report[name] = {"users_without_train_history": len(users - users_with_train),
                        **target_summary(tgt, per_sess, users_with_train)}
    last = df.groupby("user")["ts"].max()
    first = df.groupby("user")["ts"].min()
    report["users_inactive_after_T1"] = int((last < t1).sum())
    report["users_first_seen_after_T2"] = int((first >= t2).sum())

    # Drift: how much of each user's test listening is on artists seen in their train.
    tr_art = train.groupby("user")["artist"].agg(set)
    te_art = df[phase == "test"].groupby("user")["artist"].agg(set)
    common = tr_art.index.intersection(te_art.index)
    jacc = [len(tr_art[u] & te_art[u]) / len(tr_art[u] | te_art[u]) for u in common]
    report["artist_jaccard_train_vs_test_per_user"] = describe(jacc)
    return report, phase


def filter_scenarios(df, phase):
    """Item-support thresholds computed on train only, and what they cost on test targets."""
    train = df[phase == "train"]
    item_users = train.groupby("item")["user"].nunique()
    test_new = df[(phase == "test") & df["new_to_user"]].drop_duplicates(["user", "sess", "item"])
    rows = []
    for k in (1, 2, 3, 5, 10):
        keep = item_users[item_users >= k].index
        kept = train[train["item"].isin(keep)]
        u, i, p = kept["user"].nunique(), len(keep), kept.groupby(["user", "item"]).ngroups
        rows.append({"min_item_users_train": k, "train_items": i, "train_events": len(kept),
                     "train_event_share": len(kept) / len(train), "train_users": u,
                     "train_sparsity": 1 - p / (u * i),
                     "test_new_targets_reachable_share": float(test_new["item"].isin(keep).mean())})
    return rows


def charts(item_events, m, test_buckets, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    x = np.arange(1, len(item_events) + 1) / len(item_events) * 100
    ax[0].plot(x, item_events.cumsum().values / item_events.sum() * 100)
    ax[0].set(xlabel="% bài (xếp theo lượt nghe giảm dần)", ylabel="% lượt nghe tích lũy",
              title="Long tail: độ tập trung lượt nghe")
    ax[0].grid(alpha=0.3)
    ax[1].loglog(np.arange(1, len(item_events) + 1), item_events.values)
    ax[1].set(xlabel="Hạng bài", ylabel="Lượt nghe", title="Lượt nghe theo hạng (log-log)")
    ax[1].grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(out / "long_tail.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(11, 4))
    ax.bar(m.index, m["events"], color="#4c78a8")
    ax.set_ylabel("Lượt nghe / tháng")
    ax2 = ax.twinx()
    ax2.plot(m.index, m["first_listen_share"] * 100, color="#e45756")
    ax2.set_ylabel("% lượt là lần đầu user nghe bài (đỏ)")
    ax.set_xticks(range(0, len(m), 6))
    ax.set_xticklabels(m.index[::6], rotation=45)
    ax.set_title("Hoạt động theo tháng và tỷ lệ khám phá bài mới")
    fig.tight_layout()
    fig.savefig(out / "monthly.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 4))
    labels = list(test_buckets)
    ax.bar(labels, [test_buckets[k]["share"] * 100 for k in labels], color="#54a24b")
    ax.set(xlabel="Số user nghe bài mục tiêu trong train", ylabel="% bài mục tiêu (test)",
           title="Bài mới với user trong test: độ hỗ trợ trong train")
    plt.setp(ax.get_xticklabels(), rotation=20)
    fig.tight_layout()
    fig.savefig(out / "test_target_support.png", dpi=150)
    plt.close(fig)


def to_jsonable(obj):
    if isinstance(obj, dict):
        return {str(k): to_jsonable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [to_jsonable(v) for v in obj]
    if isinstance(obj, (np.integer,)):
        return int(obj)
    if isinstance(obj, np.bool_):
        return bool(obj)
    if isinstance(obj, (np.floating, float)):
        return None if np.isnan(obj) else round(float(obj), 6)
    return obj


def main():
    p = argparse.ArgumentParser()
    p.add_argument("csv", nargs="?", default=str(DEFAULT_CSV))
    p.add_argument("--out", default=str(ROOT / "md" / "statistics" / "cf"))
    args = p.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    raw = load(args.csv)
    df = prepare(raw)
    summary = {"source": args.csv, "item_identity": "lower(strip(artist)) || lower(strip(track))",
               "quality": quality(raw, df)}
    del raw
    summary["overview"], pairs = overview(df)
    summary["distributions"] = distributions(df, pairs)
    summary["long_tail"], item_events = long_tail(df)
    summary["sessions"] = sessions(df)
    summary["completion_ratio"] = completion(df)
    m = monthly(df)
    m.to_csv(out / "monthly.csv", encoding="utf-8-sig")
    summary["split"], phase = split_report(df)
    summary["filters_on_train"] = filter_scenarios(df, phase)
    charts(item_events, m, summary["split"]["test"]["target_train_support_buckets"], out)

    # Sanity checks on the recomputed numbers.
    ov = summary["overview"]
    assert ov["pairs"] <= ov["events"] and ov["pairs"] <= ov["cells"]
    assert 0 <= ov["density"] <= 1
    parts = summary["split"]["parts"]
    assert sum(v["events"] for v in parts.values()) == ov["events"]

    text = json.dumps(to_jsonable(summary), ensure_ascii=False, indent=2)
    (out / "summary.json").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
