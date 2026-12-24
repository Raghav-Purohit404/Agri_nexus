"""Build two illustrated, code-grounded Farm Twin reading guides."""

from pathlib import Path
import ast
import json
from hashlib import sha256
import textwrap
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

from farm_twin_system_content import SYSTEM
from farm_twin_research_content import RESEARCH
from farm_twin_book_checks import SYSTEM_CHECKS, RESEARCH_CHECKS
from farm_twin_book_depth import SYSTEM_DEPTH, RESEARCH_DEPTH
from farm_twin_book_walks import SYSTEM_WALKS, RESEARCH_WALKS

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output" / "pdf"
W, H = A4
FONT = Path("C:/Windows/Fonts")
for name, file in (("Book", "arial.ttf"), ("BookBold", "arialbd.ttf"), ("Code", "consola.ttf")):
    pdfmetrics.registerFont(TTFont(name, str(FONT / file)))

INK = colors.HexColor("#17352e")
MUTED = colors.HexColor("#4c6258")
GREEN = colors.HexColor("#28745d")
PALE = colors.HexColor("#e8f1e9")
GOLD = colors.HexColor("#b47d31")
PAPER = colors.HexColor("#fbfcf7")


def para(c, text, x, y, width, size=11, leading=16, color=INK, bold=False):
    style = ParagraphStyle(
        "p",
        fontName="BookBold" if bold else "Book",
        fontSize=size,
        leading=leading,
        textColor=color,
        alignment=TA_LEFT,
        splitLongWords=True,
    )
    p = Paragraph(escape(text), style)
    _, h = p.wrap(width, H)
    p.drawOn(c, x, y - h)
    return y - h


def base(c, volume, page):
    c.setFillColor(PAPER)
    c.rect(0, 0, W, H, stroke=0, fill=1)
    c.setFillColor(GREEN)
    c.rect(0, H - 7, W, 7, stroke=0, fill=1)
    c.setStrokeColor(colors.HexColor("#c9dacf"))
    c.line(42, 39, W - 42, 39)
    c.setFont("Book", 9)
    c.setFillColor(MUTED)
    c.drawString(42, 24, "FARM TWIN  /  " + volume)
    c.drawRightString(W - 42, 24, str(page))


def section(c, title, text, y):
    y = para(c, title.upper(), 46, y, W - 92, 9, 12, GREEN, True) - 5
    return para(c, text, 46, y, W - 92, 11, 16) - 18


def diagram(c, nodes, y, label):
    y = para(c, label.upper(), 46, y, W - 92, 9, 12, GREEN, True) - 12
    n = len(nodes)
    gap = 12
    width = (W - 92 - gap * (n - 1)) / n
    for i, node in enumerate(nodes):
        x = 46 + i * (width + gap)
        c.setFillColor(PALE)
        c.setStrokeColor(GREEN)
        c.roundRect(x, y - 58, width, 58, 8, stroke=1, fill=1)
        style = ParagraphStyle("node", fontName="BookBold", fontSize=9, leading=12, textColor=INK, alignment=1)
        p = Paragraph(escape(node), style)
        _, h = p.wrap(width - 8, 55)
        p.drawOn(c, x + 4, y - 29 - h / 2)
        if i < n - 1:
            cy = y - 29
            c.setStrokeColor(GREEN)
            c.line(x + width, cy, x + width + gap - 2, cy)
            c.line(x + width + gap - 2, cy, x + width + gap - 6, cy + 3)
            c.line(x + width + gap - 2, cy, x + width + gap - 6, cy - 3)
    return y - 72


