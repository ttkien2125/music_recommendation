"""Flow diagrams for md/REPORT.md (figures flow_*.png), drawn with matplotlib only.

flow_pipeline      mục 3.1 / 3.6  tín hiệu → thành phần → tổng có trọng số → Top-10
flow_split         mục 4.1        chia dữ liệu theo thời gian và quy trình chấm
flow_selection     Phụ lục A.1    các vòng chọn tham số
flow_architecture  mục 5.1        kiến trúc ứng dụng
flow_userflow      mục 5.2        luồng sử dụng
flow_study         mục 4.7        một buổi thử nghiệm với người dùng

Run: .venv\\Scripts\\python -m scripts.flow_diagrams
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from matplotlib.transforms import Bbox

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "md" / "results" / "figures"
BLUE, ORANGE, GRAY, INK, INK2, GRID = "#2a78d6", "#eb6834", "#8a8984", "#0b0b0b", "#52514e", "#e4e3df"

plt.rcParams["font.family"] = "DejaVu Sans"

# kind → (fill, edge, text colour)
KINDS = {
    "in": ("#f4f3f0", GRAY, INK),
    "comp": ("#e9f1fb", BLUE, INK),
    "comp2": ("#cfe1f6", BLUE, INK),
    "key": (BLUE, BLUE, "white"),
    "warn": ("#fdeee7", ORANGE, INK),
    "plain": ("white", BLUE, INK),
}
FS_T, FS_B = 9, 8.5  # title / body font size


class Box:
    def __init__(self, cx, cy, w, h):
        self.cx, self.cy, self.w, self.h = cx, cy, w, h

    def l(self, dy=0.0):
        return (self.cx - self.w / 2, self.cy + dy)

    def r(self, dy=0.0):
        return (self.cx + self.w / 2, self.cy + dy)

    def t(self, dx=0.0):
        return (self.cx + dx, self.cy + self.h / 2)

    def b(self, dx=0.0):
        return (self.cx + dx, self.cy - self.h / 2)


def canvas(w, h):
    fig = plt.figure(figsize=(w, h))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.axis("off")
    return fig, ax


def lines(ax, cx, cy, items, color=INK):
    """Draw (text, bold, size) lines centred as one block around (cx, cy)."""
    pitch = [s * 1.38 / 72 for _, _, s in items]
    y = cy + sum(pitch) / 2
    for (txt, bold, size), p in zip(items, pitch):
        ax.text(cx, y - p / 2, txt, ha="center", va="center", fontsize=size,
                fontweight="bold" if bold else "normal", color=color, zorder=5)
        y -= p


def box(ax, cx, cy, w, h, title="", body="", kind="comp", ls="-", text=True):
    fc, ec, tc = KINDS[kind]
    ax.add_patch(FancyBboxPatch((cx - w / 2, cy - h / 2), w, h, boxstyle="round,pad=0,rounding_size=0.08",
                                fc=fc, ec=ec, lw=1.1, ls=ls, zorder=2))
    if text:
        items = [(t, True, FS_T) for t in title.split("\n") if title]
        items += [(t, False, FS_B) for t in body.split("\n") if body]
        lines(ax, cx, cy, items, color=tc)
    return Box(cx, cy, w, h)


def arrow(ax, p, q, rad=0.0, ls="-", color=INK2, both=False, lw=1.2):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="<|-|>" if both else "-|>", mutation_scale=11, lw=lw,
                                 color=color, ls=ls, connectionstyle=f"arc3,rad={rad}",
                                 shrinkA=0, shrinkB=0, zorder=3))


def label(ax, x, y, s, ha="center", va="center", size=8, color=INK2, bold=False, style="normal"):
    ax.text(x, y, s, ha=ha, va=va, fontsize=size, color=color, zorder=5,
            fontweight="bold" if bold else "normal", fontstyle=style)


def save(fig, name):
    """Crop to the drawn content (the axes span the whole canvas, so 'tight' alone would not)."""
    FIG.mkdir(parents=True, exist_ok=True)
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    ax = fig.axes[0]
    ext = Bbox.union([a.get_window_extent(r) for a in [*ax.patches, *ax.texts, *ax.lines]])
    ext = ext.transformed(fig.dpi_scale_trans.inverted()).padded(0.08)
    fig.savefig(FIG / name, dpi=200, facecolor="white", bbox_inches=ext)
    plt.close(fig)
    print("saved", FIG / name)


# ---------------------------------------------------------------- 1. pipeline
def pipeline():
    fig, ax = canvas(10, 3.95)
    rows = [3.2, 2.55, 1.9, 1.25, 0.6]
    c1, w1, c2, w2 = 1.15, 2.1, 4.05, 2.7
    label(ax, c1, 3.72, "Tín hiệu đầu vào", size=9, color=INK, bold=True)
    label(ax, c2, 3.72, "Thành phần", size=9, color=INK, bold=True)
    label(ax, 7.85, 3.72, "Lai ghép", size=9, color=INK, bold=True)

    i_hist = box(ax, c1, rows[0], w1, 0.42, "", "Lịch sử nghe", "in")
    i_art = box(ax, c1, rows[1], w1, 0.42, "", "Nghệ sĩ đã nghe", "in")
    i_ses = box(ax, c1, (rows[2] + rows[3]) / 2, w1, 0.42, "", "Phiên hiện tại", "in")
    i_dz = box(ax, c1, rows[4], w1, 0.5, "Deezer", "nghệ sĩ tương tự, thể loại", "in")

    comps = [
        box(ax, c2, rows[0], w2, 0.5, "Implicit ALS", "time-decay + khung giờ"),
        box(ax, c2, rows[1], w2, 0.42, "Ưa thích nghệ sĩ"),
        box(ax, c2, rows[2], w2, 0.42, "ItemKNN theo phiên"),
        box(ax, c2, rows[3], w2, 0.42, "Xích Markov bậc 1"),
        box(ax, c2, rows[4], w2, 0.42, "Nghệ sĩ tương tự, thể loại"),
    ]
    arrow(ax, i_hist.r(), comps[0].l())
    arrow(ax, i_art.r(), comps[1].l())
    arrow(ax, i_ses.r(0.06), comps[2].l())
    arrow(ax, i_ses.r(-0.06), comps[3].l())
    arrow(ax, i_dz.r(), comps[4].l())

    s = box(ax, 6.75, rows[2], 1.35, 0.8, "Tổng có\ntrọng số", "", "comp2")
    for c in comps:
        arrow(ax, c.r(), s.l((c.cy - s.cy) * 0.12))
    o = box(ax, 8.95, rows[2], 1.9, 0.8, "Top-10 bài\nchưa nghe", "+ lý do gợi ý", "key")
    arrow(ax, s.r(), o.l())
    save(fig, "flow_pipeline.png")


# ---------------------------------------------------------------- 2. split
def split():
    fig, ax = canvas(10, 2.75)
    x0, x3 = 0.3, 9.6
    t1 = x0 + 0.70 * (x3 - x0)
    t2 = x0 + 0.85 * (x3 - x0)
    yb, hb = 2.1, 0.62
    box(ax, (x0 + t1) / 2, yb, t1 - x0 - 0.04, hb, "Train", "294.971 phiên", "comp")
    box(ax, (t1 + t2) / 2, yb, t2 - t1 - 0.04, hb, "Validation", "63.194 phiên", "comp2")
    box(ax, (t2 + x3) / 2, yb, x3 - t2 - 0.04, hb, "Tập kiểm tra", "63.210 phiên", "warn")

    ya = 1.55
    arrow(ax, (x0, ya), (9.95, ya), color=INK2)
    for x, s in [(t1, "T1 = 08/06/2008"), (t2, "T2 = 30/11/2008")]:
        ax.plot([x, x], [ya - 0.07, yb + hb / 2 + 0.06], color=INK2, lw=0.9, ls=(0, (3, 2)), zorder=4)
        label(ax, x, ya - 0.2, s, size=8.5, color=INK)
    label(ax, 9.95, ya - 0.2, "thời gian", ha="right", size=8)

    yp, hp, wp = 0.72, 0.62, 2.7
    p1 = box(ax, 1.65, yp, wp, hp, "1. Chọn tham số", "học trên train, chấm validation", "comp")
    p2 = box(ax, 5.0, yp, wp, hp, "2. Học lại", "trên train + validation", "comp2")
    p3 = box(ax, 8.35, yp, wp, hp, "3. Chấm tập kiểm tra", "đúng một lần", "warn")
    arrow(ax, p1.r(), p2.l())
    arrow(ax, p2.r(), p3.l())
    save(fig, "flow_split.png")


# ---------------------------------------------------------------- 3. selection
def selection():
    fig, ax = canvas(10, 1.85)
    w, g, x = 1.45, 0.2, 0.15
    cy, h = 1.2, 1.0
    spec = [
        ("Vòng 1", "grid search\nALS gốc", "comp"),
        ("Vòng 2", "thêm từng\nnguồn dữ liệu\nablation", "comp"),
        ("Vòng 3", "tinh chỉnh\nđồng thời\ncác trọng số", "comp"),
        ("Bước cuối", "nghệ sĩ tương tự,\nthể loại", "comp"),
        ("Cố định", "bộ tham số\ncủa mỗi kịch bản", "in"),
        ("Tập kiểm tra", "chấm\nmột lần", "warn"),
    ]
    bs = []
    for i, (t, b, k) in enumerate(spec):
        bs.append(box(ax, x + w / 2 + i * (w + g), cy, w, h, t, b, k))
    for a, b in zip(bs, bs[1:]):
        arrow(ax, a.r(), b.l())

    yb = cy - h / 2 - 0.14
    xa, xb = bs[0].l()[0], bs[3].r()[0]
    ax.plot([xa, xa, xb, xb], [yb + 0.07, yb, yb, yb + 0.07], color=BLUE, lw=1.0)
    label(ax, (xa + xb) / 2, yb - 0.16, "chỉ dùng validation, tiêu chí NDCG@10", size=8.5, color=BLUE)
    label(ax, bs[5].cx, yb - 0.16, "không dùng để chọn", size=8.5, color=ORANGE)
    save(fig, "flow_selection.png")


# ---------------------------------------------------------------- 4. architecture
def architecture():
    fig, ax = canvas(10, 2.85)
    web = box(ax, 1.15, 1.95, 2.0, 0.7, "Ứng dụng web", "React", "in")

    cx0, cx1, cy0, cy1 = 3.2, 6.4, 0.15, 2.75
    ax.add_patch(FancyBboxPatch((cx0, cy0), cx1 - cx0, cy1 - cy0, boxstyle="round,pad=0,rounding_size=0.1",
                                fc="#f7fafe", ec=BLUE, lw=1.1, zorder=1))
    label(ax, (cx0 + cx1) / 2, 2.52, "API Python", size=9.5, color=INK, bold=True)
    mid = (cx0 + cx1) / 2
    srv = box(ax, mid, 1.95, 2.7, 0.46, "Máy chủ HTTP", "", "comp")
    box(ax, mid, 1.3, 2.7, 0.46, "Bộ gợi ý", "mô hình học sẵn", "comp")
    box(ax, mid, 0.65, 2.7, 0.46, "Kho bài mới", "", "comp")

    arrow(ax, web.r(), srv.l(), both=True)
    label(ax, (web.r()[0] + srv.l()[0]) / 2, 2.12, "HTTP/JSON", size=8.5)

    dz = box(ax, 8.75, 1.95, 2.3, 0.7, "Deezer API", "đoạn nghe thử 30 giây", "in")
    log = box(ax, 8.75, 0.65, 2.3, 0.7, "Nhật ký phản hồi", "♥ / ⊘, lượt nghe, danh sách", "warn")
    arrow(ax, (cx1, 1.95), dz.l(), both=True)
    label(ax, (cx1 + dz.l()[0]) / 2, 2.12, "▶ nghe thử", size=8.5)
    arrow(ax, (cx1, 0.65), log.l())
    label(ax, (cx1 + log.l()[0]) / 2, 0.82, "ghi", size=8.5)
    save(fig, "flow_architecture.png")


# ---------------------------------------------------------------- 5. user flow
def userflow():
    fig, ax = canvas(10, 3.3)
    w, g, cy, h = 2.1, 0.45, 1.9, 0.85
    xs = [0.125 + w / 2 + i * (w + g) for i in range(4)]
    b1 = box(ax, xs[0], cy, w, h, "Khai báo sở thích", "nghệ sĩ, bài hát", "in")
    b2 = box(ax, xs[1], cy, w, h, "Gợi ý đầu phiên", "10 bài + lý do", "comp")
    b3 = box(ax, xs[2], cy, w, h, "Phản hồi", "▶ nghe thử, ♥ / ⊘\n+ đưa vào phiên", "comp")
    b4 = box(ax, xs[3], cy, w, h, "Cập nhật gợi ý", "theo phiên, ngay\nsau mỗi bài", "key")
    for a, b in [(b1, b2), (b2, b3), (b3, b4)]:
        arrow(ax, a.r(), b.l())
    arrow(ax, b4.t(), b3.t(), rad=0.45)
    label(ax, (xs[2] + xs[3]) / 2, cy + h / 2 + 0.72, "lặp lại sau mỗi bài", size=8.5)

    m = box(ax, xs[1], 0.45, 2.9, 0.62, "Đổi chế độ", "Chính xác / Cân bằng / Khám phá", "in", ls="--")
    n = box(ax, xs[3], 0.45, 2.1, 0.62, "Bài mới phát hành", "5 bài từ kho mới", "in", ls="--")
    arrow(ax, m.t(), b2.b(), ls="--")
    label(ax, xs[1] + 0.1, 1.12, "bất cứ lúc nào", ha="left", size=8, style="italic")
    arrow(ax, b4.b(), n.t(), ls="--")
    label(ax, xs[3] + 0.1, 1.12, "hiển thị kèm", ha="left", size=8, style="italic")
    save(fig, "flow_userflow.png")


# ---------------------------------------------------------------- 6. user study
def study():
    fig, ax = canvas(10, 2.55)
    ws = [1.5, 2.4, 1.65, 1.55, 1.45]
    g, cy, h = 0.32, 0.95, 0.9
    xs, x = [], 0.085
    for w in ws:
        xs.append(x + w / 2)
        x += w + g

    b1 = box(ax, xs[0], cy, ws[0], h, "Biểu mẫu", "3 nghệ sĩ,\n3 bài yêu thích", "in")
    h2 = 1.5
    b2 = box(ax, xs[1], cy, ws[1], h2, kind="plain", text=False)
    lines(ax, xs[1], cy + 0.5, [("Danh sách 10 bài", True, FS_T), ("xáo trộn, ẩn nguồn", False, FS_B)])
    for dy, s, k in [(0.07, "5 bài mô hình chính", "comp"), (-0.23, "2 bài nghệ sĩ mới, kho cũ", "comp2"),
                     (-0.53, "3 bài kho mới từ 2010", "warn")]:
        box(ax, xs[1], cy + dy, ws[1] - 0.24, 0.25, "", s, k)
    b3 = box(ax, xs[2], cy, ws[2], h, "Chấm từng bài", "♥ / ⊘\nnghe thử 30 giây", "comp")
    b4 = box(ax, xs[3], cy, ws[3], h, "Bấm +", "đưa 1 bài\nvào phiên", "comp")
    b5 = box(ax, xs[4], cy, ws[4], h, "Phiếu hài lòng", "4 câu", "key")
    for a, b in [(b1, b2), (b2, b3), (b3, b4), (b4, b5)]:
        arrow(ax, a.r(), b.l())
    arrow(ax, b4.t(), b2.t(0.6), rad=0.32)
    label(ax, (xs[2] + xs[3]) / 2 - 0.4, 2.3, "danh sách mới, lặp 5–10 vòng", size=8.5)
    save(fig, "flow_study.png")


def main():
    pipeline()
    split()
    selection()
    architecture()
    userflow()
    study()


if __name__ == "__main__":
    main()
