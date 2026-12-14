from __future__ import annotations
from collections.abc import Sequence

def update_multiplier(simulated: Sequence[float], observed: Sequence[float], prior_mean: float = 1.0, prior_sd: float = 0.2, ratio_sd: float = 0.1) -> tuple[float, float]:
    """Normal-normal update for a synthetic shared multiplicative correction; return posterior mean and variance."""
    raise NotImplementedError("implement the conjugate update")
