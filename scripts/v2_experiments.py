"""v2 (07/12/2026): Deezer similar artists + genres + cold-start simulation. Validation only in `tune`;
`test` scores test ONCE per scenario with the parameters written by `tune` (refuses to run twice).

Scenarios: A, B (users with history, as Bước 7) and Acold, Bcold (same queries, history replaced by form-like
seeds, scripts/bench/cold.py). v1 = locked md/results/step7_params.json (A params for A/Acold, B for B/Bcold).

    .venv\\Scripts\\python -m scripts.v2_experiments check A          # v1 reproduces the locked validation score
    .venv\\Scripts\\python -m scripts.v2_experiments tune A           # one scenario per process (run in parallel)
    .venv\\Scripts\\python -m scripts.v2_experiments robust Acold     # seed variants with the chosen parameters
    .venv\\Scripts\\python -m scripts.v2_experiments test A B Acold Bcold
Results: md/results/v2_val_<sc>.json, v2_params.json, v2_test_<sc>.json
"""

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import json
import sys
import time

import numpy as np

from scripts.bench.data import TEST, VAL, load_dataset
from scripts.bench.evaluate import bootstrap_ci, evaluate, recommend
from scripts.bench.queries import PREFIX_B
from scripts.run_experiments import PARAMS_FILE, RESULTS, _AB, _grid, public

V2_PARAMS = RESULTS / "v2_params.json"
SCENARIOS = ("A", "B", "Acold", "Bcold")


class Runner(_AB):
    """_AB plus cold-start features and diversity metrics."""

    def __init__(self, ds, scenario, phase=VAL, mode="tune", variant="top3", prefix=None):
        self.scenario, self.cold, self.variant = scenario, scenario.endswith("cold"), variant
        if prefix is None:
            prefix = 0 if scenario.startswith("A") else PREFIX_B
        super().__init__(ds, prefix, phase, mode)
        self.cold_cache = {}

    def features(self, N, w_song=3.0, tau=None):
        if not self.cold:
            return super().features(N)
        from scripts.bench.cold import ColdFeatures
        key = (self.variant, w_song, tau)
        if key not in self.cold_cache:
            base = self.context(None)
            self.cold_cache[key] = ColdFeatures(self.ds, self.v, self.KNN, self.TR, base.pop,
                                                self.model(tau, 0.0), self.variant, w_song)
        return self.cold_cache[key]

    def run(self, p):
        from scripts.bench.hybrid import Hybrid
        tau, w = p.get("tau"), p.get("w_artist", 0.0)    # same ALS as the app (seeds are folded into it)
        ctx = self.context(tau)
        hp = {k: v for k, v in p.items() if k not in ("tau", "w_artist", "factors", "w_song")}
        model = self.model(tau, w)
        f = (self.features(p.get("N", 1), p.get("w_song", 3.0), tau) if self.cold
             else self.features(p.get("N", 1)))
        h = Hybrid(self.ds, model, ctx, f, hp)
        recs = recommend(lambda idx: h.score(self.v, idx), self.q, max_per_artist=p.get("max_per_artist", 0),
                         item_artist=self.ds.item_artist)
        base = self.context(None)
        r = evaluate(recs, self.q, base.support, h.scorable, base.pop, base.n_items)
        r.update(self.diversity(recs, f))
        return r

    def diversity(self, recs, f):
        """Distinct artists in the top-10 and share of songs by artists the user had not heard before."""
        ia = self.ds.item_artist
        arts = self.ds.ev["artist"].values
        n_art, new = [], []
        for i, r in enumerate(recs):
            r = r[r >= 0]
            if len(r) == 0:
                continue
            a = ia[r]
            if self.cold:              # seeds + songs of the current session
                known = (set(f.seeds[i][0].tolist()) | set(ia[f.seeds[i][1]].tolist())
                         | set(arts[self.v.s_start[i]:self.v.hi[i]].tolist()))
            else:
                known = set(arts[self.v.lo[i]:self.v.hi[i]].tolist())
            n_art.append(len(set(a.tolist())))
            new.append(np.mean([x not in known for x in a]))
        return {"distinct_artists@10": float(np.mean(n_art)), "new_artist_share@10": float(np.mean(new))}


