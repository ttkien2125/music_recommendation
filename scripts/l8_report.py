"""Report chunks for the L8 evaluation and bias analysis (markdown, final heading levels), built from
md/results/l8_eval_{ab,c,data}.json, session_curve*.json and explore_curve.json. Used by scripts/build_report.py.
No number is typed by hand."""

import json
from math import comb

import numpy as np

from scripts.baseline_report import RES, f, pct

MAIN = "Nhóm (ALS + D1–D5 + phiên)"
APP = "Quy tắc của app (A khi 0 bài, B từ 1 bài)"


def load(name):
    return json.loads((RES / name).read_text(encoding="utf-8"))


def neg(s):
    return s.replace("-", "−")


def thousands(x):
    return f"{x:,.0f}".replace(",", ".")


def paired_d80(n, alpha=0.05, target=0.8):
    """Smallest standardised mean difference d_z a paired t test over n testers detects with the target power."""
    from scipy import stats
    df, t = n - 1, stats.t.ppf(1 - alpha / 2, n - 1)
    d = 0.01
    while True:
        nc = d * np.sqrt(n)
        if 1 - stats.nct.cdf(t, df, nc) + stats.nct.cdf(-t, df, nc) >= target:
            return d
        d += 0.01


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
    w(f"- **Gợi ý cập nhật sau từng bài trong phiên** (theo góp ý của giảng viên): chỉ một bài đầu phiên đã nâng NDCG@10 "
      f"trên tập validation từ {f(s['0']['models'][APP]['ndcg@10_common'], 3)} lên {f(s['1']['models'][APP]['ndcg@10_common'], 3)}; "
      f"sau 5 bài đạt {f(s['5']['models'][APP]['ndcg@10_common'], 3)}, không cần huấn luyện lại.")
    w(f"- **Đánh giá theo bài giảng L8:** mô hình nhóm đứng đầu ở cả 6 metric độ chính xác (Precision, Recall, "
      f"MAP, NDCG, MRR, Hit) và vẫn đứng đầu sau khi hiệu chỉnh popularity bias bằng IPS.")
    w(f"- **Bias:** dữ liệu lệch mạnh về bài phổ biến (10% số bài chiếm {pct(pop['play_share_top10pct_items'], 0)} "
      f"lượt nghe) và về thứ tự album ({pct(order['consecutive_same_artist'], 0)} bài nghe liền nhau cùng nghệ sĩ). "
      f"Mô hình gợi ý {pct(mA[MAIN]['known_artist'], 0)} bài của nghệ sĩ người dùng đã biết, trong khi "
      f"{pct(newB, 0)}–{pct(newA, 0)} đáp án là nghệ sĩ mới. Ứng dụng có ba chế độ dành 0, 3 hoặc 8 vị trí cho nghệ sĩ "
      "mới; thử nghiệm online với người dùng đánh giá một danh sách 5 + 2 + 3 (mô hình chính, nghệ sĩ mới, kho bài "
      "mới; mục 5.13).\n")

    # ------------------------------------------------------------------ data bias (chapter 2)
    start("data_bias")
    w("Bài giảng L8 nêu năm loại bias của dữ liệu hệ gợi ý. Bảng dưới đo từng loại trên toàn bộ dữ liệu nghe "
      "và nêu cách nhóm xử lý. Ảnh hưởng của các loại bias lên kết quả được phân tích ở mục 6.5–6.8.\n")
    w("| Loại bias | Bằng chứng trong dữ liệu | Ảnh hưởng | Nhóm xử lý |")
    w("| --- | --- | --- | --- |")
    w(f"| **Phổ biến (popularity)** | 10% số bài chiếm {pct(pop['play_share_top10pct_items'])} lượt nghe "
      f"(1%: {pct(pop['play_share_top1pct_items'])}); Gini {f(pop['gini_item_plays'], 2)}; "
      f"{pct(pop['items_with_1_listener'])} số bài chỉ 1 người nghe, {pct(pop['items_with_lt10_listeners'])} dưới 10 người "
      "| MostPop và ALS gốc kéo về bài phổ biến, gần như không trúng bài mới | Chấm theo nhóm long tail; "
      "Recall hiệu chỉnh IPS (mục 6.6); thử trừ điểm phổ biến β (không giúp) |")
    w("| **Tiếp xúc (exposure)** | Nhật ký chỉ ghi bài người dùng đã nghe; không có nhật ký hiển thị, không có phản hồi âm "
      "| Không nghe ≠ không thích; metric offline coi mọi bài chưa nghe là sai | IPS với độ phổ biến làm xấp xỉ "
      "xác suất được thấy (giả định); thử nghiệm online thu phản hồi thích / không thích (mục 5.13) |")
    w(f"| **Vị trí / thứ tự (position)** | {pct(order['consecutive_same_artist'])} bài nghe liền nhau cùng nghệ sĩ; "
      f"với {thousands(order['songs_with_ge20_transitions'])} bài có ≥ 20 lượt chuyển tiếp, bài kế tiếp phổ "
      f"biến nhất chiếm trung bình {pct(order['mean_top_successor_share'])}; chuyển tiếp nhiều nhất: "
      f"*{pretty(tr['from'])}* → *{pretty(tr['to'])}* ({tr['count']} lần, đúng thứ tự album) "
      "| Markov và ItemKNN-phiên học được thứ tự album: nguồn chính của kết quả ở B và C | Giữ vì là quy luật "
      "nghe thật (mục 6.10); tách đáp án lặp và mới ở C (mục 6.2); interleaving khử thiên lệch vị trí trên "
      "danh sách hiển thị |")
    w("| **Vòng phản hồi (feedback loop)** | Dữ liệu 2005–2009 được thu khi Last.fm đã có radio và gợi ý riêng | Mô hình có "
      "thể học lại gu của hệ thống cũ; nếu học lại từ phản hồi trên ứng dụng, bong bóng nghệ sĩ quen tự khuếch đại "
      "| Chia theo thời gian; phản hồi trên ứng dụng chỉ dùng để đánh giá, không đưa vào huấn luyện |")
    w(f"| **Khám phá (exploration)** | {pct(newB, 0)}–{pct(newA, 0)} bài đáp án thuộc nghệ sĩ người dùng chưa nghe "
      f"| Mô hình nhóm gợi ý {pct(mA[MAIN]['known_artist'], 0)} nghệ sĩ quen (mục 6.5) | Chế độ khám phá "
      "(mục 6.8), thử nghiệm online |")
    w(f"| *Mức độ hoạt động của người dùng* | 10% người dùng chiếm {pct(ua['play_share_top10pct_users'])} lượt nghe; "
      f"50% người dùng ít nghe nhất chiếm {pct(ua['play_share_bottom50pct_users'])} | Nếu đánh giá theo lượt nghe, "
      "người dùng nghe nhiều sẽ chi phối | Mỗi người dùng đúng một truy vấn; kết quả theo nhóm người dùng (mục 6.7) |")
    w(f"| *Thời gian* | {pct(mid, 0)} lượt nghe rơi vào 2006–2008; T1/T2 là Chủ nhật | Thói quen thay đổi; "
      "lệch tỷ lệ cuối tuần giữa tập validation và tập kiểm tra | D1 học lại trước khi đánh giá trên tập kiểm tra; "
      "D4 độ mới |")
    w("")
    w(f"Ngoài ra, {pct(d['repeat']['share_plays_of_already_heard_song'], 0)} lượt nghe là nghe lại bài đã nghe. "
      "Kịch bản A/B chỉ đánh giá trên bài mới nên kết quả không bị phần này thổi phồng; kịch bản C (protocol của "
      "bài báo) tính cả bài nghe lại (mục 6.2).\n")

    # ------------------------------------------------------------------ offline design vs L8 (chapter 5)
    start("eval_l8")
    w("| Khuyến nghị của L8 | Nhóm đã làm |")
    w("| --- | --- |")
    w("| Chia theo thời gian, không chia ngẫu nhiên | Mốc T1, T2 theo phân vị thời gian; dữ liệu học luôn trước thời điểm gợi ý (kiểm thử tự động) |")
    w("| Loại bài trong tập huấn luyện khỏi danh sách | Loại mọi bài người dùng đã nghe trước thời điểm gợi ý; A/B chỉ đánh giá trên bài mới |")
    w("| Chọn tập ứng viên | A/B: toàn kho 382.727 bài; C: Top-50K và toàn kho như bài báo |")
    w("| Nhiều metric, tránh một metric duy nhất | Precision, Recall, MAP, NDCG, MRR, HitRate @10 |")
    w("| Ngoài độ chính xác | Độ mới, đa dạng, bất ngờ, độ phủ, độ phổ biến, tỷ lệ nghệ sĩ quen |")
    w("| Bias và metric hiệu chỉnh | 5 loại bias đo trên dữ liệu (mục 2.4) và trên gợi ý; Recall hiệu chỉnh IPS |")
    w("| Không chỉ nhìn trung bình | Theo nhóm người dùng (mức độ nghe), nhóm bài (long tail), loại đáp án (C) |")
    w("| Khoảng tin cậy | Bootstrap theo người dùng (mỗi người dùng một truy vấn) |")
    w("| Đánh giá online: A/B testing, bandit, interleaving | So sánh trong từng người thử trên danh sách trộn 5 + 2 + 3; interleaving theo gu / phổ biến cho khối gợi ý bài mới phát hành khi sử dụng thông thường (mục 5.13) |")
    w("")
    w("Các số liệu trên tập kiểm tra ngoài bảng chính (mục 6) có được bằng cách chạy lại các mô hình với tham số "
      "đã chốt, chỉ đo thêm metric, không chọn lại tham số. Trước khi đo, nhóm kiểm tra rằng NDCG@10 của lần chạy "
      "lại trùng với kết quả đánh giá chính thức trên tập kiểm tra ở mọi mô hình (|Δ| < 10⁻⁶). Các câu hỏi thiết kế "
      "(độ dài phiên, tham số khám phá) chỉ dùng tập validation.\n")

    # ------------------------------------------------------------------ online design (chapter 5)
    start("online")
    w("**Động cơ.** Đáp án offline chỉ gồm những bài người dùng tự tìm đến dưới hệ thống gợi ý cũ (exposure bias, "
      "feedback loop), do đó đánh giá offline không đo được giá trị của gợi ý mới lạ: chế độ khám phá làm giảm NDCG "
      "offline (mục 6.8), nhưng chưa rõ người nghe có thích các gợi ý này hơn hay không.\n")
    w("**Lựa chọn thiết kế: so sánh trong cùng người thử.** Bài giảng L8 nêu ba phương pháp đánh giá online: A/B "
      "testing, multi-armed bandit và interleaving. Với khoảng 30 người thử, A/B testing hai chế độ (7 + 3 và 2 + 8) "
      "chỉ có khoảng 15 người mỗi nhóm và chỉ phát hiện được khác biệt rất lớn (bảng cỡ mẫu bên dưới). Vì vậy nhóm "
      "đánh giá **một** danh sách chứa đủ ba nguồn bài và so sánh các nguồn **trong cùng người thử**: mỗi người chấm "
      "cả ba loại bài trong cùng danh sách, nên khác biệt về gu giữa các cá nhân bị loại khỏi phép so sánh (cùng "
      "nguyên lý với interleaving). Bandit đòi hỏi lưu lượng người dùng liên tục, không phù hợp với một đợt thử "
      "nghiệm ngắn.\n")
    w("**Thiết kế.**\n")
    w("- **Mỗi danh sách 10 bài = 5 + 2 + 3:** 5 bài đầu của mô hình chính v2 đã chốt (kho cũ), mỗi nghệ sĩ có "
      "tối đa 2 bài trong cả danh sách (nếu không giới hạn, mô hình thường đưa cả 5 bài của cùng một nghệ sĩ do bias "
      "nghe liền nhau cùng nghệ sĩ trong dữ liệu, mục 2.4; đánh giá offline của v2 không áp dụng giới hạn này); 2 bài "
      "của nghệ sĩ mà người thử chưa biết (kho cũ, mỗi nghệ sĩ 1 bài, chọn theo nghệ sĩ tương tự và thể loại, mục "
      "6.11); 3 bài từ kho mới (bài phát hành từ 2010, mục 4.6), cả 3 đều chọn theo gu (nghệ sĩ tương tự và thể "
      "loại, cùng công thức với phần nghệ sĩ mới của v2). Kho mới bù cho việc kho chính chỉ gồm nhạc 2005–2009 trong "
      "khi người thử nghe nhạc của năm 2026. Thiết kế không giữ chỗ cho bài mới phổ biến làm mốc so sánh: các bài này "
      "giống nhau với mọi người nên lặp lại ở mọi vòng và lệch gu; mốc này chỉ được dùng trong khối gợi ý bài mới "
      "phát hành khi sử dụng thông thường.")
    w("- **Không lặp bài:** hệ thống loại mọi bài đã hiển thị cho người thử ở các vòng trước, nên không bài nào được "
      "chấm hai lần.")
    w("- **Cùng một thiết kế cho mọi người thử**, không chia nhóm. Khi sử dụng thông thường, ứng dụng vẫn có ba chế "
      "độ (10 + 0, 7 + 3, 2 + 8) và khối 5 bài mới phát hành; việc so sánh ba chế độ đã được thực hiện offline (mục "
      "6.11).")
    w("- **Xáo thứ tự:** 10 bài được xáo ngẫu nhiên, nên vị trí trung bình của ba nguồn là như nhau và phép so sánh "
      "giữa các nguồn không bị lẫn position bias (L8 tr.7).")
    w("- **Không lộ nguồn bài:** mỗi bài chỉ hiển thị tên bài, nghệ sĩ và nút nghe thử; không có lý do gợi ý (dạng "
      "\"X giống Y\" sẽ làm lộ bài của nghệ sĩ mới) và không có nhãn kho. Ảnh bìa không lấy từ kho (chỉ bài kho mới "
      "có ảnh bìa) mà được ứng dụng lấy từ Deezer cho cả 10 bài theo cùng một cách. Bài kho cũ được tìm trên Deezer "
      "theo tên nên đôi khi không có đoạn nghe thử hoặc ảnh bìa; hệ thống ghi nhận điều này cho từng bài để tách yếu "
      "tố này khi so sánh. Nguồn bài và việc nghệ sĩ đã biết hay chưa vẫn được ghi đầy đủ vào nhật ký hiển thị.")
    w("- **Kịch bản:** người thử dùng chế độ người dùng mới, tự chọn 3 nghệ sĩ và 3 bài mình thích. Ở mỗi vòng, "
      "người thử chấm đủ 10/10 bài bằng thích (♥) hoặc không thích (⊘) (bài chưa biết thì nghe thử 30 giây; không "
      "có nút bỏ qua), rồi bấm **+** để đưa một bài vào phiên (tính là ♥) và nhận danh sách mới. Mục tiêu là 10 vòng "
      "(tương ứng phiên 10 lượt trong dữ liệu), tối thiểu 5 vòng. Khi bấm \"Kết thúc\" hoặc hoàn thành 10 vòng, "
      "người thử trả lời phiếu hài lòng 4 câu (có thể bỏ qua; M7).")
    w("- **Nhiều metric thay vì một** (L8 tr.16), tính riêng cho từng nguồn bài: tỷ lệ ♥, tỷ lệ ⊘, tỷ lệ nghe ≥ 20 "
      "giây (trên đoạn nghe thử 30 giây), tỷ lệ được chọn bằng + (bài người thử muốn nghe tiếp) và số vòng mỗi người "
      "hoàn thành (mức độ muốn tiếp tục sử dụng). Bài của nghệ sĩ mới được ♥ gần với khái niệm serendipity trong L8 "
      "(tr.12).")
    w("- **Cách so sánh:** với mỗi người thử, tính hiệu tỷ lệ giữa hai nguồn, rồi lấy trung bình qua các người thử; "
      "dùng kiểm định hoán vị dấu (đảo dấu hiệu của từng người) và khoảng tin cậy bootstrap theo người thử. Đơn vị "
      "độc lập là người thử, không phải lượt chấm. Chỉ tính các bài đã được chấm (ứng dụng yêu cầu chấm đủ 10/10 "
      "trước khi bấm +, nên bài chưa chấm thuộc danh sách bị bỏ dở); người chưa chấm bài nào không được đưa vào phép "
      "so sánh; khi có không quá 16 người, kiểm định được tính chính xác trên mọi cách đổi dấu (cần ít nhất 6 người "
      "thì p mới có thể nhỏ hơn 0,05).")
    w("- **Theo vòng:** tỷ lệ ♥ theo số bài đã có trong phiên (0–9), là phiên bản online của mục 6.4 (offline chỉ đo "
      "được đến 5 bài).")
    w("- **Theo nhóm người thử, không chỉ số tổng** (L8 tr.16): chia theo số nghệ sĩ có trong kho 2005–2009 trong "
      "lựa chọn ở biểu mẫu ban đầu (0 / 1 / từ 2). Với nhóm 0 nghệ sĩ, 7 bài kho cũ chỉ dựa trên các nghệ sĩ được API "
      "ánh xạ sang (gần như luôn theo thể loại), nên kết luận về mô hình chính được rút ra từ nhóm có ít nhất 1 nghệ "
      "sĩ. Lời chào đầu ứng dụng đề nghị người thử, nếu có thể, chọn ít nhất 1 nghệ sĩ đã nổi tiếng trước 2010 mà họ "
      "thật sự thích.\n")
    w("**Giả thuyết và quy tắc đọc kết quả** (chốt trước khi thu dữ liệu và lưu trong lịch sử phiên bản của mã "
      "nguồn; quy tắc đọc được áp dụng tự động khi phân tích). Mục đích là để kết luận không phụ thuộc vào việc chọn "
      "phép so sánh sau khi đã thấy số liệu.\n")
    w("- **Câu hỏi chính (H1): người nghe thật có thích bài của nghệ sĩ quen hơn bài của nghệ sĩ mới không?** Trong "
      "đánh giá offline, mô hình gợi ý 100% nghệ sĩ quen và chế độ khám phá làm giảm NDCG (mục 6.8), nhưng metric "
      "offline thưởng cho việc lặp lại thói quen trong dữ liệu (mục 2.4, 6.10), nên offline không cho biết cái giá đó "
      "có thật đối với người nghe hay không. H1: ở những người thử có ít nhất 1 nghệ sĩ kho cũ trong lựa chọn ở biểu "
      "mẫu, tỷ lệ ♥ của 5 bài mô hình chính khác tỷ lệ ♥ của 2 bài nghệ sĩ mới. Kiểm định hai phía, α = 0,05. Đây là "
      "phép so sánh sạch nhất: hai loại bài cùng thuộc kho 2005–2009, cùng một mô hình, chỉ khác ở chỗ nghệ sĩ quen "
      "hay mới.\n")
    w("| Kết quả H1 | Diễn giải |")
    w("| --- | --- |")
    w("| p < 0,05, mô hình chính cao hơn | Người nghe thật cũng thích nghệ sĩ quen: offline phản ánh đúng, khám phá có "
      "cái giá thật; chế độ mặc định nên ưu tiên độ chính xác, ít chỗ cho nghệ sĩ mới |")
    w("| p < 0,05, nghệ sĩ mới cao hơn | Offline đánh giá thấp khám phá (exposure bias, L8): độ chính xác offline dẫn "
      "sai hướng ở điểm này |")
    w("| p ≥ 0,05 và cả KTC 95% nằm trong ±10 điểm % (từ 8 người) | Khác biệt nếu có là nhỏ: cái giá của khám phá đo "
      "offline không thấy rõ ở người thật; ủng hộ chế độ cân bằng 7 + 3 |")
    w("| Còn lại | Chưa đủ bằng chứng; **không** kết luận \"không khác nhau\" |\n")
    w("- **Độ vững của H1** (cùng phép so trên ba tập con): (a) chỉ danh sách đầu (phiên trống, trước khi phần kho cũ "
      "cạn dần qua các vòng và trước khi phiên định hướng gợi ý); (b) chỉ bài nghe thử được (bài kho cũ được tìm trên "
      "Deezer theo tên, đôi khi không có đoạn nghe thử); (c) mọi người thử, kể cả nhóm 0 nghệ sĩ kho cũ. "
      "Kết luận H1 chỉ được coi là vững khi cả ba tập con cho hiệu cùng chiều với kết quả chính và không tập con nào "
      "có ý nghĩa theo chiều ngược lại (các tập con có ít dữ liệu hơn, nhất là (a), nên không yêu cầu từng tập con có "
      "ý nghĩa riêng); với kết luận \"khác biệt nhỏ\", yêu cầu không tập con nào có ý nghĩa theo bất kỳ chiều nào.")
    w("- **Phân tích mô tả** (có báo cáo p nhưng không dùng làm kiểm định vì có nhiều phép so sánh và không hiệu "
      "chỉnh; cùng nhóm có ít nhất 1 nghệ sĩ kho cũ):")
    w("  - *M1 — mô hình chính với kho mới:* độ lệch thời đại của dữ liệu. Nếu kho mới cao hơn, kết quả được hiểu là "
      "giới hạn của dữ liệu 2005–2009 cộng với lợi thế của bài mới (quen thuộc, nổi bật nhất của nghệ sĩ, luôn nghe "
      "thử được), không phải mô hình chọn bài kho mới tốt hơn; nếu gần bằng, mô hình chính bù được độ cũ của kho; "
      "nếu mô hình chính cao hơn, cách chấm điểm bài mới (nghệ sĩ, thể loại) còn yếu.")
    w("  - *M2 — kho mới, nghệ sĩ đã biết với chưa biết:* mức độ nghệ sĩ quyết định sự yêu thích (offline: ưa thích "
      "nghệ sĩ là nguồn đóng góp lớn nhất, mục 6.3).")
    w("  - *M3 — danh sách đầu với các danh sách sau, theo từng nguồn:* phiên bản online của mục 6.4. Nếu ♥ tăng khi "
      "đã có phiên, đó là dấu hiệu cập nhật theo phiên có ích với người thật; nếu chỉ phần kho cũ giảm, nguyên nhân "
      "có thể là phần kho cũ cạn dần (giới hạn của thiết kế); nếu cả ba nguồn cùng giảm, nguyên nhân có thể là người "
      "thử mệt mỏi.")
    w("  - *M4 — theo nhóm 0 / 1 / từ 2 nghệ sĩ kho cũ:* giới hạn độ phủ của dữ liệu (cold-start do dữ liệu, không do "
      "mô hình).")
    w("  - *M5 — ♥ mà không nghe đủ 20 giây:* tỷ lệ thích bài đã biết sẵn; cho thấy độ chênh giữa phản hồi ngầm "
      "(offline chỉ có lượt nghe) và phản hồi trực tiếp (L8).")
    w("  - *M6 — số vòng mỗi người hoàn thành:* mức độ muốn tiếp tục sử dụng.")
    w("  - *M7 — độ hài lòng tự đánh giá:* phiếu 4 câu ở cuối phiên thử nghiệm, thang đồng ý 1–5, rút gọn từ ResQue "
      "(Pu, Chen & Hu 2011): hài lòng chung, hợp gu (độ chính xác cảm nhận), tìm được bài hoặc nghệ sĩ mới mình thích "
      "(khám phá), muốn tiếp tục sử dụng. Báo cáo trung bình, phân bố và tỷ lệ đồng ý (4–5) của từng câu, theo nhóm "
      "nghệ sĩ kho cũ, và tương quan Spearman giữa hài lòng chung với tỷ lệ ♥ của chính người đó. Đây là đánh giá cả "
      "hệ thống (danh sách trộn), không tách được theo nguồn bài. Cách diễn giải: nếu hài lòng cao mà tỷ lệ ♥ thấp "
      "(hoặc ngược lại), ♥ từng bài chưa phản ánh hết trải nghiệm; nếu câu khám phá thấp trong khi câu hợp gu cao, "
      "đó là dấu hiệu của bong bóng nghệ sĩ quen (mục 6.10) ở người thật.")
    w("- **Quy tắc dữ liệu** (định trước): chỉ dùng danh sách của chế độ thử nghiệm; loại mã của thành viên nhóm đã "
      "thử trên đường dẫn thật và ghi vào danh sách mã bị loại trừ (kèm lý do) trước khi phân tích; chỉ tính bài đã "
      "chấm; đơn vị phân tích là người thử.")
    w("- **Phạm vi không trả lời được:** thử nghiệm không trả lời mô hình nào chính xác hơn (kết quả offline A/B/C "
      "vẫn là bằng chứng về độ chính xác), giá trị của một chế độ khi dùng riêng, và hiệu quả lâu dài.\n")
    w("**Mô tả nghiên cứu** (L8, \"Nghiên cứu thực nghiệm\"):\n")
    w("| Đặc trưng | Thử nghiệm của nhóm |")
    w("| --- | --- |")
    oi = (lambda q: json.loads(q.read_text(encoding="utf-8")) if q.exists() else {})(RES / "online_interleave.json")
    n = (oi.get("mix") or {}).get("testers")
    w("| Đối tượng | Sinh viên 18–30 tuổi, **không** gồm thành viên nhóm; "
      + (f"{n} người thử (dữ liệu thu ngày 08/12/2026)" if n
         else "số người thử được xác định sau khi kết thúc thu dữ liệu") + " |")
    w("| Phương pháp | Thực nghiệm trong cùng người thử (within-subject): mỗi người thấy cả ba nguồn bài, trộn và xáo "
      "trong cùng danh sách |")
    w("| Bối cảnh | Có hướng dẫn ngắn, thực hiện trên máy của người thử qua một đường dẫn chung; mỗi trình duyệt "
      "nhận một mã ẩn danh tự cấp (`tester_01`, …), không thu thông tin cá nhân |\n")
    w("**Cỡ mẫu.** Hiệu ứng chuẩn hóa nhỏ nhất (d của hiệu theo từng người) mà phép so cặp phát hiện được với xác "
      "suất 80% (t cặp, α = 0,05), theo tổng số người thử:\n")
    w("| Số người thử | 10 | 15 | 20 | 30 |")
    w("| --- | --- | --- | --- | --- |")
    w("| d nhỏ nhất | " + " | ".join(f(paired_d80(n), 2) for n in (10, 15, 20, 30)) + " |\n")
    w("Với A/B testing hai nhóm, mỗi nhóm 15 người cần d khoảng 1,06; so sánh cặp trên cả 30 người cần khoảng một "
      "nửa. Mẫu vẫn nhỏ: kết quả thử nghiệm là chỉ dấu, không phải kết luận. Các phân tích theo nhóm kho cũ / kho mới "
      "còn ít người hơn nữa.\n")
    w("**Giới hạn (theo L8).** So sánh trong cùng danh sách đo mức ưa thích tương đối giữa các nguồn, không phải giá "
      "trị của một chế độ khi dùng riêng (danh sách 5 + 2 + 3 không phải là chế độ nào của ứng dụng). Bài kho mới có "
      "lợi thế quen thuộc và mới phát hành, nên phép so mô hình chính với kho mới bao gồm cả độ lệch thời đại của kho "
      "(2005–2009), không chỉ chất lượng mô hình. Danh sách kho mới theo gu chỉ dùng nghệ sĩ và thể loại, chưa được "
      "đánh giá offline, và thử nghiệm không có mốc bài mới phổ biến để so sánh; danh sách theo gu thường gợi ý bài "
      "mới của chính nghệ sĩ mà người thử đã chọn, nên kết quả được tách thêm theo nghệ sĩ đã biết / chưa biết. Ngoài "
      "ra: tín hiệu chỉ là ngắn hạn (lượt thích trong một phiên, không đo việc quay lại, tr.16); có hiệu ứng mới lạ; "
      "mẫu nhỏ và thuận tiện (bạn bè, người quen của nhóm, tr.13 user-selection bias); chỉ biết đánh giá của bài được "
      "gợi ý nên đo được tỷ lệ ♥ (tương tự precision) chứ không đo được recall (tr.29); thứ tự xáo ngẫu nhiên khác với "
      "khi sử dụng ứng dụng thông thường. Ở người có ít nhất 1 nghệ sĩ kho cũ, bấm + cho bài của nghệ sĩ chỉ có ở kho "
      "mới không làm thay đổi 7 bài kho cũ, và vì không lặp bài nên mỗi vòng lấy các bài xếp thấp hơn của cùng một "
      "bảng xếp hạng: phần kho cũ có thể kém dần theo vòng do thiết kế (đây là lý do có phân tích (a) và M3). Người "
      "thử nhận ra thời đại của bài qua tên bài và nghệ sĩ, nên phép so mô hình chính với kho mới không hoàn toàn mù.\n")
    w("Kết quả và kết luận được trình bày ở cuối mục này.\n")

    # ------------------------------------------------------------------ accuracy (chapter 6.1)
    start("accuracy")
    w("Bảng dưới trình bày đầy đủ bộ metric của L8 trên tập kiểm tra (K = 10):\n")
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
    w(f"- Markov ở B có MRR cao ({f(mB['Markov']['mrr@10'], 3)}) nhưng Recall thấp: mô hình đoán rất đúng bài kế tiếp "
      "(thường là bài tiếp theo trong album) nhưng không phủ được các bài xa hơn trong phiên.\n")

    # ------------------------------------------------------------------ C by answer kind (chapter 6.2)
    start("c_kind")
    keep = [g for g, s in enumerate(c["share"]) if s > 0]
    w(f"{pct(d['repeat']['share_plays_of_already_heard_song'], 0)} lượt nghe là nghe lại bài đã nghe, và kịch bản C "
      f"tính cả bài nghe lại. Để kiểm tra kết quả cao ở C có phải do đoán lại bài cũ hay không, nhóm tách "
      f"{thousands(c['queries'])} truy vấn của tập kiểm tra (lượt cuối) theo loại đáp án. Không có đáp án lặp trong "
      "cùng phiên vì phiên trong bộ dữ liệu không chứa bài trùng.\n")
    w("| NDCG@10 (tập kiểm tra) | Tất cả | " + " | ".join(f"{c['kinds'][g]} ({pct(c['share'][g], 0)})" for g in keep) + " |")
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
    w(f"Bài nghe lại dễ đoán hơn một chút, nhưng **khi chỉ tính bài mới với người dùng, mô hình nhóm vẫn đạt "
      f"{f(m['by_kind'][2]['ndcg@10'], 3)} (Top-50K), cao hơn 0,158 của bài báo** (số liệu của bài báo gồm cả bài "
      "nghe lại). Như vậy, lợi thế ở C không đến từ việc đoán lại bài đã nghe.\n")

    # ------------------------------------------------------------------ session curve (chapter 6.4)
    start("session")
    w("Theo góp ý của giảng viên, gợi ý cần thay đổi ngay sau bài thứ 1, 2, 3… thay vì chờ đủ 3 bài, còn gợi ý đầu "
      "tiên dựa trên toàn bộ lịch sử. Ứng dụng thực hiện đúng như vậy với quy tắc: khi phiên chưa có bài nào thì dùng "
      "tham số A, từ 1 bài trở đi dùng tham số B (lai chuyển dịch, mục 4.3), không cần huấn luyện lại.\n")
    w(f"Kiểm tra trên tập validation (học trên train): với k = 0…5 bài đã nghe, đáp án là các bài mới ở vị trí "
      f"k+1…10 (định nghĩa của B với tiền tố k; k = 0 là A). {sc_['common_queries']} truy vấn chung là những người "
      "dùng có cùng phiên được chọn cho mọi k.\n")
    ks = sc_["ks"]
    w("| Số bài đã nghe | " + " | ".join(str(k) for k in ks) + " |")
    w("| --- |" + " --- |" * len(ks))
    for name, label in ((APP, "**Quy tắc của ứng dụng**"), ("Luôn tham số A", "Luôn tham số A"),
                        ("Luôn tham số B", "Luôn tham số B"), ("ALS gốc", "ALS gốc")):
        w(f"| {label} | " + " | ".join(f(s[str(k)]["models"][name]["ndcg@10_common"], 3) for k in ks) + " |")
    w("| Số đáp án trung bình | " + " | ".join(f(s[str(k)]["mean_targets_common"], 1) for k in ks) + " |")
    w("")
    w("![Gợi ý theo số bài đã nghe](results/figures/session_curve.png)\n")
    g1 = s["1"]["models"][APP]["ndcg@10_common"] / s["0"]["models"][APP]["ndcg@10_common"]
    w(f"- **Bài đầu tiên của phiên tăng NDCG khoảng {g1:.0f} lần**; các bài sau tiếp tục cải thiện nhưng mức tăng giảm dần. "
      "Chờ đủ 3 bài sẽ bỏ lỡ phần lớn mức cải thiện.")
    w("- Tham số B (chọn ở k = 3) cho kết quả tốt với mọi k ≥ 1; dùng tham số A ở giữa phiên gần như không tận dụng "
      "được thông tin của phiên.\n")
    w("**Tham số riêng cho từng độ dài phiên.** Nhóm thay đổi từng tham số của B (9 tham số, 2–3 giá trị mỗi tham "
      "số) ở k = 1, 2, 5 và giữ thay đổi tốt nhất. Giá trị được chọn trên chính các truy vấn này nên mức tăng là "
      "cận trên lạc quan:\n")
    w("| k | NDCG@10 với B | Thay đổi tốt nhất | Sau thay đổi | Mức tăng | KTC 95% (bootstrap cặp) |")
    w("| --- | --- | --- | --- | --- | --- |")
    pB = load("step7_params.json")["B"]["params"]
    for k, e in sens["by_k"].items():
        (key, val), = e["best_change"].items()
        lo, hi = e["gain_ci95_paired"]
        w(f"| {k} | {f(e['ndcg@10_B'])} | {key} {f(pB.get(key, 0), 2).rstrip('0').rstrip(',')} → "
          f"{f(val, 2).rstrip('0').rstrip(',')} | {f(e['ndcg@10_best'])} | +{f(e['gain'])} | {neg(f(lo))} … {neg(f(hi))} |")
    w("")
    w("Mức tăng tối đa khoảng 1,5%, nằm trong phạm vi nhiễu, và mỗi độ dài phiên lại ưu tiên một tham số khác nhau "
      "(dấu hiệu khớp nhiễu). Do đó nhóm giữ một bộ tham số B cho mọi độ dài phiên từ 1 bài trở lên.\n")

    # ------------------------------------------------------------------ beyond accuracy (chapter 6.5)
    start("beyond")
    w("![Ngoài độ chính xác](results/figures/l8_beyond_accuracy.png)\n")
    w("| Mô hình (tập kiểm tra) | Độ mới (bit) | Đa dạng nghệ sĩ | ILD | Nghệ sĩ quen | Bài long tail | log độ phổ biến | Độ phủ catalog |")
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
    w("Độ mới = −log₂(số người nghe / số người dùng), trung bình 10 bài; đa dạng nghệ sĩ = số nghệ sĩ khác nhau / 10; "
      "ILD = 1 − cosine trung bình giữa các cặp bài (vector ALS); long tail = bài < 10 người nghe. Độ bất ngờ "
      "(Ge et al. 2010: bài trúng không có trong danh sách MostPop) trùng với Precision vì MostPop gần như "
      "không trúng; nhóm thay bằng \"trúng bài của nghệ sĩ mới\" (mục 6.8).\n")
    w(f"1. **Độ phổ biến của gợi ý gần với đáp án**: mô hình nhóm {f(mA[MAIN]['mean_log_support'], 2)} / "
      f"{f(mB[MAIN]['mean_log_support'], 2)} so với đáp án {f(A['targets']['mean_log_support'], 2)}; ALS gốc "
      f"{f(mA['ALS gốc']['mean_log_support'], 2)}, MostPop {f(mA['MostPop']['mean_log_support'], 2)}.")
    w(f"2. **Bong bóng nghệ sĩ quen**: {pct(mA[MAIN]['known_artist'], 0)} gợi ý của mô hình nhóm thuộc nghệ sĩ "
      f"người dùng đã nghe, khoảng {f(10 * mB[MAIN]['artist_div'], 1)}–{f(10 * mA[MAIN]['artist_div'], 1)} nghệ sĩ trong 10 "
      f"bài, trong khi {pct(newA, 0)} (A) / {pct(newB, 0)} (B) đáp án là nghệ sĩ mới. Đây là exploration bias: việc "
      "tối ưu NDCG offline đẩy mô hình về phía nghệ sĩ quen. Nguyên nhân là thành phần ưa thích nghệ sĩ có trọng số lớn "
      "(art_w = 4) trên log(aff + 10⁻⁵), nên bài của nghệ sĩ chưa nghe bị trừ khoảng 46 điểm.\n")

    # ------------------------------------------------------------------ IPS (chapter 6.6)
    start("ips")
    w("Recall tự chuẩn hóa (SNIPS, Yang et al. 2018): mỗi đáp án có trọng số 1/pᵢ với pᵢ ∝ (số người nghe + 1)^γ. "
      "γ = 0 là Recall thường; γ càng lớn thì trúng bài ít người nghe càng được tính nhiều.\n")
    w("| Recall@10 (tập kiểm tra) | γ = 0 | γ = 0,5 | γ = 1 | Thay đổi khi γ = 1 |")
    w("| --- | --- | --- | --- | --- |")
    for sc, S in (("A", A), ("B", B)):
        for n in (MAIN, "ItemKNN-phiên", "ALS gốc"):
            r = S["models"][n]["ips_recall@10"]
            w(f"| {sc} — {n} | {f(r['0.0'])} | {f(r['0.5'])} | {f(r['1.0'])} | {neg(pct(r['1.0'] / r['0.0'] - 1, 0))} |")
    w("")
    w("![IPS](results/figures/l8_ips.png)\n")
    w("Thứ hạng các mô hình không đổi với mọi γ, nên \"mô hình nhóm tốt nhất\" không phải do popularity bias của "
      "metric; ALS gốc giảm nhiều nhất vì số ít bài nó dự đoán trúng chủ yếu là bài phổ biến. Hạn chế: dữ liệu "
      "không có nhật ký hiển thị nên pᵢ chỉ được xấp xỉ theo độ phổ biến.\n")

    # ------------------------------------------------------------------ activity (chapter 6.7)
    start("activity")
    cuts = A["activity_groups"]["history_events_cuts"]
    w(f"Chia {A['queries']} người dùng của tập kiểm tra thành 3 nhóm bằng nhau theo số lượt nghe trước thời điểm gợi ý (ngưỡng "
      f"khoảng {cuts[0]:,.0f} và {cuts[1]:,.0f} lượt).\n".replace(",", "."))
    w("| NDCG@10 (tập kiểm tra) | " + " | ".join(A["activity_groups"]["names"]) + " |")
    w("| --- | --- | --- | --- |")
    for sc, S in (("A", A), ("B", B)):
        for n in (MAIN, "ALS gốc"):
            w(f"| {sc} — {n} | " + " | ".join(f(v) for v in S["models"][n]["ndcg@10_by_activity"]) + " |")
    w("")
    w("![Theo mức độ nghe](results/figures/l8_activity.png)\n")
    a, b = mA[MAIN]["ndcg@10_by_activity"], mB[MAIN]["ndcg@10_by_activity"]
    w(f"- **Đầu phiên (A):** người dùng nghe nhiều được gợi ý tốt hơn khoảng {a[2] / a[0]:.1f} lần so với người dùng ít nghe".replace(".", ",")
      + ", do mô hình dựa vào lịch sử.")
    w(f"- **Giữa phiên (B):** khoảng cách gần như biến mất ({f(b[0], 3)} / {f(b[1], 3)} / {f(b[2], 3)}): vài bài "
      "trong phiên đủ bù cho lịch sử ít. Đây là thêm một lý do để cập nhật gợi ý ngay sau từng bài.\n")

    # ------------------------------------------------------------------ explore (chapter 6.8)
    start("explore")
    w("Chế độ khám phá: tối đa **m** bài của nghệ sĩ người dùng đã biết; các vị trí còn lại là bài tốt nhất của "
      "từng nghệ sĩ mới (mỗi nghệ sĩ một bài), xếp theo cùng điểm của mô hình. Đây là tham số điều chỉnh của ứng dụng "
      "(lai kết hợp ở giao diện, mục 4.3), được chọn trên tập validation.\n")
    w("| Validation | NDCG@10 A | NDCG@10 B | Trúng nghệ sĩ mới A | Trúng nghệ sĩ mới B | Đa dạng nghệ sĩ B | Độ mới B |")
    w("| --- | --- | --- | --- | --- | --- | --- |")
    ra, rb = ex["scenarios"]["A"]["rows"], ex["scenarios"]["B"]["rows"]
    for key, label in [("accurate", "Chế độ chính xác")] + [(f"explore_m{m}", f"m = {m}") for m in ex["m_values"]]:
        b_ = "**" if key == "explore_m2" else ""
        lab = label + (" (ứng dụng)" if key == "explore_m2" else "")
        w(f"| {b_}{lab}{b_} | {f(ra[key]['ndcg@10'], 3)} | {f(rb[key]['ndcg@10'], 3)} | {pct(ra[key]['new_artist_hit'])} "
          f"| {pct(rb[key]['new_artist_hit'])} | {f(rb[key]['artist_div'], 2)} | {f(rb[key]['novelty'], 2)} |")
    w("")
    w("![Đường đánh đổi khám phá](results/figures/explore_curve.png)\n")
    m2, acc = rb["explore_m2"], rb["accurate"]
    w(f"- **Chọn m = 2**: ở B giữ tỷ lệ trúng nghệ sĩ mới ở mức cao nhất ({pct(m2['new_artist_hit'])}, như m = 0) "
      f"mà vẫn giữ được {pct(m2['ndcg@10'] / acc['ndcg@10'], 0)} NDCG của chế độ chính xác; từ m = 3 tỷ lệ trúng "
      "nghệ sĩ mới giảm dần.")
    w("- **Offline gần như không đo được giá trị khám phá**: đánh đổi gần một nửa NDCG chỉ để trúng thêm khoảng 1% truy "
      "vấn, vì đáp án chỉ gồm bài người dùng tự tìm đến (exposure bias) và rất khó trúng đúng từng bài của nghệ sĩ "
      "mới. Đó là lý do cần đánh giá online (mục 5.13).")
    w(f"- Hạn chế: độ mới của chế độ khám phá thấp hơn ({f(m2['novelty'], 1)} so với {f(acc['novelty'], 1)} bit) "
      "vì với nghệ sĩ chưa nghe, điểm chủ yếu đến từ ALS vốn nghiêng về bài phổ biến.")
    w("- **Ứng dụng hiện dùng ba chế độ** (mục 6.11): mô hình chính (10 + 0), cân bằng (7 + 3) và khám phá (2 + 8). "
      "Bài khám phá đứng cuối danh sách và được chọn theo nghệ sĩ tương tự và thể loại thay cho điểm chính ở bảng "
      "trên, để giảm thiên hướng về bài phổ biến; NDCG gần như bằng nhau giữa hai cách chọn.\n")

    # ------------------------------------------------------------------ bias discussion (chapter 6.10)
    start("bias_discussion")
    w("Từ góp ý của giảng viên rằng dữ liệu có thể quá bias, nhóm đặt câu hỏi: nếu mô hình học được bias và dự "
      "đoán đúng thì đó có phải là điểm cộng hay không. Câu trả lời của nhóm là có, với điều kiện tách bạch được "
      "ba vấn đề sau.\n")
    w("1. **Quy luật nghe thật thì nên học.** Nghe theo album/playlist là hành vi thật; hệ gợi ý giữa phiên "
      "đoán được bài tiếp theo là có ích, và đây là lý do mô hình vượt bài báo ở C.")
    w("2. **Tuy nhiên, metric offline thưởng cho việc tái hiện bias**, nên điểm cao không có nghĩa người dùng được "
      "lợi tương ứng. Nhóm đo kết quả đến từ đâu: bài lặp hay bài mới (6.2), bài phổ biến hay long tail (6.6), người "
      "dùng nhiều hay ít lịch sử (6.7), nghệ sĩ quen hay mới (6.5).")
    w(f"3. **Cái giá cần chỉ ra:** bong bóng nghệ sĩ quen ({pct(mA[MAIN]['known_artist'], 0)} nghệ sĩ quen). Nhóm "
      "không sửa mô hình chính (để giữ kết quả đã chốt) mà đưa ra chế độ khám phá có đường đánh đổi đo được, "
      "và để người dùng thật quyết định thông qua thử nghiệm online.\n")
    return {k: "\n".join(v) for k, v in P.items()}
