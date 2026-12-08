"""Parameter selection, step by step → chapter 6 of md/REPORT.md (figures select_*.png).

Reads md/results/step5_val.json, step6_val_{A,B,C}.json, step7_grid_{A,B,C}.json, step7_params.json,
sensitivity_factors.json. Every value is validation (test is never used to choose anything).

Run: .venv\\Scripts\\python -m scripts.build_report
"""

import base64
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "md" / "results"
FIG = RES / "figures"
OUT = ROOT / "md" / "REPORT.md"
BLUE, ORANGE, GRAY, INK, INK2, GRID = "#2a78d6", "#eb6834", "#8a8984", "#0b0b0b", "#52514e", "#e4e3df"

NAMES = {
    "factors": "số chiều ALS", "reg": "điều chuẩn ALS", "alpha": "α (độ tin cậy ALS)", "tau": "τ độ mới (ngày, D4)",
    "w_artist": "w ghép nghệ sĩ vào ALS (D2)", "delta": "δ chấm bài qua vector nghệ sĩ (D2)",
    "N": "N phiên gần nhất (D3a)", "lam": "λ trộn vector phiên (D3a)", "art_w": "trọng số ưa thích nghệ sĩ",
    "art_recent": "nghệ sĩ phiên trước", "art_prefix": "nghệ sĩ 3 bài đầu phiên", "als_w": "trọng số ALS",
    "cfart_w": "CF nghệ sĩ (D2)", "knn_w": "ItemKNN-phiên (D3b)", "mk_w": "Markov (D3c)", "gamma": "γ khung giờ (D5)",
    "pop_w": "phổ biến (âm = β long tail)", "rep_w": "nghe lại (chỉ C)",
}


def load(name):
    p = RES / name
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def f(x, d=4):
    return "—" if x is None else f"{x:.{d}f}".replace(".", ",")


def v(x):
    if x is None:
        return "∞"
    if isinstance(x, float) and x.is_integer():
        x = int(x)
    return str(x).replace(".", ",")


def fmt_params(p):
    return ", ".join(f"{k} = {v(val)}" for k, val in p.items()) if p else "(mặc định)"


