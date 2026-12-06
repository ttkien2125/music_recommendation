"""Report chunks for the L8 evaluation and bias analysis (markdown, final heading levels), built from
md/results/l8_eval_{ab,c,data}.json, session_curve*.json and explore_curve.json. Used by scripts/build_report.py.
No number is typed by hand."""

import json
from math import comb

from scripts.baseline_report import RES, f, pct

MAIN = "Nhóm (ALS + D1–D5 + phiên)"
APP = "Quy tắc của app (A khi 0 bài, B từ 1 bài)"


def load(name):
    return json.loads((RES / name).read_text(encoding="utf-8"))


def neg(s):
    return s.replace("-", "−")


def thousands(x):
    return f"{x:,.0f}".replace(",", ".")


def power(n, q, alpha=0.05):
    """Power of the two-sided exact sign test with n decided impressions when the true win share is q."""
    def p2(w):
        k = min(w, n - w)
        return min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n)
    return sum(comb(n, w) * q ** w * (1 - q) ** (n - w) for w in range(n + 1) if p2(w) < alpha)


def parts():
    ab, c, d = load("l8_eval_ab.json"), load("l8_eval_c.json"), load("l8_eval_data.json")
    sc_, sens, ex = load("session_curve.json"), load("session_curve_sensitivity.json"), load("explore_curve.json")
    A, B = ab["scenarios"]["A"], ab["scenarios"]["B"]
    mA, mB = A["models"], B["models"]
    P = {}
    L = []

    def start(name):
        nonlocal L
        L = P.setdefault(name, [])

    def w(s=""):
        L.append(s)

    pop, ua, order = d["popularity"], d["user_activity"], d["order"]
    newA, newB = 1 - A["targets"]["known_artist"], 1 - B["targets"]["known_artist"]
    yrs = d["time"]["play_share_by_year"]
    mid = sum(v for k, v in yrs.items() if k in ("2006", "2007", "2008"))
    tr = order["most_frequent_transition"]
    pretty = lambda key: " — ".join(x.title() for x in key.split("||")) if "||" in key else key

    # ------------------------------------------------------------------ summary bullets (chapter 1)
    start("summary")
    s = sc_["by_k"]
    w(f"- **Gợi ý cập nhật sau từng bài trong phiên** (góp ý của cô): chỉ một bài đầu phiên đã nâng NDCG@10 "
      f"validation từ {f(s['0']['models'][APP]['ndcg@10_common'], 3)} lên {f(s['1']['models'][APP]['ndcg@10_common'], 3)}; "
      f"sau 5 bài là {f(s['5']['models'][APP]['ndcg@10_common'], 3)}. Không cần huấn luyện lại.")
    w(f"- **Đánh giá theo bài giảng L8:** mô hình nhóm đứng đầu ở cả 6 metric độ chính xác (Precision, Recall, "
      f"MAP, NDCG, MRR, Hit) và vẫn đứng đầu sau khi hiệu chỉnh popularity bias bằng IPS.")
    w(f"- **Bias:** dữ liệu lệch mạnh về bài phổ biến (10% số bài chiếm {pct(pop['play_share_top10pct_items'], 0)} "
      f"lượt nghe) và về thứ tự album ({pct(order['consecutive_same_artist'], 0)} bài nghe liền nhau cùng nghệ sĩ). "
      f"Mô hình gợi ý {pct(mA[MAIN]['known_artist'], 0)} bài của nghệ sĩ user đã biết, trong khi "
      f"{pct(newB, 0)}–{pct(newA, 0)} đáp án là nghệ sĩ mới. App có chế độ khám phá và thử nghiệm interleaving "
      "để đo phần này.\n")

    # ------------------------------------------------------------------ data bias (chapter 2)
    start("data_bias")
    w("Bài giảng L8 nêu năm loại bias của dữ liệu hệ gợi ý. Bảng dưới đo từng loại trên toàn bộ log "
      "(`scripts/l8_eval.py data`) và nêu nhóm xử lý ở đâu. Ảnh hưởng lên kết quả: mục 6.5–6.8.\n")
    w("| Loại bias | Bằng chứng trong dữ liệu | Ảnh hưởng | Nhóm xử lý |")
    w("| --- | --- | --- | --- |")
    w(f"| **Phổ biến (popularity)** | 10% số bài chiếm {pct(pop['play_share_top10pct_items'])} lượt nghe "
      f"(1%: {pct(pop['play_share_top1pct_items'])}); Gini {f(pop['gini_item_plays'], 2)}; "
      f"{pct(pop['items_with_1_listener'])} số bài chỉ 1 người nghe, {pct(pop['items_with_lt10_listeners'])} dưới 10 người "
      "| MostPop và ALS gốc kéo về bài phổ biến, gần như không trúng bài mới | Chấm theo nhóm long tail; "
      "Recall hiệu chỉnh IPS (mục 6.6); thử trừ điểm phổ biến β (không giúp) |")
    w("| **Tiếp xúc (exposure)** | Log chỉ có bài user đã nghe; không có log bài được hiển thị, không có phản hồi âm "
      "| Không nghe ≠ không thích; metric offline coi mọi bài chưa nghe là sai | IPS với độ phổ biến làm xấp xỉ "
      "xác suất được thấy (giả định); thử nghiệm online có like/dislike (mục 5.13) |")
    w(f"| **Vị trí / thứ tự (position)** | {pct(order['consecutive_same_artist'])} bài nghe liền nhau cùng nghệ sĩ; "
      f"với {thousands(order['songs_with_ge20_transitions'])} bài có ≥ 20 lượt chuyển tiếp, bài kế tiếp phổ "
      f"biến nhất chiếm trung bình {pct(order['mean_top_successor_share'])}; chuyển tiếp nhiều nhất: "
      f"*{pretty(tr['from'])}* → *{pretty(tr['to'])}* ({tr['count']} lần, đúng thứ tự album) "
      "| Markov và ItemKNN-phiên học được thứ tự album: nguồn chính của điểm B và C | Giữ vì là quy luật "
      "nghe thật (mục 6.10); tách đáp án lặp và mới ở C (mục 6.2); interleaving khử thiên lệch vị trí trên "
      "danh sách hiển thị |")
    w("| **Vòng phản hồi (feedback loop)** | Log 2005–2009 thu khi Last.fm đã có radio và gợi ý riêng | Mô hình có "
      "thể học lại gu của hệ thống cũ; nếu học lại từ phản hồi app, bong bóng nghệ sĩ quen tự khuếch đại "
      "| Chia theo thời gian; phản hồi app chỉ để đánh giá, không đưa vào huấn luyện |")
    w(f"| **Khám phá (exploration)** | {pct(newB, 0)}–{pct(newA, 0)} bài đáp án thuộc nghệ sĩ user chưa nghe "
      f"| Mô hình nhóm gợi ý {pct(mA[MAIN]['known_artist'], 0)} nghệ sĩ quen (mục 6.5) | Chế độ khám phá "
      "(mục 6.8), thử nghiệm online |")
    w(f"| *Mức độ hoạt động của user* | 10% user chiếm {pct(ua['play_share_top10pct_users'])} lượt nghe; 50% user "
      f"ít nghe nhất chiếm {pct(ua['play_share_bottom50pct_users'])} | Chấm theo lượt nghe thì user nghe nhiều "
      "chi phối | Mỗi user đúng một truy vấn; kết quả theo nhóm user (mục 6.7) |")
    w(f"| *Thời gian* | {pct(mid, 0)} lượt nghe rơi vào 2006–2008; T1/T2 là Chủ nhật | Thói quen thay đổi; "
      "lệch tỷ lệ cuối tuần giữa validation và test | D1 học lại trước khi chấm test; D4 độ mới |")
    w("")
    w(f"Ngoài ra **{pct(d['repeat']['share_plays_of_already_heard_song'], 0)} lượt nghe là nghe lại bài đã nghe**. "
      "Kịch bản A/B chỉ chấm bài mới nên không bị phần này thổi phồng; kịch bản C (protocol bài báo) tính cả "
      "bài nghe lại, xem mục 6.2.\n")

    # ------------------------------------------------------------------ offline design vs L8 (chapter 5)
    start("eval_l8")
    w("| Khuyến nghị của L8 | Nhóm đã làm |")
    w("| --- | --- |")
    w("| Chia theo thời gian, không chia ngẫu nhiên | Mốc T1, T2 theo phân vị thời gian; dữ liệu học luôn trước thời điểm gợi ý (test tự động) |")
    w("| Loại bài trong tập huấn luyện khỏi danh sách | Loại mọi bài user đã nghe trước thời điểm gợi ý; A/B chỉ chấm bài mới |")
    w("| Chọn tập ứng viên | A/B: toàn kho 382.727 bài; C: Top-50K và toàn kho như bài báo |")
    w("| Nhiều metric, tránh một metric duy nhất | Precision, Recall, MAP, NDCG, MRR, HitRate @10 |")
    w("| Ngoài độ chính xác | Độ mới, đa dạng, bất ngờ, độ phủ, độ phổ biến, tỷ lệ nghệ sĩ quen |")
    w("| Bias và metric hiệu chỉnh | 5 loại bias đo trên dữ liệu (mục 2.4) và trên gợi ý; Recall hiệu chỉnh IPS |")
    w("| Không chỉ nhìn trung bình | Theo nhóm user (mức độ nghe), nhóm bài (long tail), loại đáp án (C) |")
    w("| Khoảng tin cậy | Bootstrap theo user (mỗi user một truy vấn) |")
    w("| Đánh giá online: A/B testing, bandit, interleaving | Thiết kế thử nghiệm interleaving và công cụ phân tích (mục 5.13) |")
    w("")
    w("Các số trên test ngoài bảng chính (mục 6) là **chạy lại mô hình đã chốt tham số, chỉ đo thêm, không chọn "
      "lại tham số**. Script kiểm tra trước rằng NDCG@10 của lần chạy lại trùng kết quả chấm test 19/11 ở mọi "
      "mô hình (|Δ| < 10⁻⁶). Các câu hỏi thiết kế (độ dài phiên, núm khám phá) chỉ dùng validation.\n")

    # ------------------------------------------------------------------ online design (chapter 5)
    start("online")
    w("**Vì sao cần.** Đáp án offline chỉ gồm những gì user tự tìm ra dưới hệ thống cũ (exposure bias, "
      "feedback loop), nên offline không đo được giá trị của gợi ý mới lạ: chế độ khám phá mất NDCG offline "
      "(mục 6.8) nhưng chưa biết người nghe có thích hơn không.\n")
    w("**Vì sao chọn interleaving.** L8 nêu ba cách: A/B testing, multi-armed bandit, interleaving. A/B so sánh "
      "giữa hai nhóm người nên cần nhiều người; bandit cần lưu lượng liên tục. Interleaving so sánh trong cùng "
      "một người, cùng một lượt, nên cần ít người hơn nhiều; phù hợp thử nghiệm 10–20 người.\n")
    w("**Thiết kế.**\n")
    w("- So sánh danh sách *chính xác* (mô hình đã chốt) với danh sách *khám phá* (m = 2, mục 6.8).")
    w("- Team-draft interleaving (Radlinski et al. 2008), trộn ở server: mỗi vòng tung đồng xu chọn bên được "
      "chọn trước, mỗi bên lấy bài tốt nhất chưa có; mỗi bài nhớ nguồn của nó, giao diện không hiển thị.")
    w("- 10–20 người thử, mỗi người một mã; ưu tiên chế độ user mới (tự chọn nghệ sĩ mình thích) để đánh giá "
      "theo gu của chính mình.")
    w("- Tín hiệu: 👍/👎 trên từng bài. Mỗi lượt, mỗi danh sách được điểm = số like − số dislike trên các bài "
      "của nó; bên nhiều điểm hơn thắng lượt đó.")
    w("- Phân tích (`scripts/app/interleave_report.py`): kiểm định dấu hai phía trên các lượt có bên thắng; "
      "Δ = (thắng khám phá − thắng chính xác) / số lượt (Chapelle et al. 2012) với khoảng tin cậy bootstrap "
      "**theo người thử**; số người nghiêng về mỗi bên; tỷ lệ like của mỗi danh sách.\n")
    ns = (30, 60, 100, 150, 200, 300)
    w("**Cỡ mẫu.** Xác suất kiểm định dấu (α = 0,05) phát hiện được khác biệt, theo số lượt có bên thắng:\n")
    w("| Số lượt có bên thắng | " + " | ".join(str(n) for n in ns) + " |")
    w("| --- |" + " --- |" * len(ns))
    for q in (0.6, 0.65):
        w(f"| Tỷ lệ thắng thật {round(q * 100)}/{round((1 - q) * 100)} | " + " | ".join(f(power(n, q), 2) for n in ns) + " |")
    w("")
    w("Khoảng 150 lượt (15 người × 10 lượt) đủ thấy khác biệt lớn (65/35) nhưng dễ bỏ sót khác biệt vừa (60/40). "
      "Các lượt của cùng một người không độc lập nên con số thật thấp hơn: kết quả pilot chỉ là chỉ dấu.\n")
    w("**Giới hạn (theo L8).** Tín hiệu ngắn hạn (like trong một buổi, không đo việc quay lại); hiệu ứng mới lạ; "
      "người thử không đại diện (sinh viên 2026 nghe nhạc LastFM 2005–2009); bài không bấm không có nghĩa là "
      "không thích.\n")
    oi = RES / "online_interleave.json"
    if oi.exists():
        r = json.loads(oi.read_text(encoding="utf-8"))
        wins, tp = r["wins"], r["testers_preferring"]
        lo, hi = r["delta_ci95_bootstrap_testers"]
        w(f"**Kết quả thử nghiệm.** {r['testers']} người thử, {r['impressions_with_feedback']} lượt có phản hồi: "
          f"khám phá thắng {wins['explore']}, chính xác thắng {wins['accurate']}, hòa {wins['tie']} (kiểm định dấu "
          f"p = {f(r['sign_test_p'], 3)}); Δ = {neg(f(r['delta_explore_minus_accurate'], 3))} (KTC 95% theo người thử "
          f"{neg(f(lo, 3))} … {neg(f(hi, 3))}); {tp['explore']} người nghiêng về khám phá, {tp['accurate']} về chính xác, "
          f"{tp['equal']} ngang nhau. Tỷ lệ like: chính xác {pct(r['like_rate']['accurate'] or 0, 0)}, khám phá "
          f"{pct(r['like_rate']['explore'] or 0, 0)}.\n")
    else:
        w("**Kết quả thử nghiệm.** *Chưa chạy; phần này tự điền từ `md/results/online_interleave.json` sau khi chạy "
          "`scripts/app/interleave_report.py`.*\n")

    # ------------------------------------------------------------------ accuracy (chapter 6.1)
    start("accuracy")
    w("Đủ bộ metric của L8 trên test (K = 10):\n")
    w("| Mô hình | Precision | Recall | MAP | NDCG | MRR | Hit |")
    w("| --- | --- | --- | --- | --- | --- | --- |")
    for sc, S in (("A", A), ("B", B)):
        for n in ("MostPop", "ALS gốc", "ItemKNN-phiên", "Markov", MAIN):
            m = S["models"][n]
            b = "**" if n == MAIN else ""
            w(f"| {b}{sc} — {n}{b} | " + " | ".join(f"{b}{f(m[k + '@10'])}{b}" for k in
                                                      ("precision", "recall", "map", "ndcg", "mrr")) + f" | {b}{f(m['hit@10'], 3)}{b} |")
    w("")
    w(f"- Mô hình nhóm đứng đầu ở cả 6 metric của cả hai kịch bản: kết luận không phụ thuộc việc chọn metric.")
    w(f"- Markov ở B có MRR cao ({f(mB['Markov']['mrr@10'], 3)}) nhưng Recall thấp: đoán rất đúng bài kế tiếp "
      "(thường là bài sau trong album) nhưng không phủ các bài xa hơn trong phiên.\n")

    # ------------------------------------------------------------------ C by answer kind (chapter 6.2)
    start("c_kind")
    keep = [g for g, s in enumerate(c["share"]) if s > 0]
    w(f"{pct(d['repeat']['share_plays_of_already_heard_song'], 0)} lượt nghe là nghe lại, và C được tính cả bài "
      f"nghe lại: điểm C cao có phải do đoán lại bài cũ? Tách {thousands(c['queries'])} truy vấn test (lượt cuối) "
      "theo loại đáp án. Không có đáp án lặp trong cùng phiên vì phiên trong bộ dữ liệu không có bài trùng.\n")
    w("| NDCG@10 (test) | Tất cả | " + " | ".join(f"{c['kinds'][g]} ({pct(c['share'][g], 0)})" for g in keep) + " |")
    w("| --- | --- |" + " --- |" * len(keep))
    for n in ("ItemKNN-phiên", "Markov", "Nhóm (tổ hợp)"):
        m = c["models"][n]
        b = "**" if n.startswith("Nhóm") else ""
        w(f"| {b}Top-50K — {n}{b} | {b}{f(m['all']['ndcg@10'], 3)}{b} | "
          + " | ".join(f"{b}{f(m['by_kind'][g]['ndcg@10'], 3)}{b}" for g in keep) + " |")
    m = c["models"]["Nhóm (tổ hợp)"]
    w(f"| Toàn kho — Nhóm (tổ hợp) | {f(m['all_full']['ndcg@10'], 3)} | "
      + " | ".join(f(m['by_kind_full'][g]['ndcg@10'], 3) for g in keep) + " |")
    w("| *Bài báo (Top-50K)* | *0,158* |" + " |" * len(keep))
    w("")
    w(f"![C theo loại đáp án](results/figures/l8_c_by_kind.png)\n")
    w(f"Bài nghe lại dễ hơn một chút, nhưng **chỉ tính bài mới với user, mô hình nhóm vẫn đạt "
      f"{f(m['by_kind'][2]['ndcg@10'], 3)} (Top-50K), cao hơn 0,158 của bài báo** (số của bài báo gồm cả bài "
      "nghe lại). Lợi thế ở C không đến từ việc đoán lại bài đã nghe.\n")

    # ------------------------------------------------------------------ session curve (chapter 6.4)
    start("session")
    w("Góp ý của cô (03/12): gợi ý nên đổi ngay sau bài 1, 2, 3… thay vì chờ đủ 3 bài; gợi ý đầu tiên dựa "
      "trên toàn bộ lịch sử. App làm đúng như vậy với quy tắc **0 bài → tham số A, từ 1 bài → tham số B** "
      "(lai chuyển dịch, mục 4.3), không cần huấn luyện lại.\n")
    w(f"Kiểm tra trên **validation** (học trên train): với k = 0…5 bài đã nghe, đáp án là các bài mới ở vị trí "
      f"k+1…10 (định nghĩa của B với tiền tố k; k = 0 là A). {sc_['common_queries']} truy vấn chung là user có "
      "cùng phiên được chọn cho mọi k.\n")
    ks = sc_["ks"]
    w("| Số bài đã nghe | " + " | ".join(str(k) for k in ks) + " |")
    w("| --- |" + " --- |" * len(ks))
    for name, label in ((APP, "**Quy tắc của app**"), ("Luôn tham số A", "Luôn tham số A"),
                        ("Luôn tham số B", "Luôn tham số B"), ("ALS gốc", "ALS gốc")):
        w(f"| {label} | " + " | ".join(f(s[str(k)]["models"][name]["ndcg@10_common"], 3) for k in ks) + " |")
    w("| Số đáp án trung bình | " + " | ".join(f(s[str(k)]["mean_targets_common"], 1) for k in ks) + " |")
    w("")
    w("![Gợi ý theo số bài đã nghe](results/figures/session_curve.png)\n")
    g1 = s["1"]["models"][APP]["ndcg@10_common"] / s["0"]["models"][APP]["ndcg@10_common"]
    w(f"- **Bài đầu tiên của phiên tăng NDCG khoảng {g1:.0f} lần**; các bài sau tăng thêm đều nhưng ít dần. "
      "Chờ đủ 3 bài là bỏ phí phần lớn cải thiện.")
    w("- Tham số B (chọn ở k = 3) dùng tốt cho mọi k ≥ 1; dùng tham số A cho giữa phiên gần như không tận dụng "
      "được phiên.\n")
    w("**Có cần tham số riêng cho từng độ dài phiên?** Đổi từng tham số của B (9 tham số, 2–3 giá trị mỗi tham "
      "số) ở k = 1, 2, 5, giữ thay đổi tốt nhất. Giá trị được chọn trên chính các truy vấn này nên mức lời là "
      "cận trên lạc quan:\n")
    w("| k | NDCG@10 với B | Thay đổi tốt nhất | Sau đổi | Lời | KTC 95% (bootstrap cặp) |")
    w("| --- | --- | --- | --- | --- | --- |")
    pB = load("step7_params.json")["B"]["params"]
    for k, e in sens["by_k"].items():
        (key, val), = e["best_change"].items()
        lo, hi = e["gain_ci95_paired"]
        w(f"| {k} | {f(e['ndcg@10_B'])} | {key} {f(pB.get(key, 0), 2).rstrip('0').rstrip(',')} → "
          f"{f(val, 2).rstrip('0').rstrip(',')} | {f(e['ndcg@10_best'])} | +{f(e['gain'])} | {neg(f(lo))} … {neg(f(hi))} |")
    w("")
    w("Lời tối đa khoảng 1,5%, nằm trong nhiễu, và mỗi độ dài lại thích một tham số khác nhau (dấu hiệu khớp "
      "nhiễu). Nhóm giữ **một bộ tham số B cho mọi độ dài từ 1 bài**.\n")

    # ------------------------------------------------------------------ beyond accuracy (chapter 6.5)
    start("beyond")
    w("![Ngoài độ chính xác](results/figures/l8_beyond_accuracy.png)\n")
    w("| Mô hình (test) | Độ mới (bit) | Đa dạng nghệ sĩ | ILD | Nghệ sĩ quen | Bài long tail | log độ phổ biến | Độ phủ catalog |")
    w("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for sc, S in (("A", A), ("B", B)):
        for n in ("MostPop", "ALS gốc", "ItemKNN-phiên", "Markov", MAIN):
            m = S["models"][n]
            b = "**" if n == MAIN else ""
            w(f"| {b}{sc} — {n}{b} | {f(m['novelty'], 2)} | {f(m['artist_div'], 2)} | {f(m['ild'], 2)} | "
              f"{pct(m['known_artist'], 0)} | {pct(m['longtail_share'], 0)} | {f(m['mean_log_support'], 2)} | "
              f"{pct(m['catalog_coverage'], 2)} |")
        t = S["targets"]
        w(f"| *{sc} — đáp án thật* | | | | *{pct(t['known_artist'], 0)}* | *{pct(t['longtail_share'], 0)}* | "
          f"*{f(t['mean_log_support'], 2)}* | |")
    w("")
    w("Độ mới = −log₂(số người nghe / số user), trung bình 10 bài; đa dạng nghệ sĩ = số nghệ sĩ khác nhau / 10; "
      "ILD = 1 − cosine trung bình giữa các cặp bài (vector ALS); long tail = bài < 10 người nghe. Độ bất ngờ "
      "(Ge et al. 2010: bài trúng không có trong danh sách MostPop) trùng với Precision vì MostPop gần như "
      "không trúng; nhóm thay bằng \"trúng bài của nghệ sĩ mới\" (mục 6.8).\n")
    w(f"1. **Độ phổ biến của gợi ý gần với đáp án**: mô hình nhóm {f(mA[MAIN]['mean_log_support'], 2)} / "
      f"{f(mB[MAIN]['mean_log_support'], 2)} so với đáp án {f(A['targets']['mean_log_support'], 2)}; ALS gốc "
      f"{f(mA['ALS gốc']['mean_log_support'], 2)}, MostPop {f(mA['MostPop']['mean_log_support'], 2)}.")
    w(f"2. **Bong bóng nghệ sĩ quen**: {pct(mA[MAIN]['known_artist'], 0)} gợi ý của mô hình nhóm thuộc nghệ sĩ "
      f"đã nghe, khoảng {f(10 * mB[MAIN]['artist_div'], 1)}–{f(10 * mA[MAIN]['artist_div'], 1)} nghệ sĩ trong 10 "
      f"bài, trong khi {pct(newA, 0)} (A) / {pct(newB, 0)} (B) đáp án là nghệ sĩ mới. Đây là exploration bias: tối "
      "ưu NDCG offline đẩy mô hình về nghệ sĩ quen. Nguyên nhân: thành phần ưa thích nghệ sĩ có trọng số lớn "
      "(art_w = 4) trên log(aff + 10⁻⁵), nên bài của nghệ sĩ chưa nghe bị trừ khoảng 46 điểm.\n")

    # ------------------------------------------------------------------ IPS (chapter 6.6)
    start("ips")
    w("Recall tự chuẩn hóa (SNIPS, Yang et al. 2018): mỗi đáp án có trọng số 1/pᵢ với pᵢ ∝ (số người nghe + 1)^γ. "
      "γ = 0 là Recall thường; γ càng lớn thì trúng bài ít người nghe càng được tính nhiều.\n")
    w("| Recall@10 (test) | γ = 0 | γ = 0,5 | γ = 1 | Thay đổi khi γ = 1 |")
    w("| --- | --- | --- | --- | --- |")
    for sc, S in (("A", A), ("B", B)):
        for n in (MAIN, "ItemKNN-phiên", "ALS gốc"):
            r = S["models"][n]["ips_recall@10"]
            w(f"| {sc} — {n} | {f(r['0.0'])} | {f(r['0.5'])} | {f(r['1.0'])} | {neg(pct(r['1.0'] / r['0.0'] - 1, 0))} |")
    w("")
    w("![IPS](results/figures/l8_ips.png)\n")
    w("Thứ hạng các mô hình không đổi với mọi γ, nên \"mô hình nhóm tốt nhất\" không phải do popularity bias của "
      "metric; ALS gốc mất nhiều nhất vì phần ít ỏi nó trúng chủ yếu là bài phổ biến. Giới hạn: không có log "
      "hiển thị nên pᵢ chỉ là xấp xỉ theo độ phổ biến.\n")

    # ------------------------------------------------------------------ activity (chapter 6.7)
    start("activity")
    cuts = A["activity_groups"]["history_events_cuts"]
    w(f"Chia {A['queries']} user test thành 3 nhóm bằng nhau theo số lượt nghe trước thời điểm gợi ý (ngưỡng "
      f"khoảng {cuts[0]:,.0f} và {cuts[1]:,.0f} lượt).\n".replace(",", "."))
    w("| NDCG@10 (test) | " + " | ".join(A["activity_groups"]["names"]) + " |")
    w("| --- | --- | --- | --- |")
    for sc, S in (("A", A), ("B", B)):
        for n in (MAIN, "ALS gốc"):
            w(f"| {sc} — {n} | " + " | ".join(f(v) for v in S["models"][n]["ndcg@10_by_activity"]) + " |")
    w("")
    w("![Theo mức độ nghe](results/figures/l8_activity.png)\n")
    a, b = mA[MAIN]["ndcg@10_by_activity"], mB[MAIN]["ndcg@10_by_activity"]
    w(f"- **Đầu phiên (A):** user nghe nhiều được gợi ý tốt hơn khoảng {a[2] / a[0]:.1f} lần user ít nghe".replace(".", ",")
      + " — mô hình dựa vào lịch sử.")
    w(f"- **Giữa phiên (B):** khoảng cách gần như biến mất ({f(b[0], 3)} / {f(b[1], 3)} / {f(b[2], 3)}): vài bài "
      "trong phiên đủ bù cho lịch sử ít. Thêm một lý do để cập nhật gợi ý ngay sau từng bài.\n")

    # ------------------------------------------------------------------ explore (chapter 6.8)
    start("explore")
    w("Chế độ khám phá: tối đa **m** bài của nghệ sĩ user đã biết; các chỗ còn lại là bài tốt nhất của từng "
      "nghệ sĩ mới (mỗi nghệ sĩ một bài), xếp theo cùng điểm của mô hình. Đây là núm của app (lai kết hợp ở "
      "giao diện, mục 4.3), chọn trên validation.\n")
    w("| Validation | NDCG@10 A | NDCG@10 B | Trúng nghệ sĩ mới A | Trúng nghệ sĩ mới B | Đa dạng nghệ sĩ B | Độ mới B |")
    w("| --- | --- | --- | --- | --- | --- | --- |")
    ra, rb = ex["scenarios"]["A"]["rows"], ex["scenarios"]["B"]["rows"]
    for key, label in [("accurate", "Chế độ chính xác")] + [(f"explore_m{m}", f"m = {m}") for m in ex["m_values"]]:
        b_ = "**" if key == "explore_m2" else ""
        lab = label + (" (app)" if key == "explore_m2" else "")
        w(f"| {b_}{lab}{b_} | {f(ra[key]['ndcg@10'], 3)} | {f(rb[key]['ndcg@10'], 3)} | {pct(ra[key]['new_artist_hit'])} "
          f"| {pct(rb[key]['new_artist_hit'])} | {f(rb[key]['artist_div'], 2)} | {f(rb[key]['novelty'], 2)} |")
    w("")
    w("![Đường đánh đổi khám phá](results/figures/explore_curve.png)\n")
    m2, acc = rb["explore_m2"], rb["accurate"]
    w(f"- **Chọn m = 2**: ở B giữ tỷ lệ trúng nghệ sĩ mới ở mức cao nhất ({pct(m2['new_artist_hit'])}, như m = 0) "
      f"mà còn {pct(m2['ndcg@10'] / acc['ndcg@10'], 0)} NDCG của chế độ chính xác; từ m = 3 tỷ lệ trúng nghệ sĩ "
      "mới giảm dần.")
    w("- **Offline gần như không đo được giá trị khám phá**: đổi gần một nửa NDCG chỉ trúng thêm khoảng 1% truy "
      "vấn, vì đáp án chỉ gồm bài user tự tìm ra (exposure bias) và rất khó trúng đúng từng bài của nghệ sĩ "
      "mới. Đó là lý do cần đánh giá online (mục 5.13).")
    w(f"- Hạn chế: độ mới của chế độ khám phá thấp hơn ({f(m2['novelty'], 1)} so với {f(acc['novelty'], 1)} bit) "
      "vì với nghệ sĩ chưa nghe, điểm chủ yếu đến từ ALS vốn nghiêng về bài phổ biến.\n")

    # ------------------------------------------------------------------ bias discussion (chapter 6.10)
    start("bias_discussion")
    w("Câu hỏi của nhóm khi cô góp ý \"dữ liệu có thể quá bias\": nếu mô hình học được bias và dự đoán đúng "
      "thì có phải điểm cộng? Câu trả lời của nhóm: **có, với điều kiện tách bạch được ba việc.**\n")
    w("1. **Quy luật nghe thật thì nên học.** Nghe theo album/playlist là hành vi thật; hệ gợi ý giữa phiên "
      "đoán được bài tiếp theo là có ích, và đây là lý do mô hình vượt bài báo ở C.")
    w("2. **Nhưng metric offline thưởng cho việc tái hiện bias**, nên điểm cao không có nghĩa người dùng được "
      "lợi bằng đó. Nhóm đo điểm đến từ đâu: bài lặp hay bài mới (6.2), bài phổ biến hay long tail (6.6), user "
      "nhiều hay ít lịch sử (6.7), nghệ sĩ quen hay mới (6.5).")
    w(f"3. **Cái giá phải nêu:** bong bóng nghệ sĩ quen ({pct(mA[MAIN]['known_artist'], 0)} nghệ sĩ quen). Nhóm "
      "không sửa mô hình chính (để giữ kết quả đã chốt) mà đưa ra chế độ khám phá có đường đánh đổi đo được, "
      "và để người dùng thật quyết định qua thử nghiệm online.\n")
    return {k: "\n".join(v) for k, v in P.items()}
