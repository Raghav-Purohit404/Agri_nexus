"""Contract checks over genuine provider responses captured from Jodhpur queries."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

from farm_twin.data.providers.soil_providers import SoilGridsProvider
from farm_twin.data.providers.weather_providers import NasaPowerProvider, OpenMeteoProvider

FIXTURE_DIR = Path(__file__).parent / "fixtures" / "providers" / "live_2026-11-30"


def _payload(name: str) -> dict:
    return json.loads((FIXTURE_DIR / f"{name}.json").read_text(encoding="utf-8"))


def test_live_open_meteo_response_parses_two_daily_rows() -> None:
    frame = OpenMeteoProvider()._frame(_payload("open_meteo"))
    assert len(frame.rows) == 2
    assert frame.rows[0]["date"] == date(2025, 1, 1)
    assert frame.rows[0]["tmax_c"] == 24.3
    assert frame.rows[0]["rs_mj_m2"] == 13.75
    assert "gridded_reanalysis" in frame.quality_flags


def test_live_nasa_power_response_parses_units_and_wind(monkeypatch) -> None:
    payload = _payload("nasa_power")

    class Response:
        def raise_for_status(self) -> None:
            return None

        def json(self) -> dict:
            return payload

    monkeypatch.setattr("farm_twin.data.providers.weather_providers.httpx.get", lambda *args, **kwargs: Response())
    frame = NasaPowerProvider().fetch_daily(73.0243, 26.2389, date(2025, 1, 1), date(2025, 1, 2))
    assert len(frame.rows) == 2
    assert frame.rows[0]["tmax_c"] == 28.6
    assert frame.rows[0]["u10_ms"] == 2.97
    assert frame.rows[0]["u2_ms"] > 0


def test_live_soilgrids_null_is_not_promoted_to_an_estimate() -> None:
    parsed = SoilGridsProvider().parse(_payload("soilgrids"))
    assert "clay" in parsed
    assert parsed["clay"] == []