def style(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color(GRID)
    ax.tick_params(colors=INK2, labelsize=9)


def heat(ax, pv, title, fmt=lambda x: f(x, 4)):
    vals = pv.values.astype(float)
    ax.imshow(vals, cmap="Blues", aspect="auto", vmin=np.nanmin(vals) * 0.9, vmax=np.nanmax(vals))
    ax.set_xticks(range(pv.shape[1]), [v(c) for c in pv.columns])
    ax.set_yticks(range(pv.shape[0]), [v(r) for r in pv.index])
    ax.set_xlabel(NAMES.get(pv.columns.name, pv.columns.name), fontsize=9, color=INK2)
    ax.set_ylabel(NAMES.get(pv.index.name, pv.index.name), fontsize=9, color=INK2)
    hi = np.nanmax(vals)
    for i in range(vals.shape[0]):
        for j in range(vals.shape[1]):
            if np.isnan(vals[i, j]):
                continue
            dark = vals[i, j] > np.nanmin(vals) + 0.6 * (hi - np.nanmin(vals))
            ax.text(j, i, fmt(vals[i, j]), ha="center", va="center", fontsize=8,
                    color="white" if dark else INK, fontweight="bold" if vals[i, j] == hi else "normal")
    ax.set_title(title, fontsize=10, color=INK, loc="left")
    style(ax)


def save(fig, name):
    fig.tight_layout()
    p = FIG / name
    fig.savefig(p, dpi=150)
    plt.close(fig)
    return f"results/figures/{name}"


# ---------------------------------------------------------------- sections

def section_step5(w, s5):
    runs = s5["runs"]
    als = pd.DataFrame([{**r["params"], "A": r["A"]["ndcg@10"], "B": r["B"]["ndcg@10"],
                         "A_rec": r["A"]["recall@10"], "B_rec": r["B"]["recall@10"], "fit_s": r["fit_seconds"]}
                        for r in runs if r["model"] == "ALS"])
    bpr = pd.DataFrame([{**r["params"], "A": r["A"]["ndcg@10"], "B": r["B"]["ndcg@10"]}
                        for r in runs if r["model"] == "BPR"])
    mp = next(r for r in runs if r["model"] == "MostPop")
    w("## Vòng 1 — Tham số ALS gốc (grid search đầy đủ)\n")
    w(f"Lưới: factors {{32, 64, 128}} × reg {{0,01; 0,1}} × α {{5, 10, 40}} = {len(als)} cấu hình ALS, cùng "
      f"{len(bpr)} cấu hình BPR và MostPop. Mỗi cấu hình được học một lần trên train và chấm trên validation của "
      "cả A và B; cấu hình được chọn theo NDCG@10 riêng cho từng kịch bản.\n")
    w("| # | factors | reg | α | NDCG@10 A | NDCG@10 B | Recall@10 A | Recall@10 B | Thời gian học |")
    w("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    best_a, best_b = als["A"].idxmax(), als["B"].idxmax()
    for i, r in als.sort_values("A", ascending=False).reset_index().iterrows():
        mark = " **✓ chọn**" if r["index"] in (best_a, best_b) else ""
        w(f"| {i + 1} | {v(r['factors'])} | {v(r['reg'])} | {v(r['alpha'])} | {f(r['A'])} | {f(r['B'])} | "
          f"{f(r['A_rec'])} | {f(r['B_rec'])} | {r['fit_s']:.0f} s{mark} |".replace(".0 s", " s"))
    w("")
    w("| BPR: factors | lr | NDCG@10 A | NDCG@10 B |\n| --- | --- | --- | --- |")
    for _, r in bpr.iterrows():
        w(f"| {v(r['factors'])} | {v(r['lr'])} | {f(r['A'])} | {f(r['B'])} |")
    w(f"\nMostPop: A {f(mp['A']['ndcg@10'])}, B {f(mp['B']['ndcg@10'])}.\n")
    ra, rb = als.loc[best_a], als.loc[best_b]
    w(f"**Kết quả vòng 1:** A chọn factors {v(ra['factors'])}, reg {v(ra['reg'])}, α {v(ra['alpha'])} "
      f"(NDCG@10 {f(ra['A'])}); B chọn factors {v(rb['factors'])}, reg {v(rb['reg'])}, α {v(rb['alpha'])} "
      f"(NDCG@10 {f(rb['B'])}). Cả hai kịch bản chọn cùng một cấu hình, nên dùng chung một ALS gốc. Hai giá trị "
      "reg 0,01 và 0,1 cho kết quả gần như trùng nhau (độ tin cậy 1 + α·log(1+r) lớn hơn reg rất nhiều).\n")
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.2))
    for ax, sc in zip(axes, "AB"):
        pv = als.pivot_table(index="factors", columns="alpha", values=sc, aggfunc="max")
        heat(ax, pv, f"Kịch bản {sc} — NDCG@10 val (tốt nhất theo reg)")
    w(f"![Vòng 1: tham số ALS gốc]({save(fig, 'select_step5.png')})\n")


def section_step6(w, s6):
    w("## Vòng 2 — Thêm từng nguồn dữ liệu (grid search tuần tự)\n")
    w("Mỗi dòng là một giai đoạn: thử mọi giá trị trong lưới của thành phần đó, giữ nguyên các tham số đã chọn "
      "ở giai đoạn trước và chọn giá trị có NDCG@10 trên validation cao nhất. Giá trị 0 (tắt) đứng đầu lưới; khi "
      "hòa điểm, giá trị đứng trước được giữ, nên thành phần không cải thiện kết quả sẽ tự tắt.\n")
    for sc in "ABC":
        d = s6[sc]
        w(f"### Kịch bản {sc} ({d['queries']} truy vấn validation)\n")
        w("| Giai đoạn | Số giá trị thử | NDCG@10 tốt nhất | Giá trị chọn |")
        w("| --- | --- | --- | --- |")
        for r in d["ablation"]:
            w(f"| {r['stage']} | {len(r['grid'])} | {f(r['ndcg@10'])} | {fmt_params(r['chosen'])} |")
        w("")
        w("<details><summary>Chi tiết mọi giá trị đã thử</summary>\n")
        for r in d["ablation"]:
            if len(r["grid"]) <= 1:
                continue
            rows = sorted(r["grid"], key=lambda g: -g["ndcg@10"])
            w(f"**{r['stage']}** — {len(rows)} giá trị\n")
            w("| Hạng | Giá trị | NDCG@10 |\n| --- | --- | --- |")
            for i, g in enumerate(rows):
                mark = " ✓" if g["params"] == r["chosen"] else ""
                w(f"| {i + 1} | {fmt_params(g['params'])}{mark} | {f(g['ndcg@10'])} |")
            w("")
        w("</details>\n")
    w("Biểu đồ NDCG@10 sau từng giai đoạn được trình bày ở mục 6.3.\n")


