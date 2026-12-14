import numpy as np
def bootstrap_abundance(spectrum: np.ndarray, endmembers: np.ndarray, sigma: float, n_boot: int, seed: int) -> np.ndarray:
    """Return bootstrap NNLS abundances with shape (n_boot, n_components)."""
    raise NotImplementedError
