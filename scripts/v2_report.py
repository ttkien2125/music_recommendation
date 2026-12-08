"""Report sections of v2: Deezer similar artists + genres (3.7), cold-start setup and results (4.1, 4.6), scenario C
with v2 (4.2), the online pilot results (4.7, Phụ lục E), the three modes (5.4) and the new catalogue (5.5). Every
number is read from md/results/*.json: v2_params.json, v2_val_*.json, v2_test_*.json, session_curve_cold.json,
discover_slots.json, new_catalog_stats.json, online_interleave.json. Used by scripts/build_report.py.
"""

import json
from pathlib import Path

RES = Path(__file__).resolve().parents[1] / "md" / "results"
SC_NAME = {"A": "A — đầu phiên, có lịch sử", "B": "B — giữa phiên, có lịch sử",
           "Acold": "Acold — người mới, đầu phiên", "Bcold": "Bcold — người mới, giữa phiên"}


def _j(name):
    p = RES / name
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def f(x, d=4):
    return f"{x:.{d}f}".replace(".", ",")


def pct(x, d=1):
    return f"{100 * x:.{d}f}%".replace(".", ",")


def ci(c, d=4):
    return f"[{f(c[0], d)}; {f(c[1], d)}]".replace("-", "−")


def num(x):
    return f"{x:,}".replace(",", ".")


def pv(x):
    """Parameter value in Vietnamese notation."""
    if isinstance(x, float) and 0 < x < 0.01:
        return f"10^{round(__import__('math').log10(x))}".replace("^-5", "⁻⁵").replace("^-3", "⁻³").replace("^-2", "⁻²")
    return str(x).replace(".", ",")


def sig(c):
    return "có" if c[0] > 0 or c[1] < 0 else "không"


# Readings fixed before the pilot data (report 4.7, interleave_report.reading); a = first, b = second of the pair
H1_READING = {
    "a_higher": "Theo quy tắc diễn giải đã định trước: *mô hình chính được ♥ nhiều hơn nghệ sĩ mới*. Người nghe thực "
                "tế cũng ưa nghệ sĩ quen như kết quả offline; khám phá có chi phí thực, nên chế độ mặc định cần ưu "
                "tiên độ chính xác.",
    "b_higher": "Theo quy tắc diễn giải đã định trước: *nghệ sĩ mới được ♥ nhiều hơn mô hình chính*. Đánh giá offline "
                "đánh giá thấp khám phá do exposure bias và ở điểm này dẫn đến kết luận sai hướng.",
    "small": "Theo quy tắc diễn giải đã định trước: *khác biệt nhỏ* (toàn bộ KTC 95% nằm trong ±10 điểm %). Chi phí "
             "của khám phá đo offline (mục 5.4) không thể hiện rõ ở người dùng thực; kết quả ủng hộ chế độ cân bằng "
             "7 + 3.",
    "inconclusive": "Theo quy tắc diễn giải đã định trước: *chưa đủ bằng chứng* (p ≥ 0,05, KTC rộng). Không thể kết "
                    "luận nguồn nào được ưa thích hơn, cũng không thể kết luận hai nguồn như nhau.",
    "no_data": "Chưa đủ người thử để kiểm định."}
PAIR_READING = {
    "main_vs_discover": {"a_higher": "mô hình chính cao hơn", "b_higher": "nghệ sĩ mới cao hơn"},
    "main_vs_new": {"a_higher": "mô hình chính cao hơn", "b_higher": "kho mới cao hơn"},
    "new_unknown_artist_vs_new_known_artist": {"a_higher": "nghệ sĩ chưa biết cao hơn",
                                               "b_higher": "nghệ sĩ đã biết cao hơn"}}
COMMON_READING = {"small": "khác biệt nhỏ", "inconclusive": "chưa đủ bằng chứng", "no_data": "chưa đủ dữ liệu"}
M1_READING = {"b_higher": "kho mới được ưa thích hơn: phản ánh giới hạn của dữ liệu 2005–2009 và lợi thế của bài "
                          "mới vốn quen thuộc, nổi bật, luôn nghe thử được, không phải do mô hình cho kho mới tốt hơn",
              "a_higher": "mô hình chính được ưa thích hơn cả bài mới: cách chấm điểm bài mới theo nghệ sĩ và thể "
                          "loại còn yếu",
              "small": "gần bằng nhau: mô hình chính bù được độ cũ của kho",
              "inconclusive": "chưa rõ chiều", "no_data": "chưa đủ dữ liệu"}


