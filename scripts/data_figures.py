"""Figures for report chapter 2 (sections 2.1–2.3), Vietnamese labels, redrawn from saved statistics only.

Inputs: md/statistics/users.csv, songs.csv (scripts/dataset_statistics.py), md/statistics/cf/monthly.csv and
summary.json (scripts/cf_statistics.py). Output: md/statistics/fig/{monthly,distributions,test_target_support}.png

Run: .venv\\Scripts\\python -m scripts.data_figures
"""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import FuncFormatter

ROOT = Path(__file__).resolve().parents[1]
STAT = ROOT / "md" / "statistics"
FIG = STAT / "fig"
BLUE, ORANGE, GRAY, INK, INK2, GRID = "#2a78d6", "#eb6834", "#8a8984", "#0b0b0b", "#52514e", "#e4e3df"


def vn(x, d=0):
    """Vietnamese number: '.' thousands, ',' decimals."""
    s = f"{x:,.{d}f}"
    return s.replace(",", "§").replace(".", ",").replace("§", ".")


def style(ax, grid="y"):
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color(GRID)
    ax.tick_params(colors=INK2, labelsize=9)
    ax.grid(axis=grid, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def title(ax, text):
    ax.set_title(text, fontsize=10, loc="left", color=INK)


def fig_monthly(summary):
    m = pd.read_csv(STAT / "cf" / "monthly.csv", encoding="utf-8-sig")
    x = np.arange(len(m))
    split = summary["split"]
    # month positions of T1, T2 as fractional month index
    def pos(ts):
        t = pd.Timestamp(ts)
        i = m.index[m["ts"] == t.strftime("%Y-%m")][0]
        return i - 0.5 + (t.day - 1) / t.days_in_month
    t1, t2 = pos(split["T1"]), pos(split["T2"])

    fig, (a, b) = plt.subplots(2, 1, figsize=(9, 5), sharex=True, gridspec_kw={"height_ratios": [3, 2]})
    a.bar(x, m["events"] / 1000, color=BLUE, width=0.8)
    a.yaxis.set_major_formatter(FuncFormatter(lambda v, _: vn(v)))
    a.set_ylabel("Nghìn lượt nghe", fontsize=9, color=INK2)
    title(a, "Lượt nghe theo tháng")
    b.plot(x, m["first_listen_share"], color=BLUE, linewidth=2)
    b.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0%}"))
    b.set_ylim(0, max(0.85, m["first_listen_share"].max() + 0.05))
    title(b, "Tỷ lệ lượt nghe là lần đầu người dùng nghe bài")
    for ax in (a, b):
        style(ax)
        for t in (t1, t2):
            ax.axvline(t, color=INK2, linestyle="--", linewidth=1)
    top = m["events"].max() / 1000 * 1.15
    a.set_ylim(0, top)
    for lo, hi, lab in ((x[0] - 0.5, t1, "train"), (t1, t2, "validation"), (t2, x[-1] + 0.5, "kiểm tra")):
        a.text((lo + hi) / 2, top * 0.97, lab, ha="center", va="top", fontsize=9, color=INK)
    b.text(t1, 0.06, "08/06/2008 ", ha="right", fontsize=8, color=INK2)
    b.text(t2, 0.06, " 30/11/2008", ha="left", fontsize=8, color=INK2)
    ticks = [i for i, s in enumerate(m["ts"]) if s.endswith("-01") or s.endswith("-07")]
    b.set_xticks(ticks, [f"{m['ts'][i][5:]}/{m['ts'][i][:4]}" for i in ticks], fontsize=8)
    b.set_xlim(x[0] - 0.7, x[-1] + 0.7)
    fig.tight_layout()
    fig.savefig(FIG / "monthly.png", dpi=150)
    plt.close(fig)


def fig_distributions():
    users = pd.read_csv(STAT / "users.csv", encoding="utf-8-sig")["distinct_songs"].values
    songs = pd.read_csv(STAT / "songs.csv", encoding="utf-8-sig")["distinct_users"].values
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8))
    for ax, v, t, xl, yl in ((axes[0], users, "Mức hoạt động của người dùng", "Số bài khác nhau đã nghe",
                              "Số người dùng"),
                             (axes[1], songs, "Số người nghe của mỗi bài", "Số người nghe", "Số bài")):
        edges = np.unique(np.round(np.geomspace(v.min(), v.max() + 1, 36))) - 0.5  # integer counts: no empty bins
        ax.hist(v, bins=edges, color=BLUE, edgecolor="white", linewidth=0.5)
        ax.set(xscale="log", yscale="log")
        med = np.median(v)
        ax.axvline(med, color=INK2, linestyle="--", linewidth=1)
        ax.set_xlabel(xl + " (thang log)", fontsize=9, color=INK2)
        ax.set_ylabel(yl + " (thang log)", fontsize=9, color=INK2)
        ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: vn(x)))
        ax.yaxis.set_major_formatter(FuncFormatter(lambda x, _: vn(x)))
        title(ax, f"{t}; trung vị {vn(med, 1 if med % 1 else 0)} (nét đứt)")
        style(ax)
    fig.tight_layout()
    fig.savefig(FIG / "distributions.png", dpi=150)
    plt.close(fig)


def fig_support(summary):
    b = summary["split"]["test"]["target_train_support_buckets"]
    keys = list(b)
    vals = [b[keys[0]]["share"], b["1"]["share"], b["2-4"]["share"], b["5-9"]["share"],
            b["10-49"]["share"] + b[">=50"]["share"]]
    labels = ["0", "1", "2–4", "5–9", "≥ 10"]
    fig, ax = plt.subplots(figsize=(7, 3.4))
    ax.bar(labels, vals, color=[ORANGE] + [BLUE] * 4, width=0.65)
    for i, v in enumerate(vals):
        ax.text(i, v, f"{100 * v:.2f}%".replace(".", ","), ha="center", va="bottom", fontsize=9, color=INK)
    ax.text(0, vals[0] / 2, "CF thuần\nkhông\ngợi ý được", ha="center", va="center", fontsize=8, color="white")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0%}"))
    ax.set_xlabel("Số người dùng đã nghe bài đáp án trong train", fontsize=9, color=INK2)
    ax.set_ylabel("Tỷ lệ bài đáp án", fontsize=9, color=INK2)
    title(ax, "Bài mới trong tập kiểm tra theo số người nghe trong train")
    style(ax)
    fig.tight_layout()
    fig.savefig(FIG / "test_target_support.png", dpi=150)
    plt.close(fig)


def main():
    FIG.mkdir(parents=True, exist_ok=True)
    summary = json.loads((STAT / "cf" / "summary.json").read_text(encoding="utf-8"))
    fig_monthly(summary)
    fig_distributions()
    fig_support(summary)
    print(FIG)


if __name__ == "__main__":
    main()
