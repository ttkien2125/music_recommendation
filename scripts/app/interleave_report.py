"""Analysis of the online interleaving pilot (docs/app/API.md, "Thử nghiệm trộn danh sách").

Team-draft interleaving (Radlinski, Kurup & Joachims 2008): each shown list mixes "accurate" and "explore"; every
item carries the list that contributed it. For one request (impression), a list's credit = likes − dislikes on its
items. The list with more credit wins the impression; impressions with equal credit are ties. Over impressions with
a winner, H0 "both lists equally good" means wins ~ Binomial(n, 0.5) (two-sided sign test).
Testers are the independent units: the result is also given per tester and with a bootstrap over testers.

Pilot design (final, 08/12): "mix". Every tester sees one list of 10 per round = 5 songs of the main model ("main")
+ 2 of artists the tester does not know ("discover", old catalogue) + 3 new-catalogue songs (the shelf's
"model" list, by taste; the popular list repeated every round and was dropped), shuffled, without reasons or covers. The unit is the tester; each kind of place
is compared inside the tester's own lists (paired: mean of per-tester differences, sign-flip permutation test,
bootstrap over testers): main vs discover, main vs new, new "model" vs new "popular". Metrics per kind: like and
dislike rate, rate of songs listened >= 20 s, rate of songs picked with + (the next list's last session song), by
round; engagement = rounds completed per tester (mix_analysis).

Pre-registered analyses (fixed 08/12 before the pilot data, report 5.13; preregistered()): H1 = main vs discover like
rate on the testers with >= 1 old-catalogue artist, two-sided, alpha 0.05, read with fixed rules (reading()); its
robustness on first lists only / songs with a preview only (online_preview.jsonl) / every tester (disagreeing());
descriptive M1 main vs new, M2 new songs of known vs unknown artists, M3 first vs later lists; M7 the end-of-pilot
satisfaction questionnaire (online_survey.jsonl, survey_summary(), added 08/12 before the data, descriptive only).
Team codes listed in online_exclude.txt next to the logs are left out of everything.

Earlier pilot plan (08/12, replaced the same day, kept for reference): A/B, each tester is given one arm, balanced (7 + 3) or explore (2 + 8), in blocks of
two (scripts/app/testers.py), and sees only that mode. Interleaving 7 + 3 with 2 + 8 would show about 6 + 4 to
everyone and so could not compare the two proportions, which are a property of the whole list. The unit is the
tester: primary metric = the tester's like rate on the main list (likes / songs shown); arms are compared with a
permutation test on the arm labels and a bootstrap over testers within each arm. Inside each arm, the songs in the
places kept for new artists (discover) are compared with the songs of the main model. The shelf is still a
team-draft interleaving of model vs popular (below).

Earlier design (07/12, kept for reference): the 10 main recommendations multileave three modes (accurate 10 + 0, balanced 7 + 3,
explore 2 + 8; team-draft multileaving, Schuth et al. 2014) and are compared pair by pair: for a pair, the credit
of each mode counts only feedback on its own songs (songs of the third mode are ignored); "shelf" = model vs popular in
the 5-song "Bài mới" shelf (H1, plan_new_songs_online.md §7.2). For the shelf a second credit counts a positive
listen (>= 20 s of the 30 s preview, md/results/online_listen.jsonl, or a like) as +1 and a dislike as -1, with the
list of each shown song read from md/results/online_impressions.jsonl.

Per mode (L8 tr.16: several metrics, by sub-population), over the songs each mode contributed to the shown lists:
like rate and dislike rate (per shown song), rate of songs listened >= 20 s, and songs of artists new to the tester
(known_artist = false) shown and liked. Testers are split by how many old-catalogue artists their form picks hold
(artists and artists of songs; old_seed_artists in the impression log: 0 / 1 / 2+, tester_groups); the main model is
judged on the testers with at least 1, since with 0 its 7 songs follow artists translated from the new catalogue.

Input: md/results/online_feedback.jsonl (one JSON per like/dislike, written by scripts/app/api_server.py).
Run:
    .venv\\Scripts\\python -m scripts.app.interleave_report [path.jsonl] [--until 2026-12-08T21:20:05]
--until: the data cut-off; every log line written after it (received_at / at / created_at) is left out, so the
result does not move while the app stays open after the pilot.
Result: online_interleave.json next to the feedback log (md/results/ by default)
"""

import json
import sys
from collections import Counter, defaultdict
from math import comb
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
LOG = ROOT / "md" / "results" / "online_feedback.jsonl"
LISTEN = ROOT / "md" / "results" / "online_listen.jsonl"
IMPRESSIONS = ROOT / "md" / "results" / "online_impressions.jsonl"
PREVIEW = ROOT / "md" / "results" / "online_preview.jsonl"     # per song: preview found or not (api_server)
EXCLUDE = ROOT / "md" / "results" / "online_exclude.txt"       # team tester codes, one per line
SURVEY = ROOT / "md" / "results" / "online_survey.jsonl"       # end-of-pilot questionnaire (api_server)
POSITIVE_SECONDS = 20
MAIN_MODES = ("accurate", "balanced", "explore")       # 10 + 0, 7 + 3, 2 + 8 (multileaved from 08/12)
ARMS = ("balanced", "explore")                          # pilot arms (A/B, one per tester)
MIX_LISTS = ("main", "discover", "model", "popular")    # design "mix": `list` of each place in the impression log
EXPERIMENTS = {"shelf": ("model", "popular")}           # interleaved experiments
OUT = ROOT / "md" / "results" / "online_interleave.json"
LISTS = ("accurate", "explore")
UNTIL = None                                            # data cut-off (--until), ISO time to the second
TIME_KEYS = ("received_at", "at", "created_at")


