"""tests/test_ingestion.py

Tests for Wave 2C Data Ingestion, Weather Providers, Soil Reports, and Sentinel-2
mixed-pixel policy:
- NASA POWER -999 -> MISSING provenance
- 10 m -> 2 m wind conversion (3.0 -> 2.24 m/s)
- 74 m^2 plot flagged sub-pixel (n_pure == 0), SCL keep {4,5,6}, BOA offset from metadata
- Soil report CSV ingestion + ClarificationRequest + USDA texture triangle
"""

from __future__ import annotations

from datetime import date
from typing import Any

import numpy as np
import pytest
from shapely.geometry import box

from farm_twin.core.provenance import ValueSource
from farm_twin.data.ingestion.soil_report import parse_csv, usda_texture_class
from farm_twin.data.providers.weather_providers import NasaPowerProvider, wind_10m_to_2m
from farm_twin.gis.sentinel import (
    cloud_mask,
    fcover_from_ndvi,
    indices,
    mixed_pixel_observation_hook,
    plot_stats,
    scale_reflectance,
)


def test_wind_10m_to_2m_conversion() -> None:
    """FAO-56 10 m -> 2 m wind conversion: 3.0 m/s -> 2.24 m/s."""
    assert wind_10m_to_2m(3.0) == pytest.approx(2.24, abs=0.01)


def test_nasa_power_minus999_to_missing(monkeypatch: pytest.MonkeyPatch) -> None:
    """NASA POWER -999 sentinel maps to MISSING provenance (not 0)."""

    class _FakeResp:
        def raise_for_status(self) -> None:
            return None

        def json(self) -> dict[str, Any]:
            return {
                "parameters": {
                    "T2M_MAX": {"units": "C"},
                    "T2M_MIN": {"units": "C"},
                    "PRECTOTCORR": {"units": "mm/day"},
                    "ALLSKY_SFC_SW_DWN": {"units": "MJ/m^2/day"},
                    "RH2M": {"units": "%"},
                    "WS10M": {"units": "m/s"},
                },
                "properties": {
                    "parameter": {
                        "T2M_MAX": {"20260101": 25.0, "20260102": -999.0},
                        "T2M_MIN": {"20260101": 10.0, "20260102": 11.0},
                        "PRECTOTCORR": {"20260101": 0.0, "20260102": 5.0},
                        "ALLSKY_SFC_SW_DWN": {"20260101": 18.0, "20260102": 17.5},
                        "RH2M": {"20260101": 45.0, "20260102": 50.0},
                        "WS10M": {"20260101": 3.0, "20260102": 3.0},
                    }
                },
            }

    monkeypatch.setattr("farm_twin.data.providers.weather_providers.httpx.get", lambda *a, **kw: _FakeResp())
    wf = NasaPowerProvider().fetch_daily(73.02, 26.24, date(2026, 1, 1), date(2026, 1, 2))
    assert len(wf.rows) == 2
    assert wf.rows[0]["u2_ms"] == pytest.approx(2.24, abs=0.01)
    assert wf.rows[1]["tmax_c"] is None
    assert wf.provenance["tmax_c"][1].prov.source == ValueSource.MISSING


def test_sentinel_scl_boa_indices_and_subpixel_74m2() -> None:
    """SCL keeps {4,5,6}, BOA offset applied from metadata, 74 m^2 plot flagged sub-pixel."""
    scl = np.array([0, 3, 4, 5, 6, 8, 9, 10])
    mask = cloud_mask(scl)
    assert mask.tolist() == [False, False, True, True, True, False, False, False]

    # BOA offset -1000 (processing baseline >= 04.00)
    dn = np.array([3000.0, 5000.0])
    refl = scale_reflectance(dn, quantification_value=10000.0, boa_add_offset=-1000.0)
    assert refl.tolist() == pytest.approx([0.2, 0.4])

    # Synthetic bands -> exact NDVI / EVI
    b02 = np.array([0.05])
    b03 = np.array([0.10])
    b04 = np.array([0.10])
    b08 = np.array([0.50])
    b11 = np.array([0.20])
    idx = indices(b02, b03, b04, b08, b11)
    assert idx["ndvi"][0] == pytest.approx((0.50 - 0.10) / (0.50 + 0.10))
    assert idx["evi"][0] == pytest.approx(2.5 * (0.50 - 0.10) / (0.50 + 6 * 0.10 - 7.5 * 0.05 + 1.0))
    assert 0.0 <= float(fcover_from_ndvi(float(idx["ndvi"][0]))) <= 1.0

    # 74.32 m^2 plot (e.g. 6.10 m x 12.18 m) intersecting 10m x 10m Sentinel-2 pixels -> n_pure == 0
    pixels = [box(0, 0, 10, 10), box(0, 10, 10, 20)]
    plot_74m2 = box(1.0, 2.0, 7.10, 14.184)  # ~74.3 m^2 spanning two 100 m^2 pixels
    stats = plot_stats(np.array([0.55, 0.65]), pixels, plot_74m2)
    assert stats["n_pure_pixels"] == 0
    assert stats["quality_flag"] == "sub_pixel_plot"

    hook = mixed_pixel_observation_hook(stats)
    assert hook["sub_pixel_plot"] is True
    assert hook["sigma"] > 0.05


def test_soil_report_csv_clarification_and_texture() -> None:
    """Soil report CSV ingestion extracts MEASURED observations, flags missing units, classifies texture."""
    csv_good = b"pH,EC (dS/m),OC\n7.8,1.2,0.5\n"
    res = parse_csv(
        csv_good,
        plot_id="plot-1",
        observed_at=date(2026, 1, 15),
        lab_name="JodhpurLab",
        depth_interval_m=(0.0, 0.3),
        units={"oc": "%"},
    )
    assert len(res.observations) == 3
    assert all(obs["value"].prov.source == ValueSource.MEASURED for obs in res.observations)

    csv_ambig = b"EC\n1.2\n"
    res_ambig = parse_csv(
        csv_ambig,
        plot_id="plot-1",
        observed_at=date(2026, 1, 15),
        lab_name="JodhpurLab",
        depth_interval_m=(0.0, 0.3),
    )
    assert any(c.field == "ec.unit" for c in res_ambig.clarifications)

    assert usda_texture_class(88.0, 4.0) == "sand"
    assert usda_texture_class(40.0, 20.0) == "loam"
    assert usda_texture_class(20.0, 50.0) == "clay"
