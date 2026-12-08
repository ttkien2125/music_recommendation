"""Parameter selection, step by step → Appendix A of md/REPORT.md (figures select_step5.png, select_step7.png).

Reads md/results/step5_val.json, step6_val_{A,B,C}.json, step7_grid_{A,B,C}.json, step7_params.json,
sensitivity_factors.json. Every value is validation (test is never used to choose anything).

Run: .venv\\Scripts\\python -m scripts.build_report
"""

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
    als = pd.DataFrame([{**r["params"], "A": r["A"]["ndcg@10"], "B": r["B"]["ndcg@10"]}
                        for r in runs if r["model"] == "ALS"])
    bpr = pd.DataFrame([{**r["params"], "A": r["A"]["ndcg@10"], "B": r["B"]["ndcg@10"]}
                        for r in runs if r["model"] == "BPR"])
    mp = next(r for r in runs if r["model"] == "MostPop")
    ra, rb = als.loc[als["A"].idxmax()], als.loc[als["B"].idxmax()]
    same = all(ra[k] == rb[k] for k in ("factors", "reg", "alpha"))
    w("## Vòng 1: tham số ALS gốc\n")
    chosen = (f"Cả A và B chọn factors {v(ra['factors'])}, reg {v(ra['reg'])}, α {v(ra['alpha'])}" if same else
              f"A chọn factors {v(ra['factors'])}, reg {v(ra['reg'])}, α {v(ra['alpha'])}; B chọn factors "
              f"{v(rb['factors'])}, reg {v(rb['reg'])}, α {v(rb['alpha'])}")
    w(f"Lưới factors {{32, 64, 128}} × reg {{0,01; 0,1}} × α {{5, 10, 40}} gồm {len(als)} cấu hình ALS, cùng "
      f"{len(bpr)} cấu hình BPR và MostPop, học trên train. {chosen}, với NDCG@10 validation {f(ra['A'])} ở A và "
      f"{f(rb['B'])} ở B; BPR tốt nhất đạt {f(bpr['A'].max())} và {f(bpr['B'].max())}, MostPop "
      f"{f(mp['A']['ndcg@10'])} và {f(mp['B']['ndcg@10'])}. Reg 0,01 và 0,1 cho kết quả gần như trùng nhau vì độ "
      "tin cậy 1 + α·log(1+r) lớn hơn reg rất nhiều.\n")
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.2))
    for ax, sc in zip(axes, "AB"):
        pv = als.pivot_table(index="factors", columns="alpha", values=sc, aggfunc="max")
        heat(ax, pv, f"Kịch bản {sc}: NDCG@10 validation, tốt nhất theo reg")
    w(f"![Vòng 1: tham số ALS gốc]({save(fig, 'select_step5.png')})\n")


def section_step6(w, s6):
    w("## Vòng 2: thêm từng nguồn dữ liệu\n")
    n = {sc: sum(len(r["grid"]) for r in s6[sc]["ablation"]) for sc in "ABC"}
    w("Mỗi giai đoạn thử mọi giá trị của một thành phần, giữ tham số các giai đoạn trước và chọn giá trị có NDCG@10 "
      f"validation cao nhất; số cấu hình đã thử là {n['A']} ở A, {n['B']} ở B, {n['C']} ở C. NDCG@10 sau từng giai "
      "đoạn ở hình của mục 4.3. Giá trị τ, N, λ, γ chọn ở vòng này được giữ nguyên ở vòng 3, còn các trọng số được "
      "chọn lại.\n")


def section_step7(w, prm, grids):
    w("## Vòng 3: tinh chỉnh đồng thời\n")
    w("Vì vòng 2 phụ thuộc thứ tự thêm thành phần, vòng 3 chạy grid search đầy đủ các trọng số chính quanh kết quả "
      "vòng 2, giữ nguyên các tham số khác.\n")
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
    rerun = all(grids.get(sc) and grids[sc]["matches_locked_params"] for sc in "ABC")
    w(("Chạy lại cả ba lưới trên validation cho đúng tổ hợp đã chốt. " if rerun else "") + "Nhân mọi trọng số với cùng một hằng số cho cùng thứ hạng, nên chỉ tỷ lệ giữa các trọng số có ý nghĩa và trọng "
      "số ở biên lưới không nhất thiết cho thấy lưới quá hẹp: ở A, các ô (ưa thích nghệ sĩ 1; ALS 0,1), (2; 0,2), "
      "(4; 0,4) cùng tỷ lệ 10:1 đều cho NDCG@10 ≈ 0,0240.\n")
    heat_axes = {"A": ("art_w", "als_w"), "B": ("art_prefix", "als_w"), "C": ("mk_w", "knn_w")}
    have = [sc for sc in "ABC" if grids.get(sc)]
    if not have:
        return
    fig, axs = plt.subplots(1, len(have), figsize=(4.6 * len(have), 3.4),
                            gridspec_kw={"width_ratios": [len(grids[sc]["axes"][heat_axes[sc][1]]) for sc in have]})
    for ax, sc in zip(np.atleast_1d(axs), have):
        df = pd.DataFrame(grids[sc]["rows"])
        y_ax, x_ax = heat_axes[sc]
        heat(ax, df.pivot_table(index=y_ax, columns=x_ax, values="ndcg@10", aggfunc="max"),
             f"Kịch bản {sc}: NDCG@10 tốt nhất")
    w(f"![Vòng 3: NDCG@10 validation theo hai trục chính]({save(fig, 'select_step7.png')})\n")


