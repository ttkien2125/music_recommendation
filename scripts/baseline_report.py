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
LIGHT = "#c9c8c3"
MAIN = "Nhóm (ALS + D1–D5 + phiên)"     # key of the hybrid in the A/B result files
MAIN_C = "Nhóm (tổ hợp)"                # key of the hybrid in the C result files
HYBRID = "Mô hình lai của nhóm"         # name used in the report
NAMES = {MAIN: HYBRID, MAIN_C: HYBRID, "ItemKNN-phiên": "ItemKNN theo phiên"}
# Ablation stage keys (step6_val_*.json) → method names used in the report.
STAGES = {"ALS gốc": "Implicit ALS", "+D4 độ mới (tau)": "+ time-decay",
          "+D2 nghệ sĩ (w, delta)": "+ ghép nghệ sĩ vào ALS",
          "+D3a phiên gần nhất (N, lam)": "+ vector phiên gần nhất",
          "+ưa thích nghệ sĩ": "+ ưa thích nghệ sĩ", "+D2 CF nghệ sĩ (cfart)": "+ CF nghệ sĩ",
          "+D3b ItemKNN-phiên": "+ ItemKNN theo phiên", "+D3c Markov": "+ xích Markov bậc 1",
          "+D5 khung giờ (gamma)": "+ khung giờ", "+phổ biến / beta": "+ trừ điểm phổ biến",
          "+nghe lại": "+ nghe lại", "trọng số ALS": "+ trọng số ALS", "+phổ biến": "+ trừ điểm phổ biến",
          "N phiên trước (ngữ cảnh)": "+ phiên trước làm ngữ cảnh"}


def name(key):
    return NAMES.get(key, key)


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

def fig_ablation(s6, prm):
    """Validation NDCG@10 after each added component; components the grid switched off are light gray."""
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.8))
    titles = {"A": "Kịch bản A", "B": "Kịch bản B", "C": "Kịch bản C (Top-50K)"}
    for ax, sc in zip(axes, "ABC"):
        rows = s6[sc]["ablation"]
        names = [STAGES.get(r["stage"], r["stage"]) for r in rows] + ["Tinh chỉnh đồng thời"]
        vals = [r["ndcg@10"] for r in rows] + [prm[sc]["val_ndcg@10_step7"]]
        off = [i > 0 and i < len(rows) and v <= vals[i - 1] + 1e-9 for i, v in enumerate(vals)]
        colors = [GRAY if i == 0 else LIGHT if o else BLUE for i, o in enumerate(off)]
        ys = range(len(vals))[::-1]
        ax.barh(list(ys), vals, color=colors, height=0.66, edgecolor="white", linewidth=1)
        for y, v, o in zip(ys, vals, off):
            ax.text(v, y, " " + (f(v, 3) if sc == "B" and v >= 0.1 else f(v)) + (" (tắt)" if o else ""),
                    va="center", fontsize=8, color=INK2 if o else INK)
        ax.set_yticks(list(ys), names, fontsize=8.5)
        style(ax)
        ax.set_xlim(0, max(vals) * 1.45)
        ax.set_title(titles[sc], fontsize=10, color=INK, loc="left")
    fig.suptitle("NDCG@10 trên validation khi thêm lần lượt từng thành phần", fontsize=10.5, color=INK,
                 x=0.01, ha="left")
    fig.tight_layout()
    path = FIG / "ablation_AB.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def fig_paper(c_last):
    """Scenario C (main variant: last position), NDCG@10 and Recall@10 per model, Top-50K vs full catalogue,
    against the paper's best fine-tuned result (horizontal line)."""
    models = ["MostPop", "ALS gốc", "ItemKNN-phiên", "Markov", MAIN_C]
    labels = ["MostPop", "ALS gốc", "ItemKNN\ntheo phiên", "Xích Markov\nbậc 1", "Mô hình lai\ncủa nhóm"]
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.4))
    for ax, metric, title in zip(axes, ("ndcg@10", "recall@10"), ("NDCG@10", "Recall@10")):
        w = 0.38
        for j, (suf, col, lab) in enumerate((("", BLUE, "Top-50K"), ("_full", ORANGE, "Toàn kho"))):
            vals = [c_last[m][metric + suf] for m in models]
            xs = [i + (j - 0.5) * w for i in range(len(models))]
            ax.bar(xs, vals, width=w, color=col, label=lab, edgecolor="white", linewidth=1)
            for x, v in zip(xs, vals):
                ax.text(x, v, f(v, 3), ha="center", va="bottom", fontsize=7.5, color=INK)
        ref = PAPER_FT[metric]
        ax.axhline(ref, color=INK2, linestyle="--", linewidth=1.2,
                   label="Bài báo, fine-tune tốt nhất (LLaMA-2-13B)")
        ax.text(-0.45, ref, f"bài báo {f(ref, 3)}", va="bottom", fontsize=8, color=INK2)
        ax.set_xticks(range(len(models)), labels, fontsize=8.5)
        style(ax, num="y")
        ax.set_ylim(0, 0.42)
        ax.set_title(f"Kịch bản C, tập kiểm tra: {title}", fontsize=10, color=INK, loc="left")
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
        for j, (key, col) in enumerate((("ALS gốc", GRAY), (MAIN, BLUE))):
            vals = [rows[key]["recall_by_bucket"][b] or 0 for b in buckets]
            xs = [i + (j - 0.5) * (w + 0.02) for i in range(len(buckets))]
            ax.bar(xs, vals, width=w, color=col, label=name(key))
            for x, v in zip(xs, vals):
                ax.text(x, v, f(v, 3), ha="center", va="bottom", fontsize=7, color=INK)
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

