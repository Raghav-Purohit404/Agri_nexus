"""farm_twin.halo.interfaces

FULL PROTOCOLS AND SEAMS FOR HALO.
Defines the structural typing protocols connecting the HALO inference framework
with the broader Farm Digital Twin architecture.

PURPOSE:
    Provides explicit runtime contracts (typing.Protocol) so that the core twin
    and later waves can develop against standard interfaces, and HALO can drop in
    without refactoring existing services.

PROTOCOLS DEFINED:
    - SimulatorProtocol: Forward biophysical simulation (AquaCrop / DSSAT wrapper)
    - EmulatorProtocol: Surrogate model (FastTwin) with range checking
    - ObservationStoreProtocol: Zone-level spatio-temporal observation access
    - ParameterSetRegistryProtocol: Writing candidate parameter sets
    - PromotionGateProtocol: Automated promotion against baseline ladder
    - PlannerUtilityProtocol: Evaluates economic / risk utility under parameter draws
    - MeasurementRanker: Sequential experimental design ranking (HALO-D)
    - CalibrationBackend: Pluggable calibration inference backend

UPSTREAM / DOWNSTREAM:
    - Upstream: farm_twin.halo.types
    - Downstream: farm_twin.calibration.backends, emulator, state.engine, voi, mlops

MILESTONE: M0 (Foundation Seams)
"""

from __future__ import annotations

from typing import Any, Protocol, runtime_checkable
from farm_twin.halo.types import (
    MeasurementCandidate,
    ObservationSet,
    PosteriorResult,
    RankedMeasurement,
)


@runtime_checkable
class SimulatorProtocol(Protocol):
    """Protocol for biophysical crop-soil simulators."""

    def run(
        self,
        theta: dict[str, float],
        context: dict[str, Any],
        weather: Any,
    ) -> Any:
        """Runs a seasonal simulation and returns output trajectory / states.
        
        Args:
            theta: Parameter dictionary (e.g. WP, CCx, Zmax, Ksat).
            context: Farm/soil/management context dictionary.
            weather: Daily weather forcing time series.
            
        Returns:
            Biophysical state trajectory (daily canopy, transpiration, yield, etc.).
        """
        ...


@runtime_checkable
class EmulatorProtocol(Protocol):
    """Protocol for fast surrogate emulators (FastTwin)."""

    def predict(
        self,
        x: Any,
    ) -> tuple[Any, Any]:
        """Predicts mean and conformal prediction interval for input batch x.
        
        Args:
            x: Batch of feature vectors (parameters, context, weather summaries).
            
        Returns:
            Tuple of (mean_prediction, interval_bounds).
        """
        ...

    def in_range(self, x: Any) -> bool:
        """Outlier / extrapolation guard.
        
        Args:
            x: Input feature vector or batch.
            
        Returns:
            True if all inputs lie strictly within the training domain; False otherwise.
        """
        ...


@runtime_checkable
class ObservationStoreProtocol(Protocol):
    """Protocol for retrieving field observations by zone and season."""

    def get_zone_observations(
        self,
        zone_id: str,
        season: str,
    ) -> ObservationSet:
        """Retrieves all observation tokens for the specified zone and season.
        
        Args:
            zone_id: Management zone identifier.
            season: Season identifier (e.g. '2025-2026').
            
        Returns:
            ObservationSet populated with ObservationTuples with explicit provenance.
        """
        ...


@runtime_checkable
class ParameterSetRegistryProtocol(Protocol):
    """Protocol for persisting calibrated parameter sets."""

    def write_candidate(self, result: PosteriorResult) -> str:
        """Persists a new posterior result with status CANDIDATE.
        
        Args:
            result: Posterior parameter draws, log prob, and provenance hashes.
            
        Returns:
            Unique candidate parameter-set ID.
        """
        ...


@runtime_checkable
class PromotionGateProtocol(Protocol):
    """Protocol for evaluating candidate parameter sets against baseline models."""

    def evaluate(
        self,
        candidate_id: str,
        baseline_ladder: list[str],
    ) -> dict[str, Any]:
        """Evaluates candidate against generic, multiplier, and calibrated baselines.
        
        Args:
            candidate_id: Candidate parameter-set ID.
            baseline_ladder: Ordered list of baseline model IDs to beat.
            
        Returns:
            GateDecision dictionary with decision (PROMOTED/REJECTED), skill scores,
            and PIT calibration stats.
        """
        ...


@runtime_checkable
class PlannerUtilityProtocol(Protocol):
    """Protocol for evaluating farmer utility given an action and parameter draw."""

    def utility(
        self,
        action: dict[str, Any],
        theta: dict[str, float],
    ) -> float:
        """Computes risk-adjusted utility (NPV or CRRA certainty equivalent).
        
        Args:
            action: Farm management decision (crop, spacing, irrigation schedule).
            theta: Sampled parameter draw from posterior.
            
        Returns:
            Scalar utility value.
        """
        ...


@runtime_checkable
class MeasurementRanker(Protocol):
    """Protocol for ranking candidate farm measurements (HALO-D or Sobol fallback)."""

    def rank(
        self,
        candidates: list[MeasurementCandidate],
        posterior: PosteriorResult,
    ) -> list[RankedMeasurement]:
        """Ranks measurement candidates by Expected Information Gain / EVSI.
        
        Args:
            candidates: Feasible measurement actions.
            posterior: Current parameter posterior distribution.
            
        Returns:
            Ranked list of measurements with EIG, EVSI, and identifiability alerts.
        """
        ...


@runtime_checkable
class CalibrationBackend(Protocol):
    """Protocol for pluggable calibration inference backends."""

    def fit(
        self,
        obs_sets: list[ObservationSet],
        priors: dict[str, Any],
        hierarchy: dict[str, Any],
    ) -> PosteriorResult:
        """Fits posterior parameter distribution from observations.
        
        Args:
            obs_sets: List of historical observation sets.
            priors: Prior parameter specifications.
            hierarchy: Hierarchical grouping (regional, farm, plot, zone).
            
        Returns:
            PosteriorResult with candidate status.
        """
        ...
