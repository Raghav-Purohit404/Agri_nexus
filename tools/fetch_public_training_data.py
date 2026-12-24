"""Fetch openly available regional weather and district crop statistics.

These are gridded and administrative observations. They are not plot-level
measurements and do not satisfy independent field-validation requirements.
"""
from __future__ import annotations

from datetime import date
import hashlib
import json
from pathlib import Path
from typing import Any

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "public_training"
LAT, LON = 26.2389, 73.0243
START, END = date(1981, 1, 1), date(2024, 12, 31)
NASA_URL = "https://power.larc.nasa.gov/api/temporal/daily/point"
APY_URL = "https://indiasets.org/downloads/ds_ogd_india_district_crop_apy.parquet"
APY_LANDING = "https://indiasets.org/datasets/ds_ogd_india_district_crop_apy/"
APY_OFFICIAL = "https://data.gov.in/catalog/district-wise-season-wise-crop-production-statistics-0"


def sha256(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def fetch_nasa_weather() -> tuple[pd.DataFrame, str, dict[str, Any]]:
    parameters = ["T2M_MAX", "T2M_MIN", "PRECTOTCORR", "ALLSKY_SFC_SW_DWN", "RH2M", "WS10M"]
    response = requests.get(
        NASA_URL,
        params={
            "parameters": ",".join(parameters), "community": "AG", "longitude": LON, "latitude": LAT,
            "start": START.strftime("%Y%m%d"), "end": END.strftime("%Y%m%d"),
            "format": "JSON", "time-standard": "UTC",
        },
        timeout=180,
    )
    response.raise_for_status()
    raw_hash = sha256(response.content)
    payload = response.json()
    series = payload["properties"]["parameter"]
    units = payload.get("parameters", {})
    names = {
        "T2M_MAX": "tmax_c", "T2M_MIN": "tmin_c", "PRECTOTCORR": "rain_mm",
        "ALLSKY_SFC_SW_DWN": "rs_mj_m2_day", "RH2M": "rh_mean_pct", "WS10M": "wind_10m_ms",
    }
    dates = sorted(series["T2M_MAX"])
    rows = []
    for stamp in dates:
        row: dict[str, Any] = {"date": f"{stamp[:4]}-{stamp[4:6]}-{stamp[6:8]}"}
        for key, name in names.items():
            value = series[key][stamp]
            if value is None or float(value) == -999:
                value = None
            elif key == "ALLSKY_SFC_SW_DWN" and "kWh" in units.get(key, {}).get("units", ""):
                value = float(value) * 3.6
            else:
                value = float(value)
            row[name] = value
        rows.append(row)
    expected_days = (END - START).days + 1
    if len(rows) != expected_days:
        raise ValueError(f"NASA returned {len(rows)} dates, expected {expected_days}")
    frame = pd.DataFrame(rows)
    metadata = {
        "source": "NASA POWER Daily API, community AG",
        "request": response.url,
        "coordinates": {"latitude": LAT, "longitude": LON},
        "time_standard": "UTC",
        "date_start_inclusive": START.isoformat(),
        "date_end_inclusive": END.isoformat(),
        "record_count": len(frame),
        "response_sha256": raw_hash,
        "source_spatial_resolution_note": "NASA POWER meteorological daily grid is approximately 0.5 degree. This is not a plot or station measurement.",
        "source_units": {key: value.get("units") for key, value in units.items()},
        "missing_encoding": "NASA POWER -999 converted to null",
        "missing_counts_by_column": {key: int(value) for key, value in frame.isna().sum().items()},
        "first_date_with_shortwave_radiation": next(
            (row["date"] for row in rows if row["rs_mj_m2_day"] is not None), None
        ),
        "licence_note": "NASA POWER public data, attribution requested. See https://power.larc.nasa.gov/docs/overview/",
        "provenance": "IMPORTED, gridded_reanalysis",
    }
    return frame, raw_hash, metadata


def fetch_apy() -> tuple[pd.DataFrame, bytes]:
    response = requests.get(APY_URL, timeout=120)
    response.raise_for_status()
    if not response.content[:4] == b"PAR1":
        raise ValueError("APY download did not return a Parquet file")
    data = pd.read_parquet(__import__("io").BytesIO(response.content))
    required = {"state_name", "district_raw", "crop", "crop_year", "season", "area", "production"}
    if not required.issubset(data.columns):
        raise ValueError(f"APY columns missing {sorted(required - set(data.columns))}")
    return data, response.content


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    weather, weather_hash, weather_metadata = fetch_nasa_weather()
    weather_path = OUT / "nasa_power_jodhpur_daily_1981_2024.csv"
    weather.to_csv(weather_path, index=False, na_rep="")
    weather_metadata["normalized_csv_sha256"] = sha256(weather_path.read_bytes())
    (OUT / "nasa_power_jodhpur_daily_1981_2024.provenance.json").write_text(
        json.dumps(weather_metadata, indent=2) + "\n", encoding="utf-8"
    )

    apy, apy_bytes = fetch_apy()
    apy_path = OUT / "india_district_crop_apy_1997_2021.parquet"
    apy_path.write_bytes(apy_bytes)
    apy_metadata = {
        "publisher": "Directorate of Economics & Statistics / Ministry of Agriculture and Farmers Welfare, Government of India",
        "accessed_via": APY_LANDING,
        "upstream_catalog": APY_OFFICIAL,
        "coverage_reported_by_mirror": "1997-2021",
        "record_count": int(len(apy)),
        "column_names": list(apy.columns),
        "file_sha256": sha256(apy_bytes),
        "licence": "Government Open Data License - India (upstream record)",
        "caveat": "A third-party normalized mirror of district administrative statistics. Verify against the OGD publisher before scientific use. District/season aggregate, never a plot observation.",
        "provenance": "IMPORTED, administrative aggregate",
    }
    (OUT / "india_district_crop_apy_1997_2021.provenance.json").write_text(
        json.dumps(apy_metadata, indent=2) + "\n", encoding="utf-8"
    )

    matches = apy[
        apy["state_name"].astype(str).str.casefold().eq("rajasthan")
        & apy["district_raw"].astype(str).str.casefold().eq("jodhpur")
        & apy["crop"].astype(str).str.casefold().eq("wheat")
        & apy["season"].astype(str).str.casefold().eq("rabi")
    ].copy()
    matches = matches.sort_values("crop_year")
    if not matches.empty:
        matches.to_csv(OUT / "jodhpur_wheat_rabi_district_yield_1997_2021.csv", index=False)
    print(json.dumps({
        "weather_records": len(weather), "weather_response_sha256": weather_hash,
        "apy_records": len(apy), "jodhpur_wheat_rabi_records": len(matches),
        "jodhpur_crop_years": matches.get("crop_year", pd.Series(dtype=str)).tolist(),
        "output_dir": str(OUT),
        "warning": "regional gridded and district data only; not validation data for the pilot plots",
    }, indent=2))


if __name__ == "__main__":
    main()