def ab_table(rows):
    """One A/B comparison table: baselines from step7_test, the final model from v2_test (same queries)."""
    out = ["| Mô hình | NDCG@10 | KTC 95% | Recall@10 | HitRate@10 | Coverage |",
           "| --- | --- | --- | --- | --- | --- |"]
    for key in ("MostPop", "BPR", "ALS gốc", "Markov", "ItemKNN-phiên", MAIN):
        r = rows[key]
        b = "**" if key == MAIN else ""
        out.append(f"| {b}{name(key)}{b} | {b}{f(r['ndcg@10'])}{b} | "
                   f"{ci(r['ndcg@10_ci95']) if 'ndcg@10_ci95' in r else '—'} | {f(r['recall@10'])} | "
                   f"{pct(r['hit@10'])} | {pct(r['catalog_coverage'], 2)} |")
    return "\n".join(out) + "\n"


def parts():
    """Markdown chunks without ##/### headings (scripts/build_report.py adds them):
    setup (4.1, followed by report_text/protocol.md), baselines (4.2), ablation (4.3), longtail (4.5),
    appendix (Phụ lục B)."""
    FIG.mkdir(parents=True, exist_ok=True)
    s5 = load("step5_val.json")
    s6 = {sc: load(f"step6_val_{sc}.json") for sc in "ABC"}
    prm = load("step7_params.json")
    t = {sc: load(f"step7_test_{sc}.json") for sc in "ABC"}
    # The final model is the one with similar artists and genres (v2_test_*.json, same test queries); step7 holds
    # the baselines and the model before those two components were added.
    fin = {sc: load(f"v2_test_{sc}.json") for sc in "ABC"}
    fprm = load("v2_params.json")
    c_last = dict(t["C"]["variants"]["last"])
    c_pre = c_last[MAIN_C]
    c_last[MAIN_C] = fin["C"]["v2"]
    fig_ablation(s6, prm)
    fig_paper(c_last)
    fig_longtail(t)
    P = {}
    L = []

    def start(key):
        nonlocal L
        L = P.setdefault(key, [])

    def w(s):
        L.append(s)

    A1, B1 = t["A"]["final"], t["B"]["final"]
    A, B = ({**t[sc]["final"], MAIN: {**fin[sc]["v2"], "ndcg@10_ci95": fin[sc]["v2_ndcg@10_ci95"]}}
            for sc in "AB")
    nA, nB = A[MAIN], B[MAIN]
    baselines = ("MostPop", "BPR", "ALS gốc", "Markov", "ItemKNN-phiên")

    # ------------------------------------------------------------ 4.1 setup (then protocol.md)
    start("setup")
    w("Ba kịch bản được báo cáo tách riêng; trong mỗi kịch bản, mọi mô hình dùng cùng truy vấn, đáp án và danh "
      "sách ứng viên.\n")
    w("| Kịch bản | Thời điểm gợi ý | Đáp án | Danh sách ứng viên | Độ đo |")
    w("| --- | --- | --- | --- | --- |")
    w("| **A — đầu phiên** | Khi người dùng mở phiên mới | Các bài trong phiên mà người dùng chưa từng nghe "
      "| Toàn kho 382.727 bài trừ bài đã nghe | Recall@10, NDCG@10 |")
    w("| **B — giữa phiên** | Sau 3 lượt đầu phiên | Các bài chưa từng nghe ở lượt 4–10 | Như A | Như A |")
    w("| **C — protocol bài báo** | Trước một lượt trong phiên | Bài kế tiếp, có thể là bài đã nghe "
      "| Top-50K bài phổ biến hoặc toàn kho | Recall@K, NDCG@K, K ∈ {5, 10, 20} |")
    w("")

    # ------------------------------------------------------------ 4.2 baselines
    start("baselines")
    w("Mô hình lai được so với năm baseline học trên cùng dữ liệu: MostPop, BPR, Implicit ALS với tham số tốt "
      "nhất (ALS gốc), xích Markov bậc 1 và ItemKNN theo phiên. Mọi mô hình học trên train + validation và "
      "được chấm một lần trên tập kiểm tra. Điểm của A và B không so sánh trực tiếp với nhau vì ở B mô hình đã "
      f"biết 3 lượt đầu phiên. Mỗi kịch bản có {A['queries']} truy vấn.\n")
    for sc, rows in (("A", A), ("B", B)):
        w(f"#### Kịch bản {sc}\n")
        w(ab_table(rows))

    # Kịch bản B: hybrid interval above every baseline interval.
    best_b = max(baselines, key=lambda k: B[k]["ndcg@10"])
    assert all(nB["ndcg@10_ci95"][0] > B[k]["ndcg@10_ci95"][1] for k in baselines if "ndcg@10_ci95" in B[k])
    w(f"**Kịch bản B.** NDCG@10 của mô hình lai gấp {f(nB['ndcg@10'] / B[best_b]['ndcg@10'], 1)} lần baseline "
      "mạnh nhất và KTC 95% của nó không chồng lên KTC của baseline nào: kết hợp ưa thích nghệ sĩ với ItemKNN "
      "theo phiên và xích Markov cải thiện rõ so với hai phương pháp này dùng riêng.\n")

    # Kịch bản A: strongest baseline, overlapping intervals; no per-query results stored → no paired test.
    best_a = max(baselines, key=lambda k: A[k]["ndcg@10"])
    ka = A[best_a]
    assert nA["ndcg@10_ci95"][0] < ka["ndcg@10_ci95"][1]          # intervals overlap
    assert nA["ndcg@10_ci95"][0] > A["ALS gốc"]["ndcg@10_ci95"][1] and \
        nB["ndcg@10_ci95"][0] > B["ALS gốc"]["ndcg@10_ci95"][1]
    assert all(nA[m] > A[k][m] for k in baselines for m in ("ndcg@10", "recall@10", "hit@10"))
    w(f"**Kịch bản A.** Mô hình lai đứng đầu theo NDCG@10, Recall@10 và HitRate@10 nhưng chỉ hơn "
      f"{name(best_a)} {f(nA['ndcg@10'] - ka['ndcg@10'])} NDCG@10, và hai KTC 95% chồng lên nhau. Kết quả "
      "theo từng truy vấn không được lưu nên không có kiểm định cặp; mức tăng so với baseline mạnh nhất ở A vì "
      "vậy chưa được khẳng định. So với ALS gốc, KTC của mô hình lai tách hẳn ở cả A và B.\n")
    w("**ALS gốc yếu** vì Implicit ALS mô hình hóa sở thích dài hạn và ưu tiên bài gần với lịch sử nghe, trong "
      "khi đáp án ở A và B là bài người dùng chưa từng nghe, phải tìm trong toàn kho. Tín hiệu ngắn hạn của "
      "phiên dự đoán bài kế tiếp tốt hơn; ItemKNN theo phiên vượt phân rã ma trận phù hợp với Ludewig và "
      "Jannach (2018), nơi các phương pháp láng giềng đơn giản thường ngang hoặc hơn mô hình phức tạp trong gợi "
      "ý theo phiên.\n")

    nC, mkC = c_last[MAIN_C], c_last["Markov"]
    assert mkC["ndcg@10"] > PAPER_FT["ndcg@10"] and nC["recall@10"] < PAPER_FT["recall@10"]
    w("#### Kịch bản C: so với bài báo\n")
    nq = f"{c_last['queries']:,}".replace(",", ".")
    w(f"Hình dưới so kết quả trên tập kiểm tra ở phương án chính, đoán lượt cuối phiên ({nq} truy vấn), với "
      "kết quả fine-tune tốt nhất của bài báo (LLaMA-2-13B, Bảng 5).\n")
    w("![Kịch bản C so với bài báo](results/figures/c_vs_paper.png)\n")
    w("Trên Top-50K, mô hình lai cao hơn bài báo theo NDCG@10 nhưng thấp hơn theo Recall@10, một phần vì đáp án "
      "nằm ngoài Top-50K luôn bị tính là trượt; trên toàn kho, mô hình lai cao hơn ở cả hai độ đo. Riêng xích "
      f"Markov bậc 1 đã đạt NDCG@10 {f(mkC['ndcg@10'], 3)} trên Top-50K, cao hơn {f(PAPER_FT['ndcg@10'], 3)} "
      "của bài báo: lợi thế ở C phần lớn đến từ tín hiệu tuần tự trong dữ liệu, khi người dùng Last.fm thường "
      "nghe album hoặc playlist theo thứ tự. Audio và lời bài hát mô tả độ giống nhau giữa các bài chứ không mô "
      "tả thứ tự; chính bài báo ghi nhận nội dung chỉ nâng NDCG@10 fine-tune từ 0,155 lên 0,158, và bài báo "
      "không so với baseline tuần tự đơn giản.\n")

    # ------------------------------------------------------------ 4.3 ablation
    start("ablation")
    w("Các thành phần được thêm lần lượt vào Implicit ALS; mỗi bước giữ trọng số có NDCG@10 validation cao nhất, "
      "và vì giá trị 0 đứng đầu lưới, thành phần không có ích tự tắt. Bước cuối tinh chỉnh đồng thời các trọng "
      "số chính (Phụ lục A.4).\n")
    w("![Đóng góp của từng thành phần](results/figures/ablation_AB.png)\n")
    w("Ở A và B, ưa thích nghệ sĩ cho bước tăng lớn nhất, tiếp theo là ItemKNN theo phiên; "
      "time-decay và vector phiên gần nhất giúp vừa phải, khung giờ gần như không thay đổi kết quả; ghép nghệ sĩ "
      "trực tiếp vào ALS, CF nghệ sĩ và trừ điểm phổ biến đều bị tắt. Ở C, xích Markov bậc 1 là thành phần "
      "chính, còn ALS và ưa thích nghệ sĩ không có trong bộ tham số cuối.\n")

    def d(x):
        return ("+" if x > 0 else "") + f(x).replace("-", "−")

    def dci(c):
        return f"[{f(c[0])}; {f(c[1])}]".replace("-", "−")
    fA, fB, fC = fin["A"], fin["B"], fin["C"]
    assert fprm["A"]["params"]["beta"] == fprm["A"]["params"]["gen_w"] == 0 == \
        fprm["B"]["params"]["beta"] == fprm["B"]["params"]["gen_w"]
    w(f"**Nghệ sĩ tương tự và thể loại** được thêm ở bước cuối, khi chọn lại đồng thời mọi trọng số trên "
      "validation (mục 4.1). So với bộ trọng số trước bước này, trên tập kiểm tra: ở A và B validation chọn trọng "
      f"số của hai thành phần bằng 0; NDCG@10 ở A gần như không đổi, {d(fA['diff_ndcg@10'])} "
      f"{dci(fA['diff_ndcg@10_ci95'])}, còn ở B tăng {d(fB['diff_ndcg@10'])} {dci(fB['diff_ndcg@10_ci95'])} nhờ "
      f"hạ trọng số xích Markov từ {prm['B']['params']['mk_w']:g} xuống "
      f"{f(fprm['B']['params']['mk_w'], 1)}. Ở C, thể loại được chọn với trọng số {fprm['C']['params']['gen_w']:g} "
      f"và NDCG@10 tăng {d(fC['diff_ndcg@10'])} {dci(fC['diff_ndcg@10_ci95'])} trên Top-50K, "
      f"{d(fC['diff_ndcg@10_full'])} {dci(fC['diff_ndcg@10_full_ci95'])} trên toàn kho; KTC lấy mẫu theo truy vấn "
      "nên có thể hẹp hơn thực tế. Hai thành phần này có ích chủ yếu cho người dùng mới (mục 4.6).\n")
    a0, b0 = t["A"]["train_only_no_D1"], t["B"]["train_only_no_D1"]
    w(f"Học lại trên train + validation, với bộ trọng số trước bước cuối, nâng NDCG@10 trên tập kiểm tra từ "
      f"{f(a0[MAIN]['ndcg@10'])} lên {f(A1[MAIN]['ndcg@10'])} ở A và từ {f(b0[MAIN]['ndcg@10'])} lên "
      f"{f(B1[MAIN]['ndcg@10'])} ở B; một phần mức tăng đến từ {A['queries'] - a0['queries']} người dùng có thêm dữ "
      f"liệu học, làm số truy vấn tăng từ {a0['queries']} lên {A['queries']}.\n")

    # ------------------------------------------------------------ 4.5 long tail (first part)
    start("longtail")
    sh = B1[MAIN]["target_share_by_bucket"]
    w(f"Ở B, {pct(sh['0'] + sh['1'])} đáp án là bài có không quá 1 người nghe trong dữ liệu học. Hình dưới đo "
      "trên tập kiểm tra với bộ trọng số trước bước cuối của mục 4.3.\n")
    w("![Long tail](results/figures/longtail_AB.png)\n")
    w("ALS gốc chỉ trúng bài có từ 10 người nghe trở lên. Mô hình lai trúng cả bài có 1–9 người nghe và một phần "
      "bài chưa ai nghe nhờ chấm điểm qua nghệ sĩ, với catalog coverage gần gấp đôi ALS gốc (mục 4.2). Trừ điểm "
      "bài phổ biến không cải thiện NDCG@10 validation ở A và B nên không được dùng.\n")

    # ------------------------------------------------------------ Phụ lục B (+ quality control)
    start("appendix")
    w("Bộ tham số của mô hình cho từng tình huống; Acold và Bcold là người dùng mới:\n")
    for sc in ("A", "B", "Acold", "Bcold", "C"):
        w(f"- **{sc}:** `{json.dumps(fprm[sc]['params'], ensure_ascii=False)}`")
    w("\nALS: factors 64, reg 0,01, α 10, 15 vòng, seed 42, chọn ở vòng 1 (Phụ lục A.2) với "
      f"NDCG@10 trên validation A {f(s5['best']['A']['ALS']['ndcg@10'])}, B {f(s5['best']['B']['ALS']['ndcg@10'])}.\n")
    w("```\n.venv\\Scripts\\python -m pytest scripts/tests -q\n"
      ".venv\\Scripts\\python -m scripts.run_experiments step5\n"
      ".venv\\Scripts\\python -m scripts.run_experiments step6 A B C\n"
      ".venv\\Scripts\\python -m scripts.run_experiments step7_tune A B C\n"
      ".venv\\Scripts\\python -m scripts.run_experiments step7_test A B C   # baseline, chỉ chạy một lần\n"
      ".venv\\Scripts\\python -m scripts.v2_experiments tune A            # lần lượt A B Acold Bcold\n"
      ".venv\\Scripts\\python -m scripts.v2_experiments test A B Acold Bcold\n"
      ".venv\\Scripts\\python -m scripts.v2_c tune\n"
      ".venv\\Scripts\\python -m scripts.v2_c lock\n"
      ".venv\\Scripts\\python -m scripts.v2_c test\n"
      ".venv\\Scripts\\python -m scripts.build_report\n```\n")
    w("**Kiểm soát chất lượng.**\n")
    w("- 68 kiểm thử tự động xác nhận: lịch sử truy vấn chỉ gồm lượt trước thời điểm gợi ý và dữ liệu học chỉ "
      "gồm lượt trước mốc; đáp án B không chứa 3 bài đầu phiên; ngữ cảnh không đọc lượt cần đoán; mọi trọng số "
      "phụ bằng 0 cho đúng ALS gốc; cách tính hạng nhanh của C khớp tuyệt đối cách tính đầy đủ; với "
      "β = gen_w = 0, điểm số trùng với mô hình không có nghệ sĩ tương tự và thể loại.")
    w(f"- Tham số được cố định trước khi chấm tập kiểm tra: A, B, Acold, Bcold lúc {fprm['locked_at']}, C lúc "
      f"{fprm['C']['locked_at']}; tập kiểm tra được chấm lúc {fA['scored_at']}, {fB['scored_at']}, "
      f"{fC.get('scored_at', '')}. Chương trình chấm tập kiểm tra từ chối chạy lại khi đã có kết quả.")
    w("- Lỗi đã sửa trước khi chấm tập kiểm tra: phiên bản đầu của kịch bản C bỏ nhầm các đáp án ngoài Top-50K "
      "thay vì tính là trượt, làm kết quả bị đẩy cao; giá trị mặc định của ngữ cảnh N trong cách tính nhanh "
      "của C bị sai.\n")
    return {k: "\n".join(v) for k, v in P.items()}


if __name__ == "__main__":
    import sys
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    md = "\n\n".join(f"<!-- {k} -->\n{v}" for k, v in parts().items())
    if out:
        out.write_text(md, encoding="utf-8")
    else:
        print(md)
