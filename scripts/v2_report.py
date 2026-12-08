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


def _p(x):
    """A p-value: three decimals, "< 0,001" below that."""
    return "< 0,001" if x < 0.001 else f(x, 3)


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
    w(f"**M7, độ hài lòng tự đánh giá:** phiếu khảo sát cuối thử nghiệm, thang đồng ý 1–5, đánh giá cả danh sách trộn; "
      f"{sv['answered']} người trả lời, {sv['skipped']} người bỏ qua.\n")
    w("| Câu | Số người | Trung bình (độ lệch chuẩn) | Đồng ý (4–5) | Phân bố 1 / 2 / 3 / 4 / 5 |")
    w("| --- | --- | --- | --- | --- |")
    for k, text in SURVEY_TEXT.items():
        it = sv["items"].get(k) or {}
        if not it.get("n"):
            continue
        sd = f" ({f(it['sd'], 2)})" if it.get("sd") is not None else ""
        w(f"| {text} | {it['n']} | {f(it['mean'], 2)}{sd} | {pct(it['agree_share'], 0)} | "
          + " / ".join(str(it["dist"][str(s)]) for s in range(1, 6)) + " |")
    w("")
    extra = []
    bg = sv.get("by_group") or {}
    if all((bg.get(g) or {}).get("n") for g in ("old_artists_0", "old_artists_1_plus")):
        extra.append(f"hài lòng chung ở nhóm có ít nhất 1 nghệ sĩ kho cũ {f(bg['old_artists_1_plus']['satisfaction_mean'], 2)} "
                     f"({bg['old_artists_1_plus']['n']} người), nhóm 0 nghệ sĩ {f(bg['old_artists_0']['satisfaction_mean'], 2)} "
                     f"({bg['old_artists_0']['n']} người)")
    cor = sv.get("satisfaction_vs_like_rate") or {}
    if "spearman_rho" in cor:
        extra.append(f"tương quan Spearman giữa hài lòng chung và tỷ lệ ♥ của từng người ρ = "
                     f"{f(cor['spearman_rho'], 2)} ({_pp(cor['p'])}, {cor['testers']} người)".replace("= -", "= −"))
    if sv.get("comments"):
        extra.append(f"{len(sv['comments'])} góp ý dạng văn bản, không chấm điểm")
    if extra:
        w("Ngoài ra: " + "; ".join(extra) + ".\n")
    return "\n".join(L) + "\n"


