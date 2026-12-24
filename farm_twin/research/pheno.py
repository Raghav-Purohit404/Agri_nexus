"""Likelihood for irregularly observed onset on a discrete calendar."""
from dataclasses import dataclass
from math import log
from typing import Literal

import numpy as np

from farm_twin.research.heat import onset_distribution


@dataclass(frozen=True)
class OnsetRecord:
    censoring: Literal["exact", "left", "right", "interval", "missing"]
    lower: int | None
    upper: int | None


def onset_log_probability(hazards: tuple[float, ...], record: OnsetRecord) -> float:
    mass = onset_distribution(hazards)
    n = len(hazards)
    lo, hi = record.lower, record.upper
    if record.censoring == "missing":
        if lo is not None or hi is not None:
            raise ValueError("missing observation cannot have bounds")
        return 0.
    if record.censoring == "left" and lo is None and hi is not None and 0 <= hi < n:
        p = sum(mass[:hi+1])
    elif record.censoring == "right" and lo is not None and hi is None and 0 <= lo < n:
        p = sum(mass[lo+1:])
    elif (record.censoring in {"exact", "interval"} and lo is not None and hi is not None
          and 0 <= lo <= hi < n and (record.censoring != "exact" or lo == hi)):
        p = sum(mass[lo:hi+1])
    else:
        raise ValueError("invalid censoring bounds")
    return log(p) if p else -np.inf


def empirical_calendar(records: tuple[OnsetRecord, ...], days: int, *, smoothing: float) -> tuple[float, ...]:
    """Smoothed exact-date baseline, with an explicit beyond-window category."""
    if days < 1 or smoothing <= 0:
        raise ValueError("positive days and smoothing required")
    counts = np.full(days+1, smoothing)
    for record in records:
        if record.censoring != "exact" or record.lower is None or record.lower != record.upper:
            continue
        if not 0 <= record.lower < days:
            raise ValueError("onset outside calendar")
        counts[record.lower] += 1
    return tuple(float(x) for x in counts/counts.sum())
