"""
FILE: farm_twin/assimilation/enkf.py
PURPOSE: Stochastic Ensemble Kalman Filter (EnKF) with multiplicative inflation,
Gaspari-Cohn distance localisation, and external initial ensemble support (HALO hook).
"""

from __future__ import annotations
from typing import Any
from numpy.typing import NDArray

from dataclasses import dataclass

import numpy as np


def gaspari_cohn(distance: float, cutoff_radius: float) -> float:
    """Gaspari-Cohn (1999) 5th-order compactly supported correlation function (0 for d >= 2*c)."""
    if cutoff_radius <= 0:
        return 1.0
    r = abs(distance) / cutoff_radius
    if r >= 2.0:
        return 0.0
    if r <= 1.0:
        return 1.0 - (r**2) * (5.0 / 3.0) + (r**3) * (5.0 / 8.0) + (r**4) * 0.5 - (r**5) * 0.25
    return (
        4.0
        - 5.0 * r
        + (5.0 / 3.0) * r**2
        + (5.0 / 8.0) * r**3
        - 0.5 * r**4
        + (1.0 / 12.0) * r**5
        - (2.0 / 3.0) / r
    )


@dataclass(frozen=True)
class AssimilationResult:
    prior_mean: NDArray[Any]
    posterior_mean: NDArray[Any]
    posterior: NDArray[Any]
    kalman_gain: NDArray[Any]


class EnsembleKalmanFilter:
    """EnKF supporting external initial ensembles, covariance inflation, and localisation."""

    def __init__(
        self,
        state_dim: int,
        *,
        ensemble_size: int = 50,
        inflation: float = 1.0,
        localisation_radius: float | None = None,
        initial_ensemble: NDArray[Any] | None = None,
    ) -> None:
        if initial_ensemble is not None:
            arr = np.asarray(initial_ensemble, dtype=float)
            if arr.ndim != 2 or arr.shape[1] != state_dim:
                raise ValueError(f"initial_ensemble must have shape (N, {state_dim})")
            self.ensemble = arr.copy()
        else:
            self.ensemble = np.zeros((ensemble_size, state_dim), dtype=float)
        self.state_dim = state_dim
        self.ensemble_size = self.ensemble.shape[0]
        self.inflation = float(inflation)
        self.localisation_radius = localisation_radius

    def inflate(self, ens: NDArray[Any]) -> NDArray[Any]:
        if self.inflation == 1.0:
            return ens
        mean = np.mean(ens, axis=0, keepdims=True)
        return np.asarray(mean + self.inflation * (ens - mean))

    def assimilate(
        self,
        y: NDArray[Any],
        H: NDArray[Any],
        R: NDArray[Any],
        *,
        state_coords: NDArray[Any] | None = None,
        obs_coords: NDArray[Any] | None = None,
        rng: np.random.Generator | None = None,
    ) -> AssimilationResult:
        """Perform stochastic EnKF analysis step on current ensemble."""
        rng = rng or np.random.default_rng(0)
        X = self.inflate(self.ensemble)
        N = X.shape[0]
        X_mean = np.mean(X, axis=0)
        A = X - X_mean  # (N, state_dim)

        HX = X @ H.T  # (N, obs_dim)
        HX_mean = np.mean(HX, axis=0)
        HA = HX - HX_mean

        P_xy = (A.T @ HA) / max(1, N - 1)
        P_yy = (HA.T @ HA) / max(1, N - 1) + R

        if self.localisation_radius is not None and state_coords is not None and obs_coords is not None:
            rho = np.zeros_like(P_xy)
            for i, sc in enumerate(state_coords):
                for j, oc in enumerate(obs_coords):
                    rho[i, j] = gaspari_cohn(float(np.linalg.norm(sc - oc)), self.localisation_radius)
            P_xy = P_xy * rho

        K = P_xy @ np.linalg.inv(P_yy)
        obs_pert = rng.multivariate_normal(np.zeros(len(y)), R, size=N)
        Y_pert = y[None, :] + obs_pert
        innovations = Y_pert - HX
        X_post = X + innovations @ K.T
        self.ensemble = X_post
        return AssimilationResult(
            prior_mean=X_mean,
            posterior_mean=np.mean(X_post, axis=0),
            posterior=X_post,
            kalman_gain=K,
        )
