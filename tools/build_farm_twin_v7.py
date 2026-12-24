"""Build the two V7 teaching books without altering the supplied source PDFs."""
from hashlib import sha256
from io import BytesIO
import argparse
import json
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas

from build_farm_twin_books import W, H, INK, MUTED, GREEN, PALE, base, para, section, diagram
from farm_twin_field_guide_content import ADVANCED, STUDIES, SYSTEM_MAP, STUDY_TRAILS, SYSTEM_TRAILS

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output" / "pdf"


def title_page(c, label, title, introduction):
    base(c, label, 1)
    c.setFillColor(PALE)
    c.roundRect(34, H - 365, W - 68, 280, 18, stroke=0, fill=1)
    para(c, "FARM TWIN  /  EDITION 7", 50, H - 108, W - 100, 11, 15, GREEN, True)
    y = para(c, title, 50, H - 150, W - 100, 28, 34, INK, True)
    para(c, introduction, 50, y - 15, W - 100, 13, 19, MUTED)
    diagram(c, ["Foundations", "Technical models", "Evidence"], H - 405, "Reading path")
    para(c, "The guide distinguishes documented software behavior, synthetic experiments, "
         "proposed contributions and independent field evidence.", 46, H - 540, W - 92, 12, 18)
    para(c, "Use the PDF bookmarks for chapter navigation.", 46, 90, W - 92, 10, 14, MUTED)
    c.showPage()


def checked_page(c, y):
    if y < 46:
        raise ValueError(f"Page content overflows at {y}")
    c.showPage()


def research_guide():
    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=(W, H))
    label = "RESEARCH FIELD GUIDE"
    marks = []
    title_page(c, label, "Research Field Guide", "Four studies from first principles to experimental design.")
    page = 2
    base(c, label, page)
    y = para(c, "How to read the research", 46, H - 65, W - 92, 23, 29, INK, True) - 18
    y = section(c, "The question", "Each study asks whether an explicit decision procedure improves a defined outcome under uncertainty. Start with the physical or financial process, then inspect the assumptions that connect inputs to decisions.", y)
    y = section(c, "Evidence ladder", "A unit test checks a contract. A synthetic study checks behavior under a specified generator. Independent field evidence tests whether the model transfers to farms. These support different claims.", y)
    y = diagram(c, ["Contract tests", "Synthetic studies", "Independent evidence"], y, "Figure R.1")
    for code, name, _, _ in STUDIES:
        y = para(c, f"{code}  /  {name}", 46, y - 8, W - 92, 12, 17, GREEN, True)
    checked_page(c, y)
    page += 1
    for code, name, lessons, refs in STUDIES:
        marks.append((f"{code} — {name}", page - 1))
        for i, (heading, first, second, nodes) in enumerate(lessons, 1):
            base(c, label, page)
            y = para(c, f"{code}  /  LESSON {i}", 46, H - 62, W - 92, 10, 13, GREEN, True) - 9
            y = para(c, heading, 46, y, W - 92, 22, 27, INK, True) - 18
            y = section(c, "Foundations", first, y)
            y = section(c, "Technical interpretation", second, y)
            y = diagram(c, nodes, y - 5, f"Figure {code}.{i}")
            y = section(c, "Implementation trail", STUDY_TRAILS[code] + " Files are under farm_twin/research/.", y)
            y = section(c, "Inspect the project", f"Read docs/research/{code}.md and docs/research/experiment_protocol.md. "
                        "Trace the stated assumptions to the matching research kernel and tests. "
                        "Record which evidence would change the conclusion.", y)
            checked_page(c, y)
            page += 1
        for i, (heading, first, second, nodes) in enumerate(ADVANCED[code], 1):
            base(c, label, page)
            y = para(c, f"{code}  /  TECHNICAL WORKSHOP {i}", 46, H - 62, W - 92, 10, 13, GREEN, True) - 9
            y = para(c, heading, 46, y, W - 92, 22, 27, INK, True) - 18
            y = section(c, "Set up the example", first, y)
            y = section(c, "Work through it", second, y)
            y = diagram(c, nodes, y - 5, f"Figure {code}.W{i}")
            y = section(c, "Review", "Check the units and assumptions. Change one assumption at a time and explain how the conclusion changes. The numerical examples on this page are teaching examples.", y)
            checked_page(c, y)
            page += 1
        base(c, label, page)
        y = para(c, f"{code}  /  Related literature", 46, H - 65, W - 92, 22, 28, INK, True) - 22
        y = para(c, "These sources address related methods or settings. Their results do not validate the Farm Twin implementation. Click a title to open the source.", 46, y, W - 92, 11, 16, MUTED) - 20
        for title, url, note in refs:
            top = y
            y = para(c, title, 46, y, W - 92, 12, 17, GREEN, True) - 4
            c.linkURL(url, (46, y, W - 46, top), relative=0, thickness=0)
            y = para(c, note, 46, y, W - 92, 11, 16) - 18
        checked_page(c, y)
        page += 1
    c.save()
    return buf.getvalue(), marks


