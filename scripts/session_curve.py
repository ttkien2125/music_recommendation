"""How recommendations improve as the user listens to more songs of the session (instructor feedback 03/12/2026:
update after 1, 2, 3, 4… songs instead of waiting for 3). Validation only, tune mode (learn on train); test is never read.

For k = 0..5 known songs at the start of the session, labels = distinct songs at positions k+1..10 new to the user
(scenario B's definition with prefix k; k = 0 is scenario A). Configurations, all with locked parameters:
  - "Quy tắc của app": parameters of A when k = 0, of B when k ≥ 1 (decision 05/12/2026)
  - "Luôn tham số A", "Luôn tham số B", "ALS gốc"
The session chosen for a user may differ with k, so the main curve uses the COMMON queries: users whose chosen
session is the same for every k. Means over all queries of each k are saved too.

Run:
    .venv\\Scripts\\python -m scripts.session_curve
    .venv\\Scripts\\python -m scripts.session_curve sens  # per-length sensitivity around B (k = 1, 2, 5)
    .venv\\Scripts\\python -m scripts.session_curve cold  # same curve for new users (after v2_experiments tune Acold Bcold)
Results: md/results/session_curve.json, md/results/figures/session_curve.png, session_curve_sensitivity.json,
session_curve_cold.json, figures/session_curve_cold.png
"""

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import json
import time

import numpy as np

from scripts.baseline_report import BLUE, GRAY, GRID, INK, INK2, ORANGE, FIG, RES, f, style
from scripts.bench.data import VAL, load_dataset
from scripts.bench.evaluate import bootstrap_ci
from scripts.run_experiments import _AB

KS = range(0, 6)
APP = "Quy tắc của app (A khi 0 bài, B từ 1 bài)"


def main():
    t0 = time.time()
    ds = load_dataset()
    locked = json.loads((RES / "step7_params.json").read_text(encoding="utf-8"))
    pA, pB = locked["A"]["params"], locked["B"]["params"]
    per_k = {}
    for k in KS:
        R = _AB(ds, k, phase=VAL, mode="tune")
        configs = {APP: pA if k == 0 else pB, "Luôn tham số A": pA, "Luôn tham số B": pB, "ALS gốc": {}}
        keys = list(zip(R.q.frame["user"].values.tolist(), R.q.frame["sess"].values.tolist()))
        rows = {"keys": keys, "n_targets": R.q.frame["n_targets"].values.tolist(), "models": {}}
        for name, p in configs.items():
            r = R.run(p)
            rows["models"][name] = {"ndcg": r["_per_query"]["ndcg"], "recall": r["_per_query"]["recall"],
                                    "ndcg@10": r["ndcg@10"], "recall@10": r["recall@10"], "hit@10": r["hit@10"]}
            print(f"k={k} {name:42s} N@10 {r['ndcg@10']:.4f} R@10 {r['recall@10']:.4f} ({len(keys)} truy vấn)",
                  flush=True)
        per_k[k] = rows

    common = set(per_k[0]["keys"])
    for k in KS:
        common &= set(per_k[k]["keys"])
    out = {"ks": list(KS), "common_queries": len(common), "configs": list(per_k[0]["models"]), "by_k": {}}
    for k in KS:
        rows = per_k[k]
        sel = np.array([key in common for key in rows["keys"]])
        entry = {"queries_all": len(rows["keys"]),
                 "mean_targets_common": float(np.mean(np.asarray(rows["n_targets"])[sel])), "models": {}}
        for name, m in rows["models"].items():
            nd, rc = np.asarray(m["ndcg"]), np.asarray(m["recall"])
            entry["models"][name] = {
                "ndcg@10_common": float(nd[sel].mean()), "recall@10_common": float(rc[sel].mean()),
                "ndcg@10_common_ci95": bootstrap_ci(nd[sel]),
                "ndcg@10_all": m["ndcg@10"], "recall@10_all": m["recall@10"], "hit@10_all": m["hit@10"]}
        out["by_k"][str(k)] = entry
    out["seconds"] = round(time.time() - t0, 1)
    (RES / "session_curve.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    figure(out)
    print(f"common queries: {len(common)}; done in {out['seconds']}s")


def figure(out):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ks = out["ks"]
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    styles = {APP: (BLUE, "-", 2.4), "Luôn tham số A": (ORANGE, "--", 1.4),
              "Luôn tham số B": ("#6c4cc2", ":", 1.6), "ALS gốc": (GRAY, "-", 1.2)}
    for name, (col, ls, lw) in styles.items():
        ys = [out["by_k"][str(k)]["models"][name]["ndcg@10_common"] for k in ks]
        ax.plot(ks, ys, color=col, linestyle=ls, linewidth=lw, marker="o", markersize=4, label=name)
        if name == APP:
            for x, y in zip(ks, ys):
                ax.annotate(f(y, 3), (x, y), textcoords="offset points", xytext=(0, 7), ha="center",
                            fontsize=8, color=INK)
    style(ax, "y")
    ax.set_xticks(ks)
    ax.set_xlabel("Số bài đã nghe trong phiên", fontsize=9, color=INK2)
    ax.set_ylabel("NDCG@10", fontsize=9, color=INK2)
    ax.set_title(f"Gợi ý theo số bài đã nghe trong phiên (validation, {out['common_queries']} truy vấn chung)",
                 fontsize=10, color=INK, loc="left")
    ax.legend(frameon=False, fontsize=8, labelcolor=INK2)
    fig.tight_layout()
    FIG.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG / "session_curve.png", dpi=150)
    plt.close(fig)