def sign_test(wins_a, wins_b):
    n = wins_a + wins_b
    if n == 0:
        return 1.0
    k = min(wins_a, wins_b)
    p = sum(comb(n, i) for i in range(k + 1)) / 2 ** n * 2
    return min(1.0, p)


def _jsonl(path):
    path = Path(path)
    if not path.exists():
        return []
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            t = next((row[k] for k in TIME_KEYS if k in row), None) if UNTIL and isinstance(row, dict) else None
            if t is None or t <= UNTIL:
                out.append(row)
    return out


def load(path, lists=LISTS):
    rows = [r for r in _jsonl(path) if r.get("list") in lists]
    # the last action of a tester on a song of a request counts (a tester may change like -> dislike)
    last = {}
    for r in rows:
        last[(r["request_id"], r["song_id"], r.get("tester"))] = r
    return list(last.values())


def listen_rows(feedback, listen_path=LISTEN, impressions_path=IMPRESSIONS):
    """Shelf credit with listens: like or >= POSITIVE_SECONDS listened = like; dislike stays dislike."""
    shown = {}
    for imp in _jsonl(impressions_path):
        for it in imp.get("shelf", []):
            shown[(imp["request_id"], it["song_id"])] = (it["list"], imp.get("tester"))
    rows = {(r["request_id"], r["song_id"], r.get("tester")): r for r in feedback}
    for e in _jsonl(listen_path):
        key = (e.get("request_id"), e.get("song_id"))
        if e.get("event") == "end" and (e.get("seconds") or 0) >= POSITIVE_SECONDS and key in shown:
            k = (key[0], key[1], e.get("tester") or shown[key][1])
            if k not in rows:
                rows[k] = {"request_id": key[0], "song_id": key[1], "tester": k[2], "list": shown[key][0],
                           "action": "like"}
    return list(rows.values())


def load_any(path):
    """Feedback rows of any list; the last action of a tester on a song of a request counts."""
    last = {}
    for r in _jsonl(path):
        if r.get("action") in ("like", "dislike"):
            last[(r["request_id"], r["song_id"], r.get("tester"))] = r
    return list(last.values())


def ab_analysis(impressions, feedback, listens, n_perm=10000, n_boot=2000, seed=42):
    """A/B pilot: per-tester rates on the main list, compared between the arms (testers are the unit)."""
    by_tester = defaultdict(list)
    for imp in impressions:
        if imp.get("mode") in ARMS:
            by_tester[imp.get("tester") or "?"].append(imp)
    per = {}
    for t, imps in by_tester.items():
        arm = imps[0]["mode"]
        c = mode_metrics(imps, feedback, listens, "main", ARMS)[arm]
        if c["shown"]:
            per[t] = {"arm": arm, "lists": len(imps), **c}
    rates = {a: np.array([v["like_rate"] for v in per.values() if v["arm"] == a]) for a in ARMS}
    A, E = ARMS
    def diff(x, y):
        return float(y.mean() - x.mean()) if len(x) and len(y) else None
    out = {"testers": {a: int(len(rates[a])) for a in ARMS},
           "mean_tester_like_rate": {a: float(rates[a].mean()) if len(rates[a]) else None for a in ARMS},
           f"diff_{E}_minus_{A}": diff(rates[A], rates[E])}
    if len(rates[A]) and len(rates[E]):
        rng = np.random.default_rng(seed)
        pooled, n_a = np.concatenate([rates[A], rates[E]]), len(rates[A])
        obs = abs(out[f"diff_{E}_minus_{A}"])
        hits = 0
        for _ in range(n_perm):
            rng.shuffle(pooled)
            hits += abs(pooled[n_a:].mean() - pooled[:n_a].mean()) >= obs - 1e-12
        out["permutation_p"] = (hits + 1) / (n_perm + 1)
        boots = [rng.choice(rates[E], len(rates[E])).mean() - rng.choice(rates[A], len(rates[A])).mean()
                 for _ in range(n_boot)]
        out["diff_ci95_bootstrap_testers"] = [float(np.quantile(boots, 0.025)), float(np.quantile(boots, 0.975))]
    # inside each arm: places kept for new artists vs the main model's places
    last = {(r["request_id"], r["song_id"]): r["action"] for r in feedback}
    slots = {a: {s_: {"shown": 0, "like": 0} for s_ in ("main_model", "discover")} for a in ARMS}
    for imp in impressions:
        if imp.get("mode") in ARMS:
            for it in imp.get("main", []):
                c = slots[imp["mode"]]["discover" if it.get("discover") else "main_model"]
                c["shown"] += 1
                c["like"] += last.get((imp["request_id"], it["song_id"])) == "like"
    for a in ARMS:
        for c in slots[a].values():
            c["like_rate"] = c["like"] / c["shown"] if c["shown"] else None
    out["slots"] = slots
    out["per_tester"] = per
    return out


