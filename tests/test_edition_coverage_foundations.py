"""Behavioral tests for previously unexercised finance and FarmState contracts."""

from __future__ import annotations

import asyncio
from datetime import date

import numpy as np
import pytest
from shapely.geometry import box

from farm_twin.core.errors import MissingDataError, RangeError, UnitError
from farm_twin.core.provenance import measured
from farm_twin.core.units import (
    convert,
    meq_per_L_from_mg_per_L,
    mm_over_area_to_m3,
    oc_percent_to_om_percent,
    ppm_to_kg_per_ha,
    to_canonical,
    validate_range,
)
from farm_twin.domain.farm_state import FarmState, PlotState, PropertyState
from farm_twin.domain.property_plot import Plot, Property
from farm_twin.domain.soil_state import SoilLayer, SoilState
from farm_twin.models.finance.cashflow import (
    apply_net_metering,
    cvar_lower_tail,
    equivalent_annual_annuity,
    evaluate_cashflows,
    lcoe,
    payback_year,
    risk_metrics,
)
from farm_twin.models.finance.water_energy_costs import irrigation_cost, pumping_energy_kwh_m3
from farm_twin.state.events import EventBus, EventScheduler, FarmEvent
from farm_twin.gis.terrain import fetch_dem, horn_slope_aspect, plot_terrain
from farm_twin.calibration.metrics import (
    bias,
    crps_ensemble,
    d_index,
    interval_coverage,
    kge,
    mae,
    nse,
    pinball_loss,
    pit_values,
    r2,
    rmse,
)
from farm_twin.models.solar.layout_sizing import electrical_sizing_issues, fit_rows, fixed_tilt_geometry, minimum_pitch_m
from farm_twin.uncertainty.propagation import (
    joint_runs,
    sample_parameters,
    sample_prices,
    summarize,
    variance_decomposition,
)
from farm_twin.uncertainty.weather_scenarios import (
    block_bootstrap,
    climate_shift,
    generate_parametric_weather,
    historical_replay,
)


def test_unit_conversions_and_range_errors_are_explicit() -> None:
    assert convert(800, "sqft", "m^2") == pytest.approx(74.322432)
    assert to_canonical(12, "%") == (0.12, "dimensionless")
    assert ppm_to_kg_per_ha(10, 1.4, 0.15) == pytest.approx(21)
    assert meq_per_L_from_mg_per_L("Ca", 40.08) == pytest.approx(2)
    assert oc_percent_to_om_percent(1) == pytest.approx(1.724)
    assert mm_over_area_to_m3(10, 100) == pytest.approx(1)
    assert validate_range("EC", 1.2) == pytest.approx(1.2)
    with pytest.raises(RangeError):
        validate_range("pH", 12)
    with pytest.raises(UnitError):
        convert(1, "kg", "dS/m")


def test_finance_metrics_and_missing_cost_inputs() -> None:
    assert payback_year([-100, 60, 60]) == pytest.approx(1 + 40 / 60)
    assert payback_year([-100, 20]) is None
    assert lcoe(100, [10, 10], [100, 100], 0) == pytest.approx(0.6)
    with pytest.raises(ValueError):
        lcoe(100, [1], [], 0.05)
    with pytest.raises(ValueError):
        lcoe(100, [1], [0], 0.05)
    assert equivalent_annual_annuity(120, 0, 4) == pytest.approx(30)
    assert cvar_lower_tail([-10, 0, 10, 20], 0.75) == pytest.approx(-10)
    risk = risk_metrics([-10, 0, 10])
    assert risk["mean_npv"] == pytest.approx(0)
    assert risk["probability_negative"] == pytest.approx(1 / 3)
    result = evaluate_cashflows([-100, 60, 60], 0.05)
    assert result.currency == "INR"
    assert result.kpis["npv_inr"] == pytest.approx(11.5646, abs=1e-3)
    with pytest.raises(ValueError):
        cvar_lower_tail([], 0.9)


def test_net_metering_credit_expiry_and_pumping_cost_provenance_boundary() -> None:
    result = apply_net_metering([0, 30], [100, 0], 8, 2, banking_months=2)
    assert result["bill_inr"] == pytest.approx(0)
    assert result["expired_export_kwh"] == pytest.approx(70)
    assert result["export_credit_inr"] == pytest.approx(140)
    assert pumping_energy_kwh_m3(30, 0.5) == pytest.approx(0.1635, rel=0.002)
    with pytest.raises(MissingDataError) as error:
        irrigation_cost(10, 100, 0.8, 0.1, None, 2)
    assert error.value.context["missing"] == ["tariff_inr_kwh"]
    cost = irrigation_cost(10, 100, 0.8, 0.1, 8, 2, available_m3=0.5)
    assert cost.volume_m3 == pytest.approx(0.5)
    assert cost.shortfall_m3 == pytest.approx(0.75)


