"""Single project report → md/REPORT.md + md/REPORT.html (self-contained, figures embedded).

Chapter outline: introduction, data (with the signal analysis), methods (each method, then the hybrid),
experiments (setup once, then design + result per question), test system, reused work, difficulties, conclusion;
details for careful readers in appendices A–E. Chapters come from scripts/report_text/*.md (hand-written text),
scripts/signal_statistics, scripts/parameter_report.section(), and the parts() of scripts/baseline_report,
l8_report and v2_report (md/results/*.json). Level-3 headings are numbered in build order by chapter(). Nothing
reads test data; test results are the files written once by run_experiments step7_test.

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


CHAPTERS = ["1. Giới thiệu", "2. Dữ liệu", "3. Phương pháp", "4. Thực nghiệm và kết quả", "5. Hệ thống thử nghiệm",
            "6. Dữ liệu, thư viện và phương pháp tham khảo", "7. Khó khăn và cách giải quyết",
            "8. Kết luận và hướng phát triển"]
APPENDICES = ["A. Quy trình chọn tham số", "B. Tham số đã chốt và cách chạy lại",
              "C. Chi tiết phân tích tín hiệu", "D. Chi tiết thiết kế đánh giá",
              "E. Chi tiết thử nghiệm với người dùng"]


def chapter(ch, *blocks):
    """Join blocks (text with `### Title` headings, numbered or not) and number the level-3 headings ch.1, ch.2…
    in order of appearance, so sections can be added or removed without renumbering by hand."""
    body = "\n".join(x.rstrip() + "\n" for x in blocks if x and x.strip())
    body = re.sub(r"^### (?:[0-9A-Z]+\.\d+ )?(.+)$", r"### \1", body, flags=re.M)
    return number(body, ch)


def h(title):
    return f"### {title}\n"


def build():
    b = baseline_report.parts()
    e = l8_report.parts()
    v = v2_report.parts()
    L = []
    w = L.append
    w(f"# {TITLE}\n")
    w("Nhóm 3 · IT4613 Hệ gợi ý · Đỗ Đức Thành, Lưu Trọng Nghĩa, Trần Trung Kiên · báo cáo ngày 10/12/2026\n")
    w("**Mục lục:** " + " · ".join(["Lời nói đầu"] + CHAPTERS + ["Tài liệu tham khảo"]
                                   + [f"Phụ lục {a}" for a in APPENDICES]) + "\n")
    ch = iter(CHAPTERS)

    w("## Lời nói đầu\n")
    w(text("preface.md"))

    w("## Phân công công việc\n")
    w(text("team.md"))

    w(f"## {next(ch)}\n")
    w(chapter(1, shift(text("intro.md"))))

    w(f"## {next(ch)}\n")
    w(chapter(2, shift(text("data.md")),
              h("Hạn chế và bias của dữ liệu"), e["data_bias"],
              h("Phân tích tín hiệu cho lọc cộng tác"), signal_statistics.summary_section()))

    w(f"## {next(ch)}\n")
    w(chapter(3, shift(text("method.md")),
              h("Nghệ sĩ tương tự và thể loại"), v["method"]))

    w(f"## {next(ch)}\n")
    w(chapter(4, h("Thiết lập thực nghiệm"), b["setup"], text("protocol.md"), v["protocol"],
              h("So sánh với baseline"), b["baselines"],
              h("Đóng góp của từng thành phần"), b["ablation"],
              h("Cập nhật gợi ý trong phiên"), e["session"],
              h("Long tail và popularity bias"), b["longtail"], e["ips"],
              h("Người dùng mới"), v["results"],
              h("Thử nghiệm với người dùng"), e["online"], v["online_shelf"]))

    w(f"## {next(ch)}\n")
    w(chapter(5, shift(text("system.md")),
              h("Ba chế độ gợi ý"), v["modes"], e["explore"],
              h("Kho bài mới và khối bài mới phát hành"), v["catalogue"], v["shelf"]))

    w(f"## {next(ch)}\n")
    w(chapter(6, shift(text("reuse.md"))))
    w(f"## {next(ch)}\n")
    w(text("difficulties.md"))
    w(f"## {next(ch)}\n")
    w(chapter(8, shift(text("conclusion.md"))))

    w("## Tài liệu tham khảo\n")
    w(text("references.md"))

    a = iter(APPENDICES)
    w(f"## Phụ lục {next(a)}\n")
    w(chapter("A", shift(parameter_report.section())))
    w(f"## Phụ lục {next(a)}\n")
    w(b["appendix"])
    w(f"## Phụ lục {next(a)}\n")
    w(chapter("C", shift(signal_statistics.section())))
    w(f"## Phụ lục {next(a)}\n")
    w(chapter("D", shift(text("protocol_detail.md"))))
    w(f"## Phụ lục {next(a)}\n")
    w(e["online_appendix"])
    w(v["online_appendix"])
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
    from html import escape
    from markdown_it import MarkdownIt
    # Formulas ($...$, $$...$$) are hidden from markdown-it, which would read _ and * as emphasis, then put back for
    # MathJax as \(...\) and \[...\].
    maths = []

    def hide(m):
        maths.append((m.group(1) is not None, m.group(1) if m.group(1) is not None else m.group(2)))
        return f"MATHX{len(maths) - 1}X"

    md = re.sub(r"\$\$(.+?)\$\$|(?<![\\$])\$([^$\n]+?)\$", hide, OUT.read_text(encoding="utf-8"), flags=re.S)
    html = MarkdownIt("commonmark", {"html": True}).enable("table").render(md)
    html = re.sub(r"MATHX(\d+)X", lambda m: (lambda d, t: f"\\[{escape(t)}\\]" if d else f"\\({escape(t)}\\)")(
        *maths[int(m.group(1))]), html)

    def embed(m):
        p = MD / m.group(1)
        if not p.exists():
            return m.group(0)
        return f'src="data:image/png;base64,{base64.b64encode(p.read_bytes()).decode("ascii")}"'

    html = re.sub(r'src="([^"]+\.png)"', embed, html)
    OUT.with_suffix(".html").write_text(
        '<!DOCTYPE html>\n<html lang="vi"><head><meta charset="UTF-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f"<title>Báo cáo nhóm 3</title><style>{CSS}</style>"
        '<script defer src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-chtml.js"></script>'
        f"</head><body>{html}</body></html>",
        encoding="utf-8")


if __name__ == "__main__":
    print(build())