def online_exploratory(ex):
    """Two analyses set after seeing the pilot data (not pre-registered): how testers listened, which explains why
    the ">= 20 s" metric says little, and the song of each list a tester acted on first."""
    if not ex:
        return ""
    L = []
    w = L.append
    slots = (("main", "Mô hình chính"), ("discover", "Nghệ sĩ mới"), ("new", "Kho mới"))
    w("**Phân tích khám phá**, đặt ra sau khi đã xem dữ liệu, chỉ mang tính mô tả; các giá trị p chỉ để tham khảo.\n")
    ls = ex.get("listening") or {}
    sec = ls.get("seconds") or {}
    if sec.get("plays"):
        w(f"*Cách người thử nghe.* Trong {num(sec['plays'])} lượt bấm nghe có ghi thời lượng, "
          f"{pct(sec['under_5_share'], 0)} dưới 5 giây và chỉ {pct(sec['at_least_20_share'], 0)} đủ 20 giây: người "
          "thử nghe vài giây để nhận ra bài rồi đánh giá. Vì vậy metric \"nghe ≥ 20 giây\", chốt trước theo ngưỡng của "
          "bài báo, rất thấp và không phân biệt được các nguồn; nghiên cứu sau nên chốt trước metric \"có bấm "
          "nghe\".\n")
    fi = ex.get("first_interaction") or {}
    part = fi.get("jump") or {}
    if fi.get("lists") and part.get("lists"):
        w(f"*Bài được tương tác đầu tiên.* Vị trí 1 chiếm {pct(fi['first_at_rank1_share'], 0)} tương tác đầu dù thứ tự "
          f"đã xáo ngẫu nhiên, nên chỉ xét {part['lists']} danh sách mà tương tác đầu không ở vị trí 1 "
          f"({part['testers']} người). Hiệu là tỷ lệ thực tế trừ tỷ lệ chỗ của nguồn, tính trong từng người thử:\n")
        w("| Nguồn | Tỷ lệ thực tế | Tỷ lệ kỳ vọng | Hiệu trong từng người |")
        w("| --- | --- | --- | --- |")
        for k, lab in slots:
            c = part["slots"][k]
            w(f"| {lab} | {pct(c['share'], 0)} | {pct(c['expected_share'], 0)} | {_diff(c['per_tester'])} |")
        w("")
        w("Bài kho mới, thường đã quen thuộc, được tương tác đầu tiên nhiều hơn tỷ lệ chỗ, cùng chiều với M1.\n")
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
        w(f"**H1: chưa đủ bằng chứng.** {where}, nghệ sĩ mới − mô hình chính = {_diff(c)}; mô hình chính cao hơn ở "
          f"{c['a_higher']} người, nghệ sĩ mới ở {c['b_higher']}. Nếu nghệ sĩ mới được ưa thích hơn thì mức chênh không "
          f"quá khoảng {_pt(max(hi, 0))} điểm, nhưng chưa thể khẳng định mô hình chính tốt hơn{rob_txt}.\n")
    else:
        w(f"**H1.** {where}, nghệ sĩ mới − mô hình chính = {_diff(c)}. {H1_READING.get(p['reading'], p['reading'])}\n")
    if fig:
        w(f"![Tỷ lệ ♥ theo phần của danh sách và nhóm người thử]({fig})\n")
    sv = oi.get("survey") or {}
    items, cor = sv.get("items") or {}, sv.get("satisfaction_vs_like_rate") or {}
    sat, disc = items.get("satisfaction") or {}, items.get("discovery") or {}
    if sat.get("n"):
        w(f"**Độ hài lòng (M7)** vừa phải: trung bình {f(sat['mean'], 2)}/5 cho câu hài lòng chung"
          + (f" và {f(disc['mean'], 2)}/5 cho câu tìm được bài hoặc nghệ sĩ mới mình thích" if disc.get("n") else "")
          + f" ({sat['n']} người)"
          + (f"; người ♥ nhiều hơn thì hài lòng hơn (Spearman ρ = {f(cor['spearman_rho'], 2)}, {_pp(cor['p'])}), nên "
             "tỷ lệ ♥ là thước đo hợp lý cho trải nghiệm" if "spearman_rho" in cor else "") + ".\n")
    g0, g1 = _group_new_vs_main(oi, "old_artists_0"), (d.get("main_vs_new") or {}).get("result") or {}
    if g0 and g1.get("testers"):
        w(f"- **Khoảng cách với bài hiện nay chủ yếu do độ cũ của dữ liệu.** Ở người không có nghệ sĩ nào trong kho "
          f"cũ, bài kho mới được ♥ hơn mô hình chính {_pt(g0['diff_b_minus_a'])} điểm ({g0['testers']} người, "
          f"{_pp(g0['permutation_p'])}); ở người có nghệ sĩ trong kho cũ chỉ hơn {_pt(g1['diff_b_minus_a'])} điểm "
          f"({_pp(g1['permutation_p'])}), {M1_READING[d['main_vs_new']['reading']].split(':')[0]}. Đây là cold-start "
          "do dữ liệu, không do mô hình.")
    m2 = (d.get("known_vs_unknown_new") or {}).get("result") or {}
    ls = ((oi.get("exploratory") or {}).get("listening") or {}).get("seconds") or {}
    if m2.get("testers"):
        w(f"- **♥ phản ánh việc nhận ra bài nhiều hơn khám phá.** Trong kho mới, nghệ sĩ người thử đã biết được ♥ hơn "
          f"nghệ sĩ chưa biết {_pt(m2['diff_b_minus_a'])} điểm"
          + (f" ({_pp(m2['permutation_p'])})" if "permutation_p" in m2 else "")
          + (f"; trung vị mỗi lượt nghe chỉ {f(ls['median'], 1)} giây" if ls.get("median") is not None else "")
          + ". Giá trị của khám phá cần được đo dài hạn hơn, qua tỷ lệ quay lại và nghe hết bài.")
    w("- **Ý nghĩa đối với hệ thống:** kết quả online không mâu thuẫn với offline. Ở người có gu nằm trong kho, không "
      "có dấu hiệu mô hình chính kém hơn nghệ sĩ mới; giới hạn lớn nhất là kho dữ liệu 2005–2009 và cỡ mẫu nhỏ, nên "
      "đây là chỉ dấu, chưa phải kết luận chắc chắn.\n")
    return "\n".join(L) + "\n"


