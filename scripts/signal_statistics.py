"""Bước 3: does each data source carry a signal? → md/results/signals.json + figures; `section()` renders
chapter 4 of md/REPORT.md (scripts/build_report.py).

Uses only learning data (train, before T1) and validation queries (scenarios A and B). Test labels are
never read; the test-query weekend share is quoted from Bước 2 (query times only, cache/queries_summary.json).

Run: .venv\\Scripts\\python -m scripts.signal_statistics   (recompute, slow)
"""

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import base64
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from scripts.bench.data import (TRAIN, VAL, estimate_utc_offset, item_user_support, learn_mask, load_dataset,
                                local_context)
from scripts.bench.hybrid import session_structures
from scripts.bench.queries import PREFIX_B, build_queries

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "dataset" / "MMMR-Data-LLM" / "MMMR-Data-LLM"
OUT = ROOT / "md" / "results" / "signals.json"
FIG = ROOT / "md" / "results" / "figures"
BLUE, ORANGE, GRAY, INK, INK2, GRID = "#2a78d6", "#eb6834", "#8a8984", "#0b0b0b", "#52514e", "#e4e3df"
BUCKETS = ((0, 0, "0"), (1, 1, "1"), (2, 4, "2–4"), (5, 9, "5–9"), (10, 10**9, "≥10"))


def pct(x, d=1):
    return f"{100 * x:.{d}f}%".replace(".", ",")


def num(x, d=3):
    return f"{x:.{d}f}".replace(".", ",")


def key_of(artist, track):
    return artist.astype(str).str.strip().str.lower() + "||" + track.astype(str).str.strip().str.lower()


# ---------------------------------------------------------------- helpers

def all_targets(q):
    """(query index, item) for every label."""
    qi = np.concatenate([np.full(len(t), i) for i, t in enumerate(q.targets)])
    return qi, np.concatenate(q.targets)


def rows_before(ds, q, i):
    r = q.frame.iloc[i]
    return np.arange(r.hist_lo, r.hist_hi)


def session_rows_back(ds, s_lo, start, lo, n):
    """Rows of the n sessions ending right before row `start`."""
    out, r = [], start
    for _ in range(n):
        if r <= lo:
            break
        s = s_lo[r - 1]
        out.append(np.arange(s, r))
        r = s
    return np.concatenate(out) if out else np.zeros(0, np.int64)


# ---------------------------------------------------------------- measurements

def d1_d2(ds, q, support, art_support):
    ev = ds.ev
    qi, it = all_targets(q)
    ia = ds.item_artist
    no_data = support[it] == 0
    # someone (any user) listened to the song after T1 but before the query time
    first_any = ev.groupby("item")["ts"].min()
    first = first_any.reindex(it).values
    t = q.frame["t"].values[qi]
    seen_recent = no_data & (first < t) & (first >= np.datetime64(ds.t1))
    # artist already in the user's own history
    in_hist = np.zeros(len(it), bool)
    for i in range(len(q)):
        a = set(ev["artist"].values[rows_before(ds, q, i)])
        m = qi == i
        in_hist[m] = np.isin(ia[it[m]], list(a))
    return {
        "targets": len(it),
        "no_learning_data": no_data.mean(),
        "no_data_but_heard_after_T1_before_t": seen_recent.sum() / max(no_data.sum(), 1),
        "artist_in_user_history": in_hist.mean(),
        "no_data_artist_known": (no_data & (art_support[ia[it]] > 0)).sum() / max(no_data.sum(), 1),
        "ceiling_items": (~no_data).mean(),
        "ceiling_items_or_artist": ((~no_data) | (art_support[ia[it]] > 0)).mean(),
    }


