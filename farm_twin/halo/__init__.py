"""farm_twin.halo

HALO: Hierarchical Amortized Local Optimization package.
Provides simulation-based Bayesian inference and sequential experimental design
for hyper-local farm parameter calibration.

Empty skeleton implementation — interfaces, config, and stub contracts.
"""

from __future__ import annotations

import importlib.util

from farm_twin.halo.config import HaloConfig
from farm_twin.halo.interfaces import (
    CalibrationBackend,
    EmulatorProtocol,
    MeasurementRanker,
    ObservationStoreProtocol,
    ParameterSetRegistryProtocol,
    PlannerUtilityProtocol,
    PromotionGateProtocol,
    SimulatorProtocol,
)
from farm_twin.halo.types import (
    CalibrationMeta,
    MeasurementCandidate,
    Modality,
    ObservationSet,
    ObservationTuple,
    ParameterSpec,
    PosteriorResult,
    RankedMeasurement,
)

__version__ = "0.1.0"

# Detect whether the optional 'halo' dependencies (torch, sbi, etc.) are installed.
HALO_AVAILABLE: bool = importlib.util.find_spec("torch") is not None

__all__ = [
    "HALO_AVAILABLE",
    "CalibrationBackend",
    "CalibrationMeta",
    "EmulatorProtocol",
    "HaloConfig",
    "MeasurementCandidate",
    "MeasurementRanker",
    "Modality",
    "ObservationSet",
    "ObservationStoreProtocol",
    "ObservationTuple",
    "ParameterSetRegistryProtocol",
    "ParameterSpec",
    "PlannerUtilityProtocol",
    "PosteriorResult",
    "PromotionGateProtocol",
    "RankedMeasurement",
    "SimulatorProtocol",
    "__version__",
]
