from __future__ import annotations
from collections.abc import Sequence

def summarize(values: Sequence[float], threshold: float, alpha: float = 0.95) -> dict[str, float]:
    """Return mean, five empirical quantiles, strict lower-threshold probability, and lower-tail CVaR."""
    raise NotImplementedError("implement the empirical uncertainty summary")
