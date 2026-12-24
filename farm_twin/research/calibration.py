"""Held-out probability calibration and paired weather-stage simulation."""
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray
from scipy.special import expit, logit
from scipy.optimize import isotonic_regression, minimize

from farm_twin.research.heat import heat_exposure
from farm_twin.research.stage_fit import StageFit


@dataclass(frozen=True)
class ProbabilityCalibration:
    method: str
    x: tuple[float, ...]
    y: tuple[float, ...]

    def predict(self, probabilities: list[float]) -> list[float]:
        p = np.asarray(probabilities, dtype=float)
        if not np.isfinite(p).all() or np.any((p < 0) | (p > 1)):
            raise ValueError("invalid probabilities")
        if self.method == "logistic":
            return list(map(float, expit(self.x[0]+self.x[1]*logit(np.clip(p, 1e-6, 1-1e-6)))))
        if self.method == "isotonic":
            return list(map(float, np.interp(p, self.x, self.y)))
        raise ValueError("invalid calibration model")


def fit_calibration(p: list[float], y: list[int], *, method: str) -> ProbabilityCalibration:
    a, b = np.asarray(p, dtype=float), np.asarray(y)
    if (a.ndim != 1 or a.shape != b.shape or not len(a) or not np.isfinite(a).all()
            or np.any((a < 0) | (a > 1)) or set(b) != {0, 1}):
        raise ValueError("paired probabilities and both outcome classes required")
    if method == "logistic":
        x = logit(np.clip(a, 1e-6, 1-1e-6))
        def objective(beta: NDArray[np.float64]) -> float:
            z = beta[0]+beta[1]*x
            return float(np.sum(np.logaddexp(0, z)-b*z)+.01*np.sum(beta**2))
        fit = minimize(objective, np.array([0., 1.]), method="BFGS")
        if not fit.success and np.linalg.norm(fit.jac) > 1e-4:
            raise RuntimeError("logistic calibration failed")
        return ProbabilityCalibration(method, tuple(map(float, fit.x)), ())
    elif method == "isotonic":
        unique, inverse, counts = np.unique(a, return_inverse=True, return_counts=True)
        means = np.bincount(inverse, weights=b)/counts
        fitted = isotonic_regression(means, weights=counts).x
        return ProbabilityCalibration(method, tuple(map(float, unique)), tuple(map(float, fitted)))
    else:
        raise ValueError("unknown calibration method")


def joint_exposure(paths: list[list[float]], thermal: list[list[float]], stage: StageFit, *,
                   group: str, seed: int, draws: int, duration: int, threshold: float) -> float:
    if not paths or len(paths) != len(thermal) or draws < 1 or duration < 1:
        raise ValueError("paired weather and thermal paths required")
    rng = np.random.default_rng(seed)
    hits = 0
    for weather, heat in zip(paths, thermal):
        if len(weather) != len(heat) or not weather:
            raise ValueError("aligned nonempty paths required")
        masses = stage.predict(tuple(heat), group)
        for onset in rng.choice(len(masses), size=draws, p=masses):
            start = int(onset)
            if start < len(weather):
                hits += heat_exposure(weather, threshold=threshold, days=duration,
                                      start=start, end=min(len(weather), start+duration))
    return hits/(len(paths)*draws)
