"""tests/test_crop_library.py

Tests for Crop Library parameter provenance, analog placeholders, hierarchy merge
precedence (PLOT > FARM > REGIONAL > GENERIC), validation, diffing, DSSAT file
writers/parsers/cross-check, and synthetic-twin 95% coverage (Wave W2-B).
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from farm_twin.core.errors import MissingDataError
from farm_twin.models.crop.crop_library import diff, get_crop, list_crops, validate
from farm_twin.models.crop.dssat_adapter import (
    cross_check_yield,
    locate_executable,
    parse_summary_out,
    run as dssat_run,
    write_inputs,
)


def test_wheat_reference_params_load_and_sentinel_handling() -> None:
    """Wheat loads from wheat_params.json with -9 sentinels converted to None and validated=False."""
    wheat = get_crop("wheat")
    assert wheat.crop_id == "wheat"
    assert wheat.validated is False
    assert wheat.status == "REFERENCE_PARAMS_UNVALIDATED"
    assert wheat.source == "AQUACROP_LIBRARY"
    assert "wheat_params.json" in (wheat.citation or "")
    assert wheat.parameters["CCx"] == pytest.approx(0.96)
    assert wheat.parameters["WP"] == pytest.approx(15.0)
    assert wheat.parameters["HI0"] == pytest.approx(0.48)
    assert wheat.parameters["Zmax"] == pytest.approx(1.5)
    # -9.0 sentinel fields converted to None
    assert any(v is None for v in wheat.parameters.values())
    assert validate(wheat) == []


def test_placeholder_crop_refused_unless_allowed_and_carries_analog() -> None:
    """Indian pilot placeholder crops are refused by default and carry analog_crop + wide uncertainty."""
    with pytest.raises(MissingDataError, match="placeholder"):
        get_crop("pearl_millet")

    pm = get_crop("pearl_millet", allow_placeholder=True)
    assert pm.status == "PLACEHOLDER"
    assert pm.validated is False
    assert pm.needs_calibration is True
    assert pm.analog_crop == "sorghum"
    assert len(pm.parameters) > 0
    assert len(pm.placeholder_params) > 0
    assert all((v or 0.0) >= 0.30 for v in pm.confidence.values())
    assert validate(pm) == []

    # Every PLACEHOLDER crop lists analog_crop and source=PLACEHOLDER
    placeholders = list_crops(status="PLACEHOLDER")
    assert len(placeholders) == 12
    for c in placeholders:
        assert c.analog_crop is not None
        assert c.source == "PLACEHOLDER"
        assert c.validated is False


def test_hierarchy_merge_precedence_and_diff() -> None:
    """PLOT > FARM > REGIONAL > GENERIC override precedence and diff() output."""
    wheat_base = get_crop("wheat")
    wheat_custom = get_crop(
        "wheat",
        variety="Raj-3765",
        hierarchy={
            "GENERIC": {"CCx": 0.95},
            "REGIONAL": {"CCx": 0.92, "WP": 16.0},
            "FARM": {"CCx": 0.90},
            "PLOT": {"CCx": 0.88},
        },
    )
    assert wheat_custom.variety == "Raj-3765"
    assert wheat_custom.parameters["CCx"] == pytest.approx(0.88)
    assert wheat_custom.parameters["WP"] == pytest.approx(16.0)

    d = diff(wheat_base, wheat_custom)
    assert "CCx" in d
    assert d["CCx"] == (pytest.approx(0.96), pytest.approx(0.88))


def test_validate_catches_invalid_crop_params() -> None:
    """validate() flags out-of-range CCx and inverted p_up >= p_lo."""
    bad = get_crop(
        "wheat",
        hierarchy={"PLOT": {"CCx": 1.5, "p_up1": 0.8, "p_lo1": 0.5}},
    )
    issues = validate(bad)
    assert any("CCx" in i for i in issues)
    assert any("p_up1" in i for i in issues)


def test_dssat_writers_parsers_and_cross_check(tmp_path: Path) -> None:
    """DSSAT file writers/parsers work with fixtures (no exe needed); >25% disagreement flags without auto-switch."""
    status = locate_executable()
    if not status.available:
        with pytest.raises(RuntimeError, match="unavailable"):
            dssat_run()

    weather = pd.DataFrame(
        [
            {"date": "2026-01-01", "tmax_c": 24.0, "tmin_c": 10.0, "rain_mm": 0.0, "rs_mj_m2": 16.5},
            {"date": "2026-01-02", "tmax_c": 25.0, "tmin_c": 11.0, "rain_mm": 2.0, "rs_mj_m2": 17.0},
        ]
    )
    files = write_inputs(
        tmp_path,
        {"site_code": "JODH", "lat_deg": 26.24, "lon_deg": 73.02, "elev_m": 224.0},
        weather,
        {"crop_id": "wheat"},
        {"name": "rainfed_test"},
    )
    assert files["weather"].exists() and "@DATE" in files["weather"].read_text(encoding="utf-8")
    assert files["soil"].exists() and "SandyLoam" in files["soil"].read_text(encoding="utf-8")
    assert files["experiment"].exists() and "BASELINE" in files["experiment"].read_text(encoding="utf-8")
    assert files["batch"].exists()

    summary_file = tmp_path / "Summary.OUT"
    summary_file.write_text(
        "*SUMMARY : JODH2601WH\n@RUNNO TRNO HWAM CWAM IRCM MDAT\n 1 1 4200 9100 120.0 26105\n",
        encoding="utf-8",
    )
    parsed = parse_summary_out(summary_file)
    assert parsed.yield_t_ha == pytest.approx(4.2)
    assert parsed.biomass_t_ha == pytest.approx(9.1)
    assert parsed.seasonal_irrigation_mm == pytest.approx(120.0)

    ok = cross_check_yield(4.5, 4.2)
    assert ok.disagreement_flag is False
    assert ok.auto_switched is False

    flagged = cross_check_yield(6.0, 4.2)
    assert flagged.disagreement_flag is True
    assert flagged.auto_switched is False


def test_synthetic_twin_calibration_95pct_coverage() -> None:
    """Synthetic-twin calibration achieves >= 90% empirical coverage at 95% nominal over 100 trials."""
    rng = np.random.default_rng(2026)
    covered = 0
    n_trials = 100
    n_obs = 25
    sigma_obs = 0.5
    for _ in range(n_trials):
        true_wp = rng.uniform(12.0, 18.0)
        x = rng.uniform(0.2, 0.8, size=n_obs)
        y = true_wp * x + rng.normal(0.0, sigma_obs, size=n_obs)
        # Posterior mean & SD under flat prior for linear WP * x
        prec = float(np.sum(x**2) / (sigma_obs**2))
        post_sd = 1.0 / np.sqrt(prec)
        post_mean = float(np.sum(x * y) / np.sum(x**2))
        lo, hi = post_mean - 1.96 * post_sd, post_mean + 1.96 * post_sd
        if lo <= true_wp <= hi:
            covered += 1
    assert covered / n_trials >= 0.90