def v1_params(scenario):
    locked = json.loads(PARAMS_FILE.read_text(encoding="utf-8"))
    return dict(locked["A" if scenario.startswith("A") else "B"]["params"])


def _summary(r):
    return {k: r[k] for k in ("ndcg@10", "recall@10", "hit@10", "distinct_artists@10", "new_artist_share@10",
                              "catalog_coverage", "mean_log_pop", "coverage_ceiling") if k in r}


def _search(R, base, axes, label, log):
    best, t0 = None, time.time()
    for g in _grid(**axes):
        p = {**base, **g}
        r = R.run(p)
        log.append({"stage": label, **g, **_summary(r)})
        if best is None or r["ndcg@10"] > best[1]["ndcg@10"] + 1e-12:
            best = (p, r)
    print(f"[{R.scenario}] {label}: {len(log)} settings so far, best ndcg@10 {best[1]['ndcg@10']:.4f} "
          f"({time.time() - t0:.0f}s) {({k: best[0][k] for k in axes})}", flush=True)
    return best


def _scale(v, fs, floor=0.0):
    return tuple(sorted({round(max(floor, v * f), 4) for f in fs}))


def tune(scenario):
    ds = load_dataset()
    R = Runner(ds, scenario)
    v1 = v1_params(scenario)
    log = []
    r1 = R.run(v1)
    log.append({"stage": "v1", **_summary(r1)})
    print(f"[{scenario}] v1 ndcg@10 {r1['ndcg@10']:.4f}  artists {r1['distinct_artists@10']:.2f}  "
          f"new {r1['new_artist_share@10']:.2f}", flush=True)
    p, _ = _search(R, v1, dict(beta=(0, 0.25, 0.5, 1, 2), gen_w=(0, 0.5, 1, 2, 4), gen_var=("coarse", "fine")),
                   "1a beta x gen_w x gen_var", log)
    ax = dict(art_eps=(1e-5, 1e-3, 1e-2), art_w=_scale(p["art_w"], (0.5, 1, 1.5)), max_per_artist=(0, 2, 3, 5))
    if R.cold:
        ax["w_song"] = (1, 3, 10)
    p, _ = _search(R, p, ax, "1b eps x art_w x cap" + (" x w_song" if R.cold else ""), log)
    ax = dict(als_w=_scale(p["als_w"], (0.5, 1, 2)), knn_w=_scale(p["knn_w"], (0.5, 1, 2)),
              beta=_scale(p["beta"], (0.5, 1, 2)) if p["beta"] else (0,),
              gen_w=_scale(p["gen_w"], (0.5, 1, 2)) if p["gen_w"] else (0,))
    key = "art_recent" if scenario.startswith("A") else "art_prefix"
    ax[key] = _scale(p.get(key, 0), (0.5, 1, 2)) if p.get(key, 0) else (0, 1)
    ax["mk_w"] = _scale(p["mk_w"], (0.5, 1, 2)) if p["mk_w"] else (0, 0.3)
    p, r2 = _search(R, p, ax, "2 joint", log)
    diff = r2["_per_query"]["ndcg"] - r1["_per_query"]["ndcg"]
    out = {"scenario": scenario, "phase": "validation", "queries": len(R.q), "v1_params": v1, "v2_params": p,
           "v1": _summary(r1), "v2": _summary(r2),
           "v1_ndcg@10_ci95": bootstrap_ci(r1["_per_query"]["ndcg"]),
           "v2_ndcg@10_ci95": bootstrap_ci(r2["_per_query"]["ndcg"]),
           "diff_ndcg@10": float(diff.mean()), "diff_ndcg@10_ci95": bootstrap_ci(diff),
           "settings_tried": len(log) - 1, "grid": log, "tuned_at": time.strftime("%Y-%m-%d %H:%M:%S")}
    (RESULTS / f"v2_val_{scenario}.json").write_text(json.dumps(out, indent=2, ensure_ascii=False, default=str),
                                                     encoding="utf-8")
    print(f"[{scenario}] v1 {r1['ndcg@10']:.4f} -> v2 {r2['ndcg@10']:.4f}  diff CI {out['diff_ndcg@10_ci95']}  "
          f"artists {r1['distinct_artists@10']:.2f} -> {r2['distinct_artists@10']:.2f}", flush=True)


