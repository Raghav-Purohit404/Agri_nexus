"""AquaCrop reference harvest-index equations for grain crops."""

from __future__ import annotations

import math
import json
from pathlib import Path

import pytest

from farm_twin.models.crop.transpiration_biomass_hi import (
    biomass_increment,
    co2_productivity_factor,
    find_higc,
    harvest_index_reference,
)


def test_reference_hi_is_zero_until_after_hi_start() -> None:
    assert harvest_index_reference(-1, 0.48, 0.1) == 0
    assert harvest_index_reference(0, 0.48, 0.1) == 0


def test_grain_hi_uses_linear_tail_and_reaches_hi0() -> None:
    hi0 = 0.48
    yld_form_days = 67
    higc = find_higc(hi0, yld_form_days)
    switch_t = 20
    logistic_at_switch = 0.01 * hi0 / (
        0.01 + (hi0 - 0.01) * math.exp(-higc * switch_t)
    )
    linear_rate = (hi0 - logistic_at_switch) / (yld_form_days - switch_t)
    hi = harvest_index_reference(
        yld_form_days, hi0, higc, crop_type=3, linear_switch=switch_t, linear_rate=linear_rate
    )
    assert hi == pytest.approx(hi0)


def test_grain_biomass_productivity_declines_during_yield_formation() -> None:
    before = biomass_increment(15, 1, 5, crop_type=3, hi_t=0, yld_form_days=67, wpy_pct=80)
    during = biomass_increment(
        15, 1, 5, crop_type=3, hi_t=20, yld_form_days=67, wpy_pct=80, linear_switch=20
    )
    assert before == pytest.approx(0.03)
    assert during < before


def test_co2_productivity_factor_matches_aquacrop_formula_for_1979() -> None:
    fixture = json.loads((Path(__file__).parent / "golden" / "noaa_mauna_loa_co2_annual.json").read_text())
    ppm = fixture["values"]["1979"]
    assert co2_productivity_factor(ppm, wp_g_m2=15) == pytest.approx(0.9159492618742547)