def section_step7(w, prm, grids):
    w("## Vòng 3 — Tinh chỉnh đồng thời (grid search đầy đủ)\n")
    w("Ablation tuần tự phụ thuộc thứ tự thêm thành phần (ví dụ ở C, ItemKNN được chốt trọng số 30 trước khi "
      "có Markov). Vòng 3 thử mọi tổ hợp của các trọng số chính quanh kết quả vòng 2; các tham số khác giữ "
      "nguyên. Bộ tham số được cố định trước khi chấm tập kiểm tra.\n")
    w("| Kịch bản | Trục thử | Số tổ hợp | NDCG@10 vòng 2 | NDCG@10 vòng 3 | Số tổ hợp cách tốt nhất < 2% |")
    w("| --- | --- | --- | --- | --- | --- |")
    for sc in "ABC":
        g = grids.get(sc)
        axes = prm[sc]["axes"]
        near = "—"
        if g:
            df = pd.DataFrame(g["rows"])
            near = str(int((df["ndcg@10"] >= 0.98 * df["ndcg@10"].max()).sum()))
        w(f"| {sc} | " + "; ".join(f"{k} ∈ {{{', '.join(v(x) for x in vals)}}}" for k, vals in axes.items())
          + f" | {prm[sc]['grid_size']} | {f(prm[sc]['val_ndcg@10_step6'])} | {f(prm[sc]['val_ndcg@10_step7'])} | {near} |")
    w("")
    w("Về các trọng số “ở biên lưới”: điểm tổng là tổng có trọng số của các thành phần, nên nhân mọi trọng số "
      "với cùng một hằng số sẽ cho đúng cùng thứ hạng; chỉ tỷ lệ giữa các trọng số có ý nghĩa. Vì vậy, một "
      "trọng số nằm ở biên lưới không nhất thiết cho thấy lưới quá hẹp. Ví dụ ở A: các ô (ưa thích "
      "nghệ sĩ 1; ALS 0,1), (2; 0,2), (4; 0,4) — cùng tỷ lệ 10:1 — đều cho NDCG@10 ≈ 0,0240 (bản đồ nhiệt "
      "bên dưới). Trọng số Markov = 0 ở A là biên “tắt” tự nhiên (khi mở phiên chưa có bài vừa nghe).\n")
    heat_axes = {"A": ("art_w", "als_w"), "B": ("art_prefix", "als_w"), "C": ("mk_w", "knn_w")}
    for sc in "ABC":
        g = grids.get(sc)
        if not g:
            w(f"*Chưa có bản ghi đầy đủ của lưới cho kịch bản {sc}.*\n")
            continue
        df = pd.DataFrame(g["rows"])
        axes = list(g["axes"])
        best = df["ndcg@10"].max()
        w(f"### Kịch bản {sc} — {len(df)} tổ hợp\n")
        w(f"Khi chạy lại lưới (chỉ trên validation), tổ hợp tốt nhất trùng với bộ tham số đã chốt: **{'có' if g['matches_locked_params'] else 'KHÔNG'}**.\n")
        w("**10 tổ hợp tốt nhất**\n")
        w("| Hạng | " + " | ".join(axes) + " | NDCG@10 | Recall@10 |")
        w("| --- | " + " | ".join("---" for _ in axes) + " | --- | --- |")
        for i, (_, r) in enumerate(df.sort_values("ndcg@10", ascending=False).head(10).iterrows()):
            mark = " ✓" if i == 0 else ""
            w(f"| {i + 1}{mark} | " + " | ".join(v(r[a]) for a in axes) + f" | {f(r['ndcg@10'])} | {f(r['recall@10'])} |")
        w("")
        w("**Ảnh hưởng của từng trục** (với mỗi giá trị: NDCG@10 tốt nhất và trung vị trên các tổ hợp còn lại)\n")
        w("| Trục | Giá trị | Tốt nhất | Trung vị | Ở biên lưới? |")
        w("| --- | --- | --- | --- | --- |")
        for a in axes:
            vals = g["axes"][a]
            chosen = g["best"][a]
            for x in vals:
                sub = df[df[a] == x]["ndcg@10"]
                edge = ""
                if x == chosen:
                    edge = "chọn" + (" — **ở biên**" if x in (min(vals), max(vals)) and len(vals) > 2 else "")
                w(f"| {NAMES.get(a, a)} | {v(x)} | {f(sub.max())} | {f(sub.median())} | {edge} |")
        w("")
        x_ax, y_ax = heat_axes[sc]
        pv = df.pivot_table(index=x_ax, columns=y_ax, values="ndcg@10", aggfunc="max")
        fig, axs = plt.subplots(1, 2, figsize=(11, 3.4), gridspec_kw={"width_ratios": [1, 1.3]})
        heat(axs[0], pv, f"{sc}: NDCG@10 tốt nhất theo 2 trục chính")
        srt = np.sort(df["ndcg@10"].values)[::-1]
        axs[1].plot(range(1, len(srt) + 1), srt, color=BLUE, linewidth=2)
        axs[1].axhline(prm[sc]["val_ndcg@10_step6"], color=GRAY, linewidth=1.2, linestyle="--")
        axs[1].text(len(srt), prm[sc]["val_ndcg@10_step6"], " vòng 2", va="bottom", ha="right", fontsize=8, color=INK2)
        axs[1].scatter([1], [srt[0]], color=BLUE, s=40, zorder=3)
        axs[1].text(1, srt[0], "  chọn", va="bottom", fontsize=8, color=INK)
        axs[1].set_xlabel("Tổ hợp (sắp theo NDCG@10 giảm dần)", fontsize=9, color=INK2)
        axs[1].set_title(f"{sc}: NDCG@10 của tất cả {len(srt)} tổ hợp", fontsize=10, color=INK, loc="left")
        axs[1].grid(axis="y", color=GRID, linewidth=0.8)
        style(axs[1])
        from matplotlib.ticker import FuncFormatter
        axs[1].yaxis.set_major_formatter(FuncFormatter(lambda y, _: f"{y:.3f}".replace(".", ",")))
        w(f"![Vòng 3, kịch bản {sc}]({save(fig, f'select_step7_{sc}.png')})\n")


