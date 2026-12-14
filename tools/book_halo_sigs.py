"""Extract HALO stub signatures and docstrings directly from Python AST."""
from __future__ import annotations

import ast
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HALO = ROOT / "farm_twin" / "halo"


def annotation(node: ast.expr | None) -> str:
    return ast.unparse(node) if node else "None"


def args_signature(args: ast.arguments) -> list[dict[str, str]]:
    positional = [*args.posonlyargs, *args.args]
    defaults = [None] * (len(positional) - len(args.defaults)) + list(args.defaults)
    result = []
    for arg, default in zip(positional, defaults, strict=True):
        result.append({"name": arg.arg, "annotation": annotation(arg.annotation), "default": ast.unparse(default) if default else ""})
    if args.vararg:
        result.append({"name": "*" + args.vararg.arg, "annotation": annotation(args.vararg.annotation), "default": ""})
    for arg, default in zip(args.kwonlyargs, args.kw_defaults, strict=True):
        result.append({"name": arg.arg, "annotation": annotation(arg.annotation), "default": ast.unparse(default) if default else ""})
    if args.kwarg:
        result.append({"name": "**" + args.kwarg.arg, "annotation": annotation(args.kwarg.annotation), "default": ""})
    return result


def collect() -> list[dict[str, object]]:
    entries: list[dict[str, object]] = []
    for path in sorted(HALO.rglob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        module = path.relative_to(ROOT).as_posix()

        def walk(nodes: list[ast.stmt], prefix: str = "") -> None:
            for node in nodes:
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    entries.append({
                        "module": module,
                        "name": f"{prefix}{node.name}",
                        "parameters": args_signature(node.args),
                        "return": annotation(node.returns),
                        "docstring": ast.get_docstring(node) or "",
                        "line": node.lineno,
                        "stub": any(isinstance(child, ast.Raise) and isinstance(child.exc, ast.Call) and isinstance(child.exc.func, ast.Name) and child.exc.func.id == "NotImplementedError" for child in ast.walk(node)),
                    })
                elif isinstance(node, ast.ClassDef):
                    walk(node.body, f"{prefix}{node.name}.")

        walk(tree.body)
    return entries


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    entries = collect()
    if args.json:
        print(json.dumps(entries, indent=2, ensure_ascii=False))
    else:
        for item in entries:
            params = ", ".join(f"{p['name']}: {p['annotation']}" + (f" = {p['default']}" if p['default'] else "") for p in item["parameters"])
            print(f"{item['module']}::{item['name']}({params}) -> {item['return']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
