"""Penalized discrete-time onset hazard with partial pooling of group effects."""
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray
from scipy.optimize import minimize
from scipy.special import expit, log_expit, logsumexp

from farm_twin.research.heat import onset_distribution


@dataclass(frozen=True)
class StageRecord:
    thermal: tuple[float, ...]
    group: str
    lower: int | None
    upper: int | None


@dataclass(frozen=True)
class StageFit:
    intercept: float
    thermal_coefficient: float
    effects: dict[str, float]

    def predict(self, thermal: tuple[float, ...], group: str) -> tuple[float, ...]:
        hazards = expit(self.intercept + self.thermal_coefficient*np.asarray(thermal) + self.effects.get(group, 0.))
        return onset_distribution(tuple(float(h) for h in hazards))


def fit_stage(records: list[StageRecord], *, pooling_sd: float) -> StageFit:
    """Interval likelihood; None bounds denote right censoring at the end of follow-up.

    Group effects have a zero-centred Gaussian penalty with user-specified scale.
    Thermal inputs must be scaled by the caller using training data only.
    """
    if not records or pooling_sd <= 0:
        raise ValueError("records and positive pooling scale required")
    groups = sorted({r.group for r in records})
    for r in records:
        if (not r.thermal or not np.isfinite(r.thermal).all() or (r.lower is None) != (r.upper is None)
                or (r.lower is not None and r.upper is not None and not 0 <= r.lower <= r.upper < len(r.thermal))):
            raise ValueError("invalid interval or thermal history")
    def loss(beta: NDArray[np.float64]) -> float:
        total = float(np.sum(beta[2:]**2)/(2*pooling_sd**2))
        for r in records:
            logits = beta[0]+beta[1]*np.asarray(r.thermal)+beta[2+groups.index(r.group)]
            log_survival = np.cumsum(log_expit(-logits))
            log_before = np.r_[0., log_survival[:-1]]
            log_mass = log_before + log_expit(logits)
            if r.lower is None or r.upper is None:
                total -= float(log_survival[-1])
            else:
                total -= float(logsumexp(log_mass[r.lower:r.upper+1]))
        # Weak regularization prevents divergence on separable tiny cohorts.
        return total + float(np.sum(beta[:2]**2)/200)
    fit = minimize(loss, np.zeros(2+len(groups)), method="BFGS")
    if not fit.success and np.linalg.norm(fit.jac) > 1e-4:
        raise RuntimeError(f"stage fit failed: {fit.message}")
    return StageFit(float(fit.x[0]), float(fit.x[1]), dict(zip(groups, map(float, fit.x[2:]))))