def d3(ds, q, KNN, s_lo, scenario):
    ev = ds.ev
    ia, items, artists = ds.item_artist, ev["item"].values, ev["artist"].values
    out = {}
    contexts = {"phiên trước (1)": 1, "3 phiên trước": 3, "5 phiên trước": 5}
    res = {k: [] for k in contexts}
    res_knn = {k: [] for k in contexts}
    pre_art, pre_knn, pre_or_last = [], [], []
    for i in range(len(q)):
        r = q.frame.iloc[i]
        tg = q.targets[i]
        start = r.hist_hi - q.prefix_len
        for name, n in contexts.items():
            rows = session_rows_back(ds, s_lo, start, r.hist_lo, n)
            a = set(artists[rows])
            res[name].append(np.isin(ia[tg], list(a)))
            nb = set(KNN[np.unique(items[rows])].indices) if len(rows) else set()
            res_knn[name].append(np.isin(tg, list(nb)))
        if scenario == "B":
            pr = np.arange(start, r.hist_hi)
            a = set(artists[pr])
            pre_art.append(np.isin(ia[tg], list(a)))
            pre_knn.append(np.isin(tg, list(set(KNN[np.unique(items[pr])].indices))))
            last = session_rows_back(ds, s_lo, start, r.hist_lo, 1)
            a2 = a | set(artists[last])
            pre_or_last.append(np.isin(ia[tg], list(a2)))
    for name in contexts:
        out[f"cùng nghệ sĩ với {name}"] = np.concatenate(res[name]).mean()
        out[f"là láng giềng ItemKNN của {name}"] = np.concatenate(res_knn[name]).mean()
    if scenario == "B":
        out["cùng nghệ sĩ với 3 bài đầu phiên"] = np.concatenate(pre_art).mean()
        out["là láng giềng ItemKNN của 3 bài đầu phiên"] = np.concatenate(pre_knn).mean()
        out["cùng nghệ sĩ với 3 bài đầu hoặc phiên trước"] = np.concatenate(pre_or_last).mean()
    return out


def d3c(ds, TR, s_lo, learn_rows):
    """Consecutive pairs inside validation sessions vs transitions counted on train."""
    ev = ds.ev
    items, artists, users = ev["item"].values, ev["artist"].values, ev["user"].values
    val = ev["phase"].values == VAL
    a = np.flatnonzero(val[:-1] & val[1:] & (s_lo[1:] == s_lo[:-1]))
    nxt = a + 1
    TRc = TR.tocsr()
    seen = np.zeros(len(a), bool)
    for c in range(0, len(a), 200_000):
        sl = slice(c, c + 200_000)
        seen[sl] = np.asarray(TRc[items[a[sl]], items[nxt[sl]]]).ravel() > 0
    has_row = np.diff(TRc.indptr) > 0
    top1 = np.full(TRc.shape[0], -1)
    for r in np.flatnonzero(has_row):
        lo, hi = TRc.indptr[r], TRc.indptr[r + 1]
        top1[r] = TRc.indices[lo + np.argmax(TRc.data[lo:hi])]
    first_row = ev.assign(r=np.arange(len(ev))).groupby(["user", "item"])["r"].transform("min").values
    return {
        "pairs": len(a),
        "pair_seen_in_train": seen.mean(),
        "prev_song_has_successor_in_train": has_row[items[a]].mean(),
        "next_is_top1_successor": (top1[items[a]] == items[nxt]).mean(),
        "same_artist_as_prev": (artists[a] == artists[nxt]).mean(),
        "next_is_repeat_for_user": (first_row[nxt] < nxt).mean(),
    }


def d4(ds, q):
    ev = ds.ev
    ia, artists, ts = ds.item_artist, ev["artist"].values, ev["ts"].values
    windows = (30, 90, 365)
    hit = {w: [] for w in windows}
    hit_all, only_old = [], []
    for i in range(len(q)):
        rows = rows_before(ds, q, i)
        t = q.frame["t"].values[i]
        age = (t - ts[rows]) / np.timedelta64(1, "D")
        tg_a = ia[q.targets[i]]
        for w in windows:
            hit[w].append(np.isin(tg_a, artists[rows][age <= w]))
        h_all = np.isin(tg_a, artists[rows])
        hit_all.append(h_all)
        only_old.append(h_all & ~np.isin(tg_a, artists[rows][age <= 365]))
    out = {f"nghệ sĩ đáp án đã nghe trong {w} ngày trước": np.concatenate(hit[w]).mean() for w in windows}
    out["nghệ sĩ đáp án đã nghe (bất kỳ lúc nào)"] = np.concatenate(hit_all).mean()
    out["chỉ nghe nghệ sĩ đó từ hơn 365 ngày trước"] = np.concatenate(only_old).mean()
    return out


