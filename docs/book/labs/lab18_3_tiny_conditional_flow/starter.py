import numpy as np
def fit_conditional_flow(context: np.ndarray, theta: np.ndarray) -> tuple[np.ndarray,np.ndarray]:
    """context:(n,c), theta:(n,d); return linear mean coefficients:(c+1,d), scale:(d,)."""
    raise NotImplementedError
def sample_conditional_flow(context: np.ndarray, coef: np.ndarray, scale: np.ndarray, n_samples: int, rng: np.random.Generator) -> np.ndarray:
    """context:(c,), return posterior samples:(n_samples,d)."""
    raise NotImplementedError
