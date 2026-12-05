"""Check that the online recommender (scripts/app/recommender.py) scores exactly like the benchmark scorer
(scripts/bench/hybrid.Hybrid) with the locked parameters, on validation queries of scenarios A and B.

Both use the same fitted ALS (tune mode, learn on train), so the check isolates the scoring formula.
The reference is scored one query at a time, like the API: Hybrid scored in batches differs from itself scored
one by one by up to ~1e-3 (float32 matrix products of different shapes), which is also printed.
Validation only; test is never read.

Run:
    .venv\\Scripts\\python -m scripts.app.check_equivalence
"""

import json

import numpy as np

from scripts.app.recommender import PARAMS_FILE, Recommender, Request, build
from scripts.bench.data import VAL, learn_mask, load_dataset
from scripts.bench.hybrid import Hybrid, recent_rows
from scripts.bench.queries import PREFIX_B
from scripts.run_experiments import _AB

N_QUERIES = 40


def main():
    ds = load_dataset()
    locked = json.loads(PARAMS_FILE.read_text(encoding="utf-8"))
    ev_item, ev_artist = ds.ev["item"].values, ds.ev["artist"].values
    rec = None
    for sc, prefix in (("A", 0), ("B", PREFIX_B)):
        p = locked[sc]["params"]
        R = _AB(ds, prefix, phase=VAL, mode="tune")
        als = R.model(p["tau"], 0.0)
        if rec is None:
            rec = Recommender(build(learn=learn_mask(ds, "tune"), t_cut=ds.t1, als=als))
        hp = {k: v for k, v in p.items() if k not in ("tau", "w_artist", "factors")}
        feats = R.features(p.get("N", 1))
        h = Hybrid(ds, als, R.context(p["tau"]), feats, hp)
        v = R.v
        idx = np.arange(min(N_QUERIES, len(v)))
        batch = h.score(v, idx)
        ref = np.vstack([h.score(v, np.array([i])) for i in idx])
        f = np.isfinite(ref)
        batch_diff = float(np.max(np.abs(batch[f] - ref[f])))
        q_slots = R.slot["query"]
        n_ok, worst = 0, 0.0
        for n, i in enumerate(idx):
            lo, hi, ss = v.lo[i], v.hi[i], v.s_start[i]
            rr = recent_rows(v, i, R.s_lo, p.get("N", 1))
            req = Request(ev_item[lo:ss], ev_artist[lo:ss], R.slot["rows"][lo:ss], ev_item[rr], ev_artist[rr],
                          ev_item[ss:hi], ev_artist[ss:hi], als.U[v.user[i]], int(q_slots[i]),
                          session_slots=R.slot["rows"][ss:hi])
            s, _, _ = rec.score(req, hp)
            a, b = ref[n], s
            same_inf = np.array_equal(np.isinf(a), np.isinf(b))
            fin = np.isfinite(a)
            diff = float(np.max(np.abs(a[fin] - b[fin]))) if fin.any() else 0.0
            top_a = np.argsort(-a)[:10]
            top_b = np.argsort(-b)[:10]
            worst = max(worst, diff)
            # top-10 must carry the same scores (songs with exactly tied scores may come in another order)
            top_ok = np.array_equal(top_a, top_b)
            n_ok += top_ok
            if not same_inf or diff > 1e-5 or not top_ok:
                print(f"[{sc}] query {i}: MISMATCH inf={same_inf} maxdiff={diff:.2e} top10_ok={top_ok}")
        print(f"[{sc}] {len(idx)} queries: top-10 identical in {n_ok}/{len(idx)}, max |Δscore| = {worst:.2e} "
              f"(reference batched vs one-by-one: {batch_diff:.2e})", flush=True)


if __name__ == "__main__":
    main()
