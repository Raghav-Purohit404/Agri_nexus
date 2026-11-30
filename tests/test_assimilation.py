"""tests/test_assimilation.py

Tests for Wave 3 Data Assimilation (EnKF):
- Accepts external initial ensemble (HALO posterior hook)
- Multiplicative covariance inflation
- Gaspari-Cohn / distance localisation
- Posterior mean converges toward observation and spread shrinks
"""

from __future__ import annotations

import numpy as np
import pytest

from farm_twin.assimilation.enkf import EnsembleKalmanFilter, gaspari_cohn


def test_enkf_external_initial_ensemble_and_update() -> None:
    """EnKF accepts external initial ensemble, assimilates obs, and reduces RMSE/spread."""
    rng = np.random.default_rng(42)
    ext_ens = rng.normal(loc=10.0, scale=2.0, size=(50, 2))
    enkf = EnsembleKalmanFilter(
        state_dim=2,
        inflation=1.05,
        localisation_radius=2.0,
        initial_ensemble=ext_ens,
    )
    assert enkf.ensemble.shape == (50, 2)
    assert np.allclose(enkf.ensemble, ext_ens)

    # Observe state[0] = 12.0 with R = 0.25
    H = np.array([[1.0, 0.0]])
    y = np.array([12.0])
    R = np.array([[0.25]])
    prior_mean = float(np.mean(enkf.ensemble[:, 0]))
    prior_std = float(np.std(enkf.ensemble[:, 0]))

    res = enkf.assimilate(y=y, H=H, R=R, state_coords=np.array([0.0, 5.0]), obs_coords=np.array([0.0]), rng=rng)
    post_mean = float(np.mean(res.posterior[:, 0]))
    post_std = float(np.std(res.posterior[:, 0]))
    assert abs(post_mean - 12.0) < abs(prior_mean - 12.0)
    assert post_std < prior_std
    # State[1] at distance 5.0 > 2*radius=4.0 is localised to zero correlation
    assert np.mean(res.posterior[:, 1]) == pytest.approx(float(np.mean(ext_ens[:, 1])), abs=0.25)


def test_gaspari_cohn_and_inflation() -> None:
    """Gaspari-Cohn is 1.0 at r=0, 0.0 at r>=2c, and inflation scales anomalies."""
    assert gaspari_cohn(0.0, 1.0) == pytest.approx(1.0)
    assert gaspari_cohn(2.0, 1.0) == pytest.approx(0.0)
    assert 0.0 < gaspari_cohn(0.5, 1.0) < 1.0

    ens = np.array([[0.0], [2.0]])
    enkf = EnsembleKalmanFilter(state_dim=1, inflation=1.2, initial_ensemble=ens)
    inflated = enkf.inflate(ens)
    assert float(np.std(inflated)) == pytest.approx(1.2 * float(np.std(ens)))


def test_enkf_matches_closed_form_kalman_large_n() -> None:
    """Large-ensemble EnKF posterior mean & variance match closed-form scalar Kalman equations."""
    rng = np.random.default_rng(123)
    p0 = 4.0
    r_var = 1.0
    x0_ens = rng.normal(10.0, np.sqrt(p0), size=(2000, 1))
    enkf = EnsembleKalmanFilter(state_dim=1, initial_ensemble=x0_ens)
    res = enkf.assimilate(y=np.array([15.0]), H=np.array([[1.0]]), R=np.array([[r_var]]), rng=rng)
    k_exact = p0 / (p0 + r_var)
    mean_exact = 10.0 + k_exact * (15.0 - 10.0)
    var_exact = (1.0 - k_exact) * p0
    assert float(res.posterior_mean[0]) == pytest.approx(mean_exact, abs=0.15)
    assert float(np.var(res.posterior[:, 0])) == pytest.approx(var_exact, abs=0.15)


def test_enkf_scalar_analysis_matches_closed_form_update_exactly() -> None:
    """With a supplied ensemble and perturbations, the EnKF analysis is the Kalman update."""
    ensemble = np.array([[0.0], [2.0], [4.0], [6.0]])
    observation = np.array([5.0])
    observation_var = np.array([[0.5]])
    expected_rng = np.random.default_rng(712)
    perturbations = expected_rng.multivariate_normal(np.zeros(1), observation_var, size=len(ensemble))
    mean = ensemble.mean(axis=0)
    anomalies = ensemble - mean
    p = anomalies.T @ anomalies / (len(ensemble) - 1)
    gain = p @ np.linalg.inv(p + observation_var)
    expected = ensemble + (observation + perturbations - ensemble) @ gain.T
    result = EnsembleKalmanFilter(state_dim=1, initial_ensemble=ensemble).assimilate(
        y=observation, H=np.array([[1.0]]), R=observation_var, rng=np.random.default_rng(712)
    )
    np.testing.assert_allclose(result.kalman_gain, gain, rtol=0, atol=1e-14)
    np.testing.assert_allclose(result.posterior, expected, rtol=0, atol=1e-14)
