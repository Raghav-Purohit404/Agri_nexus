from __future__ import annotations

from pathlib import Path

from tools.book_halo_sigs import collect


ROOT = Path(__file__).resolve().parents[1]
CHAPTER = ROOT / "docs/book/chapters/20_halo_file_by_file.md"


def _signature(item: dict[str, object]) -> str:
    params = []
    for param in item["parameters"]:  # type: ignore[union-attr]
        text = f"{param['name']}: {param['annotation']}"  # type: ignore[index]
        if param["default"]:  # type: ignore[index]
            text += f" = {param['default']}"  # type: ignore[index]
        params.append(text)
    return f"{item['name']}({', '.join(params)}) -> {item['return']}"


def test_chapter_20_signatures_match_live_halo_ast() -> None:
    text = CHAPTER.read_text(encoding="utf-8")
    entries = collect()
    assert f"AST inventory contains {len(entries)} callable signatures" in text
    assert f"of which {sum(bool(item['stub']) for item in entries)} are marked as stubs" in text
    for item in entries:
        assert f"`{_signature(item)}`" in text, f"stale signature: {item['module']}::{item['name']}"


def test_chapter_20_lists_empty_python_package_modules() -> None:
    text = CHAPTER.read_text(encoding="utf-8")
    for module in (
        "farm_twin/halo/__init__.py",
        "farm_twin/halo/config.py",
        "farm_twin/halo/plotpure/__init__.py",
    ):
        assert module in text

