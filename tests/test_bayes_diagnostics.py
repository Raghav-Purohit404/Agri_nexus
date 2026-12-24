"""Numerical guards for posterior weighting and chain diagnostics."""
import numpy as np
import pytest

from farm_twin.calibration.bayes import importance_posterior, split_rhat
from farm_twin.calibration.hierarchy import ParameterEstimate, resolve_effective, shrinkage_mean


def test_importance_weights_allow_zero_likelihood_but_reject_invalid_values():
    draws = np.array([[0.], [1.], [2.]])
    result = importance_posterior(draws, lambda row: -np.inf if row[0] == 0 else -row[0])
    assert result.weights[0] == 0
    assert np.isclose(result.weights.sum(), 1)
    for invalid in (np.nan, np.inf):
        with pytest.raises(ValueError, match="likelihood"):
            importance_posterior(draws, lambda row: invalid if row[0] == 0 else -row[0])


def test_rhat_rejects_nonfinite_or_constant_chains():
    with pytest.raises(ValueError, match="finite"):
        split_rhat(np.full((2, 4, 1), np.nan))
    with pytest.raises(ValueError, match="variance"):
        split_rhat(np.ones((2, 4, 1)))
    separated = np.array([[[0.], [0.], [0.], [0.]], [[1.], [1.], [1.], [1.]]])
    assert np.isinf(split_rhat(separated)[0])


def test_hierarchical_shrinkage_and_unidentified_fallback():
    assert shrinkage_mean(10., 1., [], 2.) == 10.
    assert shrinkage_mean(10., 0., [20.], 2.) == 10.
    assert shrinkage_mean(10., 1., [14., 14.], 2.) == pytest.approx(10 + 4/3)
    parent = ParameterEstimate(10., 1., "FARM")
    child = ParameterEstimate(20., 1., "PLOT", identified=False)
    assert resolve_effective({"FARM": {"wp": parent}, "PLOT": {"wp": child}}, "wp") == parent
    with pytest.raises(KeyError):
        resolve_effective({}, "wp")
    for invalid in (float("nan"), float("inf")):
        with pytest.raises(ValueError):
            shrinkage_mean(10., 1., [invalid], 2.)
