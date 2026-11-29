"""Recommendation-to-outcome chain and model-only calibration feedback."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


def attribute_error(
    *,
    observed: float,
    predicted: float,
    weather_error: float,
    management_error: float,
) -> dict[str, float]:
    """Decompose total error; the model receives the residual component only."""
    total = observed - predicted
    model_error = total - weather_error - management_error
    return {"weather": weather_error, "management": management_error, "model": model_error}


@dataclass(frozen=True)
class LearningLedgerEntry:
    recommendation_id: str
    prediction_id: str
    intervention_id: str
    outcome_id: str
    z: float
    pit: float
    in90: bool
    model_error: float


class LearningLedger:
    """Append-only learning ledger; production sessions persist only model error to calibration."""

    def __init__(self, session: object | None = None) -> None:
        self._database = None
        if session is not None:
            from farm_twin.db.mlops_repositories import PostgresLearningLedger

            self._database = PostgresLearningLedger(session)  # type: ignore[arg-type]
        self.entries: list[LearningLedgerEntry] = []

    def record(
        self,
        *,
        recommendation_id: str,
        prediction_id: str,
        intervention_id: str,
        outcome_id: str,
        observed: float,
        mean: float,
        sd: float,
        pit: float,
        lower90: float,
        upper90: float,
        attribution: dict[str, float],
    ) -> LearningLedgerEntry:
        if self._database is not None:
            return self._database.record(
                recommendation_id=recommendation_id, prediction_id=prediction_id,
                intervention_id=intervention_id, outcome_id=outcome_id, observed=observed,
                mean=mean, sd=sd, pit=pit, lower90=lower90, upper90=upper90,
                attribution=attribution,
            )
        if sd <= 0 or not 0 <= pit <= 1 or lower90 > upper90:
            raise ValueError("invalid predictive distribution or interval")
        if set(attribution) != {"weather", "management", "model"}:
            raise ValueError("error attribution must contain weather, management, and model")
        total_error = observed - mean
        if abs(sum(attribution.values()) - total_error) > max(1e-9, abs(total_error) * 1e-9):
            raise ValueError("error attribution does not sum to observed minus predicted")
        row = LearningLedgerEntry(
            recommendation_id=recommendation_id,
            prediction_id=prediction_id,
            intervention_id=intervention_id,
            outcome_id=outcome_id,
            z=(observed - mean) / sd,
            pit=pit,
            in90=lower90 <= observed <= upper90,
            model_error=attribution["model"],
        )
        self.entries.append(row)
        return row

    @property
    def calibration_residuals(self) -> list[float]:
        if self._database is not None:
            return self._database.calibration_residuals
        return [entry.model_error for entry in self.entries]


def hindcast(predictor: Any, *, actual_weather: Any, actual_management: Any, **context: Any) -> Any:
    """Run a caller-supplied tested predictor using observed weather and management."""
    return predictor(actual_weather=actual_weather, actual_management=actual_management, **context)