def cover(c, volume, title, subtitle, chapters):
    base(c, volume, 1)
    c.setFillColor(PALE)
    c.roundRect(34, H - 395, W - 68, 320, 20, stroke=0, fill=1)
    para(c, "FIELD GUIDE  /  " + volume.upper(), 52, H - 103, W - 104, 11, 15, GREEN, True)
    y = para(c, title, 52, H - 145, W - 104, 30, 36, INK, True)
    para(c, subtitle, 52, y - 18, W - 104, 13, 20, MUTED)
    diagram(c, ["Foundations", "Models", "Evidence"], H - 430, "Reading path")
    para(
        c,
        f"{len(chapters)} chapters with technical explanations, worked examples and diagrams. "
        "Use the repository references to inspect the implementation behind each topic.",
        46,
        H - 570,
        W - 92,
        12,
        18,
        MUTED,
    )
    para(c, "Edition 2  |  Grounded in the supplied volumes and local repository", 46, 85, W - 92, 9, 13, MUTED)
    c.showPage()


def book(filename, volume, title, subtitle, chapters, appendix):
    path = OUT / filename
    c = canvas.Canvas(str(path), pagesize=A4)
    c.setTitle(title)
    c.setAuthor("Farm Twin project")
    cover(c, volume, title, subtitle, chapters)
    page = 2
    # Contents span as many pages as required.
    toc_pages = (len(chapters) + 11) // 12
    first = 2 + toc_pages
    for start in range(0, len(chapters), 12):
        base(c, volume, page)
        y = para(c, "Contents", 46, H - 65, W - 92, 25, 30, INK, True) - 20
        for i in range(start, min(start + 12, len(chapters))):
            y = para(c, f"{i + 1:02d}   {chapters[i][0]}", 46, y, W - 145, 12, 17, INK, True) - 4
            c.setFont("Book", 11)
            c.setFillColor(GREEN)
            c.drawRightString(W - 46, y + 5, str(first + 2 * i))
            y -= 17
        c.showPage()
        page += 1
    for i, ch in enumerate(chapters, 1):
        title, foundations, technical, example, limits, nodes, caption, refs = ch
        base(c, volume, page)
        y = para(c, f"CHAPTER {i:02d}  /  FOUNDATIONS", 46, H - 62, W - 92, 10, 13, GREEN, True) - 10
        y = para(c, title, 46, y, W - 92, 23, 28, INK, True) - 22
        y = section(c, "Start here", foundations, y)
        y = section(c, "Technical model", technical, y)
        depth = SYSTEM_DEPTH if volume == "SYSTEM" else RESEARCH_DEPTH
        heading, detail = depth[i - 1]
        y = section(c, heading, detail, y)
        y = diagram(c, nodes.split("|"), y - 5, f"Figure {i}.1  /  Information and process")
        y = para(c, caption, 46, y, W - 92, 10, 14, MUTED)
        if y < 46:
            raise ValueError(f"Page overflow {volume} {i} {y}")
        c.showPage()
        page += 1
        base(c, volume, page)
        y = para(c, f"CHAPTER {i:02d}  /  APPLICATION", 46, H - 62, W - 92, 10, 13, GREEN, True) - 10
        y = para(c, title, 46, y, W - 92, 21, 26, INK, True) - 20
        y = section(c, "Worked interpretation", example, y)
        y = section(c, "Checks and limitations", limits, y)
        checks = SYSTEM_CHECKS if volume == "SYSTEM" else RESEARCH_CHECKS
        y = diagram(c, checks[i - 1].split("|"), y - 5, f"Figure {i}.2  /  Review points")
        y = section(c, "Where to inspect", refs, y)
        y = section(
            c,
            "Study prompt",
            "Explain which inputs are observed, which are assumed and what additional evidence would change the conclusion. Use the worked interpretation to check units and timing.",
            y,
        )
        if y < 46:
            raise ValueError(f"Page overflow {volume} {i} {y}")
        c.showPage()
        page += 1
    page = walkthroughs(c, volume, page)
    if volume == "RESEARCH":
        page = plates(c, volume, page)
        page = bundle_plate(c, volume, page)
    page = verification_plate(c, volume, page)
    for title, text in appendix:
        base(c, volume, page)
        y = para(c, title, 46, H - 65, W - 92, 23, 28, INK, True) - 20
        for block in text.split("\n"):
            y = para(c, block, 46, y, W - 92, 11, 17) - 14
        if y < 46:
            raise ValueError(f"Appendix overflow {title}")
        c.showPage()
        page += 1
    c.save()
    return path


