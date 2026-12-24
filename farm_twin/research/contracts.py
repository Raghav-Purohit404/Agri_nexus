"""Immutable, time-aware evidence contracts for research replay."""
from datetime import datetime
from enum import Enum
from hashlib import sha256
import json
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, model_validator

from farm_twin.core.provenance import ValueSource

MAX_RESEARCH_SEED = 2**31 - 100


def digest(value: Any) -> str:
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()


class EvidenceClass(str, Enum):
    OBSERVATION = "observation"
    FORECAST = "forecast"
    SIMULATION = "simulation"
    OUTCOME = "outcome"


class EventRevision(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid", allow_inf_nan=False)
    event_id: str = Field(min_length=1)
    revision_id: int = Field(ge=1)
    farm_id: str
    plot_id: str
    crop_cycle_id: str
    source_id: str
    variable: str
    value: float | None
    unit: str
    measurement_uncertainty: float | None = Field(default=None, ge=0)
    observation_time: datetime | None = None
    valid_from: datetime
    valid_to: datetime
    forecast_issue_time: datetime | None = None
    first_available_time: datetime
    ingestion_time: datetime
    revision_time: datetime
    model_version: str | None = None
    ensemble_member: str | None = None
    data_quality: str
    missingness_reason: str | None = None
    evidence_class: EvidenceClass
    provenance: ValueSource
    consent_scope: str

    @model_validator(mode="after")
    def validate_event(self) -> "EventRevision":
        times = (self.observation_time, self.valid_from, self.valid_to, self.forecast_issue_time,
                 self.first_available_time, self.ingestion_time, self.revision_time)
        if any(t is not None and t.utcoffset() is None for t in times):
            raise ValueError("all timestamps must include a timezone")
        if (self.valid_to < self.valid_from or self.ingestion_time < self.first_available_time
                or self.revision_time > self.ingestion_time):
            raise ValueError("invalid validity or ingestion interval")
        if self.evidence_class == EvidenceClass.FORECAST:
            if self.forecast_issue_time is None or self.forecast_issue_time > self.first_available_time:
                raise ValueError("forecast requires an issue time no later than availability")
        elif self.evidence_class == EvidenceClass.OBSERVATION:
            if self.observation_time is None or self.observation_time > self.first_available_time:
                raise ValueError("observation requires a completed observation time")
        if (self.value is None) != (self.provenance == ValueSource.MISSING):
            raise ValueError("missing provenance must match missing value")
        if self.value is None and not self.missingness_reason:
            raise ValueError("missing value requires a reason")
        if self.evidence_class == EvidenceClass.SIMULATION and self.provenance != ValueSource.MODEL_PREDICTED:
            raise ValueError("simulation requires model-predicted provenance")
        if self.evidence_class in {EvidenceClass.OBSERVATION, EvidenceClass.OUTCOME} and self.provenance not in {
                ValueSource.MEASURED, ValueSource.IMPORTED, ValueSource.MISSING}:
            raise ValueError("observed evidence cannot be an estimate or prediction")
        return self

    @property
    def integrity_digest(self) -> str:
        return digest(self.model_dump(mode="json"))
