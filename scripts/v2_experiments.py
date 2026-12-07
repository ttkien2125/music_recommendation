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

    def run(self, p, return_recs=False):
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
        return (r, recs, f) if return_recs else r

    def known_artists(self, i, f):
        """Artists the user is known to like at query i (cold: seeds + session; warm: history + session)."""
        ia, arts = self.ds.item_artist, self.ds.ev["artist"].values
        if self.cold:
            return (set(f.seeds[i][0].tolist()) | set(ia[f.seeds[i][1]].tolist())
                    | set(arts[self.v.s_start[i]:self.v.hi[i]].tolist()))
        return set(arts[self.v.lo[i]:self.v.hi[i]].tolist())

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


def newartist(scenarios=SCENARIOS):
    """Measurement only, after test scoring (item 11g, approved 07/12): with the LOCKED v1/v2 parameters, how often
    the top-10 hits a target song by an artist the user did not know (seeds/history + session). Checks first that
    NDCG@10 equals the scored test files. Writes md/results/v2_test_newartist.json."""
    locked = json.loads(V2_PARAMS.read_text(encoding="utf-8"))
    ds = load_dataset()
    ia = ds.item_artist
    out = {"note": "measurement only with locked parameters, after test scoring; parameters not re-chosen"}
    for sc in scenarios:
        scored = json.loads((RESULTS / f"v2_test_{sc}.json").read_text(encoding="utf-8"))
        R = Runner(ds, sc, phase=TEST, mode="final")
        res = {}
        for name, p in (("v1", v1_params(sc)), ("v2", locked[sc]["params"])):
            r, recs, f = R.run(p, return_recs=True)
            assert abs(r["ndcg@10"] - scored[name]["ndcg@10"]) < 1e-9, (sc, name, r["ndcg@10"])
            n_q = n_tgt_new = hit_new = q_new = q_hit = 0
            for i, (rec, tgt) in enumerate(zip(recs, R.q.targets)):
                known = R.known_artists(i, f)
                new_t = {int(t) for t in tgt if ia[t] not in known}
                if not new_t:
                    continue
                q_new += 1
                n_tgt_new += len(new_t)
                h = len(new_t & set(int(x) for x in rec[rec >= 0]))
                hit_new += h
                q_hit += h > 0
            res[name] = {"queries_with_new_artist_targets": q_new, "new_artist_targets": n_tgt_new,
                         "new_artist_hits": hit_new, "recall_new_artist@10": hit_new / max(n_tgt_new, 1),
                         "hit_new_artist@10": q_hit / max(q_new, 1), "ndcg@10_check": r["ndcg@10"]}
            print(f"[{sc} {name}] hits on new-artist songs {hit_new}/{n_tgt_new}, queries hit {q_hit}/{q_new}", flush=True)
        out[sc] = res
    out["measured_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
    (RESULTS / "v2_test_newartist.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")


DISCOVER_FROM = "Acold"     # the discovery slots score unheard artists with the similar-artist / genre knobs of Acold
DISCOVER_KEYS = ("beta", "art_eps", "gen_w", "gen_var")


def discover_params(p, locked):
    """Parameters of the discovery list: the scenario's locked weights + Acold's similar-artist and genre knobs."""
    return {**p, **{k: locked[DISCOVER_FROM]["params"][k] for k in DISCOVER_KEYS}}


def mixed_recs(R, p, pd_, d, k=10, batch=64):
    """Top-k = first k-d of the main list + d songs of artists the user does not know, best by the discovery score,
    one per artist (app policy "7 + 3"). Returns (recs, features, number of discovery songs actually placed)."""
    from scripts.bench.evaluate import cap_per_artist
    from scripts.bench.hybrid import Hybrid
    tau = p.get("tau")
    ctx = R.context(tau)
    f = (R.features(p.get("N", 1), p.get("w_song", 3.0), tau) if R.cold else R.features(p.get("N", 1)))
    clean = lambda q: {a: b for a, b in q.items() if a not in ("tau", "w_artist", "factors", "w_song")}
    model = R.model(tau, p.get("w_artist", 0.0))
    h1 = Hybrid(R.ds, model, ctx, f, clean(p))
    h2 = Hybrid(R.ds, model, ctx, f, clean(pd_)) if d else None
    ia = R.ds.item_artist
    n = len(R.q)
    out = np.full((n, k), -1, np.int64)
    placed = 0
    for start in range(0, n, batch):
        idx = np.arange(start, min(start + batch, n))
        s1 = np.asarray(h1.score(R.v, idx), np.float32)
        s2 = np.asarray(h2.score(R.v, idx), np.float32) if d else None
        for j, q in enumerate(idx):
            s1[j, R.q.history[q]] = -np.inf
            top = np.argpartition(-s1[j], k)[:k]
            top = top[np.argsort(-s1[j][top], kind="stable")]
            top = top[np.isfinite(s1[j][top])]
            disc = np.zeros(0, np.int64)
            if d:
                row = s2[j]
                row[R.q.history[q]] = -np.inf
                known = np.fromiter(R.known_artists(q, f), np.int64)
                row[np.isin(ia, known)] = -np.inf
                cand = np.argpartition(-row, 500)[:500]      # measured 07/12 with this pool: B, Bcold 2 + 8
                cand = cand[np.argsort(-row[cand], kind="stable")]   # placed 7.8 of 8 new artists on average
                cand = cand[np.isfinite(row[cand])]
                disc = cap_per_artist(cand, ia, d, 1)
                disc = disc[disc >= 0]
            placed += len(disc)
            main = [x for x in top if x not in set(disc.tolist())][:k - len(disc)]
            lst = np.asarray(main + disc.tolist(), np.int64)
            out[q, :len(lst)] = lst
    return out, f, placed


def discover(scenarios=("A", "B", "Acold", "Bcold"), slots=(0, 1, 2, 3, 4)):
    """VALIDATION only (08/12 decision "7 + 3"): cost and gain of reserving the last d of 10 places for artists the
    user does not know, chosen with the similar-artist knobs. Locked parameters are not changed; test not read.
    Writes md/results/discover_slots.json."""
    from scripts.bench.evaluate import per_query
    locked = json.loads(V2_PARAMS.read_text(encoding="utf-8"))
    ds = load_dataset()
    ia = ds.item_artist
    out = {"note": "validation only; app policy, model parameters unchanged", "discover_from": DISCOVER_FROM}
    for sc in scenarios:
        R = Runner(ds, sc)
        p = locked[sc]["params"]
        pd_ = discover_params(p, locked)
        rows, base = {}, None
        for d in slots:
            recs, f, placed = mixed_recs(R, p, pd_, d)
            rec, ndcg, hit = per_query(recs, R.q.targets)
            div = R.diversity(recs, f)
            hit_new = n_new = 0
            for i, (r, tgt) in enumerate(zip(recs, R.q.targets)):
                known = R.known_artists(i, f)
                nt = {int(t) for t in tgt if ia[t] not in known}
                if nt:
                    n_new += 1
                    hit_new += bool(nt & set(int(x) for x in r[r >= 0]))
            row = {"ndcg@10": float(ndcg.mean()), "recall@10": float(rec.mean()), "hit@10": float(hit.mean()),
                   **div, "queries_hit_new_artist": hit_new, "queries_with_new_artist_targets": n_new,
                   "discovery_songs_per_query": placed / len(R.q)}
            if base is None:
                base = ndcg
            else:
                row["diff_ndcg@10_ci95"] = bootstrap_ci(ndcg - base)
            rows[str(d)] = row
            print(f"[{sc} 10-{d}+{d}] ndcg {row['ndcg@10']:.4f}  artists {div['distinct_artists@10']:.2f}  "
                  f"new {div['new_artist_share@10']:.2f}  hit-new {hit_new}/{n_new}", flush=True)
        out[sc] = rows
    out["measured_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
    (RESULTS / "discover_slots.json").write_text(json.dumps(out, indent=2, ensure_ascii=False, default=str),
                                                 encoding="utf-8")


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
     "check": lambda: [check(s) for s in args], "newartist": lambda: newartist(args or SCENARIOS),
     "discover": lambda: discover(args or ("A", "B", "Acold", "Bcold"))}[cmd]()
