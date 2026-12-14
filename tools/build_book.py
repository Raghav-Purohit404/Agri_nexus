"""Render the two textbook volumes from Markdown and print them with Chromium."""
from __future__ import annotations

import argparse
import html
import re
import subprocess
import sys
from pathlib import Path

from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import get_lexer_by_name
from pygments.util import ClassNotFound

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.book_snippet import extract

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / "docs" / "book"
CSS = BOOK / "theme" / "book.css"
OUT = BOOK
VOLUME_CHAPTERS = {1: range(1, 18), 2: range(18, 26)}
VOLUME_TITLES = {1: "The System", 2: "HALO, Critique and Quantum"}
APPENDICES = {1: ["A", "B", "C", "D", "E1", "H"], 2: ["A", "B", "E2", "F", "G", "H"]}


def inline(text: str) -> str:
    math_tokens: list[str] = []

    def save_math(match: re.Match[str]) -> str:
        expression = match.group(1) or match.group(2) or match.group(3)
        display = match.group(1) is not None
        index = len(math_tokens)
        delimiter = ("\\[", "\\]") if display else ("\\(", "\\)")
        math_tokens.append(f'<span class="math-{"display" if display else "inline"}">{delimiter[0]}{expression}{delimiter[1]}</span>')
        return f"@@BOOKMATH{index}@@"

    text = re.sub(r"\$\$(.+?)\$\$|(?<!\\)\$(?!\$)(.+?)(?<!\\)\$(?!\$)|\\\((.+?)\\\)", save_math, text)
    text = html.escape(text, quote=False)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", text)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', text)
    for index, math_html in enumerate(math_tokens):
        text = text.replace(f"@@BOOKMATH{index}@@", math_html)
    return text


