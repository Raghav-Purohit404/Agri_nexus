"""Root growth bounds for the crop season engine."""

import pytest

from farm_twin.models.crop.phenology_roots import actual_root_depth, potential_root_depth


def test_potential_root_depth_matches_aquacrop_wheat_dap8() -> None:
    depth = potential_root_depth(8, 0.3, 1.5, 70, 13, 93, 1.5)
    assert depth == pytest.approx(0.31429501214065503, abs=1e-12)


def test_actual_root_depth_cannot_overshoot_potential_depth() -> None:
    actual = actual_root_depth(
        previous_m=0.3,
        potential_m=0.5,
        potential_previous_m=0.12,
        theta=0.22,
        theta_wp=0.1,
        theta_fc=0.22,
        soil_depth_m=2.0,
    )
    assert actual == 0.5
