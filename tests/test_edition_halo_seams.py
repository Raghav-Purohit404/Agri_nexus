"""Tests for non-HALO integration seams; no HALO implementation is imported."""

from __future__ import annotations

from datetime import date, datetime, timezone
import json
from pathlib import Path
from uuid import uuid4

import pandas as pd
import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

from farm_twin.core.config import Settings
from farm_twin.db.models import ObservationORM, PlotORM, PropertyORM, VariableDefORM
from farm_twin.gis.sentinel import mixed_pixel_observation_hook, plot_stats
from farm_twin.models.crop.engine import AquaCropOSPyEngine
from farm_twin.models.soil.water_balance import WaterColumn, WaterLayer


def test_observation_store_returns_value_sigma_modality_time_and_provenance_from_postgis() -> None:
    from farm_twin.db.repositories import ObservationStore

    url = Settings().db.url
    try:
        engine = create_engine(url, connect_args={"connect_timeout": 1})
        with engine.connect() as connection:
            assert connection.execute(text("SELECT PostGIS_Version()")).scalar()
    except Exception as exc:
        pytest.skip(f"requires the real PostGIS service: {exc}")
    property_id, plot_id = uuid4(), uuid4()
    code = f"obs_{uuid4().hex}"
    measured_at = datetime(2026, 4, 2, 9, tzinfo=timezone.utc)
    try:
        with Session(engine) as session:
            session.add(PropertyORM(id=property_id, name="observation-seam", country_iso="IN", local_epsg=32643))
            session.flush()
            session.add(
                PlotORM(
                    id=plot_id,
                    property_id=property_id,
                    name="observation-seam-plot",
                    eligible_uses=["CROPLAND"],
                    land_use="CROPLAND",
                    area_m2=10,
                )
            )
            session.add(VariableDefORM(code=code, canonical_unit="m3/m3", domain="soil_moisture"))
            session.flush()
            session.add(
                ObservationORM(
                    id=uuid4(),
                    plot_id=plot_id,
                    property_id=property_id,
                    variable=code,
                    observed_at=measured_at,
                    value=0.21,
                    unit="m3/m3",
                    source="MEASURED",
                    method="TDR probe",
                    uncertainty_sd=0.015,
                    quality_flags=["reviewed"],
                )
            )
            session.flush()
            records = ObservationStore(session).series(
                str(plot_id), measured_at.replace(hour=0), measured_at.replace(hour=23)
            )
            assert len(records) == 1
            observation = records[0]
            assert observation.value.value == pytest.approx(0.21)
            assert observation.value.prov.source.value == "MEASURED"
            assert observation.value.prov.method == "TDR probe"
            assert observation.value.prov.uncertainty.sd == pytest.approx(0.015)
            assert observation.modality == code
            assert observation.observed_at == measured_at
            session.rollback()
    finally:
        engine.dispose()


def test_reference_crop_engine_preserves_parameter_draws_without_collapsing_outputs() -> None:
    golden = Path(__file__).parent / "golden"
    weather = pd.read_csv(golden / "tunis_climate.csv").rename(
        columns={"Date": "date", "MinTemp": "tmin_c", "MaxTemp": "tmax_c", "Precipitation": "rain_mm", "ReferenceET": "et0_mm"}
    )
    weather = weather[(pd.to_datetime(weather.date) >= "1979-10-01") & (pd.to_datetime(weather.date) <= "1980-05-30")]
    raw = json.loads((golden / "wheat_params.json").read_text(encoding="utf-8"))
    crop = {key: value for key, value in raw.items() if isinstance(value, (int, float)) and value != -9}
    crop["crop_id"] = "wheat"
    soil = WaterColumn(
        rew_mm=7,
        layers=[
            WaterLayer(
                top_m=i * 0.2,
                bottom_m=(i + 1) * 0.2,
                theta=0.22,
                theta_dry=0.05,
                theta_wp=0.1,
                theta_fc=0.22,
                theta_sat=0.41,
                ksat_mm_day=1200,
                tau=0.78,
            )
            for i in range(10)
        ],
    )
    result = AquaCropOSPyEngine().run_season(
        weather,
        crop,
        soil,
        date(1979, 10, 15),
        irrigation_policy={"mode": "RAINFED", "curve_number": 46},
        simulation_start_date=date(1979, 10, 1),
        simulation_end_date=date(1980, 5, 30),
        param_draws=[{"HI0": 0.40}, {"HI0": 0.50}],
    )
    assert {row["parameter_draw_index"] for row in result.seasons} == {0, 1}
    assert result.seasons[0]["dry_yield_t_ha"] != result.seasons[1]["dry_yield_t_ha"]
    assert result.provenance["draw_count"] == 2


def test_sentinel_subpixel_hook_carries_uncertainty_into_observation_contract() -> None:
    stats = plot_stats(
        values=__import__("numpy").array([0.2]),
        pixel_geometries=[__import__("shapely.geometry", fromlist=["box"]).box(0, 0, 10, 10)],
        polygon=__import__("shapely.geometry", fromlist=["box"]).box(1, 1, 9, 9),
    )
    hook = mixed_pixel_observation_hook(stats)
    assert hook["sub_pixel_plot"] is True
    assert hook["sigma"] == pytest.approx(0.125)
    assert hook["n_pure_pixels"] == 0
