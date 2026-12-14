import numpy as np
def sample_prior_observations(n: int, rng: np.random.Generator, prior_sd: float = 1.0, noise_sd: float = 0.5) -> tuple[np.ndarray, np.ndarray]:
    """Return latent theta and noisy y, both float arrays of shape (n,)."""
    raise NotImplementedError
