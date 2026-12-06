"""Offline evaluation and bias analysis following lecture L8 (Evaluation Online & Offline).

Decision 05/12/2026 (1a): the frozen models are re-run on TEST only to MEASURE more metrics; no parameter is
chosen here (parameters come from md/results/step7_params.json, locked before test was first scored on 19/11).
The script first checks that NDCG@10 of every re-run equals md/results/step7_test_*.json.

Parts:
    ab    scenarios A and B (test, final mode = learn on train + val):
          accuracy (Precision, Recall, MAP, NDCG, MRR, Hit), beyond accuracy (novelty, diversity, serendipity,
          known-artist share, popularity), IPS-debiased recall, results by user activity group
    c     scenario C (test, 'last' variant): results split by answer type (repeat in session / repeat from older
          history / song new to the user)
    data  bias measurements in the listening log (popularity, user activity, repeats, listening order, time)

Run:
    .venv\\Scripts\\python -m scripts.l8_eval ab c data
Results: md/results/l8_eval_{ab,c,data}.json, figures md/results/figures/l8_*.png
"""

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import json
import sys
import time

import numpy as np
import pandas as pd

from scripts.bench.data import TEST, load_dataset
from scripts.bench.evaluate import K, bootstrap_ci, bucket_of, per_query, recommend
from scripts.bench.models import MostPop
from scripts.bench.queries import PREFIX_B
from scripts.run_experiments import PARAMS_FILE, RESULTS, _AB, _C

MAIN = "Nhóm (ALS + D1–D5 + phiên)"
IPS_GAMMAS = (0.0, 0.25, 0.5, 0.75, 1.0)
DISC = 1.0 / np.log2(np.arange(2, K + 2))


def baselines(p):
    """Same configurations as step7_test (run_experiments.py)."""
    return {"ALS gốc": {}, "ItemKNN-phiên": {"als_w": 0, "knn_w": 1, "N": p.get("N", 1), "pop_w": 1e-3},
            "Markov": {"als_w": 0, "mk_w": 1, "N": p.get("N", 1), "pop_w": 1e-3}, MAIN: p}


def ab_recs(R, p):
    """Top-10 of _AB.run(p) (same code path), returned instead of being evaluated."""
    from scripts.bench.hybrid import Hybrid
    tau, w = p.get("tau"), p.get("w_artist", 0.0)
    hp = {k: v for k, v in p.items() if k not in ("tau", "w_artist", "factors")}
    h = Hybrid(R.ds, R.model(tau, w), R.context(tau), R.features(p.get("N", 1)), hp)
    return recommend(lambda idx: h.score(R.v, idx), R.q)


# ------------------------------------------------------------------------------------------------ metrics

def accuracy(recs, targets):
    rec, ndcg, hit = per_query(recs, targets)
    prec, ap, rr = (np.zeros(len(targets)) for _ in range(3))
    for q, (r, t) in enumerate(zip(recs, targets)):
        g = np.isin(r, t) & (r >= 0)
        if not g.any():
            continue
        ranks = np.flatnonzero(g) + 1
        prec[q] = g.sum() / K
        ap[q] = (np.arange(1, len(ranks) + 1) / ranks).sum() / min(len(t), K)
        rr[q] = 1.0 / ranks[0]
    return {"precision": prec, "recall": rec, "map": ap, "ndcg": ndcg, "mrr": rr, "hit": hit}


def beyond(recs, q, ds, support, Vn, prim):
    """Per-query beyond-accuracy metrics. prim: MostPop top-10 per query (primitive recommender, Ge et al. 2010)."""
    n_users = ds.n_users
    info = -np.log2(np.maximum(support, 1) / n_users)        # self-information of an item (listeners in learning)
    lt = bucket_of(support) <= 3                             # long tail: < 10 listeners
    out = {k: np.full(len(recs), np.nan) for k in
           ("novelty", "ild", "artist_div", "known_artist", "serendipity", "new_artist_hit", "longtail_share")}
    items = ds.ev["item"].values
    for j, r in enumerate(recs):
        r = r[r >= 0]
        if len(r) == 0:
            continue
        lo, hi = q.frame["hist_lo"].iat[j], q.frame["hist_hi"].iat[j]
        known = np.unique(ds.item_artist[items[lo:hi]])
        arts = ds.item_artist[r]
        t = q.targets[j]
        rel = np.isin(r, t)
        out["novelty"][j] = info[r].mean()
        v = Vn[r]
        ok = np.abs(v).sum(axis=1) > 0
        if ok.sum() >= 2:
            c = v[ok] @ v[ok].T
            m = ok.sum()
            out["ild"][j] = 1 - (c.sum() - m) / (m * (m - 1))
        out["artist_div"][j] = len(np.unique(arts)) / len(r)
        kn = np.isin(arts, known)
        out["known_artist"][j] = kn.mean()
        out["serendipity"][j] = (rel & ~np.isin(r, prim[j])).sum() / len(r)
        out["new_artist_hit"][j] = float((rel & ~kn).any())
        out["longtail_share"][j] = lt[r].mean()
    return out