def render_markdown(text: str, source_dir: Path, equation_prefix: str | None = None) -> str:
    text = re.sub(r"\{\{include:([^}]+)}}", lambda m: render_markdown((ROOT / m.group(1)).read_text(encoding="utf-8"), (ROOT / m.group(1)).parent), text)
    lines = text.splitlines()
    out: list[str] = []
    i = 0
    equation = 0
    chapter = re.match(r"(\d+)_", source_dir.name)
    equation_prefix = equation_prefix or (chapter.group(1) if chapter else "A")
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        if line.startswith("$$"):
            expression = line[2:].strip()
            if expression.endswith("$$") and len(expression) >= 2:
                expression = expression[:-2].strip()
                i += 1
            else:
                i += 1
                parts = []
                while i < len(lines) and lines[i].strip() != "$$":
                    parts.append(lines[i].strip()); i += 1
                expression = " ".join(parts)
                if i < len(lines): i += 1
            equation += 1
            out.append(f'<div class="equation">\\[{html.escape(expression)}\\]<small>({equation_prefix}.{equation})</small></div>')
            continue
        if line.startswith("```"):
            spec = line[3:].strip()
            code: list[str] = []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                code.append(lines[i]); i += 1
            i += 1
            lang, attrs = (spec.split(" ", 1) + [""])[:2]
            metadata = dict(re.findall(r"([\w-]+)=([^\s]+)", attrs))
            path = metadata.get("path", metadata.get("file", "ILLUSTRATIVE"))
            start = int(metadata.get("lines", "1-1").split("-")[0])
            if path != "ILLUSTRATIVE" and "-" in metadata.get("lines", ""):
                start, end = map(int, metadata["lines"].split("-", 1))
                snippet, digest = extract(path, start, end)
                code = snippet.rstrip("\n").splitlines()
                header_path = f"{path} · lines {start}–{end} · sha256 {digest[:12]}"
            else:
                end = start + len(code) - 1
                header_path = f"{path} · illustrative · not in repository"
            try:
                lexer = get_lexer_by_name(lang or "text", stripnl=False)
                highlighted = highlight("\n".join(code) + "\n", lexer, HtmlFormatter(style="friendly", nowrap=True))
            except ClassNotFound:
                highlighted = html.escape("\n".join(code))
            numbers = "\n".join(f'<span class="ln">{n}</span>' for n in range(start, end + 1))
            lang_badge = lang or "text"
            out.append(f'<div class="code-card"><div class="code-head"><span>{html.escape(header_path)}</span><span>{html.escape(lang_badge)}</span></div><pre><code><span class="gutter">{numbers}</span>{highlighted}</code></pre></div>')
            continue
        if line.startswith("<"):
            raw = [line]
            tag = re.match(r"<(\w+)", line)
            if tag:
                depth = line.count(f"<{tag.group(1)}") - line.count(f"</{tag.group(1)}")
                i += 1
                while i < len(lines) and depth > 0:
                    raw.append(lines[i])
                    depth += lines[i].count(f"<{tag.group(1)}") - lines[i].count(f"</{tag.group(1)}")
                    i += 1
            out.append("\n".join(raw))
            if not tag:
                i += 1
            continue
        if line.startswith("|") and i + 1 < len(lines) and re.match(r"\s*\|?\s*:?-+", lines[i + 1]):
            rows = [line]; i += 2
            while i < len(lines) and lines[i].startswith("|"):
                rows.append(lines[i]); i += 1
            parsed = [[cell.strip() for cell in row.strip().strip("|").split("|")] for row in rows]
            head = "".join(f"<th>{inline(cell)}</th>" for cell in parsed[0])
            body = "".join("<tr>" + "".join(f"<td>{inline(cell)}</td>" for cell in row) + "</tr>" for row in parsed[1:])
            out.append(f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>")
            continue
        if line.startswith("### ") or line.startswith("## ") or line.startswith("# "):
            level = len(line) - len(line.lstrip("#"))
            title = line[level + 1 :].strip()
            anchor = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
            out.append(f'<h{level} id="{anchor}">{inline(title)}</h{level}>'); i += 1
            continue
        if line.startswith("- ") or re.match(r"\d+\. ", line):
            ordered = line[0].isdigit()
            tag = "ol" if ordered else "ul"
            items = []
            while i < len(lines) and (lines[i].startswith("- ") or re.match(r"\d+\. ", lines[i])):
                items.append("<li>" + inline(re.sub(r"^(?:- |\d+\. )", "", lines[i])) + "</li>"); i += 1
            out.append(f"<{tag}>" + "".join(items) + f"</{tag}>")
            continue
        if line.startswith("> "):
            quote = []
            while i < len(lines) and lines[i].startswith("> "):
                quote.append(inline(lines[i][2:])); i += 1
            out.append("<blockquote><p>" + " ".join(quote) + "</p></blockquote>")
            continue
        paragraph = [line.strip()]; i += 1
        while i < len(lines) and lines[i].strip() and not lines[i].startswith(("#", "```", "|", "<", "> ", "- ")) and not re.match(r"\d+\. ", lines[i]):
            paragraph.append(lines[i].strip()); i += 1
        out.append("<p>" + inline(" ".join(paragraph)) + "</p>")
    return "\n".join(out)


def locate_chapters(volume: int) -> list[Path]:
    chosen = []
    for number in VOLUME_CHAPTERS[volume]:
        matches = sorted((BOOK / "chapters").glob(f"{number:02d}_*.md"))
        if matches:
            chosen.extend(matches)
    return chosen


def title_of(path: Path) -> str:
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return path.stem.replace("_", " ")


def extract_opener(text: str) -> tuple[str, str]:
    """Separate learning outcomes, prerequisites and lab map for the opener."""
    opener_sections = []
    body = text
    for heading in ("What you will learn", "Prerequisites", "Labs in this chapter"):
        pattern = re.compile(rf"^## {re.escape(heading)}\s*\n.*?(?=^## |\Z)", re.M | re.S)
        match = pattern.search(body)
        if match:
            opener_sections.append(match.group(0).strip())
            body = body[:match.start()] + body[match.end():]
    return "\n\n".join(opener_sections), body


def wrap_document(title: str, body: str) -> str:
    css = CSS.read_text(encoding="utf-8")
    css += "\n" + HtmlFormatter(style="friendly").get_style_defs(".highlight")
    css += "\n.gutter{display:none}.ln{display:block}.highlight{display:inline-block;vertical-align:top}.code-card .highlight span{white-space:pre-wrap}.code-card pre{padding-right:7pt}"
    return f"<!doctype html><html><head><meta charset='utf-8'><title>{html.escape(title)}</title><link rel='stylesheet' href='theme/katex/katex.min.css'><style>{css}</style><script defer src='theme/katex/katex.min.js'></script><script defer src='theme/katex/contrib/auto-render.min.js'></script><script defer>window.__BOOK_MATH_READY=new Promise((resolve,reject)=>{{document.addEventListener('DOMContentLoaded',()=>{{try{{renderMathInElement(document.body,{{delimiters:[{{left:'$$',right:'$$',display:true}},{{left:'\\\\[',right:'\\\\]',display:true}},{{left:'\\\\(',right:'\\\\)',display:false}}],throwOnError:true}});resolve()}}catch(error){{reject(error)}}}})}})</script></head><body>{body}</body></html>"


def make_volume_html(volume: int) -> tuple[str, int]:
    chapters = locate_chapters(volume)
    appendix_paths = [BOOK / "appendices" / f"appendix{x}.md" for x in APPENDICES[volume] if (BOOK / "appendices" / f"appendix{x}.md").exists()]
    title = f"Farm Twin — Volume {volume}: {VOLUME_TITLES[volume]}"
    toc_items = [f'<a href="#{p.stem}"><span>{html.escape(title_of(p))}</span><span>{number}</span></a>' for number, p in enumerate(chapters, start=1)]
    toc_items += [f'<a href="#{p.stem}"><span>{html.escape(title_of(p))}</span><span>Appendix {p.stem[-1]}</span></a>' for p in appendix_paths]
    body = [f'<section class="front cover"><p>FARM DIGITAL TWIN · RESEARCH ENGINEERING TEXTBOOK</p><h1>{html.escape(title)}</h1><p>A code-grounded guide to agricultural simulation, uncertainty, software and research practice.</p><p>Edition 1 · 14 December 2026</p></section>', f'<section class="front"><h1>How to read this volume</h1><p>This book distinguishes software that is coded, tested, integrated, and scientifically validated. These are separate evidence levels. A passing software test does not establish that a model predicts a real farm accurately.</p><p>Code excerpts are generated from the repository at build time. Each excerpt records the source path, inclusive line range, and source-file hash. Labs are independent exercises with incomplete starters; they are excluded from the main project test suite.</p><p>Scientific values are tied to named fixtures or results. When the project has no measurement or verified citation, this book says NOT MEASURED or marks the claim for verification.</p></section>', '<section class="toc"><h1>Contents</h1>' + "".join(toc_items) + "</section>"]
    for chapter in chapters:
        content = chapter.read_text(encoding="utf-8")
        title_ch = title_of(chapter)
        match = re.match(r"(\d+)_", chapter.stem)
        number = match.group(1) if match else ""
        content = re.sub(r"^# .*$", "", content, count=1, flags=re.M)
        opener, content = extract_opener(content)
        opener_html = render_markdown(opener, chapter.parent, number)
        rendered = render_markdown(content, chapter.parent, number)
        body.append(f'<article id="{chapter.stem}" class="chapter-opener" data-title="{html.escape(title_ch)}"><div class="chapter-number">{number}</div><h1>{html.escape(title_ch)}</h1>{opener_html}</article><article class="chapter-body">{rendered}</article>')
        if number:
            lab_prefix = f"lab{int(number)}_"
            for lab_dir in sorted((BOOK / "labs").glob(f"{lab_prefix}*")):
                readme = lab_dir / "README.md"
                if not readme.is_file():
                    continue
                # Two historical lab READMEs use CP-1252 punctuation. Decode the
                # legacy encoding accurately instead of inserting replacement glyphs.
                try:
                    lab_text = readme.read_text(encoding="utf-8")
                except UnicodeDecodeError:
                    lab_text = readme.read_text(encoding="cp1252")
                lab_html = render_markdown(lab_text, lab_dir, number)
                hint_path = lab_dir / "hints.md"
                hint_html = ""
                if hint_path.is_file():
                    hint_html = '<section class="callout hint"><h4>Graded hints</h4>' + render_markdown(hint_path.read_text(encoding="utf-8"), lab_dir, number) + '</section>'
                body.append(f'<article class="lab" id="{lab_dir.name}">{lab_html}{hint_html}</article>')
    for appendix in appendix_paths:
        content = appendix.read_text(encoding="utf-8")
        content = re.sub(r"^# .*$", "", content, count=1, flags=re.M)
        body.append(f'<article id="{appendix.stem}" class="part-opener"><h1>{html.escape(title_of(appendix))}</h1>{render_markdown(content, appendix.parent, appendix.stem[-1])}</article>')
    return wrap_document(title, "\n".join(body)), len(chapters)


def build_pdf(volume: int, html_text: str | None = None, output: Path | None = None) -> tuple[Path, int, int]:
    if html_text is None:
        html_text, chapter_count = make_volume_html(volume)
    else:
        chapter_count = 0
    temp_html = BOOK / "tmp_build.html"
    temp_html.write_text(html_text, encoding="utf-8")
    output = output or BOOK / f"Farm_Twin_Vol{volume}_{'System' if volume == 1 else 'HALO'}.pdf"
    node = shutil_which("node")
    if not node:
        raise RuntimeError("Node.js runtime is required to drive the installed Playwright Chromium")
    completed = subprocess.run([node, str(BOOK / "playwright_bridge.cjs"), str(temp_html.resolve()), str(output.resolve())], cwd=ROOT / "frontend", capture_output=True, text=True, timeout=300)
    temp_html.unlink(missing_ok=True)
    if completed.returncode:
        raise RuntimeError(f"Chromium PDF rendering failed:\n{completed.stdout}\n{completed.stderr}")
    from pypdf import PdfReader

    return output, len(PdfReader(str(output)).pages), chapter_count


def shutil_which(binary: str) -> str | None:
    import shutil

    return shutil.which(binary)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--volume", choices=("1", "2", "all"), required=True)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    volumes = [1, 2] if args.volume == "all" else [int(args.volume)]
    if args.smoke:
        smoke_path = BOOK / "smoke" / "smoke.md"
        text = smoke_path.read_text(encoding="utf-8")
        text = text.replace("## Full sample lab", "<div class='page-break'></div>\n## Full sample lab")
        rendered = render_markdown(text, smoke_path.parent)
        smoke_html = wrap_document("Book pipeline smoke", rendered)
        smoke_html = smoke_html.replace("</style>", "@media print{html{font-size:7.7pt;line-height:1.08}.smoke-callouts{display:grid;grid-template-columns:1fr 1fr;gap:1pt}.smoke-callouts .callout{margin:0;padding:1pt 4pt}.callout h4{margin-bottom:1pt}.smoke-lab{font-size:10.2pt;line-height:1.28}.smoke-lab h1{font-size:18pt;margin:8pt 0 4pt}.smoke-lab h2,.smoke-lab h3{font-size:12pt;margin:7pt 0 4pt}.smoke-lab p{margin:0 0 5pt}.smoke-lab li{margin:0 0 2pt}.smoke-lab ul,.smoke-lab ol{margin:3pt 0 6pt}h1{font-size:23pt;margin-bottom:3pt}h2{margin:4pt 0 2pt}h3{margin:3pt 0 1pt}p{margin-bottom:2pt}ul,ol{margin:1pt 0 2pt}table{margin:3pt 0}.figure{margin:1pt auto 0}.figure svg{height:38pt}.caption{margin-bottom:1pt}.equation{margin:3pt 0;padding:4pt}}</style>")
        output, pages, _ = build_pdf(1, smoke_html, BOOK / "smoke" / "book_pipeline_smoke.pdf")
        print(f"Smoke PDF: {output.relative_to(ROOT)}; {pages} pages")
        return 0 if pages >= 3 else 1
    for volume in volumes:
        output, pages, chapters = build_pdf(volume)
        print(f"Volume {volume}: {chapters} chapters, {pages} pages -> {output.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


