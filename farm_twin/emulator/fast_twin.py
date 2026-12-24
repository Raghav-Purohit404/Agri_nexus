"""
FILE: farm_twin/emulator/fast_twin.py
PURPOSE: FastTwin surrogate emulator using LHS, GBDT (pure-numpy), season-blocked
split-conformal intervals, strict input-range guard (in_range) with fallback, and version hashing.
"""

from __future__ import annotations
from numpy.typing import NDArray

import hashlib
from typing import Any, Callable, Sequence

import numpy as np


def latin_hypercube_sample(n_samples: int, bounds: Sequence[tuple[float, float]], seed: int = 0) -> NDArray[Any]:
    """Stratified Latin Hypercube Sampling within [(lo, hi), ...] bounds."""
    if n_samples <= 0 or not bounds:
        raise ValueError("n_samples > 0 and non-empty bounds required")
    rng = np.random.default_rng(seed)
    dim = len(bounds)
    out = np.empty((n_samples, dim), dtype=float)
    for j, (lo, hi) in enumerate(bounds):
        perm = rng.permutation(n_samples)
        u = (perm + rng.uniform(0.0, 1.0, size=n_samples)) / n_samples
        out[:, j] = lo + u * (hi - lo)
    return out


class _NumpyGBDT:
    """Lightweight pure-numpy Gradient Boosted Decision Stump Regressor."""

    def __init__(self, n_estimators: int = 120, learning_rate: float = 0.1) -> None:
        self.n_estimators = n_estimators
        self.learning_rate = learning_rate
        self.init_val: float = 0.0
        self.stumps: list[tuple[int, float, float, float]] = []

    def fit(self, X: NDArray[Any], y: NDArray[Any]) -> "_NumpyGBDT":
        self.init_val = float(np.mean(y))
        pred = np.full(len(y), self.init_val, dtype=float)
        self.stumps = []
        n_features = X.shape[1]
        for _ in range(self.n_estimators):
            resid = y - pred
            best_loss = float("inf")
            best_stump = (0, 0.0, 0.0, 0.0)
            for j in range(n_features):
                qs = np.quantile(X[:, j], np.linspace(0.1, 0.9, 9))
                for thr in qs:
                    left = X[:, j] <= thr
                    if not left.any() or left.all():
                        continue
                    v_l = float(np.mean(resid[left]))
                    v_r = float(np.mean(resid[~left]))
                    loss = float(np.sum((resid[left] - v_l) ** 2) + np.sum((resid[~left] - v_r) ** 2))
                    if loss < best_loss:
                        best_loss = loss
                        best_stump = (j, float(thr), v_l, v_r)
            j, thr, v_l, v_r = best_stump
            self.stumps.append(best_stump)
            pred += self.learning_rate * np.where(X[:, j] <= thr, v_l, v_r)
        return self

    def predict(self, X: NDArray[Any]) -> NDArray[Any]:
        out = np.full(len(X), self.init_val, dtype=float)
        for j, thr, v_l, v_r in self.stumps:
            out += self.learning_rate * np.where(X[:, j] <= thr, v_l, v_r)
        return out


class FastTwinEmulator:
    """GBDT surrogate with season-blocked split-conformal intervals and in_range() guard."""

    def __init__(self, *, alpha: float = 0.10, n_estimators: int = 120, learning_rate: float = 0.1, seed: int = 0) -> None:
        if not 0 < alpha < 1:
            raise ValueError("alpha must be in (0, 1)")
        self.alpha = float(alpha)
        self.seed = seed
        self._model = _NumpyGBDT(n_estimators=n_estimators, learning_rate=learning_rate)
        self._q_hat: float = 0.0
        self._bounds_lo: NDArray[Any] | None = None
        self._bounds_hi: NDArray[Any] | None = None
        self.version_hash: str = ""

    def fit_season_blocked(
        self,
        X: NDArray[Any],
        y: NDArray[Any],
        seasons: NDArray[Any],
        calib_seasons: set[Any],
    ) -> "FastTwinEmulator":
        """Fit GBDT on training seasons and calibrate split-conformal quantile on held-out seasons."""
        X_arr = np.asarray(X, dtype=float)
        y_arr = np.asarray(y, dtype=float)
        s_arr = np.asarray(seasons)
        if (X_arr.ndim != 2 or not X_arr.shape[0] or not X_arr.shape[1]
                or y_arr.shape != (len(X_arr),) or s_arr.shape != (len(X_arr),)
                or not np.isfinite(X_arr).all() or not np.isfinite(y_arr).all()):
            raise ValueError("finite aligned feature, target and season arrays required")
        cal_mask = np.isin(s_arr, list(calib_seasons))
        train_mask = ~cal_mask
        if not train_mask.any() or not cal_mask.any():
            raise ValueError("both training and calibration seasons must be non-empty")

        X_tr, y_tr = X_arr[train_mask], y_arr[train_mask]
        X_cal, y_cal = X_arr[cal_mask], y_arr[cal_mask]

        self._model.fit(X_tr, y_tr)
        self._bounds_lo = np.min(X_tr, axis=0)
        self._bounds_hi = np.max(X_tr, axis=0)

        cal_res = np.abs(y_cal - self._model.predict(X_cal))
        n_cal = len(cal_res)
        q_level = min(1.0, (1.0 - self.alpha) * (1.0 + 1.0 / n_cal))
        self._q_hat = float(np.quantile(cal_res, q_level))

        h = hashlib.sha256()
        h.update(np.ascontiguousarray(X_tr).tobytes())
        h.update(np.ascontiguousarray(y_tr).tobytes())
        h.update(np.ascontiguousarray(cal_res).tobytes())
        h.update(repr((self.seed, self._model.n_estimators, self._model.learning_rate,
                       self._model.init_val, self._model.stumps)).encode())
        h.update(self._bounds_lo.tobytes())
        h.update(self._bounds_hi.tobytes())
        h.update(f"{self.alpha}:{self._q_hat:.8f}:{X_tr.shape}".encode())
        self.version_hash = h.hexdigest()[:16]
        return self

    def in_range(self, x: Any) -> bool:
        """Return True iff every sample in batch x lies within training feature bounds."""
        if self._bounds_lo is None or self._bounds_hi is None:
            return False
        arr = np.atleast_2d(np.asarray(x, dtype=float))
        if arr.ndim != 2 or arr.shape[1] != len(self._bounds_lo) or not np.isfinite(arr).all():
            return False
        return bool(np.all((arr >= self._bounds_lo) & (arr <= self._bounds_hi)))

    def predict(self, x: Any) -> tuple[NDArray[Any], tuple[NDArray[Any], NDArray[Any]]]:
        """Predict batch mean and conformal (lo, hi) bounds."""
        if self._bounds_lo is None:
            raise RuntimeError("FastTwinEmulator must be fitted before predict()")
        arr = np.atleast_2d(np.asarray(x, dtype=float))
        if not self.in_range(arr):
            raise ValueError("input outside FastTwin training range; use the full simulator")
        mean = self._model.predict(arr)
        return mean, (mean - self._q_hat, mean + self._q_hat)

    def predict_with_fallback(
        self,
        x: Any,
        full_simulator: Callable[[NDArray[Any]], NDArray[Any]],
    ) -> tuple[NDArray[Any], tuple[NDArray[Any], NDArray[Any]] | None, bool]:
        """Use emulator when in_range(x) is True; otherwise fall back to full_simulator."""
        arr = np.atleast_2d(np.asarray(x, dtype=float))
        if self.in_range(arr):
            mean, bounds = self.predict(arr)
            return mean, bounds, False
        return np.asarray(full_simulator(arr), dtype=float), None, True