def d5(ds, learn, offset, rng):
    ev = ds.ev[learn]
    hour, slot, weekend = local_context(ev["ts"].values, ev["user"].values, offset)
    slot_share = np.bincount(slot, minlength=4) / len(slot)

    # Halves are drawn per SESSION (not per listen): otherwise songs of one session land in both halves
    # and "same group" similarity is inflated by the session itself rather than by the time of day.
    sess_key = ev["user"].values.astype(np.int64) * 10**7 + ev["sess"].values.astype(np.int64)
    uniq, inv = np.unique(sess_key, return_inverse=True)
    sess_half = (rng.random(len(uniq)) < 0.5)[inv]

    def split_cos(groups):
        same, diff = [], []
        for u, g in ev.assign(slot=groups, half=sess_half).groupby("user"):
            codes = g["slot"].values
            arts = g["artist"].values
            half = g["half"].values
            vec = {}
            for c in np.unique(codes):
                for h in (0, 1):
                    m = (codes == c) & (half == h)
                    if m.sum() >= 50:
                        vec[(c, h)] = pd.Series(arts[m]).value_counts(normalize=True)
            cs = sorted({c for c, _ in vec})
            for c in cs:
                if (c, 0) in vec and (c, 1) in vec:
                    same.append(_cos(vec[(c, 0)], vec[(c, 1)]))
                for c2 in cs:
                    if c2 != c and (c, 0) in vec and (c2, 1) in vec:
                        diff.append(_cos(vec[(c, 0)], vec[(c2, 1)]))
        return float(np.mean(same)), float(np.mean(diff)), len(same)

    s_same, s_diff, n_s = split_cos(slot)
    w_same, w_diff, n_w = split_cos(weekend.astype(int))
    return {"slot_share": slot_share, "slot_same": s_same, "slot_diff": s_diff, "slot_pairs": n_s,
            "weekend_same": w_same, "weekend_diff": w_diff, "weekend_pairs": n_w}


def _cos(a, b):
    j = a.index.intersection(b.index)
    return float((a[j] * b[j]).sum() / (np.sqrt((a ** 2).sum()) * np.sqrt((b ** 2).sum())))


def weekend_shares(ds, offset, qa):
    ev = ds.ev
    starts = ev.groupby(["user", "sess"]).agg(t=("sess_start", "first"), phase=("phase", "first")).reset_index()
    _, _, wk = local_context(starts["t"].values, starts["user"].values, offset)
    out = {"tất cả phiên (toàn log)": wk.mean(), "phiên validation": wk[starts["phase"].values == VAL].mean(),
           "truy vấn validation A": qa.frame["weekend"].mean()}
    cached = ROOT / "cache" / "queries_summary.json"
    if cached.exists():
        s = json.loads(cached.read_text(encoding="utf-8-sig"))
        out["truy vấn test A (Bước 2)"] = s["A_test_final"]["weekend_share"]
    return out


def d6(ds, support, qa, qb):
    items = pd.Series(ds.items)
    meta = pd.read_csv(DATA / "Metadata" / "top_50k_full_augmented_v2.csv", usecols=["artist_name", "track_name"])
    aud = pd.read_csv(DATA / "Embeddings" / "audio_embeddings" / "encodec" / "encodec_embeddings.csv")
    lyr = pd.read_csv(DATA / "Embeddings" / "lyrics_embeddings" / "mpnet" / "mpnet_embeddings.csv")
    lyr = lyr[lyr["lyrics_source"] != "whisper_failed"]
    sets = {"metadata (Top-50K)": set(key_of(meta.artist_name, meta.track_name)),
            "audio": set(key_of(aud.artist_name, aud.track_name)),
            "lời bài hát": set(key_of(lyr.artist_name, lyr.track_name))}
    listens = np.bincount(ds.ev["item"].values, minlength=ds.n_items)
    out = {}
    for name, s in sets.items():
        has = items.isin(s).values
        row = {"bài": has.mean(), "lượt nghe": listens[has].sum() / listens.sum()}
        for sc, q in (("A", qa), ("B", qb)):
            it = np.concatenate(q.targets)
            row[f"đáp án val {sc}"] = has[it].mean()
            row[f"đáp án val {sc} chưa có dữ liệu học"] = has[it][support[it] == 0].mean()
            for lo, hi, lab in BUCKETS[1:3]:
                m = (support[it] >= lo) & (support[it] <= hi)
                row[f"đáp án val {sc}, {lab} người nghe"] = has[it][m].mean()
        out[name] = row
    return out


# ---------------------------------------------------------------- figures

