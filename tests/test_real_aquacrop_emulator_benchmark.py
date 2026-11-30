"""Tests for the reproducible real AquaCrop emulator benchmark helpers."""
import numpy as np
import pandas as pd

from experiments.benchmark_real_aquacrop_emulator import (
    build_scenario_design,
    season_features,
)


def test_real_benchmark_design_is_seeded_and_within_crop_bounds():
    first = build_scenario_design(8, seed=42)
    second = build_scenario_design(8, seed=42)
    assert np.array_equal(first, second)
    assert first.shape == (8, 3)
    assert np.all((first[:, 0] >= 0.90) & (first[:, 0] <= 0.99))
    assert np.all((first[:, 1] >= 12.0) & (first[:, 1] <= 18.0))
    assert np.all((first[:, 2] >= 0.005) & (first[:, 2] <= 0.010))


def test_season_features_use_only_the_selected_seasons_daily_forcing():
    weather = pd.DataFrame({
        "date": pd.to_datetime(["2000-10-01", "2000-10-02", "2001-10-01"]),
        "tmin_c": [10.0, 12.0, 30.0],
        "tmax_c": [20.0, 24.0, 40.0],
        "rain_mm": [1.0, 2.0, 100.0],
        "et0_mm": [3.0, 4.0, 50.0],
    })
    result = season_features(weather, ["2000-10-01", "2000-10-02"])
    assert result == (3.0, 7.0, 16.5)