def bundle_plate(c, volume, page):
    source = ROOT / "docs/research/synthetic_runs_v5.json"
    rows = json.loads(source.read_text(encoding="utf-8-sig"))
    base(c, volume, page)
    y = para(c, "EVIDENCE PLATE  /  EXECUTED BUNDLES", 46, H - 65, W - 92, 10, 14, GREEN, True) - 12
    y = para(c, "Runtime and traceability", 46, y, W - 92, 23, 28, INK, True) - 18
    y = section(
        c,
        "Scope",
        "These local smoke and development runs used synthetic inputs. "
        "Runtime includes profiling overhead and may vary with machine load. "
        "Peak traced Python allocation excludes some native memory.",
        y,
    )
    c.setFillColor(PALE)
    c.roundRect(42, y - 24, W - 84, 24, 5, stroke=0, fill=1)
    for x, label in [(48, "Study"), (105, "Profile"), (210, "Seconds"), (280, "Peak MiB"), (370, "SHA-256 prefix")]:
        c.setFont("BookBold", 9)
        c.setFillColor(INK)
        c.drawString(x, y - 15, label)
    y -= 24
    for row in rows:
        y -= 23
        c.setStrokeColor(PALE)
        c.line(46, y, W - 46, y)
        c.setFont("Book", 9)
        c.setFillColor(INK)
        for x, value in [
            (48, row["study"]),
            (105, row["mode"]),
            (210, f"{row['runtime_seconds']:.2f}"),
            (280, f"{row['peak_python_bytes'] / 2**20:.2f}"),
            (370, row["results_sha256"][:14]),
        ]:
            c.drawString(x, y + 7, value)
    y -= 22
    y = section(
        c,
        "Interpretation",
        "Each bundle contains results.json and manifest.json. "
        "The digest identifies result bytes. Timings and profiling fields may change between runs, "
        "so a changed file hash alone does not imply a scientific regression.",
        y,
    )
    y = section(
        c,
        "Source",
        "docs/research/synthetic_runs_v5.json lists bundle locations, full hashes and measured resources. "
        "Inspect the manifest for dependencies, seed and working-tree fingerprint.",
        y,
    )
    c.showPage()
    return page + 1


def verification_plate(c, volume, page):
    source = ROOT / "docs/research/verification_final_v6.json"
    if not source.exists():
        return page
    data = json.loads(source.read_text(encoding="utf-8"))
    t = data["pytest"]
    cov = data["research_coverage"]
    line = 100 * cov["covered_lines"] / cov["num_statements"]
    branch = 100 * cov["covered_branches"] / cov["num_branches"]
    base(c, volume, page)
    y = para(c, "VERIFICATION  /  LOCAL RUN", 46, H - 65, W - 92, 10, 14, GREEN, True) - 12
    y = para(c, "What the latest checks establish", 46, y, W - 92, 23, 28, INK, True) - 20
    y = section(
        c,
        "Python suite",
        f"{t['passed']} passed, {t['skipped']} skipped, {t['deselected']} deselected and "
        f"{t['xfailed']} expected failures. Runtime {t['seconds']:.2f} seconds. "
        "The migration rollback test was deliberately excluded.",
        y,
    )
    y = section(
        c,
        "Coverage",
        f"Research line coverage {line:.2f} percent "
        f"({cov['covered_lines']} of {cov['num_statements']} statements). "
        f"Branch coverage {branch:.2f} percent ({cov['covered_branches']} of {cov['num_branches']} branches). "
        f"Combined coverage {cov['percent_covered']:.2f} percent.",
        y,
    )
    y = diagram(c, ["Tests", "Coverage", "Evidence limits", "Review"], y, "Figure V.1  /  Verification path")
    y = section(
        c,
        "Browser checks",
        "Desktop and mobile read-only navigation passed against the live local application. "
        "The checks cover plot selection and study selection. They do not establish scientific accuracy.",
        y,
    )
    y = section(
        c,
        "Source",
        "docs/research/verification_final_v6.json records the run summary and hashes. "
        "The full coverage report is in artifacts/research/v5/coverage-final.json. "
        "Field outcomes remain unvalidated.",
        y,
    )
    c.showPage()
    return page + 1