def style(ax, num="x"):
    from matplotlib.ticker import FuncFormatter
    (ax.xaxis if num == "x" else ax.yaxis).set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0%}".replace(".", ",")))
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color(GRID)
    ax.tick_params(colors=INK2, labelsize=9)
    ax.grid(axis=num, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def fig_session(r3a, r3b):
    labels = ["Phiên trước (1)", "3 phiên trước", "5 phiên trước", "3 bài đầu phiên (chỉ B)"]
    a_vals = [r3a["cùng nghệ sĩ với phiên trước (1)"], r3a["cùng nghệ sĩ với 3 phiên trước"],
              r3a["cùng nghệ sĩ với 5 phiên trước"], None]
    b_vals = [r3b["cùng nghệ sĩ với phiên trước (1)"], r3b["cùng nghệ sĩ với 3 phiên trước"],
              r3b["cùng nghệ sĩ với 5 phiên trước"], r3b["cùng nghệ sĩ với 3 bài đầu phiên"]]
    fig, ax = plt.subplots(figsize=(9, 3.6))
    w = 0.38
    for j, (lab, col, vals) in enumerate((("Kịch bản A", GRAY, a_vals), ("Kịch bản B", BLUE, b_vals))):
        for i, v in enumerate(vals):
            if v is None:
                continue
            x = i + (j - 0.5) * (w + 0.02)
            ax.bar(x, v, width=w, color=col, label=lab if i == 0 else None)
            ax.text(x, v, pct(v, 0), ha="center", va="bottom", fontsize=8, color=INK)
    ax.set_xticks(range(len(labels)), labels)
    style(ax, "y")
    ax.legend(frameon=False, fontsize=9)
    ax.set_title("Tỷ lệ bài mới (đáp án val) cùng nghệ sĩ với ngữ cảnh phiên", fontsize=10, loc="left", color=INK)
    fig.tight_layout()
    p = FIG / "signals_session.png"
    fig.savefig(p, dpi=150)
    plt.close(fig)
    return p


def fig_recency(r4):
    keys = ["nghệ sĩ đáp án đã nghe trong 30 ngày trước", "nghệ sĩ đáp án đã nghe trong 90 ngày trước",
            "nghệ sĩ đáp án đã nghe trong 365 ngày trước", "nghệ sĩ đáp án đã nghe (bất kỳ lúc nào)"]
    labels = ["30 ngày", "90 ngày", "365 ngày", "Toàn bộ lịch sử"]
    fig, ax = plt.subplots(figsize=(7.5, 3.2))
    vals = [r4[k] for k in keys]
    ax.barh(labels[::-1], vals[::-1], color=BLUE, height=0.6)
    for y, v in enumerate(vals[::-1]):
        ax.text(v, y, " " + pct(v), va="center", fontsize=8.5, color=INK)
    style(ax, "x")
    ax.set_xlim(0, 1)
    ax.set_title("Kịch bản A: nghệ sĩ của đáp án đã xuất hiện trong lịch sử gần đây", fontsize=10, loc="left", color=INK)
    fig.tight_layout()
    p = FIG / "signals_recency.png"
    fig.savefig(p, dpi=150)
    plt.close(fig)
    return p


# ---------------------------------------------------------------- report

def main():
    FIG.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(42)
    ds = load_dataset()
    learn = learn_mask(ds, "tune")
    support = item_user_support(ds, learn)
    art_support = np.bincount(ds.ev["artist"].values[learn], minlength=ds.n_artists)
    qa = build_queries(ds, VAL, "tune")
    qb = build_queries(ds, VAL, "tune", prefix=PREFIX_B)
    KNN, TR, s_lo = session_structures(ds, learn)
    offset = estimate_utc_offset(ds, learn)

    r12 = {"A": d1_d2(ds, qa, support, art_support), "B": d1_d2(ds, qb, support, art_support)}
    r3 = {"A": d3(ds, qa, KNN, s_lo, "A"), "B": d3(ds, qb, KNN, s_lo, "B")}
    r3c = d3c(ds, TR, s_lo, learn)
    r4 = d4(ds, qa)
    r5 = d5(ds, learn, offset, rng)
    wk = weekend_shares(ds, offset, qa)
    r6 = d6(ds, support, qa, qb)
    fig_session(r3["A"], r3["B"])
    fig_recency(r4)
    S = {"r12": r12, "r3": r3, "r3c": r3c, "r4": r4, "r5": r5, "wk": wk, "r6": r6}
    OUT.write_text(json.dumps(S, indent=2, ensure_ascii=False,
                              default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o)), encoding="utf-8")
    print(OUT)