KINDS = ("main", "discover", "new", "new_model", "new_popular", "new_known_artist", "new_unknown_artist")
PAIRS = (("main", "discover"), ("main", "new"), ("new_model", "new_popular"),
         ("new_unknown_artist", "new_known_artist"))


def _kinds(it):
    """Kinds a place of a "mix" list counts for: main / discover, or new + new_model / new_popular + whether the
    tester already knew the artist (the taste list often offers new songs of artists the tester picked)."""
    if it.get("slot") == "new":
        return ("new", f"new_{it.get('list')}", "new_known_artist" if it.get("known_artist") else "new_unknown_artist")
    return (it.get("slot") or it.get("list"),)


def paired(a, b, n_perm=10000, n_boot=2000, seed=42, exact_up_to=16):
    """Per-tester paired comparison of two rates (dicts tester -> rate): mean of b − a over testers who have both,
    sign-flip permutation test (H0: the difference is symmetric around 0; exact over all 2^n sign patterns up to
    `exact_up_to` testers, sampled above) and bootstrap 95% CI over testers (unreliable with few testers: the report
    shows it from MIN_CI_TESTERS on)."""
    ts = sorted(t for t in a if t in b and a[t] is not None and b[t] is not None)
    d = np.array([b[t] - a[t] for t in ts], float)
    out = {"testers": len(ts), "mean_a": float(np.mean([a[t] for t in ts])) if ts else None,
           "mean_b": float(np.mean([b[t] for t in ts])) if ts else None,
           "diff_b_minus_a": float(d.mean()) if len(d) else None,
           "b_higher": int((d > 0).sum()), "a_higher": int((d < 0).sum()), "equal": int((d == 0).sum())}
    if len(d) >= 2:
        rng = np.random.default_rng(seed)
        obs = abs(d.mean())
        if len(d) <= exact_up_to:
            signs = 1.0 - 2.0 * ((np.arange(2 ** len(d))[:, None] >> np.arange(len(d))) & 1)
            out["permutation_p"] = float((np.abs((signs * d).mean(axis=1)) >= obs - 1e-12).mean())
        else:
            signs = rng.choice([-1.0, 1.0], size=(n_perm, len(d)))
            out["permutation_p"] = float(((np.abs((signs * d).mean(axis=1)) >= obs - 1e-12).sum() + 1) / (n_perm + 1))
        boots = rng.choice(d, size=(n_boot, len(d))).mean(axis=1)
        out["diff_ci95_bootstrap_testers"] = [float(np.quantile(boots, 0.025)), float(np.quantile(boots, 0.975))]
    return out


MIN_CI_TESTERS = 8
ALPHA = 0.05
EQUIV_MARGIN = 0.10    # a difference whose whole 95% CI lies within ±10 points is read as "small"


def reading(c, alpha=ALPHA, margin=EQUIV_MARGIN, min_ci=MIN_CI_TESTERS):
    """Pre-registered reading of a paired comparison (fixed 08/12, before the pilot data; report 5.13):
    "b_higher" / "a_higher" when the two-sided permutation p < alpha; otherwise "small" when there are at least
    min_ci testers and the whole bootstrap 95% CI of b − a lies within ±margin; otherwise "inconclusive" (not enough
    evidence either way, never read as "no difference"); "no_data" with fewer than 2 testers."""
    if not c or c.get("testers", 0) < 2 or "permutation_p" not in c:
        return "no_data"
    if c["permutation_p"] < alpha:
        return "b_higher" if c["diff_b_minus_a"] > 0 else "a_higher"
    band = c.get("diff_ci95_bootstrap_testers")
    if c["testers"] >= min_ci and band and -margin <= band[0] and band[1] <= margin:
        return "small"
    return "inconclusive"


def disagreeing(main, subsets):
    """Robustness of H1 (pre-registered): names of the subsets that disagree with the main reading, or None when the
    main reading is not a finding (inconclusive / no data). A subset agrees with "a_higher" / "b_higher" when its
    difference has the same sign and it is not significant the other way (subsets hold less data, so they need not
    be significant on their own); with "small" when it is not significant either way."""
    r0 = main["reading"]
    if r0 not in ("a_higher", "b_higher", "small"):
        return None
    out = []
    for name, s in subsets.items():
        c, r = s["result"], s["reading"]
        if not c.get("testers") or c.get("diff_b_minus_a") is None:
            out.append(name)
        elif r0 == "small":
            if r in ("a_higher", "b_higher"):
                out.append(name)
        elif (c["diff_b_minus_a"] > 0) != (r0 == "b_higher") or c["diff_b_minus_a"] == 0 or (
                r in ("a_higher", "b_higher") and r != r0):
            out.append(name)
    return out


def read_exclude(path):
    """Tester codes left out of every analysis (team members testing the real link), one per line, '#' comments.
    Fixed before looking at the results (report 5.13)."""
    path = Path(path)
    if not path.exists():
        return set()
    out = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        code = line.split("#", 1)[0].strip()
        if code:
            out.add(code)
    return out


def preview_ok(path):
    """Song ids the testers could hear: at least one preview lookup found a Deezer preview (online_preview.jsonl).
    Songs never looked up or only failed lookups are not in it."""
    return {r["song_id"] for r in _jsonl(path) if r.get("preview") and "song_id" in r}


