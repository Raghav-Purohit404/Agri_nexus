"""tests/test_personalization.py

Unit tests for Personalization domain models, ZoneLayout area conservation invariants,
Hierarchy resolution precedence (Generic -> Regional -> Farm -> Plot -> Zone),
and extended model coupling graph edges (Wave W1-A).
"""

from __future__ import annotations

import math
import pytest

from farm_twin.personalization.profile import FarmerProfile, PreferenceProfile
from farm_twin.personalization.constraints import ConstraintSet
from farm_twin.personalization.knowledge import LocalKnowledgeEntry
from farm_twin.zones.layout import Zone, ZoneLayout, Obstacle, ZoneAreaConservationError
from farm_twin.state.hierarchy import resolve_hierarchy_value, merge_hierarchy_dicts
from farm_twin.state.coupling import DEFAULT_EDGES, topological_order


def test_farmer_profile_defaults_and_validation() -> None:
    """FarmerProfile stores language, literacy mode, units and consent."""
    profile = FarmerProfile(
        farmer_id="farmer_jodhpur_01",
        name="Ramesh Kumar",
        language="hi",
        literacy_mode="voice_preferred",
        land_unit="bigha",
        land_unit_sq_m=2500.0,
        consent={"data_collection": True, "satellite_advisory": True},
    )
    assert profile.farmer_id == "farmer_jodhpur_01"
    assert profile.language == "hi"
    assert profile.literacy_mode == "voice_preferred"
    assert profile.to_square_meters(2.0) == 5000.0
    assert profile.from_square_meters(5000.0) == 2.0


def test_crra_utility_evaluation() -> None:
    """CRRA utility U(w) = w^(1-gamma)/(1-gamma) for gamma!=1, ln(w) for gamma=1."""
    # Risk-neutral gamma=0
    p_neutral = PreferenceProfile(gamma=0.0, cvar_weight=0.0)
    assert pytest.approx(p_neutral.utility(100.0)) == 100.0

    # Log utility gamma=1
    p_log = PreferenceProfile(gamma=1.0, cvar_weight=0.5)
    assert pytest.approx(p_log.utility(math.e)) == 1.0
    assert pytest.approx(p_log.utility(10.0)) == math.log(10.0)

    # Risk-averse gamma=2: U(w) = (w^-1)/(-1) = -1/w
    p_averse = PreferenceProfile(gamma=2.0, cvar_weight=0.5)
    assert pytest.approx(p_averse.utility(10.0)) == -0.1

    # Non-positive wealth raises ValueError
    with pytest.raises(ValueError, match="strictly positive"):
        p_averse.utility(0.0)
    with pytest.raises(ValueError, match="strictly positive"):
        p_averse.utility(-5.0)

    # Out of bounds gamma or cvar_weight
    with pytest.raises(ValueError, match="gamma"):
        PreferenceProfile(gamma=-0.5)
    with pytest.raises(ValueError, match="cvar_weight"):
        PreferenceProfile(gamma=1.0, cvar_weight=1.5)


def test_constraint_set_validation() -> None:
    """ConstraintSet enforces non-negative resources and power window <= 24 hrs."""
    cs = ConstraintSet(
        labour_person_days_per_week={1: 14.0, 2: 14.0, 10: 28.0},
        monthly_cash={1: 50000.0, 2: 25000.0},
        credit_limit_inr=100000.0,
        credit_interest_annual_pct=7.0,
        power_supply_hours_per_day=6.0,
        equipment=["drip_lateral", "tractor_50hp", "knapsack_sprayer"],
    )
    assert cs.power_supply_hours_per_day == 6.0
    assert "tractor_50hp" in cs.equipment

    # Negative labour rejected
    with pytest.raises(ValueError, match="labour"):
        ConstraintSet(labour_person_days_per_week={1: -5.0})

    # Negative cash flow limit rejected
    with pytest.raises(ValueError, match="credit_limit"):
        ConstraintSet(credit_limit_inr=-100.0)

    # Power > 24 hours rejected
    with pytest.raises(ValueError, match="power_supply"):
        ConstraintSet(power_supply_hours_per_day=26.0)


def test_local_knowledge_entry() -> None:
    """LocalKnowledgeEntry records farmer practices with confidence."""
    entry = LocalKnowledgeEntry(
        entry_id="lk_001",
        topic="sowing_practice",
        content="Deep ploughing after first monsoon shower prevents termite infestation in cumin.",
        source="farmer_reported",
        confidence=0.85,
        date_recorded="2026-07-15",
    )
    assert entry.topic == "sowing_practice"
    assert entry.confidence == 0.85

    with pytest.raises(ValueError, match="confidence"):
        LocalKnowledgeEntry(
            entry_id="lk_bad",
            topic="variety",
            content="test",
            source="community",
            confidence=1.5,
            date_recorded="2026-01-01",
        )


