"""Audit declared task evidence against files on disk without importing scientific modules."""
import argparse
import ast
from collections import Counter
import json
from pathlib import Path
from typing import Any

import yaml


def stub_functions(source: str) -> list[str]:
    """Find functions whose entire executable body raises NotImplementedError."""
    found: list[str] = []

    class Visitor(ast.NodeVisitor):
        def __init__(self) -> None:
            self.classes: list[str] = []

        def visit_ClassDef(self, node: ast.ClassDef) -> None:
            self.classes.append(node.name)
            self.generic_visit(node)
            self.classes.pop()

        def visit_FunctionDef(self, node: ast.FunctionDef | ast.AsyncFunctionDef) -> None:
            body = list(node.body)
            if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant):
                body = body[1:]
            if len(body) == 1 and isinstance(body[0], ast.Raise):
                exc = body[0].exc
                if isinstance(exc, ast.Call):
                    exc = exc.func
                if isinstance(exc, ast.Name) and exc.id == "NotImplementedError":
                    found.append(".".join([*self.classes, node.name]))
            self.generic_visit(node)

        visit_AsyncFunctionDef = visit_FunctionDef

    Visitor().visit(ast.parse(source))
    return found


def audit_task(task: dict[str, Any], root: Path) -> dict[str, Any]:
    missing, tests, stubs = [], [], []
    for name in task.get("key_files", []):
        path = root / name
        if not path.exists():
            missing.append(name)
        elif path.is_file() and path.suffix == ".py":
            if name.startswith("tests/") or path.name.startswith("test_"):
                tests.append(name)
            else:
                stubs.extend(f"{name}:{fn}" for fn in stub_functions(path.read_text(encoding="utf8")))
    return {"id": task["id"], "status": task.get("status", "UNKNOWN"),
            "declared_coded": task.get("coded"), "declared_tested": task.get("tested"),
            "declared_integrated": task.get("integrated"), "declared_validated": task.get("validated"),
            "missing": missing, "tests": tests, "stubs": stubs, "next_step": task.get("next_step", "")}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output", type=Path, default=Path("docs/research/implementation_audit_v8.md"))
    args = parser.parse_args()
    tasks = yaml.safe_load((args.root / "tasks.yaml").read_text(encoding="utf8"))["tasks"]
    rows = [audit_task(task, args.root) for task in tasks]
    counts = Counter(row["status"] for row in rows)
    lines = ["# Implementation audit", "",
             "Static inspection of the task ledger and its listed files. File presence and "
             "stub detection do not establish correctness, integration or field validation. "
             "Declared flags are historical claims. Run tests separately.", "",
             "## Ledger counts", "", *[f"- {k}: {v}" for k, v in sorted(counts.items())], "",
             "## Task evidence", "",
             "| Task | Declared status | Missing files | Listed test files | Stub functions |",
             "| --- | --- | ---: | ---: | ---: |"]
    for row in rows:
        lines.append(f"| {row['id']} | {row['status']} | {len(row['missing'])} | "
                     f"{len(row['tests'])} | {len(row['stubs'])} |")
    lines.extend(["", "## Inspection details", ""])
    for row in rows:
        lines.extend([f"### {row['id']}", "",
                      f"- Declared coded/tested/integrated/validated: "
                      f"{row['declared_coded']}/{row['declared_tested']}/"
                      f"{row['declared_integrated']}/{row['declared_validated']}",
                      "- Missing listed files: " + (", ".join(row["missing"]) or "none"),
                      "- Listed tests: " + (", ".join(row["tests"]) or "none listed"),
                      "- Stub functions: " + (", ".join(row["stubs"]) or "none in listed Python files"),
                      "- Ledger next step: " + str(row["next_step"]), ""])
    lines.extend(["## Research inventory", "",
                  "The separate research inventory is scoped and includes external evidence gaps.", ""])
    inventory = args.root / "docs/research/requirements_v5.json"
    if inventory.exists():
        for item in json.loads(inventory.read_text(encoding="utf8")):
            absent = [p for p in item.get("implementation_files", []) if not (args.root / p).exists()]
            lines.append(f"- {item['id']} — {item['status']}; missing implementation paths "
                         f"{len(absent)}. {item['description']}")
    module_ledger = args.root / "status.yaml"
    if module_ledger.exists():
        modules = yaml.safe_load(module_ledger.read_text(encoding="utf8"))["modules"]
        lines.extend(["", "## Module ledger", "",
                      "Flags below are declared values. File resolution is static and does not "
                      "prove that the module passes tests.", "",
                      "| Module | Coded | Tested | Integrated | Validated | Path |",
                      "| --- | --- | --- | --- | --- | --- |"])
        for name, flags in modules.items():
            stem = Path(*name.split("."))
            candidates = [stem.with_suffix(".py"), stem / "__init__.py"]
            resolved = next((str(p).replace("\\", "/") for p in candidates if (args.root / p).is_file()),
                            "UNRESOLVED")
            values = " | ".join(str(flags.get(k, "unknown")) for k in ("coded", "tested", "integrated", "validated"))
            lines.append(f"| {name} | {values} | {resolved} |")
    lines.extend(["", "## Non-HALO explicit stubs", "",
                  "These functions consist solely of a NotImplementedError. Review whether "
                  "the capability is intentionally unsupported before implementing it.", ""])
    for path in sorted((args.root / "farm_twin").rglob("*.py")):
        if "halo" in path.relative_to(args.root).parts:
            continue
        for name in stub_functions(path.read_text(encoding="utf8")):
            lines.append(f"- {path.relative_to(args.root).as_posix()}::{name}")
    output = args.output if args.output.is_absolute() else args.root / args.output
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines) + "\n", encoding="utf8")
    print(f"Audited {len(rows)} ledger tasks to {output}")


if __name__ == "__main__":
    main()
