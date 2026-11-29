"""Pre-registered field trial design and sample-size calculation."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from math import ceil


@dataclass(frozen=True)
class PowerDesign:
    n_per_arm: int
    cv: float
    relative_effect: float
    alpha: float
    power: float
    pseudoreplication_warning: str | None
    border_rows_excluded: int
    preregistered: bool
    registration_hash: str


def calculate_design_power(
    *,
    cv: float,
    relative_effect: float,
    alpha: float = 0.05,
    power: float = 0.8,
    clustered: bool = False,
    border_rows_excluded: int = 0,
) -> PowerDesign:
    """Use the specified approximation n=15.7*(CV/(delta/mu))^2 per arm."""
    if cv <= 0 or relative_effect <= 0:
        raise ValueError("cv and relative_effect must be positive")
    if alpha != 0.05 or power != 0.8:
        raise ValueError("the specified 15.7 coefficient applies to alpha=0.05 and power=0.8")
    if border_rows_excluded < 0:
        raise ValueError("border_rows_excluded must be non-negative")
    n = ceil(15.7 * (cv / relative_effect) ** 2)
    warning = "Plants within a plot are subsamples, not independent experimental replicates." if clustered else None
    record = {
        "cv": cv,
        "relative_effect": relative_effect,
        "alpha": alpha,
        "power": power,
        "clustered": clustered,
        "border_rows_excluded": border_rows_excluded,
    }
    record_hash = hashlib.sha256(json.dumps(record, sort_keys=True).encode()).hexdigest()
    return PowerDesign(n, cv, relative_effect, alpha, power, warning, border_rows_excluded, True, record_hash)
