"""Offline climate-index intake with explicit publication metadata.

Provider access and rights must be established before importing records.
No endpoint is inferred from a portal landing page.
"""
import csv
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


@dataclass(frozen=True)
class ClimateIndex:
    period: str
    index: str
    value: float | None
    available_at: datetime
    source: str


def read_index(path: Path) -> tuple[ClimateIndex, ...]:
    """Read a user-exported ENSO/IOD series. Blank values remain missing."""
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = []
        for row in csv.DictReader(stream):
            time = datetime.fromisoformat(row["available_at"])
            if time.utcoffset() is None or row["index"] not in {"ENSO", "IOD"} or not row["source"]:
                raise ValueError("index, source and timezone-aware availability required")
            value = float(row["value"]) if row["value"].strip() else None
            from math import isfinite
            if value is not None and not isfinite(value):
                raise ValueError("nonfinite index")
            rows.append(ClimateIndex(row["period"], row["index"], value, time, row["source"]))
    return tuple(rows)