def walkthroughs(c, volume, page):
    walks = SYSTEM_WALKS if volume == "SYSTEM" else RESEARCH_WALKS
    for path, symbol, explanation in walks:
        raw = (ROOT / path).read_bytes()
        lines = raw.decode("utf-8-sig").splitlines()
        tree = ast.parse(raw.decode("utf-8-sig"))
        node = next(n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name == symbol)
        start = node.lineno
        end = min(node.end_lineno, start + 19)
        base(c, volume, page)
        y = para(c, "SOURCE WALKTHROUGH", 46, H - 65, W - 92, 10, 14, GREEN, True) - 12
        y = para(c, symbol, 46, y, W - 92, 23, 28, INK, True) - 16
        y = section(c, "Read the implementation", explanation, y)
        y = para(c, path + f"  |  lines {start}-{end}", 46, y, W - 92, 10, 14, MUTED) - 12
        displayed = []
        for number in range(start, end + 1):
            line = lines[number - 1].expandtabs(4)
            chunks = textwrap.wrap(line, width=87, replace_whitespace=False, drop_whitespace=False) or [""]
            for j, chunk in enumerate(chunks):
                displayed.append((str(number) if j == 0 else "", chunk))
        c.setFillColor(PALE)
        height = 12 * len(displayed) + 20
        if y - height < 100:
            raise ValueError(f"Code overflow {path}")
        c.roundRect(42, y - height, W - 84, height, 8, stroke=0, fill=1)
        c.setFont("Code", 8)
        c.setFillColor(INK)
        for j, (number, line) in enumerate(displayed):
            c.drawString(49, y - 15 - j * 12, f"{number:>4}  {line}")
        y -= height + 18
        y = para(c, "Source SHA-256  /  " + sha256(raw).hexdigest(), 46, y, W - 92, 9, 13, MUTED) - 8
        para(
            c,
            "Excerpt from the current working tree. Read the complete function for its remaining checks and outputs.",
            46,
            y,
            W - 92,
            10,
            14,
            MUTED,
        )
        c.showPage()
        page += 1
    return page


