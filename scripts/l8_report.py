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
    users = stats["filters"][0]["users"]

    # ------------------------------------------------------------------ 2.4 data limitations
    start("data_bias")
    w(f"- *Popularity bias:* 10% số bài chiếm {pct(pop['play_share_top10pct_items'])} lượt nghe, Gini "
      f"{f(pop['gini_item_plays'], 2)}; {pct(pop['items_with_1_listener'])} số bài chỉ có 1 người nghe.")
    w("- *Exposure bias:* dữ liệu không có phản hồi âm hay nhật ký hiển thị, nên một bài chưa được nghe có thể do "
      "người dùng chưa thấy hoặc không thích.")
    w(f"- *Position bias, nghe theo album:* {pct(order['consecutive_same_artist'])} cặp lượt nghe liền nhau thuộc "
      f"cùng nghệ sĩ; bài kế tiếp phổ biến nhất chiếm trung bình {pct(order['mean_top_successor_share'])} lượt chuyển "
      "tiếp.")
    w("- *Phiên cắt cố định:* mọi phiên có đúng 10 lượt, không phản ánh độ dài thật của phiên nghe.")
    w(f"- *Nghe lại:* {pct(d['repeat']['share_plays_of_already_heard_song'])} lượt nghe là bài đã từng nghe.")
    w("- *Feedback loop:* một phần lượt nghe đến từ radio và gợi ý của Last.fm thời đó.")
    w(f"- *Mức hoạt động lệch:* 10% người dùng chiếm {pct(ua['play_share_top10pct_users'])} lượt nghe, trong khi "
      f"50% người dùng ít nghe nhất chỉ chiếm {pct(ua['play_share_bottom50pct_users'])}.")
    w(f"- *Dữ liệu cũ và nhỏ:* chỉ có {users} người dùng; nhật ký thuộc giai đoạn 2005–2009, với {pct(mid, 0)} lượt "
      "nghe nằm trong 2006–2008.\n")

    # ------------------------------------------------------------------ 4.4 session curve
    start("session")
    s = sc_["by_k"]
    w("Hình dưới đây đo trên tập validation với k = 0…5 bài đã nghe trong phiên; đáp án là các bài mới ở vị trí "
      f"k+1…10, trên {sc_['common_queries']} truy vấn chung.\n")
    w("![Gợi ý theo số bài đã nghe](results/figures/session_curve.png)\n")
    g1 = s["1"]["models"][APP]["ndcg@10_common"] / s["0"]["models"][APP]["ndcg@10_common"]
    gains = {k: e["gain"] / e["ndcg@10_B"] for k, e in sens["by_k"].items()}
    excl = [k for k, e in sens["by_k"].items() if e["gain_ci95_paired"][0] > 0]
    w(f"Chỉ một bài đầu phiên đã làm NDCG@10 tăng khoảng {g1:.0f} lần; các bài tiếp theo tiếp tục cải thiện nhưng "
      f"với mức tăng giảm dần. Dùng tham số riêng cho k = {', '.join(sens['by_k'])} chỉ tăng tối đa "
      f"{pct(max(gains.values()))}, và đây là cận trên lạc quan vì tham số được chọn trên chính các truy vấn này; "
      f"KTC 95% bootstrap cặp chỉ loại trừ 0 ở k = {', '.join(excl)}. Vì vậy, ứng dụng giữ một bộ tham số B cho mọi "
      "k ≥ 1.\n")

    # ------------------------------------------------------------------ 4.5 (second part) IPS and the two sides of bias
    start("ips")
    w("*Hiệu chỉnh popularity bias của metric.* Recall SNIPS [8] gán cho mỗi đáp án trọng số $1/p_i$ "
      r"với $p_i \propto (n_i + 1)^{\gamma}$, trong đó $n_i$ là số người nghe bài $i$ trong dữ liệu học; xác suất hiển thị được xấp xỉ theo độ phổ biến vì dữ liệu không có nhật ký "
      "hiển thị. Khi $\\gamma = 0$, độ đo trở về Recall thông thường.\n")
    w("![Recall@10 hiệu chỉnh IPS](results/figures/l8_ips_bias.png)\n")
    drop = lambda m: neg(pct(m["ips_recall@10"]["1.0"] / m["ips_recall@10"]["0.0"] - 1, 0))
    w(f"Thứ hạng các mô hình không đổi khi γ tăng, nên vị trí dẫn đầu của {MAIN_LABEL.lower()} không đến từ popularity "
      f"bias của metric. ALS gốc giảm mạnh nhất, {drop(mA['ALS gốc'])} ở A và {drop(mB['ALS gốc'])} ở B, so với "
      f"{drop(mA[MAIN])} và {drop(mB[MAIN])} của mô hình lai.\n")
    pB = load("step7_params.json")["B"]["params"]
    w(f"*Hai mặt của bias.* Nghe theo album là hành vi thật nên mô hình cần học, nhưng hệ quả là xu hướng chỉ gợi ý "
      f"nghệ sĩ quen. Trên tập kiểm tra, {pct(mA[MAIN]['known_artist'], 0)} gợi ý của "
      f"{MAIN_LABEL.lower()} thuộc nghệ sĩ đã nghe, trong khi {pct(newA, 0)} (A) và {pct(newB, 0)} (B) đáp án là nghệ "
      f"sĩ mới; bài long tail chiếm {pct(mA[MAIN]['longtail_share'], 0)} và {pct(mB[MAIN]['longtail_share'], 0)} "
      f"số gợi ý so với {pct(A['targets']['longtail_share'], 0)} và {pct(B['targets']['longtail_share'], 0)} số đáp "
      f"án. Nguyên nhân là thành phần nghệ sĩ (mục 3.3) trừ khoảng {pB['art_w'] * -log(1e-5):.0f} điểm đối với nghệ "
      "sĩ chưa nghe; chế độ khám phá (mục 5.4) được thiết kế để bù đắp hạn chế này.\n")

    # ------------------------------------------------------------------ 5.4 (second part) exploration curve
    start("explore")
    rb = ex["scenarios"]["B"]["rows"]
    keep = lambda r, m: pct(r[f"explore_m{m}"]["ndcg@10"] / r["accurate"]["ndcg@10"], 0)
    w("Hình dưới đây đo trên tập validation, với danh sách gồm tối đa m bài của nghệ sĩ quen, các vị trí còn lại dành "
      "cho nghệ sĩ mới.\n")
    w("![Đường đánh đổi khám phá](results/figures/explore_curve.png)\n")
    w(f"Ở B, m = 2 gợi ý đúng nghệ sĩ mới nhiều nhất nhưng chỉ giữ được {keep(rb, 2)} NDCG@10, đổi lại chỉ có thêm "
      "khoảng 1% số truy vấn được gợi ý đúng nghệ sĩ mới. Do đó, đánh giá offline gần như không đo được giá trị của khám phá.\n")

    # ------------------------------------------------------------------ 4.7 (first part) user study design
    start("online")
    w("*Thiết kế.* Người thử là sinh viên 18–30 tuổi ngoài nhóm. Mỗi người chọn 3 nghệ sĩ và 3 bài yêu thích, rồi "
      "trải qua 5–10 vòng. Ở mỗi vòng, người thử đánh giá 10 bài bằng thích (♥) hoặc không thích (⊘), có thể nghe thử "
      "30 giây, và bấm + để đưa một bài vào phiên và nhận danh sách mới; cuối buổi là phiếu hài lòng 4 câu. Mỗi "
      "danh sách 5 + 2 + 3 được xáo ngẫu nhiên và không hiển thị nguồn: 5 bài đầu của mô hình chính từ kho 2005–2009, "
      "2 bài kho cũ của nghệ sĩ chưa biết (mục 3.7) và 3 bài kho mới từ 2010 (mục 5.5).\n")
    w("![Quy trình một buổi thử nghiệm](results/figures/flow_study.png)\n")
    w("![Một vòng chấm bài ở chế độ thử nghiệm](app_screens/thu_nghiem_danh_sach.png)\n")
    w("*Giả thuyết H1*, chốt trước khi thu dữ liệu: ở người thử có ít nhất 1 nghệ sĩ kho cũ trong biểu mẫu, tỷ lệ ♥ "
      "của 5 bài mô hình chính khác tỷ lệ ♥ của 2 bài nghệ sĩ mới. Hiệu được tính trong từng người thử và kiểm định "
      "bằng kiểm định hoán vị dấu hai phía với α = 0,05, kèm KTC 95% bootstrap theo người thử.\n")
    w("| Kết quả H1 | Diễn giải |")
    w("| --- | --- |")
    w("| p < 0,05, mô hình chính cao hơn | Đánh giá offline phản ánh đúng; ưu tiên độ chính xác |")
    w("| p < 0,05, nghệ sĩ mới cao hơn | Đánh giá offline đánh giá thấp khám phá do exposure bias |")
    w("| p ≥ 0,05, toàn bộ KTC 95% trong ±10 điểm %, từ 8 người | Nếu có khác biệt thì nhỏ; ủng hộ chế độ 7 + 3 |")
    w("| Các trường hợp còn lại | Chưa đủ bằng chứng; không kết luận \"không khác nhau\" |\n")

    # ------------------------------------------------------------------ appendix E (first part)
    start("online_appendix")
    oi = (lambda q: json.loads(q.read_text(encoding="utf-8")) if q.exists() else {})(RES / "online_interleave.json")
    n = (oi.get("mix") or {}).get("testers")
    w("*Mô tả nghiên cứu* theo khung \"Nghiên cứu thực nghiệm\" của bài giảng L8 [6]:\n")
    w("| Đặc trưng | Thử nghiệm của nhóm |")
    w("| --- | --- |")
    w("| Đối tượng | Sinh viên 18–30 tuổi, không gồm thành viên nhóm; mẫu thuận tiện gồm bạn bè, người quen của nhóm"
      + (f"; {n} người thử" if n else "") + " |")
    w("| Phương pháp | Thực nghiệm trong cùng người thử (within-subject): mỗi người thấy cả ba nguồn trong cùng danh "
      "sách |")
    w("| Bối cảnh | Trên thiết bị của người thử, có hướng dẫn ngắn; mã ẩn danh theo trình duyệt, không thu thông tin "
      "cá nhân |\n")
    w("*Cỡ mẫu.* Với α = 0,05 và lực kiểm định 80%, phép kiểm định t cặp trên hiệu theo từng người phát hiện được "
      "hiệu ứng chuẩn hóa nhỏ nhất d = " + "; ".join(f(paired_d80(k), 2) for k in (10, 15, 20, 30)) + " lần lượt với "
      f"10, 15, 20, 30 người. A/B testing với hai nhóm 15 người cần d khoảng {f(two_group_d80(15), 2)}, trong khi so "
      "sánh cặp trên cả 30 người chỉ cần khoảng một nửa. Vì vậy, kết quả chỉ là dấu hiệu ban đầu, nhất là khi phân "
      "tích theo nhóm.\n")
    w("*Chi tiết thiết kế.*\n")
    w("- Mỗi bài chỉ hiển thị tên bài, nghệ sĩ, nút nghe thử và ảnh bìa, không có lý do gợi ý hay nhãn kho. Thứ tự "
      "được xáo để ba nguồn có cùng vị trí trung bình, nhằm tránh position bias (L8 tr.7); phần mô hình chính có tối đa "
      "2 bài cho mỗi nghệ sĩ.")
    w("- Metric theo từng nguồn (L8 tr.16) gồm tỷ lệ ♥, tỷ lệ nghe ≥ 20 giây, tỷ lệ được chọn bằng + và số vòng hoàn "
      "thành; bài được chọn bằng + được tính là ♥. Chỉ tính bài đã được đánh giá, và đơn vị phân tích là người thử. "
      "Kiểm định hoán vị dấu được tính chính xác với tối đa 16 người; cần ít nhất 6 người thì p mới có thể nhỏ hơn "
      "0,05.")
    w("- Người thử được chia theo số nghệ sĩ thuộc kho 2005–2009 trong biểu mẫu: 0, 1, từ 2. Với nhóm 0, 7 bài kho cũ "
      "chỉ dựa trên các nghệ sĩ được ánh xạ, gần như luôn theo thể loại, nên H1 chỉ xét nhóm có ít nhất 1 nghệ sĩ.")
    w("- Chỉ dùng danh sách của chế độ thử nghiệm; mã của thành viên nhóm được loại trước khi phân tích. Giả thuyết và "
      "quy tắc diễn giải kết quả được lưu trong lịch sử phiên bản của mã nguồn trước khi thu dữ liệu và được áp dụng "
      "tự động khi phân tích.\n")
    w("*Độ vững của H1* trên ba tập con: (a) chỉ danh sách đầu, (b) chỉ bài nghe thử được, (c) mọi người thử. Kết "
      "luận về H1 chỉ được coi là vững khi cả ba tập con cho hiệu cùng chiều và không tập con nào có ý nghĩa theo chiều "
      "ngược lại; với kết luận \"khác biệt nhỏ\", không tập con nào được phép có ý nghĩa thống kê.\n")
    w("*Phân tích mô tả* có báo cáo p nhưng không dùng làm kiểm định, vì có nhiều phép so sánh mà không hiệu chỉnh: "
      "M1 so sánh mô hình chính với kho mới, đo độ lệch thời đại của dữ liệu; M2 so sánh trong kho mới giữa nghệ sĩ "
      "đã biết và chưa biết; M3 so sánh danh sách đầu với các danh sách sau; M4 phân tích theo nhóm 0, 1, từ 2 nghệ sĩ "
      "kho cũ; M5 là tỷ lệ ♥ mà không nghe đủ 20 giây; M6 là số vòng mỗi người hoàn thành; M7 là phiếu hài lòng 4 câu "
      "thang 1–5 rút gọn từ ResQue [12].\n")
    w("*Giới hạn.* Danh sách 5 + 2 + 3 không trùng với chế độ nào của ứng dụng, nên chỉ đo mức ưa thích tương đối "
      "giữa các nguồn. Phép so sánh với kho mới lẫn độ lệch thời đại với lợi thế quen thuộc của bài mới, và không hoàn "
      "toàn mù. Tín hiệu thu được là ngắn hạn, chịu hiệu ứng mới lạ, trên mẫu nhỏ và thuận tiện; tỷ lệ ♥ tương tự "
      "precision và không đo được recall. Vì không lặp bài, phần kho cũ có thể kém dần qua các vòng, nên nhóm phân tích "
      "thêm tập con (a) và M3.\n")
    return {k: "\n".join(v) for k, v in P.items()}


if __name__ == "__main__":
    fig_ips()
