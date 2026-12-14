from __future__ import annotations
import numpy as np

def decompose(values: np.ndarray) -> dict[str, float]:
    """Balanced matrix rows=weather draws, columns=parameter draws; return additive ANOVA variance parts."""
    raise NotImplementedError("implement balanced variance decomposition")