def plates(c, volume, page):
    data = [
        (
            "FT01 | Synthetic warning loss",
            [("Never ask", 0.59375), ("Always ask", 0.63896), ("Delay aware", 0.58354)],
            "Mean loss in the historical synthetic comparison, across 192 cases in eight synthetic seasons. "
            "The paired seasonal interval for gain versus never asking spans zero. The result is inconclusive.",
            "docs/research/FT01.md",
        ),
        (
            "FT02 | Gain under distribution shift",
            [
                ("Cut p = 0.1", -0.098975),
                ("Cut p = 0.3", -0.016746),
                ("Cut p = 0.5", 0.060677),
                ("Cut p = 0.7", 0.089093),
                ("Cut p = 0.9", 0.046223),
            ],
            "Historical six-slot synthetic diagnostic with 120 reward triples and 32 masks. "
            "Rewards are unitless. The controller assumes cut probability 0.5.",
            "docs/research/FT02.md",
        ),
        (
            "FT03 | Synthetic advance allocation",
            [("Budget paise", 60000), ("Allocated paise", 60000)],
            "The all-or-none example selects two synthetic commitments totalling 120 kg. "
            "Equal budget and allocation demonstrate feasibility for this example, without establishing farmer income effects.",
            "docs/research/FT03.md",
        ),
        (
            "FT04 | Eligible failure cases",
            [("Threshold 1", 52), ("Threshold 3", 30), ("Threshold 5", 3)],
            "Out of 120 synthetic reward triples, these counts have at least one failing mask at the specified regret threshold. "
            "The rarer threshold makes search more difficult. The one-seed comparison did not support a quantum advantage claim.",
            "docs/research/FT04.md",
        ),
    ]
    for title, values, description, source in data:
        base(c, volume, page)
        y = para(c, "EVIDENCE PLATE  /  HISTORICAL SYNTHETIC RESULTS", 46, H - 65, W - 92, 10, 14, GREEN, True) - 12
        y = para(c, title, 46, y, W - 92, 23, 28, INK, True) - 20
        y = section(c, "Reading the figure", description, y)
        lo = min(0, min(v for _, v in values))
        hi = max(0, max(v for _, v in values))
        span = hi - lo or 1
        left = 170
        width = W - left - 95
        zero = left + (0 - lo) / span * width
        c.setStrokeColor(MUTED)
        c.line(zero, y - 15, zero, y - 35 * len(values) - 25)
        for label, value in values:
            y -= 35
            para(c, label, 46, y + 9, 115, 10, 13, INK, True)
            end = left + (value - lo) / span * width
            c.setFillColor(GOLD if value < 0 else GREEN)
            c.roundRect(min(zero, end), y - 5, max(1, abs(end - zero)), 13, 3, stroke=0, fill=1)
            c.setFont("Book", 9)
            c.setFillColor(MUTED)
            c.drawRightString(W - 46, y - 1, f"{value:g}")
        y -= 35
        y = section(
            c,
            "Interpretation",
            "The figure reports the named historical synthetic experiment. "
            "Its units and population are part of the result. Independent field evidence is still required.",
            y,
        )
        section(c, "Source", source, y)
        c.showPage()
        page += 1
    return page


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    common = [
        (
            "Source and evidence guide",
            "The supplied Farm Twin Volume 1 System and Volume 2 HALO books provide the learning context. "
            "This edition is a newly organized guide. Repository paths in each chapter identify the relevant implementation or specification.\n"
            "The source status files and test logs determine current implementation claims. Results from synthetic examples remain synthetic. "
            "The HALO package is a reserved skeleton and proposed methods require independent validation.\n"
            "See docs/research/requirements_v5.json for the scoped inventory and docs/research/execution_progress_v5.md for verification notes.",
        ),
        (
            "Glossary and notation",
            "CRS: coordinate reference system. ET: evapotranspiration. RMSE: root mean squared error. "
            "MPC: model predictive control. MILP: mixed-integer linear program. FPO: farmer producer organisation.\n"
            "SBI: simulation-based inference. CVaR: conditional value at risk. "
            "SBC: simulation-based calibration. ENSO: El Nino Southern Oscillation.\n"
            "Internal quantities use mm, m, cubic metres per cubic metre, degrees Celsius, square metres, "
            "tonnes per hectare and INR as appropriate. Record the units with each value.",
        ),
        (
            "Reproduction and review",
            "From the repository root run .\\scripts\\run_all.ps1 for the local application. "
            "From frontend run pnpm test and pnpm build. Run .\\.venv311\\Scripts\\python.exe -m pytest for Python tests.\n"
            "For a bounded study run .\\.venv311\\Scripts\\python.exe -m farm_twin.research.experiments.run "
            "--study FT01 --mode development --output artifacts/research/v5. Substitute FT02, FT03 or FT04.\n"
            "Database tests require a reachable PostGIS instance. Keep existing data intact. "
            "Review manifests and source hashes before comparing results.",
        ),
    ]
    book(
        "Farm_Twin_System_Handbook.pdf",
        "SYSTEM",
        "Farm Twin System Handbook",
        "From farm fundamentals to architecture, operations and technical contracts.",
        SYSTEM,
        common,
    )
    book(
        "Farm_Twin_Research_Companion.pdf",
        "RESEARCH",
        "Farm Twin Research Companion",
        "Four research papers, scientific evaluation, and the proposed HALO inference layer.",
        RESEARCH,
        common,
    )
    print("Generated both books")


if __name__ == "__main__":
    main()
