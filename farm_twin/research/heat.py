"""Research-only stage, heat exposure and one-query decision models."""
from collections.abc import Sequence
from dataclasses import dataclass
from enum import Enum
from math import isclose

import numpy as np


class Action(str, Enum):
    WARN_NOW = "WARN_NOW"
    DO_NOT_WARN = "DO_NOT_WARN"
    ASK_FARMER = "ASK_FARMER"
    WAIT_FOR_FORECAST = "WAIT_FOR_FORECAST"
    ABSTAIN = "ABSTAIN"


def onset_distribution(hazards: Sequence[float]) -> tuple[float, ...]:
    """Discrete hazard probabilities plus an explicit right-censored tail."""
    if not hazards or any(not 0 <= h <= 1 for h in hazards):
        raise ValueError("hazards must be probabilities")
    survival = 1.0
    masses = []
    for hazard in hazards:
        masses.append(survival * hazard)
        survival *= 1-hazard
    return (*masses, survival)


def interval_likelihood(masses: Sequence[float], lower: int, upper: int) -> float:
    """Inclusive onset interval, excluding the final censored category."""
    if not 0 <= lower <= upper < len(masses)-1 or any(p < 0 for p in masses) or not isclose(sum(masses), 1):
        raise ValueError("invalid distribution or interval")
    return float(sum(masses[lower:upper+1]))


def heat_exposure(tmax: Sequence[float], *, threshold: float, days: int,
                  start: int, end: int) -> bool:
    """Exposure in [start,end); missing temperatures are rejected."""
    if days < 1 or not 0 <= start < end <= len(tmax) or not np.isfinite(tmax).all():
        raise ValueError("invalid exposure window or missing temperature")
    run = 0
    for value in tmax[start:end]:
        run = run+1 if value > threshold else 0
        if run >= days:
            return True
    return False


def joint_risk(paths: Sequence[Sequence[float]], windows: Sequence[tuple[int, int]], *,
               threshold: float, days: int) -> float:
    if not paths or len(paths) != len(windows):
        raise ValueError("paired weather and stage draws required")
    return float(np.mean([heat_exposure(path, threshold=threshold, days=days, start=a, end=b)
                          for path, (a, b) in zip(paths, windows)]))


def bayes_risk(p: float, false_alarm: float, miss: float) -> float:
    if not 0 <= p <= 1 or min(false_alarm, miss) < 0:
        raise ValueError("invalid probability or cost")
    return min(false_alarm*(1-p), miss*p)


@dataclass(frozen=True)
class Query:
    timely: float
    cost: float
    branches: tuple[tuple[float, float], ...]  # probability and posterior risk probability


def acquisition(p: float, query: Query, *, false_alarm: float, miss: float,
                forecast_branches: tuple[tuple[float, float], ...] | None = None) -> tuple[Action, dict[str, float]]:
    def expected(branches: tuple[tuple[float, float], ...]) -> float:
        if (not branches or any(w < 0 or not 0 <= v <= 1 for w, v in branches)
                or not isclose(sum(w for w, _ in branches), 1, abs_tol=1e-9)
                or not isclose(sum(w*v for w, v in branches), p, abs_tol=1e-9)):
            raise ValueError("incoherent posterior branches")
        return sum(w*bayes_risk(v, false_alarm, miss) for w, v in branches)
    if not 0 <= query.timely <= 1 or query.cost < 0:
        raise ValueError("invalid response probability or cost")
    now = bayes_risk(p, false_alarm, miss)
    immediate = Action.WARN_NOW if false_alarm*(1-p) < miss*p else Action.DO_NOT_WARN
    losses = {immediate.value: now,
              Action.ASK_FARMER.value: query.cost + query.timely*expected(query.branches)+(1-query.timely)*now}
    if forecast_branches is not None:
        losses[Action.WAIT_FOR_FORECAST.value] = expected(forecast_branches)
    # Insertion order breaks ties in favor of the immediate action, then lower burden.
    ordered = {k: losses[k] for k in (immediate.value, Action.WAIT_FOR_FORECAST.value, Action.ASK_FARMER.value)
               if k in losses}
    best = min(ordered, key=lambda k: round(ordered[k], 12))
    return Action(best), ordered