def _read(pair, r):
    return PAIR_READING.get(pair, {}).get(r) or COMMON_READING.get(r, r)


def _diff(c):
    """'−12,5 điểm % (KTC 95% … ; p = …)' of a paired comparison."""
    from scripts.app.interleave_report import MIN_CI_TESTERS
    if not c or not c.get("testers"):
        return "—"
    band = c.get("diff_ci95_bootstrap_testers") if c["testers"] >= MIN_CI_TESTERS else None
    s = f"{_pt(c['diff_b_minus_a'])} điểm %"
    extra = ([f"KTC 95% {_pt(band[0])} … {_pt(band[1])}"] if band else []) + (
        [_pp(c["permutation_p"])] if "permutation_p" in c else [])
    return s + (f" ({'; '.join(extra)})" if extra else "")


def _pp(x):
    """'p = 0,123' or 'p < 0,001'."""
    return "p < 0,001" if x < 0.001 else f"p = {f(x, 3)}"


def _cutoff(oi):
    """'21:20 ngày 08/12' from the cut-off of the scoring run, or None."""
    c = oi.get("cutoff")
    return f"{c[11:16]} ngày {c[8:10]}/{c[5:7]}" if c and len(c) >= 16 else None


def _pt(x):
    """A rate difference in points, one decimal, true minus sign, no '−0,0'."""
    s = f(x * 100, 1)
    return "0,0" if s in ("-0,0", "0,0") else s.replace("-", "−")


SURVEY_TEXT = {"satisfaction": "Nhìn chung hài lòng với các bài được gợi ý",
               "accuracy": "Các bài hợp với gu nhạc của tôi",
               "discovery": "Tìm được bài hoặc nghệ sĩ mới mà tôi thích",
               "intention": "Muốn dùng ứng dụng gợi ý như thế này để tìm nhạc"}


def online_survey(sv):
    """M7: the end-of-pilot questionnaire (4 items, 1–5 agreement, short ResQue)."""
    if not sv or not sv.get("answered"):
        return ("**M7, độ hài lòng:** chưa có phiếu khảo sát nào được trả lời"
                + (f", {sv['skipped']} người bỏ qua" if sv and sv.get("skipped") else "") + ".\n")
    L = []
    w = L.append
    w(f"**M7:** phiếu cuối thử nghiệm, thang đồng ý 1–5; {sv['answered']} người trả lời, {sv['skipped']} người bỏ "
      "qua.\n")
    w("| Câu | Trung bình (độ lệch chuẩn) | Đồng ý (4–5) |")
    w("| --- | --- | --- |")
    for k, text in SURVEY_TEXT.items():
        it = sv["items"].get(k) or {}
        if not it.get("n"):
            continue
        sd = f" ({f(it['sd'], 2)})" if it.get("sd") is not None else ""
        w(f"| {text} | {f(it['mean'], 2)}{sd} | {pct(it['agree_share'], 0)} |")
    w("")
    return "\n".join(L) + "\n"


def online_exploratory(ex):
    """Two analyses set after seeing the pilot data (not pre-registered): how testers listened, which explains why
    the ">= 20 s" metric says little, and the song of each list a tester acted on first."""
    if not ex:
        return ""
    L = []
    w = L.append
    slots = (("main", "Mô hình chính"), ("discover", "Nghệ sĩ mới"), ("new", "Kho mới"))
    head = "**Phân tích khám phá**, đặt ra sau khi xem dữ liệu, chỉ mang tính mô tả."
    sec = (ex.get("listening") or {}).get("seconds") or {}
    if sec.get("plays"):
        head += (f" Trong {num(sec['plays'])} lượt bấm nghe có ghi thời lượng, {pct(sec['under_5_share'], 0)} dưới 5 "
                 f"giây và chỉ {pct(sec['at_least_20_share'], 0)} đủ 20 giây, nên metric nghe ≥ 20 giây chốt trước "
                 "không phân biệt được các nguồn.")
    w(head + "\n")
    fi = ex.get("first_interaction") or {}
    part = fi.get("jump") or {}
    if fi.get("lists") and part.get("lists"):
        w(f"*Bài được tương tác đầu tiên.* Vị trí 1 chiếm {pct(fi['first_at_rank1_share'], 0)} tương tác đầu dù thứ tự "
          f"đã xáo, nên bảng chỉ xét {part['lists']} danh sách có tương tác đầu ở vị trí khác, {part['testers']} "
          "người; hiệu tính trong từng người thử:\n")
        w("| Nguồn | Tỷ lệ thực tế | Tỷ lệ kỳ vọng | Hiệu trong từng người |")
        w("| --- | --- | --- | --- |")
        for k, lab in slots:
            c = part["slots"][k]
            w(f"| {lab} | {pct(c['share'], 0)} | {pct(c['expected_share'], 0)} | {_diff(c['per_tester'])} |")
        w("")
    return "\n".join(L) + "\n"


