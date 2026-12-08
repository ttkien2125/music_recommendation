"""Report chunks for the data limitations, session curve, IPS / bias, exploration curve and the user study design
(markdown, no headings: scripts/build_report.py adds them), built from md/results/l8_eval_{ab,data}.json,
session_curve*.json, explore_curve.json, step7_params.json, online_interleave.json and md/statistics/summary.json.
No number is typed by hand. The IPS figure (md/results/figures/l8_ips_bias.png) is drawn by fig_ips().

Run the figure once: .venv\\Scripts\\python -m scripts.l8_report
"""

import json
from math import comb, log

import numpy as np

from scripts.baseline_report import RES, f, pct

MAIN = "Nhóm (ALS + D1–D5 + phiên)"          # key in the result files
MAIN_LABEL = "Mô hình lai của nhóm"
APP = "Quy tắc của app (A khi 0 bài, B từ 1 bài)"
FIG = RES / "figures"
STATS = RES.parent / "statistics"

BLUE, ORANGE, GRAY, DARK = "#2a78d6", "#eb6834", "#8a8984", "#52514e"
INK, INK2, GRID = "#0b0b0b", "#52514e", "#e4e3df"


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


def two_group_d80(n, alpha=0.05, target=0.8):
    """Smallest standardised difference d a two-sample t test with n testers per group detects with the target power."""
    from scipy import stats
    df = 2 * n - 2
    t = stats.t.ppf(1 - alpha / 2, df)
    d = 0.01
    while True:
        nc = d * np.sqrt(n / 2)
        if 1 - stats.nct.cdf(t, df, nc) + stats.nct.cdf(-t, df, nc) >= target:
            return d
        d += 0.01


def power(n, q, alpha=0.05):
    """Power of the two-sided exact sign test with n decided impressions when the true win share is q."""
    def p2(w):
        k = min(w, n - w)
        return min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n)
    return sum(comb(n, w) * q ** w * (1 - q) ** (n - w) for w in range(n + 1) if p2(w) < alpha)


