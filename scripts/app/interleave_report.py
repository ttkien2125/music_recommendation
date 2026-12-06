"""Analysis of the online interleaving pilot (docs/app/API.md, "Thử nghiệm trộn danh sách").

Team-draft interleaving (Radlinski, Kurup & Joachims 2008): each shown list mixes "accurate" and "explore"; every
item carries the list that contributed it. For one request (impression), a list's credit = likes − dislikes on its
items. The list with more credit wins the impression; impressions with equal credit are ties. Over impressions with
a winner, H0 "both lists equally good" means wins ~ Binomial(n, 0.5) (two-sided sign test).
Testers are the independent units: the result is also given per tester and with a bootstrap over testers.

Input: md/results/online_feedback.jsonl (one JSON per like/dislike, written by scripts/app/api_server.py).
Run:
    .venv\\Scripts\\python -m scripts.app.interleave_report [path.jsonl]
Result: md/results/online_interleave.json
"""

import json
import sys
from collections import defaultdict
from math import comb
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
LOG = ROOT / "md" / "results" / "online_feedback.jsonl"
OUT = ROOT / "md" / "results" / "online_interleave.json"
LISTS = ("accurate", "explore")


def sign_test(wins_a, wins_b):
    n = wins_a + wins_b
    if n == 0:
        return 1.0
    k = min(wins_a, wins_b)
    p = sum(comb(n, i) for i in range(k + 1)) / 2 ** n * 2
    return min(1.0, p)


def load(path):
    rows = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            if r.get("list") in LISTS:
                rows.append(r)
    # the last action of a tester on a song of a request counts (a tester may change like -> dislike)
    last = {}
    for r in rows:
        last[(r["request_id"], r["song_id"], r.get("tester"))] = r
    return list(last.values())


def analyse(rows, n_boot=2000, seed=42):
    credit = defaultdict(lambda: {"accurate": 0, "explore": 0, "tester": None})
    likes = {l: {"like": 0, "dislike": 0} for l in LISTS}
    for r in rows:
        c = credit[r["request_id"]]
        c["tester"] = r.get("tester") or "?"
        c[r["list"]] += 1 if r["action"] == "like" else -1
        likes[r["list"]][r["action"]] += 1
    per_tester = defaultdict(lambda: {"accurate": 0, "explore": 0, "tie": 0})
    for c in credit.values():
        w = "accurate" if c["accurate"] > c["explore"] else "explore" if c["explore"] > c["accurate"] else "tie"
        per_tester[c["tester"]][w] += 1
    tot = {k: sum(t[k] for t in per_tester.values()) for k in ("accurate", "explore", "tie")}
    n = tot["accurate"] + tot["explore"]
    testers = sorted(per_tester)
    # Δ_AB of Chapelle et al. (2012): (wins_explore − wins_accurate) / impressions; bootstrap over testers
    def delta(ts):
        a = sum(per_tester[t]["accurate"] for t in ts)
        e = sum(per_tester[t]["explore"] for t in ts)
        m = a + e + sum(per_tester[t]["tie"] for t in ts)
        return (e - a) / m if m else 0.0
    rng = np.random.default_rng(seed)
    boots = [delta(rng.choice(testers, len(testers))) for _ in range(n_boot)] if testers else [0.0]
    return {
        "impressions_with_feedback": len(credit), "testers": len(testers), "feedback_rows": len(rows),
        "wins": tot, "explore_win_share": tot["explore"] / n if n else None,
        "sign_test_p": sign_test(tot["accurate"], tot["explore"]),
        "delta_explore_minus_accurate": delta(testers),
        "delta_ci95_bootstrap_testers": [float(np.quantile(boots, 0.025)), float(np.quantile(boots, 0.975))],
        "testers_preferring": {"accurate": sum(per_tester[t]["accurate"] > per_tester[t]["explore"] for t in testers),
                               "explore": sum(per_tester[t]["explore"] > per_tester[t]["accurate"] for t in testers),
                               "equal": sum(per_tester[t]["explore"] == per_tester[t]["accurate"] for t in testers)},
        "like_rate": {l: (v["like"] / (v["like"] + v["dislike"]) if v["like"] + v["dislike"] else None)
                      for l, v in likes.items()},
        "counts": likes, "per_tester": {t: per_tester[t] for t in testers},
    }


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else LOG
    if not path.exists():
        print(f"Chưa có log: {path}")
        return
    res = analyse(load(path))
    res["source"] = str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path)
    OUT.write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: v for k, v in res.items() if k != "per_tester"}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