def mix_analysis(impressions, feedback, listens, which=None, songs=None):
    """Design "mix" (5 + 2 + 3): per kind of place and per tester, then paired comparisons inside testers.

    Only songs with a rating count (`shown` = rated songs): the app makes testers rate 10/10 before "+", so an
    unrated song means an abandoned list (reload, "Kết thúc" mid-round), not a song left alone. Testers with no
    rating are left out. A round = a list rated 10/10 (so the 10th round counts although no list follows it).
    The song picked with "+" on a list is the last session song of the tester's list whose session is this list's
    session plus one song of this list (the last list of a tester has no known pick). Lists of the first 5 + 2 + 3
    draft with a popular new song (team tests before 08/12 ~04:00) are skipped.
    which: None = every list; "first" = only first lists (empty session: the cleanest comparison, before the old
    part runs down round after round); "later" = only lists with a session. songs: only these song ids (e.g.
    preview_ok, the songs the tester could hear). liked_unheard = liked without >= POSITIVE_SECONDS of the preview
    (a song the tester already knew, or liked on its name)."""
    last = {(r["request_id"], r["song_id"]): r["action"] for r in feedback}
    heard = defaultdict(float)
    for e in listens:
        if e.get("event") == "end":
            k = (e.get("request_id"), e.get("song_id"))
            heard[k] = max(heard[k], e.get("seconds") or 0)
    by_tester = defaultdict(list)
    for imp in impressions:
        if imp.get("mode") == "mix" and not any(it.get("list") == "popular" for it in imp.get("main", [])):
            by_tester[imp.get("tester") or "?"].append(imp)
    zero = lambda: {"shown": 0, "like": 0, "dislike": 0, "listened": 0, "chosen": 0, "liked_unheard": 0}
    per, total, rounds, lists = {}, {k: zero() for k in KINDS}, {}, 0
    by_round = defaultdict(lambda: {k: zero() for k in ("main", "discover", "new")})   # songs in the session
    for t, imps in by_tester.items():
        mine = {k: zero() for k in KINDS}
        done = n_lists = 0
        for imp in imps:
            sess = list(imp.get("session") or [])
            if (which == "first" and sess) or (which == "later" and not sess):
                continue                         # the other lists still serve to find the song picked with +
            n_lists += 1
            ids = {it["song_id"] for it in imp.get("main", [])}
            nxt = [x for x in imps if len(x.get("session") or []) == len(sess) + 1
                   and list(x["session"][:-1]) == sess and x["session"][-1] in ids]
            chosen = nxt[0]["session"][-1] if nxt else None
            acts = [last.get((imp["request_id"], it["song_id"])) for it in imp.get("main", [])]
            done += bool(acts) and all(acts)
            for it, act in zip(imp.get("main", []), acts):
                if act is None or (songs is not None and it["song_id"] not in songs):
                    continue
                key_ = (imp["request_id"], it["song_id"])
                heard_ok = heard.get(key_, 0) >= POSITIVE_SECONDS
                for kind in _kinds(it):
                    cs = (mine[kind], total[kind]) + ((by_round[min(len(sess), 9)][kind],)
                                                      if kind in ("main", "discover", "new") else ())
                    for c in cs:
                        c["shown"] += 1
                        c["like"] += act == "like"
                        c["dislike"] += act == "dislike"
                        c["listened"] += heard_ok
                        c["chosen"] += it["song_id"] == chosen
                        c["liked_unheard"] += act == "like" and not heard_ok
        if any(c["shown"] for c in mine.values()):
            per[t], rounds[t], lists = mine, done, lists + n_lists
    def rates(c):
        n = c["shown"]
        return {**c, **({f"{m}_rate": c[m] / n for m in ("like", "dislike", "listened", "chosen")} if n else {}),
                **({"liked_unheard_share": c["liked_unheard"] / c["like"]} if c["like"] else {})}
    total = {k: rates(c) for k, c in total.items()}
    per = {t: {k: rates(c) for k, c in v.items()} for t, v in per.items()}
    comparisons = {}
    for metric in ("like_rate", "listened_rate", "dislike_rate"):
        comparisons[metric] = {
            f"{a}_vs_{b}": paired({t: v[a].get(metric) for t, v in per.items() if v[a]["shown"]},
                                  {t: v[b].get(metric) for t, v in per.items() if v[b]["shown"]})
            for a, b in PAIRS}
    r = list(rounds.values())
    return {"testers": len(per), "lists": lists, "totals": total, "comparisons": comparisons,
            "by_round": {str(n): {k: rates(c) for k, c in by_round[n].items()} for n in sorted(by_round)},
            "rounds_completed": {"mean": float(np.mean(r)) if r else None, "at_least_5": sum(x >= 5 for x in r),
                                 "at_least_10": sum(x >= 10 for x in r), "per_tester": rounds},
            "per_tester": per}


GROUPS = ("old_artists_0", "old_artists_1", "old_artists_2_plus", "unknown")


