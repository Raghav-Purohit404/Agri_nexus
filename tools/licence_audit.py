"""Fail when GPL/AGPL/EUPL components are recorded in the in-process runtime."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path


COPYLEFT = ("GPL-", "AGPL-", "EUPL-")
SEPARATE_BOUNDARIES = {"out-of-process", "api boundary", "subprocess/container", "http api"}


def find_violations(path: str | Path) -> list[dict[str, str]]:
    with Path(path).open(newline="", encoding="utf-8-sig") as handle:
        rows = list(csv.DictReader(handle))
    violations = []
    for row in rows:
        license_name = (row.get("Licence") or "").upper()
        boundary = (row.get("Boundary_Type") or "").strip().lower()
        runtime = (row.get("Runtime_Path") or "").strip().lower()
        if any(license_name.startswith(copyleft) for copyleft in ("GPL-", "AGPL-", "EUPL-")):
            is_separate = boundary in SEPARATE_BOUNDARIES or runtime in {"none", "data store", "http api", "subprocess/container"}
            if not is_separate:
                violations.append(row)
    return violations


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("path", nargs="?", default="docs/licence_register.csv")
    args = parser.parse_args()
    violations = find_violations(args.path)
    if violations:
        for row in violations:
            print(f"COPyleft runtime violation: {row.get('Package_or_Dataset')} ({row.get('Licence')})")
        return 1
    print("No GPL/AGPL/EUPL in-process runtime entries found.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
