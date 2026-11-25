"""tests/test_hydraulics.py

Tests for Wave 3 Hydraulics:
- Emitter discharge q = k * h^x
- Hazen-Williams head loss (L=50m, D=32mm, C=150, Q=1.8 m3/h -> 0.73 m)
- Pump power (Q=1.8 m3/h, H=35m, eta=0.45 -> 0.38 kW; H=30m, eta=0.50 -> 0.1635 kWh/m3)
- Emission Uniformity (EU) & Christiansen Uniformity (CU)
- Power windows & dual-Kc partial wetting
"""

from __future__ import annotations

import pytest

from farm_twin.models.hydraulics.drip import (
    christiansen_uniformity,
    dual_kc_wetting_factor,
    emission_uniformity,
    emitter_discharge_lph,
    energy_kwh_per_m3,
    hazen_williams_head_loss_m,
    pump_power_kw,
    schedule_within_power_windows,
)


def test_emitter_and_hazen_williams_golden() -> None:
    """Spec Digest 3.8: Hazen-Williams L=50m, D=32mm, C=150, Q=1.8 m3/h -> 0.73 m."""
    assert emitter_discharge_lph(k=2.0, head_m=10.0, x=0.5) == pytest.approx(2.0 * (10.0**0.5))
    assert emitter_discharge_lph(k=4.0, head_m=15.0, x=0.0) == pytest.approx(4.0)

    hf = hazen_williams_head_loss_m(length_m=50.0, flow_m3_h=1.8, diameter_mm=32.0, c_factor=150.0)
    assert hf == pytest.approx(0.73, abs=0.02)


def test_pump_power_and_specific_energy_golden() -> None:
    """Spec Digest 3.8: 0.38 kW and 0.1635 kWh/m3."""
    p_kw = pump_power_kw(flow_m3_h=1.8, head_m=35.0, efficiency=0.45)
    assert p_kw == pytest.approx(0.38, abs=0.01)

    e_spec = energy_kwh_per_m3(head_m=30.0, efficiency=0.50)
    assert e_spec == pytest.approx(0.1635, abs=0.002)


def test_uniformity_and_power_windows_and_partial_wetting() -> None:
    """EU, CU, power-window scheduling, and dual-Kc partial wetting."""
    flows = [3.9, 4.0, 4.1, 4.0, 3.85, 4.05]
    eu = emission_uniformity(flows, cv=0.05, emitters_per_plant=2)
    cu = christiansen_uniformity(flows)
    assert 85.0 <= eu <= 100.0
    assert 90.0 <= cu <= 100.0

    # Power windows: 6 hours available (6..12) at 1.8 m3/h -> max 10.8 m3
    delivered, unserved = schedule_within_power_windows(
        demand_m3=15.0, flow_m3_h=1.8, windows=[(6, 12)]
    )
    assert delivered == pytest.approx(10.8)
    assert unserved == pytest.approx(4.2)

    # Partial wetting Ke reduction
    fw = dual_kc_wetting_factor(wetted_fraction=0.35, canopy_cover=0.4)
    assert fw == pytest.approx(0.35)
    assert dual_kc_wetting_factor(wetted_fraction=0.35, canopy_cover=0.8) == pytest.approx(0.2)
