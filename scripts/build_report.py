"""Single project report → md/REPORT.md + md/REPORT.html (self-contained, figures embedded).

Chapter outline follows the project requirements of lecture L0 (problem, method, functions and usage, reused
work, difficulties, discussion and future work). Chapters come from: scripts/report_text/*.md (hand-written
text), scripts/signal_statistics.section() (md/results/signals.json), scripts/parameter_report.section(),
scripts/baseline_report.parts() and scripts/l8_report.parts() (md/results/*.json). Nothing reads test data; test results are the
files written once by run_experiments step7_test.

Run: .venv\\Scripts\\python -m scripts.build_report
"""

import base64
import re
from pathlib import Path

from scripts import baseline_report, l8_report, parameter_report, signal_statistics, v2_report

ROOT = Path(__file__).resolve().parents[1]
MD = ROOT / "md"
TEXT = Path(__file__).resolve().parent / "report_text"
OUT = MD / "REPORT.md"
TITLE = "Gợi ý bài hát bằng lọc cộng tác khai thác dữ liệu nghe nhạc"


def shift(lines, n=1):
    """Demote markdown headings by n levels (outside code fences)."""
    text = "\n".join(lines) if isinstance(lines, list) else lines
    out, fence = [], False
    for line in text.splitlines():
        if line.startswith("```"):
            fence = not fence
        if not fence and re.match(r"^#{1,5} ", line):
            line = "#" * n + line
        out.append(line)
    return "\n".join(out)


def number(text, ch, first=1):
    """Prefix level-3 headings with ch.k, k counting from `first` (chapters generated without numbers)."""
    k = first - 1

    def rep(m):
        nonlocal k
        k += 1
        return f"### {ch}.{k} {m.group(1)}"
    return re.sub(r"^### (.+)$", rep, text, flags=re.M)


def text(name):
    return (TEXT / name).read_text(encoding="utf-8").rstrip() + "\n"


CHAPTERS = ["1. Giới thiệu bài toán", "2. Dữ liệu và bias", "3. Tín hiệu khai thác cho lọc cộng tác (D1–D7)",
            "4. Phương pháp", "5. Thiết kế đánh giá offline và online", "6. Kết quả và thảo luận",
            "7. Hệ thống thử nghiệm", "8. Dữ liệu, gói phần mềm và phương pháp sử dụng lại",
            "9. Khó khăn và cách giải quyết", "10. Kết luận và hướng phát triển"]


def build():
    b = baseline_report.parts()
    e = l8_report.parts()
    v = v2_report.parts()
    L = []
    w = L.append
    ch = iter(CHAPTERS)
    w(f"# {TITLE}\n")
    w("Nhóm 3 · IT4613 Hệ gợi ý · Đỗ Đức Thành, Lưu Trọng Nghĩa, Trần Trung Kiên · báo cáo ngày 10/12/2026\n")
    w("Dữ liệu: MMMR-Data-LLM (LastFM-1K). Mọi số liệu trong báo cáo được sinh tự động từ kết quả thí nghiệm; "
      "cách chạy lại được trình bày ở Phụ lục B.\n")
    w("**Mục lục:** " + " · ".join(CHAPTERS) + " · Phụ lục A. Quy trình chọn tham số · "
      "Phụ lục B. Tham số đã chốt và cách chạy lại\n")

    w(f"## {next(ch)}\n")
    w(number(shift(text("intro.md")), 1) + "\n")
    w("### 1.2 Kết quả chính\n")
    w(b["summary"])
    w(e["summary"])
    w(v["summary"])
    w("### 1.3 Ba kịch bản đánh giá\n")
    w(b["scenarios"])

    w(f"## {next(ch)}\n")
    w(shift(text("data.md")) + "\n")
    w("\n### 2.4 Bias trong dữ liệu (theo bài giảng L8)\n")
    w(e["data_bias"])

    w(f"## {next(ch)}\n")
    w(number(shift(signal_statistics.section()), 3) + "\n")

    w(f"## {next(ch)}\n")
    w(number(shift(text("method.md")), 4) + "\n")
    w("### 4.2 Các thành phần và công thức chấm điểm\n")
    w(b["model"])
    w(number(shift(text("method_hybrid.md")), 4, first=3) + "\n")
    w(v["method"])

    w(f"\n## {next(ch)}\n")
    w(shift(text("protocol.md")) + "\n")
    w("\n### 5.12 Đối chiếu thiết kế đánh giá với bài giảng L8\n")
    w(e["eval_l8"])
    w("### 5.13 Đánh giá online\n")
    w(e["online"])
    w(v["online_shelf"])
    w("### 5.14 Kiểm soát chất lượng\n")
    w(b["qc"])
    w("### 5.15 Đánh giá v2 và người dùng mới\n")
    w(v["protocol"])

    w(f"## {next(ch)}\n")
    w("### 6.1 Kết quả trên tập kiểm tra: kịch bản A và B\n")
    w(b["test_ab"])
    w(e["accuracy"])
    w("### 6.2 Kịch bản C — so với bài báo gốc\n")
    w(b["test_c"])
    w("#### Đáp án là bài nghe lại hay bài mới\n")
    w(e["c_kind"])
    w(v["c"])
    w("### 6.3 Đóng góp của từng nguồn dữ liệu (ablation trên validation)\n")
    w(b["ablation"])
    w("### 6.4 Gợi ý cập nhật theo từng bài trong phiên\n")
    w(e["session"])
    w("### 6.5 Ngoài độ chính xác: độ mới, đa dạng, nghệ sĩ quen\n")
    w(e["beyond"])
    w("### 6.6 Long tail và hiệu chỉnh popularity bias (IPS)\n")
    w(b["longtail"])
    w(e["ips"])
    w("### 6.7 Theo mức độ hoạt động của người dùng\n")
    w(e["activity"])
    w("### 6.8 Chế độ khám phá: đường đánh đổi\n")
    w(e["explore"])
    w("### 6.9 Vì sao CF theo phiên vượt mô hình đa phương thức của bài báo\n")
    w(b["why"])
    w("### 6.10 Học được bias có phải điểm cộng?\n")
    w(e["bias_discussion"])
    w("### 6.11 v2 và người dùng mới\n")
    w(v["results"])

    w(f"## {next(ch)}\n")
    w(number(shift(text("system.md")), 7) + "\n")
    w("### 7.5 Kho bài mới, danh sách bài mới phát hành và nghe thử\n")
    w(v["catalogue"])
    w(f"\n## {next(ch)}\n")
    w(number(shift(text("reuse.md")), 8) + "\n")
    w(f"\n## {next(ch)}\n")
    w(text("difficulties.md"))
    w(f"\n## {next(ch)}\n")
    w(number(shift(text("conclusion.md")), 10) + "\n")

    w("\n## Phụ lục A — Quy trình chọn tham số\n")
    w(number(shift(parameter_report.section()), "A") + "\n")
    w("## Phụ lục B — Tham số đã chốt và cách chạy lại\n")
    w(b["appendix"])
    doc = "\n".join(L)
    for old, new in DATA_LABELS.items():
        doc = doc.replace(old, new)
    OUT.write_text(doc, encoding="utf-8")
    export_html()
    return OUT


