from __future__ import annotations

from datetime import date, datetime, timezone

import numpy as np
import pytest

from farm_twin.ml.counting import PlantCounter, gaussian_point_target, gaussian_density_loss, integrate_density_map
from farm_twin.ml.photo_protocol import PhotoMetadata, validate_photo_metadata
from farm_twin.ml.splits import split_by_date_field, assert_no_split_leakage
from farm_twin.ml.metrics import relative_count_error, emergence_error_pp
from farm_twin.ml.canopy import estimate_green_fraction
from farm_twin.ml.design_power import calculate_design_power


def test_point_target_density_integrates_and_loss() -> None:
    points = [(3.0, 4.0), (10.0, 9.0), (14.0, 14.0)]
    density = gaussian_point_target(points, (20, 20), sigma_px=1.0)
    assert integrate_density_map(density) == pytest.approx(3.0, abs=1e-8)
    assert gaussian_density_loss(density, density) == 0.0
    counter = PlantCounter()
    assert counter.predict_count(density) == pytest.approx(3.0)
    assert counter.training_status == "NOT RUN"


def test_photo_protocol_flags_missing_metadata_and_out_of_range_height() -> None:
    missing = validate_photo_metadata({})
    assert missing.valid is False and missing.flags
    good = PhotoMetadata(captured_at=datetime(2026, 11, 1, tzinfo=timezone.utc), field_id="F1", camera_height_m=1.1, row_marker_length_m=1.0)
    assert validate_photo_metadata(good.model_dump()).valid is True
    bad = {**good.model_dump(), "camera_height_m": 1.5}
    assert validate_photo_metadata(bad).valid is False


def test_date_and_field_blocking_prevents_leakage() -> None:
    records = [
        {"id": "a", "field_id": "F1", "date": date(2024, 1, 1)},
        {"id": "b", "field_id": "F2", "date": date(2024, 1, 1)},
        {"id": "c", "field_id": "F3", "date": date(2024, 2, 1)},
        {"id": "d", "field_id": "F4", "date": date(2024, 2, 1)},
    ]
    train, test = split_by_date_field(records, heldout_dates={date(2024, 2, 1)}, heldout_fields={"F3", "F4"})
    assert {row["id"] for row in train} == {"a", "b"}
    assert {row["id"] for row in test} == {"c", "d"}
    assert_no_split_leakage(train, test)


def test_count_metrics_and_canopy_observation_include_uncertainty() -> None:
    assert relative_count_error(90, 100) == pytest.approx(0.1)
    assert relative_count_error(1, 0) is None
    assert emergence_error_pp(80, 75) == pytest.approx(5.0)
    rgb = np.asarray([[[20, 100, 20], [100, 40, 30]], [[10, 90, 10], [80, 30, 20]]], dtype=np.uint8)
    obs = estimate_green_fraction(rgb, datetime(2024, 1, 1, tzinfo=timezone.utc))
    assert obs.value == pytest.approx(0.5)
    assert obs.sigma > 0 and obs.modality == "RGB" and obs.provenance == "ESTIMATED"
    assert obs.must_show is True and "canopy_rgb_unvalidated" in obs.flags


def test_power_design_golden_and_pseudoreplication_warning() -> None:
    design = calculate_design_power(cv=0.15, relative_effect=0.10, clustered=True, border_rows_excluded=2)
    assert design.n_per_arm == 36
    assert design.pseudoreplication_warning
    assert design.border_rows_excluded == 2
    assert design.preregistered is True
