"""v2 for scenario C (07/12/2026, item 11d2): the paper's next-song protocol with the v2 knobs.

C v1 (step7_params.json) uses only sparse terms (ItemKNN, Markov, repeat). v2 adds the artist term
(art_w, art_prefix, art_eps) so that Deezer similar artists (beta) and the genre profile (gen_w, gen_var) can act.
max_per_artist is not used: C ranks one target song, a cap has no rank to act on.

Tuning on validation C ('last' variant, Top-50K, as Bước 7):
  1a  art_w x art_prefix x beta x gen_w        (beta = gen_w = 0 rows = artist term alone, v1 + art)
  1b  art_eps x gen_var x scale(beta, gen_w)
  2   joint x{0.5, 1, 2} of knn_w, mk_w, rep_w, art_w
Test is scored once ('last' variant, Top-50K and full catalogue), v1 and v2 on the same queries, plus the
subset of queries whose target song is new to the user (not a repeat).

    .venv\\Scripts\\python -m scripts.v2_c tune
    .venv\\Scripts\\python -m scripts.v2_c lock      # adds "C" to v2_params.json
    .venv\\Scripts\\python -m scripts.v2_c test      # once
"""

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import json
import sys
import time

import numpy as np

from scripts.bench.data import load_dataset
from scripts.bench.evaluate import bootstrap_ci, next_item_metrics
from scripts.run_experiments import PARAMS_FILE, RESULTS, _C, _grid

V2_PARAMS = RESULTS / "v2_params.json"
VAL_FILE = RESULTS / "v2_val_C.json"
TEST_FILE = RESULTS / "v2_test_C.json"


def v1_params():
    return dict(json.loads(PARAMS_FILE.read_text(encoding="utf-8"))["C"]["params"])


def _ndcg(r):
    return np.where(r <= 10, 1 / np.log2(np.minimum(r, 1e9) + 1), 0.0)


class RunnerC(_C):
    """_C plus a per-query view: which targets are repeats (heard earlier by the user)."""

    def __init__(self, ds, **kw):
        super().__init__(ds, **kw)
        ev = ds.ev
        rows = np.arange(len(ev))
        first = ev.assign(r=rows).groupby(["user", "item"])["r"].transform("min").values
        self.repeat = first[self.q.target_row] < self.q.target_row

    def eval(self, p):
        out = {}
        for cname, r in self.ranks(p).items():
            sfx = "" if cname == "top50k" else "_full"
            m = next_item_metrics(r)
            new = next_item_metrics(r[~self.repeat])
            out.update({f"{k}{sfx}": v for k, v in m.items()})
            out.update({f"new_{k}{sfx}": v for k, v in new.items()})
            out[f"_ndcg{sfx}"] = _ndcg(r)
        return out


def _summary(r):
    return {k: v for k, v in r.items() if not k.startswith("_") and ("@10" in k)}


def _search(R, base, axes, label, log):
    best, t0, n = None, time.time(), 0
    for g in _grid(**axes):
        p = {**base, **g}
        r = R.eval(p)
        n += 1
        log.append({"stage": label, **g, **_summary(r)})
        if best is None or r["ndcg@10"] > best[1]["ndcg@10"] + 1e-12:
            best = (p, r)
    print(f"[C] {label}: {n} settings, best ndcg@10 {best[1]['ndcg@10']:.4f} ({time.time() - t0:.0f}s) "
          f"{({k: best[0].get(k) for k in axes})}", flush=True)
    return best


def _scale(v, fs):
    return tuple(sorted({round(v * f, 4) for f in fs}))