def fig_ips():
    """Recall@10 at gamma = 0 (hollow) and gamma = 1 (filled) per model, log scale, one panel per scenario."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter

    ab = load("l8_eval_ab.json")
    models = [("MostPop", "MostPop", ORANGE), ("ALS gốc", "ALS gốc", GRAY), ("Markov", "Xích Markov bậc 1", DARK),
              ("ItemKNN-phiên", "ItemKNN theo phiên", DARK), (MAIN, MAIN_LABEL, BLUE)]
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.4), sharey=True)
    for ax, sc in zip(axes, "AB"):
        S = ab["scenarios"][sc]["models"]
        for y, (key, _, col) in enumerate(models):
            r = S[key]["ips_recall@10"]
            r0, r1 = r["0.0"], r["1.0"]
            ax.plot([r1, r0], [y, y], color=col, linewidth=2, solid_capstyle="round", zorder=1)
            ax.scatter([r0], [y], s=46, facecolor="white", edgecolor=col, linewidth=2, zorder=2,
                       label="γ = 0 (Recall thường)" if y == 0 else None)
            ax.scatter([r1], [y], s=46, color=col, zorder=3, label="γ = 1" if y == 0 else None)
        ax.set_xscale("log")
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}".replace(".", ",")))
        ax.set_yticks(range(len(models)), [m[1] for m in models])
        ax.spines[["top", "right"]].set_visible(False)
        ax.spines[["left", "bottom"]].set_color(GRID)
        ax.tick_params(colors=INK2, labelsize=9)
        ax.grid(axis="x", color=GRID, linewidth=0.8, which="major")
        ax.set_axisbelow(True)
        ax.set_xlabel("Recall@10 trên tập kiểm tra (thang log)", fontsize=9, color=INK2)
        ax.set_title(f"Kịch bản {sc}", fontsize=10, color=INK, loc="left")
    leg = axes[0].legend(frameon=False, fontsize=8.5, loc="lower right")
    for h in leg.legend_handles:
        h.set_edgecolor(INK2)
        if h.get_facecolor()[0][0] < 0.99:
            h.set_facecolor(INK2)
    fig.tight_layout()
    FIG.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG / "l8_ips_bias.png", dpi=150)
    plt.close(fig)


def parts():
    ab, d = load("l8_eval_ab.json"), load("l8_eval_data.json")
    sc_, sens, ex = load("session_curve.json"), load("session_curve_sensitivity.json"), load("explore_curve.json")
    stats = json.loads((STATS / "summary.json").read_text(encoding="utf-8"))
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
    users = stats["filters"][0]["users"]

    # ------------------------------------------------------------------ 2.4 data limitations
    start("data_bias")
    w(f"- **Tập trung vào bài phổ biến (popularity bias):** 10% số bài chiếm {pct(pop['play_share_top10pct_items'])} "
      f"lượt nghe; Gini {f(pop['gini_item_plays'], 2)}; {pct(pop['items_with_1_listener'])} số bài chỉ có 1 người "
      f"nghe, {pct(pop['items_with_lt10_listeners'])} dưới 10 người.")
    w("- **Không có phản hồi âm và nhật ký hiển thị (exposure bias):** chỉ ghi bài đã nghe, nên bài chưa nghe có thể là "
      "chưa được thấy hoặc không được thích.")
    w(f"- **Nghe theo thứ tự album (position bias):** {pct(order['consecutive_same_artist'])} cặp lượt liền nhau cùng "
      f"nghệ sĩ; bài kế tiếp phổ biến nhất chiếm trung bình {pct(order['mean_top_successor_share'])} lượt chuyển tiếp "
      f"của các bài có ≥ 20 lượt; chuyển tiếp nhiều nhất, *{pretty(tr['from'])}* → *{pretty(tr['to'])}* ({tr['count']} lần), đúng "
      "thứ tự album.")
    w("- **Phiên cắt cố định:** mọi phiên đúng 10 lượt, không phải độ dài thật.")
    w(f"- **Nghe lại chiếm đa số:** {pct(d['repeat']['share_plays_of_already_heard_song'])} lượt nghe.")
    w("- **Vòng phản hồi (feedback loop):** dữ liệu được thu khi Last.fm đã có radio và gợi ý riêng, nên một phần lượt "
      "nghe đến từ hệ gợi ý cũ.")
    w(f"- **Mức độ hoạt động lệch:** 10% người dùng chiếm {pct(ua['play_share_top10pct_users'])} lượt nghe, 50% ít "
      f"nghe nhất chỉ {pct(ua['play_share_bottom50pct_users'])}.")
    w(f"- **Dữ liệu cũ và nhỏ:** {users} người dùng; nhật ký 2005–2009, {pct(mid, 0)} lượt nghe trong 2006–2008, "
      "không có bài phát hành sau đó.\n")

    # ------------------------------------------------------------------ 4.4 session curve
    start("session")
    s = sc_["by_k"]
    w("Ứng dụng dùng tham số của kịch bản A khi phiên chưa có bài nào và tham số của B từ bài đầu tiên, không huấn "
      "luyện lại. Trên tập validation, với k = 0…5 bài đã nghe, đáp án là các bài mới ở vị trí k+1…10 "
      f"({sc_['common_queries']} truy vấn chung cho mọi k).\n")
    w("![Gợi ý theo số bài đã nghe](results/figures/session_curve.png)\n")
    g1 = s["1"]["models"][APP]["ndcg@10_common"] / s["0"]["models"][APP]["ndcg@10_common"]
    w(f"Chỉ một bài đầu phiên đã tăng NDCG@10 khoảng {g1:.0f} lần; các bài sau cải thiện tiếp với mức tăng giảm dần, "
      "nên chờ đủ 3 bài mới cập nhật sẽ bỏ lỡ phần lớn cải thiện. Giữ tham số A giữa phiên gần như không tận dụng "
      "được phiên.\n")
    gains = {k: e["gain"] / e["ndcg@10_B"] for k, e in sens["by_k"].items()}
    excl = [k for k, e in sens["by_k"].items() if e["gain_ci95_paired"][0] > 0]
    w(f"Tinh chỉnh tham số riêng cho k = {', '.join(sens['by_k'])} chỉ tăng NDCG@10 tối đa {pct(max(gains.values()))}, "
      f"là cận trên lạc quan vì chọn trên chính các truy vấn này; KTC 95% bootstrap cặp chỉ loại trừ 0 ở k = "
      f"{', '.join(excl)}, và mỗi k ưu tiên một tham số khác nhau. Vì vậy ứng dụng giữ một bộ tham số B cho mọi k ≥ 1.\n")

    # ------------------------------------------------------------------ 4.5 (second part) IPS and the two sides of bias
    start("ips")
    w("**Hiệu chỉnh popularity bias của metric.** Recall tự chuẩn hóa SNIPS (Yang et al., 2018) gán cho mỗi đáp án "
      "trọng số 1/pᵢ với pᵢ ∝ (số người nghe + 1)^γ; γ = 0 là Recall thường, γ = 1 thưởng mạnh cho bài ít người nghe. "
      "Do dữ liệu không có nhật ký hiển thị, pᵢ chỉ được xấp xỉ theo độ phổ biến.\n")
    w("![Recall@10 hiệu chỉnh IPS](results/figures/l8_ips_bias.png)\n")
    drop = lambda m: neg(pct(m["ips_recall@10"]["1.0"] / m["ips_recall@10"]["0.0"] - 1, 0))
    w(f"Thứ hạng các mô hình không đổi khi γ tăng, nên vị trí dẫn đầu của {MAIN_LABEL.lower()} không đến từ popularity "
      f"bias của metric. ALS gốc giảm mạnh nhất ({drop(mA['ALS gốc'])} ở A, {drop(mB['ALS gốc'])} ở B) vì số ít bài "
      f"nó trúng chủ yếu là bài phổ biến; {MAIN_LABEL.lower()} giảm {drop(mA[MAIN])} và {drop(mB[MAIN])}.\n")
    pB = load("step7_params.json")["B"]["params"]
    w("**Hai mặt của bias.**\n")
    w("1. **Quy luật nghe thật nên được học.** Nghe theo album là hành vi thật; đoán đúng bài kế tiếp giữa phiên có "
      "ích cho người nghe và là nguồn chính của kết quả ở kịch bản B và C.")
    w("2. **Metric offline thưởng cho việc tái hiện bias**, nên điểm cao chưa chắc là lợi ích tương ứng cho người "
      "dùng; vì vậy kết quả được tách theo độ phổ biến của bài và theo nghệ sĩ quen hay mới.")
    w(f"3. **Cái giá là bong bóng nghệ sĩ quen.** Trên tập kiểm tra, {pct(mA[MAIN]['known_artist'], 0)} gợi ý của "
      f"{MAIN_LABEL.lower()} thuộc nghệ sĩ người dùng đã nghe, trong khi {pct(newA, 0)} (A) và {pct(newB, 0)} (B) đáp "
      f"án là nghệ sĩ mới; bài long tail chiếm {pct(mA[MAIN]['longtail_share'], 0)} và "
      f"{pct(mB[MAIN]['longtail_share'], 0)} gợi ý, so với {pct(A['targets']['longtail_share'], 0)} và "
      f"{pct(B['targets']['longtail_share'], 0)} đáp án. Nguyên nhân là thành phần ưa thích nghệ sĩ có trọng số lớn "
      f"(art_w = {pB['art_w']}) trên log(aff + 10⁻⁵), trừ khoảng {pB['art_w'] * -log(1e-5):.0f} điểm cho bài của "
      "nghệ sĩ chưa nghe. Mô hình chính được giữ nguyên; chế độ khám phá (mục 5.4) và thử nghiệm với người dùng (mục "
      "4.7) xử lý cái giá này.\n")

    # ------------------------------------------------------------------ 5.4 (second part) exploration curve
    start("explore")
    ra, rb = ex["scenarios"]["A"]["rows"], ex["scenarios"]["B"]["rows"]
    keep = lambda r, m: pct(r[f"explore_m{m}"]["ndcg@10"] / r["accurate"]["ndcg@10"], 0)
    w("Hình dưới đo trên tập validation khi giữ tối đa m bài của nghệ sĩ quen, các vị trí còn lại là bài tốt nhất "
      "của từng nghệ sĩ mới.\n")
    w("![Đường đánh đổi khám phá](results/figures/explore_curve.png)\n")
    w(f"Ở B, m = 2 vẫn giữ tỷ lệ trúng nghệ sĩ mới cao nhất với {keep(rb, 2)} NDCG@10 của chế độ chính xác; m = 7 giữ "
      f"{keep(rb, 7)}. Vì vậy ứng dụng dành 0, 3 hoặc 8 vị trí cho nghệ sĩ mới. Đánh đổi gần một nửa NDCG chỉ để trúng "
      "thêm khoảng 1% truy vấn cho thấy offline gần như không đo được giá trị khám phá do exposure bias, nên cần thử "
      "nghiệm với người dùng (mục 4.7).\n")

    # ------------------------------------------------------------------ 4.7 (first part) user study design
    start("online")
    w("**Người thử và quy trình.** Sinh viên 18–30 tuổi, không gồm thành viên nhóm, chọn 3 nghệ sĩ và 3 bài yêu "
      "thích ở biểu mẫu. Mỗi vòng, người thử chấm đủ 10 bài bằng thích (♥) hoặc không thích "
      "(⊘), nghe thử 30 giây bài chưa biết, rồi bấm **+** đưa một bài vào phiên để nhận danh sách mới; mục tiêu 10 "
      "vòng, tối thiểu 5, cuối cùng là phiếu hài lòng 4 câu.\n")
    w("**Danh sách trộn 5 + 2 + 3**, xáo ngẫu nhiên, không lộ nguồn, không lặp bài: 5 bài đầu của mô hình chính v2 "
      "từ kho 2005–2009; 2 bài kho cũ của nghệ sĩ người thử chưa biết, chọn theo nghệ sĩ tương tự và thể loại (mục "
      "3.7); 3 bài kho mới phát hành từ 2010 (mục 5.5). Ba nguồn được so sánh trong cùng người thử vì A/B testing hai "
      "nhóm thiếu lực với mẫu nhỏ (Phụ lục E).\n")
    w("**Giả thuyết H1**, chốt trước khi thu dữ liệu: ở những người thử có ít nhất 1 nghệ sĩ kho cũ trong lựa chọn ở "
      "biểu mẫu, tỷ lệ ♥ của 5 bài mô hình chính khác tỷ lệ ♥ của 2 bài nghệ sĩ mới; kiểm định hai phía, α = 0,05.\n")
    w("| Kết quả H1 | Diễn giải |")
    w("| --- | --- |")
    w("| p < 0,05, mô hình chính cao hơn | Offline phản ánh đúng; khám phá có cái giá thật, mặc định nên ưu tiên độ "
      "chính xác |")
    w("| p < 0,05, nghệ sĩ mới cao hơn | Offline đánh giá thấp khám phá (exposure bias) |")
    w("| p ≥ 0,05 và cả KTC 95% trong ±10 điểm % (từ 8 người) | Khác biệt nếu có là nhỏ; ủng hộ chế độ cân bằng 7 + 3 |")
    w("| Còn lại | Chưa đủ bằng chứng; **không** kết luận \"không khác nhau\" |\n")
    w("**Phân tích.** Hiệu tỷ lệ giữa hai nguồn tính trong từng người thử rồi lấy trung bình; kiểm định hoán vị dấu, "
      "KTC 95% bootstrap theo người thử. Tập con kiểm tra độ vững (a)–(c) và phân tích mô tả M1–M7 ở Phụ lục E.\n")

    # ------------------------------------------------------------------ appendix E (first part)
    start("online_appendix")
    oi = (lambda q: json.loads(q.read_text(encoding="utf-8")) if q.exists() else {})(RES / "online_interleave.json")
    n = (oi.get("mix") or {}).get("testers")
    w("**Mô tả nghiên cứu** theo khung \"Nghiên cứu thực nghiệm\" của bài giảng L8:\n")
    w("| Đặc trưng | Thử nghiệm của nhóm |")
    w("| --- | --- |")
    w("| Đối tượng | Sinh viên 18–30 tuổi, không gồm thành viên nhóm; mẫu thuận tiện gồm bạn bè, người quen của nhóm"
      + (f"; {n} người thử" if n else "") + " |")
    w("| Phương pháp | Thực nghiệm trong cùng người thử (within-subject): mỗi người thấy cả ba nguồn bài, trộn và xáo "
      "trong cùng danh sách |")
    w("| Bối cảnh | Hướng dẫn ngắn, thực hiện trên máy của người thử; mỗi trình duyệt nhận một mã ẩn danh tự cấp, "
      "không thu thông tin cá nhân |\n")
    w("**Cỡ mẫu.** Hiệu ứng chuẩn hóa nhỏ nhất d của hiệu theo từng người mà phép t cặp phát hiện được với xác suất "
      "80% (α = 0,05):\n")
    w("| Số người thử | 10 | 15 | 20 | 30 |")
    w("| --- | --- | --- | --- | --- |")
    w("| d nhỏ nhất | " + " | ".join(f(paired_d80(k), 2) for k in (10, 15, 20, 30)) + " |\n")
    w(f"Với A/B testing hai nhóm, mỗi nhóm 15 người cần d khoảng {f(two_group_d80(15), 2)}; so sánh cặp trên "
      "cả 30 người cần khoảng một nửa. Multi-armed bandit cần lưu lượng người dùng liên tục nên không áp dụng được. Mẫu "
      "vẫn nhỏ nên kết quả là chỉ dấu, nhất là các phân tích theo nhóm.\n")
    w("**Chi tiết thiết kế.**\n")
    w("- Mỗi bài chỉ hiển thị tên bài, nghệ sĩ, nút nghe thử và ảnh bìa lấy từ Deezer theo cùng một cách cho cả 10 "
      "bài, không có lý do gợi ý hay nhãn kho. Bài kho cũ đôi khi thiếu đoạn nghe thử hoặc ảnh bìa; điều này được ghi "
      "cho từng bài, cùng nguồn bài và việc nghệ sĩ đã biết hay chưa.")
    w("- Xáo thứ tự để ba nguồn có cùng vị trí trung bình, tránh position bias (L8 tr.7); giới hạn 2 bài mỗi nghệ sĩ ở "
      "phần mô hình chính để hạn chế bias nghe liền nhau cùng nghệ sĩ (mục 2.4), giới hạn không có trong đánh giá "
      "offline của v2.")
    w("- Không có nút bỏ qua; bài được chọn bằng + tính là ♥. Metric theo từng nguồn (L8 tr.16): tỷ lệ ♥, tỷ lệ ⊘, tỷ "
      "lệ nghe ≥ 20 giây trên đoạn nghe thử 30 giây, tỷ lệ được chọn bằng + và số vòng mỗi người hoàn thành. Bài của "
      "nghệ sĩ mới được ♥ gần với khái niệm serendipity (L8 tr.12).")
    w("- Chỉ tính bài đã chấm, vì bài chưa chấm chỉ có ở danh sách bị bỏ dở; người chưa chấm bài nào bị loại. Với "
      "không quá 16 người, kiểm định hoán vị dấu được tính chính xác trên mọi cách đổi dấu; cần ít nhất 6 người thì p "
      "mới có thể nhỏ hơn 0,05.")
    w("- Theo vòng: tỷ lệ ♥ theo số bài đã có trong phiên (0–9), bản online của mục 4.4.")
    w("- Theo nhóm người thử (L8 tr.16): theo số nghệ sĩ thuộc kho 2005–2009 trong lựa chọn ở biểu mẫu, 0, 1 hoặc từ "
      "2. Với nhóm 0 nghệ sĩ, 7 bài kho cũ chỉ dựa trên các nghệ sĩ được ánh xạ sang, gần như luôn theo thể loại, nên "
      "kết luận về mô hình chính được rút ra từ nhóm có ít nhất 1 nghệ sĩ; ứng dụng đề nghị người thử chọn ít nhất 1 "
      "nghệ sĩ nổi tiếng trước 2010 nếu có thể.\n")
    w("**Lý do chọn H1.** Offline, mô hình gợi ý 100% nghệ sĩ quen và chế độ khám phá làm giảm NDCG (mục 5.4), nhưng "
      "metric offline thưởng cho việc lặp lại thói quen (mục 4.5). Đây là phép so sánh sạch nhất: cùng kho 2005–2009, "
      "cùng một mô hình, chỉ khác ở nghệ sĩ quen hay mới. Giả thuyết và quy tắc đọc kết quả được lưu trong lịch sử "
      "phiên bản của mã nguồn trước khi thu dữ liệu và áp dụng tự động khi phân tích.\n")
    w("**Độ vững của H1:** cùng phép so trên ba tập con: (a) chỉ danh sách đầu, khi phiên còn trống và phần kho cũ chưa "
      "cạn dần; (b) chỉ bài nghe thử được; (c) mọi người thử, kể cả nhóm 0 nghệ sĩ kho cũ. Kết luận H1 chỉ vững khi cả "
      "ba tập con cho hiệu cùng chiều với kết quả chính và không tập con nào có ý nghĩa theo chiều ngược lại; các tập "
      "con ít dữ liệu hơn, nhất là (a), nên không cần có ý nghĩa riêng. Với kết luận \"khác biệt nhỏ\", không tập con "
      "nào được có ý nghĩa theo bất kỳ chiều nào.\n")
    w("**Phân tích mô tả** trên nhóm có ít nhất 1 nghệ sĩ kho cũ, có báo cáo p nhưng không dùng làm kiểm định vì nhiều "
      "phép so sánh không hiệu chỉnh:\n")
    w("- *M1. Mô hình chính so với kho mới:* độ lệch thời đại của dữ liệu. Kho mới cao hơn phản ánh giới hạn của dữ "
      "liệu 2005–2009 cộng với lợi thế quen thuộc, nổi bật, luôn nghe thử được của bài mới, không phải mô hình chọn bài "
      "kho mới tốt hơn; gần bằng thì mô hình chính bù được độ cũ của kho; mô hình chính cao hơn thì cách chấm điểm bài "
      "mới theo nghệ sĩ và thể loại còn yếu.")
    w("- *M2. Kho mới, nghệ sĩ đã biết so với chưa biết:* mức độ nghệ sĩ quyết định sự yêu thích, vốn là thành phần "
      "đóng góp lớn nhất offline (mục 4.3).")
    w("- *M3. Danh sách đầu so với các danh sách sau, theo từng nguồn:* ♥ tăng khi đã có phiên cho thấy cập nhật theo "
      "phiên có ích; chỉ phần kho cũ giảm có thể do kho cũ cạn dần; cả ba nguồn cùng giảm có thể do người thử mệt mỏi.")
    w("- *M4. Theo nhóm 0, 1, từ 2 nghệ sĩ kho cũ:* giới hạn độ phủ của dữ liệu, tức cold-start do dữ liệu chứ không "
      "do mô hình.")
    w("- *M5. ♥ mà không nghe đủ 20 giây:* tỷ lệ thích bài đã biết sẵn, cho thấy độ chênh giữa phản hồi ngầm và phản "
      "hồi trực tiếp.")
    w("- *M6. Số vòng mỗi người hoàn thành:* mức độ muốn tiếp tục sử dụng.")
    w("- *M7. Độ hài lòng tự đánh giá:* phiếu 4 câu thang 1–5 rút gọn từ ResQue (Pu, Chen & Hu, 2011): hài lòng chung, "
      "hợp gu, tìm được bài hoặc nghệ sĩ mới mình thích, muốn tiếp tục sử dụng. Báo cáo trung bình, phân bố, tỷ lệ đồng "
      "ý 4–5 theo nhóm nghệ sĩ kho cũ và tương quan Spearman giữa hài lòng chung với tỷ lệ ♥ của chính người đó; phiếu "
      "đánh giá cả danh sách trộn, không tách theo nguồn bài.\n")
    w("**Quy tắc dữ liệu định trước:** chỉ dùng danh sách của chế độ thử nghiệm; mã của thành viên nhóm đã thử trên "
      "đường dẫn thật được đưa vào danh sách loại trừ kèm lý do trước khi phân tích; chỉ tính bài đã chấm; đơn vị phân "
      "tích là người thử.\n")
    w("**Giới hạn.** Danh sách 5 + 2 + 3 không phải chế độ nào của ứng dụng, nên phép so đo mức ưa thích tương đối giữa "
      "các nguồn chứ không đo giá trị của một chế độ khi dùng riêng, cũng không đo được mô hình nào chính xác hơn hay "
      "hiệu quả lâu dài. Phép so mô hình chính với kho mới gồm cả độ lệch thời đại của kho 2005–2009 và lợi thế quen "
      "thuộc của bài mới phát hành, và không hoàn toàn mù vì người thử nhận ra thời đại qua tên bài và nghệ sĩ. Danh "
      "sách kho mới chỉ dùng nghệ sĩ và thể loại, chưa được đánh giá offline và thường gợi ý bài của chính nghệ sĩ người "
      "thử đã chọn, nên kết quả được tách theo nghệ sĩ đã biết hay chưa. Tín hiệu chỉ là ngắn hạn (L8 tr.16); có hiệu "
      "ứng mới lạ; mẫu nhỏ và thuận tiện (L8 tr.13); chỉ đo được tỷ lệ ♥, tương tự precision, không đo được recall (L8 "
      "tr.29). Ở người có ít nhất 1 nghệ sĩ kho cũ, bấm + cho bài của nghệ sĩ chỉ có ở kho mới không làm thay đổi 7 bài "
      "kho cũ, và vì không lặp bài, mỗi vòng lấy các bài xếp thấp hơn của cùng một bảng xếp hạng, nên phần kho cũ có thể "
      "kém dần theo vòng; đây là lý do có tập con (a) và M3.\n")
    return {k: "\n".join(v) for k, v in P.items()}


if __name__ == "__main__":
    fig_ips()