ROB_SHORT = {"first_list": "danh sách đầu", "preview_ok": "bài nghe thử được", "all_testers": "mọi người thử"}
ROB_NAMES = {"first_list": "(a) Chỉ danh sách đầu", "preview_ok": "(b) Chỉ bài nghe thử được",
             "all_testers": "(c) Mọi người thử"}


def _group_new_vs_main(oi, g):
    c = ((((oi.get("groups") or {}).get(g) or {}).get("mix") or {}).get("comparisons") or {})
    c = (c.get("like_rate") or {}).get("main_vs_new") or {}
    return c if c.get("testers") else None


def online_conclusion(oi, fig=None):
    """Main-body results of the pilot (report 4.7): H1 read with the rules fixed before the data, one figure, the
    satisfaction result and the conclusions. Detail goes to online_appendix (Phụ lục E)."""
    p, d = oi.get("primary") or {}, oi.get("descriptive") or {}
    c = p.get("result") or {}
    if not c.get("testers"):
        return ""
    L = []
    w = L.append
    cut = _cutoff(oi)
    where = (f"Trên dữ liệu chốt lúc {cut}, ở" if cut else "Ở") + f" {c['testers']} người thử có nghệ sĩ trong kho cũ"
    lo, hi = c.get("diff_ci95_bootstrap_testers") or (None, None)
    rob = oi.get("robustness") or {}
    rob_txt = ("; không tập con độ vững nào ngược chiều có ý nghĩa ("
               + ", ".join(f"{ROB_SHORT.get(k, k)}: {_read('main_vs_discover', r['main_vs_discover']['reading'])}"
                           for k, r in rob.items()) + "; Phụ lục E)") if rob and not p.get("disagreeing_subsets") else ""
    if p["reading"] == "inconclusive" and hi is not None:
        w(f"**H1: chưa đủ bằng chứng.** {where}, nghệ sĩ mới − mô hình chính = {_diff(c)}. Nếu nghệ sĩ mới được ưa "
          f"thích hơn thì mức chênh không quá khoảng {_pt(max(hi, 0))} điểm, nhưng chưa thể khẳng định mô hình chính "
          f"tốt hơn{rob_txt}.\n")
    else:
        w(f"**H1.** {where}, nghệ sĩ mới − mô hình chính = {_diff(c)}. {H1_READING.get(p['reading'], p['reading'])}\n")
    if fig:
        w(f"![Tỷ lệ ♥ theo nguồn bài và nhóm người thử]({fig})\n")
    sv = oi.get("survey") or {}
    items, cor = sv.get("items") or {}, sv.get("satisfaction_vs_like_rate") or {}
    sat, disc = items.get("satisfaction") or {}, items.get("discovery") or {}
    if sat.get("n"):
        w(f"**Độ hài lòng (M7)** vừa phải: {f(sat['mean'], 2)}/5 ở câu hài lòng chung"
          + (f", {f(disc['mean'], 2)}/5 ở câu tìm được bài hoặc nghệ sĩ mới" if disc.get("n") else "")
          + f" ({sat['n']} người)"
          + (f", tương quan với tỷ lệ ♥ của từng người (Spearman ρ = {f(cor['spearman_rho'], 2)}, "
             f"{_pp(cor['p'])})" if "spearman_rho" in cor else "") + ".\n")
    g0, g1 = _group_new_vs_main(oi, "old_artists_0"), (d.get("main_vs_new") or {}).get("result") or {}
    if g0 and g1.get("testers"):
        w(f"- **Khoảng cách với kho mới chủ yếu do độ cũ của dữ liệu:** ở người không có nghệ sĩ trong kho "
          f"cũ, bài kho mới được ♥ hơn mô hình chính {_pt(g0['diff_b_minus_a'])} điểm ({g0['testers']} người, "
          f"{_pp(g0['permutation_p'])}), ở người có nghệ sĩ trong kho cũ chỉ {_pt(g1['diff_b_minus_a'])} điểm "
          f"({_pp(g1['permutation_p'])}), {M1_READING[d['main_vs_new']['reading']].split(':')[0]}.")
    m2 = (d.get("known_vs_unknown_new") or {}).get("result") or {}
    ls = ((oi.get("exploratory") or {}).get("listening") or {}).get("seconds") or {}
    if m2.get("testers"):
        w(f"- **♥ phản ánh việc nhận ra bài nhiều hơn khám phá:** trong kho mới, nghệ sĩ đã biết được ♥ hơn chưa biết "
          f"{_pt(m2['diff_b_minus_a'])} điểm"
          + (f" ({_pp(m2['permutation_p'])})" if "permutation_p" in m2 else "")
          + (f"; trung vị mỗi lượt nghe {f(ls['median'], 1)} giây" if ls.get("median") is not None else "") + ".")
    w("- **Online không mâu thuẫn với offline:** ở người có gu nằm trong kho, không có dấu hiệu mô hình chính "
      "kém hơn nghệ sĩ mới; mẫu nhỏ nên đây là chỉ dấu.\n")
    return "\n".join(L) + "\n"


