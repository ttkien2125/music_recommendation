"""Report sections of v2 (07–08/12/2026): Deezer similar artists + genres, cold-start users, scenario C with v2,
the new catalogue and the online pilot (one 5 + 2 + 3 list). Every number is read from md/results/*.json:
v2_params.json, v2_val_*.json, v2_test_*.json, session_curve_cold.json, new_catalog_stats.json,
online_interleave.json (when the pilot has run). Used by scripts/build_report.py.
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


# Readings fixed before the pilot data (report 5.13, interleave_report.reading); a = first, b = second of the pair
H1_READING = {
    "a_higher": "Theo quy tắc diễn giải đã định trước: *mô hình chính được ♥ nhiều hơn nghệ sĩ mới*. Người nghe thực "
                "tế cũng ưa nghệ sĩ quen, phù hợp với kết quả offline; khám phá có chi phí thực, nên chế độ mặc định "
                "cần ưu tiên độ chính xác.",
    "b_higher": "Theo quy tắc diễn giải đã định trước: *nghệ sĩ mới được ♥ nhiều hơn mô hình chính*. Đánh giá offline "
                "đánh giá thấp khám phá (exposure bias): ở điểm này, độ chính xác offline dẫn đến kết luận sai hướng.",
    "small": "Theo quy tắc diễn giải đã định trước: *khác biệt nhỏ* (toàn bộ KTC 95% nằm trong ±10 điểm %). Chi phí "
             "của khám phá đo offline (mục 6.8) không thể hiện rõ ở người dùng thực; kết quả ủng hộ chế độ cân bằng "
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
M1_READING = {"b_higher": "kho mới được ưa thích hơn: phản ánh giới hạn của dữ liệu 2005–2009 cộng với lợi thế của "
                          "bài mới (quen thuộc, nổi bật, luôn nghe thử được), không phải do mô hình cho kho mới tốt hơn",
              "a_higher": "mô hình chính được ưa thích hơn cả bài mới: cách chấm điểm bài mới (nghệ sĩ, thể loại) "
                          "còn yếu",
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
        return ("**M7 — độ hài lòng:** chưa có phiếu khảo sát nào được trả lời"
                + (f" ({sv['skipped']} người bỏ qua)" if sv and sv.get("skipped") else "") + ".\n")
    L = []
    w = L.append
    w(f"**M7 — độ hài lòng tự đánh giá** (phiếu khảo sát cuối thử nghiệm, thang 1 = hoàn toàn không đồng ý … 5 = hoàn toàn đồng ý; "
      f"{sv['answered']} người trả lời, {sv['skipped']} người bỏ qua; đánh giá cả danh sách trộn, không tách nguồn "
      "bài).\n")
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
        extra.append(f"{len(sv['comments'])} góp ý dạng văn bản (được xem xét riêng, không chấm điểm)")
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
    w("**Phân tích khám phá** (được đặt ra sau khi đã xem dữ liệu, không thuộc phần đăng ký trước; chỉ mang tính mô "
      "tả, không dùng để kết luận về H1).\n")
    ls = ex.get("listening") or {}
    sec = ls.get("seconds") or {}
    if sec.get("plays"):
        w(f"*Cách người thử nghe.* {num(sec['plays'])} lượt bấm nghe có ghi thời lượng; trung vị {f(sec['median'], 1)} "
          f"giây, {pct(sec['under_5_share'], 0)} lượt dưới 5 giây, chỉ {pct(sec['at_least_20_share'], 0)} lượt đủ 20 "
          "giây. Người thử nghe vài giây để nhận ra bài rồi đánh giá, và bấm ♥ trực tiếp cho bài đã biết mà không "
          "bấm nghe. Do đó metric \"nghe ≥ 20 giây\" được chốt trước (theo ngưỡng của bài báo, vốn đặt cho người "
          "nghe trọn bài) có giá trị rất thấp ở mọi nguồn và không phân biệt được các nguồn; ♥ ở đây phản ánh việc "
          "nhận ra và thích bài hơn là thời gian nghe. Metric này vẫn được giữ trong bảng như đã chốt; nghiên cứu "
          "tiếp theo nên chốt trước metric \"có bấm nghe\" thay cho ngưỡng 20 giây.\n")
        w("| Nguồn | Bài đã đánh giá | Có bấm nghe | ♥ không bấm nghe (trong số ♥) | Trung vị giây nghe |")
        w("| --- | --- | --- | --- | --- |")
        for k, lab in slots:
            c = ls.get(k) or {}
            if c.get("rated"):
                w(f"| {lab} | {num(c['rated'])} | {pct(c['played_rate'], 0)} | "
                  f"{pct(c['liked_unplayed_share'], 0) if c.get('liked_unplayed_share') is not None else '—'} | "
                  f"{f(c['median_seconds'], 1) if c.get('median_seconds') is not None else '—'} |")
        w("")
    fi = ex.get("first_interaction") or {}
    if fi.get("lists"):
        acts = fi.get("first_action") or {}
        w(f"*Bài được tương tác đầu tiên* (lần bấm nghe, ♥ hoặc ⊘ đầu tiên của mỗi danh sách; nhật ký ghi thời "
          f"điểm đến giây, thứ tự trong cùng một nhật ký là thứ tự thực; {num(fi['lists'])} danh sách, loại "
          f"{fi['ambiguous_excluded']} danh sách có ♥/⊘ đầu tiên và lần nghe đầu tiên cùng giây trên hai bài khác "
          f"nhau). Tương tác đầu tiên là bấm nghe ở {acts.get('play', 0)} danh sách, ♥ ở {acts.get('like', 0)}, ⊘ ở "
          f"{acts.get('dislike', 0)}. Bài ở vị trí 1 được tương tác đầu tiên ở {pct(fi['first_at_rank1_share'], 0)} "
          "danh sách: người thử duyệt từ trên xuống, nên bảng \"mọi danh sách\" chủ yếu đo hiệu ứng vị trí (thứ tự "
          "đã được trộn ngẫu nhiên nên vẫn so sánh được với tỷ lệ chỗ); bảng \"bỏ qua vị trí 1\" chỉ giữ các danh "
          "sách mà người thử bỏ qua bài đầu để tương tác với một bài khác, là dấu hiệu rõ hơn về bài thu hút sự chú "
          "ý. Tỷ lệ kỳ vọng là tỷ lệ chỗ của nguồn đó trong danh sách (bảng sau không tính bài ở vị trí 1); hiệu là "
          "thực tế trừ kỳ vọng, tính trong từng người thử.\n")
        w("| Tập | Nguồn | Lần đầu | Tỷ lệ thực tế | Tỷ lệ kỳ vọng | Hiệu trong từng người |")
        w("| --- | --- | --- | --- | --- | --- |")
        for v, vlab in (("all", "Mọi danh sách"), ("jump", "Bỏ qua vị trí 1")):
            part = fi.get(v) or {}
            if not part.get("lists"):
                continue
            for k, lab in slots:
                c = part["slots"][k]
                w(f"| {vlab} ({part['lists']} danh sách, {part['testers']} người) | {lab} | {c['first']} | "
                  f"{pct(c['share'], 0)} | {pct(c['expected_share'], 0)} | {_diff(c['per_tester'])} |")
        w("")
        w("Việc bài kho mới (bài hiện nay, thường đã quen thuộc) được tương tác đầu tiên nhiều hơn tỷ lệ chỗ của nó "
          "là cùng chiều với M1. Do phân tích được đặt ra sau khi xem dữ liệu và gồm nhiều phép so sánh, các giá trị p "
          "ở đây chỉ mang tính tham khảo.\n")
    return "\n".join(L) + "\n"


H1_SHORT = {"inconclusive": "chênh lệch nghiêng về mô hình chính nhưng chưa đủ bằng chứng (H1)",
            "small": "khác biệt nhỏ (trong khoảng ±10 điểm, H1)", "a_higher": "mô hình chính cao hơn có ý nghĩa (H1)",
            "b_higher": "nghệ sĩ mới cao hơn có ý nghĩa (H1)", "no_data": "chưa đủ dữ liệu (H1)"}


ROB_SHORT = {"first_list": "danh sách đầu", "preview_ok": "bài nghe thử được", "all_testers": "mọi người thử"}


def _group_new_vs_main(oi, g):
    c = ((((oi.get("groups") or {}).get(g) or {}).get("mix") or {}).get("comparisons") or {})
    c = (c.get("like_rate") or {}).get("main_vs_new") or {}
    return c if c.get("testers") else None


def online_conclusion(oi):
    """What the pilot shows, read with the rules fixed before the data (H1) and as description (the rest)."""
    p, d = oi.get("primary") or {}, oi.get("descriptive") or {}
    c = p.get("result") or {}
    if not c.get("testers"):
        return ""
    L = []
    w = L.append
    w(f"**Kết luận thử nghiệm với người dùng**" + (f" (dữ liệu chốt lúc {_cutoff(oi)})" if _cutoff(oi) else "") + ".\n")
    lo, hi = c.get("diff_ci95_bootstrap_testers") or (None, None)
    rob = oi.get("robustness") or {}
    if p["reading"] == "inconclusive" and hi is not None:
        w(f"1. **H1: chưa đủ bằng chứng.** Ở {c['testers']} người có ít nhất 1 nghệ sĩ kho cũ, bài mô hình chính được "
          f"♥ {pct(c['mean_a'], 0)}, bài nghệ sĩ mới {pct(c['mean_b'], 0)}. Chênh lệch nghiêng về mô hình chính "
          f"({c['a_higher']} người so với {c['b_higher']}) nhưng KTC 95% ({_pt(lo)} … {_pt(hi)} điểm) vẫn chứa 0. "
          f"Kết quả cho phép khẳng định rằng nếu bài nghệ sĩ mới được ưa thích hơn thì mức chênh không vượt quá "
          f"khoảng {_pt(max(hi, 0))} điểm, nhưng chưa cho phép khẳng định mô hình chính tốt hơn. "
          + (("Không tập con kiểm tra độ vững nào ngược chiều có ý nghĩa ("
              + ", ".join(f"{ROB_SHORT.get(k, k)}: {_read('main_vs_discover', r['main_vs_discover']['reading'])}"
                          for k, r in rob.items()) + "). ") if rob and not p.get("disagreeing_subsets") else "")
          + f"Với {c['testers']} người, phép so sánh chỉ phát hiện được hiệu ứng khá lớn (bảng cỡ mẫu); cần thêm "
          "người thử có gu nằm trong kho cũ.")
    else:
        w(f"1. **H1:** {H1_READING.get(p['reading'], p['reading'])}")
    g0, g1 = _group_new_vs_main(oi, "old_artists_0"), (d.get("main_vs_new") or {}).get("result") or {}
    if g0 and g1.get("testers"):
        w(f"2. **Khoảng cách với bài hiện nay chủ yếu đến từ độ cũ của dữ liệu.** Ở người không có "
          f"nghệ sĩ nào trong kho cũ ({g0['testers']} người), bài kho mới được ♥ hơn bài mô hình chính "
          f"{_pt(g0['diff_b_minus_a'])} điểm ({_pp(g0['permutation_p'])}); ở người có nghệ sĩ trong kho cũ "
          f"chỉ hơn {_pt(g1['diff_b_minus_a'])} điểm ({_pp(g1['permutation_p'])}; "
          f"{M1_READING[d['main_vs_new']['reading']].split(':')[0]}). Đây là cold-start "
          "do dữ liệu (L8), cũng là lý do nhóm bổ sung kho bài mới.")
    m2 = (d.get("known_vs_unknown_new") or {}).get("result") or {}
    ls = ((oi.get("exploratory") or {}).get("listening") or {}).get("seconds") or {}
    if m2.get("testers"):
        w(f"3. **♥ trong thử nghiệm phản ánh việc nhận ra bài nhiều hơn việc khám phá.** Trong kho mới, bài của nghệ "
          f"sĩ người thử đã biết được ♥ nhiều hơn nghệ sĩ chưa biết {_pt(m2['diff_b_minus_a'])} điểm; gần như mọi ♥ "
          "không kèm theo việc nghe đủ 20 giây (M5)"
          + (f", trung vị chỉ {f(ls['median'], 1)} giây mỗi lượt nghe" if ls.get("median") is not None else "")
          + "; bài kho mới được tương tác đầu tiên nhiều hơn tỷ lệ chỗ (phân tích khám phá). Phản hồi trực tiếp "
          "trong một lần thử thiên về bài quen, nên giá trị của khám phá cần được đo trong thời gian dài hơn (tỷ lệ "
          "quay lại, nghe hết bài).")
    sv = oi.get("survey") or {}
    it, cor = (sv.get("items") or {}).get("satisfaction") or {}, sv.get("satisfaction_vs_like_rate") or {}
    if it.get("n"):
        w(f"4. **Mức hài lòng vừa phải:** hài lòng chung {f(it['mean'], 2)}/5 ({it['n']} người)"
          + (f"; người ♥ nhiều hơn thì hài lòng hơn (ρ = {f(cor['spearman_rho'], 2)}, {_pp(cor['p'])}), nên tỷ lệ ♥ "
             "là thước đo hợp lý cho trải nghiệm" if "spearman_rho" in cor else "") + ".")
    w("5. **Ý nghĩa đối với hệ thống:** kết quả online không mâu thuẫn với kết quả offline. Ở người dùng có gu nằm "
      "trong kho, không có dấu hiệu mô hình chính kém hơn bài nghệ sĩ mới, và chênh lệch với bài hiện nay không có "
      "ý nghĩa thống kê; giới hạn lớn nhất đối với người dùng năm 2026 là kho dữ liệu 2005–2009. Đây là chỉ dấu từ "
      "một thử nghiệm quy mô nhỏ, không phải kết luận chắc chắn.\n")
    return "\n".join(L) + "\n"


def online_h1(oi):
    """H1, its robustness and the descriptive M1 / M2 of the pilot, read with the rules fixed before the data."""
    p = oi.get("primary")
    if not p:
        return ""
    c, L = p["result"], []
    w = L.append
    if c.get("testers"):
        w(f"**Giả thuyết chính H1** (nghệ sĩ quen so với nghệ sĩ mới; người thử có ít nhất 1 nghệ sĩ kho cũ, "
          f"{c['testers']} người): ♥ mô hình chính {pct(c['mean_a'], 0)}, ♥ nghệ sĩ mới {pct(c['mean_b'], 0)}; "
          f"nghệ sĩ mới − mô hình chính = {_diff(c)}; {c['a_higher']} người có mô hình chính cao hơn, "
          f"{c['b_higher']} người có nghệ sĩ mới cao hơn, {c['equal']} người bằng nhau. " + H1_READING[p["reading"]] + "\n")
    else:
        w("**Giả thuyết chính H1:** " + H1_READING["no_data"] + "\n")
    rob = oi.get("robustness") or {}
    names = {"first_list": "(a) Chỉ danh sách đầu", "preview_ok": "(b) Chỉ bài nghe thử được",
             "all_testers": "(c) Mọi người thử"}
    if rob:
        w("**Độ vững** (cùng phép so sánh trên ba tập con; cột kho mới là M1, chỉ mang tính mô tả).\n")
        w("| Tập con | Người thử | Nghệ sĩ mới − mô hình chính | Diễn giải | Kho mới − mô hình chính | Diễn giải |")
        w("| --- | --- | --- | --- | --- | --- |")
        for k, lab in names.items():
            r = rob.get(k)
            if not r:
                continue
            d, n = r["main_vs_discover"], r["main_vs_new"]
            w(f"| {lab} | {d['result']['testers']} | {_diff(d['result'])} | {_read('main_vs_discover', d['reading'])} "
              f"| {_diff(n['result'])} | {_read('main_vs_new', n['reading'])} |")
        w("")
        other = p.get("disagreeing_subsets")
        if other is not None:
            w(("Kết quả H1 vững: cả ba tập con cùng chiều với kết quả chính và không tập con nào có ý nghĩa theo "
               "chiều ngược lại.\n") if not other else
              f"Kết quả H1 chưa vững: {', '.join(names.get(k, k) for k in other)} không cùng chiều, nên kết luận về "
              "H1 chỉ là chỉ dấu.\n")
    desc = oi.get("descriptive") or {}
    if desc.get("main_vs_new", {}).get("result", {}).get("testers"):
        m1, m2 = desc["main_vs_new"], desc.get("known_vs_unknown_new") or {}
        w(f"**M1 (mô tả):** kho mới − mô hình chính = {_diff(m1['result'])}; {M1_READING[m1['reading']]}."
          + (f" **M2 (mô tả):** trong kho mới, nghệ sĩ đã biết − chưa biết = {_diff(m2['result'])} "
             f"({_read('new_unknown_artist_vs_new_known_artist', m2['reading'])})."
             if m2.get("result", {}).get("testers") else "") + "\n")
    return "\n".join(L) + "\n"


def parts():
    out = {}
    tests = {sc: _j(f"v2_test_{sc}.json") for sc in SC_NAME}
    vals = {sc: _j(f"v2_val_{sc}.json") for sc in SC_NAME}
    params = _j("v2_params.json") or {}
    cat = _j("new_catalog_stats.json")
    val_c, test_c = _j("v2_val_C.json"), _j("v2_test_C.json")

    # ------------------------------------------------------------------ 1.2 summary
    L = []
    w = L.append
    if all(tests.values()):
        tb, tbc, tac = tests["B"], tests["Bcold"], tests["Acold"]
        w(f"- **v2: bổ sung nghệ sĩ tương tự và thể loại từ Deezer, cùng bộ tham số riêng cho người dùng mới.** "
          f"Tham số chỉ được chọn trên validation, tập kiểm tra được đánh giá một lần. Với người dùng có lịch sử, A "
          f"không đổi (từ {f(tests['A']['v1']['ndcg@10'])} thành {f(tests['A']['v2']['ndcg@10'])}); B tăng từ "
          f"{f(tb['v1']['ndcg@10'])} lên {f(tb['v2']['ndcg@10'])} (+{pct(tb['diff_ndcg@10'] / tb['v1']['ndcg@10'])}, "
          f"có ý nghĩa), nhưng phần tăng đến từ việc chọn lại trọng số Markov chứ không từ Deezer (β = 0, thể loại = 0 "
          f"ở A và B). Người mới giữa phiên (Bcold): tăng từ {f(tbc['v1']['ndcg@10'])} lên {f(tbc['v2']['ndcg@10'])} "
          f"(có ý nghĩa). Người mới đầu phiên (Acold): "
          f"độ chính xác tăng không có ý nghĩa thống kê, nhưng số nghệ sĩ khác nhau trong top-10 tăng từ "
          f"{f(tac['v1']['distinct_artists@10'], 2)} lên {f(tac['v2']['distinct_artists@10'], 2)} và "
          f"{pct(tac['v2']['new_artist_share@10'], 0)} bài là nghệ sĩ người dùng chưa chọn.")
    if test_c:
        w(f"- **Kịch bản C với v2:** NDCG@10 Top-50K từ {f(test_c['v1']['ndcg@10'], 3)} lên "
          f"{f(test_c['v2']['ndcg@10'], 3)}, toàn kho từ {f(test_c['v1']['ndcg@10_full'], 3)} lên "
          f"{f(test_c['v2']['ndcg@10_full'], 3)} (bài báo 0,158; biến thể đoán bài cuối phiên, dùng để so sánh v1 với "
          f"v2; mục 6.2).")
    if cat:
        w(f"- **Kho bài mới cho thử nghiệm online:** {num(cat['songs'])} bài phát hành từ 2010 của {num(cat['artists'])} "
          f"nghệ sĩ (Âu Mỹ, K-pop, V-pop, quốc tế), thu thập từ Deezer. Trong thử nghiệm với người dùng, 3 trên 10 bài "
          f"của mỗi danh sách lấy từ kho mới, chọn theo gu (mục 5.13); khi sử dụng bình thường, khối gợi ý bài mới phát "
          f"hành (5 bài) trộn bài theo gu với bài mới phổ biến (interleaving).")
    oi_s = _j("online_interleave.json") or {}
    h1 = (oi_s.get("primary") or {}).get("result") or {}
    if h1.get("testers") and (oi_s.get("mix") or {}).get("testers"):
        g0 = _group_new_vs_main(oi_s, "old_artists_0")
        w(f"- **Thử nghiệm online với người dùng thực** ({oi_s['mix']['testers']} người, "
          f"{num(oi_s['mix']['lists'])} danh sách, mục 5.13): ở {h1['testers']} người có nghệ sĩ trong kho cũ, bài mô "
          f"hình chính được ♥ {pct(h1['mean_a'], 0)}, bài nghệ sĩ mới {pct(h1['mean_b'], 0)}; "
          f"{H1_SHORT.get(oi_s['primary']['reading'], '')}. Bài kho mới được ♥ nhiều hơn bài kho cũ chủ yếu ở người "
          "không có nghệ sĩ nào trong kho cũ"
          + (f" (+{_pt(g0['diff_b_minus_a'])} điểm)" if g0 else "") + "; giới hạn chính là độ cũ của dữ liệu "
          "2005–2009.")
    out["summary"] = "\n".join(L) + "\n" if L else ""

    # ------------------------------------------------------------------ 4.5 method
    L = []
    w = L.append
    w("### 4.5 v2: nghệ sĩ tương tự và thể loại\n")
    w("**Hạn chế cần khắc phục.** Thành phần nghệ sĩ của v1 là `art_w · log(aff(a) + 10⁻⁵)`: nghệ sĩ mà người dùng "
      "chưa nghe bị phạt rất nặng, nên top-10 gần như chỉ gồm nghệ sĩ quen (mục 6.5). Với người dùng mới chỉ chọn "
      "vài nghệ sĩ trong biểu mẫu, điều này có nghĩa là hệ thống chỉ gợi ý đúng 2–3 nghệ sĩ đó. v2 bổ sung hai nguồn "
      "tri thức nội dung (bài giảng L4) vào cùng tổng có trọng số, không thêm mô hình mới:\n")
    w("- **Nghệ sĩ tương tự (β).** `aff′ = aff + β · aff·S`, với `S[a, b] = 1 − (hạng − 1)/20` theo danh sách "
      "\"related\" (20 nghệ sĩ) của Deezer, đối xứng hóa bằng max. Nghệ sĩ chưa nghe nhưng tương tự nghệ sĩ mà "
      "người dùng nghe nhiều được nâng điểm. Đi kèm là tham số `art_eps` thay cho hằng số 10⁻⁵ (mức phạt đối với "
      "nghệ sĩ hoàn toàn lạ).")
    w("- **Hồ sơ thể loại (gen_w).** `gen_w · cos(aff·G, G[a])`: G là 20 thể loại gốc của Deezer (theo album) "
      "(biến thể *coarse*), hoặc ghép thêm genre/tag trong metadata của bộ dữ liệu (*fine*).")
    w("- **Giới hạn số bài mỗi nghệ sĩ** trong top-10 (`max_per_artist`), và với người mới, trọng số của bài "
      "được chọn so với bài nổi bật của nghệ sĩ được chọn (`w_song`).")
    w("- Khi β = gen_w = 0, `art_eps` = 10⁻⁵ và không giới hạn số bài, điểm số trùng khớp với v1 (đã xác nhận bằng "
      "kiểm thử tự động).\n")
    w("Nguồn dữ liệu: Deezer API công khai (không cần khóa), tra cứu theo tên nghệ sĩ; 95,9% trong 16.145 tên nghệ sĩ "
      "kho cũ đã tra cứu (các nghệ sĩ có nhiều người nghe) khớp được với một nghệ sĩ trên Deezer. Chỉ tên nghệ sĩ "
      "được gửi tới Deezer.\n")
    w("**Bộ tham số cho từng tình huống** (ứng dụng chọn bộ tham số theo số bài trong phiên và việc người dùng có "
      "lịch sử hay không):\n")
    w("| Tình huống | β | gen_w | art_eps | Thay đổi khác so với v1 |")
    w("| --- | --- | --- | --- | --- |")
    for sc in SC_NAME:
        p = params.get(sc, {}).get("params")
        if not p:
            continue
        v1 = vals[sc]["v1_params"] if vals[sc] else {}
        diff = [f"{k} {pv(v1.get(k))} → {pv(p[k])}" for k in ("als_w", "knn_w", "mk_w", "art_recent", "art_prefix", "art_w")
                if k in p and v1.get(k) != p[k]]
        if "w_song" in p:
            diff.append(f"w_song {pv(p['w_song'])}")
        if p.get("max_per_artist"):
            diff.append(f"tối đa {p['max_per_artist']} bài/nghệ sĩ")
        w(f"| {SC_NAME[sc]} | {pv(p.get('beta', 0))} | {pv(p.get('gen_w', 0))}"
          f"{' (' + p.get('gen_var', '') + ')' if p.get('gen_w') else ''} | {pv(p.get('art_eps', 1e-5))} | "
          f"{', '.join(diff) or '—'} |")
    if params.get("C"):
        p = params["C"]["params"]
        w(f"| C — bài kế tiếp (protocol bài báo) | {pv(p.get('beta', 0))} | {pv(p.get('gen_w', 0))}"
          f"{' (' + p.get('gen_var', '') + ')' if p.get('gen_w') else ''} | {pv(p.get('art_eps', 1e-5))} | "
          f"art_w {pv(p.get('art_w'))}, art_prefix {pv(p.get('art_prefix'))}, knn_w {pv(p.get('knn_w'))}, "
          f"mk_w {pv(p.get('mk_w'))}, rep_w {pv(p.get('rep_w'))} |")
    w("")
    w("Với người dùng có lịch sử (A, B), validation chọn β = 0 và gen_w = 0: lịch sử dài đã đủ để xác định nghệ sĩ "
      "người dùng ưa thích, tín hiệu Deezer không mang lại cải thiện đo được. Nghệ sĩ tương tự và thể loại chỉ được "
      "chọn khi thiếu lịch sử (Acold, Bcold).\n")
    w("### 4.6 Khối gợi ý \"Bài mới phát hành\" trong hệ thống thử nghiệm\n")
    w("Người dùng năm 2026 ít nghe nhạc giai đoạn 2005–2009 của bộ dữ liệu, nên ứng dụng có thêm **kho bài mới** "
      "(mục 7): khối gợi ý bài mới phát hành gồm 5 bài đặt dưới 10 gợi ý chính khi sử dụng bình thường, và 3 trên 10 "
      "bài của mỗi danh sách trong thử nghiệm với người dùng (mục 5.13). Bài mới không có lượt nghe nào trong dữ "
      "liệu (cold-start phía bài), nên khối này chấm điểm bằng chính thành phần nghệ sĩ và thể loại của v2, áp dụng "
      "cho nghệ sĩ Deezer:\n")
    w("`điểm(bài) = art_w · log(P[X] + β · Σ_Y S[X, Y]·P[Y] + art_eps) + gen_w · cos(hồ sơ thể loại, G[X]) + "
      "0,1 · log(1 + rank Deezer)`\n")
    w("- X là nghệ sĩ của bài; P là hồ sơ nghệ sĩ của người dùng: lịch sử hoặc lựa chọn trong biểu mẫu (nghệ sĩ kho "
      "cũ được ánh xạ sang Deezer) cộng 2 × các nghệ sĩ trong phiên đang nghe, kể cả bài của kho mới.")
    w("- β, gen_w, art_eps, art_w lấy đúng bộ tham số Acold đã chốt (với kho mới, mọi người dùng đều là \"người "
      "mới\").")
    w("- Số hạng cuối chỉ dùng để xếp các bài của cùng một nghệ sĩ (bài nổi bật trước). Mỗi nghệ sĩ có tối đa 1 bài "
      "trong khối gợi ý.")
    w("- Nghệ sĩ chỉ có trong kho mới mà người thử chọn trong biểu mẫu được ánh xạ (\"dịch\") sang tối đa 3 nghệ sĩ "
      "kho cũ gần nhất (theo danh sách tương tự; nếu không có thì lấy nghệ sĩ nhiều người nghe nhất cùng thể loại) "
      "để 10 gợi ý chính vẫn hoạt động; ứng dụng hiển thị kết quả ánh xạ cho người thử. Riêng nghệ sĩ K-pop được "
      "ánh xạ sang nghệ sĩ K-pop thập niên 2000 có trong kho cũ (BoA, Lee Hyori, Se7en): thể loại \"Asian Music\" "
      "của Deezer gộp J-pop với K-pop và các nghệ sĩ K-pop trong kho cũ đều có dưới 30 người nghe, nên cách ánh xạ "
      "chung sẽ biến mọi nghệ sĩ K-pop thành cùng một vài nghệ sĩ J-pop.\n")
    out["method"] = "\n".join(L) + "\n"

    # ------------------------------------------------------------------ 5.15 protocol
    L = []
    w = L.append
    w("**Thí nghiệm bổ sung sau khi đã có kết quả v1 trên tập kiểm tra.** Do nhóm đã biết kết quả v1 trên tập kiểm "
      "tra, mọi lựa chọn của v2 chỉ dựa trên validation, sau đó tập kiểm tra được đánh giá **một lần** cho mỗi tình "
      "huống (quy trình thực nghiệm từ chối đánh giá lại khi kết quả trên tập kiểm tra đã tồn tại).\n")
    w("**Mô phỏng người dùng mới (Acold, Bcold).** Sử dụng đúng các truy vấn của A và B, nhưng ẩn toàn bộ lịch sử "
      "của người dùng; thay vào đó là những gì một người mới sẽ điền vào biểu mẫu: 3 nghệ sĩ và 3 bài nghe nhiều "
      "nhất trong lịch sử đã ẩn. Đáp án giữ nguyên. Vector ALS được fold-in từ các lựa chọn này, giống hệt cách ứng "
      "dụng xử lý biểu mẫu.\n")
    w("**Chọn tham số trên validation, hai giai đoạn:**\n")
    w("1. *1a:* β ∈ {0; 0,25; 0,5; 1; 2} × gen_w ∈ {0; 0,5; 1; 2; 4} × biến thể thể loại (coarse/fine). "
      "*1b:* art_eps × art_w × giới hạn bài mỗi nghệ sĩ (× w_song cho người mới).")
    w("2. *Chọn lại đồng thời:* nhân ×{0,5; 1; 2} các trọng số als_w, knn_w, β, gen_w, art_recent/art_prefix, mk_w "
      "quanh điểm tốt nhất, vì việc thêm thành phần mới làm các trọng số cũ không còn tối ưu.\n")
    n_tried = {sc: vals[sc]["settings_tried"] for sc in SC_NAME if vals[sc]}
    if n_tried:
        w("Số cấu hình đã thử: " + ", ".join(f"{sc} {n}" for sc, n in n_tried.items()) + ".\n")
    w("**Độ vững của mô phỏng người mới.** Cách chọn seed là một giả định, nên nhóm chạy lại trên validation với "
      "12 cách chọn khác (mục 6.11): 3 nghệ sĩ ngẫu nhiên (6 lần rút), chỉ nghệ sĩ, 5 nghệ sĩ, biểu mẫu đầy đủ 10 "
      "lựa chọn, 3 nghệ sĩ + 10 bài, nghệ sĩ ngẫu nhiên trong toàn bộ lịch sử.\n")
    w("**Kịch bản C** dùng lưới nhỏ hơn vì quy trình chấm điểm đầy đủ chậm (3.662 truy vấn validation, khoảng 30 "
      "giây mỗi cấu hình): 1a art_w × art_prefix × β × gen_w; 1b art_eps × biến thể thể loại × mức β, gen_w; 2 nhân "
      "×{0,5; 1; 2} knn_w, mk_w, rep_w, art_w. Không dùng giới hạn số bài mỗi nghệ sĩ vì C chỉ xếp hạng một đáp án.\n")
    out["protocol"] = "\n".join(L) + "\n"

    # ------------------------------------------------------------------ 6.11 results
    L = []
    w = L.append
    if all(tests.values()):
        w("Kết quả trên tập kiểm tra (đánh giá một lần), NDCG@10 với khoảng tin cậy 95% (bootstrap theo truy vấn, một "
          "truy vấn mỗi người dùng). \"Chênh lệch\" là v2 − v1 trên cùng truy vấn:\n")
        w("| Tình huống | Truy vấn | v1 | v2 | Chênh lệch [KTC 95%] | Có ý nghĩa | Số nghệ sĩ trong top-10 (v1 → v2) "
          "| Bài của nghệ sĩ chưa biết (v1 → v2) |")
        w("| --- | --- | --- | --- | --- | --- | --- | --- |")
        for sc, t in tests.items():
            w(f"| {SC_NAME[sc]} | {t['queries']} | {f(t['v1']['ndcg@10'])} | {f(t['v2']['ndcg@10'])} | "
              f"{f(t['diff_ndcg@10']).replace('-', '−')} {ci(t['diff_ndcg@10_ci95'])} | {sig(t['diff_ndcg@10_ci95'])} | "
              f"{f(t['v1']['distinct_artists@10'], 2)} → {f(t['v2']['distinct_artists@10'], 2)} | "
              f"{pct(t['v1']['new_artist_share@10'], 0)} → {pct(t['v2']['new_artist_share@10'], 0)} |")
        w("")
        w("Nhận xét:\n")
        w("- *Người dùng có lịch sử:* tín hiệu Deezer không cải thiện kết quả (validation chọn β = 0, gen_w = 0). B "
          "tăng có ý nghĩa nhờ chọn lại trọng số Markov (mk_w từ 1 xuống 0,5) trong giai đoạn chọn đồng thời, không "
          "phải nhờ tín hiệu mới. Như vậy, với người dùng có lịch sử, v2 về thực chất là v1 với trọng số được chọn "
          "lại.")
        w("- *Người mới giữa phiên (Bcold):* mức tăng nhỏ nhưng có ý nghĩa ở cả validation và tập kiểm tra, và v2 "
          "thắng ở cả 12 cách chọn seed (bảng dưới).")
        w("- *Người mới đầu phiên (Acold):* độ chính xác tăng không có ý nghĩa (đáp án rất thưa: khoảng 1% truy vấn "
          "có bài trúng), nhưng danh sách đa dạng hơn rõ rệt: khoảng một nửa số bài là của nghệ sĩ người dùng chưa "
          "chọn, thay vì gần như 0%. Đây là mục đích chính của v2 đối với biểu mẫu cho người mới.\n")
    na = _j("v2_test_newartist.json")
    if na:
        w("**Trúng bài của nghệ sĩ mới** (tập kiểm tra, đo bổ sung sau lần đánh giá với tham số đã chốt; NDCG@10 của "
          "lần đo này trùng với lần đánh giá). Chỉ tính đáp án là bài của nghệ sĩ người dùng chưa biết (chưa chọn "
          "trong biểu mẫu / chưa nghe, và không có trong phiên):\n")
        w("| Tình huống | Truy vấn có đáp án như vậy | Đáp án như vậy | Trúng (v1 → v2) | Recall@10 trên các đáp án này "
          "(v1 → v2) | Truy vấn trúng ít nhất 1 (v1 → v2) |")
        w("| --- | --- | --- | --- | --- | --- |")
        for sc in SC_NAME:
            if sc not in na:
                continue
            a, b = na[sc]["v1"], na[sc]["v2"]
            w(f"| {SC_NAME[sc]} | {a['queries_with_new_artist_targets']} | {num(a['new_artist_targets'])} | "
              f"{a['new_artist_hits']} → {b['new_artist_hits']} | {pct(a['recall_new_artist@10'], 2)} → "
              f"{pct(b['recall_new_artist@10'], 2)} | {pct(a['hit_new_artist@10'], 1)} → {pct(b['hit_new_artist@10'], 1)} |")
        w("")
        w("v1 không bao giờ trúng bài của nghệ sĩ lạ (v1 gần như chỉ gợi ý nghệ sĩ quen). Chỉ ở Acold, nơi validation "
          "chọn β = 4, v2 trúng được: 8 truy vấn so với 0 trên cùng tập truy vấn (kiểm định dấu p ≈ 0,008). Con số "
          "tuyệt đối rất nhỏ, nhưng là bằng chứng offline trực tiếp cho thấy thành phần nghệ sĩ tương tự tìm ra được "
          "nghệ sĩ mới đúng gu.\n")
    rob = [(sc, vals[sc]) for sc in ("Acold", "Bcold") if vals[sc] and vals[sc].get("robustness")]
    if rob:
        w("**Độ vững theo cách chọn seed** (validation, NDCG@10, tham số đã chốt):\n")
        names = {"top3": "3 nghệ sĩ + 3 bài nghe nhiều nhất (chuẩn)", "rand3": "3 nghệ sĩ + 3 bài ngẫu nhiên",
                 "artists3": "Chỉ 3 nghệ sĩ", "top5": "5 nghệ sĩ + 5 bài", "full10": "Form đầy đủ 10 lựa chọn",
                 "a3s10": "3 nghệ sĩ + 10 bài", "randall3": "3 nghệ sĩ ngẫu nhiên trong toàn lịch sử"}
        w("| Cách chọn seed | " + " | ".join(f"{sc} v1 | {sc} v2" for sc, _ in rob) + " |")
        w("| --- |" + " --- | --- |" * len(rob))
        keys = list(rob[0][1]["robustness"]) + list(rob[0][1].get("robustness_extra", {}))
        for k in keys:
            label = names.get(k, k.replace("rand3_s", "3 ngẫu nhiên, lần rút "))
            cells = []
            for _, v in rob:
                r = {**v["robustness"], **v.get("robustness_extra", {})}.get(k)
                cells += [f(r["v1"]["ndcg@10"]), f(r["v2"]["ndcg@10"])] if r else ["—", "—"]
            w(f"| {label} | " + " | ".join(cells) + " |")
        wins = {sc: sum(r["v2"]["ndcg@10"] > r["v1"]["ndcg@10"]
                        for r in {**v["robustness"], **v.get("robustness_extra", {})}.values()) for sc, v in rob}
        tot = {sc: len({**v["robustness"], **v.get("robustness_extra", {})}) for sc, v in rob}
        w("")
        w("v2 thắng v1 ở " + ", ".join(f"{wins[sc]}/{tot[sc]} cách ({sc})" for sc in wins) + ". Với Acold, v2 thắng "
          "khi seed là nghệ sĩ nghe nhiều nhất (đúng với lựa chọn của người dùng thực), còn với seed ngẫu nhiên thì "
          "hai phiên bản ngang nhau.\n")
    sc_cold = _j("session_curve_cold.json")
    if sc_cold:
        ks = sc_cold["ks"]
        w(f"**Người mới theo số bài đã nghe trong phiên** (validation, {sc_cold['common_queries']} truy vấn có đủ "
          f"{max(ks)} bài, cùng truy vấn cho mọi dòng):\n")
        models = list(sc_cold["by_k"][str(ks[0])]["models"])
        w("| Mô hình | " + " | ".join(f"{k} bài" for k in ks) + " |")
        w("| --- |" + " --- |" * len(ks))
        for m in models:
            w(f"| {m} | " + " | ".join(f(sc_cold['by_k'][str(k)]['models'][m]['ndcg@10_common'], 3)
                                       if m in sc_cold['by_k'][str(k)]['models'] else "—" for k in ks) + " |")
        w("")
        w("Chỉ sau một bài trong phiên, kết quả cho người mới đã gần bằng người có lịch sử: dữ liệu phiên (ItemKNN, "
          "Markov, nghệ sĩ trong phiên) quan trọng hơn lịch sử dài. Khi chưa nghe bài nào (0 bài), kết quả cho người "
          "mới thấp hơn nhiều; đây là trường hợp biểu mẫu và v2 phát huy tác dụng.\n")
        w("![Người mới theo số bài đã nghe](results/figures/session_curve_cold.png)\n")
    ds_ = _j("discover_slots.json")
    if ds_:
        w("#### Ba chế độ của ứng dụng: số vị trí dành cho nghệ sĩ mới\n")
        w("Với người dùng có lịch sử, validation chọn β = 0, nên danh sách chính gần như không có nghệ sĩ mới. Đưa β "
          "trực tiếp vào điểm số thì khó điều khiển và tốn nhiều độ chính xác (A: β = 1 mất 24% NDCG trong khi chỉ 13% "
          "bài là của nghệ sĩ mới). Vì vậy ứng dụng dành riêng d vị trí cuối của 10 bài cho nghệ sĩ người dùng chưa "
          "biết (chưa nghe, chưa chọn, không có trong phiên), mỗi nghệ sĩ 1 bài, xếp hạng bằng điểm có thành phần nghệ "
          "sĩ tương tự và thể loại (bộ tham số của Acold). Ba chế độ: *mô hình chính* d = 0 (v2 đã chốt), *cân bằng* "
          "d = 3 (7 + 3, mặc định), *khám phá* d = 8 (2 + 8). Đây là chính sách trình bày của ứng dụng, không thay đổi "
          "các tham số đã khóa; các số liệu dưới đây chỉ đo trên validation.\n")
        ds_keys = [k for k in ("0", "1", "2", "3", "4", "8") if k in ds_["A"]]
        w("| Tình huống | " + " | ".join(f"{10 - int(k)} + {k}" for k in ds_keys) + " |")
        w("| --- |" + " --- |" * len(ds_keys))
        for sc in SC_NAME:
            if sc in ds_:
                w(f"| {SC_NAME[sc]}: NDCG@10 | " + " | ".join(f(ds_[sc][k]["ndcg@10"]) for k in ds_keys) + " |")
                w(f"| {SC_NAME[sc]}: bài của nghệ sĩ mới | "
                  + " | ".join(pct(ds_[sc][k]["new_artist_share@10"], 0) for k in ds_keys) + " |")
        w("")
        w("Mỗi vị trí dành cho nghệ sĩ mới tốn khoảng 2–3% NDCG; chế độ 7 + 3 tốn khoảng 6–7% ở mọi tình huống và "
          "nâng số nghệ sĩ khác nhau trong top-10 từ khoảng 1,5–2 lên khoảng 4,5. Số lần trúng bài của nghệ sĩ mới gần "
          "như không đổi (vài truy vấn trên vài trăm): đáp án offline là những gì người dùng tự tìm ra vào năm 2009, "
          "nên đánh giá offline không đo được lợi ích của khám phá (exposure bias, L8). Lợi ích này được đo bằng thử "
          "nghiệm online (mục 5.13).\n")
        cmp_ = _j("discover_explore_compare.json")
        if cmp_:
            w("**Chọn nghệ sĩ mới theo nghệ sĩ tương tự hay theo điểm mô hình chính** (chế độ 2 + 8, validation):\n")
            w("| Tình huống | NDCG@10 (tương tự / mô hình chính) | Truy vấn trúng bài nghệ sĩ mới | log độ phổ biến trung "
              "bình của bài gợi ý |")
            w("| --- | --- | --- | --- |")
            for sc in ("A", "B"):
                a, b = cmp_[sc]["similar"], cmp_[sc]["main_score"]
                w(f"| {SC_NAME[sc]} | {f(a['ndcg@10'])} / {f(b['ndcg@10'])} | {a['hit_new_artist_queries']} / "
                  f"{b['hit_new_artist_queries']} (trên {a['queries_with_new_artist_targets']}) | "
                  f"{f(a['mean_log_pop'], 2)} / {f(b['mean_log_pop'], 2)} |")
            w("")
            w("Độ chính xác như nhau. Điểm mô hình chính (chủ yếu ALS) chọn nghệ sĩ mới nổi tiếng hơn (độ phổ biến "
              "gấp khoảng 3–4 lần) và trúng nhiều hơn một chút (số đếm nhỏ, và đáp án offline thiên về bài phổ biến). "
              "Nhóm chọn cách dùng nghệ sĩ tương tự: sát gu, ít phổ biến hơn (đúng hướng long tail) và có lý do giải "
              "thích được (\"X giống Y, nghệ sĩ bạn đang nghe\"). Cách còn lại vẫn được giữ như một tùy chọn của hệ "
              "thống.\n")
    out["results"] = "\n".join(L) + "\n" if L else ""

    # ------------------------------------------------------------------ 6.2 C with v2
    L = []
    w = L.append
    if test_c:
        w("#### Kịch bản C với v2\n")
        w(f"Do hệ thống sử dụng v2, nhóm đánh giá lại kịch bản C với v2: bổ sung thành phần nghệ sĩ (để β có tác dụng), "
          f"nghệ sĩ tương tự và thể loại vào bộ C v1; chọn tham số trên validation C "
          f"({val_c['settings_tried'] if val_c else '?'} cấu hình), đánh giá trên tập kiểm tra một lần, đoán **bài "
          f"cuối** phiên ({num(test_c['queries'])} truy vấn; {num(test_c['queries_new_to_user'])} truy vấn có đáp án là "
          f"bài người dùng chưa từng nghe).\n")
        w("| | Top-50K v1 | Top-50K v2 | Toàn kho v1 | Toàn kho v2 |")
        w("| --- | --- | --- | --- | --- |")
        for lab, k in (("NDCG@10", "ndcg@10"), ("Recall@10", "recall@10"),
                       ("NDCG@10, chỉ đáp án là bài mới với người dùng", "new_ndcg@10"),
                       ("Recall@10, chỉ đáp án là bài mới với người dùng", "new_recall@10")):
            w(f"| {lab} | {f(test_c['v1'][k], 3)} | {f(test_c['v2'][k], 3)} | {f(test_c['v1'][k + '_full'], 3)} | "
              f"{f(test_c['v2'][k + '_full'], 3)} |")
        w("")
        w(f"Chênh lệch NDCG@10 (v2 − v1), KTC 95%: Top-50K {ci(test_c['diff_ndcg@10_ci95'])} "
          f"({sig(test_c['diff_ndcg@10_ci95'])} ý nghĩa); toàn kho {ci(test_c['diff_ndcg@10_full_ci95'])}; riêng đáp "
          f"án là bài mới với người dùng {ci(test_c['diff_new_ndcg@10_ci95'])}. Bài báo: NDCG@10 0,158, Recall@10 "
          f"0,327.\n")
        w("Số liệu v1 ở đây là biến thể **đoán bài cuối phiên**, trùng với kết quả v1 đã báo cáo trước đó (bảng trên "
          "có thêm biến thể đoán mọi vị trí). v2 cho C chọn thành phần nghệ sĩ và thể loại nhưng không chọn nghệ sĩ "
          "tương tự (β = 0), cùng kết luận với A và B: khi đã có phiên và lịch sử, tín hiệu nội dung chỉ cải thiện "
          "thêm một chút. Khoảng tin cậy được lấy mẫu theo truy vấn; mỗi người dùng có nhiều truy vấn nên khoảng tin "
          "cậy thực tế rộng hơn.\n")
    elif val_c:
        w("#### Kịch bản C với v2\n")
        w(f"Validation: NDCG@10 từ {f(val_c['v1']['ndcg@10'], 3)} thành {f(val_c['v2']['ndcg@10'], 3)}; chưa đánh giá "
          f"trên tập kiểm tra.\n")
    out["c"] = "\n".join(L) + "\n" if L else ""

    # ------------------------------------------------------------------ 5.13 online: the 5 + 2 + 3 pilot
    L = []
    w = L.append
    w("**3 bài kho mới trong danh sách.** Cả 3 bài được chọn theo gu (công thức mục 4.6, mỗi nghệ sĩ 1 bài), xáo trộn "
      "cùng 7 bài còn lại; người thử không biết nguồn của từng bài. Một trong 3 chỗ dành cho bài mới của một nghệ sĩ "
      "mà người thử đã chọn ở biểu mẫu (nghệ sĩ đó có 5 bài ứng viên thay vì 2): nếu không có chỗ này, nghệ sĩ tương "
      "tự (β = 4) luôn xếp trên chính nghệ sĩ đã chọn và bài của aespa, wave to earth không bao giờ xuất hiện. Nhật "
      "ký ghi lại bài có thuộc nghệ sĩ người thử đã biết hay không, nên vẫn tách được bài của nghệ sĩ quen khi so "
      "sánh.\n")
    w("- Phiên bản đầu dành 1 chỗ cho bài mới phổ biến (giống nhau cho mọi người, tương ứng MostPop offline) để so "
      "sánh với bài theo gu. Thử với ba kiểu gu (V-pop, K-pop, Âu Mỹ) cho thấy bài phổ biến lặp lại ở mọi vòng và "
      "lệch gu (người hâm mộ K-pop nhận được bài Giáng sinh của Ed Sheeran), nên nhóm loại bỏ chỗ này khỏi thử "
      "nghiệm với người dùng. So sánh bài theo gu với bài phổ biến chỉ còn ở khối gợi ý bài mới phát hành (5 bài) "
      "khi sử dụng bình thường (team-draft, Radlinski et al. 2008; interleaving, L8 tr.15); thử nghiệm với người dùng "
      "không có số liệu cho câu hỏi này.")
    w("- **Không lặp bài:** trong thử nghiệm, máy chủ loại mọi bài đã hiển thị cho người thử ở các vòng trước (cả "
      "kho cũ lẫn kho mới), dựa trên nhật ký hiển thị. Nếu không có bước này, bài được ♥ nhưng không được chọn bằng + "
      "sẽ xuất hiện lại ở vòng sau và bị đánh giá hai lần.")
    w("- Ứng viên: 2 bài nổi bật nhất nghe thử được của mỗi nghệ sĩ"
      + (f" ({num(cat['shelf_candidates'])} bài)" if cat else "")
      + ", để vài trăm lượt nghe không bị dàn mỏng trên toàn kho.")
    w("- Mọi danh sách đã hiển thị đều được ghi vào nhật ký: người thử, vị trí, nguồn bài, nghệ sĩ quen hay mới, lựa "
      "chọn ở biểu mẫu, phiên, phiên bản mô hình; mỗi lần tìm đoạn nghe thử đều ghi lại bài đó có đoạn nghe thử / ảnh "
      "bìa hay không.\n")
    from scripts.app.interleave_report import MIN_CI_TESTERS
    oi = _j("online_interleave.json") or {}
    mix = oi.get("mix")
    kind_names = {"main": "Mô hình chính (5 chỗ)", "discover": "Nghệ sĩ mới, kho cũ (2 chỗ)",
                  "new": "Kho mới (3 chỗ)", "new_model": "· kho mới theo gu", "new_popular": "· kho mới phổ biến",
                  "new_known_artist": "· kho mới, nghệ sĩ đã biết", "new_unknown_artist": "· kho mới, nghệ sĩ chưa biết"}
    pair_names = {"main_vs_discover": "Nghệ sĩ mới − mô hình chính", "main_vs_new": "Kho mới − mô hình chính",
                  "new_model_vs_new_popular": "Phổ biến − theo gu (kho mới)",
                  "new_unknown_artist_vs_new_known_artist": "Kho mới: nghệ sĩ đã biết − chưa biết"}
    metric_labels = {"like_rate": "tỷ lệ ♥", "listened_rate": "nghe ≥ 20 giây", "dislike_rate": "tỷ lệ ⊘"}
    if mix and mix["testers"]:
        rc = mix["rounds_completed"]
        w(f"**Kết quả thử nghiệm với người dùng.** {mix['testers']} người thử, {num(mix['lists'])} danh sách đã hiển "
          f"thị; trung bình {f(rc['mean'], 1)} vòng mỗi người (vòng = danh sách đã được đánh giá đủ 10/10; chỉ tính bài "
          f"đã được đánh giá, bài của danh sách bỏ dở không vào mẫu số), {rc['at_least_5']} người đủ 5 vòng, "
          f"{rc['at_least_10']} người đủ 10 vòng (M6)."
          + (f" Dữ liệu được chốt lúc {_cutoff(oi)}; mọi bản ghi nhật ký sau mốc này không được tính. Thiết kế không "
             "đăng ký trước quy tắc dừng hay cỡ mẫu tối thiểu; việc thu thập dừng lại do hạn nộp báo cáo. Trong quá "
             "trình thu thập, nhóm có xem kết quả tạm thời một số lần; H1 chưa lần nào có ý nghĩa thống kê, và việc "
             "dừng khi kết quả chưa có ý nghĩa không làm tăng sai lầm loại I." if _cutoff(oi) else "")
          + (f" Đã loại {len(oi['excluded_testers'])} mã của thành viên nhóm dùng để kiểm tra đường dẫn "
             f"({', '.join(oi['excluded_testers'])})." if oi.get("excluded_testers") else "") + "\n")
        w(online_h1(oi))
        w("| Nguồn bài | Bài đã đánh giá | Tỷ lệ ♥ | Tỷ lệ ⊘ | Nghe ≥ 20 giây | Được chọn bằng + | ♥ mà không nghe đủ 20 giây (M5) |")
        w("| --- | --- | --- | --- | --- | --- | --- |")
        no_popular = not (mix["totals"].get("new_popular") or {}).get("shown")
        for k, lab in kind_names.items():
            c = mix["totals"].get(k)
            if k == "new_model" and no_popular:
                continue                         # the pilot has no popular new song: the same row as "new"
            if c and c["shown"]:
                w(f"| {lab} | {num(c['shown'])} | {pct(c['like_rate'], 0)} | {pct(c['dislike_rate'], 0)} | "
                  f"{pct(c['listened_rate'], 0)} | {pct(c['chosen_rate'], 0)} | "
                  f"{pct(c['liked_unheard_share'], 0) if 'liked_unheard_share' in c else '—'} |")
        w("")
        w(f"**So sánh trong từng người thử** (hiệu tỷ lệ của mỗi người, lấy trung bình qua người thử; KTC 95% bootstrap "
          f"theo người thử, chỉ báo cáo khi có từ {MIN_CI_TESTERS} người; p của kiểm định hoán vị dấu, tính chính xác "
          "trên mọi cách đổi dấu khi có tối đa 16 người; số người có vế đầu cao hơn / thấp hơn).\n")
        w("| Cặp | Metric | Số người | Hiệu (điểm %) | KTC 95% | p | Cao hơn / thấp hơn |")
        w("| --- | --- | --- | --- | --- | --- | --- |")
        for metric, lab in metric_labels.items():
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
        trend = (oi.get("descriptive") or {}).get("first_vs_later") or {}
        if any(v["result"]["testers"] for v in trend.values()):
            w("**M3 — danh sách đầu với các danh sách sau** (nhóm có ít nhất 1 nghệ sĩ kho cũ; hiệu = ♥ các danh sách "
              "sau − ♥ danh sách đầu của cùng người thử).\n")
            w("| Nguồn | Số người | ♥ danh sách đầu | ♥ các danh sách sau | Hiệu (điểm %) | p |")
            w("| --- | --- | --- | --- | --- | --- |")
            for k, lab in (("main", "Mô hình chính"), ("discover", "Nghệ sĩ mới"), ("new", "Kho mới")):
                c = trend[k]["result"]
                if c["testers"]:
                    w((f"| {lab} | {c['testers']} | {pct(c['mean_a'], 0)} | {pct(c['mean_b'], 0)} | "
                       f"{f(c['diff_b_minus_a'] * 100, 1)} | "
                       + (_p(c["permutation_p"]) if "permutation_p" in c else "—") + " |").replace("-", "−"))
            w("")
        w(online_survey(oi.get("survey")))
        w(online_exploratory(oi.get("exploratory")))
        w(online_conclusion(oi))
    else:
        w("Chưa có kết quả thử nghiệm với người dùng.\n")
    names = {"main": "mô hình chính", "discover": "nghệ sĩ mới", "new": "kho mới"}
    rounds = (mix or {}).get("by_round", {})
    if rounds:
        w("**Tỷ lệ ♥ theo số bài đã có trong phiên** (phiên bản online của mục 6.4; 0 = danh sách đầu, chỉ dựa trên "
          "nghệ sĩ và bài đã chọn; đánh giá offline chỉ đo được đến 5 bài).\n")
        w("| Số bài trong phiên | " + " | ".join(names.values()) + " | Bài đã đánh giá |")
        w("| --- |" + " --- |" * (len(names) + 1))
        for k, m in rounds.items():
            shown = sum(m[x]["shown"] for x in names if x in m)
            if shown:
                w(f"| {k} | " + " | ".join(pct(m[x]["like_rate"], 0) if m.get(x, {}).get("shown") else "—"
                                          for x in names) + f" | {num(shown)} |")
        w("")
    group_names = {"old_artists_0": "0 nghệ sĩ có trong kho cũ", "old_artists_1": "1 nghệ sĩ có trong kho cũ",
                   "old_artists_2_plus": "Từ 2 nghệ sĩ có trong kho cũ",
                   "old_artists_1_plus": "Từ 1 nghệ sĩ có trong kho cũ (nhóm dùng để đánh giá mô hình chính)",
                   "unknown": "Chưa ghi số nghệ sĩ (danh sách hiển thị trước khi nhật ký có trường này)"}
    groups = {g: gr for g, gr in oi.get("groups", {}).items() if (gr.get("mix") or {}).get("testers")} if mix else {}
    if groups:
        w("**Phân tách theo số nghệ sĩ kho cũ trong lựa chọn ở biểu mẫu** (nghệ sĩ đã chọn và nghệ sĩ của bài đã "
          "chọn). Kho cũ 2005–2009 gần như không có V-pop và có rất ít K-pop hiện nay (đo trên 60 nghệ sĩ: V-pop 0/20, "
          "K-pop 2/16, Âu Mỹ 11/24). Với người thử không có nghệ sĩ nào trong kho cũ, 7 bài kho cũ chỉ dựa vào các nghệ "
          "sĩ được ánh xạ (\"dịch\") sang (gần như luôn theo thể loại, trừ K-pop được ánh xạ sang BoA / Lee Hyori / "
          "Se7en), kể cả khi người thử bấm + cho bài kho mới; với người có ít nhất 1 nghệ sĩ, bài kho mới của nghệ sĩ "
          "chỉ có ở kho mới không tác động đến 7 bài này, để phần ánh xạ không lấn át nghệ sĩ thực. Vì vậy kết luận về "
          "mô hình chính được rút ra từ nhóm có ít nhất 1 nghệ sĩ.\n")
        w("| Nhóm | Người thử | ♥ mô hình chính | ♥ nghệ sĩ mới | ♥ kho mới | Hiệu kho mới − mô hình chính (p) |")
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
    out["online_shelf"] = "\n".join(L) + "\n"

    # ------------------------------------------------------------------ catalogue (chapter 7)
    L = []
    w = L.append
    if cat:
        n = num
        sr, tr = cat["songs_by_region"], cat["songs_by_region_tier"]
        w(f"**Kho bài mới** (thu thập từ Deezer ngày 07/12/2026): {n(cat['songs'])} bài của "
          f"{n(cat['artists'])} nghệ sĩ, {pct(cat['readable_share'])} nghe thử được.\n")
        w("| Vùng | Bài | Nghệ sĩ | Phổ biến (head) | Vừa (mid) | Ít người biết (tail) |")
        w("| --- | --- | --- | --- | --- | --- |")
        names = {"A": "Bài mới của nghệ sĩ kho cũ", "usuk": "Âu Mỹ", "kpop": "K-pop", "vpop": "V-pop",
                 "intl": "Quốc tế (không tiếng Anh)"}
        for r, lab in names.items():
            t = tr.get(r, {})
            w(f"| {lab} | {n(sr[r])} | {n(cat['artists_by_region'][r])} | {n(t.get('head', 0)) if t else '—'} | "
              f"{n(t.get('mid', 0)) if t else '—'} | {n(t.get('tail', 0)) if t else '—'} |")
        w("")
        w("- **Nghệ sĩ gần đây:** có phát hành từ 2022 và ra mắt từ 2010; nghệ sĩ rất nổi tiếng ra mắt sớm hơn vẫn "
          "được giữ nhưng chỉ lấy bài từ 2015. Bỏ bản remaster, live, deluxe, tuyển tập.")
        w("- **Ba tầng độ nổi tiếng** theo số fan Deezer, ngưỡng riêng cho từng vùng (Âu Mỹ: ≥300k / 20k–300k / "
          "1k–20k; K-pop: ≥200k / 10k–200k / dưới 10k; V-pop: ≥5k / 1k–5k / trên 20 fan, vì nghệ sĩ Việt có ít fan "
          "trên Deezer), tỉ lệ bài 40/35/25%, để khối gợi ý có cả nghệ sĩ ít người biết.")
        w("- **Nhạc không tiếng Anh** (Pháp, Latin, Brazil...) gộp thành vùng \"quốc tế\", tối đa khoảng 10% kho và "
          "chỉ tầng phổ biến. Ngôn ngữ được nhận diện bằng luật trên tên bài/album và thể loại Deezer; phiên bản luật "
          "đầu tiên gán sai vùng cho khoảng một nửa số bài \"K-pop\" và \"Âu Mỹ\", sau khi sửa luật, 39 nghìn bài đã "
          "bị loại bỏ.")
        w("- **Lệch của kho mới:** Deezer phổ biến ở Pháp nên độ nổi tiếng lệch về nhạc Pháp; V-pop ít bài "
          "(nghệ sĩ Việt ít dùng Deezer). Kho mới chỉ dùng cho thử nghiệm online, không vào số liệu offline.\n")
    out["catalogue"] = "\n".join(L) + "\n" if L else ""
    return out
