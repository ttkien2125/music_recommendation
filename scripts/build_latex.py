"""LaTeX version of the report: md/REPORT.md -> one file per chapter in report/chapters/ (+ figures in
report/image/), put together by report/main.tex.

report/main.tex is the hand-kept template (preamble, cover page with the logo, table of contents) and \\input's
each chapter file in order: loinoidau.tex (preface), phancong.tex (team roles), chuong01.tex ... chuong08.tex, tailieu.tex (references), phuluc_a.tex ... phuluc_e.tex. This script rewrites the
chapter files and copies the figures, so run it again after scripts/build_report.py whenever the report changes.
Hand edits belong in md/REPORT.md's sources (scripts/*_report.py, scripts/report_text/) or in main.tex, not in the
chapter files. The script warns when main.tex does not \\input exactly the chapter files it wrote.

What it does to the Markdown before pandoc:
- drops the title line, the author line and the hand-written table of contents (main.tex has the cover page and
  \\tableofcontents); the source note under the title goes to the start of chapter 1;
- `<details><summary>X</summary> ... </details>` (collapsed blocks of the HTML report) -> a bold line "X" and the
  content shown;
- figure paths (relative to md/) -> image/<file>, and the files copied there;
- column widths of wide pipe tables follow the length of their cells (pandoc reads them from the dashes of the
  separator line; equal dashes would give equal columns).
After pandoc: code blocks use fvextra's Verbatim with line breaking.

Run:
    PYTHONPATH=. .venv/Scripts/python scripts/build_latex.py
then compile report/main.tex (pdflatex or xelatex, twice for the table of contents).
"""

import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "md" / "REPORT.md"
OUT = ROOT / "report"
IMG = OUT / "image"
CHAPTERS = OUT / "chapters"
COLUMNS = 72                       # pandoc's default --columns: a wider table row makes the table full width
HEAD = "% Sinh tự động từ md/REPORT.md bằng scripts/build_latex.py; không sửa tay (sửa nguồn rồi chạy lại).\n\n"


def _cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def _width(token):
    """Rough printed width of a token in average characters: capitals and @ % are about 1.5 wide."""
    return sum(1.5 if ch.isupper() or ch in "@%" else 1.0 for ch in token)


def _widths(block):
    """Separator line whose dashes follow the cell lengths (square root, so one long cell does not take all), but
    never narrower than the longest unbreakable token of the column (e.g. a confidence interval "0,0111–0,0304")."""
    rows = [[c.replace("**", "") for c in _cells(r)] for i, r in enumerate(block) if i != 1]
    n = len(_cells(block[1]))
    col = [[r[j] if j < len(r) else "" for r in rows] for j in range(n)]
    longest = [max(len(c) for c in cs) for cs in col]
    token = [max((_width(t) for c in cs for t in c.split()), default=0) for cs in col]
    dashes = [max(3, round(4 * (m ** 0.5)), round(1.6 * t)) for m, t in zip(longest, token)]
    return "| " + " | ".join("-" * d for d in dashes) + " |"


def tables(lines):
    out, i = [], 0
    sep = re.compile(r"^\|(\s*:?-{3,}:?\s*\|)+\s*$")
    while i < len(lines):
        if lines[i].startswith("|") and i + 1 < len(lines) and sep.match(lines[i + 1]):
            j = i
            while j < len(lines) and lines[j].startswith("|"):
                j += 1
            block = lines[i:j]
            if any(len(r) > COLUMNS for r in block):
                block = [block[0], _widths(block)] + block[2:]
            out += block
            i = j
        else:
            out.append(lines[i])
            i += 1
    return out


def figures(text):
    IMG.mkdir(parents=True, exist_ok=True)
    used = {}

    def repl(m):
        alt, path = m.group(1), m.group(2)
        src = (SRC.parent / path).resolve()
        name = src.name
        if name in used and used[name] != src:          # same file name in two folders
            name = f"{src.parent.name}_{name}"
        used[name] = src
        if src.exists():
            shutil.copy2(src, IMG / name)
        else:
            print(f"thiếu hình: {path}", file=sys.stderr)
        return f"![{alt}](image/{name})"
    return re.sub(r"!\[([^\]]*)\]\(([^)\s]+)\)", repl, text)


def prepare(md):
    keep = []
    for k, line in enumerate(md.splitlines()):
        if k == 0 and line.startswith("# "):
            continue                                     # the title: on the cover page
        if line.startswith("Nhóm 3 · IT4613") or line.startswith("**Mục lục:**"):
            continue                                     # authors (cover page) and the hand-written contents
        m = re.match(r"\s*<details><summary>(.*)</summary>\s*$", line)
        if m:
            keep += [f"**{m.group(1)}**", ""]
            continue
        if line.strip() == "</details>":
            continue
        keep.append(line)
    return figures("\n".join(tables(keep)) + "\n")


