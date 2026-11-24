"""farm_twin.halo.poc_baseline

PURPOSE:
    Reproduction script for Milestone M1 PoC:
    Histogram-GBM baseline with quantile heads (q05, q50, q95),
    Conformalized Quantile Regression (CQR) on seasons 1992–1994,
    training on seasons <= 1994, testing on seasons 1995–2000.
    Evaluates the 10 observation sets of HALO Section 6.2 and Eq. F1.

SPEC SECTIONS:
    - HALO Technical Model Specification: Section 6 (Proof of concept), Appendix F (Eq. F1).

UPSTREAM / DOWNSTREAM:
    - Upstream: farm_twin.halo.types, farm_twin.halo.obs_process
    - Downstream: farm_twin.halo.diagnostics, experiments/reproduce_halo_poc_inputs.py

MILESTONE: M1 (Proof of Concept Baseline)

WHAT TO CODE:
    1. run_poc_baseline(data_path: str) -> dict[str, Any]
       Trains histogram-GBM on wheat seasons <= 1994 and predicts quantiles on seasons 1995-2000.
    2. evaluate_observation_sets(predictions: dict[str, Any], ground_truth: Any) -> dict[str, float]
       Computes information metric Info = sum_{j} -0.5 * ln(1 - R_j^2) across the 10 observation subsets.
    3. calibrate_cqr_poc(residuals: NDArray[Any], calib_mask: NDArray[Any], alpha: float = 0.10) -> float
       Applies CQR conformal calibration on held-out seasons 1992-1994.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any
from numpy.typing import NDArray

if TYPE_CHECKING:
    pass


def run_poc_baseline(
    data_path: str,
) -> dict[str, Any]:
    """PURPOSE: Train histogram-GBM with quantile heads on synthetic wheat seasons <= 1994.
    ARGS:
        data_path: path to pre-generated synthetic Tunis wheat dataset.
    RETURNS:
        dictionary containing test predictions (q05, q50, q95) for seasons 1995-2000.
    EQUATIONS:
        Quantile pinball loss: L_q(y, y_hat) = max(q(y - y_hat), (q - 1)(y - y_hat))
    STEPS:
        1 Load synthetic observations and true parameters.
        2 Split data: train on seasons <= 1994, hold out 1992-1994 for CQR, test on 1995-2000.
        3 Train three LightGBM models per parameter (alpha=0.05, 0.50, 0.95).
        4 Predict intervals on test set.
        5 Return predictions dictionary.
    SPEC:
        HALO Section 6.1, 6.2; Milestone M1.
    TEST:
        tests/halo/test_benchmarks.py::test_poc_baseline_run
        VARS:
            theta: parameter vector; y: observations; x: state features.
        CONFIG:
            HaloConfig
        READS:
            farm_twin.halo.types, farm_twin.halo.config
        NOTES:
            Stub implementation; requires neural model weights.
    """
    # TODO(you): load data
    # TODO(you): split chronologically
    # TODO(you): train quantile LightGBM models
    # TODO(you): predict on test seasons
    raise NotImplementedError("HALO:poc_baseline.run_poc_baseline: see docstring")


def evaluate_observation_sets(
    predictions: dict[str, Any],
    ground_truth: Any,
) -> dict[str, float]:
    """PURPOSE: Compute information metric across the 10 observation sets of HALO 6.2.
    ARGS:
        predictions: predictions per observation subset.
        ground_truth: ground truth parameters.
    RETURNS:
        dict of subset_name -> information metric in nats.
    EQUATIONS:
        Eq. F1: Info = sum_{j=1}^d -0.5 * ln(1 - R_j^2)
    STEPS:
        1 For each observation subset (e.g. 'End-of-season yield only', '3 satellite visits', etc.):
        2 Compute coefficient of determination R_j^2 per parameter.
        3 Compute Info metric summing -0.5 * ln(1 - R^2).
        4 Return dictionary.
    SPEC:
        HALO Section 6.2, Appendix F.
    TEST:
        tests/halo/test_benchmarks.py::test_information_metric
        VARS:
            theta: parameter vector; y: observations; x: state features.
        CONFIG:
            HaloConfig
        READS:
            farm_twin.halo.types, farm_twin.halo.config
        NOTES:
            Stub implementation; requires neural model weights.
    """
    # TODO(you): compute R^2 per parameter
    # TODO(you): sum -0.5 * ln(1 - R^2)
    raise NotImplementedError("HALO:poc_baseline.evaluate_observation_sets: see docstring")


def calibrate_cqr_poc(
    residuals: NDArray[Any],
    calib_mask: NDArray[Any],
    alpha: float = 0.10,
) -> float:
    """PURPOSE: Compute conformal quantile expansion factor on seasons 1992-1994.
    ARGS:
        residuals: non-conformity errors on calibration seasons.
        calib_mask: boolean mask selecting calibration rows.
        alpha: significance level (0.10 for 90% coverage).
    RETURNS:
        q_hat: scalar adjustment factor.
    SPEC:
        HALO Section 6.2; Appendix F.
        VARS:
            theta: parameter vector; y: observations; x: state features.
        EQUATIONS:
            NEEDS_SPEC_LOOKUP: calibrate_cqr_poc formulation.
        STEPS:
            1 Validate inputs.
            2 Execute forward transformation.
            3 Return result.
        CONFIG:
            HaloConfig
        READS:
            farm_twin.halo.types, farm_twin.halo.config
        NOTES:
            Stub implementation; requires neural model weights.
        TEST:
            tests/halo/test_benchmarks.py
    """
    # TODO(you): compute (1 - alpha) quantile of calibration non-conformity scores
    raise NotImplementedError("HALO:poc_baseline.calibrate_cqr_poc: see docstring")
