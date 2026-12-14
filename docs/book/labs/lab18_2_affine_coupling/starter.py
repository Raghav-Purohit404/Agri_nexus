import numpy as np
def coupling_forward(x: np.ndarray, mask: np.ndarray, shift: np.ndarray, log_scale: np.ndarray) -> tuple[np.ndarray,np.ndarray]:
    """x/conditioner arrays: (batch,d); mask: (d,) bool; return y:(batch,d), logdet:(batch,)."""
    raise NotImplementedError
def coupling_inverse(y: np.ndarray, mask: np.ndarray, shift: np.ndarray, log_scale: np.ndarray) -> np.ndarray:
    raise NotImplementedError