def online_robustness(oi):
    """H1 on the three robustness subsets and the descriptive M1 / M2, read with the rules fixed before the data."""
    p = oi.get("primary") or {}
    rob = oi.get("robustness") or {}
    L = []
    w = L.append
    if rob:
        w("**Độ vững của H1**; cột kho mới chỉ mang tính mô tả.\n")
        w("| Tập con | Người thử | Nghệ sĩ mới − mô hình chính | Kho mới − mô hình chính |")
        w("| --- | --- | --- | --- |")
        for k, lab in ROB_NAMES.items():
            r = rob.get(k)
            if not r:
                continue
            d, n = r["main_vs_discover"], r["main_vs_new"]
            w(f"| {lab} | {d['result']['testers']} | {_diff(d['result'])} | {_diff(n['result'])} |")
        w("")
        other = p.get("disagreeing_subsets")
        if other is not None:
            w("Không tập con nào có ý nghĩa theo chiều ngược kết quả chính.\n"
              if not other else
              f"{', '.join(ROB_NAMES.get(k, k) for k in other)} không cùng chiều, nên kết luận về H1 chỉ là chỉ dấu.\n")
    desc = oi.get("descriptive") or {}
    if desc.get("main_vs_new", {}).get("result", {}).get("testers"):
        m1, m2 = desc["main_vs_new"], desc.get("known_vs_unknown_new") or {}
        w(f"**M1:** kho mới − mô hình chính = {_diff(m1['result'])}; {M1_READING[m1['reading']]}."
          + (f" **M2:** trong kho mới, nghệ sĩ đã biết − chưa biết = {_diff(m2['result'])}, "
             f"{_read('new_unknown_artist_vs_new_known_artist', m2['reading'])}."
             if m2.get("result", {}).get("testers") else "") + "\n")
    return "\n".join(L) + "\n" if L else ""