def tester_groups(impressions):
    """tester -> group by the number of old-catalogue artists among the form's picks (picked artists and artists of
    picked songs), logged by the API as old_seed_artists: "old_artists_0" (the 7 old-catalogue songs follow only
    artists translated from the new catalogue, also those of new-only songs picked with +, so they tell little about
    the main model), "old_artists_1", "old_artists_2_plus"; "unknown" for lists
    logged before the field existed (team tests before 08/12 ~07:00). Conclusions about the main model are drawn
    from the testers with at least 1 such artist."""
    group = {}
    for imp in impressions:
        t, n = imp.get("tester") or "?", imp.get("old_seed_artists")
        if isinstance(n, int):
            group[t] = "old_artists_0" if n == 0 else "old_artists_1" if n == 1 else "old_artists_2_plus"
        else:
            group.setdefault(t, "unknown")
    return group


MAX_ROUND = 9          # the model keeps the last 9 songs as the session; longer sessions are grouped with 9


def by_round(impressions, feedback, listens, part, modes):
    """Online counterpart of the offline session curve (report 6.4): metrics per mode by the number of songs already
    in the session when the list was shown (0 = first list, from the picks only)."""
    rounds = defaultdict(list)
    for imp in impressions:
        rounds[min(len(imp.get("session") or []), MAX_ROUND)].append(imp)
    return {str(k): mode_metrics(rounds[k], feedback, listens, part, modes) for k in sorted(rounds)}


def mode_metrics(impressions, feedback, listens, part, modes, testers=None):
    """Per mode: shown songs, like / dislike rate, >= POSITIVE_SECONDS listen rate, new-artist songs shown and liked."""
    last = {}
    for r in feedback:
        last[(r["request_id"], r["song_id"])] = r["action"]
    heard = defaultdict(float)
    for e in listens:
        if e.get("event") == "end":
            k = (e.get("request_id"), e.get("song_id"))
            heard[k] = max(heard[k], e.get("seconds") or 0)
    m = {l: {"shown": 0, "like": 0, "dislike": 0, "listened": 0, "new_artist_shown": 0, "new_artist_liked": 0}
         for l in modes}
    for imp in impressions:
        if testers is not None and (imp.get("tester") or "?") not in testers:
            continue
        for it in imp.get(part, []):
            c = m.get(it.get("list"))
            if c is None:
                continue
            k = (imp["request_id"], it["song_id"])
            act = last.get(k)
            new = it.get("known_artist") is False
            c["shown"] += 1
            c["like"] += act == "like"
            c["dislike"] += act == "dislike"
            c["listened"] += heard.get(k, 0) >= POSITIVE_SECONDS
            c["new_artist_shown"] += new
            c["new_artist_liked"] += new and act == "like"
    for c in m.values():
        n = c["shown"]
        c.update(like_rate=c["like"] / n if n else None, dislike_rate=c["dislike"] / n if n else None,
                 listen_rate=c["listened"] / n if n else None,
                 new_artist_like_rate=c["new_artist_liked"] / c["new_artist_shown"] if c["new_artist_shown"] else None)
    return m


def analyse(rows, lists=LISTS, n_boot=2000, seed=42):
    A, E = lists
    credit = defaultdict(lambda: {A: 0, E: 0, "tester": None})
    likes = {l: {"like": 0, "dislike": 0} for l in lists}
    for r in rows:
        c = credit[r["request_id"]]
        c["tester"] = r.get("tester") or "?"
        c[r["list"]] += 1 if r["action"] == "like" else -1
        likes[r["list"]][r["action"]] += 1
    per_tester = defaultdict(lambda: {A: 0, E: 0, "tie": 0})
    for c in credit.values():
        w = A if c[A] > c[E] else E if c[E] > c[A] else "tie"
        per_tester[c["tester"]][w] += 1
    tot = {k: sum(t[k] for t in per_tester.values()) for k in (A, E, "tie")}
    n = tot[A] + tot[E]
    testers = sorted(per_tester)
    # Δ_AB of Chapelle et al. (2012): (wins_second − wins_first) / impressions; bootstrap over testers
    def delta(ts):
        a = sum(per_tester[t][A] for t in ts)
        e = sum(per_tester[t][E] for t in ts)
        m = a + e + sum(per_tester[t]["tie"] for t in ts)
        return (e - a) / m if m else 0.0
    rng = np.random.default_rng(seed)
    boots = [delta(rng.choice(testers, len(testers))) for _ in range(n_boot)] if testers else [0.0]
    return {
        "impressions_with_feedback": len(credit), "testers": len(testers), "feedback_rows": len(rows),
        "lists": list(lists), "wins": tot, f"{E}_win_share": tot[E] / n if n else None,
        "sign_test_p": sign_test(tot[A], tot[E]),
        f"delta_{E}_minus_{A}": delta(testers),
        "delta_ci95_bootstrap_testers": [float(np.quantile(boots, 0.025)), float(np.quantile(boots, 0.975))],
        "testers_preferring": {A: sum(per_tester[t][A] > per_tester[t][E] for t in testers),
                               E: sum(per_tester[t][E] > per_tester[t][A] for t in testers),
                               "equal": sum(per_tester[t][E] == per_tester[t][A] for t in testers)},
        "like_rate": {l: (v["like"] / (v["like"] + v["dislike"]) if v["like"] + v["dislike"] else None)
                      for l, v in likes.items()},
        "counts": likes, "per_tester": {t: per_tester[t] for t in testers},
    }