SENS_K = (1, 2, 5)
SENS_AXES = {"N": (1, 5), "lam": (0.0, 0.35, 0.9), "art_w": (2, 8), "art_recent": (0, 2), "art_prefix": (2.5, 10),
             "als_w": (0, 0.2, 0.4), "knn_w": (0.5, 2, 3), "mk_w": (0, 0.5, 2), "gamma": (0, 0.2)}


def sensitivity():
    """Upper bound of what per-length parameters could gain: change ONE parameter of B at a time at k = 1, 2, 5.
    The best value is picked on the same validation queries, so the gain is optimistic (it will shrink on test)."""
    ds = load_dataset()
    pB = json.loads((RES / "step7_params.json").read_text(encoding="utf-8"))["B"]["params"]
    out = {"note": "Đổi từng tham số của B, chọn trên chính validation → mức lời là cận trên lạc quan.", "by_k": {}}
    for k in SENS_K:
        R = _AB(ds, k, phase=VAL, mode="tune")
        base = R.run(pB)
        rows, best = [], (base["ndcg@10"], None)
        for key, values in SENS_AXES.items():
            for v in values:
                if v == pB.get(key):
                    continue
                r = R.run({**pB, key: v})
                rows.append({"param": key, "value": v, "ndcg@10": r["ndcg@10"]})
                if r["ndcg@10"] > best[0]:
                    best = (r["ndcg@10"], {key: v}, r["_per_query"]["ndcg"])
                print(f"k={k} {key}={v}: {r['ndcg@10']:.4f} (B {base['ndcg@10']:.4f})", flush=True)
        entry = {"ndcg@10_B": base["ndcg@10"], "best_change": best[1], "ndcg@10_best": best[0],
                 "gain": best[0] - base["ndcg@10"], "rows": rows}
        if best[1] is not None:
            d = np.asarray(best[2]) - np.asarray(base["_per_query"]["ndcg"])
            entry["gain_ci95_paired"] = bootstrap_ci(d)
        out["by_k"][str(k)] = entry
        print(f"k={k}: B {base['ndcg@10']:.4f}, best single change {best[1]} -> {best[0]:.4f}", flush=True)
    (RES / "session_curve_sensitivity.json").write_text(json.dumps(out, indent=2, ensure_ascii=False),
                                                         encoding="utf-8")


COLD_APP_V2 = "Người mới, v2 (Acold khi 0 bài, Bcold từ 1 bài)"
COLD_APP_V1 = "Người mới, v1 (tham số A / B)"
COLD_ALWAYS_A = "Người mới, luôn tham số Acold"
WARM_APP = "Có lịch sử (mục 6.4, quy tắc của app)"


