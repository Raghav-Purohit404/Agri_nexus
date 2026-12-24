"""Integrity checks for the locally archived public regional datasets."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pandas as pd

DATA = Path(__file__).parents[1] / "data" / "public_training"


def test_nasa_power_archive_is_complete_and_missing_values_remain_null() -> None:
    csv_path = DATA / "nasa_power_jodhpur_daily_1981_2024.csv"
    metadata = json.loads((DATA / "nasa_power_jodhpur_daily_1981_2024.provenance.json").read_text(encoding="utf-8"))
    frame = pd.read_csv(csv_path)

    assert len(frame) == metadata["record_count"] == 16_071
    assert frame["date"].iloc[0] == "1981-01-01"
    assert frame["date"].iloc[-1] == "2024-12-31"
    assert frame["rs_mj_m2_day"].isna().sum() == 1_095
    assert frame.loc[frame["date"].str.startswith("1981"), "rs_mj_m2_day"].isna().all()
    assert hashlib.sha256(csv_path.read_bytes()).hexdigest() == metadata["normalized_csv_sha256"]


def test_public_apy_archive_and_jodhpur_subset_have_provenance() -> None:
    parquet = DATA / "india_district_crop_apy_1997_2021.parquet"
    metadata = json.loads((DATA / "india_district_crop_apy_1997_2021.provenance.json").read_text(encoding="utf-8"))
    frame = pd.read_parquet(parquet)
    jodhpur = pd.read_csv(DATA / "jodhpur_wheat_rabi_district_yield_1997_2021.csv")

    assert len(frame) == metadata["record_count"] == 345_375
    assert len(jodhpur) == 23
    assert jodhpur["crop_year"].iloc[0] == "1997-98"
    assert jodhpur["crop_year"].iloc[-1] == "2019-20"
    assert jodhpur["yield_per_unit"].notna().all()
    assert jodhpur["district_raw"].str.casefold().eq("jodhpur").all()
    assert jodhpur["state_name"].str.casefold().eq("rajasthan").all()
    assert jodhpur["crop"].str.casefold().eq("wheat").all()


def test_public_data_metadata_marks_regional_not_pilot_evidence() -> None:
    weather = json.loads((DATA / "nasa_power_jodhpur_daily_1981_2024.provenance.json").read_text(encoding="utf-8"))
    apy = json.loads((DATA / "india_district_crop_apy_1997_2021.provenance.json").read_text(encoding="utf-8"))

    assert weather["provenance"] == "IMPORTED, gridded_reanalysis"
    assert "not a plot" in weather["source_spatial_resolution_note"].lower()
    assert apy["provenance"] == "IMPORTED, administrative aggregate"
    assert "never a plot observation" in apy["caveat"].lower()
