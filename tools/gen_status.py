#!/usr/bin/env python3
"""tools/gen_status.py

Generates docs/STATUS.md and docs/PENDING.md from tasks.yaml and status.yaml.
Single source of truth generator for project progress and pending work.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import yaml


def load_yaml(path: Path) -> dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def generate_status_md(tasks_data: dict[str, Any], status_data: dict[str, Any], root: Path) -> None:
    tasks: list[dict[str, Any]] = tasks_data.get("tasks", [])
    modules: dict[str, dict[str, Any]] = status_data.get("modules", {})

    total_tasks = len(tasks)
    status_counts: dict[str, int] = {}
    for t in tasks:
        st = t.get("status", "TODO")
        status_counts[st] = status_counts.get(st, 0) + 1

    lines: list[str] = [
        "# Farm Digital Twin — System Status Report",
        "",
        "> Generated automatically by `tools/gen_status.py` from `tasks.yaml` and `status.yaml`.",
        "",
        "## 1. High-Level Progress Summary",
        "",
        f"- **Total Tasks**: {total_tasks}",
    ]

    for st, count in sorted(status_counts.items()):
        pct = (count / total_tasks * 100) if total_tasks else 0
        lines.append(f"- **{st}**: {count} ({pct:.1f}%)")

    lines.extend([
        "",
        "## 2. Module Four-Level Status (`status.yaml`)",
        "",
        "| Module | Coded | Tested | Integrated | Validated | Milestone | Evidence / Notes |",
        "|---|:---:|:---:|:---:|:---:|:---:|---|",
    ])

    for mod_name, mod in sorted(modules.items()):
        c = "✅" if mod.get("coded") else "❌"
        t = "✅" if mod.get("tested") else "❌"
        i = "✅" if mod.get("integrated") else "❌"
        v = "✅" if mod.get("validated") else "❌"
        m = mod.get("milestone", "-")
        ev = mod.get("evidence", "")
        lines.append(f"| `{mod_name}` | {c} | {t} | {i} | {v} | {m} | {ev} |")

    lines.extend([
        "",
        "## 3. Complete Task Ledger (`tasks.yaml`)",
        "",
        "| ID | Wave | Title | Tier | Status | Coded | Tested | Integrated | Validated | Pytest | Next Step |",
        "|---|---|---|:---:|:---:|:---:|:---:|:---:|:---:|---|---|",
    ])

    for t in tasks:
        tid = t.get("id", "")
        wave = t.get("wave", "")
        title = t.get("title", "")
        tier = t.get("tier", "")
        st = t.get("status", "")
        c = "✅" if t.get("coded") else "❌"
        te = "✅" if t.get("tested") else "❌"
        i = "✅" if t.get("integrated") else "❌"
        v = "✅" if t.get("validated") else "❌"
        py = t.get("pytest", "-")
        nxt = t.get("next_step", "")
        lines.append(f"| `{tid}` | {wave} | {title} | {tier} | {st} | {c} | {te} | {i} | {v} | {py} | {nxt} |")

    lines.append("")
    out_path = root / "docs" / "STATUS.md"
    out_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"Generated {out_path}")


def generate_pending_md(tasks_data: dict[str, Any], root: Path) -> None:
    tasks: list[dict[str, Any]] = tasks_data.get("tasks", [])
    pending_tasks = [t for t in tasks if t.get("status") != "DONE"]

    lines: list[str] = [
        "# Farm Digital Twin — Pending Tasks Ledger",
        "",
        "> Generated automatically by `tools/gen_status.py` from `tasks.yaml`.",
        f"> Total Pending Tasks: {len(pending_tasks)} / {len(tasks)}",
        "",
    ]

    # Group by wave
    waves: dict[str, list[dict[str, Any]]] = {}
    for t in pending_tasks:
        w = t.get("wave", "OTHER")
        waves.setdefault(w, []).append(t)

    for wave_name, w_tasks in waves.items():
        lines.extend([
            f"## Wave: {wave_name}",
            "",
        ])
        for t in w_tasks:
            tid = t.get("id", "")
            title = t.get("title", "")
            tier = t.get("tier", "")
            st = t.get("status", "")
            nxt = t.get("next_step", "")
            files = ", ".join(f"`{f}`" for f in t.get("key_files", []))
            lines.extend([
                f"### [{tid}] {title}",
                f"- **Tier**: {tier} | **Status**: {st}",
                f"- **Key Files**: {files}",
                f"- **Exact Next Step**: {nxt}",
                "",
            ])

    out_path = root / "docs" / "PENDING.md"
    out_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"Generated {out_path}")


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    tasks_path = root / "tasks.yaml"
    status_path = root / "status.yaml"

    if not tasks_path.exists():
        print(f"Error: {tasks_path} not found", file=sys.stderr)
        sys.exit(1)
    if not status_path.exists():
        print(f"Error: {status_path} not found", file=sys.stderr)
        sys.exit(1)

    tasks_data = load_yaml(tasks_path)
    status_data = load_yaml(status_path)

    generate_status_md(tasks_data, status_data, root)
    generate_pending_md(tasks_data, root)


if __name__ == "__main__":
    main()
