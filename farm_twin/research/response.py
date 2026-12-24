"""Discrete response survival and noisy stage-report updates."""
from collections.abc import Sequence
from math import isclose

from farm_twin.research.irrigation import survival


def timely_probability(runs: list[tuple[float, bool]], deadline: float) -> float:
    if deadline < 0 or not runs:
        raise ValueError("nonempty response history and nonnegative deadline required")
    if deadline > max(t for t, _ in runs) and not any(t == max(v for v, _ in runs) and e for t, e in runs):
        raise ValueError("INSUFFICIENT_EVIDENCE: deadline beyond observed follow-up")
    return 1-next((s for t, s in reversed(survival(runs)) if t <= deadline), 1.)


def update_stage(prior: Sequence[float], likelihood: Sequence[float]) -> tuple[float, ...]:
    if len(prior) != len(likelihood) or not prior or any(v < 0 for v in (*prior, *likelihood)):
        raise ValueError("invalid prior or likelihood")
    if not isclose(sum(prior), 1):
        raise ValueError("prior must sum to one")
    weights = [a*b for a, b in zip(prior, likelihood)]
    if not sum(weights):
        raise ValueError("report impossible under model")
    return tuple(v/sum(weights) for v in weights)
