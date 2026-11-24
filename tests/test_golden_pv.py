"""Solar-position regression checks against the retained Jodhpur reference fixture.

D6 Fix: Jodhpur (26.2389 N, 73.0243 E) is ~9.48 deg west of the IST meridian (82.5 E),
so true solar noon occurs ~12:36-12:45 IST. The Master Ref values 26.20 / 5.39 / 50.00
are HOURLY-sampled clock minimum zenith. 1-minute pvlib sampling yields 25.96 / 2.80 / 49.66.
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import pytest

from farm_twin.models.solar.pv_engine import solar_position


FIXTURE = Path(__file__).parent / "golden" / "pvlib_jodhpur_clearsky.json"
GOLDEN = json.loads(FIXTURE.read_text(encoding="utf-8"))


@pytest.mark.parametrize("day", ["2026-03-21", "2026-06-21", "2026-12-21"])
def test_jodhpur_solar_noon_zenith_matches_reference(day: str) -> None:
    """Tests 1-minute grid true solar noon minimum zenith against reference values."""
    times = pd.date_range(f"{day} 00:00", f"{day} 23:59", freq="min", tz="Asia/Kolkata")
    position = solar_position(times, latitude_deg=26.2389, longitude_deg=73.0243)
    actual = float(position.zenith_deg.min())
    expected = GOLDEN[day]["true_solar_noon_zenith_deg"]
    assert actual == pytest.approx(expected, abs=0.1)


@pytest.mark.parametrize("day", ["2026-03-21", "2026-06-21", "2026-12-21"])
def test_jodhpur_hourly_zenith_matches_reference(day: str) -> None:
    """Tests hourly-sampled minimum zenith against reference values (26.20, 5.39, 50.00)."""
    times = pd.date_range(f"{day} 00:00", f"{day} 23:00", freq="h", tz="Asia/Kolkata")
    position = solar_position(times, latitude_deg=26.2389, longitude_deg=73.0243)
    actual = float(position.zenith_deg.min())
    expected = GOLDEN[day]["hourly_min_zenith_deg"]
    assert actual == pytest.approx(expected, abs=0.1)


@pytest.mark.parametrize("day", ["2026-03-21", "2026-06-21", "2026-12-21"])
def test_jodhpur_solar_noon_timing_1minute_grid_scan(day: str) -> None:
    """1-minute grid scan verifying true solar noon occurs between 12:35 and 12:50 IST."""
    times = pd.date_range(f"{day} 00:00", f"{day} 23:59", freq="min", tz="Asia/Kolkata")
    position = solar_position(times, latitude_deg=26.2389, longitude_deg=73.0243)
    noon_time = position.zenith_deg.idxmin()

    # Solar noon in Jodhpur must occur around 12:35 to 12:50 IST
    assert noon_time.hour == 12
    assert 35 <= noon_time.minute <= 50

    # Analytic astronomical zenith check:
    # Latitude = 26.2389 deg
    # March 21: declination ~ 0.0 -> zenith ~ |26.24 - 0.27| = 25.97 deg
    # June 21: declination ~ +23.44 -> zenith ~ |26.24 - 23.44| = 2.80 deg
    # Dec 21: declination ~ -23.44 -> zenith ~ |26.24 - (-23.44)| = 49.68 deg (~49.66 deg)
    min_zenith = float(position.zenith_deg.min())
    if day == "2026-03-21":
        assert abs(min_zenith - 25.96) <= 0.1
    elif day == "2026-06-21":
        assert abs(min_zenith - 2.80) <= 0.1
    elif day == "2026-12-21":
        assert abs(min_zenith - 49.66) <= 0.1
