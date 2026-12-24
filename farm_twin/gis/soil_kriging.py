"""
FILE: farm_twin/gis/soil_kriging.py
PURPOSE: Spatial soil property Gaussian Process (Ordinary Kriging equivalent) with
RBF covariance and Leave-One-Out Cross Validation (LOO CV).
"""

from __future__ import annotations
from typing import Any
from numpy.typing import NDArray

import numpy as np


class SoilKrigingGP:
    """Isotropic RBF Gaussian Process for spatial soil property mapping."""

    def __init__(self, *, length_scale: float = 50.0, signal_std: float = 1.0, noise_std: float = 0.05) -> None:
        if length_scale <= 0 or signal_std <= 0 or noise_std <= 0:
            raise ValueError("length_scale, signal_std, and noise_std must be positive")
        self.length_scale = float(length_scale)
        self.signal_std = float(signal_std)
        self.noise_std = float(noise_std)
        self._coords: NDArray[Any] | None = None
        self._y: NDArray[Any] | None = None
        self._mean: float = 0.0
        self._K_inv: NDArray[Any] | None = None
        self._alpha: NDArray[Any] | None = None

    def _kernel(self, x1: NDArray[Any], x2: NDArray[Any]) -> NDArray[Any]:
        diff = x1[:, None, :] - x2[None, :, :]
        sqdist = np.sum(diff**2, axis=-1)
        return np.asarray((self.signal_std**2) * np.exp(-0.5 * sqdist / (self.length_scale**2)))

    def fit(self, coords: NDArray[Any], values: NDArray[Any]) -> "SoilKrigingGP":
        X = np.asarray(coords, dtype=float)
        y = np.asarray(values, dtype=float)
        if X.ndim != 2 or len(X) != len(y) or len(X) < 2:
            raise ValueError("coords must be (N, D) and values (N,) with N >= 2")
        self._coords = X
        self._y = y
        self._mean = float(np.mean(y))
        K = self._kernel(X, X) + (self.noise_std**2) * np.eye(len(X))
        self._K_inv = np.linalg.inv(K)
        self._alpha = self._K_inv @ (y - self._mean)
        return self

    def predict(self, coords: NDArray[Any]) -> tuple[NDArray[Any], NDArray[Any]]:
        if self._coords is None or self._K_inv is None or self._alpha is None:
            raise RuntimeError("SoilKrigingGP must be fitted before predict()")
        X_new = np.asarray(coords, dtype=float)
        K_s = self._kernel(X_new, self._coords)
        mean = self._mean + K_s @ self._alpha
        K_ss = np.diag(self._kernel(X_new, X_new))
        var = np.maximum(1e-9, K_ss - np.sum((K_s @ self._K_inv) * K_s, axis=1))
        return mean, np.sqrt(var)

    def leave_one_out_cv(self) -> dict[str, float]:
        """Exact leave-one-out refits, including re-estimation of the constant mean."""
        if self._coords is None or self._y is None or self._K_inv is None or self._alpha is None:
            raise RuntimeError("SoilKrigingGP must be fitted before leave_one_out_cv()")
        errors: list[float] = []
        standardized: list[bool] = []
        for held_out in range(len(self._y)):
            keep = np.arange(len(self._y)) != held_out
            fold = SoilKrigingGP(
                length_scale=self.length_scale,
                signal_std=self.signal_std,
                noise_std=self.noise_std,
            ).fit(self._coords[keep], self._y[keep])
            mean, sd = fold.predict(self._coords[[held_out]])
            error = float(self._y[held_out] - mean[0])
            errors.append(error)
            standardized.append(abs(error) <= 1.645 * float(sd[0]))
        loo_err = np.asarray(errors)
        rmse = float(np.sqrt(np.mean(loo_err**2)))
        mae = float(np.mean(np.abs(loo_err)))
        cov90 = float(np.mean(standardized))
        return {"rmse": rmse, "mae": mae, "coverage90": cov90}
