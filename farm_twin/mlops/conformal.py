"""Finite-sample split-conformal intervals with season-level separation."""

from __future__ import annotations
from typing import Any
from numpy.typing import NDArray

from dataclasses import dataclass
from math import ceil, isfinite
from collections.abc import Mapping, Sequence

import numpy as np


@dataclass(frozen=True)
class ConformalResult:
    q_hat: float
    alpha: float
    coverage: float | None
    n_calibration: int
    n_evaluation: int
    calibration_seasons: tuple[str, ...]
    evaluation_seasons: tuple[str, ...]


def _finite_quantile(scores: NDArray[Any], alpha: float) -> float:
    if scores.size == 0 or not np.isfinite(scores).all():
        raise ValueError("calibration scores must be non-empty and finite")
    rank = min(scores.size, ceil((scores.size + 1) * (1.0 - alpha)))
    return float(np.sort(scores)[rank - 1])


def split_conformal(
    calibration: Mapping[str, Sequence[float]] | Sequence[float] | NDArray[Any],
    evaluation: Mapping[str, Sequence[float]] | None = None,
    *,
    alpha: float = 0.1,
) -> ConformalResult | float:
    """Compute q-hat; mappings require disjoint calibration and held-out seasons.

    For compatibility, a plain residual sequence returns q-hat directly. A
    season mapping returns the evaluation coverage and records season ids.
    """
    if not 0 < alpha < 1 or not isfinite(alpha):
        raise ValueError("alpha must be finite and between zero and one")
    if not isinstance(calibration, Mapping):
        if evaluation is not None:
            raise TypeError("evaluation seasons require calibration season mapping")
        scores = np.abs(np.asarray(calibration, dtype=float).ravel())
        return _finite_quantile(scores, alpha)
    if evaluation is None:
        raise ValueError("held-out season residuals are required for season-blocked coverage")
    overlaps = set(calibration) & set(evaluation)
    if overlaps:
        raise ValueError(f"calibration/evaluation season overlap: {sorted(overlaps)}")
    calibration_scores = np.concatenate([np.abs(np.asarray(v, dtype=float).ravel()) for v in calibration.values()])
    evaluation_scores = np.concatenate([np.abs(np.asarray(v, dtype=float).ravel()) for v in evaluation.values()])
    q_hat = _finite_quantile(calibration_scores, alpha)
    coverage = float(np.mean(evaluation_scores <= q_hat)) if evaluation_scores.size else None
    return ConformalResult(
        q_hat=q_hat,
        alpha=alpha,
        coverage=coverage,
        n_calibration=int(calibration_scores.size),
        n_evaluation=int(evaluation_scores.size),
        calibration_seasons=tuple(sorted(calibration)),
        evaluation_seasons=tuple(sorted(evaluation)),
    )
