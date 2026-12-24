"""Blocked evaluation utilities. Units are independent blocks, not individual rows."""
from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray
from scipy.stats import norm

FloatArray = NDArray[np.float64]


@dataclass(frozen=True)
class Interval:
    estimate: float
    low: float
    high: float
    blocks: int


def probability_scores(probabilities: Sequence[float], outcomes: Sequence[int]) -> dict[str, float]:
    p, y = np.asarray(probabilities, dtype=float), np.asarray(outcomes, dtype=float)
    if p.shape != y.shape or p.ndim != 1 or not len(p) or not np.isfinite(p).all():
        raise ValueError("nonempty paired finite vectors required")
    if np.any((p < 0) | (p > 1)) or not np.isin(y, [0, 1]).all():
        raise ValueError("invalid probability or outcome")
    # Exact impossible forecasts have infinite log loss.
    with np.errstate(divide="ignore", invalid="ignore"):
        log_loss = -np.mean(np.log(np.where(y == 1, p, 1 - p)))
    return {"brier": float(np.mean((p-y)**2)), "log_loss": float(log_loss)}


def paired_interval(differences: Sequence[float], blocks: Sequence[str], *, seed: int,
                    repeats: int = 2000) -> Interval:
    d = np.asarray(differences, dtype=float)
    if d.ndim != 1 or len(d) != len(blocks) or not np.isfinite(d).all() or repeats < 2:
        raise ValueError("invalid paired data")
    keys = sorted(set(blocks))
    if len(keys) < 2:
        raise ValueError("INSUFFICIENT_EVIDENCE: at least two independent blocks required")
    means = np.array([d[np.array(blocks) == key].mean() for key in keys])
    rng = np.random.default_rng(seed)
    draws = rng.choice(means, size=(repeats, len(keys)), replace=True).mean(axis=1)
    lo, hi = np.quantile(draws, [.025, .975])
    return Interval(float(means.mean()), float(lo), float(hi), len(keys))


def rolling_splits(times: Sequence[int], *, gap: int = 0) -> list[tuple[list[int], list[int]]]:
    if gap < 0:
        raise ValueError("gap must be nonnegative")
    return [([i for i, t in enumerate(times) if t < test-gap],
             [i for i, t in enumerate(times) if t == test])
            for test in sorted(set(times)) if any(t < test-gap for t in times)]


def group_splits(groups: Sequence[str]) -> list[tuple[list[int], list[int]]]:
    return [([i for i, g in enumerate(groups) if g != key], [i for i, g in enumerate(groups) if g == key])
            for key in sorted(set(groups))] if len(set(groups)) > 1 else []


def holm(pvalues: Sequence[float]) -> list[float]:
    if any(not 0 <= p <= 1 for p in pvalues):
        raise ValueError("invalid p value")
    result = [0.0] * len(pvalues)
    previous = 0.0
    for rank, i in enumerate(sorted(range(len(pvalues)), key=lambda j: pvalues[j])):
        previous = min(1.0, max(previous, (len(pvalues)-rank)*pvalues[i]))
        result[i] = previous
    return result


def approximate_power(effect: float, block_sd: float, blocks: int, alpha: float = .05) -> float:
    """Normal approximation for a two-sided paired test with independent blocks."""
    if block_sd <= 0 or blocks < 2 or not 0 < alpha < 1:
        raise ValueError("positive pilot SD, blocks >= 2 and valid alpha required")
    z = norm.ppf(1-alpha/2)
    shift = abs(effect) * np.sqrt(blocks) / block_sd
    return float(norm.cdf(-z-shift) + 1-norm.cdf(z-shift))