def ips_recall(recs, targets, support, gamma):
    """Self-normalised IPS recall (Yang et al. 2018): a target's weight is 1 / p_i with p_i ∝ (listeners_i + 1)^γ;
    γ = 0 is the ordinary recall. Popular songs are more likely to be observed (exposure/popularity bias), so a
    hit on a rare song counts more."""
    w_item = 1.0 / np.power(support + 1.0, gamma)
    out = np.zeros(len(targets))
    for q, (r, t) in enumerate(zip(recs, targets)):
        if len(t):
            w = w_item[t]
            out[q] = w[np.isin(t, r)].sum() / w.sum()
    return out


def target_profile(q, ds, support):
    """What the answers look like: known-artist share and popularity of the labels."""
    items = ds.ev["item"].values
    kn, lp, lt = [], [], []
    ltm = bucket_of(support) <= 3
    for j, t in enumerate(q.targets):
        lo, hi = q.frame["hist_lo"].iat[j], q.frame["hist_hi"].iat[j]
        known = np.unique(ds.item_artist[items[lo:hi]])
        kn.append(np.isin(ds.item_artist[t], known).mean())
        lp.append(np.log1p(support[t]).mean())
        lt.append(ltm[t].mean())
    return {"known_artist": float(np.mean(kn)), "mean_log_support": float(np.mean(lp)),
            "longtail_share": float(np.mean(lt))}


def mean(x):
    return float(np.nanmean(x))


# ------------------------------------------------------------------------------------------------ part ab

