"""Water stress threshold adjustment tests against AquaCrop-OSPy."""

from __future__ import annotations

from farm_twin.models.crop.stress import cold_transpiration_stress, water_stress


def test_et0_adjustment_preserves_no_stress_threshold_at_low_et0() -> None:
    # AquaCrop shifts p_up and p_lo with ET0 when ETadj=1.
    assert water_stress(0.22, 0.2, 0.65, 5, et0_mm=3.0, adjust_p_for_et0=True) == 1.0


def test_et0_adjustment_changes_stress_threshold_at_high_et0() -> None:
    adjusted = water_stress(0.22, 0.2, 0.65, 5, et0_mm=7.0, adjust_p_for_et0=True)
    unadjusted = water_stress(0.22, 0.2, 0.65, 5)
    assert adjusted < 1.0
    assert adjusted < unadjusted


def test_cold_transpiration_stress_is_bounded_and_matches_reference_curve() -> None:
    assert cold_transpiration_stress(0, 0, 14) == 0
    assert cold_transpiration_stress(14, 0, 14) == 1
    assert cold_transpiration_stress(8, 0, 14) == 0.6269491382708461
