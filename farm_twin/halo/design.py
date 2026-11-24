"""farm_twin.halo.design

PURPOSE:
    Implements HALO-D: amortized sequential experimental design for farm measurements.
    Computes Expected Information Gain (EIG, Eq. E5.9), sample-based Nested Monte Carlo
    bounds (sNMC, Eq. E5.10), Expected Value of Sample Information (EVSI, Eq. E5.11),
    and greedy measurement selection (Algorithm 3) with identifiability alerts.

SPEC SECTIONS:
    - HALO Technical Model Specification: Section 5.5 (HALO-D, Eq. E5.9–E5.12), Appendix B (Algorithm 3).

UPSTREAM / DOWNSTREAM:
    - Upstream: farm_twin.halo.config (HaloConfig), farm_twin.halo.types (MeasurementCandidate, RankedMeasurement)
    - Downstream: farm_twin.voi.value_of_information, farm_twin.coach.service, farm_twin.agents

MILESTONE: M5 (Sequential Experimental Design)

WHAT TO CODE:
    1. compute_eig_bound(candidates: list[MeasurementCandidate], posterior: PosteriorResult, n_mc: int = 128) -> list[float]
       Estimates Expected Information Gain lower bound via amortized mutual information (Eq. E5.9).
    2. compute_evsi(candidates: list[MeasurementCandidate], posterior: PosteriorResult, emulator: Any, utility_fn: Any) -> list[float]
       Computes Expected Value of Sample Information via preposterior reweighting (Eq. E5.11).
    3. rank_measurements_greedy(candidates: list[MeasurementCandidate], posterior: PosteriorResult, emulator: Any, utility_fn: Any, max_recommendations: int = 3) -> list[RankedMeasurement]
       Executes greedy sequential design (Algorithm 3) balancing EIG/EVSI against cost, labour, and delay.
    4. detect_identifiability_alerts(posterior: PosteriorResult, prior_specs: list[Any], min_contraction_pct: float = 20.0) -> list[str]
       Detects unidentifiable parameters whose posterior variance contracted by less than 20%.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from farm_twin.halo.types import MeasurementCandidate, PosteriorResult, RankedMeasurement

if TYPE_CHECKING:
    pass


def compute_eig_bound(
    candidates: list[MeasurementCandidate],
    posterior: PosteriorResult,
    n_mc: int = 128,
) -> list[float]:
    """PURPOSE: Compute Expected Information Gain lower bound for candidate measurements.
    ARGS:
        candidates: list of feasible MeasurementCandidate actions.
        posterior: current parameter posterior distribution.
        n_mc: Monte Carlo draw count.
    RETURNS:
        list of estimated EIG values in nats.
    EQUATIONS:
        E5.9: EIG(xi) = I(theta; Y_xi) >= E_{theta, y} [ log q_phi(theta | y_xi) - log p(theta) ]
    STEPS:
        1 For each candidate measurement action xi:
        2 Sample synthetic future measurement observations y_xi from forward model under current posterior draws.
        3 Evaluate amortized flow posterior log density log q_phi(theta | y_xi).
        4 Compute mutual information lower bound E[log q - log p].
        5 Return list of EIG estimates.
    CONFIG:
        HaloConfig.n_posterior_draws=256
    SPEC:
        HALO Section 5.5, Eq. E5.9; Benchmark B6.
    TEST:
        tests/halo/test_benchmarks.py::test_eig_computation
        VARS:
            theta: parameter vector; y: observations; x: state features.
        READS:
            farm_twin.halo.types, farm_twin.halo.config
        NOTES:
            Stub implementation; requires neural model weights.
    """
    # TODO(you): sample future observations under posterior
    # TODO(you): evaluate amortized flow log-density
    # TODO(you): compute mutual information difference
    raise NotImplementedError("HALO:design.compute_eig_bound: see docstring")


def compute_evsi(
    candidates: list[MeasurementCandidate],
    posterior: PosteriorResult,
    emulator: Any,
    utility_fn: Any,
) -> list[float]:
    """PURPOSE: Estimate Expected Value of Sample Information (EVSI) for decisions.
    ARGS:
        candidates: candidate measurements.
        posterior: current posterior.
        emulator: FastTwin surrogate model.
        utility_fn: farmer economic / risk utility calculator.
    RETURNS:
        list of EVSI values in monetary units (INR).
    EQUATIONS:
        E5.11: EVSI(xi) = E_{y_xi} [ max_a E_{theta | y_xi} [ U(a, theta) ] ] - max_a E_theta [ U(a, theta) ]
    STEPS:
        1 Compute baseline expected utility of optimal action under current posterior.
        2 For each candidate, sample preposterior observations y_xi.
        3 Compute conditional posterior expected utility across candidate management decisions.
        4 Take expectation over preposterior draws and subtract baseline utility.
        5 Return EVSI list.
    SPEC:
        HALO Section 5.5, Eq. E5.11; Farm Brain Flagship 1.
    TEST:
        tests/halo/test_benchmarks.py::test_evsi_computation
        VARS:
            theta: parameter vector; y: observations; x: state features.
        CONFIG:
            HaloConfig
        READS:
            farm_twin.halo.types, farm_twin.halo.config
        NOTES:
            Stub implementation; requires neural model weights.
    """
    # TODO(you): compute baseline optimal decision utility
    # TODO(you): sample preposterior observations
    # TODO(you): reweight posterior draws and re-optimize decision
    # TODO(you): compute EVSI difference
    raise NotImplementedError("HALO:design.compute_evsi: see docstring")


def rank_measurements_greedy(
    candidates: list[MeasurementCandidate],
    posterior: PosteriorResult,
    emulator: Any,
    utility_fn: Any,
    max_recommendations: int = 3,
) -> list[RankedMeasurement]:
    """PURPOSE: Execute greedy sequential experimental design (Algorithm 3).
    ARGS:
        candidates: available measurement actions.
        posterior: current posterior state.
        emulator: FastTwin surrogate.
        utility_fn: utility function.
        max_recommendations: top-k actions to return.
    RETURNS:
        list of RankedMeasurement objects sorted by net value.
    EQUATIONS:
        Algorithm 3:
        NetValue(xi) = EVSI(xi) - Cost(xi) - lambda_labour * Labour(xi)
    STEPS:
        1 Call compute_eig_bound for all candidates.
        2 Call compute_evsi for all candidates.
        3 Detect unidentifiable parameters via detect_identifiability_alerts.
        4 Compute net value deducting direct cost and labour.
        5 Sort candidates by net value descending.
        6 Package top-k into RankedMeasurement models with plain-language reasons.
    SPEC:
        HALO Section 5.5, Appendix B (Algorithm 3); Benchmark B6.
    TEST:
        tests/halo/test_benchmarks.py::test_greedy_ranking_algorithm
        VARS:
            theta: parameter vector; y: observations; x: state features.
        CONFIG:
            HaloConfig
        READS:
            farm_twin.halo.types, farm_twin.halo.config
        NOTES:
            Stub implementation; requires neural model weights.
    """
    # TODO(you): step 1: compute EIG
    # TODO(you): step 2: compute EVSI
    # TODO(you): step 3: calculate net value
    # TODO(you): step 4: package top recommendations
    raise NotImplementedError("HALO:design.rank_measurements_greedy: see docstring")


def detect_identifiability_alerts(
    posterior: PosteriorResult,
    prior_specs: list[Any],
    min_contraction_pct: float = 20.0,
) -> list[str]:
    """PURPOSE: Detect unidentifiable physical parameters that fail to contract from prior.
    ARGS:
        posterior: PosteriorResult from inference.
        prior_specs: parameter prior specifications.
        min_contraction_pct: required percentage standard deviation contraction (default 20%).
    RETURNS:
        list of alert strings naming uncontracted parameters (e.g. ['Zmax', 'Ksat']).
    EQUATIONS:
        Contraction = (1 - sigma_post / sigma_prior) * 100%
        Alert if Contraction < 20.0%
    STEPS:
        1 For each parameter, compare posterior marginal std with prior std.
        2 Compute percentage contraction.
        3 If contraction < min_contraction_pct, generate alert stating data cannot identify parameter.
        4 Return list of alerts.
    SPEC:
        HALO Section 5.5; Master Ref Section 15.3.
    TEST:
        tests/halo/test_benchmarks.py::test_identifiability_alert_detection
        VARS:
            theta: parameter vector; y: observations; x: state features.
        CONFIG:
            HaloConfig
        READS:
            farm_twin.halo.types, farm_twin.halo.config
        NOTES:
            Stub implementation; requires neural model weights.
    """
    # TODO(you): evaluate standard deviation ratio sigma_post / sigma_prior
    # TODO(you): flag parameters with < 20% contraction
    raise NotImplementedError("HALO:design.detect_identifiability_alerts: see docstring")