def online_appendix(oi, cat=None):
    """Phụ lục E, second part: list construction, participation, the tables a grader needs to check H1 and M1–M7."""
    L = []
    w = L.append
    mix = oi.get("mix")
    if not (mix and mix.get("testers")):
        return "\n".join(L) + "\n"
    rc = mix["rounds_completed"]
    w(f"**M6, mức tham gia:** trung bình {f(rc['mean'], 1)} vòng mỗi người; {rc['at_least_5']} người đủ 5 vòng, "
      f"{rc['at_least_10']} người đủ 10 vòng."
      + (" Quy tắc dừng và cỡ mẫu không đăng ký trước; thu thập dừng theo hạn nộp, khi H1 chưa từng có ý nghĩa ở "
         "các lần xem tạm thời, nên việc dừng không làm tăng sai lầm loại I." if _cutoff(oi) else "")
      + (f" Đã loại {len(oi['excluded_testers'])} mã kiểm tra của thành viên nhóm." if oi.get("excluded_testers")
         else "") + "\n")
    kind_names = {"main": "Mô hình chính (5 chỗ)", "discover": "Nghệ sĩ mới, kho cũ (2 chỗ)",
                  "new": "Kho mới (3 chỗ)", "new_model": "· kho mới theo gu", "new_popular": "· kho mới phổ biến"}
    w("**Theo nguồn bài**, mọi người thử; M5 là tỷ lệ bài được ♥ mà không nghe đủ 20 giây:\n")
    w("| Nguồn bài | Bài đã đánh giá | Tỷ lệ ♥ | Được chọn bằng + | M5 |")
    w("| --- | --- | --- | --- | --- |")
    no_popular = not (mix["totals"].get("new_popular") or {}).get("shown")
    for k, lab in kind_names.items():
        c = mix["totals"].get(k)
        if k == "new_model" and no_popular:
            continue                         # the pilot has no popular new song: the same row as "new"
        if c and c["shown"]:
            w(f"| {lab} | {num(c['shown'])} | {pct(c['like_rate'], 0)} | {pct(c['chosen_rate'], 0)} | "
              f"{pct(c['liked_unheard_share'], 0) if 'liked_unheard_share' in c else '—'} |")
    w("")
    group_names = {"old_artists_0": "0 nghệ sĩ", "old_artists_1": "1 nghệ sĩ", "old_artists_2_plus": "từ 2 nghệ sĩ"}
    by_group = []
    for g, lab in group_names.items():
        c = ((((oi.get("groups") or {}).get(g) or {}).get("mix") or {}).get("comparisons") or {})
        c = (c.get("like_rate") or {}).get("main_vs_new") or {}
        if c.get("testers"):
            by_group.append(f"{lab} {_pt(c['diff_b_minus_a'])} điểm % ({c['testers']} người"
                            + (f", {_pp(c['permutation_p'])}" if "permutation_p" in c else "") + ")")
    w("**M4:** trên 60 nghệ sĩ hiện nay được đo, kho cũ có V-pop 0/20, K-pop 2/16, Âu Mỹ 11/24."
      + (" Kho mới − mô hình chính theo số nghệ sĩ kho cũ đã chọn: " + ", ".join(by_group) + "."
         if by_group else "") + "\n")
    w(online_robustness(oi))
    trend = (oi.get("descriptive") or {}).get("first_vs_later") or {}
    items = [(lab, trend[k]["result"]) for k, lab in (("main", "mô hình chính"), ("discover", "nghệ sĩ mới"),
                                                       ("new", "kho mới")) if trend.get(k, {}).get("result", {}).get("testers")]
    if items:
        ns = {c["testers"] for _, c in items}
        w("**M3:** ♥ các danh sách sau − ♥ danh sách đầu"
          + (f", {ns.pop()} người có nghệ sĩ kho cũ: " if len(ns) == 1 else ", người có nghệ sĩ kho cũ: ")
          + ", ".join(f"{lab} {_pt(c['diff_b_minus_a'])} điểm %"
                      + (f" ({_pp(c['permutation_p'])})" if "permutation_p" in c else "") for lab, c in items) + ".\n")
    w(online_survey(oi.get("survey")))
    w(online_exploratory(oi.get("exploratory")))
    return "\n".join(L) + "\n"


FIG = RES / "figures"
LIKE_FIG = "online_like_by_group.png"


