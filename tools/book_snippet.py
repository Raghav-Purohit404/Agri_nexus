"""Extract source-backed textbook listings with reproducible file hashes."""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def extract(path: str, start: int, end: int) -> tuple[str, str]:
    """Return exact inclusive lines and the SHA-256 of the source file."""
    source = (ROOT / path).resolve()
    if ROOT not in source.parents:
        raise ValueError("snippet path must stay inside the repository")
    raw = source.read_bytes()
    lines = raw.decode("utf-8").splitlines()
    if start < 1 or end < start or end > len(lines):
        raise ValueError(f"invalid line range {start}:{end} for {path} ({len(lines)} lines)")
    return "\n".join(lines[start - 1 : end]) + "\n", hashlib.sha256(raw).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("path")
    parser.add_argument("start", type=int)
    parser.add_argument("end", type=int)
    parser.add_argument("--metadata", action="store_true")
    args = parser.parse_args()
    body, digest = extract(args.path, args.start, args.end)
    if args.metadata:
        print(f"<!-- snippet:{args.path}:{args.start}-{args.end}:sha256={digest} -->")
    print(body, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