def part_ab(ds):
    locked = json.loads(PARAMS_FILE.read_text(encoding="utf-8"))
    out = {"note": "Test, final mode. Tham số đã chốt trước khi chấm test lần đầu (19/11); chỉ đo thêm.",
           "scenarios": {}}
    for sc, prefix in (("A", 0), ("B", PREFIX_B)):
        t0 = time.time()
        ref = json.loads((RESULTS / f"step7_test_{sc}.json").read_text(encoding="utf-8"))["final"]
        p = locked[sc]["params"]
        R = _AB(ds, prefix, phase=TEST, mode="final")
        base = R.context(None)
        support = base.support
        V = R.model(None, 0.0).V
        Vn = V / np.maximum(np.linalg.norm(V, axis=1, keepdims=True), 1e-12)
        mp = MostPop().fit(base)
        recs = {"MostPop": recommend(lambda idx: mp.score(R.q, idx), R.q)}
        for name, bp in baselines(p).items():
            recs[name] = ab_recs(R, bp)
        np.savez_compressed(ROOT_CACHE / f"l8_recs_{sc}.npz", **{k.replace(" ", "_"): v for k, v in recs.items()})

        hist_len = (R.q.frame["hist_hi"] - R.q.frame["hist_lo"]).values
        cuts = np.quantile(hist_len, [1 / 3, 2 / 3])
        group = np.digitize(hist_len, cuts)                  # 0 light, 1 medium, 2 heavy
        gnames = ["Ít nghe (1/3 dưới)", "Trung bình", "Nghe nhiều (1/3 trên)"]
        res = {"queries": len(R.q), "targets": target_profile(R.q, ds, support), "check": {}, "models": {},
               "activity_groups": {"history_events_cuts": [float(c) for c in cuts], "names": gnames,
                                   "queries": np.bincount(group, minlength=3).tolist()}}
        for name, r in recs.items():
            acc = accuracy(r, R.q.targets)
            ref_ndcg = ref[name]["ndcg@10"]
            res["check"][name] = {"ndcg@10_rerun": float(acc["ndcg"].mean()), "ndcg@10_step7_test": ref_ndcg,
                                  "match": bool(abs(acc["ndcg"].mean() - ref_ndcg) < 1e-6)}
            bey = beyond(r, R.q, ds, support, Vn, recs["MostPop"])
            shown = r[r >= 0]
            m = {f"{k}@10": float(v.mean()) for k, v in acc.items()}
            m["ndcg@10_ci95"] = bootstrap_ci(acc["ndcg"])
            m.update({k: mean(v) for k, v in bey.items()})
            m["mean_log_support"] = float(np.log1p(support[shown]).mean())
            m["catalog_coverage"] = float(len(np.unique(shown)) / ds.n_items)
            m["ips_recall@10"] = {str(g): float(ips_recall(r, R.q.targets, support, g).mean()) for g in IPS_GAMMAS}
            m["ndcg@10_by_activity"] = [float(acc["ndcg"][group == g].mean()) for g in range(3)]
            m["ndcg@10_by_activity_ci95"] = [bootstrap_ci(acc["ndcg"][group == g]) for g in range(3)]
            res["models"][name] = m
            print(f"[{sc}] {name:28s} N@10 {m['ndcg@10']:.4f} (ref {ref_ndcg:.4f}) MAP {m['map@10']:.4f} "
                  f"MRR {m['mrr@10']:.4f} P {m['precision@10']:.4f} nov {m['novelty']:.2f} "
                  f"known {m['known_artist']:.3f} ser {m['serendipity']:.4f}", flush=True)
        bad = [k for k, v in res["check"].items() if not v["match"]]
        if bad:
            print(f"[{sc}] WARNING: re-run differs from step7_test for {bad}", flush=True)
        res["seconds"] = round(time.time() - t0, 1)
        out["scenarios"][sc] = res
    (RESULTS / "l8_eval_ab.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    figures_ab(out)


# ------------------------------------------------------------------------------------------------ part c

def part_c(ds):
    from scripts.bench.evaluate import next_item_metrics
    from scripts.bench.paper_split import TEST_C
    locked = json.loads(PARAMS_FILE.read_text(encoding="utf-8"))
    p = locked["C"]["params"]
    ref = json.loads((RESULTS / "step7_test_C.json").read_text(encoding="utf-8"))["variants"]["last"]
    t0 = time.time()
    R = _C(ds, role=TEST_C, mode="final", variant="last")
    ev = ds.ev
    items = ev["item"].values
    row = np.arange(len(ev))
    first_row = ev.assign(r=row).groupby(["user", "item"], sort=False)["r"].transform("min").values
    tr, lo, tgt = R.q.target_row, R.q.s_lo, R.q.target
    in_prefix = np.zeros(len(tr), bool)
    for off in range(1, 10):
        ok = tr - off >= lo
        in_prefix[ok] |= items[tr[ok] - off] == tgt[ok]
    repeat = first_row[tr] < tr
    kind = np.where(in_prefix, 0, np.where(repeat, 1, 2))
    names = ["Lặp lại bài đã nghe trong phiên", "Lặp lại bài nghe ở phiên trước", "Bài mới với user"]
    models = {"MostPop": {"als_w": 0, "pop_w": 1}, "ALS gốc": {}, "ItemKNN-phiên": {"als_w": 0, "knn_w": 1,
              "pop_w": 1e-3}, "Markov": {"als_w": 0, "mk_w": 1, "pop_w": 1e-3}, "Nhóm (tổ hợp)": p}
    out = {"queries": len(tr), "kinds": names,
           "note": "Nhóm \"lặp trong phiên\" rỗng: phiên trong bộ dữ liệu không có bài trùng.", "share": [float((kind == g).mean()) for g in range(3)],
           "check": {}, "models": {}}
    for name, mp in models.items():
        ranks = R.ranks(mp)
        m = {}
        for cat, rk in ranks.items():
            sfx = "" if cat == "top50k" else "_full"
            allm = next_item_metrics(rk)
            m[f"all{sfx}"] = allm
            m[f"by_kind{sfx}"] = [next_item_metrics(rk[kind == g]) if (kind == g).any() else None for g in range(3)]
            out["check"].setdefault(name, {})[f"ndcg@10{sfx}"] = {
                "rerun": allm["ndcg@10"], "step7_test": ref[name][f"ndcg@10{sfx}"],
                "match": bool(abs(allm["ndcg@10"] - ref[name][f"ndcg@10{sfx}"]) < 1e-6)}
        out["models"][name] = m
        print(f"[C] {name:14s} N@10 {m['all']['ndcg@10']:.4f} (ref {ref[name]['ndcg@10']:.4f}) by kind "
              + " ".join(f"{x['ndcg@10']:.4f}" for x in m["by_kind"] if x)
              + " | full " + " ".join(f"{x['ndcg@10']:.4f}" for x in m["by_kind_full"] if x), flush=True)
    out["seconds"] = round(time.time() - t0, 1)
    (RESULTS / "l8_eval_c.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    figure_c(out)


# ------------------------------------------------------------------------------------------------ part data

def gini(x):
    x = np.sort(np.asarray(x, np.float64))
    n = len(x)
    return float((2 * np.arange(1, n + 1) - n - 1).dot(x) / (n * x.sum()))


def top_share(x, frac):
    x = np.sort(np.asarray(x, np.float64))[::-1]
    return float(x[:max(1, int(round(frac * len(x))))].sum() / x.sum())


def part_data(ds):
    ev = ds.ev
    items, users, sess = ev["item"].values, ev["user"].values, ev["sess"].values
    arts = ds.item_artist[items]
    row = np.arange(len(ev))
    item_plays = np.bincount(items, minlength=ds.n_items)
    item_users = ev.drop_duplicates(["user", "item"])["item"].value_counts().reindex(range(ds.n_items),
                                                                                    fill_value=0).values
    user_plays = np.bincount(users, minlength=ds.n_users)
    first_row = ev.assign(r=row).groupby(["user", "item"], sort=False)["r"].transform("min").values
    same_block = np.r_[False, (users[1:] == users[:-1]) & (sess[1:] == sess[:-1])]   # row r follows r-1 in session
    prev = row[same_block] - 1
    nxt = row[same_block]
    pairs = pd.DataFrame({"a": items[prev], "b": items[nxt]})
    cnt = pairs.value_counts().rename("n").reset_index()
    out_deg = cnt.groupby("a")["n"].agg(["sum", "max"])
    busy = out_deg[out_deg["sum"] >= 20]
    top_pair = cnt.iloc[0]
    years = ev["ts"].dt.year.value_counts(normalize=True).sort_index()
    out = {
        "popularity": {
            "items": int(ds.n_items), "gini_item_plays": gini(item_plays),
            "play_share_top1pct_items": top_share(item_plays, 0.01),
            "play_share_top10pct_items": top_share(item_plays, 0.10),
            "items_with_1_listener": float((item_users == 1).mean()),
            "items_with_lt10_listeners": float((item_users < 10).mean())},
        "user_activity": {
            "gini_user_plays": gini(user_plays),
            "play_share_top10pct_users": top_share(user_plays, 0.10),
            "play_share_bottom50pct_users": 1 - top_share(user_plays, 0.50),
            "median_plays": float(np.median(user_plays)), "max_plays": int(user_plays.max())},
        "repeat": {"share_plays_of_already_heard_song": float((first_row < row).mean())},
        "order": {
            "consecutive_same_artist": float((arts[prev] == arts[nxt]).mean()),
            "consecutive_same_song": float((items[prev] == items[nxt]).mean()),
            "songs_with_ge20_transitions": int(len(busy)),
            "mean_top_successor_share": float((busy["max"] / busy["sum"]).mean()),
            "most_frequent_transition": {"from": str(ds.items[top_pair["a"]]), "to": str(ds.items[top_pair["b"]]),
                                         "count": int(top_pair["n"])}},
        "time": {"play_share_by_year": {int(k): float(v) for k, v in years.items()}},
    }
    (RESULTS / "l8_eval_data.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(out, indent=2, ensure_ascii=False))


# ------------------------------------------------------------------------------------------------ figures

def _plt():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    return plt


def figures_ab(out):
    from scripts.baseline_report import BLUE, FIG, GRAY, INK, INK2, ORANGE, f, style
    plt = _plt()
    FIG.mkdir(parents=True, exist_ok=True)
    names = ["MostPop", "ALS gốc", "ItemKNN-phiên", "Markov", MAIN]
    short = ["MostPop", "ALS gốc", "ItemKNN", "Markov", "Nhóm"]
    cols = [GRAY, GRAY, GRAY, GRAY, BLUE]
    panels = [("ndcg@10", "NDCG@10"), ("novelty", "Độ mới (bit)"), ("known_artist", "Tỉ lệ nghệ sĩ quen"),
              ("artist_div", "Đa dạng nghệ sĩ"), ("longtail_share", "Tỉ lệ bài long tail (<10 người nghe)")]
    fig, axes = plt.subplots(2, len(panels), figsize=(13, 5.2))
    for row, sc in enumerate(("A", "B")):
        S = out["scenarios"][sc]
        for c, (key, title) in enumerate(panels):
            ax = axes[row, c]
            vals = [S["models"][n][key] for n in names]
            ax.barh(short, vals, color=cols, height=0.6)
            if key in S["targets"]:
                ax.axvline(S["targets"][key], color=ORANGE, linestyle="--", linewidth=1.2)
            for y, v in enumerate(vals):
                ax.text(v, y, " " + f(v, 3 if v < 10 else 1), va="center", fontsize=7, color=INK2)
            style(ax, "x")
            ax.invert_yaxis()
            if c:
                ax.set_yticklabels([])
            ax.set_title(f"{sc} — {title}", fontsize=9, color=INK, loc="left")
    fig.suptitle("Ngoài độ chính xác (test). Đường cam: giá trị của chính đáp án", fontsize=10, color=INK, x=0.01,
                 ha="left")
    fig.tight_layout()
    fig.savefig(FIG / "l8_beyond_accuracy.png", dpi=150)
    plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), sharey=False)
    for ax, sc in zip(axes, ("A", "B")):
        S = out["scenarios"][sc]
        x = np.arange(3)
        for i, (n, col) in enumerate(((MAIN, BLUE), ("ALS gốc", GRAY), ("MostPop", ORANGE))):
            v = S["models"][n]["ndcg@10_by_activity"]
            ax.bar(x + (i - 1) * 0.27, v, 0.27, color=col, label=n)
        ax.set_xticks(x, [f"{g}\n({q} user)" for g, q in zip(S["activity_groups"]["names"],
                                                             S["activity_groups"]["queries"])], fontsize=8)
        style(ax, "y")
        ax.set_title(f"Kịch bản {sc} — NDCG@10 theo mức độ nghe", fontsize=9, color=INK, loc="left")
    axes[0].legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG / "l8_activity.png", dpi=150)
    plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(10, 3.6))
    for ax, sc in zip(axes, ("A", "B")):
        S = out["scenarios"][sc]
        for n, col, ls in ((MAIN, BLUE, "-"), ("ALS gốc", GRAY, "-"), ("ItemKNN-phiên", GRAY, "--"),
                           ("MostPop", ORANGE, "-")):
            v = [S["models"][n]["ips_recall@10"][str(g)] for g in IPS_GAMMAS]
            ax.plot(IPS_GAMMAS, v, color=col, linestyle=ls, marker="o", markersize=3, label=n)
        style(ax, "y")
        ax.xaxis.set_major_formatter(__import__("matplotlib.ticker", fromlist=["x"]).FuncFormatter(
            lambda v, _: f"{v:g}".replace(".", ",")))
        ax.set_xlabel("γ (γ = 0: recall thường; càng lớn càng thưởng bài ít người nghe)", fontsize=8, color=INK2)
        ax.set_title(f"Kịch bản {sc} — Recall@10 hiệu chỉnh IPS", fontsize=9, color=INK, loc="left")
    axes[0].legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG / "l8_ips.png", dpi=150)
    plt.close(fig)