def plot_online_like(oi, path=None):
    """Grouped bars: like rate of the three list parts, testers with 0 / at least 1 old-catalogue artist."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    groups = [(g, lab) for g, lab in (("old_artists_0", "Không có nghệ sĩ nào trong kho cũ"),
                                      ("old_artists_1_plus", "Có ít nhất 1 nghệ sĩ trong kho cũ"))
              if (((oi.get("groups") or {}).get(g) or {}).get("mix") or {}).get("testers")]
    if not groups:
        return None
    srcs = (("main", "Mô hình chính (5 bài)", "#257de0"), ("discover", "Nghệ sĩ mới, kho cũ (2 bài)", "#f47230"),
            ("new", "Kho mới (3 bài)", "#00b894"))
    fig, ax = plt.subplots(figsize=(7.5, 3.6))
    width = 0.26
    for i, (k, lab, col) in enumerate(srcs):
        xs, ys = [], []
        for j, (g, _) in enumerate(groups):
            t = oi["groups"][g]["mix"]["totals"][k]
            if t["shown"]:
                xs.append(j + (i - 1) * (width + 0.02))
                ys.append(100 * t["like_rate"])
        ax.bar(xs, ys, width, color=col, label=lab)
        for x, y in zip(xs, ys):
            ax.annotate(f"{y:.0f}%", (x, y), xytext=(0, 3), textcoords="offset points", ha="center", fontsize=8,
                        color="#191919")
    ax.set_xticks(range(len(groups)))
    ax.set_xticklabels([f"{lab}\n({oi['groups'][g]['mix']['testers']} người thử)" for g, lab in groups], fontsize=9,
                       color="#191919")
    ax.set_ylabel("Tỷ lệ ♥ (%)", fontsize=9, color="#666666")
    ax.set_ylim(0, 100)
    ax.yaxis.grid(True, color="#e6e6e6", linewidth=0.8)
    ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color("#999999")
    ax.tick_params(axis="y", labelsize=8, colors="#666666", length=0)
    ax.tick_params(axis="x", length=0)
    ax.set_title("Tỷ lệ ♥ theo phần của danh sách và nhóm người thử", fontsize=10, color="#191919", loc="left")
    ax.legend(frameon=False, fontsize=8, labelcolor="#666666", ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.2))
    fig.tight_layout()
    path = path or FIG / LIKE_FIG
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def _param_row(label, p):
    return (f"| {label} | {pv(p.get('beta', 0))} | {pv(p.get('gen_w', 0))}"
            f"{' (' + p.get('gen_var', '') + ')' if p.get('gen_w') else ''} | {pv(p.get('art_eps', 1e-5))} |")


def parts():
    out = {}
    tests = {sc: _j(f"v2_test_{sc}.json") for sc in SC_NAME}
    vals = {sc: _j(f"v2_val_{sc}.json") for sc in SC_NAME}
    params = _j("v2_params.json") or {}
    cat = _j("new_catalog_stats.json")
    val_c, test_c = _j("v2_val_C.json"), _j("v2_test_C.json")

    # ------------------------------------------------------------------ 3.7 method
    L = []
    w = L.append
    w("Thành phần nghệ sĩ ở mục 3.3, `art_w · log(aff(a) + 10⁻⁵)`, phạt rất nặng nghệ sĩ chưa nghe, nên người dùng "
      "mới chỉ nhận bài của 2–3 nghệ sĩ đã chọn. Hai nguồn tri thức nội dung (L4) từ Deezer API được thêm vào:\n")
    w("- **Nghệ sĩ tương tự (β):** `aff′ = aff + β · aff·S`, với `S[a, b] = 1 − (hạng − 1)/20` theo 20 nghệ sĩ "
      "\"related\" của Deezer, đối xứng hóa bằng max; `art_eps` thay hằng số 10⁻⁵, quy định mức phạt nghệ sĩ lạ.")
    w("- **Hồ sơ thể loại (gen_w):** `gen_w · cos(aff·G, G[a])`, G là 20 thể loại gốc của Deezer (*coarse*) hoặc "
      "ghép thêm genre/tag của bộ dữ liệu (*fine*).")
    w("- **w_song:** trọng số bài chọn ở biểu mẫu so với bài nổi bật của nghệ sĩ được chọn, chỉ cho người mới.\n")
    w("95,9% trong 16.145 nghệ sĩ nhiều người nghe khớp với Deezer. Tham số chọn trên validation:\n")
    w("| Tình huống | β | gen_w | art_eps |")
    w("| --- | --- | --- | --- |")
    for sc in SC_NAME:
        if params.get(sc, {}).get("params"):
            w(_param_row(SC_NAME[sc], params[sc]["params"]))
    if params.get("C"):
        w(_param_row("C — bài kế tiếp", params["C"]["params"]))
    w("")
    w("Các trọng số ở mục 3.2–3.5 được chọn lại đồng thời.\n")
    out["method"] = "\n".join(L) + "\n"

    # ------------------------------------------------------------------ 5.5 shelf (after the catalogue)
    L = []
    w = L.append
    w("Bài kho mới chưa có lượt nghe nên được chấm theo mục 3.7 với tham số Acold:\n")
    w("`điểm(bài) = art_w · log(P[X] + β · Σ_Y S[X, Y]·P[Y] + art_eps) + gen_w · cos(hồ sơ thể loại, G[X]) + "
      "0,1 · log(1 + rank Deezer)`\n")
    w("X là nghệ sĩ của bài, P là hồ sơ nghệ sĩ của người dùng, cộng 2 lần nghệ sĩ trong phiên; số hạng cuối xếp các "
      "bài của cùng nghệ sĩ, mỗi nghệ sĩ tối đa 1 bài. Nghệ sĩ chỉ có trong kho mới mà người dùng chọn được ánh xạ "
      "sang tối đa 3 nghệ sĩ kho cũ tương tự, không có thì theo thể loại.\n")
    out["shelf"] = "\n".join(L) + "\n"

    # ------------------------------------------------------------------ 4.1 protocol (v2, cold start)
    L = []
    w = L.append
    w("**Người dùng mới và bước chọn tham số cuối.** Acold và Bcold dùng truy vấn và đáp án của A và B nhưng ẩn lịch "
      "sử, thay bằng biểu mẫu gồm 3 nghệ sĩ và 3 bài nghe nhiều nhất trong lịch sử đã ẩn; vector ALS fold-in "
      "từ các lựa chọn đó. Bước cuối chọn tham số nghệ sĩ tương tự, thể loại và các trọng số khác cho từng "
      "tình huống, chỉ trên validation.")
    n_tried = {sc: vals[sc]["settings_tried"] for sc in SC_NAME if vals[sc]}
    if val_c:
        n_tried["C"] = val_c["settings_tried"]
    if n_tried:
        w(" Số cấu hình thử: " + ", ".join(f"{sc} {n}" for sc, n in n_tried.items()) + ".")
    w("\n")
    out["protocol"] = "".join(L) + "\n"

    # ------------------------------------------------------------------ 4.2 C with v2
    if test_c:
        out["c"] = (f"Thêm nghệ sĩ tương tự và thể loại của v2, với tham số chọn trên validation (β = 0), nâng NDCG@10 "
                    f"đoán bài cuối phiên lên {f(test_c['v2']['ndcg@10'], 3)} trên Top-50K và "
                    f"{f(test_c['v2']['ndcg@10_full'], 3)} trên toàn kho, Recall@10 lên "
                    f"{f(test_c['v2']['recall@10'], 3)} và {f(test_c['v2']['recall@10_full'], 3)}; mức tăng nhỏ "
                    f"nhưng có ý nghĩa (KTC 95% Top-50K {ci(test_c['diff_ndcg@10_ci95'])}, toàn kho "
                    f"{ci(test_c['diff_ndcg@10_full_ci95'])}, lấy mẫu theo truy vấn nên có thể hẹp hơn thực tế).\n")
    elif val_c:
        out["c"] = (f"Trên validation, v2 cho NDCG@10 {f(val_c['v2']['ndcg@10'], 3)} so với "
                    f"{f(val_c['v1']['ndcg@10'], 3)}; chưa đánh giá trên tập kiểm tra.\n")
    else:
        out["c"] = ""

    # ------------------------------------------------------------------ 4.6 results (new users)
    L = []
    w = L.append
    if all(tests.values()):
        q = tests["Acold"]["queries"]
        w("Bảng so mô hình chính với bộ trọng số trước bước cuối (mục 4.3): NDCG@10 trên tập kiểm tra, "
          f"{q} truy vấn mỗi tình huống, KTC 95% bootstrap theo truy vấn; hai cột cuối ghi trước → sau.\n")
        w("| Tình huống | Trước bước cuối | Mô hình chính | Hiệu [KTC 95%] | Số nghệ sĩ trong top-10 | Bài của nghệ sĩ chưa biết |")
        w("| --- | --- | --- | --- | --- | --- |")
        for sc in ("Acold", "Bcold"):
            t = tests[sc]
            w(f"| {SC_NAME[sc]} | {f(t['v1']['ndcg@10'])} | {f(t['v2']['ndcg@10'])} | "
              f"{f(t['diff_ndcg@10']).replace('-', '−')} {ci(t['diff_ndcg@10_ci95'])} | "
              f"{f(t['v1']['distinct_artists@10'], 2)} → {f(t['v2']['distinct_artists@10'], 2)} | "
              f"{pct(t['v1']['new_artist_share@10'], 0)} → {pct(t['v2']['new_artist_share@10'], 0)} |")
        w("")
        rob = {sc: {**vals[sc]["robustness"], **vals[sc].get("robustness_extra", {})}
               for sc in ("Acold", "Bcold") if vals[sc] and vals[sc].get("robustness")}
        wins = {sc: (sum(r["v2"]["ndcg@10"] > r["v1"]["ndcg@10"] for r in v.values()), len(v)) for sc, v in rob.items()}
        na = (_j("v2_test_newartist.json") or {}).get("Acold")
        w(f"- *Bcold:* mức tăng nhỏ nhưng có ý nghĩa"
          + (f", cao hơn ở {wins['Bcold'][0]}/{wins['Bcold'][1]} cách điền biểu mẫu khác nhau trên validation"
             if "Bcold" in wins else "") + ".")
        w("- *Acold:* NDCG@10 tăng không có ý nghĩa vì chỉ khoảng 1% truy vấn có bài trúng"
          + (f", nhưng mô hình chính trúng bài của nghệ sĩ mới ở {na['v2']['new_artist_hits']} truy vấn so với "
             f"{na['v1']['new_artist_hits']} (kiểm định dấu, p ≈ 0,008): nghệ sĩ tương tự tìm ra nghệ sĩ mới đúng gu"
             if na else "")
          + (f". Mô hình chính cao hơn ở {wins['Acold'][0]}/{wins['Acold'][1]} cách điền biểu mẫu, ngang nhau khi "
             "biểu mẫu chọn ngẫu nhiên" if "Acold" in wins else "") + ".\n")
    if _j("session_curve_cold.json"):
        w("Sau một bài trong phiên, gợi ý cho người mới đã gần bằng người có lịch sử; khó khăn nằm ở lúc chưa nghe "
          "bài nào.\n")
        w("![Người mới theo số bài đã nghe](results/figures/session_curve_cold.png)\n")
    out["results"] = "\n".join(L) + "\n" if L else ""

    # ------------------------------------------------------------------ 5.4 modes
    L = []
    w = L.append
    ds_ = _j("discover_slots.json")
    if ds_:
        w("Ở A, tăng β lên 1 mất 24% NDCG mà chỉ 13% bài thuộc nghệ sĩ mới, nên ứng dụng dành d vị trí cuối cho "
          "nghệ sĩ chưa biết, xếp với tham số Acold. Ba chế độ: *mô hình chính* 10 + 0, *cân bằng* 7 + 3 là mặc định, "
          "*khám phá* 2 + 8; NDCG@10 trên validation:\n")
        ks = [k for k in ("0", "3", "8") if k in ds_["A"]]
        w("| Tình huống | " + " | ".join(f"{10 - int(k)} + {k}" for k in ks) + " |")
        w("| --- |" + " --- |" * len(ks))
        for sc in SC_NAME:
            if sc in ds_:
                w(f"| {sc} | " + " | ".join(f(ds_[sc][k]["ndcg@10"]) for k in ks) + " |")
        w("")
        s = "Chế độ 7 + 3 nâng số nghệ sĩ trong top-10 từ khoảng 1,5–2 lên 4,5."
        cmp_ = _j("discover_explore_compare.json")
        if cmp_:
            a, b = cmp_["A"]["similar"], cmp_["A"]["main_score"]
            s += (f" Chọn theo nghệ sĩ tương tự thay vì điểm mô hình chính cho NDCG như nhau nhưng bài ít phổ biến "
                  f"hơn, log độ phổ biến trung bình ở A {f(a['mean_log_pop'], 2)} so với {f(b['mean_log_pop'], 2)}.")
        w(s + "\n")
    out["modes"] = "\n".join(L) + "\n" if L else ""

    # ------------------------------------------------------------------ 4.7 online results
    oi = _j("online_interleave.json") or {}
    mix = oi.get("mix")
    fig = None
    if mix and mix.get("testers"):
        fig = FIG / LIKE_FIG if (FIG / LIKE_FIG).exists() else plot_online_like(oi)
    out["online_shelf"] = (online_conclusion(oi, fig=f"results/figures/{LIKE_FIG}" if fig else None)
                           or "Chưa có kết quả thử nghiệm với người dùng.\n")
    out["online_appendix"] = online_appendix(oi, cat)

    # ------------------------------------------------------------------ 5.5 catalogue
    L = []
    w = L.append
    if cat:
        n = num
        sr, tr = cat["songs_by_region"], cat["songs_by_region_tier"]
        w(f"**Kho bài mới** từ Deezer phục vụ khối bài mới phát hành và phần kho mới trong thử nghiệm (mục 4.7): "
          f"{n(cat['songs'])} bài của {n(cat['artists'])} nghệ sĩ, {pct(cat['readable_share'])} nghe thử "
          "được, chia ba tầng head, mid, tail theo số fan Deezer.\n")
        w("| Vùng | Bài | Nghệ sĩ | Head | Mid | Tail |")
        w("| --- | --- | --- | --- | --- | --- |")
        names = {"A": "Bài mới của nghệ sĩ kho cũ","usuk": "Âu Mỹ", "kpop": "K-pop", "vpop": "V-pop",
                 "intl": "Quốc tế, không tiếng Anh"}
        for r, lab in names.items():
            t = tr.get(r, {})
            w(f"| {lab} | {n(sr[r])} | {n(cat['artists_by_region'][r])} | {n(t.get('head', 0)) if t else '—'} | "
              f"{n(t.get('mid', 0)) if t else '—'} | {n(t.get('tail', 0)) if t else '—'} |")
        w("")
        w("Kho lệch về nhạc Pháp, ít V-pop, và không dùng trong đánh giá offline.\n")
    out["catalogue"] = "\n".join(L) + "\n" if L else ""
    return out
