import numpy as np
def normal_normal_posterior(prior_mean: float, prior_var: float, observations: np.ndarray, obs_var: np.ndarray) -> tuple[np.ndarray,np.ndarray]:
    """observations/obs_var:(n_plots,), return posterior mean and variance per plot."""
    raise NotImplementedError
