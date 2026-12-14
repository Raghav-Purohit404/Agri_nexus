import numpy as np
def inject_discrepancy(time: np.ndarray, signal: np.ndarray, bias: float = 0.0, timing_shift: float = 0.0, multiplier: float = 1.0) -> np.ndarray:
    """Apply a transparent shift, scale, and bias to a toy signal."""
    raise NotImplementedError
def typicality_score(observation: np.ndarray, center: np.ndarray, covariance: np.ndarray) -> float:
    """Return squared Mahalanobis distance; reject non-positive-definite covariance."""
    raise NotImplementedError
