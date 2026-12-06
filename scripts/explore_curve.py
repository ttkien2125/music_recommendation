"""Trade-off of the app's "explore" mode (scripts/app/recommender.py): at most m songs of artists the user already
knows, the other places go to the best song of each new artist. Validation only (tune mode), locked parameters;
this chooses the app's knob EXPLORE_MAX_KNOWN, not a model parameter, and test is never read.

For m in M_VALUES, scenarios A and B: NDCG@10 / Recall@10 (accuracy cost) against known-artist share, novelty,
artist diversity and the rate of hitting a song by a NEW artist (what exploration is for).

Run:
    .venv\\Scripts\\python -m scripts.explore_curve
Results: md/results/explore_curve.json, md/results/figures/explore_curve.png
"""

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import json
import time

import numpy as np

from scripts.bench.data import VAL, load_dataset
from scripts.bench.evaluate import K, recommend
from scripts.bench.models import MostPop
from scripts.bench.queries import PREFIX_B
from scripts.l8_eval import accuracy, beyond
from scripts.run_experiments import PARAMS_FILE, RESULTS, _AB

M_VALUES = (0, 1, 2, 3, 4, 5, 7)


def _top(s, k):
    k = min(k, len(s))
    idx = np.argpartition(-s, k - 1)[:k]
    idx = idx[np.isfinite(s[idx])]
    return idx[np.argsort(-s[idx], kind="stable")]


def explore_top(s, known_item, item_artist, m, k=K):
    """Same selection as Recommender.recommend(mode='explore') with EXPLORE_MAX_KNOWN = m."""
    top_known = _top(np.where(known_item, s, -np.inf), m) if m > 0 else np.zeros(0, np.int64)
    cand = _top(np.where(known_item, -np.inf, s), 50 * k)
    _, first = np.unique(item_artist[cand], return_index=True)
    top_new = cand[np.sort(first)][:k - len(top_known)]
    if len(top_known) + len(top_new) < k:
        top_known = _top(np.where(known_item, s, -np.inf), k - len(top_new))
    top = np.concatenate([top_known, top_new]).astype(np.int64)
    top = top[np.argsort(-s[top], kind="stable")][:k]
    out = np.full(k, -1, np.int64)
    out[:len(top)] = top
    return out


def explore_recs(R, p, ms):
    from scripts.bench.hybrid import Hybrid
    ds = R.ds
    tau, w = p.get("tau"), p.get("w_artist", 0.0)
    hp = {k: v for k, v in p.items() if k not in ("tau", "w_artist", "factors")}
    h = Hybrid(ds, R.model(tau, w), R.context(tau), R.features(p.get("N", 1)), hp)
    items = ds.ev["item"].values
    out = {m: np.full((len(R.q), K), -1, np.int64) for m in ms}
    for start in range(0, len(R.q), 64):
        idx = np.arange(start, min(start + 64, len(R.q)))
        S = np.asarray(h.score(R.v, idx), np.float32)
        for j, q in enumerate(idx):
            s = S[j]
            s[R.q.history[q]] = -np.inf
            known = np.zeros(ds.n_artists, bool)
            lo, hi = R.q.frame["hist_lo"].iat[q], R.q.frame["hist_hi"].iat[q]
            known[ds.item_artist[items[lo:hi]]] = True
            ki = known[ds.item_artist]
            for m in ms:
                out[m][q] = explore_top(s, ki, ds.item_artist, m)
    return out


def main():
    t0 = time.time()
    ds = load_dataset()
    locked = json.loads(PARAMS_FILE.read_text(encoding="utf-8"))
    res = {"m_values": list(M_VALUES), "scenarios": {}}
    for sc, prefix in (("A", 0), ("B", PREFIX_B)):
        p = locked[sc]["params"]
        R = _AB(ds, prefix, phase=VAL, mode="tune")
        base = R.context(None)
        V = R.model(None, 0.0).V
        Vn = V / np.maximum(np.linalg.norm(V, axis=1, keepdims=True), 1e-12)
        mp = MostPop().fit(base)
        prim = recommend(lambda idx: mp.score(R.q, idx), R.q)
        from scripts.l8_eval import ab_recs
        variants = {"accurate": ab_recs(R, p)}
        variants.update({f"explore_m{m}": r for m, r in explore_recs(R, p, M_VALUES).items()})
        rows = {}
        for name, recs in variants.items():
            acc = accuracy(recs, R.q.targets)
            bey = beyond(recs, R.q, ds, base.support, Vn, prim)
            rows[name] = {"ndcg@10": float(acc["ndcg"].mean()), "recall@10": float(acc["recall"].mean()),
                          "hit@10": float(acc["hit"].mean()),
                          **{k: float(np.nanmean(v)) for k, v in bey.items()}}
            r = rows[name]
            print(f"[{sc}] {name:12s} N@10 {r['ndcg@10']:.4f} R@10 {r['recall@10']:.4f} known {r['known_artist']:.3f} "
                  f"newart-hit {r['new_artist_hit']:.3f} nov {r['novelty']:.2f} div {r['artist_div']:.3f}", flush=True)
        res["scenarios"][sc] = {"queries": len(R.q), "rows": rows}
    res["seconds"] = round(time.time() - t0, 1)
    (RESULTS / "explore_curve.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    figure(res)


def figure(res):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter
    from scripts.baseline_report import BLUE, FIG, INK, INK2, ORANGE, f, style
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 3.9))
    for ax, sc in zip(axes, ("A", "B")):
        rows = res["scenarios"][sc]["rows"]
        ms = res["m_values"]
        nd = [rows[f"explore_m{m}"]["ndcg@10"] for m in ms]
        nh = [rows[f"explore_m{m}"]["new_artist_hit"] for m in ms]
        ax.plot(ms, nd, color=BLUE, marker="o", markersize=4, label="NDCG@10 (chế độ khám phá)")
        ax.axhline(rows["accurate"]["ndcg@10"], color=BLUE, linestyle=":", linewidth=1.2,
                   label=f"NDCG@10 chế độ chính xác ({f(rows['accurate']['ndcg@10'], 3)})")
        style(ax, "y")
        ax.set_xlabel("m = số bài tối đa của nghệ sĩ quen trong 10 gợi ý", fontsize=8, color=INK2)
        ax.set_xticks(ms)
        ax2 = ax.twinx()
        ax2.plot(ms, nh, color=ORANGE, marker="s", markersize=4, label="Tỉ lệ truy vấn trúng bài của nghệ sĩ mới")
        ax2.axhline(rows["accurate"]["new_artist_hit"], color=ORANGE, linestyle=":", linewidth=1.2)
        ax2.spines[["top"]].set_visible(False)
        ax2.tick_params(colors=INK2, labelsize=8)
        ax2.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{100 * v:g}%".replace(".", ",")))
        ax.set_title(f"Kịch bản {sc} (validation)", fontsize=9, color=INK, loc="left")
    h1, l1 = axes[0].get_legend_handles_labels()
    h2, l2 = axes[0].get_figure().axes[2].get_legend_handles_labels()
    fig.legend(h1 + h2, [l1[0], "NDCG@10 chế độ chính xác (đường chấm)", l2[0] + " (trục phải)"],
               frameon=False, fontsize=8, loc="lower center", ncol=3, labelcolor=INK2)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(FIG / "explore_curve.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["figs"]:
        figure(json.loads((RESULTS / "explore_curve.json").read_text(encoding="utf-8")))
    else:
        main()