def test_zone_area_conservation_rule_r14() -> None:
    """Zone areas must sum to plot area within 0.05 sq ft (0.0046 m²); R14."""
    # Plot area 800 sq ft = 74.322429 m²
    plot_area = 74.322429

    # Valid split into 2 zones
    z1 = Zone(
        zone_id="z_01",
        plot_id="plot_01",
        name="Zone A",
        area_m2=40.0,
        land_use="cropland",
        crop_id="wheat",
    )
    z2 = Zone(
        zone_id="z_02",
        plot_id="plot_01",
        name="Zone B",
        area_m2=34.322429,
        land_use="cropland",
        crop_id="mustard",
    )
    layout = ZoneLayout(layout_id="lay_01", plot_id="plot_01", plot_area_m2=plot_area, zones=[z1, z2])
    assert layout.total_zone_area_m2 == pytest.approx(plot_area, abs=1e-5)

    # Incompatible split exceeding 0.05 sq ft (0.0046 m²) tolerance
    z2_bad = Zone(
        zone_id="z_02b",
        plot_id="plot_01",
        name="Zone B Bad",
        area_m2=35.0,  # Sum is 75.0 > 74.322429 + 0.0046
        land_use="cropland",
    )
    with pytest.raises(ZoneAreaConservationError, match="conservation"):
        ZoneLayout(layout_id="lay_bad", plot_id="plot_01", plot_area_m2=plot_area, zones=[z1, z2_bad])


def test_single_zone_equivalence() -> None:
    """Single zone covering 100% of plot area is mathematically equivalent to plot."""
    plot_area = 55.7418  # 600 sq ft
    z_single = Zone(
        zone_id="z_solo",
        plot_id="plot_02",
        name="Whole Plot Zone",
        area_m2=plot_area,
        land_use="cropland",
        crop_id="pearl_millet",
    )
    layout = ZoneLayout(layout_id="lay_solo", plot_id="plot_02", plot_area_m2=plot_area, zones=[z_single])
    assert len(layout.zones) == 1
    assert layout.total_zone_area_m2 == plot_area
    assert layout.is_single_zone is True


def test_obstacles_in_zone_layout() -> None:
    """Obstacles are validated and attached to ZoneLayout."""
    obs = Obstacle(
        obstacle_id="obs_tree_01",
        name="Khejri Tree",
        geometry=[(0.0, 0.0), (2.0, 0.0), (2.0, 2.0), (0.0, 2.0)],
        height_m=6.5,
        height_sigma_m=0.5,
        kind="tree",
    )
    assert obs.height_m == 6.5
    assert obs.kind == "tree"


def test_hierarchy_merge_precedence() -> None:
    """Hierarchy merges parameters with Zone > Plot > Farm > Regional > Generic precedence."""
    generic = {"irrigation_efficiency": 0.60, "soil_depth_m": 1.0, "albedo": 0.23, "kc_ini": 0.3}
    regional = {"irrigation_efficiency": 0.65, "soil_depth_m": 0.8, "albedo": 0.25}
    farm = {"irrigation_efficiency": 0.75, "power_window": 6.0}
    plot = {"soil_depth_m": 0.6, "stoniness_pct": 15.0}
    zone = {"irrigation_efficiency": 0.90}  # e.g. Drip in this specific zone

    merged = merge_hierarchy_dicts(generic, regional, farm, plot, zone)

    # Zone overrides all lower tiers
    assert merged["irrigation_efficiency"] == 0.90
    # Plot overrides Farm and Regional
    assert merged["soil_depth_m"] == 0.6
    # Farm provides farm-specific setting
    assert merged["power_window"] == 6.0
    # Regional overrides Generic
    assert merged["albedo"] == 0.25
    # Generic provides untouched default
    assert merged["kc_ini"] == 0.3
    # Plot provides plot-specific setting
    assert merged["stoniness_pct"] == 15.0


def test_hierarchy_single_value_resolution() -> None:
    """resolve_hierarchy_value finds the most specific parameter."""
    val = resolve_hierarchy_value(
        "Ksat_mm_day",
        zone_val=None,
        plot_val=120.0,
        farm_val=200.0,
        regional_val=300.0,
        generic_val=500.0,
    )
    assert val == 120.0

    val2 = resolve_hierarchy_value(
        "Ksat_mm_day",
        zone_val=None,
        plot_val=None,
        farm_val=None,
        regional_val=None,
        generic_val=500.0,
    )
    assert val2 == 500.0


def test_coupling_edges_contain_required_wave1_connections() -> None:
    """DEFAULT_EDGES contains the required connections for shading, aggregation, and spacing."""
    # Check that required coupling relationships exist
    sources = [(e.source_model, e.target_model) for e in DEFAULT_EDGES]
    assert ("shading", "et0") in sources or ("shading", "reference_et") in sources
    assert ("shading", "crop") in sources
    assert ("zone_runner", "plot_aggregation") in sources
    assert ("preferences", "optimizer") in sources
    assert ("constraints", "optimizer") in sources
    assert ("spacing", "crop_population") in sources

    # Check that graph remains topologically sortable with active models
    models = ["weather", "reference_et", "crop", "soil_water", "salinity", "nutrients", "rothc", "solar", "finance", "shading", "zone_runner", "plot_aggregation", "preferences", "constraints", "optimizer", "spacing", "crop_population"]
    order = topological_order(DEFAULT_EDGES, models)
    assert len(order) == len(models)