def figure_c(out):
    from scripts.baseline_report import BLUE, FIG, GRAY, INK, ORANGE, style
    plt = _plt()
    names = list(out["models"])
    keep = [g for g, s in enumerate(out["share"]) if s > 0]          # drop empty answer kinds
    fig, ax = plt.subplots(figsize=(8.5, 3.8))
    x = np.arange(len(keep))
    w = 0.8 / len(names)
    cols = {"MostPop": ORANGE, "Nhóm (tổ hợp)": BLUE}
    for i, n in enumerate(names):
        v = [out["models"][n]["by_kind"][g]["ndcg@10"] for g in keep]
        ax.bar(x + (i - (len(names) - 1) / 2) * w, v, w, label=n, color=cols.get(n, GRAY),
               alpha=1.0 if n in cols else 0.35 + 0.2 * i)
    ax.set_xticks(x, [f"{out['kinds'][g]}\n({100 * out['share'][g]:.0f}% truy vấn)" for g in keep], fontsize=8)
    style(ax, "y")
    ax.set_title("Kịch bản C (test, Top-50K) — NDCG@10 theo loại đáp án", fontsize=9, color=INK, loc="left")
    ax.legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG / "l8_c_by_kind.png", dpi=150)
    plt.close(fig)


ROOT_CACHE = RESULTS.parents[1] / "cache"

if __name__ == "__main__":
    parts = sys.argv[1:] or ["ab", "c", "data"]
    if parts == ["figs"]:            # redraw from saved JSON
        figures_ab(json.loads((RESULTS / "l8_eval_ab.json").read_text(encoding="utf-8")))
        if (RESULTS / "l8_eval_c.json").exists():
            figure_c(json.loads((RESULTS / "l8_eval_c.json").read_text(encoding="utf-8")))
        sys.exit()
    ds = load_dataset()
    for part in parts:
        {"ab": part_ab, "c": part_c, "data": part_data}[part](ds)
