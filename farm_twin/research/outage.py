"""Discrete outage hazard with censored runs and time-dependent covariates."""
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray
from scipy.optimize import minimize
from scipy.special import expit, log_expit


@dataclass(frozen=True)
class OutageRun:
    features: tuple[tuple[float, ...], ...]
    interrupted: bool


@dataclass(frozen=True)
class OutageHazard:
    coefficients: tuple[float, ...]

    def residual_survival(self, future: tuple[tuple[float, ...], ...]) -> tuple[float, ...]:
        x = np.asarray(future, dtype=float)
        if x.ndim != 2 or x.shape[1]+1 != len(self.coefficients) or not np.isfinite(x).all():
            raise ValueError("invalid future covariates")
        hazard = expit(self.coefficients[0]+x @ np.asarray(self.coefficients[1:]))
        return tuple(map(float, np.cumprod(1-hazard)))


def fit_outages(runs: list[OutageRun], *, penalty: float) -> OutageHazard:
    if not runs or penalty <= 0:
        raise ValueError("positive penalty and observations required")
    arrays = [np.asarray(r.features, dtype=float) for r in runs]
    if any(a.ndim != 2 or not len(a) or not np.isfinite(a).all() for a in arrays):
        raise ValueError("invalid run features")
    width = arrays[0].shape[1]
    if any(a.shape[1] != width for a in arrays):
        raise ValueError("inconsistent covariate count")
    def loss(beta: NDArray[np.float64]) -> float:
        value = penalty*float(beta @ beta)/2
        for r, x in zip(runs, arrays):
            z = beta[0]+x @ beta[1:]
            value -= float(log_expit(-z[:-1] if r.interrupted else -z).sum())
            if r.interrupted:
                value -= float(log_expit(z[-1]))
        return value
    fit = minimize(loss, np.zeros(width+1), method="BFGS")
    if not fit.success and np.linalg.norm(fit.jac) > 1e-4:
        raise RuntimeError("outage model did not converge")
    return OutageHazard(tuple(map(float, fit.x)))
