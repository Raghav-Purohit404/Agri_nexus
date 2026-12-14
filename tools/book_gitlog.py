"""Create an author-safe, commit-complete history dataset for chapter 17."""
from __future__ import annotations

import json
import re
import subprocess
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOOK_DATA = ROOT / "docs" / "book" / "data"


def run(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True, text=True, encoding="utf-8").stdout


def collect() -> dict[str, object]:
    freeze = run("rev-parse", "HEAD").strip()
    commits = []
    for line in run("log", "--reverse", "--date=iso-strict", "--format=%H%x1f%h%x1f%ad%x1f%s%x1f%an%x1f%B%x1e").split("\x1e"):
        if not line.strip():
            continue
        fields = line.strip("\n").split("\x1f", 5)
        if len(fields) != 6:
            continue
        full, short, date, subject, author, body = fields
        raw = run("show", "--format=", "--stat", "--numstat", full)
        files = []
        additions = deletions = 0
        for row in raw.splitlines():
            cols = row.split("\t")
            if len(cols) == 3 and cols[0].isdigit() and cols[1].isdigit():
                additions += int(cols[0]); deletions += int(cols[1]); files.append(cols[2])
        identity = f"{subject}\n{body}"
        tag = re.search(r"\[(W[0-9]+(?:-[A-Z0-9]+)?|BOOK-ch\d+)\]", identity)
        role = "developer" if not any(word in f"{author} {body}".lower() for word in ("codex", "antigravity", "agent")) else "Codex agent" if "codex" in f"{author} {body}".lower() else "Antigravity agent"
        touched = sorted({p.split("/", 1)[0] for p in files if "/" in p})
        commits.append({"hash": short, "full_hash": full, "date": date, "subject": subject, "task_id": tag.group(1) if tag else None, "author_label": role, "files": files, "file_count": len(files), "insertions": additions, "deletions": deletions, "top_level_paths": touched, "test_files": [p for p in files if p.startswith("tests/") or "/tests/" in p]})
    return {"freeze_hash": freeze, "commit_count": len(commits), "commits": commits}


def main() -> int:
    BOOK_DATA.mkdir(parents=True, exist_ok=True)
    data = collect()
    destination = BOOK_DATA / "commits.json"
    destination.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    counts = Counter(c["date"][:10] for c in data["commits"])
    print(f"Freeze {data['freeze_hash']}: {data['commit_count']} commits; {len(counts)} commit dates; wrote {destination.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