def section_factors(w, sens):
    w("## Độ nhạy theo số chiều ALS\n")
    if not sens:
        w("*Chưa có kết quả phân tích độ nhạy.*\n")
        return
    keys = ("als_ndcg@10", "full_ndcg@10")
    best64 = all(max(sens[sc], key=lambda r: r[k])["factors"] == 64 for sc in "AB" for k in keys)
    rng = {sc: (min(r["full_ndcg@10"] for r in sens[sc]), max(r["full_ndcg@10"] for r in sens[sc])) for sc in "AB"}
    w("Sau khi chấm tập kiểm tra, chỉ trên validation và giữ mọi trọng số đã chốt, số chiều ALS được thay bằng "
      f"{', '.join(str(r['factors']) for r in sens['A'])}; phân tích này không thay đổi kết quả chính thức. "
      + ("Factors 64 cho NDCG@10 cao nhất ở cả ALS gốc và mô hình đầy đủ, ở A và B. " if best64 else "")
      + f"Với mô hình đầy đủ, NDCG@10 chỉ dao động trong khoảng {f(rng['A'][0])}–{f(rng['A'][1])} ở A và "
      f"{f(rng['B'][0])}–{f(rng['B'][1])} ở B.\n")


def section_final(w, prm):
    w("## Bộ tham số sau vòng 3\n")
    w("Bước cuối thêm nghệ sĩ tương tự, thể loại và chọn lại một số trọng số (mục 4.1); bộ tham số cuối của mô hình "
      "ở Phụ lục B.\n")
    keys = sorted({k for sc in "ABC" for k in prm[sc]["params"]}, key=lambda k: list(NAMES).index(k) if k in NAMES else 99)
    w("| Tham số | Ý nghĩa | A | B | C |\n| --- | --- | --- | --- | --- |")
    w("| factors / reg / α | ALS gốc (vòng 1) | 64 / 0,01 / 10 | 64 / 0,01 / 10 | 64 / 0,01 / 10 (trọng số 0) |")
    for k in keys:
        w(f"| `{k}` | {NAMES.get(k, k)} | " + " | ".join(
            v(prm[sc]["params"][k]) if k in prm[sc]["params"] else "—" for sc in "ABC") + " |")
    w("| | NDCG@10 validation | " + " | ".join(f(prm[sc]["val_ndcg@10_step7"]) for sc in "ABC") + " |")
    w("| | Thời điểm chốt | " + " | ".join(prm[sc]["locked_at"] for sc in "ABC") + " |")
    w("")


def section():
    """Markdown lines for REPORT.md Appendix A (headings at ##; the caller shifts them)."""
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
    w("| Tiêu chí | NDCG@10, một bộ tham số riêng cho mỗi kịch bản (C: trên Top-50K, đoán lượt cuối) |")
    w("| Khi hòa điểm | Giữ giá trị đứng trước trong lưới; 0 (tắt) luôn đứng đầu, nên thành phần không có ích tự tắt |")
    w(f"| Số lần chấm validation | vòng 1: {n5}; vòng 2: {n6}; vòng 3: {n7} → tổng {n5 + n6 + n7} |")
    w("| Tập kiểm tra | Không tham gia chọn tham số; chỉ chấm sau khi tham số đã được cố định |\n")
    section_step5(w, s5)
    section_step6(w, s6)
    section_step7(w, prm, grids)
    section_final(w, prm)
    section_factors(w, sens)
    w("## Hạn chế của cách chọn\n")
    w("Grid search chỉ tìm giá trị tốt nhất trong lưới đã định; vòng 3 chỉ tinh chỉnh đồng thời các trọng số chính, "
      "nên τ, N, λ, γ vẫn phụ thuộc thứ tự thêm thành phần ở vòng 2. Validation ở A/B chỉ có khoảng 600 "
      "truy vấn và nhiều tổ hợp cách tốt nhất dưới 2%, nên chênh lệch nhỏ giữa chúng nằm trong sai số thống kê.\n")
    return L


if __name__ == "__main__":
    from scripts.build_report import build
    print(build())