def test_canonical_hash_orders_unordered_values() -> None:
    from farm_twin.core.ids import input_hash
    from farm_twin.domain.property_plot import LandUse

    assert input_hash({"uses": {LandUse.CROPLAND, LandUse.FALLOW}}) == input_hash(
        {"uses": frozenset([LandUse.FALLOW, LandUse.CROPLAND])}
    )
    assert input_hash({"uses": {"a", "b"}}) != input_hash({"uses": {"a", "c"}})


def test_soil_state_depth_accounting_and_farm_state_copy_diff_invariants() -> None:
    def q(value: float, unit: str):
        return measured(value, unit, method="fixture:hand-calculated")

    layer = SoilLayer(
        top_m=0,
        bottom_m=0.5,
        theta=q(0.2, "m3/m3"),
        theta_wp=q(0.1, "m3/m3"),
        theta_fc=q(0.3, "m3/m3"),
        theta_sat=q(0.4, "m3/m3"),
        rothc_pools_tC_ha={"HUM": q(10, "t/ha")},
    )
    soil = SoilState(layers=[layer])
    assert soil.total_available_water_mm(0.25) == pytest.approx(50)
    assert soil.depletion_mm(0.25) == pytest.approx(25)
    assert soil.soc_stock_tC_ha(0.25) == pytest.approx(5)
    assert soil.to_arrays()["theta"] == [0.2]

    prop = Property(id="p1", name="Pilot", country_iso="IN", reference_point=(73, 26), area_m2=10)
    plot = Plot(id="plot1", property_id="p1", name="A", geometry=box(73, 26, 73.001, 26.001), area_m2=8)
    state = FarmState(
        date=date(2026, 1, 1),
        property=PropertyState(),
        property_static=prop,
        plots={"plot1": PlotState(plot=plot, soil=soil)},
    )
    clone = state.snapshot()
    assert clone.hash() == state.hash()
    changed = clone.model_copy(update={"date": date(2026, 1, 2)})
    assert state.diff(changed)[0][0] == "date"
    state.validate_invariants()
    bad = layer.model_copy(update={"rothc_pools_tC_ha": {"HUM": q(-1, "t/ha")}})
    invalid = state.model_copy(update={"plots": {"plot1": PlotState(plot=plot, soil=SoilState(layers=[bad]))}})
    with pytest.raises(ValueError, match="negative soil carbon"):
        invalid.validate_invariants()


def test_terrain_plane_recovery_and_provider_boundary() -> None:
    y, x = np.mgrid[0:5, 0:5]
    dem = 100 + 0.1 * x + 0.2 * y
    slopes, aspects = horn_slope_aspect(dem, 1, 1)
    assert slopes == pytest.approx(np.full((3, 3), np.degrees(np.arctan(np.sqrt(0.05)))))
    summary = plot_terrain(dem, np.ones_like(dem, dtype=bool), dx_m=1, dy_m=1)
    assert summary["elevation_m"].value == pytest.approx(100.6)
    assert summary["elevation_m"].prov.method == "DEM_Horn_1981"
    assert len(aspects) == 3

    class Provider:
        def fetch_dem(self, bbox):
            return bbox

    assert fetch_dem(Provider(), (0, 0, 1, 1)) == (0, 0, 1, 1)
    with pytest.raises(NotImplementedError):
        fetch_dem(object(), (0, 0, 1, 1))


def test_event_bus_retries_failed_handler_and_scheduler_orders_by_plot() -> None:
    async def exercise() -> list[str]:
        bus = EventBus()
        seen: list[str] = []
        fail_once = {"value": True}

        async def handler(event: FarmEvent) -> None:
            if event.id == "retry" and fail_once["value"]:
                fail_once["value"] = False
                raise RuntimeError("transient")
            seen.append(event.id)

        bus.subscribe("observation", handler)
        event = FarmEvent("retry", "observation", {}, plot_id="a")
        with pytest.raises(RuntimeError):
            await bus.publish(event)
        await bus.publish(event)
        await EventScheduler(bus).dispatch(
            [
                FarmEvent("later", "observation", {}, created_at=event.created_at, plot_id="b"),
                FarmEvent("earlier", "observation", {}, created_at=event.created_at, plot_id="a"),
            ]
        )
        await bus.publish(event)
        return seen

    assert asyncio.run(exercise()) == ["retry", "earlier", "later"]


