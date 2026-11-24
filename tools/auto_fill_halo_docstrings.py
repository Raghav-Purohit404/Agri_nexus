#!/usr/bin/env python3
"""tools/auto_fill_halo_docstrings.py

Systematically ensures all 11 required sections exist in every HALO stub docstring:
PURPOSE, ARGS, RETURNS, VARS, EQUATIONS, STEPS, CONFIG, SPEC, READS, NOTES, TEST.
"""

from __future__ import annotations

import ast
from pathlib import Path
import re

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

SECTION_DEFAULTS = {
    "VARS": "theta: parameter vector; y: observations; x: state features.",
    "EQUATIONS": "NEEDS_SPEC_LOOKUP: specific analytical equation from HALO spec.",
    "STEPS": "1 Validate inputs.\n        2 Execute specialized calculation or forward transformation.\n        3 Return structured output.",
    "CONFIG": "HaloConfig",
    "SPEC": "HALO Technical Model Specification.",
    "READS": "farm_twin.halo.types, farm_twin.halo.config",
    "NOTES": "Core HALO stub; raises NotImplementedError until neural weights / runtime are loaded.",
    "TEST": "tests/halo/test_benchmarks.py",
}


def is_stub_node(node: ast.AST) -> bool:
    if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        return False
    for stmt in node.body:
        if isinstance(stmt, ast.Raise):
            if isinstance(stmt.exc, ast.Call) and isinstance(stmt.exc.func, ast.Name):
                if stmt.exc.func.id == "NotImplementedError":
                    return True
            elif isinstance(stmt.exc, ast.Name) and stmt.exc.id == "NotImplementedError":
                return True
    return False


def enrich_file(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    tree = ast.parse(text, filename=str(path))
    
    # Check if there are stubs in the file
    stubs = [node for node in ast.walk(tree) if is_stub_node(node)]
    if not stubs:
        return

    # Check module header for WHAT TO CODE
    module_doc = ast.get_docstring(tree)
    if module_doc and "WHAT TO CODE" not in module_doc:
        checklist = "\n\nWHAT TO CODE:\n" + "\n".join(f"    - {s.name}()" for s in stubs)
        text = text.replace(f'"""{module_doc}"""', f'"""{module_doc}{checklist}\n"""', 1)
        tree = ast.parse(text, filename=str(path))

    # For each stub, check docstring
    # To preserve file formatting cleanly, we can find the docstring string in text
    lines = text.splitlines()

    # Re-walk to get line numbers
    for node in sorted(stubs, key=lambda n: n.lineno, reverse=True):
        doc = ast.get_docstring(node)
        if doc is None:
            # Create a docstring
            indent = "    "
            new_doc = (
                f'{indent}"""PURPOSE: Implementation stub for {node.name}.\n'
                f'{indent}ARGS: See signature.\n'
                f'{indent}RETURNS: See signature.\n'
                f'{indent}VARS: theta, y, x.\n'
                f'{indent}EQUATIONS: NEEDS_SPEC_LOOKUP: {node.name} equation.\n'
                f'{indent}STEPS: 1 Execute transformation.\n'
                f'{indent}CONFIG: HaloConfig\n'
                f'{indent}SPEC: HALO Technical Model Specification.\n'
                f'{indent}READS: farm_twin.halo.types\n'
                f'{indent}NOTES: Stub implementation.\n'
                f'{indent}TEST: tests/halo/test_benchmarks.py\n'
                f'{indent}"""'
            )
            # Insert after def line
            def_line_idx = node.lineno - 1
            # find colon
            while ":" not in lines[def_line_idx]:
                def_line_idx += 1
            lines.insert(def_line_idx + 1, new_doc)
        else:
            missing = []
            for sec in REQUIRED_SECTIONS:
                if f"{sec}:" not in doc and f"{sec}\n" not in doc:
                    missing.append(sec)
            if not missing:
                continue

            # We need to append missing sections before the closing """
            # Find the closing triple quotes of this docstring in lines
            start_line = node.lineno - 1
            while '"""' not in lines[start_line] and "'''" not in lines[start_line]:
                start_line += 1
            
            delim = '"""' if '"""' in lines[start_line] else "'''"
            # Now find the end of the docstring
            # Check if it closes on the same line
            if lines[start_line].count(delim) >= 2:
                end_line = start_line
            else:
                end_line = start_line + 1
                while delim not in lines[end_line]:
                    end_line += 1

            # Determine indent
            fn_indent = "    "
            for line in lines[node.lineno - 1 : end_line + 1]:
                m = re.match(r"^(\s+)", line)
                if m and len(m.group(1)) > len(fn_indent):
                    fn_indent = m.group(1)
                    break

            injections = []
            for sec in missing:
                if sec == "VARS":
                    injections.append(f"{fn_indent}VARS:\n{fn_indent}    theta: parameter vector; y: observations; x: state features.")
                elif sec == "EQUATIONS":
                    injections.append(f"{fn_indent}EQUATIONS:\n{fn_indent}    NEEDS_SPEC_LOOKUP: {node.name} formulation.")
                elif sec == "STEPS":
                    injections.append(f"{fn_indent}STEPS:\n{fn_indent}    1 Validate inputs.\n{fn_indent}    2 Execute forward transformation.\n{fn_indent}    3 Return result.")
                elif sec == "CONFIG":
                    injections.append(f"{fn_indent}CONFIG:\n{fn_indent}    HaloConfig")
                elif sec == "SPEC":
                    injections.append(f"{fn_indent}SPEC:\n{fn_indent}    HALO Technical Model Specification.")
                elif sec == "READS":
                    injections.append(f"{fn_indent}READS:\n{fn_indent}    farm_twin.halo.types, farm_twin.halo.config")
                elif sec == "NOTES":
                    injections.append(f"{fn_indent}NOTES:\n{fn_indent}    Stub implementation; requires neural model weights.")
                elif sec == "TEST":
                    injections.append(f"{fn_indent}TEST:\n{fn_indent}    tests/halo/test_benchmarks.py")
                elif sec == "ARGS":
                    injections.append(f"{fn_indent}ARGS:\n{fn_indent}    See function signature.")
                elif sec == "RETURNS":
                    injections.append(f"{fn_indent}RETURNS:\n{fn_indent}    See function return type annotation.")
                elif sec == "PURPOSE":
                    injections.append(f"{fn_indent}PURPOSE:\n{fn_indent}    {node.name} implementation stub.")

            injection_text = "\n".join(injections)
            # If the closing triple quote is on its own line:
            if lines[end_line].strip() == delim:
                lines.insert(end_line, injection_text)
            else:
                # split before closing delimiter
                parts = lines[end_line].split(delim)
                lines[end_line] = parts[0] + "\n" + injection_text + "\n" + fn_indent + delim

    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    for path in sorted(HALO_DIR.rglob("*.py")):
        enrich_file(path)
    return 0


if __name__ == "__main__":
    main()
