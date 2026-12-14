"""Render PDF pages to PNG and record reproducible basic visual diagnostics."""
from __future__ import annotations

import argparse
import json
import random
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageStat
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / "docs" / "book"


def inspect(pdf: Path, output_dir: Path, sample_count: int = 25, requested_pages: list[int] | None = None) -> dict[str, object]:
    reader = PdfReader(str(pdf))
    pages = len(reader.pages)
    output_dir.mkdir(parents=True, exist_ok=True)
    pdftoppm = shutil.which("pdftoppm")
    sample = sorted(set(requested_pages)) if requested_pages else sorted(random.Random(20261214).sample(range(1, pages + 1), min(sample_count, pages)))
    if any(page < 1 or page > pages for page in sample):
        raise ValueError(f"requested page must be between 1 and {pages}")
    rendered: list[int] = []
    if not pdftoppm:
        raise RuntimeError("pdftoppm is required to render the visual QA pages")
    for page_no in sample:
        prefix = output_dir / f"page-{page_no:04d}"
        subprocess.run([pdftoppm, "-f", str(page_no), "-l", str(page_no), "-scale-to", "1200", "-png", str(pdf), str(prefix)], check=True, capture_output=True)
        rendered.append(page_no)
    png_files = sorted(output_dir.glob("page-*.png"))
    density = {}
    for path in png_files:
        with Image.open(path).convert("L") as image:
            stat = ImageStat.Stat(image)
            density[path.name] = round(255 - stat.mean[0], 2)
    embedded_font_names: set[str] = set()
    missing_fonts = []
    for page_no, page in enumerate(reader.pages, start=1):
        fonts = page.get("/Resources", {}).get("/Font", {})
        for key, indirect in fonts.items():
            font = indirect.get_object()
            name = str(font.get("/BaseFont", key))
            embedded_font_names.add(name)
            descriptor = font.get("/FontDescriptor")
            descendant_fonts = font.get("/DescendantFonts", [])
            if not descriptor and descendant_fonts:
                descriptor = descendant_fonts[0].get_object().get("/FontDescriptor")
            if str(font.get("/Subtype")) == "/Type3":
                # Chromium may subset a locally embedded face to Type3 vector glyphs.
                if not font.get("/CharProcs"):
                    missing_fonts.append({"page": page_no, "font": name})
            elif descriptor:
                desc = descriptor.get_object()
                if not any(k in desc for k in ("/FontFile", "/FontFile2", "/FontFile3")):
                    missing_fonts.append({"page": page_no, "font": name})
    report = {"pdf": str(pdf.relative_to(ROOT)), "page_count": pages, "sample_seed": 20261214, "sample_pages": rendered, "rendered_page_pngs": [p.relative_to(ROOT).as_posix() for p in png_files], "sample_ink_density": density, "font_names": sorted(embedded_font_names), "fonts_missing_embedded_program": missing_fonts, "pdf_outline_present": reader.outline is not None, "checks": {"page_floor": "NOT CHECKED HERE; see volume acceptance ledger", "visual_inspection": "manual image review required", "overflows": "NOT AUTOMATICALLY MEASURED"}}
    report_path = output_dir / "visual_qa.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--sample-count", type=int, default=25)
    parser.add_argument("--pages", help="comma-separated exact one-based pages to render")
    args = parser.parse_args()
    pdf = args.pdf if args.pdf.is_absolute() else ROOT / args.pdf
    output = args.output if args.output else BOOK / "qa" / pdf.stem
    if not output.is_absolute(): output = ROOT / output
    requested = [int(x) for x in args.pages.split(",")] if args.pages else None
    result = inspect(pdf, output, args.sample_count, requested)
    print(f"Rendered {len(result['sample_pages'])}/{result['page_count']} pages for visual review; {len(result['fonts_missing_embedded_program'])} non-embedded font entries found.")
    return 0 if not result["fonts_missing_embedded_program"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
