"""Single project report → md/REPORT.md + md/REPORT.html (self-contained, figures embedded).

Chapters come from: scripts/report_text/*.md (hand-written: data overview, evaluation protocol),
scripts/signal_statistics.section() (md/results/signals.json), scripts/parameter_report.section() and
scripts/baseline_report.parts() (md/results/*.json). Nothing reads test data; test results are the
files written once by run_experiments step7_test.

Run: .venv\\Scripts\\python -m scripts.build_report
"""

import base64
import re
from pathlib import Path

from scripts import baseline_report, parameter_report, signal_statistics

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


def number(text, ch):
    """Prefix level-3 headings with ch.k (chapters generated without numbers)."""
    k = 0

    def rep(m):
        nonlocal k
        k += 1
        return f"### {ch}.{k} {m.group(1)}"
    return re.sub(r"^### (.+)$", rep, text, flags=re.M)


def build():
    b = baseline_report.parts()
    L = []
    w = L.append
    w(f"# {TITLE}\n")
    w("Nhóm 3 · IT4613 Hệ gợi ý · Đỗ Đức Thành, Lưu Trọng Nghĩa, Trần Trung Kiên · 19/11/2026\n")
    w("Dữ liệu MMMR-Data-LLM (LastFM-1K). Số liệu sinh tự động từ `md/results/*.json` bằng "
      "`scripts/build_report.py`. Lịch sử quá trình làm: [tasks/HISTORY.md](../tasks/HISTORY.md).\n")
    w("**Mục lục:** 1. Tóm tắt · 2. Dữ liệu · 3. Protocol đánh giá · 4. Tín hiệu trong dữ liệu (D1–D6) · "
      "5. Mô hình · 6. Quy trình chọn tham số · 7. Kết quả · 8. Kiểm soát chất lượng, giới hạn, hướng tiếp · "
      "Phụ lục\n")

    w("## 1. Tóm tắt\n")
    w(b["summary"])
    w("### Ba kịch bản đánh giá\n")
    w(b["scenarios"])

    w("## 2. Dữ liệu\n")
    w(shift((TEXT / "data.md").read_text(encoding="utf-8")))

    w("\n## 3. Protocol đánh giá\n")
    w(shift((TEXT / "protocol.md").read_text(encoding="utf-8")))

    w("\n## 4. Tín hiệu trong dữ liệu (D1–D6)\n")
    w(number(shift(signal_statistics.section()), 4))

    w("## 5. Mô hình\n")
    w(b["model"])

    w("## 6. Quy trình chọn tham số\n")
    w(number(shift(parameter_report.section()), 6))

    w("## 7. Kết quả\n")
    w("### 7.1 Kết quả test kịch bản A và B\n")
    w(b["test_ab"])
    w("### 7.2 Kịch bản C — so với bài báo gốc\n")
    w(b["test_c"])
    w("### 7.3 Đóng góp của từng nguồn dữ liệu (ablation trên validation)\n")
    w(b["ablation"])
    w("### 7.4 Long tail\n")
    w(b["longtail"])
    w("### 7.5 Vì sao CF theo phiên vượt mô hình đa phương thức của bài báo\n")
    w(b["why"])

    w("## 8. Kiểm soát chất lượng, giới hạn và hướng tiếp\n")
    w("### 8.1 Kiểm soát chất lượng\n")
    w(b["qc"])
    w("### 8.2 Giới hạn\n")
    w(b["limits"])
    w("### 8.3 Đề xuất giai đoạn 2\n")
    w(b["phase2"])

    w("## Phụ lục — Tham số đã chốt và cách chạy lại\n")
    w(b["appendix"])
    OUT.write_text("\n".join(L), encoding="utf-8")
    export_html()
    return OUT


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
