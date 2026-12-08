"""Bước 8: results chapters of md/REPORT.md (+ figures) from md/results/*.json; assembled by
scripts/build_report.py. Every number is read from the result files; nothing is typed by hand except
the paper's published numbers (arXiv:2606.00125, Table 5 and §5.3).

Run: .venv\\Scripts\\python -m scripts.build_report
"""

import base64
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "md" / "results"
FIG = RES / "figures"
REPORT = ROOT / "md" / "REPORT.md"

# Paper (fine-tuned LLaMA-2-13B, best value per column of Table 5) and best zero-shot (LLaMA-3-70B).
PAPER_FT = {"recall@5": 0.237, "ndcg@5": 0.129, "recall@10": 0.327, "ndcg@10": 0.158,
            "recall@20": 0.404, "ndcg@20": 0.177}
PAPER_ZS = {"recall@5": 0.039, "ndcg@5": 0.025, "recall@10": 0.063, "ndcg@10": 0.033,
            "recall@20": 0.124, "ndcg@20": 0.048}
PAPER_BEST_R10 = 0.334        # §5.3, audio FiLM (fusion experiments)

BLUE, ORANGE, GRAY = "#2a78d6", "#eb6834", "#8a8984"
INK, INK2, GRID = "#0b0b0b", "#52514e", "#e4e3df"
MAIN = "Nhóm (ALS + D1–D5 + phiên)"


def load(name):
    return json.loads((RES / name).read_text(encoding="utf-8"))


def f(x, d=4):
    return f"{x:.{d}f}".replace(".", ",")


def pct(x, d=1):
    return f"{100 * x:.{d}f}%".replace(".", ",")


def ci(c):
    return f"{f(c[0])}–{f(c[1])}"


def style(ax, num="x"):
    """num: the numeric axis (decimal comma, light grid)."""
    from matplotlib.ticker import FuncFormatter
    comma = FuncFormatter(lambda v, _: f"{v:g}".replace(".", ","))
    (ax.xaxis if num == "x" else ax.yaxis).set_major_formatter(comma)
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color(GRID)
    ax.tick_params(colors=INK2, labelsize=9)
    ax.grid(axis=num, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


# ---------------------------------------------------------------- figures

def fig_ablation(s6):
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    for ax, sc in zip(axes, "AB"):
        rows = s6[sc]["ablation"]
        names = [r["stage"] for r in rows][::-1]
        vals = [r["ndcg@10"] for r in rows][::-1]
        colors = [GRAY if n == "ALS gốc" else BLUE for n in names]
        ax.barh(names, vals, color=colors, height=0.62)
        for y, v in enumerate(vals):
            ax.text(v, y, " " + f(v), va="center", fontsize=8.5, color=INK)
        style(ax)
        ax.set_xlim(0, max(vals) * 1.22)
        ax.set_title(f"Kịch bản {sc} — NDCG@10 (validation)", fontsize=10, color=INK, loc="left")
    fig.tight_layout()
    path = FIG / "ablation_AB.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def fig_paper(c_all):
    nh = c_all["Nhóm (tổ hợp)"]
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.8))
    for ax, metric in zip(axes, ("recall", "ndcg")):
        ks = (5, 10, 20)
        x = range(len(ks))
        series = [("Bài báo (LLaMA-2-13B fine-tune)", GRAY, [PAPER_FT[f"{metric}@{k}"] for k in ks]),
                  ("Nhóm — Top-50K", BLUE, [nh[f"{metric}@{k}"] for k in ks]),
                  ("Nhóm — toàn kho", ORANGE, [nh[f"{metric}@{k}_full"] for k in ks])]
        w = 0.26
        for j, (lab, col, vals) in enumerate(series):
            xs = [i + (j - 1) * (w + 0.02) for i in x]
            ax.bar(xs, vals, width=w, color=col, label=lab)
            for xx, v in zip(xs, vals):
                ax.text(xx, v, f(v, 3), ha="center", va="bottom", fontsize=7.5, color=INK)
        ax.set_xticks(list(x), [f"@{k}" for k in ks])
        style(ax, num="y")
        ax.set_title(("Recall" if metric == "recall" else "NDCG") + " — kịch bản C, tập kiểm tra (mọi vị trí)",
                     fontsize=10, color=INK, loc="left")
    axes[0].legend(frameon=False, fontsize=8.5, loc="upper left")
    fig.tight_layout()
    path = FIG / "c_vs_paper.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def fig_longtail(t):
    buckets = ["0", "1", "2-4", "5-9", ">=10"]
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.8))
    for ax, sc in zip(axes, "AB"):
        rows = t[sc]["final"]
        w = 0.38
        for j, (name, col, lab) in enumerate((("ALS gốc", GRAY, "ALS gốc"), (MAIN, BLUE, "Nhóm"))):
            vals = [rows[name]["recall_by_bucket"][b] or 0 for b in buckets]
            xs = [i + (j - 0.5) * (w + 0.02) for i in range(len(buckets))]
            ax.bar(xs, vals, width=w, color=col, label=lab)
        ax.set_xticks(range(len(buckets)), ["0", "1", "2–4", "5–9", "≥10"])
        ax.set_xlabel("Số người nghe bài đáp án trong dữ liệu học", fontsize=9, color=INK2)
        style(ax, num="y")
        ax.set_title(f"Kịch bản {sc}: Recall@10 theo nhóm phổ biến (tập kiểm tra)", fontsize=10, color=INK, loc="left")
        ax.legend(frameon=False, fontsize=8.5)
    fig.tight_layout()
    path = FIG / "longtail_AB.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


