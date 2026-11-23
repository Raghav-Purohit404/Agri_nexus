"""farm_twin.halo.types

FULL DATA TYPES FOR HALO.
Defines all Enums, dataclasses, and Pydantic models for observations, parameters,
posterior distributions, calibration metadata, and sequential experimental design.

PURPOSE:
    Provides canonical, immutable data structures for observation tokens, parameter
    priors/posteriors, and experimental design candidate rankings.

UPSTREAM / DOWNSTREAM:
    - Upstream: farm_twin.core.provenance
    - Downstream: farm_twin.halo.interfaces, tokenizer, encoder, infer, design, registry

MILESTONE: M0 (Foundation)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Literal
from pydantic import BaseModel, ConfigDict, Field


class Modality(str, Enum):
    """Observation modalities recognized by the HALO Set Encoder."""
    YIELD = "YIELD"
    CANOPY_PHOTO = "CANOPY_PHOTO"
    SAT_COVER = "SAT_COVER"
    SOIL_MOISTURE = "SOIL_MOISTURE"
    PHENOLOGY_DATE = "PHENOLOGY_DATE"
    STAND_COUNT = "STAND_COUNT"


@dataclass(frozen=True)
class ObservationTuple:
    """A single spatio-temporal farm observation token.
    
    Attributes:
        modality: Observation modality enum.
        t_days: Elapsed days since planting / season start (int or float).
        value: Observed scalar value (natural units: kg/ha, %, dS/m, days, etc.).
        sigma: Standard error or noise scale associated with the measurement.
        provenance: Provenance tag (MEASURED, IMPORTED, ESTIMATED, etc.).
        zone_id: Identifier of the management zone where observed.
    """
    modality: Modality
    t_days: float
    value: float
    sigma: float
    provenance: str = "MEASURED"
    zone_id: str = "default_zone"


@dataclass(frozen=True)
class ObservationSet:
    """A collection of observation tuples for a zone and season."""
    zone_id: str
    season: str
    observations: list[ObservationTuple] = field(default_factory=list)

    @property
    def count(self) -> int:
        return len(self.observations)

    def by_modality(self, modality: Modality) -> list[ObservationTuple]:
        return [o for o in self.observations if o.modality == modality]


@dataclass(frozen=True)
class ParameterSpec:
    """Specification of a physical parameter in the hierarchical prior.
    
    Attributes:
        name: Parameter name (e.g., 'WP', 'CCx', 'Zmax', 'Ksat').
        kind: 'crop', 'soil', 'weather_bias', or 'management'.
        bounds: Physical (lower, upper) bounding box.
        transform: Prior transform ('logit', 'log', 'identity').
    """
    name: str
    kind: Literal["crop", "soil", "weather_bias", "management"]
    bounds: tuple[float, float]
    transform: Literal["logit", "log", "identity"] = "identity"


@dataclass(frozen=True)
class CalibrationMeta:
    """Provenance and audit hashes for a calibration run."""
    data_hash: str
    simulator_hash: str
    prior_hash: str
    obs_process_hash: str
    code_commit: str


class PosteriorResult(BaseModel):
    """Posterior parameter distribution result from HALO inference.
    
    Attributes:
        draws: M draws of d parameters (M, d). Represented as nested list or np.ndarray.
        log_prob: Estimated log probability of the candidate parameters.
        marginal_summaries: Dictionary of parameter names to (mean, std, q05, q95).
        hyper_posterior: Estimated hyper-parameters (eta) for farm/regional levels.
        typicality: Typicality score or pass/fail flag (99th percentile gate).
        calibration_meta: Hashes of data, simulator, prior, and code.
        status: Promotion lifecycle status (defaults to 'CANDIDATE').
    """
    model_config = ConfigDict(arbitrary_types_allowed=True)

    draws: list[list[float]] | Any
    log_prob: float | None = None
    marginal_summaries: dict[str, dict[str, float]] = Field(default_factory=dict)
    hyper_posterior: dict[str, Any] = Field(default_factory=dict)
    typicality: float = 1.0
    calibration_meta: CalibrationMeta
    status: Literal["CANDIDATE", "VALIDATED", "REJECTED"] = "CANDIDATE"


@dataclass(frozen=True)
class MeasurementCandidate:
    """A candidate measurement option evaluated by HALO-D sequential experimental design.
    
    Attributes:
        type: Modality or measurement type.
        zone: Target zone ID.
        time: Target planned time (days from planting).
        cost: Monetary cost (INR).
        labour: Required labour (person-hours).
        delay: Information delay until data is available (days).
        noise_model: Noise distribution description or expected sigma.
    """
    type: Modality
    zone: str
    time: float
    cost: float
    labour: float
    delay: float
    noise_model: str = "gaussian"


@dataclass(frozen=True)
class RankedMeasurement:
    """Ranked measurement candidate produced by HALO-D."""
    candidate: MeasurementCandidate
    eig: float
    evsi: float
    net_value: float
    reason: str
    not_identified_flags: list[str] = field(default_factory=list)
