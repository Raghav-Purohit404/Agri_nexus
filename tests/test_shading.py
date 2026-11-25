"""tests/test_shading.py

Tests for Wave 3 Shading & Agrivoltaics:
- Solar noon shadow length (Jodhpur 3m obstacle: ~3.5 m Dec, ~0.15 m Jun)
- No obstacles = open field (1.0)
- Monotone in obstacle height
- Ray-cast oracle agrees within 1%
- Inter-row pitch Pmin = 3.35 m (beta=20, Wc=2, alpha_s=25)
- Agrivoltaic strip radiation, RY(f)=f^beta, LER, and agrivoltaic_unvalidated flag
"""

from __future__ import annotations

import pytest
from shapely.geometry import box

from farm_twin.models.solar.agrivoltaics import (
    agrivoltaic_strip_response,
    beam_transmission,
    land_equivalent_ratio,
    min_inter_row_pitch_m,
)
from farm_twin.models.solar.shading import (
    Obstacle3D,
    plot_sunlit_fraction,
    ray_cast_sunlit_fraction,
    shadow_length_m,
    shadow_polygon,
    sky_view_factor,
)


def test_noon_shadow_lengths_jodhpur_and_monotonicity() -> None:
    """Spec Digest 3.9: 3m obstacle casts ~3.5m in Dec and ~0.15m in Jun; monotone in height."""
    # Jodhpur 26.2389 N: Dec solstice alpha ~ 40.32 deg, Jun solstice alpha ~ 87.20 deg
    l_dec = shadow_length_m(height_m=3.0, solar_elevation_deg=90.0 - abs(26.2389 - (-23.44)))
    l_jun = shadow_length_m(height_m=3.0, solar_elevation_deg=90.0 - abs(26.2389 - 23.44))
    assert l_dec == pytest.approx(3.53, abs=0.1)
    assert l_jun == pytest.approx(0.15, abs=0.02)
    assert shadow_length_m(5.0, 40.3) > shadow_length_m(3.0, 40.3) > shadow_length_m(1.0, 40.3)
    assert 0.0 < sky_view_factor(distance_m=3.0, height_m=3.0) < 1.0


def test_no_obstacles_open_field_and_ray_cast_oracle() -> None:
    """No obstacles = 1.0 exactly; analytic polygon sunlit fraction matches ray-cast oracle within 1%."""
    plot = box(0.0, 0.0, 10.0, 10.0)
    assert plot_sunlit_fraction(plot, [], solar_elevation_deg=45.0, solar_azimuth_deg=180.0) == 1.0

    obs = Obstacle3D(footprint=box(3.0, 0.0, 5.0, 2.0), height_m=3.0)
    f_poly = plot_sunlit_fraction(plot, [obs], solar_elevation_deg=45.0, solar_azimuth_deg=180.0)
    f_ray = ray_cast_sunlit_fraction(plot, [obs], solar_elevation_deg=45.0, solar_azimuth_deg=180.0, grid_n=100)
    assert abs(f_poly - f_ray) <= 0.01
    assert shadow_polygon(obs, 45.0, 180.0).area > 0.0


def test_agrivoltaics_pmin_ler_and_unvalidated_flag() -> None:
    """Spec Digest 3.1 & 3.9: Pmin=3.35 m, tau_beam, RY=f^beta, LER, agrivoltaic_unvalidated."""
    p_min = min_inter_row_pitch_m(width_m=2.0, tilt_deg=20.0, sun_elev_deg=25.0)
    assert p_min == pytest.approx(3.35, abs=0.02)

    tau = beam_transmission(collector_width_m=1.0, pitch_m=4.0)
    assert tau == pytest.approx(0.75)

    res = agrivoltaic_strip_response(
        open_field_yield_t_ha=4.0,
        shade_exponent_beta=0.8,
        collector_width_m=1.0,
        pitch_m=4.0,
        pv_energy_kwh=1200.0,
        ref_pv_energy_kwh=3000.0,
    )
    assert res["quality_flag"] == "agrivoltaic_unvalidated"
    assert res["relative_yield"] == pytest.approx(0.75**0.8)
    assert res["ler"] == pytest.approx(land_equivalent_ratio(0.75**0.8, 1200.0, 3000.0))
    assert res["ler"] > 1.0
