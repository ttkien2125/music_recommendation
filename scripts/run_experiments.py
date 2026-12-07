"""Experiments. Validation only until parameters are locked (protocol §8–9); test is never scored here.

Bước 5 — baselines on validation for scenarios A and B (one model fit, two query sets):
    .venv\\Scripts\\python -m scripts.run_experiments step5
Results: md/results/step5_val.json
"""

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import itertools
import json
import sys
import time
from pathlib import Path

import numpy as np

from scripts.bench.data import VAL, load_dataset
from scripts.bench.evaluate import bootstrap_ci, evaluate, recommend
from scripts.bench.models import ALS, BPR, MostPop, make_context
from scripts.bench.queries import PREFIX_B, build_queries

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "md" / "results"

ALS_GRID = dict(factors=(32, 64, 128), reg=(0.01, 0.1), alpha=(5, 10, 40))
BPR_GRID = dict(factors=(64, 128), lr=(0.01, 0.05), reg=(0.01,))


def grid(g):
    keys = list(g)
    return [dict(zip(keys, v)) for v in itertools.product(*g.values())]


def run(model, ctx, qsets):
    if not hasattr(model, "fit_seconds"):
        t0 = time.time()
        model.fit(ctx)
        model.fit_seconds = time.time() - t0
    out = {"model": model.name, "params": model.params, "fit_seconds": round(model.fit_seconds, 1)}
    for name, q in qsets.items():
        t0 = time.time()
        recs = recommend(lambda idx: model.score(q, idx), q)
        r = evaluate(recs, q, ctx.support, model.scorable, ctx.pop, ctx.n_items)
        r["score_seconds"] = round(time.time() - t0, 1)
        out[name] = r
    return out


def public(r):
    return {k: ({kk: vv for kk, vv in v.items() if not kk.startswith("_")} if isinstance(v, dict) else v)
            for k, v in r.items()}


