import numpy as np
def tokenize(value: np.ndarray, sigma: np.ndarray, modality: np.ndarray, time: np.ndarray, provenance: np.ndarray, mask: np.ndarray, n_modalities: int, n_provenance: int) -> np.ndarray:
    """all scalar fields:(B,N); return tokens:(B,N,2+n_modalities+1+n_provenance)."""
    raise NotImplementedError
def masked_mean(tokens: np.ndarray, mask: np.ndarray) -> np.ndarray:
    raise NotImplementedError