# Row / column labels stored as keys in result files written earlier (signals.json, l8_eval_c.json,
# session_curve_cold.json); renamed here for the report so the experiments need not be rerun.
DATA_LABELS = {"tất cả phiên (toàn log)": "tất cả phiên (toàn bộ nhật ký)",
               "truy vấn test A (Bước 2)": "truy vấn tập kiểm tra A",
               "Bài mới với user": "Bài mới với người dùng",
               "quy tắc của app": "quy tắc của ứng dụng"}


CSS = """body{font-family:system-ui,sans-serif;max-width:1120px;margin:32px auto;padding:0 20px;color:#172033;background:white;line-height:1.65}
h1,h2,h3,h4{line-height:1.3}h2{margin-top:2.2em;border-bottom:2px solid #dbe3ef;padding-bottom:.4em}h3{margin-top:1.8em}
table{display:block;overflow-x:auto;border-collapse:collapse;margin:20px 0;font-size:.92rem}
th,td{border:1px solid #dbe3ef;padding:8px 12px;white-space:nowrap}th{background:#eef3fb;text-align:left}
tr:nth-child(even){background:#f8fafc}a{color:#1d4ed8}code{overflow-wrap:anywhere;background:#f1f5f9;padding:2px 4px}
pre{overflow-x:auto;padding:16px;background:#f1f5f9}pre code{white-space:pre}img{max-width:100%;height:auto}
details{margin:12px 0;padding:8px 14px;border:1px solid #dbe3ef;border-radius:6px}summary{cursor:pointer;font-weight:600}
@media (max-width:640px){body{margin:16px auto;padding:0 16px}}
@media print{body{max-width:none;margin:0;font-size:10pt}table{font-size:8pt;display:table}th,td{padding:4px;white-space:normal}h2,h3{break-after:avoid}img{break-inside:avoid}details{border:none}}"""


def export_html():
    from markdown_it import MarkdownIt
    html = MarkdownIt("commonmark", {"html": True}).enable("table").render(OUT.read_text(encoding="utf-8"))

    def embed(m):
        p = MD / m.group(1)
        if not p.exists():
            return m.group(0)
        return f'src="data:image/png;base64,{base64.b64encode(p.read_bytes()).decode("ascii")}"'

    html = re.sub(r'src="([^"]+\.png)"', embed, html)
    OUT.with_suffix(".html").write_text(
        '<!DOCTYPE html>\n<html lang="vi"><head><meta charset="UTF-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f"<title>Báo cáo nhóm 3</title><style>{CSS}</style></head><body>{html}</body></html>",
        encoding="utf-8")


if __name__ == "__main__":
    print(build())
