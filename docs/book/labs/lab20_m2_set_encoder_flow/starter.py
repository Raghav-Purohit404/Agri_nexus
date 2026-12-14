import numpy as np
def masked_mean(tokens: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """Pool valid (B,N,D) tokens to (B,D), rejecting empty sets."""
    raise NotImplementedError
def conditional_flow_parameters(summary: np.ndarray, mean_weights: np.ndarray, log_scale_weights: np.ndarray, log_scale_bias: float) -> tuple[np.ndarray, np.ndarray]:
    """Map summaries (B,D) to scalar affine-flow location and log scale (B,)."""
    raise NotImplementedError
def conditional_flow_log_prob(theta: np.ndarray, location: np.ndarray, log_scale: np.ndarray) -> np.ndarray:
    """Evaluate log q(theta|summary) for theta, location and log_scale of shape (B,)."""
    raise NotImplementedError