V2_PARAMS = ROOT / "md" / "results" / "v2_params.json"
DEEZER_MATCH = "95,9% trong 16.145"        # as in report 4.5 (v2_report): old-catalogue artist names matched on Deezer
V2_SC = (("A", "A — đầu phiên, có lịch sử"), ("B", "B — giữa phiên, có lịch sử"),
         ("Acold", "Acold — người dùng mới, đầu phiên"), ("Bcold", "Bcold — người dùng mới, giữa phiên"),
         ("C", "C — bài kế tiếp (protocol bài báo)"))


def _v2_params():
    if not V2_PARAMS.exists():
        return None
    p = json.loads(V2_PARAMS.read_text(encoding="utf-8"))
    return {k: (p.get(k) or {}).get("params", {}) | {"_val": p.get(k) or {}} for k, _ in V2_SC} if "C" in p else None


def _pv(x):
    return f"{x:g}".replace(".", ",")


def d7_section():
    """D7 (added with v2, 07/12): genres and similar artists from Deezer. No stand-alone statistic like D1–D6: the
    signal is read from the weights validation chose for each scenario (md/results/v2_params.json)."""
    v2 = _v2_params()
    if not v2:
        return ""
    L = []
    w = L.append
    w("## D7 — Thể loại và nghệ sĩ tương tự (nguồn ngoài, v2)\n")
    w("Bộ dữ liệu gần như không có thông tin thể loại: genre/tag chỉ có trong metadata, phủ khoảng 13% số bài (D6). "
      "Phiên bản v2 bổ sung dữ liệu từ Deezer theo tên nghệ sĩ: 20 thể loại gốc (theo album) và danh sách 20 nghệ "
      f"sĩ \"related\" của mỗi nghệ sĩ; {DEEZER_MATCH} tên nghệ sĩ kho cũ đã tra cứu (các nghệ sĩ nhiều người nghe) "
      "khớp được với một nghệ sĩ trên Deezer. Do ở mức nghệ sĩ, thông tin này phủ cả các bài ít người nghe, nơi D6 "
      "còn thiếu. Biến thể *fine* ghép thêm genre/tag từ metadata của bộ dữ liệu; biến thể *coarse* chỉ dùng 20 "
      "thể loại của Deezer. Công thức được trình bày ở mục 4.5.\n")
    w("Khác với D1–D6, nguồn này không có số đo riêng; tín hiệu được đánh giá qua trọng số được chọn trên "
      "validation cho từng kịch bản (giá trị 0 nghĩa là không có cải thiện đo được).\n")
    w("| Kịch bản | Nghệ sĩ tương tự (β) | Thể loại (gen_w) |")
    w("| --- | --- | --- |")
    for k, lab in V2_SC:
        p = v2[k]
        g = p.get("gen_w", 0)
        w(f"| {lab} | {_pv(p.get('beta', 0))} | {_pv(g)}" + (f" ({p.get('gen_var', '')})" if g else "") + " |")
    w("")
    c = v2["C"]["_val"]
    w("- **Có lịch sử (A, B):** validation chọn β = 0 và trọng số thể loại = 0. Lịch sử nghệ sĩ dài (D2) đã phản ánh "
      "sở thích của người dùng; thể loại và nghệ sĩ tương tự không mang lại cải thiện đo được.")
    w("- **Người dùng mới (Acold, Bcold):** cả hai tín hiệu đều được chọn; tác dụng chủ yếu là mở rộng sang các nghệ "
      "sĩ người dùng chưa chọn (tăng đa dạng nghệ sĩ ở đầu phiên, tăng độ chính xác ở giữa phiên; mục 6.11).")
    if c.get("val_v1") is not None and c.get("val_diff_ci95"):
        lo, hi = c["val_diff_ci95"]
        w(f"- **Bài kế tiếp (C):** thể loại là tín hiệu Deezer duy nhất được chọn (trọng số "
          f"{_pv(v2['C'].get('gen_w', 0))}, β = 0); NDCG@10 trên validation của bộ v1 là {num(c['val_v1'])}, của bộ "
          f"v2 là {num(c['val_v2'])} (KTC 95% của hiệu {num(lo, 4)} … {num(hi, 4)}); do bộ v2 còn chọn lại một số "
          "trọng số khác (mục 4.5), hiệu này không chỉ đến từ thể loại. Kết quả trên tập kiểm tra được trình bày ở mục 6.2.")
    w("- **Rò rỉ nhỏ:** thể loại và nghệ sĩ tương tự của Deezer là dữ liệu hiện tại, có chứa các quan hệ hình thành "
      "sau 2009 (nhưng không chứa lượt nghe của người dùng Last.fm). Chỉ tên nghệ sĩ được gửi tới Deezer.\n")
    return "\n".join(L) + "\n"