def cold_curve():
    """The same curve for NEW users (cold-start simulation, scripts/bench/cold.py): history hidden, seeds = top 3
    artists + top 3 replayed songs, as the app's form. v2 parameters are the validation-tuned ones of Acold / Bcold
    (md/results/v2_val_*.json); validation only, test is never read. Same queries and common set as main()."""
    from scripts.v2_experiments import Runner, v1_params
    t0 = time.time()
    ds = load_dataset()
    val = {sc: json.loads((RES / f"v2_val_{sc}.json").read_text(encoding="utf-8")) for sc in ("Acold", "Bcold")}
    pAc, pBc = val["Acold"]["v2_params"], val["Bcold"]["v2_params"]
    pA, pB = v1_params("A"), v1_params("B")
    per_k = {}
    for k in KS:
        R = Runner(ds, "Acold" if k == 0 else "Bcold", prefix=k)
        configs = {COLD_APP_V2: pAc if k == 0 else pBc, COLD_APP_V1: pA if k == 0 else pB, COLD_ALWAYS_A: pAc}
        keys = list(zip(R.q.frame["user"].values.tolist(), R.q.frame["sess"].values.tolist()))
        rows = {"keys": keys, "n_targets": R.q.frame["n_targets"].values.tolist(), "models": {}}
        for name, p in configs.items():
            r = R.run(p)
            rows["models"][name] = {"ndcg": r["_per_query"]["ndcg"], "ndcg@10": r["ndcg@10"],
                                    "recall@10": r["recall@10"], "distinct_artists@10": r["distinct_artists@10"],
                                    "new_artist_share@10": r["new_artist_share@10"]}
            print(f"k={k} {name:48s} N@10 {r['ndcg@10']:.4f}  artists {r['distinct_artists@10']:.2f}  "
                  f"new {r['new_artist_share@10']:.2f} ({len(keys)} truy vấn)", flush=True)
        per_k[k] = rows
    common = set(per_k[0]["keys"])
    for k in KS:
        common &= set(per_k[k]["keys"])
    warm = json.loads((RES / "session_curve.json").read_text(encoding="utf-8"))
    out = {"ks": list(KS), "common_queries": len(common), "warm_common_queries": warm["common_queries"],
           "params": {"Acold": pAc, "Bcold": pBc}, "by_k": {}}
    for k in KS:
        rows = per_k[k]
        sel = np.array([key in common for key in rows["keys"]])
        entry = {"queries_all": len(rows["keys"]), "models": {}}
        for name, m in rows["models"].items():
            nd = np.asarray(m["ndcg"])
            entry["models"][name] = {"ndcg@10_common": float(nd[sel].mean()), "ndcg@10_common_ci95": bootstrap_ci(nd[sel]),
                                     **{x: m[x] for x in ("ndcg@10", "recall@10", "distinct_artists@10",
                                                          "new_artist_share@10")}}
        entry["models"][WARM_APP] = {"ndcg@10_common": warm["by_k"][str(k)]["models"][APP]["ndcg@10_common"]}
        out["by_k"][str(k)] = entry
    out["seconds"] = round(time.time() - t0, 1)
    (RES / "session_curve_cold.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    cold_figure(out)
    print(f"common queries: {len(common)} (warm curve: {warm['common_queries']}); done in {out['seconds']}s")


def cold_figure(out):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ks = out["ks"]
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    styles = {COLD_APP_V2: (BLUE, "-", 2.4), COLD_APP_V1: (ORANGE, "--", 1.4),
              COLD_ALWAYS_A: ("#6c4cc2", ":", 1.6), WARM_APP: (GRAY, "-", 1.2)}
    # Display labels (the JSON keys above stay as stored).
    labels = {COLD_APP_V2: "Người mới, mô hình chính (Acold khi 0 bài, Bcold từ 1 bài)",
              COLD_APP_V1: "Người mới, trước bước cuối (tham số A / B)",
              COLD_ALWAYS_A: COLD_ALWAYS_A, WARM_APP: "Có lịch sử (mục 4.4)"}
    for name, (col, ls, lw) in styles.items():
        ys = [out["by_k"][str(k)]["models"][name]["ndcg@10_common"] for k in ks]
        ax.plot(ks, ys, color=col, linestyle=ls, linewidth=lw, marker="o", markersize=4, label=labels[name])
        if name == COLD_APP_V2:
            for x, y in zip(ks, ys):
                ax.annotate(f(y, 3), (x, y), textcoords="offset points", xytext=(0, 7), ha="center",
                            fontsize=8, color=INK)
    style(ax, "y")
    ax.set_xticks(ks)
    ax.set_xlabel("Số bài đã nghe trong phiên", fontsize=9, color=INK2)
    ax.set_ylabel("NDCG@10", fontsize=9, color=INK2)
    ax.set_title(f"Người mới: gợi ý theo số bài đã nghe (validation, {out['common_queries']} truy vấn chung)",
                 fontsize=10, color=INK, loc="left")
    ax.legend(frameon=False, fontsize=8, labelcolor=INK2)
    fig.tight_layout()
    FIG.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG / "session_curve_cold.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    import sys
    {"sens": sensitivity, "cold": cold_curve}.get(sys.argv[1] if sys.argv[1:] else "", main)()
