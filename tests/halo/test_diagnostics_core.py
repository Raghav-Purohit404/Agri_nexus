"""Tests for numerical HALO diagnostics that do not require neural weights."""
from __future__ import annotations

import numpy as np
import pytest

from farm_twin.halo.diagnostics import compute_amortisation_gap, compute_sbc_ranks


def test_sbc_rank_counts_draws_strictly_below_truth() -> None:
    draws = np.array([[[0.0, 5.0], [1.0, 6.0], [2.0, 7.0]]])
    truth = np.array([[1.0, 6.5]])

    np.testing.assert_array_equal(compute_sbc_ranks(draws, truth), [[1, 2]])


def test_sbc_ranks_validate_shapes_and_finite_values() -> None:
    with pytest.raises(ValueError, match="shape"):
        compute_sbc_ranks(np.zeros((2, 3)), np.zeros((2, 1)))
    with pytest.raises(ValueError, match="finite"):
        compute_sbc_ranks(np.array([[[np.nan]]]), np.array([[0.0]]))


def test_amortisation_gap_is_non_negative_log_density_difference() -> None:
    assert compute_amortisation_gap(-5.0, -3.5) == pytest.approx(1.5)
    assert compute_amortisation_gap(-3.5, -5.0) == 0.0
    with pytest.raises(ValueError, match="finite"):
        compute_amortisation_gap(float("nan"), 0.0)
