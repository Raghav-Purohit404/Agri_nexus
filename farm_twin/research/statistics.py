"""Additional paired inference tools for independent study blocks."""
from collections.abc import Sequence
from itertools import product

import numpy as np


def permutation_p(differences: Sequence[float], *, seed: int, draws: int = 10000) -> float:
    d = np.asarray(differences, dtype=float)
    if d.ndim != 1 or len(d) < 2 or not np.isfinite(d).all() or draws < 1:
        raise ValueError("at least two independent finite paired blocks required")
    observed = abs(d.mean())
    if len(d) <= 15:
        return float(sum(bool(abs(np.dot(s, d)/len(d)) >= observed-1e-12)
                         for s in product((-1, 1), repeat=len(d))) / 2**len(d))
    rng = np.random.default_rng(seed)
    count = sum(abs(float(np.dot(rng.choice([-1, 1], size=len(d)), d)/len(d))) >= observed-1e-12
                for _ in range(draws))
    return float((count+1)/(draws+1))


def moving_block_interval(values: Sequence[float], *, block_length: int, seed: int,
                          draws: int = 2000) -> tuple[float, float]:
    x = np.asarray(values, dtype=float)
    if x.ndim != 1 or not np.isfinite(x).all() or not 1 <= block_length <= len(x) or draws < 2:
        raise ValueError("invalid ordered series or block length")
    rng = np.random.default_rng(seed)
    means = []
    for _ in range(draws):
        starts = rng.integers(0, len(x)-block_length+1, size=int(np.ceil(len(x)/block_length)))
        means.append(np.concatenate([x[s:s+block_length] for s in starts])[:len(x)].mean())
    low, high = np.quantile(means, [.025, .975])
    return float(low), float(high)


def noninferiority(low: float, *, margin: float) -> str:
    if margin <= 0:
        raise ValueError("positive preregistered margin required")
    return "PASS" if low > -margin else "INCONCLUSIVE"
