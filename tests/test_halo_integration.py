"""Boundary tests for the intentionally unimplemented HALO package."""

from __future__ import annotations

import ast
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
HALO = ROOT / "farm_twin" / "halo"


def test_core_and_halo_contract_imports_do_not_load_optional_ml_frameworks() -> None:
    code = (
        "import sys; import farm_twin; import farm_twin.halo; "
        "assert not {'torch', 'sbi', 'bayesflow', 'lampe'} & sys.modules.keys()"
    )
    result = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True, check=False)
    assert result.returncode == 0, result.stderr


def test_every_checklist_internal_remains_an_explicit_not_implemented_stub() -> None:
    checklist = HALO / "IMPLEMENTATION_CHECKLIST.md"
    required = sum(line.startswith("- [ ] `farm_twin.halo.") for line in checklist.read_text(encoding="utf-8").splitlines())
    stubs = 0
    for path in HALO.rglob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                raises_not_implemented = any(
                    isinstance(child, ast.Raise)
                    and isinstance(child.exc, ast.Call)
                    and isinstance(child.exc.func, ast.Name)
                    and child.exc.func.id == "NotImplementedError"
                    for child in ast.walk(node)
                )
                if raises_not_implemented:
                    stubs += 1
    assert required == stubs == 77