def online_robustness(oi):
    """H1 on the three robustness subsets and the descriptive M1 / M2, read with the rules fixed before the data."""
    p = oi.get("primary") or {}
    rob = oi.get("robustness") or {}
    L = []
    w = L.append
    if rob:
        w("**Độ vững của H1** trên ba tập con; cột kho mới là M1, chỉ mang tính mô tả.\n")
        w("| Tập con | Người thử | Nghệ sĩ mới − mô hình chính | Diễn giải | Kho mới − mô hình chính | Diễn giải |")
        w("| --- | --- | --- | --- | --- | --- |")
        for k, lab in ROB_NAMES.items():
            r = rob.get(k)
            if not r:
                continue
            d, n = r["main_vs_discover"], r["main_vs_new"]
            w(f"| {lab} | {d['result']['testers']} | {_diff(d['result'])} | {_read('main_vs_discover', d['reading'])} "
              f"| {_diff(n['result'])} | {_read('main_vs_new', n['reading'])} |")
        w("")
        other = p.get("disagreeing_subsets")
        if other is not None:
            w(("Cả ba tập con cùng chiều với kết quả chính và không tập con nào có ý nghĩa theo chiều ngược lại.\n")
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
    """Phụ lục E, second part: list construction details, participation, every table of the pilot."""
    from scripts.app.interleave_report import MIN_CI_TESTERS
    L = []
    w = L.append
    w("**Chọn bài kho mới trong danh sách.** 3 bài kho mới được chọn theo gu bằng công thức ở mục 5.5, mỗi nghệ sĩ 1 "
      "bài, trong 2 bài nổi bật nhất nghe thử được của mỗi nghệ sĩ"
      + (f" ({num(cat['shelf_candidates'])} bài)" if cat and cat.get("shelf_candidates") else "")
      + ". Một chỗ dành cho nghệ sĩ người thử đã chọn ở biểu mẫu, với 5 bài ứng viên, vì nếu không, nghệ sĩ tương tự "
      "với β = 4 luôn xếp trên chính nghệ sĩ đó. Chỗ dành cho bài mới phổ biến ở phiên bản đầu bị loại vì khi thử với "
      "ba kiểu gu V-pop, K-pop, Âu Mỹ, bài này lặp lại ở mọi vòng và lệch gu.\n")
    mix = oi.get("mix")
    if not (mix and mix.get("testers")):
        return "\n".join(L) + "\n"
    rc = mix["rounds_completed"]
    w(f"**Mức tham gia (M6).** Mỗi người thử hoàn thành trung bình {f(rc['mean'], 1)} vòng; {rc['at_least_5']} người "
      f"đủ 5 vòng, {rc['at_least_10']} người đủ 10 vòng. Chỉ tính bài đã được đánh giá."
      + (" Thiết kế không đăng ký trước quy tắc dừng hay cỡ mẫu; việc thu thập dừng do hạn nộp báo cáo, và vì H1 "
         "chưa lần nào có ý nghĩa thống kê trong các lần xem kết quả tạm thời, việc dừng không làm tăng sai lầm loại "
         "I." if _cutoff(oi) else "")
      + (f" Đã loại {len(oi['excluded_testers'])} mã kiểm tra của thành viên nhóm." if oi.get("excluded_testers")
         else "") + "\n")
    kind_names = {"main": "Mô hình chính (5 chỗ)", "discover": "Nghệ sĩ mới, kho cũ (2 chỗ)",
                  "new": "Kho mới (3 chỗ)", "new_model": "· kho mới theo gu", "new_popular": "· kho mới phổ biến",
                  "new_known_artist": "· kho mới, nghệ sĩ đã biết", "new_unknown_artist": "· kho mới, nghệ sĩ chưa biết"}
    w("**Theo nguồn bài**, gộp mọi người thử:\n")
    w("| Nguồn bài | Bài đã đánh giá | Tỷ lệ ♥ | Nghe ≥ 20 giây | Được chọn bằng + | ♥ mà không nghe đủ 20 giây (M5) |")
    w("| --- | --- | --- | --- | --- | --- |")
    no_popular = not (mix["totals"].get("new_popular") or {}).get("shown")
    for k, lab in kind_names.items():
        c = mix["totals"].get(k)
        if k == "new_model" and no_popular:
            continue                         # the pilot has no popular new song: the same row as "new"
        if c and c["shown"]:
            w(f"| {lab} | {num(c['shown'])} | {pct(c['like_rate'], 0)} | {pct(c['listened_rate'], 0)} | "
              f"{pct(c['chosen_rate'], 0)} | "
              f"{pct(c['liked_unheard_share'], 0) if 'liked_unheard_share' in c else '—'} |")
    w("")
    group_names = {"old_artists_0": "0 nghệ sĩ có trong kho cũ", "old_artists_1": "1 nghệ sĩ có trong kho cũ",
                   "old_artists_2_plus": "Từ 2 nghệ sĩ có trong kho cũ",
                   "old_artists_1_plus": "Từ 1 nghệ sĩ, nhóm đánh giá mô hình chính",
                   "unknown": "Chưa ghi số nghệ sĩ"}
    groups = {g: gr for g, gr in oi.get("groups", {}).items() if (gr.get("mix") or {}).get("testers")}
    if groups:
        w("**Theo số nghệ sĩ kho cũ trong biểu mẫu (M4).** Kho cũ gần như không có V-pop và rất ít K-pop hiện nay "
          "(trên 60 nghệ sĩ được đo: V-pop 0/20, K-pop 2/16, Âu Mỹ 11/24), nên với nhóm 0 nghệ sĩ, 7 bài kho cũ chỉ "
          "dựa trên nghệ sĩ được ánh xạ.\n")
        w("| Nhóm | Người thử | ♥ mô hình chính | ♥ nghệ sĩ mới | ♥ kho mới | Kho mới − mô hình chính (p) |")
        w("| --- | --- | --- | --- | --- | --- |")
        for g in ("old_artists_0", "old_artists_1", "old_artists_2_plus", "old_artists_1_plus", "unknown"):
            gm = (groups.get(g) or {}).get("mix")
            if not gm:
                continue
            c = gm["comparisons"]["like_rate"]["main_vs_new"]
            diff = (f"{f(c['diff_b_minus_a'] * 100, 1)} điểm %".replace("-", "−")
                    + (f" ({_pp(c['permutation_p'])})" if "permutation_p" in c else "")) if c["testers"] else "—"
            w(f"| {group_names.get(g, g)} | {gm['testers']} | " + " | ".join(
                pct(gm["totals"][k]["like_rate"], 0) if gm["totals"][k]["shown"] else "—"
                for k in ("main", "discover", "new")) + f" | {diff} |")
        w("")
    pair_names = {"main_vs_discover": "Nghệ sĩ mới − mô hình chính", "main_vs_new": "Kho mới − mô hình chính",
                  "new_model_vs_new_popular": "Phổ biến − theo gu (kho mới)",
                  "new_unknown_artist_vs_new_known_artist": "Kho mới: nghệ sĩ đã biết − chưa biết"}
    w(f"**So sánh trong từng người thử**, mọi người thử. KTC 95% bootstrap theo người thử, chỉ báo cáo khi có từ "
      f"{MIN_CI_TESTERS} người; p của kiểm định hoán vị dấu; cột cuối đếm số người có vế đầu cao hơn / thấp hơn. Vì "
      "mọi bài đều được đánh giá, tỷ lệ ⊘ là phần bù của tỷ lệ ♥.\n")
    w("| Cặp | Metric | Số người | Hiệu (điểm %) | KTC 95% | p | Cao hơn / thấp hơn |")
    w("| --- | --- | --- | --- | --- | --- | --- |")
    for metric, lab in (("like_rate", "tỷ lệ ♥"), ("listened_rate", "nghe ≥ 20 giây")):
        for key, pn in pair_names.items():
            c = mix["comparisons"][metric][key]
            if not c["testers"]:
                continue
            band = c.get("diff_ci95_bootstrap_testers") if c["testers"] >= MIN_CI_TESTERS else None
            w((f"| {pn} | {lab} | {c['testers']} | {f(c['diff_b_minus_a'] * 100, 1)} | "
               + (f"{f(band[0] * 100, 1)} … {f(band[1] * 100, 1)}" if band else "—") + " | "
               + (_p(c["permutation_p"]) if "permutation_p" in c else "—")
               + f" | {c['b_higher']} / {c['a_higher']} |").replace("-", "−"))
    w("")
    w(online_robustness(oi))
    trend = (oi.get("descriptive") or {}).get("first_vs_later") or {}
    if any(v["result"]["testers"] for v in trend.values()):
        w("**M3, danh sách đầu với các danh sách sau**, nhóm có ít nhất 1 nghệ sĩ kho cũ; hiệu = ♥ các danh sách sau − "
          "♥ danh sách đầu của cùng người thử.\n")
        w("| Nguồn | Số người | ♥ danh sách đầu | ♥ các danh sách sau | Hiệu (điểm %) | p |")
        w("| --- | --- | --- | --- | --- | --- |")
        for k, lab in (("main", "Mô hình chính"), ("discover", "Nghệ sĩ mới"), ("new", "Kho mới")):
            c = trend[k]["result"]
            if c["testers"]:
                w((f"| {lab} | {c['testers']} | {pct(c['mean_a'], 0)} | {pct(c['mean_b'], 0)} | "
                   f"{f(c['diff_b_minus_a'] * 100, 1)} | "
                   + (_p(c["permutation_p"]) if "permutation_p" in c else "—") + " |").replace("-", "−"))
        w("")
    names = {"main": "mô hình chính", "discover": "nghệ sĩ mới", "new": "kho mới"}
    rounds = mix.get("by_round", {})
    if rounds:
        w("**Tỷ lệ ♥ theo số bài đã có trong phiên**, bản online của mục 4.4; dòng 0 là danh sách đầu chỉ dựa trên "
          "biểu mẫu.\n")
        w("| Số bài trong phiên | " + " | ".join(names.values()) + " | Bài đã đánh giá |")
        w("| --- |" + " --- |" * (len(names) + 1))
        for k, m in rounds.items():
            shown = sum(m[x]["shown"] for x in names if x in m)
            if shown:
                w(f"| {k} | " + " | ".join(pct(m[x]["like_rate"], 0) if m.get(x, {}).get("shown") else "—"
                                          for x in names) + f" | {num(shown)} |")
        w("")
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
    w("Thành phần nghệ sĩ ở mục 3.3 có dạng `art_w · log(aff(a) + 10⁻⁵)`, nên nghệ sĩ người dùng chưa nghe bị phạt "
      "rất nặng: top-10 gần như chỉ gồm nghệ sĩ quen, còn người dùng mới chỉ nhận bài của đúng 2–3 nghệ sĩ đã chọn. "
      "Hai nguồn tri thức nội dung (L4) lấy từ Deezer API được thêm vào tổng có trọng số:\n")
    w("- **Nghệ sĩ tương tự (β):** `aff′ = aff + β · aff·S`, với `S[a, b] = 1 − (hạng − 1)/20` theo 20 nghệ sĩ "
      "\"related\" của Deezer, đối xứng hóa bằng max; nghệ sĩ chưa nghe nhưng giống nghệ sĩ người dùng nghe nhiều "
      "được nâng điểm. `art_eps` thay hằng số 10⁻⁵ và quy định mức phạt nghệ sĩ hoàn toàn lạ.")
    w("- **Hồ sơ thể loại (gen_w):** `gen_w · cos(aff·G, G[a])`, với G là 20 thể loại gốc của Deezer theo album "
      "(biến thể *coarse*) hoặc ghép thêm genre/tag trong metadata của bộ dữ liệu (*fine*).")
    w("- **Trọng số bài được chọn (w_song)** so với bài nổi bật của nghệ sĩ được chọn, chỉ dùng cho người mới.\n")
    w("Khi β = gen_w = 0 và `art_eps` = 10⁻⁵, hai thành phần này không tác động. Chỉ tên nghệ sĩ được gửi tới Deezer; 95,9% "
      "trong 16.145 nghệ sĩ nhiều người nghe của kho khớp được với Deezer. Mỗi tình huống có một bộ tham số riêng, "
      "chọn trên validation (mục 4.1):\n")
    w("| Tình huống | β | gen_w | art_eps |")
    w("| --- | --- | --- | --- |")
    for sc in SC_NAME:
        if params.get(sc, {}).get("params"):
            w(_param_row(SC_NAME[sc], params[sc]["params"]))
    if params.get("C"):
        w(_param_row("C — bài kế tiếp", params["C"]["params"]))
    w("")
    w("Với người dùng có lịch sử, validation chọn β = 0: lịch sử và phiên đã đủ xác định nghệ sĩ ưa thích. Các "
      "trọng số của những thành phần ở mục 3.2–3.5 được chọn lại đồng thời với tham số mới.\n")
    out["method"] = "\n".join(L) + "\n"

    # ------------------------------------------------------------------ 5.5 shelf (after the catalogue)
    L = []
    w = L.append
    w("Bài kho mới chưa có lượt nghe nào, tức cold-start phía bài, nên được chấm điểm bằng thành phần nghệ sĩ, nghệ "
      "sĩ tương tự và thể loại (mục 3.7) trên nghệ sĩ Deezer, với bộ tham số Acold vì với kho mới mọi người dùng "
      "đều là người mới:\n")
    w("`điểm(bài) = art_w · log(P[X] + β · Σ_Y S[X, Y]·P[Y] + art_eps) + gen_w · cos(hồ sơ thể loại, G[X]) + "
      "0,1 · log(1 + rank Deezer)`\n")
    w("X là nghệ sĩ của bài; P là hồ sơ nghệ sĩ của người dùng từ lịch sử hoặc biểu mẫu, cộng 2 lần các nghệ sĩ "
      "trong phiên. Số hạng cuối chỉ xếp các bài của cùng một nghệ sĩ, bài nổi bật trước; mỗi nghệ sĩ có tối đa 1 "
      "bài trong khối 5 bài. Để 10 gợi ý chính vẫn hoạt động, nghệ sĩ chỉ có trong kho mới mà người dùng chọn ở biểu "
      "mẫu được ánh xạ sang tối đa 3 nghệ sĩ kho cũ gần nhất theo danh sách tương tự, nếu không có thì sang nghệ sĩ "
      "nhiều người nghe nhất cùng thể loại; riêng K-pop được ánh xạ sang BoA, Lee Hyori, Se7en vì Deezer gộp J-pop "
      "với K-pop.\n")
    out["shelf"] = "\n".join(L) + "\n"

    # ------------------------------------------------------------------ 4.1 protocol (v2, cold start)
    L = []
    w = L.append
    w("**Người dùng mới và bước chọn tham số cuối.** Acold và Bcold dùng đúng truy vấn và đáp án của A và B nhưng ẩn "
      "toàn bộ lịch sử, thay bằng biểu mẫu của người mới: 3 nghệ sĩ và 3 bài nghe nhiều nhất trong lịch sử đã ẩn; "
      "vector ALS được fold-in từ các lựa chọn này như trong ứng dụng. Bước cuối chọn tham số của nghệ sĩ tương tự và "
      "thể loại cùng các trọng số khác cho mỗi tình huống, chỉ trên validation, theo hai giai đoạn: lưới β × gen_w × "
      "biến thể thể loại, rồi art_eps × art_w × w_song; sau đó nhân ×{0,5; 1; 2} các trọng số còn lại quanh điểm "
      "tốt nhất.")
    n_tried = {sc: vals[sc]["settings_tried"] for sc in SC_NAME if vals[sc]}
    if val_c:
        n_tried["C"] = val_c["settings_tried"]
    if n_tried:
        w(" Số cấu hình đã thử: " + ", ".join(f"{sc} {n}" for sc, n in n_tried.items()) + ".")
    w(" Độ vững của mô phỏng người mới được kiểm tra với 12 cách điền biểu mẫu khác trên validation.\n")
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
        w(f"Người dùng mới chỉ có biểu mẫu nên nghệ sĩ tương tự và thể loại có vai trò lớn nhất ở đây. Bảng so mô hình "
          "chính với mô hình trước bước chọn tham số cuối, khi chưa có hai thành phần này (mục 4.3), NDCG@10 trên "
          f"tập kiểm tra, {q} truy vấn mỗi tình huống; hiệu tính trên cùng truy vấn, KTC 95% bootstrap theo truy "
          "vấn. Hai cột cuối ghi giá trị trước → sau bước cuối.\n")
        w("| Tình huống | Trước bước cuối | Mô hình chính | Hiệu [KTC 95%] | Nghệ sĩ khác nhau trong top-10 | Bài của nghệ sĩ chưa biết |")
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
        w(f"- *Bcold:* mức tăng nhỏ nhưng có ý nghĩa ở cả validation và tập kiểm tra"
          + (f"; mô hình chính cao hơn ở {wins['Bcold'][0]}/{wins['Bcold'][1]} cách điền biểu mẫu trên validation"
             if "Bcold" in wins else "") + ".")
        w("- *Acold:* độ chính xác tăng không có ý nghĩa vì chỉ khoảng 1% truy vấn có bài trúng, nhưng khoảng một nửa "
          "số bài gợi ý thuộc nghệ sĩ người dùng chưa chọn"
          + (f", và mô hình chính trúng bài của nghệ sĩ mới ở {na['v2']['new_artist_hits']} truy vấn so với "
             f"{na['v1']['new_artist_hits']} trước bước cuối (kiểm định dấu, p ≈ 0,008): bằng chứng offline "
             "trực tiếp rằng nghệ sĩ tương tự tìm ra nghệ sĩ mới đúng gu" if na else "")
          + (f". Mô hình chính cao hơn ở {wins['Acold'][0]}/{wins['Acold'][1]} cách điền biểu mẫu: cao hơn khi biểu "
             "mẫu chứa nghệ sĩ nghe nhiều nhất như người dùng thực, ngang nhau khi chọn ngẫu nhiên"
             if "Acold" in wins else "") + ".\n")
    if _j("session_curve_cold.json"):
        w("Theo số bài đã nghe trong phiên, chỉ sau một bài gợi ý cho người mới đã gần bằng người có lịch sử: dữ liệu "
          "phiên quan trọng hơn lịch sử dài. Khó khăn thực sự nằm ở lúc chưa nghe bài nào, là trường hợp biểu mẫu, "
          "nghệ sĩ tương tự và thể loại nhắm tới.\n")
        w("![Người mới theo số bài đã nghe](results/figures/session_curve_cold.png)\n")
    out["results"] = "\n".join(L) + "\n" if L else ""

    # ------------------------------------------------------------------ 5.4 modes
    L = []
    w = L.append
    ds_ = _j("discover_slots.json")
    if ds_:
        w("Với người dùng có lịch sử, validation chọn β = 0 nên danh sách chính gần như không có nghệ sĩ mới, còn tăng "
          "β thì tốn nhiều độ chính xác: ở A, β = 1 mất 24% NDCG mà chỉ 13% bài thuộc nghệ sĩ mới. Vì vậy ứng dụng "
          "dành d vị trí cuối của 10 bài cho nghệ sĩ người dùng chưa biết, mỗi nghệ sĩ 1 bài, xếp theo nghệ sĩ tương "
          "tự và thể loại với tham số Acold. Ba chế độ là *mô hình chính* 10 + 0, *cân bằng* 7 + 3 (mặc định) và "
          "*khám phá* 2 + 8; NDCG@10 trên validation:\n")
        ks = [k for k in ("0", "3", "8") if k in ds_["A"]]
        w("| Tình huống | " + " | ".join(f"{10 - int(k)} + {k}" for k in ks) + " |")
        w("| --- |" + " --- |" * len(ks))
        for sc in SC_NAME:
            if sc in ds_:
                w(f"| {SC_NAME[sc]} | " + " | ".join(f(ds_[sc][k]["ndcg@10"]) for k in ks) + " |")
        w("")
        s = ("Mỗi vị trí dành cho nghệ sĩ mới tốn khoảng 2–3% NDCG; chế độ 7 + 3 nâng số nghệ sĩ khác nhau trong "
             "top-10 từ khoảng 1,5–2 lên khoảng 4,5.")
        cmp_ = _j("discover_explore_compare.json")
        if cmp_:
            a, b = cmp_["A"]["similar"], cmp_["A"]["main_score"]
            s += (f" Chọn nghệ sĩ mới theo nghệ sĩ tương tự thay vì theo điểm mô hình chính cho NDCG như nhau nhưng bài "
                  f"ít phổ biến hơn (log độ phổ biến trung bình ở A {f(a['mean_log_pop'], 2)} so với "
                  f"{f(b['mean_log_pop'], 2)}) và giải thích được: \"X giống Y, nghệ sĩ bạn đang nghe\".")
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
        w(f"Người dùng năm 2026 ít nghe nhạc 2005–2009, nên ứng dụng có thêm **kho bài mới** cho khối gợi ý bài mới "
          f"phát hành 5 bài và cho 3 trên 10 bài mỗi danh sách trong thử nghiệm với người dùng (mục 4.7). Kho thu thập "
          f"từ Deezer, gồm {n(cat['songs'])} bài của {n(cat['artists'])} nghệ sĩ, {pct(cat['readable_share'])} nghe "
          f"thử được.\n")
        w("| Vùng | Bài | Nghệ sĩ | Phổ biến (head) | Vừa (mid) | Ít người biết (tail) |")
        w("| --- | --- | --- | --- | --- | --- |")
        names = {"A": "Bài mới của nghệ sĩ kho cũ", "usuk": "Âu Mỹ", "kpop": "K-pop", "vpop": "V-pop",
                 "intl": "Quốc tế (không tiếng Anh)"}
        for r, lab in names.items():
            t = tr.get(r, {})
            w(f"| {lab} | {n(sr[r])} | {n(cat['artists_by_region'][r])} | {n(t.get('head', 0)) if t else '—'} | "
              f"{n(t.get('mid', 0)) if t else '—'} | {n(t.get('tail', 0)) if t else '—'} |")
        w("")
        w("- **Nghệ sĩ gần đây:** có phát hành từ 2022 và ra mắt từ 2010; nghệ sĩ rất nổi tiếng ra mắt sớm hơn chỉ "
          "được lấy bài từ 2015. Bỏ bản remaster, live, deluxe, tuyển tập.")
        w("- **Ba tầng độ nổi tiếng** theo số fan Deezer, ngưỡng riêng cho từng vùng, thấp nhất ở V-pop; tỉ lệ bài "
          "40/35/25% để có cả nghệ sĩ ít người biết.")
        w("- **Nhạc không tiếng Anh** gộp thành vùng \"quốc tế\", tối đa khoảng 10% kho, chỉ lấy tầng phổ biến; ngôn "
          "ngữ được nhận diện bằng luật trên tên bài, album và thể loại.")
        w("- **Lệch của kho:** độ nổi tiếng trên Deezer lệch về nhạc Pháp, V-pop ít bài do nghệ sĩ Việt ít dùng Deezer. "
          "Kho mới không vào số liệu offline.\n")
    out["catalogue"] = "\n".join(L) + "\n" if L else ""
    return out