def section_factors(w, sens):
    w("## Phân tích bổ sung — Độ nhạy theo số chiều ALS (factors)\n")
    if not sens:
        w("*Chưa có kết quả phân tích độ nhạy.*\n")
        return
    w("Phân tích này được thực hiện sau khi đã chấm tập kiểm tra, chỉ trên validation, và không thay đổi kết quả "
      "chính thức: mọi trọng số đã chốt được giữ nguyên, chỉ thay đổi factors của ALS.\n")
    w("| factors | A: ALS gốc | A: mô hình đầy đủ | B: ALS gốc | B: mô hình đầy đủ |")
    w("| --- | --- | --- | --- | --- |")
    for ra, rb in zip(sens["A"], sens["B"]):
        mark = " (đang dùng)" if ra["factors"] == 64 else ""
        w(f"| {ra['factors']}{mark} | {f(ra['als_ndcg@10'])} | {f(ra['full_ndcg@10'])} | {f(rb['als_ndcg@10'])} | "
          f"{f(rb['full_ndcg@10'])} |")
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.2))
    for ax, sc in zip(axs, "AB"):
        rows = sens[sc]
        xs = [r["factors"] for r in rows]
        ax.plot(xs, [r["full_ndcg@10"] for r in rows], color=BLUE, marker="o", linewidth=2, label="Mô hình đầy đủ")
        ax.plot(xs, [r["als_ndcg@10"] for r in rows], color=GRAY, marker="o", linewidth=2, label="ALS gốc")
        ax.set_xscale("log", base=2)
        ax.set_xticks(xs, [str(x) for x in xs])
        ax.set_xlabel("factors", fontsize=9, color=INK2)
        ax.set_title(f"Kịch bản {sc} — NDCG@10 val", fontsize=10, color=INK, loc="left")
        ax.grid(axis="y", color=GRID, linewidth=0.8)
        ax.legend(frameon=False, fontsize=8)
        style(ax)
        from matplotlib.ticker import FuncFormatter
        ax.yaxis.set_major_formatter(FuncFormatter(lambda y, _: f"{y:.3f}".replace(".", ",")))
    w(f"\n![factors]({save(fig, 'select_factors.png')})\n")


