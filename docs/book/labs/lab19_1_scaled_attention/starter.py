"""Student starter for Lab 19.1. Shapes are documented in README.md."""
from __future__ import annotations

import numpy as np


def scaled_dot_product_attention(query: np.ndarray, keys: np.ndarray, values: np.ndarray) -> np.ndarray:
    """Map query (d_k,), keys (n_keys,d_k), values (n_keys,d_v) to (d_v,)."""
    # TODO(step 1): validate shapes, finite values, and matching key dimensions.
    # TODO(step 2): compute and scale compatibility scores.
    # TODO(step 3): apply a numerically stable softmax and mix value rows.
    raise NotImplementedError("Complete Lab 19.1")