def tune():
    ds = load_dataset()
    R = RunnerC(ds, catalogs=("top50k",))
    v1 = v1_params()
    log = []
    r1 = R.eval(v1)
    log.append({"stage": "v1", **_summary(r1)})
    print(f"[C] v1 ndcg@10 {r1['ndcg@10']:.4f}  new-to-user {r1['new_ndcg@10']:.4f}  "
          f"repeat share {R.repeat.mean():.3f}", flush=True)
    p, _ = _search(R, v1, dict(art_w=(0.25, 0.5, 1, 2), art_prefix=(0, 5), beta=(0, 0.5, 2), gen_w=(0, 0.5, 2)),
                   "1a art_w x art_prefix x beta x gen_w", log)
    ax = dict(art_eps=(1e-5, 1e-3, 1e-2))
    if p["gen_w"]:
        ax["gen_var"] = ("coarse", "fine")
        ax["gen_w"] = _scale(p["gen_w"], (0.5, 1, 2))
    if p["beta"]:
        ax["beta"] = _scale(p["beta"], (0.5, 1, 2))
    p, _ = _search(R, p, ax, "1b art_eps x gen_var x scale(beta, gen_w)", log)
    ax = dict(knn_w=_scale(p["knn_w"], (0.5, 1, 2)), mk_w=_scale(p["mk_w"], (0.5, 1, 2)),
              rep_w=_scale(p["rep_w"], (0.5, 1, 2)), art_w=_scale(p["art_w"], (0.5, 1, 2)))
    p, r2 = _search(R, p, ax, "2 joint knn x mk x rep x art_w", log)
    full = RunnerC(ds, catalogs=("full",))
    f1, f2 = full.eval(v1), full.eval(p)
    diff = r2["_ndcg"] - r1["_ndcg"]
    new = ~R.repeat
    out = {"scenario": "C", "phase": "validation", "variant": "last", "queries": len(R.q),
           "repeat_share": float(R.repeat.mean()), "v1_params": v1, "v2_params": p,
           "v1": {**_summary(r1), **_summary(f1)}, "v2": {**_summary(r2), **_summary(f2)},
           "diff_ndcg@10": float(diff.mean()), "diff_ndcg@10_ci95": bootstrap_ci(diff),
           "diff_new_ndcg@10_ci95": bootstrap_ci(diff[new]),
           "diff_ndcg@10_full_ci95": bootstrap_ci(f2["_ndcg_full"] - f1["_ndcg_full"]),
           "settings_tried": len(log) - 1, "grid": log, "tuned_at": time.strftime("%Y-%m-%d %H:%M:%S")}
    VAL_FILE.write_text(json.dumps(out, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
    print(json.dumps({k: out[k] for k in ("v1", "v2", "diff_ndcg@10_ci95", "diff_new_ndcg@10_ci95",
                                          "diff_ndcg@10_full_ci95", "v2_params")}, indent=1, default=str), flush=True)


def lock():
    val = json.loads(VAL_FILE.read_text(encoding="utf-8"))
    locked = json.loads(V2_PARAMS.read_text(encoding="utf-8"))
    if "C" in locked:
        print("C already locked; refusing to overwrite.")
        return
    locked["C"] = {"params": val["v2_params"], "val_v1": val["v1"]["ndcg@10"], "val_v2": val["v2"]["ndcg@10"],
                   "val_diff_ci95": val["diff_ndcg@10_ci95"], "locked_at": time.strftime("%Y-%m-%d %H:%M:%S")}
    V2_PARAMS.write_text(json.dumps(locked, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
    print(json.dumps(locked["C"], indent=1, default=str))


def test():
    from scripts.bench.paper_split import TEST_C
    if TEST_FILE.exists():
        print(f"{TEST_FILE.name} exists; refusing to score test again.")
        return
    locked = json.loads(V2_PARAMS.read_text(encoding="utf-8"))["C"]["params"]
    ds = load_dataset()
    R = RunnerC(ds, role=TEST_C, mode="final", variant="last")
    t0 = time.time()
    r1, r2 = R.eval(v1_params()), R.eval(locked)
    new = ~R.repeat
    res = {"variant": "last", "queries": len(R.q), "queries_new_to_user": int(new.sum()), "params": locked,
           "v1": _summary(r1), "v2": _summary(r2)}
    for sfx in ("", "_full"):
        d = r2[f"_ndcg{sfx}"] - r1[f"_ndcg{sfx}"]
        res[f"diff_ndcg@10{sfx}"] = float(d.mean())
        res[f"diff_ndcg@10{sfx}_ci95"] = bootstrap_ci(d)
        res[f"diff_new_ndcg@10{sfx}_ci95"] = bootstrap_ci(d[new])
    res["seconds"] = round(time.time() - t0, 1)
    res["scored_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
    TEST_FILE.write_text(json.dumps(res, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
    print(json.dumps({k: v for k, v in res.items() if k != "params"}, indent=1, default=str), flush=True)


if __name__ == "__main__":
    {"tune": tune, "lock": lock, "test": test}[sys.argv[1]]()
