"""Check that the online recommender (scripts/app/recommender.py) scores exactly like the benchmark scorer
(scripts/bench/hybrid.Hybrid), on validation queries of scenarios A and B, for:
  - v1: the locked parameters (md/results/step7_params.json);
  - v2: the v2 parameters (md/results/v2_params.json if present, else a fixed v2 test setting);
  - cold: the same queries as form users (scripts/bench/cold.ColdFeatures vs Recommender.cold_request).

Both use the same fitted ALS (tune mode, learn on train), so the check isolates the scoring formula.
The reference is scored one query at a time, like the API: Hybrid scored in batches differs from itself scored
one by one by up to ~1e-3 (float32 matrix products of different shapes), which is also printed.
Validation only; test is never read.

Run:
    .venv\\Scripts\\python -m scripts.app.check_equivalence
"""

import json

import numpy as np

from scripts.app.recommender import PARAMS_FILE, V2_PARAMS_FILE, Recommender, Request, build
from scripts.bench.cold import ColdFeatures
from scripts.bench.data import VAL, learn_mask, load_dataset
from scripts.bench.hybrid import Hybrid, recent_rows
from scripts.bench.queries import PREFIX_B
from scripts.run_experiments import _AB

N_QUERIES = 40
V2_TEST = dict(beta=0.5, gen_w=1.0, art_eps=1e-3, gen_var="fine")      # used when v2 is not tuned yet


def compare(label, ref, scores):
    n_ok, worst = 0, 0.0
    for n, (a, b) in enumerate(zip(ref, scores)):
        same_inf = np.array_equal(np.isinf(a), np.isinf(b))
        fin = np.isfinite(a)
        diff = float(np.max(np.abs(a[fin] - b[fin]))) if fin.any() else 0.0
        top_ok = np.array_equal(np.argsort(-a)[:10], np.argsort(-b)[:10])
        worst = max(worst, diff)
        n_ok += top_ok
        if not same_inf or diff > 1e-4 or not top_ok:
            print(f"[{label}] query {n}: MISMATCH inf={same_inf} maxdiff={diff:.2e} top10_ok={top_ok}")
    print(f"[{label}] {len(ref)} queries: top-10 identical in {n_ok}/{len(ref)}, max |Δscore| = {worst:.2e}",
          flush=True)


def main():
    ds = load_dataset()
    locked = json.loads(PARAMS_FILE.read_text(encoding="utf-8"))
    v2 = json.loads(V2_PARAMS_FILE.read_text(encoding="utf-8")) if V2_PARAMS_FILE.exists() else {}
    ev_item, ev_artist = ds.ev["item"].values, ds.ev["artist"].values
    rec = None
    for sc, prefix in (("A", 0), ("B", PREFIX_B)):
        R = _AB(ds, prefix, phase=VAL, mode="tune")
        p1 = locked[sc]["params"]
        als = R.model(p1["tau"], 0.0)
        if rec is None:
            rec = Recommender(build(learn=learn_mask(ds, "tune"), t_cut=ds.t1, als=als))
        v = R.v
        idx = np.arange(min(N_QUERIES, len(v)))
        settings = [("v1", p1), ("v2", v2.get(sc, {}).get("params") or {**p1, **V2_TEST})]
        for name, p in settings:
            hp = {k: x for k, x in p.items() if k not in ("tau", "w_artist", "factors", "w_song")}
            h = Hybrid(ds, als, R.context(p["tau"]), R.features(p.get("N", 1)), hp)
            ref = np.vstack([h.score(v, np.array([i])) for i in idx])
            scores = []
            for i in idx:
                lo, hi, ss = v.lo[i], v.hi[i], v.s_start[i]
                rr = recent_rows(v, i, R.s_lo, p.get("N", 1))
                req = Request(ev_item[lo:ss], ev_artist[lo:ss], R.slot["rows"][lo:ss], ev_item[rr], ev_artist[rr],
                              ev_item[ss:hi], ev_artist[ss:hi], als.U[v.user[i]], int(R.slot["query"][i]),
                              session_slots=R.slot["rows"][ss:hi])
                scores.append(rec.score(req, hp)[0])
            compare(f"{sc} {name}", ref, scores)
        # cold-start (form) users: seeds from the history, scored by ColdFeatures and by cold_request
        pc = v2.get(sc + "cold", {}).get("params") or {**p1, **V2_TEST, "w_song": 3}
        hp = {k: x for k, x in pc.items() if k not in ("tau", "w_artist", "factors", "w_song")}
        w_song = int(round(pc.get("w_song", 3)))
        base = R.context(pc["tau"])
        cf = ColdFeatures(ds, v, R.KNN, R.TR, R.context(None).pop, als, "top3", w_song)
        h = Hybrid(ds, als, base, cf, hp)
        ref = np.vstack([h.score(v, np.array([i])) for i in idx])
        rec.params[sc + "cold"] = pc
        scores = []
        for i in idx:
            a_seed, s_seed = cf.seeds[i]
            sess = ev_item[v.s_start[i]:v.hi[i]].tolist()
            req, _ = rec.cold_request([int(a) for a in a_seed], [int(s) for s in s_seed], sess)
            scores.append(rec.score(req, hp)[0])
        compare(f"{sc} cold", ref, scores)


if __name__ == "__main__":
    main()