def section(S=None):
    """Markdown lines for REPORT.md chapter 4 (headings at ##; the caller shifts them)."""
    S = S or json.loads(OUT.read_text(encoding="utf-8"))
    r12, r3, r3c, r4, r5, wk, r6 = (S[k] for k in ("r12", "r3", "r3c", "r4", "r5", "wk", "r6"))
    L = []
    w = L.append
    w("Với mỗi nguồn dữ liệu, nhóm dùng một số đo để kiểm tra nguồn đó có mang tín hiệu hay không. Các số đo chỉ "
      "dùng dữ liệu học (train, trước 08/06/2008) và truy vấn validation (A: 596, B: 595); đáp án của tập kiểm tra "
      "không được sử dụng. Mức cải thiện tương ứng khi đưa từng nguồn vào mô hình được trình bày ở mục 6.3.\n")

    w("## Tóm tắt\n")
    w("| Nguồn | Số đo chính (validation) | Tín hiệu | Kết quả trong mô hình |")
    w("| --- | --- | --- | --- |")
    w(f"| D1 dữ liệu mới | {pct(r12['A']['no_learning_data'])} đáp án A chưa có dữ liệu học; bài mới liên tục xuất hiện | Có | +20–28% NDCG trên tập kiểm tra |")
    w(f"| D2 nghệ sĩ | {pct(r12['A']['artist_in_user_history'])} (A) / {pct(r12['B']['artist_in_user_history'])} (B) đáp án thuộc nghệ sĩ người dùng đã nghe | **Mạnh** | ưa thích nghệ sĩ: ×2,5 (A), ×17 (B) |")
    w(f"| D3 phiên | {pct(r3['B']['cùng nghệ sĩ với 3 bài đầu phiên'])} đáp án B cùng nghệ sĩ với 3 bài đầu phiên, so với {pct(r3['A']['cùng nghệ sĩ với phiên trước (1)'])} (A, phiên trước) | **Mạnh ở B** | ItemKNN +45% (B), +7% (A) |")
    w(f"| D3c thứ tự | {pct(r3c['next_is_top1_successor'])} bài kế tiếp đúng là “bài hay đi sau nhất” trong train | **Mạnh** | Markov là thành phần chính ở C |")
    w(f"| D4 độ mới | {pct(r4['nghệ sĩ đáp án đã nghe trong 90 ngày trước'])} đáp án A thuộc nghệ sĩ nghe trong 90 ngày gần nhất / {pct(r4['nghệ sĩ đáp án đã nghe (bất kỳ lúc nào)'])} toàn bộ lịch sử | Vừa | +24% (A) |")
    w(f"| D5 giờ nghe | cosine phân bố nghệ sĩ cùng khung giờ {num(r5['slot_same'])} so với khác khung {num(r5['slot_diff'])} | Yếu | +2% (A) |")
    w(f"| D6 nội dung | phủ {pct(r6['audio']['bài'])} số bài, nhưng chỉ {pct(r6['audio']['đáp án val B chưa có dữ liệu học'])} đáp án B chưa có dữ liệu học | Hẹp, có rủi ro rò rỉ | Giai đoạn 2 |")
    v2 = _v2_params()
    if v2:
        w(f"| D7 thể loại, nghệ sĩ tương tự (Deezer, v2) | {DEEZER_MATCH} nghệ sĩ kho cũ đã tra khớp Deezer; ở mức nghệ sĩ "
          "nên phủ cả bài ít người nghe | Yếu khi có lịch sử, có ích khi thiếu | β = thể loại = 0 ở A, B; dùng cho "
          f"người dùng mới (mục 6.11) và ở C (trọng số thể loại {_pv(v2['C'].get('gen_w', 0))}) |")
    w("")

    w("## D1 — Dữ liệu mới (học lại trước khi chấm tập kiểm tra)\n")
    w("| | A | B |\n| --- | --- | --- |")
    w(f"| Đáp án validation chưa có trong dữ liệu học | {pct(r12['A']['no_learning_data'])} | {pct(r12['B']['no_learning_data'])} |")
    w(f"| …trong đó đã có người nghe sau T1, trước thời điểm gợi ý | {pct(r12['A']['no_data_but_heard_after_T1_before_t'])} | {pct(r12['B']['no_data_but_heard_after_T1_before_t'])} |")
    w("\nBài mới liên tục xuất hiện; một phần trong số đó đã có người nghe ngay trước thời điểm gợi ý nhưng sau "
      "mốc học, và việc học lại với dữ liệu mới nhất (D1) nắm bắt được phần này. Trên tập kiểm tra, D1 còn bổ sung "
      "66 người dùng có dữ liệu học (số truy vấn tăng từ 580 lên 646).\n")

    w("## D2 — Nghệ sĩ\n")
    w("| | A | B |\n| --- | --- | --- |")
    w(f"| Đáp án thuộc nghệ sĩ người dùng đã nghe trước đó | {pct(r12['A']['artist_in_user_history'])} | {pct(r12['B']['artist_in_user_history'])} |")
    w(f"| Đáp án chưa có dữ liệu học nhưng nghệ sĩ đã có | {pct(r12['A']['no_data_artist_known'])} | {pct(r12['B']['no_data_artist_known'])} |")
    w(f"| Trần độ phủ: chấm được theo bài | {pct(r12['A']['ceiling_items'])} | {pct(r12['B']['ceiling_items'])} |")
    w(f"| Trần độ phủ: theo bài hoặc nghệ sĩ | {pct(r12['A']['ceiling_items_or_artist'])} | {pct(r12['B']['ceiling_items_or_artist'])} |")
    w("\nĐa số bài mới mà người dùng nghe thuộc về nghệ sĩ họ đã biết; thông tin nghệ sĩ còn cho phép chấm điểm "
      "phần lớn các bài chưa ai nghe. Đây là lý do thành phần “ưa thích nghệ sĩ” đóng góp lớn nhất.\n")

    w("## D3 — Phiên nghe\n")
    w("| Đáp án validation … | A | B |\n| --- | --- | --- |")
    for k in r3["A"]:
        w(f"| {k} | {pct(r3['A'][k])} | {pct(r3['B'][k])} |")
    for k in ("cùng nghệ sĩ với 3 bài đầu phiên", "là láng giềng ItemKNN của 3 bài đầu phiên",
              "cùng nghệ sĩ với 3 bài đầu hoặc phiên trước"):
        w(f"| {k} | — | {pct(r3['B'][k])} |")
    w("\n![Phiên](results/figures/signals_session.png)\n")
    w("Ba bài đầu của chính phiên đó mang tín hiệu mạnh hơn nhiều so với các phiên trước, do đó kịch bản B "
      "dễ hơn A và D3 cải thiện B nhiều hơn hẳn.\n")

    w("## D3c — Thứ tự nghe trong phiên\n")
    w(f"Trên {r3c['pairs']:,} cặp bài liền nhau trong các phiên validation:\n".replace(",", "."))
    w("| Số đo | Tỷ lệ |\n| --- | --- |")
    w(f"| Bài trước có ít nhất một “bài đi sau” trong train | {pct(r3c['prev_song_has_successor_in_train'])} |")
    w(f"| Cặp (bài trước → bài sau) đã từng xuất hiện trong train | {pct(r3c['pair_seen_in_train'])} |")
    w(f"| Bài sau đúng là bài hay đi sau nhất trong train (Markov top-1) | {pct(r3c['next_is_top1_successor'])} |")
    w(f"| Bài sau cùng nghệ sĩ với bài trước | {pct(r3c['same_artist_as_prev'])} |")
    w(f"| Bài sau là bài người dùng đã từng nghe | {pct(r3c['next_is_repeat_for_user'])} |")
    w(f"\nMột nửa số cặp liền nhau có cùng nghệ sĩ; {pct(r3c['pair_seen_in_train'])} cặp đã từng xuất hiện đúng "
      f"thứ tự trong train, và chỉ riêng việc đoán “bài hay đi sau nhất” đã đúng {pct(r3c['next_is_top1_successor'])} "
      "(trong khi chọn ngẫu nhiên từ hàng trăm nghìn bài cho tỷ lệ gần như bằng 0). Đây là dấu hiệu người dùng "
      "nghe lại theo album/playlist, và cũng là lý do Markov mạnh ở kịch bản C (đoán bài kế tiếp).\n")

    w("## D4 — Độ mới\n")
    w("| Kịch bản A, đáp án validation | Tỷ lệ |\n| --- | --- |")
    for k, v in r4.items():
        w(f"| {k} | {pct(v)} |")
    w("\n![Độ mới](results/figures/signals_recency.png)\n")
    known = r4["nghệ sĩ đáp án đã nghe (bất kỳ lúc nào)"]
    w(f"Trong các đáp án thuộc nghệ sĩ người dùng đã biết, {pct(r4['nghệ sĩ đáp án đã nghe trong 365 ngày trước'] / known)} "
      f"là nghệ sĩ đã nghe trong năm gần nhất và {pct(r4['nghệ sĩ đáp án đã nghe trong 90 ngày trước'] / known)} trong "
      "90 ngày gần nhất; lịch sử cũ hơn một năm đóng góp ít, nên việc giảm trọng số lượt nghe cũ (τ = 90 ngày) có ích.\n")

    w("## D5 — Giờ nghe (giờ địa phương ước lượng)\n")
    w("| Khung giờ | 0–5h | 6–11h | 12–17h | 18–23h |\n| --- | --- | --- | --- | --- |")
    w("| Tỷ lệ lượt nghe (train) | " + " | ".join(pct(x) for x in r5["slot_share"]) + " |")
    w("\n| Cosine phân bố nghệ sĩ (chia đôi ngẫu nhiên lượt nghe mỗi người dùng) | Cùng nhóm | Khác nhóm | Số cặp cùng nhóm |")
    w("| --- | --- | --- | --- |")
    w(f"| Theo khung giờ | {num(r5['slot_same'])} | {num(r5['slot_diff'])} | {r5['slot_pairs']} |")
    w(f"| Ngày thường / cuối tuần | {num(r5['weekend_same'])} | {num(r5['weekend_diff'])} | {r5['weekend_pairs']} |")
    w("\n| Tỷ lệ cuối tuần | |\n| --- | --- |")
    for k, v in wk.items():
        w(f"| {k} | {pct(v)} |")
    gap = r5["slot_same"] - r5["slot_diff"]
    w(f"\nHai nửa được chia theo phiên (không theo lượt nghe) để tránh so sánh một phiên với chính nó. Chênh lệch "
      f"giữa cùng khung và khác khung là {num(gap)}: gu nghe có thay đổi theo giờ nhưng phần lớn nghệ sĩ vẫn giống "
      "nhau, nên D5 giúp ít (+2% ở A) vì vector khung giờ gần trùng với vector dài hạn. Truy vấn validation lệch "
      "về cuối tuần và truy vấn kiểm tra lệch về ngày thường do T1, T2 đều là Chủ nhật.\n")

    w("## D6 — Nội dung (audio, lời bài hát, metadata) — chỉ thống kê\n")
    cols = list(next(iter(r6.values())).keys())
    w("| Nguồn | " + " | ".join(cols) + " |")
    w("| --- | " + " | ".join("---" for _ in cols) + " |")
    for name, row in r6.items():
        w(f"| {name} | " + " | ".join(pct(row[c]) for c in cols) + " |")
    w("\n- Dữ liệu nội dung phủ khoảng 13% số bài nhưng chiếm phần lớn lượt nghe (các bài phổ biến). Với bài ít "
      "người nghe, nơi CF yếu, độ phủ thấp, nên thông tin nghệ sĩ (D2) hữu ích hơn nội dung ở giai đoạn 1.")
    w("- **Nguy cơ rò rỉ dữ liệu:** Top-50K được chọn theo lượt nghe trên toàn bộ nhật ký (kể cả giai đoạn kiểm "
      "tra); việc một bài có nội dung ngầm cho biết bài đó sẽ phổ biến. Dấu hiệu thể hiện ngay trong bảng: đáp án "
      "chưa ai nghe trong train lại có nội dung nhiều hơn đáp án có 1 người nghe, vì chúng trở nên phổ biến về "
      "sau. Ở giai đoạn 2, chỉ được dùng giá trị của nội dung, không dùng thông tin bài có nội dung hay không.\n")

    w(d7_section())

    w("## Cách tính\n")
    w("- Đáp án là bài mới đối với người dùng trong phiên truy vấn validation (A) hoặc ở lượt 4–10 (B), theo protocol.")
    w("- “Chưa có dữ liệu học” = 0 người nghe trong train. ItemKNN: top-100 láng giềng mỗi bài, học trên train.")
    w("- D3c: cặp liền nhau trong cùng phiên validation; “bài hay đi sau nhất” = bài có số lần đi sau lớn nhất trong train.")
    w("- D5: giờ địa phương ước lượng từ giờ ít nghe nhất ≈ 5h; cosine tính trên người dùng có ≥ 50 lượt nghe ở mỗi nửa của mỗi nhóm.\n")
    return L


if __name__ == "__main__":
    main()