def section_final(w, prm):
    w("## Bộ tham số cuối cùng (đã chốt trước khi chấm tập kiểm tra)\n")
    keys = sorted({k for sc in "ABC" for k in prm[sc]["params"]}, key=lambda k: list(NAMES).index(k) if k in NAMES else 99)
    w("| Tham số | Ý nghĩa | A | B | C |\n| --- | --- | --- | --- | --- |")
    w("| factors / reg / α | ALS gốc (vòng 1) | 64 / 0,01 / 10 | 64 / 0,01 / 10 | 64 / 0,01 / 10 (trọng số 0) |")
    for k in keys:
        w(f"| `{k}` | {NAMES.get(k, k)} | " + " | ".join(
            v(prm[sc]["params"][k]) if k in prm[sc]["params"] else "—" for sc in "ABC") + " |")
    w("")
    w("| | A | B | C |\n| --- | --- | --- | --- |")
    w("| Thời điểm chốt | " + " | ".join(prm[sc]["locked_at"] for sc in "ABC") + " |")
    w("| NDCG@10 validation | " + " | ".join(f(prm[sc]["val_ndcg@10_step7"]) for sc in "ABC") + " |")
    w("")


def section():
    """Markdown lines for REPORT.md chapter 6 (headings at ##; the caller shifts them)."""
    FIG.mkdir(parents=True, exist_ok=True)
    s5, prm = load("step5_val.json"), load("step7_params.json")
    s6 = {sc: load(f"step6_val_{sc}.json") for sc in "ABC"}
    grids = {sc: load(f"step7_grid_{sc}.json") for sc in "ABC"}
    sens = load("sensitivity_factors.json")
    L = []
    w = L.append
    n5 = len(s5["runs"])
    n6 = sum(len(r["grid"]) for sc in "ABC" for r in s6[sc]["ablation"])
    n7 = sum(prm[sc]["grid_size"] for sc in "ABC")
    w("## Tóm tắt quy trình\n")
    w("```\nVòng 1  grid search đầy đủ ALS gốc ──► factors 64, reg 0,01, α 10\n"
      "Vòng 2  grid search tuần tự, thêm từng nguồn dữ liệu ──► bộ tham số ban đầu + bảng ablation\n"
      "Vòng 3  grid search đầy đủ các trọng số chính quanh vòng 2 ──► bộ tham số cuối\n"
      "Cố định bộ tham số ──► chấm tập kiểm tra một lần duy nhất\n```\n")
    w("| Quy tắc | |\n| --- | --- |")
    w("| Dữ liệu dùng để chọn | **Chỉ validation** (A/B: học trên train, chấm phiên 08/06–30/11/2008; C: 78 người dùng validation) |")
    w("| Tiêu chí | NDCG@10 (C: NDCG@10 trên Top-50K, đoán lượt cuối) |")
    w("| Mỗi kịch bản | Một bộ tham số riêng (mục 5.8) |")
    w("| Khi hòa điểm | Giữ giá trị đứng trước trong lưới; 0 (tắt) luôn đứng đầu |")
    w(f"| Số lần chấm validation | vòng 1: {n5}; vòng 2: {n6}; vòng 3: {n7} → tổng {n5 + n6 + n7} |")
    w("| Tập kiểm tra | Không tham gia chọn tham số; chỉ chấm sau khi tham số đã được cố định |\n")
    section_step5(w, s5)
    section_step6(w, s6)
    section_step7(w, prm, grids)
    section_final(w, prm)
    section_factors(w, sens)
    w("## Hạn chế của cách chọn\n")
    w("- Grid search chỉ tìm giá trị tốt nhất trong lưới đã định; tham số được chọn ở biên lưới (đánh dấu ở vòng 3) "
      "có thể còn tốt hơn nếu mở rộng lưới.")
    w("- Vòng 2 là tìm kiếm tuần tự nên phụ thuộc thứ tự thêm thành phần; vòng 3 chỉ tinh chỉnh đồng thời các "
      "trọng số chính, các tham số khác (τ, N, λ, γ) được giữ từ vòng 2.")
    w("- Tập validation ở A/B chỉ có khoảng 600 truy vấn; nhiều tổ hợp cho kết quả gần bằng nhau (cột “cách tốt "
      "nhất < 2%”), nên chênh lệch nhỏ giữa chúng nằm trong sai số thống kê.\n")
    return L


if __name__ == "__main__":
    from scripts.build_report import build
    print(build())
