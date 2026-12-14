import numpy as np
def central_coverage(truth: np.ndarray, draws: np.ndarray, level: float = .9) -> float:
    """truth:(n,d), draws:(n,m,d); returns marginal equal-tail coverage."""
    raise NotImplementedError
def tarp_ranks(truth: np.ndarray, draws: np.ndarray, anchors: np.ndarray) -> np.ndarray:
    """anchors:(n,d); return distance ranks:(n,) in [0,1]."""
    raise NotImplementedError
