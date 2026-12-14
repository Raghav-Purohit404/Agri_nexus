"""Tests for the docs-only textbook publishing tools and source boundaries."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

from tools.book_halo_sigs import collect
from tools.book_snippet import extract

ROOT = Path(__file__).resolve().parents[1]


def test_snippet_extraction_is_exact_and_hashed() -> None:
    body, digest = extract("farm_twin/models/crop/engine.py", 1, 4)
    assert body.startswith('"""')
    assert len(digest) == 64


def test_snippet_rejects_paths_outside_repo() -> None:
    with pytest.raises(ValueError, match="inside the repository"):
        extract("../AGENTS.md", 1, 2)


def test_halo_ast_inventory_reads_real_stubs_without_editing_them() -> None:
    entries = collect()
    assert entries
    assert any(item["module"].endswith("farm_twin/halo/interfaces.py") for item in entries)
    assert all("parameters" in item and "return" in item and "docstring" in item for item in entries)


def test_equations_use_the_chapter_number_not_the_source_folder() -> None:
    from tools.build_book import render_markdown

    rendered = render_markdown("$$x = 1$$", ROOT / "docs/book/chapters", "03")
    assert "(03.1)" in rendered


def test_sample_lab_fails_passes_and_mutant_is_caught() -> None:
    result = subprocess.run([sys.executable, "tools/book_labs_check.py", "lab19_1_scaled_attention"], cwd=ROOT, capture_output=True, text=True, timeout=40)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "'starter': 1, 'reference': 0, 'mutant': 1" in result.stdout


def test_smoke_pdf_is_three_pages_with_embedded_fonts() -> None:
    from pypdf import PdfReader

    pdf = ROOT / "docs/book/smoke/book_pipeline_smoke.pdf"
    assert pdf.is_file()
    reader = PdfReader(str(pdf))
    assert len(reader.pages) == 3
    all_font_names = []
    for page in reader.pages:
        fonts = page.get("/Resources", {}).get("/Font", {})
        for item in fonts.values():
            font = item.get_object()
            descendants = font.get("/DescendantFonts", [])
            candidates = [font, *(ref.get_object() for ref in descendants)]
            descriptors = [candidate.get("/FontDescriptor") for candidate in candidates]
            embedded_program = any(descriptor and any(k in descriptor.get_object() for k in ("/FontFile", "/FontFile2", "/FontFile3")) for descriptor in descriptors)
            embedded_type3_glyphs = str(font.get("/Subtype")) == "/Type3" and bool(font.get("/CharProcs"))
            assert embedded_program or embedded_type3_glyphs
            names = [font.get("/BaseFont"), *(candidate.get("/FontDescriptor").get_object().get("/FontName") for candidate in candidates if candidate.get("/FontDescriptor"))]
            all_font_names.extend(str(name) for name in names)
    assert any("DejaVuSans" in name for name in all_font_names)
    assert any("DejaVuSerif" in name for name in all_font_names)


def test_only_sample_lab_is_currently_catalogued_and_complete() -> None:
    lab = ROOT / "docs/book/labs/lab19_1_scaled_attention"
    for name in ("README.md", "starter.py", "test_lab.py", "hints.md"):
        assert (lab / name).is_file()



def test_code_listing_uses_source_range_without_misaligned_gutter() -> None:
    from tools.build_book import wrap_document

    rendered = wrap_document("listing test", "<pre>source</pre>")
    assert ".gutter{display:none}" in rendered


def test_history_table_can_preserve_exact_commit_subjects() -> None:
    from tools.book_lint import lint

    chapter = ROOT / "docs/book/chapters/17_history.md"
    assert not any("unresolved placeholder marker" in issue for issue in lint([chapter]))


def test_volume_builder_includes_lab_contract_and_hints() -> None:
    from tools.build_book import make_volume_html

    html, _ = make_volume_html(2)
    assert "Lab 18.1 — Change of variables" in html
    assert "Graded hints" in html