SLOTS = ("main", "discover", "new")


def _mix_lists(impressions):
    """Pilot "mix" lists (as mix_analysis: without the early drafts that held a popular new song)."""
    return [i for i in impressions if i.get("mode") == "mix"
            and not any(it.get("list") == "popular" for it in i.get("main", []))]


def listening_summary(impressions, feedback, listens):
    """Exploratory, set after seeing the data (08/12 evening): testers sampled the 30 s previews for a few seconds
    and liked the songs they knew without playing them, so the pre-registered ">= 20 s" metric says little. Per kind
    of place, over rated songs: share played at all (a "play" event), share of likes never played, median seconds
    heard per played song; overall distribution of the seconds heard."""
    last = {(r["request_id"], r["song_id"]): r["action"] for r in feedback}
    played = {(e.get("request_id"), e.get("song_id")) for e in listens if e.get("event") == "play"}
    secs = defaultdict(float)
    for e in listens:
        if e.get("event") == "end":
            k = (e.get("request_id"), e.get("song_id"))
            secs[k] = max(secs[k], e.get("seconds") or 0)
    tot = {k: {"rated": 0, "played": 0, "liked": 0, "liked_unplayed": 0, "seconds": []} for k in SLOTS}
    for imp in _mix_lists(impressions):
        for it in imp.get("main", []):
            key = (imp["request_id"], it["song_id"])
            act, slot = last.get(key), it.get("slot")
            if act is None or slot not in tot:
                continue
            c, p = tot[slot], key in played
            c["rated"] += 1
            c["played"] += p
            c["liked"] += act == "like"
            c["liked_unplayed"] += act == "like" and not p
            if p and key in secs:
                c["seconds"].append(secs[key])
    out, allsec = {}, []
    for k, c in tot.items():
        s = c.pop("seconds")
        allsec += s
        out[k] = {**c, "played_rate": c["played"] / c["rated"] if c["rated"] else None,
                  "liked_unplayed_share": c["liked_unplayed"] / c["liked"] if c["liked"] else None,
                  "median_seconds": float(np.median(s)) if s else None}
    a = np.array(allsec, float)
    out["seconds"] = {"plays": int(len(a)), "median": float(np.median(a)) if len(a) else None,
                      "under_5_share": float((a < 5).mean()) if len(a) else None,
                      "at_least_20_share": float((a >= POSITIVE_SECONDS).mean()) if len(a) else None}
    return out


def first_interaction(impressions, feedback_raw, listens):
    """Exploratory, set after seeing the data (08/12 evening): the song of a list the tester acted on first (first
    like / dislike or first play), by kind of place, against the share of places of that kind in the list.
    The logs keep the time to the second: inside one log the line order is the true order; a first rating and a first
    play in the same second on different songs cannot be ordered and the list is left out (`ambiguous`).
    Testers go top-down (rank 1 is usually first) and the order is shuffled, so "all" mostly measures position;
    "jump" keeps only lists whose first song is not at rank 1 (the tester skipped the top for it): the cleaner
    sign of what draws attention. Per tester: observed share − expected share of each kind (expected = places of
    that kind / places, for "jump" without the rank-1 song), paired sign-flip test and bootstrap over testers."""
    lists = {i["request_id"]: i for i in _mix_lists(impressions)}
    fb_first, ls_first = {}, {}
    for r in feedback_raw:                                   # file order = arrival order
        rid = r.get("request_id")
        if rid in lists and rid not in fb_first and r.get("action") in ("like", "dislike"):
            fb_first[rid] = r
    for e in listens:
        rid = e.get("request_id")
        if e.get("event") == "play" and rid in lists and rid not in ls_first:
            ls_first[rid] = e
    acc = defaultdict(lambda: {v: {"obs": defaultdict(float), "exp": defaultdict(float), "n": 0} for v in ("all", "jump")})
    kinds, by_kind, ambiguous, at_rank1, n_lists = Counter(), defaultdict(Counter), 0, 0, 0
    for rid, imp in lists.items():
        a, b = fb_first.get(rid), ls_first.get(rid)
        if not a and not b:
            continue
        if a and b and a.get("received_at") == b.get("received_at"):
            if a["song_id"] != b["song_id"]:
                ambiguous += 1
                continue
            first, kind = a, "same_second"
        elif a and (not b or a.get("received_at", "") < b.get("received_at", "")):
            first, kind = a, a["action"]
        else:
            first, kind = b, "play"
        items = imp.get("main", [])
        it = next((x for x in items if x["song_id"] == first["song_id"]), None)
        if it is None or it.get("slot") not in SLOTS:
            continue
        n_lists += 1
        kinds[kind] += 1
        by_kind[kind][it["slot"]] += 1
        count = Counter(x.get("slot") for x in items)
        top = next((x.get("slot") for x in items if x.get("rank") == 1), None)
        t = acc[imp.get("tester") or "?"]
        t["all"]["n"] += 1
        t["all"]["obs"][it["slot"]] += 1
        for s in SLOTS:
            t["all"]["exp"][s] += count[s] / len(items)
        if it.get("rank") == 1:
            at_rank1 += 1
        elif len(items) > 1:
            t["jump"]["n"] += 1
            t["jump"]["obs"][it["slot"]] += 1
            for s in SLOTS:
                t["jump"]["exp"][s] += (count[s] - (top == s)) / (len(items) - 1)
    out = {"lists": n_lists, "ambiguous_excluded": ambiguous,
           "first_at_rank1_share": at_rank1 / n_lists if n_lists else None,
           "first_action": dict(kinds), "by_action": {k: dict(v) for k, v in by_kind.items()}}
    for v in ("all", "jump"):
        rows = {tt: x[v] for tt, x in acc.items() if x[v]["n"]}
        n = sum(x["n"] for x in rows.values())
        out[v] = {"lists": n, "testers": len(rows), "slots": {}}
        for s in SLOTS:
            obs = sum(x["obs"][s] for x in rows.values())
            exp = sum(x["exp"][s] for x in rows.values())
            out[v]["slots"][s] = {
                "first": int(obs), "share": obs / n if n else None, "expected_share": exp / n if n else None,
                "per_tester": paired({tt: x["exp"][s] / x["n"] for tt, x in rows.items()},
                                     {tt: x["obs"][s] / x["n"] for tt, x in rows.items()})}
    return out