def step5():
    ds = load_dataset()
    ctx = make_context(ds, "tune")
    qsets = {"A": build_queries(ds, VAL, "tune"), "B": build_queries(ds, VAL, "tune", prefix=PREFIX_B)}
    print({k: len(q) for k, q in qsets.items()}, flush=True)

    runs = [run(MostPop(), ctx, qsets)]
    for p in grid(ALS_GRID):
        runs.append(run(ALS(**p), ctx, qsets))
        print(_line(runs[-1]), flush=True)
    for p in grid(BPR_GRID):
        runs.append(run(BPR(**p), ctx, qsets))
        print(_line(runs[-1]), flush=True)

    best = {}
    for sc in qsets:
        best[sc] = {}
        for name in ("MostPop", "ALS", "BPR"):
            r = max((x for x in runs if x["model"] == name), key=lambda x: x[sc]["ndcg@10"])
            pq = r[sc]["_per_query"]
            best[sc][name] = {"params": r["params"], "fit_seconds": r["fit_seconds"], **public(r)[sc],
                              "ndcg@10_ci95": bootstrap_ci(pq["ndcg"]),
                              "recall@10_ci95": bootstrap_ci(pq["recall"])}
    RESULTS.mkdir(parents=True, exist_ok=True)
    out = {"step": 5, "phase": "validation", "mode": "tune", "seed": 42,
           "queries": {k: len(q) for k, q in qsets.items()}, "best": best, "runs": [public(r) for r in runs]}
    (RESULTS / "step5_val.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    for sc in qsets:
        print(f"\n== Scenario {sc} (validation, {len(qsets[sc])} queries) ==")
        for name, r in best[sc].items():
            print(f"{name:8s} NDCG {r['ndcg@10']:.4f} {tuple(round(x, 4) for x in r['ndcg@10_ci95'])}  "
                  f"Recall {r['recall@10']:.4f}  Hit {r['hit@10']:.3f}  ceil {r['coverage_ceiling']:.3f}  "
                  f"cov {r['catalog_coverage']:.4f}  {r['params']}")


def _line(r):
    return (f"{r['model']:4s} {r['params']}  fit {r['fit_seconds']}s  "
            f"A ndcg {r['A']['ndcg@10']:.4f} rec {r['A']['recall@10']:.4f} | "
            f"B ndcg {r['B']['ndcg@10']:.4f} rec {r['B']['recall@10']:.4f}")


# ================================================================ Bước 6 — ablation on validation

BASE_ALS = dict(factors=64, reg=0.01, alpha=10)       # best ALS of Bước 5 (A and B)


class _AB:
    """Scenario A (prefix=0) or B (prefix=3). Default: validation queries, tune mode (learn on train).
    Caches models/features."""

    def __init__(self, ds, prefix, phase=VAL, mode="tune"):
        from scripts.bench.data import estimate_utc_offset
        from scripts.bench.hybrid import session_structures, slot_codes, view_from_queries
        self.ds, self.prefix, self.mode = ds, prefix, mode
        self.q = build_queries(ds, phase, mode, prefix=prefix)
        self.v = view_from_queries(ds, self.q)
        self.ctx_cache, self.model_cache, self.feat_cache = {}, {}, {}
        base = self.context(None)
        self.KNN, self.TR, self.s_lo = session_structures(ds, base.mask)
        self.slot = slot_codes(ds, self.v, estimate_utc_offset(ds, base.mask))

    def context(self, tau):
        if tau not in self.ctx_cache:
            self.ctx_cache[tau] = make_context(self.ds, self.mode, tau_days=tau)
        return self.ctx_cache[tau]

    def model(self, tau, w, factors=BASE_ALS["factors"]):
        if (tau, w, factors) not in self.model_cache:
            self.model_cache[(tau, w, factors)] = ALS(**{**BASE_ALS, "factors": factors}, w_artist=w).fit(
                self.context(tau))
        return self.model_cache[(tau, w, factors)]

    def features(self, N):
        from scripts.bench.hybrid import Features
        if N not in self.feat_cache:
            self.feat_cache[N] = Features(self.ds, self.v, self.s_lo, self.KNN, self.TR, N, self.slot)
        return self.feat_cache[N]

    def run(self, p):
        from scripts.bench.hybrid import Hybrid
        tau, w = p.get("tau"), p.get("w_artist", 0.0)
        ctx = self.context(tau)
        hp = {k: v for k, v in p.items() if k not in ("tau", "w_artist", "factors")}
        model = self.model(tau, w, p.get("factors", BASE_ALS["factors"]))
        h = Hybrid(self.ds, model, ctx, self.features(p.get("N", 1)), hp)
        recs = recommend(lambda idx: h.score(self.v, idx), self.q, max_per_artist=p.get("max_per_artist", 0),
                         item_artist=self.ds.item_artist)
        base = self.context(None)       # buckets/popularity always from raw learning data
        return evaluate(recs, self.q, base.support, h.scorable, base.pop, base.n_items)


def _grid(**axes):
    return [dict(zip(axes, v)) for v in itertools.product(*axes.values())]


def _uniq(gs):
    out, seen = [], set()
    for g in gs:
        key = tuple(sorted(g.items()))
        if key not in seen:
            seen.add(key)
            out.append(g)
    return out


def _ablate(runner, stages, key, label):
    """Greedy: each stage keeps the best setting (by validation `key`) and passes it on."""
    params, table = {}, []
    for name, grid in stages:
        t0, best, tried = time.time(), None, []
        for g in grid:
            r = runner.run({**params, **g})
            tried.append({"params": g, key: r[key]})
            if best is None or r[key] > best[1][key] + 1e-12:
                best = (g, r)
        params = {**params, **best[0]}
        row = {"stage": name, "chosen": best[0], "params": dict(params), "seconds": round(time.time() - t0, 1),
               **public({"m": best[1]})["m"], "grid": tried}
        pq = best[1].get("_per_query")
        if pq is not None:
            row["ndcg@10_ci95"] = bootstrap_ci(pq["ndcg"])
        table.append(row)
        print(f"[{label}] {name:28s} {key} {best[1][key]:.4f}  chosen {best[0]}  ({row['seconds']}s)", flush=True)
    return params, table


def ablation_ab(ds, scenario):
    prefix = 0 if scenario == "A" else PREFIX_B
    R = _AB(ds, prefix)
    Ns = (1, 3, 5) if scenario == "A" else (0, 1, 3, 5)
    lams = (0, 0.1, 0.3, 0.5) if scenario == "A" else (0, 0.1, 0.3, 0.5, 0.7)
    pres = (0,) if scenario == "A" else (0, 1, 5)
    stages = [
        ("ALS gốc", [{}]),
        ("+D4 độ mới (tau)", [{"tau": t} for t in (None, 90, 180, 365)]),
        ("+D2 nghệ sĩ (w, delta)", _uniq([{"w_artist": w, "delta": d if w else 0}
                                           for w in (0, 0.1, 0.5, 1) for d in (0, 0.5, 1)])),
        ("+D3a phiên gần nhất (N, lam)", _uniq([{"N": n if l else 1, "lam": l} for n in Ns for l in lams])),
        ("+ưa thích nghệ sĩ", _uniq([{"art_w": a, "art_recent": r if a else 0, "art_prefix": pp if a else 0,
                                      "als_w": aw if a else 1}
                                     for a in (0, 0.25, 0.5, 1, 2) for r in (0, 1) for pp in pres
                                     for aw in (1, 0.5, 0.2, 0)])),
        ("+D2 CF nghệ sĩ (cfart)", [{"cfart_w": c} for c in (0, 0.25, 0.5, 1)]),
        ("+D3b ItemKNN-phiên", [{"knn_w": k} for k in (0, 0.1, 0.3, 1, 3, 10)]),
        ("+D3c Markov", [{"mk_w": m} for m in (0, 0.1, 0.3, 1, 3)]),
        ("+D5 khung giờ (gamma)", [{"gamma": g} for g in (0, 0.1, 0.2, 0.3)]),
        ("+phổ biến / beta", [{"pop_w": b} for b in (0, -0.5, -0.2, -0.1, 0.1, 0.25, 0.5, 1)]),
    ]
    params, table = _ablate(R, stages, "ndcg@10", scenario)
    # Session CF used alone (ItemKNN-phiên baseline of the plan; Markov alone for B).
    alone = {}
    for name, p in (("ItemKNN-phiên (riêng)", {"als_w": 0, "knn_w": 1, "N": params.get("N", 1), "pop_w": 1e-3}),
                    ("Markov (riêng)", {"als_w": 0, "mk_w": 1, "N": params.get("N", 1), "pop_w": 1e-3})):
        alone[name] = public({"m": R.run(p)})["m"]
        print(f"[{scenario}] {name:28s} ndcg@10 {alone[name]['ndcg@10']:.4f}", flush=True)
    return {"queries": len(R.q), "final_params": params, "ablation": table, "alone": alone}


class _C:
    """Scenario C (protocol §11). Default: validation C, 'last' variant, tune mode.
    catalogs: which of ("top50k", "full") to score; keys of the full catalog get suffix _full."""

    CHUNK = 4096

    def __init__(self, ds, role=None, mode="tune", variant="last", catalogs=("top50k", "full")):
        from scripts.bench.hybrid import session_structures, view_from_next
        from scripts.bench.paper_split import VAL_C, build_next_queries, build_split, top_catalog
        self.ds = ds
        self.sp = build_split(ds)
        learn = self.sp.learn_mask(mode)
        self.ctx = make_context(ds, mode, mask=learn, t_cut=self.sp.t_c)
        self.als = ALS(**BASE_ALS).fit(self.ctx)
        self.q = build_next_queries(ds, self.sp, VAL_C if role is None else role, variant)
        self.v = view_from_next(ds, self.q)
        self.KNN, self.TR, self.s_lo = session_structures(ds, learn)
        top = np.zeros(ds.n_items, bool)
        top[top_catalog(ds, learn)] = True
        self.cat = {k: v for k, v in (("top50k", top), ("full", np.ones(ds.n_items, bool))) if k in catalogs}
        self.feat_cache = {}

    def features(self, idx, N, parts, chunk_id):
        from scripts.bench.hybrid import Features, subset_view
        key = (chunk_id, N, parts)
        single = len(self.v) <= self.CHUNK
        if single and key in self.feat_cache:
            return self.feat_cache[key]
        f = Features(self.ds, subset_view(self.v, idx), self.s_lo, self.KNN, self.TR, N, parts=parts)
        if single:
            self.feat_cache[key] = f
        return f

    def ranks(self, p):
        from scripts.bench.evaluate import next_item_ranks, sparse_next_item_ranks
        from scripts.bench.hybrid import DEFAULTS, Hybrid, parts_needed, subset_view
        full_p = {**DEFAULTS, "N": 0, **p}       # scenario C: no past sessions in the context unless set
        dense_terms = ("als_w", "art_w", "cfart_w", "lam", "gamma", "gen_w")
        sparse_only = all(full_p[k] == 0 for k in dense_terms)
        als_only = all(v == DEFAULTS[k] for k, v in full_p.items() if k not in ("N",)) and full_p["als_w"] > 0
        N, parts = full_p["N"], parts_needed(p)
        p = {**p, "N": N}
        out = {c: np.full(len(self.v), np.inf) for c in self.cat}
        logpop = np.log1p(self.ctx.pop).astype(np.float64)
        has = self.ctx.support > 0
        for cid, start in enumerate(range(0, len(self.v), self.CHUNK)):
            idx = np.arange(start, min(start + self.CHUNK, len(self.v)))
            tgt = self.q.target[idx]
            if als_only:                       # base ALS: rank by U·V (items without data at the row minimum)
                for b in range(0, len(idx), 256):
                    j = idx[b:b + 256]
                    a = self.als.U[self.v.user[j]] @ self.als.V.T
                    a[:, ~has] = a[:, has].min(axis=1, keepdims=True)
                    for cname, cat in self.cat.items():
                        s = np.where(cat, a, -np.inf)
                        st = s[np.arange(len(j)), self.q.target[j]]
                        r = (s >= st[:, None]).sum(axis=1).astype(float)
                        r[~cat[self.q.target[j]]] = np.inf
                        out[cname][j] = r
                continue
            f = self.features(idx, N, parts, cid)
            if sparse_only:                    # exact ranks without dense score rows
                S = full_p["knn_w"] * f.knn
                if full_p["mk_w"]:
                    m = f.mk.copy(); m.data = np.log1p(m.data); S = S + full_p["mk_w"] * m
                if full_p["rep_w"]:
                    h = f.hist.copy(); h.data = np.log1p(h.data); S = S + full_p["rep_w"] * h
                base = full_p["pop_w"] * logpop
                for cname, cat in self.cat.items():
                    out[cname][idx] = sparse_next_item_ranks(S, base, tgt, cat)
                continue
            sv = subset_view(self.v, idx)
            for cname, cat in self.cat.items():
                h = Hybrid(self.ds, self.als, self.ctx, f, p, catalog=cat)
                out[cname][idx] = next_item_ranks(lambda j: h.score(sv, j), len(idx), tgt, cat)
        return out

    def run(self, p):
        from scripts.bench.evaluate import next_item_metrics
        out = {}
        for cname, r in self.ranks(p).items():
            out.update({f"{k}_{cname}" if cname == "full" else k: v for k, v in next_item_metrics(r).items()})
        return out


def ablation_c(ds):
    R = _C(ds)
    stages = [
        ("ALS gốc", [{"N": 0}]),
        ("+D3b ItemKNN-phiên", [{"knn_w": k} for k in (0, 0.3, 1, 3, 10, 30)]),
        ("+D3c Markov", [{"mk_w": m} for m in (0, 0.3, 1, 3, 10)]),
        ("+nghe lại", [{"rep_w": r} for r in (0, 0.1, 0.3, 1)]),
        ("+ưa thích nghệ sĩ", _uniq([{"art_w": a, "art_prefix": pp if a else 0}
                                     for a in (0, 0.1, 0.25, 0.5, 1) for pp in (0, 1, 5)])),
        ("trọng số ALS", [{"als_w": w} for w in (1, 0.5, 0.2, 0.1, 0)]),
        ("+phổ biến", [{"pop_w": b} for b in (0, -0.1, 0.1, 0.25, 0.5)]),
        ("N phiên trước (ngữ cảnh)", [{"N": n} for n in (0, 1, 3)]),
    ]
    params, table = _ablate(R, stages, "ndcg@10", "C")
    alone = {}
    for name, p in (("MostPop", {"als_w": 0, "pop_w": 1}),
                    ("ItemKNN-phiên (riêng)", {"als_w": 0, "knn_w": 1, "pop_w": 1e-3}),
                    ("Markov (riêng)", {"als_w": 0, "mk_w": 1, "pop_w": 1e-3})):
        alone[name] = R.run(p)
        print(f"[C] {name:28s} ndcg@10 {alone[name]['ndcg@10']:.4f} recall@10 {alone[name]['recall@10']:.4f}",
              flush=True)
    return {"queries": len(R.q), "variant": "last", "tuned_on": "top50k ndcg@10",
            "final_params": params, "ablation": table, "alone": alone}


# ================================================================ Bước 7 — joint tuning, lock, test once

PARAMS_FILE = RESULTS / "step7_params.json"


def _joint(runner, base, axes, key, label, log=None):
    """Grid over several weights at once around the Bước 6 setting (validation only).
    log: optional list; every tried setting is appended with its validation metrics."""
    best, n = None, 0
    t0 = time.time()
    for g in _grid(**axes):
        r = runner.run({**base, **g})
        n += 1
        if log is not None:
            log.append({**g, **{k: r[k] for k in ("ndcg@10", "recall@10", "hit@10", "ndcg@10_full",
                                                   "recall@10_full") if k in r}})
        if best is None or r[key] > best[1][key] + 1e-12:
            best = (g, r)
    print(f"[{label}] joint grid {n} settings, best {key} {best[1][key]:.4f} {best[0]} ({time.time() - t0:.0f}s)",
          flush=True)
    return {**base, **best[0]}, best[1], n


def step7_tune(which=("A", "B", "C")):
    """Joint tuning on validation; writes the locked parameters. Never touches test."""
    ds = load_dataset()
    locked = json.loads(PARAMS_FILE.read_text(encoding="utf-8")) if PARAMS_FILE.exists() else {}
    for sc in which:
        prev = json.loads((RESULTS / f"step6_val_{sc}.json").read_text(encoding="utf-8"))["final_params"]
        axes = _step7_axes(sc)     # C: Markov-led, the sequential ablation fixed ItemKNN at 30 too early
        if sc == "C":
            R = _C(ds, catalogs=("top50k",))
            base = {**prev, "rep_w": prev.get("rep_w", 0), "N": 0}
        else:
            R = _AB(ds, 0 if sc == "A" else PREFIX_B)
            base = prev
        val_prev = R.run(base)["ndcg@10"]
        params, r, n = _joint(R, base, axes, "ndcg@10", sc)
        locked[sc] = {"params": params, "val_ndcg@10_step6": val_prev, "val_ndcg@10_step7": r["ndcg@10"],
                      "grid_size": n, "axes": {k: list(v) for k, v in axes.items()},
                      "locked_at": time.strftime("%Y-%m-%d %H:%M:%S")}
        if sc == "C":
            locked[sc]["val_full"] = R.__class__(ds).run(params)       # report both catalogs on validation
        PARAMS_FILE.write_text(json.dumps(locked, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
        print(f"[{sc}] locked: val NDCG@10 {val_prev:.4f} -> {r['ndcg@10']:.4f}", flush=True)


def _step7_axes(sc):
    if sc == "C":
        return dict(mk_w=(1, 3, 10, 30, 100), knn_w=(0, 1, 3, 10, 30), als_w=(0, 0.5), pop_w=(0, 0.25))
    if sc == "A":
        return dict(art_w=(1, 2, 4), art_recent=(0.5, 1, 2), als_w=(0.1, 0.2, 0.4), knn_w=(3, 10, 30), mk_w=(0, 0.3, 1))
    return dict(art_w=(1, 2, 4), art_prefix=(2, 5, 10), als_w=(0.1, 0.2, 0.4), knn_w=(0.3, 1, 3), mk_w=(0.3, 1, 3))


def step7_log(which=("A", "B", "C")):
    """Re-run the Bước 7 joint grids on VALIDATION and save every setting (the original run kept only the
    best). Never writes step7_params.json and never reads test; checks the best equals the locked one."""
    ds = load_dataset()
    locked = json.loads(PARAMS_FILE.read_text(encoding="utf-8"))
    for sc in which:
        prev = json.loads((RESULTS / f"step6_val_{sc}.json").read_text(encoding="utf-8"))["final_params"]
        if sc == "C":
            R = _C(ds, catalogs=("top50k",))
            base = {**prev, "rep_w": prev.get("rep_w", 0), "N": 0}
        else:
            R = _AB(ds, 0 if sc == "A" else PREFIX_B)
            base = prev
        rows = []
        params, r, n = _joint(R, base, _step7_axes(sc), "ndcg@10", sc, log=rows)
        same = all(params.get(k) == v for k, v in locked[sc]["params"].items())
        out = {"scenario": sc, "base_from_step6": base, "axes": {k: list(v) for k, v in _step7_axes(sc).items()},
               "rows": rows, "best": params, "best_ndcg@10": r["ndcg@10"],
               "matches_locked_params": same, "logged_at": time.strftime("%Y-%m-%d %H:%M:%S")}
        (RESULTS / f"step7_grid_{sc}.json").write_text(json.dumps(out, indent=2, ensure_ascii=False, default=str),
                                                      encoding="utf-8")
        print(f"[{sc}] logged {len(rows)} settings; best equals locked: {same}", flush=True)


def sensitivity_factors(which=("A", "B")):
    """VALIDATION only, after test: ALS factors in the base ALS and in the locked full model."""
    ds = load_dataset()
    locked = json.loads(PARAMS_FILE.read_text(encoding="utf-8"))
    out = {"note": "validation only; computed after test scoring; does not change official results"}
    for sc in which:
        R = _AB(ds, 0 if sc == "A" else PREFIX_B)
        out[sc] = []
        for fct in (32, 64, 128, 256):
            base = R.run({"factors": fct})
            full = R.run({**locked[sc]["params"], "factors": fct})
            out[sc].append({"factors": fct, "als_ndcg@10": base["ndcg@10"], "full_ndcg@10": full["ndcg@10"],
                            "full_recall@10": full["recall@10"]})
            print(f"[{sc}] factors {fct}: ALS {base['ndcg@10']:.4f}  full {full['ndcg@10']:.4f}", flush=True)
    (RESULTS / "sensitivity_factors.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")


def step7_test(which=("A", "B", "C")):
    """Scores test ONCE per scenario with the locked parameters (protocol §8–9, §11.3)."""
    from scripts.bench.data import TEST
    from scripts.bench.paper_split import TEST_C
    locked = json.loads(PARAMS_FILE.read_text(encoding="utf-8"))
    ds = load_dataset()
    for sc in which:
        out_file = RESULTS / f"step7_test_{sc}.json"
        if out_file.exists():
            print(f"[{sc}] test already scored ({out_file.name}); refusing to score again.")
            continue
        p = locked[sc]["params"]
        t0 = time.time()
        if sc == "C":
            res = {"params": p, "variants": {}}
            models = {"MostPop": {"als_w": 0, "pop_w": 1}, "ALS gốc": {}, "ItemKNN-phiên": {"als_w": 0, "knn_w": 1,
                      "pop_w": 1e-3}, "Markov": {"als_w": 0, "mk_w": 1, "pop_w": 1e-3}, "Nhóm (tổ hợp)": p}
            for variant in ("last", "all"):
                R = _C(ds, role=TEST_C, mode="final", variant=variant)
                res["variants"][variant] = {"queries": len(R.q)}
                for name, mp in models.items():
                    res["variants"][variant][name] = R.run(mp)
                    m = res["variants"][variant][name]
                    print(f"[C test {variant}] {name:14s} R@10 {m['recall@10']:.4f} N@10 {m['ndcg@10']:.4f} | "
                          f"full R@10 {m['recall@10_full']:.4f} N@10 {m['ndcg@10_full']:.4f}", flush=True)
        else:
            prefix = 0 if sc == "A" else PREFIX_B
            res = {"params": p}
            for mode in ("final", "tune"):            # final = train+val (D1); tune = train only (D1 off)
                R = _AB(ds, prefix, phase=TEST, mode=mode)
                ctx = R.context(None)
                rows = {"queries": len(R.q)}
                base_models = {"MostPop": MostPop(), "BPR": BPR(factors=128, lr=0.01 if sc == "A" else 0.05,
                                                                 reg=0.01)}
                for name, m in base_models.items():
                    m.fit(ctx)
                    recs = recommend(lambda idx: m.score(R.q, idx), R.q)
                    rows[name] = public({"m": evaluate(recs, R.q, ctx.support, m.scorable, ctx.pop, ctx.n_items)})["m"]
                for name, mp in (("ALS gốc", {}), ("ItemKNN-phiên", {"als_w": 0, "knn_w": 1, "N": p.get("N", 1),
                                                                    "pop_w": 1e-3}),
                                 ("Markov", {"als_w": 0, "mk_w": 1, "N": p.get("N", 1), "pop_w": 1e-3}),
                                 ("Nhóm (ALS + D1–D5 + phiên)", p)):
                    r = R.run(mp)
                    rows[name] = {**public({"m": r})["m"], "ndcg@10_ci95": bootstrap_ci(r["_per_query"]["ndcg"])}
                for name, r in rows.items():
                    if isinstance(r, dict):
                        print(f"[{sc} test {mode}] {name:28s} N@10 {r['ndcg@10']:.4f} R@10 {r['recall@10']:.4f} "
                              f"Hit {r['hit@10']:.3f}", flush=True)
                res["final" if mode == "final" else "train_only_no_D1"] = rows
        res["seconds"] = round(time.time() - t0, 1)
        res["scored_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
        out_file.write_text(json.dumps(res, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
        print(f"== {sc} test scored in {res['seconds']}s ==", flush=True)


def step6(which=("A", "B", "C")):
    ds = load_dataset()
    RESULTS.mkdir(parents=True, exist_ok=True)
    for sc in which:
        t0 = time.time()
        res = ablation_c(ds) if sc == "C" else ablation_ab(ds, sc)
        res["seconds"] = round(time.time() - t0, 1)
        (RESULTS / f"step6_val_{sc}.json").write_text(json.dumps(res, indent=2, ensure_ascii=False, default=str),
                                                      encoding="utf-8")
        print(f"== {sc} done in {res['seconds']}s ==", flush=True)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "step5"
    if cmd in ("step6", "step7_tune", "step7_test", "step7_log"):
        {"step6": step6, "step7_tune": step7_tune, "step7_test": step7_test,
         "step7_log": step7_log}[cmd](tuple(sys.argv[2:]) or ("A", "B", "C"))
    elif cmd == "sensitivity_factors":
        sensitivity_factors(tuple(sys.argv[2:]) or ("A", "B"))
    else:
        {"step5": step5}[cmd]()
