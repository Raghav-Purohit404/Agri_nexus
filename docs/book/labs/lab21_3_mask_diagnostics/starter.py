import numpy as np
def coverage_by_mask(truth: np.ndarray, lower: np.ndarray, upper: np.ndarray, mask_fraction: np.ndarray) -> dict[float, float]:
    """Return empirical coverage keyed by each observed mask fraction."""
    raise NotImplementedError