def system_guide():
    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=(W, H))
    label = "UNIFIED SYSTEM"
    marks = []
    title_page(c, label, "Unified System Handbook", "A guided tour followed by the complete System and HALO volumes.")
    page = 2
    base(c, label, page)
    y = para(c, "The complete reading path", 46, H - 65, W - 92, 23, 29, INK, True) - 18
    y = section(c, "Part I", "The following guide connects the physical farm, evidence, models, decisions and software. Read it first for the overall architecture and proposed contributions.", y)
    y = section(c, "Part II", "The existing project guide provides implementation walkthroughs and review questions. It reflects its build-time snapshot.", y)
    y = section(c, "Parts III and IV", "The complete supplied Volume 1 and Volume 2 follow as appendices, including their original figures, exercises, references and page numbers. Their original claims and instructions describe the source editions. Check current repository status before acting on them.", y)
    y = diagram(c, ["System guide", "Implementation guide", "Complete volumes"], y, "Figure S.1")
    guide_pages = 2 + len(SYSTEM_MAP)
    companion_pages = len(PdfReader(OUT / "Farm_Twin_System_Handbook.pdf").pages)
    y = section(c, "PDF page ranges", f"Guided introduction 1–{guide_pages}. "
                f"Implementation guide {guide_pages+1}–{guide_pages+companion_pages}. "
                f"Volume 1 begins on page {guide_pages+companion_pages+1}. "
                f"Volume 2 begins on page {guide_pages+companion_pages+181}. "
                "The source pages retain their original printed numbering.", y)
    checked_page(c, y)
    page += 1
    for i, (heading, first, second, nodes) in enumerate(SYSTEM_MAP, 1):
        marks.append((heading, page - 1))
        base(c, label, page)
        y = para(c, f"SYSTEM GUIDE  /  {i:02d}", 46, H - 62, W - 92, 10, 13, GREEN, True) - 9
        y = para(c, heading, 46, y, W - 92, 22, 27, INK, True) - 18
        y = section(c, "Start with the physical meaning", first, y)
        y = section(c, "How the pieces connect", second, y)
        y = diagram(c, nodes, y - 5, f"Figure S.{i + 1}")
        y = section(c, "Repository trail", SYSTEM_TRAILS[i-1] + ". Paths without docs/ or frontend/ begin under farm_twin/.", y)
        checked_page(c, y)
        page += 1
    c.save()
    return buf.getvalue(), marks


def assemble(path, guide, extra):
    raw, marks = guide
    writer = PdfWriter()
    writer.append(PdfReader(BytesIO(raw)), outline_item="Part I — Guided introduction")
    for title, page in marks:
        writer.add_outline_item(title=title, page_number=page)
    for title, source in extra:
        writer.append(str(source), outline_item=title, import_outline=True)
    writer.add_metadata({"/Title": path.stem.replace("_", " "), "/Author": "Farm Twin project"})
    with path.open("wb") as stream:
        writer.write(stream)
    return len(PdfReader(path).pages)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-dir", type=Path, default=Path.home() / "Downloads")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    v1 = args.source_dir / "Farm_Twin_Vol1_System.pdf"
    v2 = args.source_dir / "Farm_Twin_Vol2_HALO.pdf"
    system = OUT / "Farm_Twin_System_Handbook_V7.pdf"
    research = OUT / "Farm_Twin_Research_Field_Guide_V7.pdf"
    inputs = [OUT / "Farm_Twin_System_Handbook.pdf", OUT / "Farm_Twin_Research_Companion.pdf", v1, v2]
    for source in inputs:
        if not source.is_file():
            raise FileNotFoundError(source)
    counts = {
        system.name: assemble(system, system_guide(), [
            ("Part II — Implementation guide", inputs[0]),
            ("Part III — Complete Volume 1: System", v1),
            ("Part IV — Complete Volume 2: HALO and research", v2),
        ]),
        research.name: assemble(research, research_guide(), [
            ("Part II — Research companion and walkthroughs", inputs[1]),
        ]),
    }
    manifest = {"pages": counts, "sha256": {
        str(p.name): sha256(p.read_bytes()).hexdigest() for p in [*inputs, system, research]}}
    (OUT / "farm_twin_v7_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