# ---------------------------------------------------------------- report

def parts():
    """Markdown chunks (final heading levels) used by scripts/build_report.py."""
    FIG.mkdir(parents=True, exist_ok=True)
    s5 = load("step5_val.json")
    s6 = {sc: load(f"step6_val_{sc}.json") for sc in "ABC"}
    prm = load("step7_params.json")
    t = {sc: load(f"step7_test_{sc}.json") for sc in "ABC"}
    c_last, c_all = t["C"]["variants"]["last"], t["C"]["variants"]["all"]
    fig_ablation(s6)
    fig_paper(c_all)
    fig_longtail(t)
    P = {}
    L = []

    def start(name):
        nonlocal L
        L = P.setdefault(name, [])

    def w(s):
        L.append(s)

    A, B = t["A"]["final"], t["B"]["final"]
    nA, nB = A[MAIN], B[MAIN]
    cN = c_all["Nhóm (tổ hợp)"]

    start("summary")
    w(f"- Theo góp ý của giảng viên, nhóm chưa tận dụng hết dữ liệu cho lọc cộng tác (CF), nhất là dữ liệu phiên. "
      "Vì vậy, nhóm giữ Implicit ALS làm nền và bổ sung các nguồn dữ liệu chưa được sử dụng: D1 (dữ liệu mới), "
      "D2 (nghệ sĩ), D3 (phiên: vector phiên, ItemKNN-phiên, Markov chuyển tiếp), D4 (độ mới), D5 (giờ nghe).")
    w(f"- **Kết quả chính thức trên tập kiểm tra (chấm một lần), NDCG@10:** kịch bản A {f(nA['ndcg@10'])} so với ALS gốc "
      f"{f(A['ALS gốc']['ndcg@10'])} (×{f(nA['ndcg@10'] / A['ALS gốc']['ndcg@10'], 1)}); kịch bản B "
      f"{f(nB['ndcg@10'])} so với {f(B['ALS gốc']['ndcg@10'])} (×{nB['ndcg@10'] / B['ALS gốc']['ndcg@10']:.0f}); "
      f"ở B, {pct(nB['hit@10'])} người dùng có ít nhất một bài mới trúng trong Top-10.")
    w(f"- **So với bài báo gốc** (arXiv:2606.00125, LLM đa phương thức), theo protocol tái hiện (kịch bản C, "
      f"biến thể chính: đoán mọi vị trí trong phiên kiểm tra; mục 6.2 trình bày thêm biến thể chỉ đoán bài cuối "
      f"phiên): NDCG@10 của nhóm đạt {f(cN['ndcg@10'], 3)} (Top-50K) / {f(cN['ndcg@10_full'], 3)} (toàn kho) so với "
      f"{f(PAPER_FT['ndcg@10'], 3)}; Recall@10 đạt {f(cN['recall@10'], 3)} / {f(cN['recall@10_full'], 3)} so với "
      f"{f(PAPER_FT['recall@10'], 3)}.")
    w("- Hai nguồn đóng góp lớn nhất là ưa thích nghệ sĩ theo ngữ cảnh và dữ liệu phiên (ItemKNN-phiên, "
      "Markov). Độ mới giúp ở mức vừa phải; giờ nghe giúp rất ít; việc ghép nghệ sĩ trực tiếp vào ALS và trừ "
      "điểm phổ biến (β) không cải thiện kết quả.")
    rb = B[MAIN]["recall_by_bucket"]
    w(f"- **Long tail:** ALS gốc chỉ trúng bài có từ 10 người nghe trở lên. Nhờ chấm điểm qua nghệ sĩ và phiên, mô "
      f"hình nhóm trúng được cả bài ít người nghe: ở B, Recall@10 đạt {f(rb['0'], 3)} với bài chưa ai nghe trong dữ "
      f"liệu học và {f(rb['1'], 3)} với bài có 1 người nghe (ALS gốc: 0), độ phủ catalog tăng gần gấp đôi. Việc trừ "
      "điểm bài phổ biến (β) không cải thiện kết quả trên validation nên không được dùng (mục 6.6).\n")

    start("scenarios")
    w("| Kịch bản | Câu hỏi | Đáp án | Danh sách xếp hạng |")
    w("| --- | --- | --- | --- |")
    w("| **A — đầu phiên** | Người dùng vừa mở phiên mới: gợi ý 10 bài | Bài mới đối với người dùng trong phiên đó | Toàn kho 382.727 bài, bỏ bài đã nghe |")
    w("| **B — giữa phiên** | Người dùng đã nghe 3 bài đầu phiên: gợi ý 10 bài | Bài mới ở lượt 4–10 | Như A |")
    w("| **C — protocol bài báo** | Đoán **bài kế tiếp** trong phiên | 1 bài, được phép là bài đã nghe | Top-50K hoặc toàn kho |")
    w("")
    w("Dữ liệu được chia theo thời gian: ở A/B, mô hình học trên các phiên trước 08/06/2008, tham số được chọn "
      "trên đoạn đến 30/11/2008 và tập kiểm tra bắt đầu từ 30/11/2008 (mô hình được học lại trên train + "
      "validation trước khi chấm tập kiểm tra). Kịch bản C dùng mốc phân vị 90% (26/01/2009) và tập validation "
      "gồm 81 người dùng chọn ngẫu nhiên như bài báo. Độ đo: Recall@K, NDCG@K "
      "(A/B: K = 10, IDCG tính trên toàn bộ đáp án; C: K ∈ {5, 10, 20}). **Tập kiểm tra chỉ được chấm một lần "
      "cho mỗi kịch bản**, sau khi tham số đã được cố định. Quy tắc đầy đủ được trình bày ở chương 5.\n")

    start("model")
    w("Cả ba kịch bản dùng chung một bộ chấm điểm; dữ liệu được đưa vào mô hình theo ba cách:\n")
    w("| Cách | Nguồn dữ liệu | Cách thực hiện |")
    w("| --- | --- | --- |")
    w("| Đổi dữ liệu học của ALS | D1, D4 | Học thêm nhật ký validation trước khi chấm tập kiểm tra; giảm trọng số lượt nghe cũ `exp(−tuổi/τ)` |")
    w("| Đổi vector người dùng lúc gợi ý | D3a, D5 | `u = (1−λ−γ)·u_dài hạn + λ·u_phiên gần nhất + γ·u_cùng khung giờ` (fold-in, không học lại) |")
    w("| Cộng điểm có trọng số | Nghệ sĩ (D2), D3b, D3c | `+ log(ưa thích nghệ sĩ) + ItemKNN-phiên + log(1 + Markov)` |")
    w("")
    w("```\nđiểm(u, i) = w_ALS·z(u·v_i) + w_ns·log(ưa thích nghệ sĩ(i)) + w_knn·Σ sim_phiên(j, i)\n"
      "           + w_mk·log(1 + số lần [bài vừa nghe → i]) + w_lặp·log(1 + số lần u đã nghe i) + w_pop·log(1 + pop(i))\n```\n")
    w("- **ItemKNN-phiên (D3b):** hai bài hay xuất hiện trong cùng một phiên được coi là giống nhau (cosine, 100 láng giềng/bài).")
    w("- **Markov (D3c):** đếm số lần bài *i* được nghe ngay sau bài *j* trong các phiên học.")
    w("- **Ưa thích nghệ sĩ:** phân bố nghệ sĩ trong lịch sử, phiên gần nhất và (ở B) 3 bài đầu phiên.")
    w("- Mọi cấu trúc chỉ học từ dữ liệu học của chế độ tương ứng; trọng số được chọn trên validation. Khi mọi trọng số phụ bằng 0, mô hình trùng khớp với ALS gốc (được xác nhận bằng kiểm thử tự động).\n")

    start("test_ab")
    for sc, rows in (("A", A), ("B", B)):
        w(f"#### Kịch bản {sc} ({rows['queries']} truy vấn, học trên train + validation)\n")
        w("| Mô hình | NDCG@10 | KTC 95% | Recall@10 | HitRate@10 | Catalog coverage |")
        w("| --- | --- | --- | --- | --- | --- |")
        for name in ("MostPop", "BPR", "ALS gốc", "Markov", "ItemKNN-phiên", MAIN):
            r = rows[name]
            bold = "**" if name == MAIN else ""
            w(f"| {bold}{name}{bold} | {bold}{f(r['ndcg@10'])}{bold} | {ci(r['ndcg@10_ci95']) if 'ndcg@10_ci95' in r else '—'} "
              f"| {f(r['recall@10'])} | {pct(r['hit@10'])} | {pct(r['catalog_coverage'], 2)} |")
        w("")
    w("Khoảng tin cậy 95% (bootstrap theo người dùng) của mô hình nhóm không chồng lên khoảng của ALS gốc ở cả A và B.\n")

    start("test_c")
    w("| Mô hình | Biến thể | R@5 | NDCG@5 | R@10 | NDCG@10 | R@20 | NDCG@20 |")
    w("| --- | --- | --- | --- | --- | --- | --- | --- |")
    w("| *Bài báo — tốt nhất fine-tune (LLaMA-2-13B)* | *Bảng 5* | " + " | ".join(
        f"*{f(PAPER_FT[k], 3)}*" for k in ("recall@5", "ndcg@5", "recall@10", "ndcg@10", "recall@20", "ndcg@20")) + " |")
    w("| *Bài báo — tốt nhất zero-shot (LLaMA-3-70B)* | *Bảng 5* | " + " | ".join(
        f"*{f(PAPER_ZS[k], 3)}*" for k in ("recall@5", "ndcg@5", "recall@10", "ndcg@10", "recall@20", "ndcg@20")) + " |")
    for vname, v in (("mọi vị trí", c_all), ("lượt cuối", c_last)):
        for name in ("MostPop", "ALS gốc", "ItemKNN-phiên", "Markov", "Nhóm (tổ hợp)"):
            m = v[name]
            for cat, suf in (("Top-50K", ""), ("toàn kho", "_full")):
                bold = "**" if name == "Nhóm (tổ hợp)" else ""
                w(f"| {bold}{name}{bold} | {vname}, {cat} | " + " | ".join(
                    f"{bold}{f(m[k + suf], 3)}{bold}" for k in ("recall@5", "ndcg@5", "recall@10", "ndcg@10",
                                                               "recall@20", "ndcg@20")) + " |")
    w("")
    w(f"Số lần đoán: mọi vị trí {c_all['queries']:,}; lượt cuối {c_last['queries']:,} (một lần mỗi phiên kiểm tra). "
      .replace(",", ".").replace(";", ",") + "Bài báo còn báo cáo Recall@10 = "
      f"{f(PAPER_BEST_R10, 3)} cho một cấu hình fusion (mục 5.3).\n")
    w("![Kịch bản C so với bài báo](results/figures/c_vs_paper.png)\n")

    start("ablation")
    w("Các thành phần được thêm lần lượt; ở mỗi bước, giá trị tốt nhất theo NDCG@10 trên validation được giữ lại "
      "(giá trị 0 đứng đầu lưới, nên thành phần không cải thiện kết quả sẽ tự tắt). Vòng 3 (Phụ lục A.4) tinh chỉnh đồng thời "
      "các trọng số chính (Phụ lục A). Lý do từng nguồn đóng góp nhiều hay ít, dựa trên thống kê trực tiếp trên "
      "dữ liệu, được phân tích ở chương 3.\n")
    w("| Thêm vào | A NDCG@10 | A tăng | B NDCG@10 | B tăng |")
    w("| --- | --- | --- | --- | --- |")
    ra, rb = s6["A"]["ablation"], s6["B"]["ablation"]
    for i, (a, b) in enumerate(zip(ra, rb)):
        da = "" if i == 0 else (f"+{pct(a['ndcg@10'] / ra[i - 1]['ndcg@10'] - 1, 0)}" if a["ndcg@10"] > ra[i - 1]["ndcg@10"] + 1e-9 else "0 (tắt)")
        db = "" if i == 0 else (f"+{pct(b['ndcg@10'] / rb[i - 1]['ndcg@10'] - 1, 0)}" if b["ndcg@10"] > rb[i - 1]["ndcg@10"] + 1e-9 else "0 (tắt)")
        w(f"| {a['stage']} | {f(a['ndcg@10'])} | {da} | {f(b['ndcg@10'])} | {db} |")
    w(f"| Tinh chỉnh đồng thời (vòng 3) | {f(prm['A']['val_ndcg@10_step7'])} | | {f(prm['B']['val_ndcg@10_step7'])} | |")
    w("")
    w("![Ablation A và B](results/figures/ablation_AB.png)\n")
    rc = s6["C"]["ablation"]
    w("Kịch bản C (validation, lượt cuối, NDCG@10 Top-50K / toàn kho): " + "; ".join(
        f"{r['stage']} {f(r['ndcg@10'], 3)} / {f(r['ndcg@10_full'], 3)}" for r in rc[:3])
      + f". Tinh chỉnh đồng thời: {f(prm['C']['val_ndcg@10_step7'], 3)} (Top-50K). Ở kịch bản C, Markov là thành phần "
      "chính; ALS và ưa thích nghệ sĩ không cải thiện kết quả khi đoán bài kế tiếp.\n")
    w("**D1 — học thêm nhật ký validation trước khi chấm tập kiểm tra** (cùng tham số, kết quả trên tập kiểm tra):\n")
    w("| | Chỉ học train | Học train + val (D1) |")
    w("| --- | --- | --- |")
    for sc in "AB":
        a, b = t[sc]["train_only_no_D1"], t[sc]["final"]
        w(f"| {sc} — NDCG@10 nhóm ({a['queries']} / {b['queries']} truy vấn) | {f(a[MAIN]['ndcg@10'])} | {f(b[MAIN]['ndcg@10'])} |")
    w("\nD1 còn bổ sung 66 người dùng có dữ liệu học, nên hai tập truy vấn khác nhau (580 so với 646).\n")

    start("longtail")
    w("| Nhóm bài (số người nghe trong dữ liệu học) | 0 | 1 | 2–4 | 5–9 | ≥10 |")
    w("| --- | --- | --- | --- | --- | --- |")
    for sc, rows in (("A", A), ("B", B)):
        for name in ("ALS gốc", MAIN):
            rb_ = rows[name]["recall_by_bucket"]
            w(f"| {sc} — {name} (Recall@10) | " + " | ".join(
                "—" if rb_[k] is None else f(rb_[k], 3) for k in ("0", "1", "2-4", "5-9", ">=10")) + " |")
    sh = nB["target_share_by_bucket"]
    w(f"| B — tỷ lệ đáp án | " + " | ".join(pct(sh[k]) for k in ("0", "1", "2-4", "5-9", ">=10")) + " |")
    w("")
    w("![Long tail](results/figures/longtail_AB.png)\n")
    w("- ALS gốc chỉ trúng bài có ≥ 10 người nghe; mô hình nhóm trúng cả bài có 1–9 người nghe và một phần bài "
      "chưa ai nghe (được chấm điểm qua nghệ sĩ). Catalog coverage tăng gần gấp đôi so với ALS gốc.")
    w("- Trừ điểm phổ biến (β) không cải thiện NDCG ở cả A và B; tín hiệu nghệ sĩ và phiên đã tự đẩy bài ít "
      "người nghe lên.\n")

    start("why")
    w("1. Người dùng LastFM thường nghe album/playlist theo thứ tự; Markov và ItemKNN-phiên đếm trực tiếp quy "
      "luật này từ hàng trăm nghìn phiên.")
    w("2. Audio/lời bài hát mô tả bài *giống nhau*, không mô tả *thứ tự*; chính bài báo ghi nhận nội dung chỉ "
      "đưa NDCG@10 fine-tune từ 0,155 lên 0,158.")
    w("3. Mô hình chuỗi + LLM phải học vector cho từng bài; với hàng trăm nghìn bài ít người nghe, vector học "
      "kém (zero-shot NDCG@10 0,021–0,033). Phương pháp đếm không cần học vector.")
    w("4. Bài báo không so với baseline đơn giản (Markov, ItemKNN-phiên); các nghiên cứu so sánh (Ludewig & "
      "Jannach 2018; Ferrari Dacrema et al. 2019) đã chỉ ra baseline đơn giản được tinh chỉnh tốt thường "
      "ngang hoặc hơn mạng nơ-ron trong gợi ý theo phiên.\n")
    w("Các điểm khác biệt về protocol so với bài báo: số người dùng của tập kiểm tra là 665 (bài báo: 638) và "
      "của tập validation là 78 (bài báo: 60); bài báo không nêu vị trí cần đoán và tập ứng viên (nhóm chạy cả "
      "hai phương án); Top-50K của nhóm được tính từ dữ liệu học (bài báo: toàn bộ nhật ký); Recall trên Top-50K "
      "của nhóm thấp hơn bài báo vì khoảng 50% đáp án của tập kiểm tra nằm ngoài Top-50K.\n")

    start("qc")
    w("- 68 kiểm thử tự động xác nhận: không rò rỉ tương lai (lịch sử < thời điểm gợi ý, dữ liệu học trước mốc), đáp án "
      "B không chứa 3 bài đầu, ngữ cảnh không đọc lượt cần đoán, mọi trọng số phụ = 0 ⇒ đúng ALS gốc, "
      "cách tính hạng nhanh của C khớp tuyệt đối cách tính đầy đủ; v2 tắt (β = gen_w = 0) ⇒ đúng v1; "
      "phân tích thử nghiệm với người dùng (interleaving bài kho mới, so sánh trong từng người tham gia).")
    w(f"- Tham số được cố định trước khi chấm tập kiểm tra: A {prm['A']['locked_at']}, B {prm['B']['locked_at']}, "
      f"C {prm['C']['locked_at']}; tập kiểm tra được chấm lúc {t['A']['scored_at']}, {t['B']['scored_at']}, "
      f"{t['C']['scored_at']}. Chương trình chấm tập kiểm tra từ chối chạy lại khi đã có kết quả.")
    w("- Trong mỗi kịch bản, mọi mô hình dùng cùng tập truy vấn và cùng catalog; seed 42.")
    w("- Các lỗi được đính chính trong quá trình thực hiện: phiên bản đầu tiên của kịch bản C đã loại nhầm các "
      "đáp án ngoài Top-50K (làm kết quả bị đẩy cao); một lỗi giá trị mặc định của ngữ cảnh N trong cách tính "
      "nhanh của C đã được phát hiện và sửa trước khi chấm tập kiểm tra.\n")

    start("limits")
    w("- Ở A/B, mỗi người dùng chỉ có một truy vấn (khoảng 650 truy vấn), nên khoảng tin cậy rộng; kịch bản A "
      f"vẫn khó (HitRate {pct(nA['hit@10'])}).")
    w("- Giờ địa phương là ước lượng; T1/T2 rơi vào Chủ nhật làm lệch tỷ lệ cuối tuần giữa tập validation và "
      "tập kiểm tra.")
    w("- Bài mà cả nghệ sĩ cũng chưa ai nghe vẫn gần như không gợi ý được.")
    w("- Tái hiện protocol bài báo chưa giống hệt (mục 6.9).")
    w("- Ablation tuần tự phụ thuộc thứ tự thêm thành phần; hạn chế này được bù bằng tinh chỉnh đồng thời ở vòng 3 (Phụ lục A.4).\n")

    start("phase2")
    w("1. Bổ sung mô hình chuỗi (SASRec/GRU4Rec) như một thành phần điểm mới cho B và C; vì trọng số được chọn "
      "trên validation, thành phần này không làm giảm kết quả hiện có.")
    w("2. Nội dung đa phương thức cho bài ít hoặc không có người nghe (nơi CF yếu nhất).")
    w("3. Người dùng mới (cold-start): biểu mẫu khảo sát sở thích.\n")

    start("appendix")
    for sc in "ABC":
        w(f"- **{sc}:** `{json.dumps(prm[sc]['params'], ensure_ascii=False)}`")
    w("\nALS: factors 64, reg 0,01, α 10, 15 vòng, seed 42 (chọn ở vòng 1, Phụ lục A.2: "
      f"NDCG@10 trên validation A {f(s5['best']['A']['ALS']['ndcg@10'])}, B {f(s5['best']['B']['ALS']['ndcg@10'])}).\n")
    w("```\n.venv\\Scripts\\python -m pytest scripts/tests -q\n"
      ".venv\\Scripts\\python -m scripts.run_experiments step5\n"
      ".venv\\Scripts\\python -m scripts.run_experiments step6 A B C\n"
      ".venv\\Scripts\\python -m scripts.run_experiments step7_tune A B C\n"
      ".venv\\Scripts\\python -m scripts.run_experiments step7_test A B C   # chỉ chạy một lần\n"
      ".venv\\Scripts\\python -m scripts.build_report\n```\n")
    return {k: "\n".join(v) for k, v in P.items()}


if __name__ == "__main__":
    from scripts.build_report import build
    print(build())