def chapters(md):
    """(file name, Markdown) per "## " chapter; the lines before the first chapter go to the start of chapter 1."""
    parts, cur, lead = [], None, []
    for line in md.splitlines():
        if line.startswith("## "):
            cur = [line]
            special = {"## Lời nói đầu": "loinoidau", "## Phân công công việc": "phancong",
                       "## Tài liệu tham khảo": "tailieu"}
            if line.strip() in special:
                parts.append((special[line.strip()], cur))
                continue
            m = re.match(r"## (\d+)\.", line) or re.match(r"## Phụ lục ([A-Z])", line)
            if not m:
                raise SystemExit(f"không nhận ra tên chương: {line}")
            g = m.group(1)
            parts.append((f"chuong{int(g):02d}" if g.isdigit() else f"phuluc_{g.lower()}", cur))
        elif cur is None:
            lead.append(line)
        else:
            cur.append(line)
    if parts and any(x.strip() for x in lead):
        name, (h, *rest) = parts[0]
        parts[0] = (name, [h, ""] + [x for x in lead if x.strip()] + [""] + rest)
    return [(n, "\n".join(c) + "\n") for n, c in parts]


def convert(md):
    r = subprocess.run(["pandoc", "-f", "markdown", "-t", "latex", "--shift-heading-level-by=-1",
                        "--syntax-highlighting=none", "--wrap=preserve"],
                       input=md.encode("utf-8"), capture_output=True, check=True)
    tex = r.stdout.decode("utf-8").replace("\r\n", "\n")     # pandoc on Windows writes CRLF
    tex = tex.replace("\\begin{verbatim}", "\\begin{Verbatim}[breaklines,breakanywhere,fontsize=\\small]")
    tex = tex.replace("\\end{verbatim}", "\\end{Verbatim}")
    return re.sub(r"\\texttt\{((?:[^{}]|\{[^{}]*\})*)\}", _breakable, tex)


def _breakable(m):
    """File names and identifiers in \\texttt may break after _ / . (they do not hyphenate)."""
    s = m.group(1).replace("\\_", "\\_\\allowbreak{}")
    s = re.sub(r"([/.])(?=[^\s}])", r"\1\\allowbreak{}", s)
    return "\\texttt{" + s + "}"


def team_table(md):
    """The team roles page: pandoc for the heading and the sentence, then a fully ruled table (one row per member,
    as on the other groups' reports) in place of pandoc's longtable."""
    rows = [_cells(x) for x in md.splitlines() if x.startswith("|")]
    rows = [r for r in rows if not all(re.fullmatch(r":?-{3,}:?", c) for c in r)]
    head, body = rows[0], rows[1:]
    out = ["\\begin{longtable}{|>{\\centering\\arraybackslash}m{0.9cm}|m{3.6cm}|"
           ">{\\centering\\arraybackslash}m{1.9cm}|m{8.1cm}|}", "\\hline",
           " & ".join(f"\\textbf{{{c}}}" for c in head) + " \\\\ \\hline", "\\endhead"]
    for r in body:
        if not r[0] and not r[2]:                       # the whole-team row: name across the first three columns
            out.append(f"\\multicolumn{{3}}{{|c|}}{{{r[1]}}} & {r[3]} \\\\ \\hline")
        else:
            out.append(" & ".join(r) + " \\\\ \\hline")
    out.append("\\end{longtable}")
    text = "\n".join(x for x in md.splitlines() if not x.startswith("|"))
    return convert(text) + "\n" + "\n".join(out) + "\n"


def main():
    CHAPTERS.mkdir(parents=True, exist_ok=True)
    names = []
    for name, md in chapters(prepare(SRC.read_text(encoding="utf-8"))):
        tex = team_table(md) if name == "phancong" else convert(md)
        (CHAPTERS / f"{name}.tex").write_text(HEAD + tex, encoding="utf-8", newline="\n")
        names.append(name)
    for old in CHAPTERS.glob("*.tex"):
        if old.stem not in names:
            print(f"file chương cũ không còn dùng: {old}", file=sys.stderr)
    main_tex = OUT / "main.tex"
    if main_tex.exists():
        inputs = re.findall(r"^\s*\\input\{chapters/([^}.]+)(?:\.tex)?\}", main_tex.read_text(encoding="utf-8"), re.M)
        if inputs != names:
            print(f"main.tex \\input {inputs}, script viết {names}", file=sys.stderr)
    print(f"→ {len(names)} chương trong {CHAPTERS}: {', '.join(names)}; hình trong {IMG}")


if __name__ == "__main__":
    main()