def survey_summary(rows, per_tester=None, groups=None):
    """M7, the end-of-pilot questionnaire (testers.SURVEY_ITEMS, 1–5 agreement): per item n, mean, SD, distribution
    and share of 4–5 ("agree"); skips; mean per tester group; Spearman correlation between a tester's overall
    satisfaction and their like rate over the 10-song lists (does the stated satisfaction follow the ratings?).
    The last row of a tester counts. Comments are kept for reading, not scored."""
    from scripts.app.testers import SURVEY_ITEMS
    last = {}
    for r in rows:
        if isinstance(r.get("tester"), str):
            last[r["tester"]] = r
    done = {t: r["answers"] for t, r in last.items() if not r.get("skipped") and isinstance(r.get("answers"), dict)}
    out = {"testers": len(last), "answered": len(done), "skipped": len(last) - len(done), "items": {},
           "comments": [r["comment"] for r in last.values() if r.get("comment")]}
    for k in SURVEY_ITEMS:
        v = np.array([a[k] for a in done.values() if isinstance(a.get(k), int)], float)
        out["items"][k] = {"n": int(len(v)), "mean": float(v.mean()) if len(v) else None,
                           "sd": float(v.std(ddof=1)) if len(v) > 1 else None,
                           "dist": {str(s): int((v == s).sum()) for s in range(1, 6)},
                           "agree_share": float((v >= 4).mean()) if len(v) else None}
    if groups:
        out["by_group"] = {}
        for g, name in (("old_artists_0", "old_artists_0"), ("old_artists_1_plus", "old_artists_1_plus")):
            v = [done[t]["satisfaction"] for t in done if groups.get(t) in
                 (("old_artists_1", "old_artists_2_plus") if g == "old_artists_1_plus" else (g,))]
            out["by_group"][name] = {"n": len(v), "satisfaction_mean": float(np.mean(v)) if v else None}
    if per_tester:
        like = {}
        for t, kinds in per_tester.items():
            shown = sum(kinds[k]["shown"] for k in ("main", "discover", "new") if k in kinds)
            liked = sum(kinds[k]["like"] for k in ("main", "discover", "new") if k in kinds)
            if shown:
                like[t] = liked / shown
        ts = sorted(t for t in done if t in like)
        out["satisfaction_vs_like_rate"] = {"testers": len(ts)}
        if len(ts) >= 5:
            from scipy.stats import spearmanr
            rho, p = spearmanr([done[t]["satisfaction"] for t in ts], [like[t] for t in ts])
            if np.isfinite(rho):
                out["satisfaction_vs_like_rate"].update(spearman_rho=float(rho), p=float(p))
    return out


PRIMARY = {"group": "old_artists_1_plus", "metric": "like_rate", "pair": "main_vs_discover",
           "text": "Ở người thử có ít nhất 1 nghệ sĩ kho cũ trong lựa chọn ở form, tỷ lệ ♥ của bài mô hình chính khác "
                   "tỷ lệ ♥ của bài nghệ sĩ mới (hai phía)"}


