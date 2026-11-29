"""Pre-registered field predictions and season-heldout pilot evaluation."""

from __future__ import annotations

import hashlib
import json
import math
from dataclasses import dataclass, field
from datetime import date
from typing import Mapping, Sequence


@dataclass(frozen=True)
class PreRegisteredPrediction:
    plot: str
    zone: str
    variable: str
    date: date
    predicted_mean: float
    predicted_interval: tuple[float, float]
    model_version: str
    parameter_set_id: str
    season_id: str | None = None
    _hash: str = field(init=False, repr=False)

    def __post_init__(self) -> None:
        lower, upper = self.predicted_interval
        if not all(math.isfinite(value) for value in (self.predicted_mean, lower, upper)) or lower > upper:
            raise ValueError("prediction and interval values must be finite and ordered")
        payload = {
            "plot": self.plot,
            "zone": self.zone,
            "variable": self.variable,
            "date": self.date.isoformat(),
            "predicted_mean": self.predicted_mean,
            "predicted_interval": self.predicted_interval,
            "model_version": self.model_version,
            "parameter_set_id": self.parameter_set_id,
            "season_id": self.season_id,
        }
        serialized = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
        object.__setattr__(self, "_hash", hashlib.sha256(serialized).hexdigest())

    @property
    def hash(self) -> str:
        return self._hash


def _rmse(predictions: Sequence[float], observations: Sequence[float]) -> float:
    if len(predictions) != len(observations) or not predictions:
        raise ValueError("prediction and observation lists must be non-empty and equal length")
    return math.sqrt(sum((float(p) - float(y)) ** 2 for p, y in zip(predictions, observations)) / len(predictions))


def fair_crps(ensemble: Sequence[float], observation: float) -> float:
    """Fair CRPS for a finite ensemble using the unbiased pairwise correction."""
    values = [float(value) for value in ensemble]
    if len(values) < 2 or not all(math.isfinite(value) for value in values) or not math.isfinite(observation):
        raise ValueError("fair CRPS requires at least two finite ensemble members and a finite observation")
    first = sum(abs(value - observation) for value in values) / len(values)
    pair_sum = sum(abs(values[i] - values[j]) for i in range(len(values)) for j in range(i + 1, len(values)))
    correction = pair_sum / (len(values) * (len(values) - 1))
    return first - correction


def skill_report(
    preds: Sequence[PreRegisteredPrediction],
    observations: Sequence[float],
    baselines: Mapping[str, Sequence[float]] | Sequence[float],
    *,
    ensemble_samples: Sequence[Sequence[float]] | None = None,
) -> dict[str, object]:
    """Compare model against each baseline and report bias, CRPS, coverage and PIT."""
    if len(preds) != len(observations) or not preds:
        raise ValueError("predictions and observations must be non-empty and have equal length")
    observed = [float(value) for value in observations]
    means = [prediction.predicted_mean for prediction in preds]
    model_rmse = _rmse(means, observed)
    baseline_map = dict(baselines) if isinstance(baselines, Mapping) else {"baseline": baselines}
    baseline_rmse = {name: _rmse(values, observed) for name, values in baseline_map.items()}
    if not baseline_rmse:
        raise ValueError("at least one baseline is required")
    skills = {
        name: (1.0 - model_rmse / value if value > 0 else (1.0 if model_rmse == 0 else float("-inf")))
        for name, value in baseline_rmse.items()
    }
    bias = sum(mean - value for mean, value in zip(means, observed)) / len(observed)
    covered = [
        prediction.predicted_interval[0] <= value <= prediction.predicted_interval[1]
        for prediction, value in zip(preds, observed)
    ]
    coverage90 = sum(covered) / len(covered)
    crps: float | None = None
    pit: list[float] | None = None
    if ensemble_samples is not None:
        if len(ensemble_samples) != len(observed):
            raise ValueError("ensemble_samples length must match observations")
        crps_values = [fair_crps(members, value) for members, value in zip(ensemble_samples, observed)]
        crps = sum(crps_values) / len(crps_values)
        pit = [
            (sum(member < value for member in members) + 0.5 * sum(member == value for member in members)) / len(members)
            for members, value in zip(ensemble_samples, observed)
        ]
    seasons = {prediction.season_id for prediction in preds if prediction.season_id is not None}
    if not seasons:
        seasons = {prediction.date.year for prediction in preds}
    return {
        "rmse_model": model_rmse,
        "rmse_baselines": baseline_rmse,
        "rmse_baseline": next(iter(baseline_rmse.values())),
        "skills": skills,
        "skill": next(iter(skills.values())),
        "bias": bias,
        "crps_fair": crps,
        "coverage90": coverage90,
        "pit": pit,
        "n_seasons": len(seasons),
    }


def evaluate_pilot(
    report: Mapping[str, object],
    *,
    phenology_error_days: float | None,
    canopy_rmse: float | None,
) -> dict[str, object]:
    """Apply the preregistered acceptance thresholds without setting validated."""
    reasons: list[str] = []
    skills = report.get("skills")
    if not isinstance(skills, Mapping) or not skills or any(float(value) <= 0 for value in skills.values()):
        reasons.append("positive skill required against every baseline")
    if int(report.get("n_seasons", 0)) < 2:
        reasons.append("at least two independent seasons are required")
    coverage = report.get("coverage90")
    if coverage is None or not 0.80 <= float(coverage) <= 0.97:
        reasons.append("90% interval coverage must be between 0.80 and 0.97")
    if phenology_error_days is None or phenology_error_days > 7:
        reasons.append("phenology error must be at most 7 days")
    if canopy_rmse is None or canopy_rmse > 0.10:
        reasons.append("canopy RMSE must be at most 0.10")
    return {"passed": not reasons, "reasons": reasons, "validated": False}


def mark_validated(report: Mapping[str, object], evidence_link: str | None) -> dict[str, object]:
    """Attach an evidence reference but leave scientific validation for human review."""
    if evidence_link is None or not evidence_link.strip():
        raise ValueError("a real evidence link is required")
    return {
        "status": "EVIDENCE_LINKED_PENDING_REVIEW" if report.get("passed") else "EVIDENCE_LINKED_GATE_FAILED",
        "evidence_link": evidence_link,
        "validated": False,
    }
