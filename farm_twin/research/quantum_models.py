"""Classical tensor and autoregressive baselines for the local Born experiment."""
from itertools import product

import numpy as np
from numpy.typing import NDArray

from farm_twin.research.stress import classical_tables


Array = NDArray[np.float64]


def autoregressive_table(counts: Array, bits: int, smoothing: float = .5) -> Array:
    if not 1 <= bits <= 10 or counts.shape != (2**bits,) or np.any(counts < 0) or smoothing <= 0:
        raise ValueError("invalid autoregressive counts")
    states = np.array(list(product((0, 1), repeat=bits)))
    weights = counts.astype(float)+smoothing
    p = np.ones(len(states))
    for j in range(bits):
        for i, state in enumerate(states):
            prefix = np.all(states[:, :j] == state[:j], axis=1)
            p[i] *= weights[prefix & (states[:, j] == state[j])].sum()/weights[prefix].sum()
    return p


def mps_table(counts: Array, bits: int, bond: int) -> Array:
    """TT-SVD of square-root probabilities, then normalize squared amplitudes."""
    if not 1 <= bits <= 10 or counts.shape != (2**bits,) or np.any(counts < 0) or counts.sum() <= 0 or bond < 1:
        raise ValueError("invalid tensor train inputs")
    tensor = np.sqrt(counts/counts.sum()).reshape((2,)*bits)
    remainder = tensor
    cores = []
    left = 1
    for _ in range(bits-1):
        u, s, vh = np.linalg.svd(remainder.reshape(left*2, -1), full_matrices=False)
        rank = min(bond, len(s))
        cores.append(u[:, :rank].reshape(left, 2, rank))
        remainder = s[:rank, None]*vh[:rank]
        left = rank
    cores.append(remainder.reshape(left, 2, 1))
    amplitude = cores[0]
    for core in cores[1:]:
        amplitude = np.tensordot(amplitude, core, axes=(-1, 0))
    p = np.asarray(amplitude.reshape(-1)**2, dtype=float)
    return np.asarray(p/p.sum(), dtype=np.float64)


def baseline_tables(counts: Array, bits: int) -> dict[str, Array]:
    tables = classical_tables(counts, bits)
    tables["autoregressive"] = autoregressive_table(counts, bits)
    tables["mps"] = mps_table(counts+.5, bits, bond=2)
    return tables