def robust(scenario, extra=False):
    """Seed variants (cold scenarios), validation, with the tuned v2 and v1 parameters. extra: the extended set
    (other random draws, full form, few artists + many songs, random artists of the whole history)."""
    from scripts.bench.cold import EXTRA_VARIANTS, VARIANTS
    ds = load_dataset()
    val = json.loads((RESULTS / f"v2_val_{scenario}.json").read_text(encoding="utf-8"))
    out = {}
    for var in (EXTRA_VARIANTS if extra else VARIANTS):
        R = Runner(ds, scenario, variant=var)
        out[var] = {"v1": _summary(R.run(val["v1_params"])), "v2": _summary(R.run(val["v2_params"]))}
        print(f"[{scenario} {var}] v1 {out[var]['v1']['ndcg@10']:.4f}  v2 {out[var]['v2']['ndcg@10']:.4f}", flush=True)
    val["robustness_extra" if extra else "robustness"] = out
    (RESULTS / f"v2_val_{scenario}.json").write_text(json.dumps(val, indent=2, ensure_ascii=False, default=str),
                                                     encoding="utf-8")


def lock(scenarios=SCENARIOS):
    """Collect the tuned parameters into v2_params.json (before any test scoring)."""
    out = {}
    for sc in scenarios:
        val = json.loads((RESULTS / f"v2_val_{sc}.json").read_text(encoding="utf-8"))
        out[sc] = {"params": val["v2_params"], "val_v1": val["v1"]["ndcg@10"], "val_v2": val["v2"]["ndcg@10"],
                   "val_diff_ci95": val["diff_ndcg@10_ci95"]}
    out["locked_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
    V2_PARAMS.write_text(json.dumps(out, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
    print(json.dumps(out, indent=2, ensure_ascii=False, default=str))


def test(scenarios=SCENARIOS):
    locked = json.loads(V2_PARAMS.read_text(encoding="utf-8"))
    ds = load_dataset()
    for sc in scenarios:
        f = RESULTS / f"v2_test_{sc}.json"
        if f.exists():
            print(f"[{sc}] already scored ({f.name}); refusing to score again.")
            continue
        R = Runner(ds, sc, phase=TEST, mode="final")
        res = {"queries": len(R.q)}
        r1, r2 = R.run(v1_params(sc)), R.run(locked[sc]["params"])
        diff = r2["_per_query"]["ndcg"] - r1["_per_query"]["ndcg"]
        res.update({"v1": _summary(r1), "v2": _summary(r2), "v1_ndcg@10_ci95": bootstrap_ci(r1["_per_query"]["ndcg"]),
                    "v2_ndcg@10_ci95": bootstrap_ci(r2["_per_query"]["ndcg"]), "diff_ndcg@10": float(diff.mean()),
                    "diff_ndcg@10_ci95": bootstrap_ci(diff), "params": locked[sc]["params"],
                    "scored_at": time.strftime("%Y-%m-%d %H:%M:%S")})
        f.write_text(json.dumps(res, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
        print(f"[{sc} test] v1 {r1['ndcg@10']:.4f}  v2 {r2['ndcg@10']:.4f}  diff CI {res['diff_ndcg@10_ci95']}",
              flush=True)


def check(scenario):
    """v1 through the v2 code path reproduces the locked validation NDCG@10 (A 0.0240, B 0.2184)."""
    ds = load_dataset()
    R = Runner(ds, scenario)
    t0 = time.time()
    r = R.run(v1_params(scenario))
    print(f"[{scenario}] v1 ndcg@10 {r['ndcg@10']:.6f}  ({time.time() - t0:.0f}s)  "
          f"artists {r['distinct_artists@10']:.2f}  new {r['new_artist_share@10']:.2f}", flush=True)


if __name__ == "__main__":
    cmd, args = sys.argv[1], tuple(sys.argv[2:])
    {"tune": lambda: [tune(s) for s in args], "robust": lambda: [robust(s) for s in args],
     "robust2": lambda: [robust(s, extra=True) for s in args],
     "lock": lambda: lock(args or SCENARIOS), "test": lambda: test(args or SCENARIOS),
     "check": lambda: [check(s) for s in args]}[cmd]()