def preregistered(imps, feedback, listens, sets, ok_songs):
    """The analyses fixed on 08/12 before the pilot data (report 5.13).
    primary: H1, main vs discover like rate on the testers with >= 1 old-catalogue artist, with its reading.
    robustness: H1 and main vs new (a) on first lists only, (b) on songs with a preview only, (c) on every tester.
    descriptive: main vs new, new songs of known vs unknown artists, first list vs later lists per kind (the
    online session effect, 6.4), all on the >= 1 group. Only H1 is a test; the rest is reported with p but read as
    description (several comparisons, no correction)."""
    sub = lambda ts: [i for i in imps if (i.get("tester") or "?") in ts]
    g1 = sub(sets["old_artists_1_plus"])
    cmp_ = lambda ims, **kw: mix_analysis(ims, feedback, listens, **kw)["comparisons"]["like_rate"]
    entry = lambda c: {"result": c, "reading": reading(c)}
    base = cmp_(g1)
    out = {"primary": {**PRIMARY, "alpha": ALPHA, "equiv_margin": EQUIV_MARGIN, **entry(base[PRIMARY["pair"]])}}
    rob = {}
    for name, ims, kw in (("first_list", g1, {"which": "first"}), ("preview_ok", g1, {"songs": ok_songs}),
                          ("all_testers", imps, {})):
        c = cmp_(ims, **kw)
        rob[name] = {pair: entry(c[pair]) for pair in ("main_vs_discover", "main_vs_new")}
    out["primary"]["disagreeing_subsets"] = disagreeing(
        out["primary"], {k: v["main_vs_discover"] for k, v in rob.items()})
    rob["preview_ok"]["songs_with_preview"] = len(ok_songs)
    out["robustness"] = rob
    first = mix_analysis(g1, feedback, listens, which="first")["per_tester"]
    later = mix_analysis(g1, feedback, listens, which="later")["per_tester"]
    trend = {}
    for kind in ("main", "discover", "new"):
        a = {t: v[kind].get("like_rate") for t, v in first.items() if v[kind]["shown"]}
        b = {t: v[kind].get("like_rate") for t, v in later.items() if v[kind]["shown"]}
        trend[kind] = entry(paired(a, b))
    out["descriptive"] = {"main_vs_new": entry(base["main_vs_new"]),
                          "known_vs_unknown_new": entry(base["new_unknown_artist_vs_new_known_artist"]),
                          "first_vs_later": trend}
    return out


def main():
    global UNTIL
    args = sys.argv[1:]
    if "--until" in args:
        i = args.index("--until")
        UNTIL = args[i + 1]
        del args[i:i + 2]
    path = Path(args[0]) if args else LOG
    if not path.exists():
        print(f"Chưa có log: {path}")
        return
    res = {name: analyse(load(path, lists), lists) for name, lists in EXPERIMENTS.items()}
    d = path.parent                       # the listen and impression logs sit next to the feedback log
    res["shelf_with_listens"] = analyse(listen_rows(load(path, EXPERIMENTS["shelf"]), d / LISTEN.name,
                                                    d / IMPRESSIONS.name), EXPERIMENTS["shelf"])
    imps, listens = _jsonl(d / IMPRESSIONS.name), _jsonl(d / LISTEN.name)
    if any(i.get("pilot") for i in imps):
        imps = [i for i in imps if i.get("pilot")]    # only the pilot's lists (not demo use of the app)
    fb = {"main": load_any(path), "shelf": load(path, EXPERIMENTS["shelf"])}
    excluded = read_exclude(d / EXCLUDE.name)
    if excluded:                          # team members on the real link: out of every count and comparison
        imps = [i for i in imps if i.get("tester") not in excluded]
        listens = [e for e in listens if e.get("tester") not in excluded]
        fb = {k: [r for r in v if r.get("tester") not in excluded] for k, v in fb.items()}
    res["excluded_testers"] = sorted(excluded)
    mix = any(i.get("mode") == "mix" for i in imps)
    modes = {"main": MIX_LISTS if mix else ARMS, "shelf": EXPERIMENTS["shelf"]}
    if mix:
        res["mix"] = mix_analysis(imps, fb["main"], listens)
    if any(i.get("mode") in ARMS for i in imps):
        res["ab"] = ab_analysis(imps, fb["main"], listens)
    groups = tester_groups(imps)
    res["metrics"] = {part: mode_metrics(imps, fb[part], listens, part, modes[part]) for part in modes}
    res["by_round"] = {part: by_round(imps, fb[part], listens, part, modes[part]) for part in modes}
    res["groups"] = {}
    sets = {g: {t for t, x in groups.items() if x == g} for g in GROUPS}
    # the testers the main model is judged on: at least 1 picked artist in the old catalogue
    sets["old_artists_1_plus"] = sets["old_artists_1"] | sets["old_artists_2_plus"]
    for g, ts in sets.items():
        if not ts:
            continue
        res["groups"][g] = {
            "testers": len(ts),
            "metrics": {part: mode_metrics(imps, fb[part], listens, part, modes[part], ts) for part in modes},
            **({"mix": mix_analysis([i for i in imps if (i.get("tester") or "?") in ts], fb["main"], listens)}
               if mix else {"ab": ab_analysis([i for i in imps if (i.get("tester") or "?") in ts], fb["main"], listens)}),
            "pairs": {name: analyse([r for r in load(path, lists) if (r.get("tester") or "?") in ts], lists)
                      for name, lists in EXPERIMENTS.items()}}
    if mix:
        res.update(preregistered(imps, fb["main"], listens, sets, preview_ok(d / PREVIEW.name)))
    if mix:                               # exploratory, set after seeing the data (report 5.13)
        raw_fb = [r for r in _jsonl(path) if r.get("tester") not in excluded]
        res["exploratory"] = {"listening": listening_summary(imps, fb["main"], listens),
                              "first_interaction": first_interaction(imps, raw_fb, listens)}
    survey = [r for r in _jsonl(d / SURVEY.name) if r.get("tester") not in excluded]
    if survey:
        res["survey"] = survey_summary(survey, (res.get("mix") or {}).get("per_tester"), groups)
    res["cutoff"] = UNTIL
    res["source"] = str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path)
    out = d / OUT.name
    out.write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"→ {out}")
    print(json.dumps({k: ({a: b for a, b in v.items() if a != "per_tester"} if isinstance(v, dict) else v)
                      for k, v in res.items()}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
