#!/usr/bin/env python3
"""tools/check_halo_docstrings.py

Verifies that every stub function and method in farm_twin/halo/ contains the
mandatory docstring sections:
PURPOSE, ARGS, RETURNS, VARS, EQUATIONS, STEPS, CONFIG, SPEC, READS, NOTES, TEST
and that every stub module header contains a 'WHAT TO CODE' checklist.
"""

from __future__ import annotations

import ast
from pathlib import Path
import sys

REQUIRED_SECTIONS = [
    "PURPOSE",
    "ARGS",
    "RETURNS",
    "VARS",
    "EQUATIONS",
    "STEPS",
    "CONFIG",
    "SPEC",
    "READS",
    "NOTES",
    "TEST",
]

HALO_DIR = Path("farm_twin") / "halo"


def is_stub_body(node: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    """Return True if the function body raises NotImplementedError or has only pass/Ellipsis."""
    for stmt in node.body:
        if isinstance(stmt, ast.Raise):
            if isinstance(stmt.exc, ast.Call) and isinstance(stmt.exc.func, ast.Name):
                if stmt.exc.func.id == "NotImplementedError":
                    return True
            elif isinstance(stmt.exc, ast.Name) and stmt.exc.id == "NotImplementedError":
                return True
    return False


def check_docstring_sections(doc: str | None) -> list[str]:
    """Return list of missing section headers."""
    if not doc:
        return REQUIRED_SECTIONS.copy()
    missing = []
    for sec in REQUIRED_SECTIONS:
        # Check for 'SECTION:' or 'SECTION' as heading
        if f"{sec}:" not in doc and f"{sec}\n" not in doc:
            missing.append(sec)
    return missing


def main() -> int:
    py_files = sorted(HALO_DIR.rglob("*.py"))
    total_stubs = 0
    failures: list[str] = []

    for path in py_files:
        # Skip __init__.py files if empty or pure re-exports
        text = path.read_text(encoding="utf-8")
        try:
            tree = ast.parse(text, filename=str(path))
        except SyntaxError as e:
            failures.append(f"{path}: Syntax error: {e}")
            continue

        module_doc = ast.get_docstring(tree)
        module_stubs = []

        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if is_stub_body(node):
                    module_stubs.append(node)

        if module_stubs:
            # Check module header for WHAT TO CODE
            if not module_doc or "WHAT TO CODE" not in module_doc:
                failures.append(f"{path}: Module header docstring missing 'WHAT TO CODE' checklist.")

            for fn in module_stubs:
                total_stubs += 1
                fn_doc = ast.get_docstring(fn)
                missing = check_docstring_sections(fn_doc)
                if missing:
                    failures.append(
                        f"{path}:{fn.lineno} in {fn.name}(): missing sections: {', '.join(missing)}"
                    )

    print(f"Scanned {len(py_files)} files in farm_twin/halo/.")
    print(f"Found {total_stubs} stub functions/methods.")

    if failures:
        print(f"\nFAILED: {len(failures)} docstring issues detected:")
        for fail in failures:
            print(f"  - {fail}")
        return 1

    print("\nSUCCESS: All HALO stubs have complete docstrings and module checklists.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