def test_calibration_scores_pairwise_missing_data_and_ensemble_metrics() -> None:
    obs = [1.0, 2.0, np.nan, 4.0]
    pred = [1.0, 3.0, 99.0, 5.0]
    assert rmse(obs, pred) == pytest.approx((np.sqrt(2 / 3), 3))
    assert mae(obs, pred) == pytest.approx((2 / 3, 3))
    assert bias(obs, pred) == pytest.approx((2 / 3, 3))
    assert nse([1, 2, 3], [1, 2, 3]) == pytest.approx((1, 3))
    assert np.isfinite(kge([1, 2, 3], [2, 3, 4])[0])
    assert d_index([1, 2, 3], [1, 2, 3]) == pytest.approx((1, 3))
    assert r2([1, 2, 3], [3, 2, 1]) == pytest.approx((1, 3))
    assert crps_ensemble([2.0], 5.0) == pytest.approx(3)
    assert interval_coverage([0, np.nan], [2, 1], [1, 0]) == pytest.approx((1, 1))
    assert pit_values([[0, 3], [2, 4], [3, 5]], [2, 4]) == pytest.approx([2 / 3, 2 / 3])
    assert pinball_loss([1, 2], [2, 2], 0.5) == pytest.approx((0.25, 2))
    with pytest.raises(ValueError):
        rmse([1], [1, 2])


def test_uncertainty_sampling_and_weather_scenario_reproducibility() -> None:
    rng = np.random.default_rng(123)
    draws = sample_parameters(np.array([[1.0, 2.0], [0.1, 1.0]]), 16, rng, np.array([False, True]))
    assert draws.shape == (16, 2)
    assert np.all((draws[:, 0] >= 1) & (draws[:, 0] <= 2))
    prices = sample_prices(np.array([10.0, 2.0]), np.eye(2), 12, np.random.default_rng(3))
    assert prices.shape == (12, 2) and np.all(prices >= 0)
    joint = joint_runs(lambda w, p, q: w + p + q, 2, 3, 4, np.random.default_rng(4))
    assert joint.shape == (6,)
    with pytest.raises(ValueError):
        joint_runs(lambda _w, _p, _q: 0, 3, 3, 1, np.random.default_rng(0), budget=8)
    summary = summarize(np.array([1, 2, 3, np.nan]), threshold=2.5)
    assert summary.mean == pytest.approx(2)
    assert summary.probability_below_threshold == pytest.approx(2 / 3)
    decomposed = variance_decomposition(np.array([[0, 1], [2, 3]], dtype=float))
    assert sum(decomposed[k] for k in ("weather", "parameter", "interaction_residual")) == pytest.approx(
        decomposed["total"]
    )

    historical = np.arange(24, dtype=float).reshape(2, 3, 4)
    replay = historical_replay(historical, ["Y1", "Y2"], ["tmax", "tmin", "rain", "rs"])
    assert replay.scenarios.shape == historical.shape
    boot = block_bootstrap(historical, ["Y1", "Y2"], ["tmax", "tmin", "rain", "rs"], 5, np.random.default_rng(2))
    assert boot.scenarios.shape == (5, 6, 4)
    shifted = climate_shift(historical, ["tmax", "tmin", "rain", "rs"], temperature_delta_c=2, rain_scale=0)
    assert shifted[0, 0, 0] == historical[0, 0, 0] + 2
    assert shifted[..., 2].sum() == 0
    monthly = {
        "p01": np.ones(12),
        "p11": np.ones(12),
        "gamma_shape": np.ones(12),
        "gamma_scale": np.ones(12),
        "means": np.tile([30.0, 20.0, 15.0], (12, 1)),
        "covariance": np.tile(np.eye(3)[None, :, :], (12, 1, 1)),
        "ar1": np.zeros(12),
    }
    generated = generate_parametric_weather(3, 30, monthly, np.random.default_rng(5), seed=5)
    assert generated.scenarios.shape == (3, 30, 4)
    assert np.all(generated.scenarios[..., 2] > 0)


def test_solar_layout_equations_and_installer_warnings() -> None:
    geometry = fixed_tilt_geometry(2, 20, 4)
    assert geometry["gcr"] == pytest.approx(0.5)
    assert minimum_pitch_m(2, 20, 25) == pytest.approx(3.35, abs=0.01)
    rows = fit_rows(box(0, 0, 10, 7.5), 90, 2, 2)
    assert rows["n_rows"] == 3
    assert fit_rows(box(0, 0, 1, 1), 90, 2, 2, edge_setback_m=1)["n_rows"] == 0
    issues = electrical_sizing_issues(50, 20, 10, 300, 400, temp_min_c=-10)
    assert "string Vmp outside inverter MPPT window" in issues
    with pytest.raises(ValueError):
        minimum_pitch_m(2, 20, 90)
