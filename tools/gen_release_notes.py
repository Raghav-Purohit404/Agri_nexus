"""Render a release status table from status.yaml module-level four-level states."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

import yaml


def generate_release_notes(status_file: str | Path) -> str:
    data: dict[str, Any] = yaml.safe_load(Path(status_file).read_text(encoding="utf-8"))
    modules = data.get("modules", {})
    lines = [
        "# Release status",
        "",
        "Generated from `status.yaml`. `Validated` remains NO unless a real evidence link is reviewed.",
        "",
        "| Module | Coded | Tested | Integrated | Validated | Evidence |",
        "|---|:---:|:---:|:---:|:---:|---|",
    ]
    for name, state in sorted(modules.items()):
        def status(key: str) -> str:
            return "YES" if state.get(key) is True else "NO"
        evidence = str(state.get("evidence", "" )).replace("|", "/").replace("\n", " ")
        lines.append(f"| `{name}` | {status('coded')} | {status('tested')} | {status('integrated')} | {status('validated')} | {evidence} |")
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--status", default="status.yaml")
    parser.add_argument("--output", default="docs/RELEASE_NOTES.md")
    args = parser.parse_args()
    text = generate_release_notes(args.status)
    Path(args.output).write_text(text, encoding="utf-8")
    print(f"Generated {args.output} with {text.count(chr(10) + '| `')} module rows")


if __name__ == "__main__":
    main()
