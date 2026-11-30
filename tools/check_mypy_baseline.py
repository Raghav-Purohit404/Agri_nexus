"""Run mypy and fail only when diagnostics exceed the committed ratchet."""

from __future__ import annotations

import argparse
import subprocess
import sys


def count_mypy_errors(output: str) -> int:
    return sum(1 for line in output.splitlines() if ": error:" in line)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-errors", type=int, required=True)
    parser.add_argument("paths", nargs="+", help="Files or directories to check")
    args = parser.parse_args()
    result = subprocess.run(
        [sys.executable, "-m", "mypy", *args.paths, "--show-error-codes", "--no-error-summary"],
        capture_output=True,
        text=True,
        check=False,
    )
    output = result.stdout + result.stderr
    errors = count_mypy_errors(output)
    if result.returncode != 0 and errors == 0:
        sys.stderr.write(output)
        print("mypy failed before producing parseable diagnostics", file=sys.stderr)
        return result.returncode or 1
    print(f"mypy diagnostics: {errors}; maximum allowed: {args.max_errors}")
    if errors > args.max_errors:
        sys.stderr.write(output)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
