"""Tests for Lab 19.1; imports the selected implementation as lab_solution."""
from __future__ import annotations

import numpy as np
import pytest

from lab_solution import scaled_dot_product_attention


def test_hand_computed_scaled_attention_value() -> None:
    result = scaled_dot_product_attention(np.array([1.0, 0.0]), np.array([[1.0, 0.0], [0.0, 1.0]]), np.array([[10.0, 0.0], [0.0, 10.0]]))
    np.testing.assert_allclose(result, [6.697615, 3.302385], rtol=0, atol=1e-6)


def test_output_shape_convexity_and_common_score_shift() -> None:
    q = np.array([0.4, -0.7, 1.1, 0.3])
    keys = np.array([[1.0, 0.2, -0.4, 0.1], [-0.2, 0.5, 1.0, 0.3], [0.7, -0.6, 0.2, 0.9]])
    values = np.array([[2.0, 1.0, 0.0], [0.0, 3.0, 2.0], [1.0, 0.0, 4.0]])
    result = scaled_dot_product_attention(q, keys, values)
    shifted = scaled_dot_product_attention(q, keys + np.array([3.0, 0.0, 0.0, 0.0]), values)
    assert result.shape == (3,)
    np.testing.assert_allclose(result, shifted, atol=1e-12)
    assert np.all(result >= values.min(axis=0)) and np.all(result <= values.max(axis=0))


@pytest.mark.parametrize("query,keys,values", [
    (np.ones((1, 2)), np.ones((2, 2)), np.ones((2, 1))),
    (np.ones(2), np.ones((2, 3)), np.ones((2, 1))),
    (np.ones(2), np.ones((0, 2)), np.ones((0, 1))),
    (np.array([np.inf]), np.ones((1, 1)), np.ones((1, 1))),
    (np.ones(1), np.ones((1, 1)), np.ones((2, 1))),
])
def test_invalid_input_rejected(query: np.ndarray, keys: np.ndarray, values: np.ndarray) -> None:
    with pytest.raises(ValueError):
        scaled_dot_product_attention(query, keys, values)
