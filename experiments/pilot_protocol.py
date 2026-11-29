"""experiments/pilot_protocol.py

Minimal pilot protocol implementation for W6-C MVP.

The module defines a frozen ``PreRegisteredPrediction`` data class that locks a
SHA‑256 hash at creation time. Any attempt to modify the instance raises a
``FrozenInstanceError`` (provided by ``dataclasses``). The ``skill_report``
function computes a simple skill metric (SS) against a baseline using RMSE.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from datetime import date
from typing import List, Tuple


@dataclass(frozen=True)
class PreRegisteredPrediction:
    plot: str
    zone: str
    variable: str
    date: date
    predicted_mean: float
    predicted_interval: Tuple[float, float]
    model_version: str
    parameter_set_id: str
    _hash: str = field(init=False, repr=False)

    def __post_init__(self) -> None:
        # Compute deterministic hash of the immutable fields.
        payload = {
            "plot": self.plot,
            "zone": self.zone,
            "variable": self.variable,
            "date": self.date.isoformat(),
            "predicted_mean": self.predicted_mean,
            "predicted_interval": self.predicted_interval,
            "model_version": self.model_version,
            "parameter_set_id": self.parameter_set_id,
        }
        serialized = json.dumps(payload, sort_keys=True).encode()
        object.__setattr__(self, "_hash", hashlib.sha256(serialized).hexdigest())

    @property
    def hash(self) -> str:
        return self._hash

def _rmse(preds: List[float], obs: List[float]) -> float:
    if len(preds) != len(obs) or not preds:
        raise ValueError("Prediction and observation lists must be non‑empty and of equal length")
    diffs = [(p - o) ** 2 for p, o in zip(preds, obs)]
    return (sum(diffs) / len(diffs)) ** 0.5


def skill_report(
    preds: List[PreRegisteredPrediction],
    observations: List[float],
    baseline_preds: List[float],
) -> dict:
    """Calculate a simple skill score against a baseline.

    *preds* – list of ``PreRegisteredPrediction`` objects.
    *observations* – list of observed values (same order as ``preds``).
    *baseline_preds* – list of baseline forecast values.

    Returns a dictionary with ``skill`` (1 - RMSE_model/RMSE_baseline) and the
    ``rmse_model`` and ``rmse_baseline`` values.
    """
    model_means = [p.predicted_mean for p in preds]
    rmse_model = _rmse(model_means, observations)
    rmse_base = _rmse(baseline_preds, observations)
    skill = 1 - (rmse_model / rmse_base) if rmse_base != 0 else 0.0
    return {"skill": skill, "rmse_model": rmse_model, "rmse_baseline": rmse_base}
