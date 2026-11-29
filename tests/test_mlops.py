from __future__ import annotations

from datetime import datetime, timezone

import numpy as np
import pytest

from farm_twin.calibration.promotion_gate import PromotionDecision
from farm_twin.mlops.conformal import split_conformal
from farm_twin.mlops.datasets import register_dataset
from farm_twin.mlops.feature_store import Feature, FeatureStore, leakage_test
from farm_twin.mlops.feedback import LearningLedger, attribute_error
from farm_twin.mlops.pipelines import run_pipeline
from farm_twin.mlops.registry import ModelRegistry


def test_dataset_hash_tracks_content_and_manifest_is_immutable(tmp_path) -> None:
    source = tmp_path / "observations.csv"
    source.write_text("season,yield\n2024,1\n", encoding="utf-8")
    first = register_dataset(source, {"source": "MEASURED"})
    assert first.version_id == first.content_sha256
    with pytest.raises(ValueError):
        register_dataset(source, {"source": "IMPORTED"})
    source.write_text("season,yield\n2024,2\n", encoding="utf-8")
    second = register_dataset(source, {"source": "MEASURED"})
    assert second.version_id != first.version_id


def test_feature_store_as_of_and_leakage_guard() -> None:
    store = FeatureStore()
    early = Feature("plot-1", "soil_moisture", 0.2, datetime(2024, 1, 1, tzinfo=timezone.utc))
    late = Feature("plot-1", "harvest_yield", 3.0, datetime(2024, 5, 1, tzinfo=timezone.utc))
    store.add(early)
    store.add(late)
    as_of = early.available_at
    assert store.get_features("plot-1", as_of) == [early]
    with pytest.raises(ValueError, match="Leakage"):
        leakage_test([late], as_of)


def test_model_registry_requires_promotion_gate_decision() -> None:
    registry = ModelRegistry()
    registry.register("m1")
    with pytest.raises(TypeError):
        registry.promote("m1", True)
    passing = PromotionDecision(True, ())
    registry.promote("m1", passing)
    registry.promote("m1", passing)
    assert registry.state("m1").value == "active"
    assert "promotion gate" in registry.updated_because("m1").lower()


def test_error_attribution_sums_and_learning_ledger_records_z_pit_coverage() -> None:
    parts = attribute_error(observed=12.0, predicted=10.0, weather_error=0.5, management_error=0.25)
    assert sum(parts.values()) == pytest.approx(2.0)
    ledger = LearningLedger()
    row = ledger.record(
        recommendation_id="r1", prediction_id="p1", intervention_id="i1", outcome_id="o1",
        observed=12.0, mean=10.0, sd=2.0, pit=0.73, lower90=7.0, upper90=13.0,
        attribution={"weather": 0.5, "management": 0.25, "model": 1.25},
    )
    assert row.z == pytest.approx(1.0) and row.in90 is True
    assert ledger.calibration_residuals == [1.25]


def test_split_conformal_uses_disjoint_seasons_and_heldout_coverage() -> None:
    rng = np.random.default_rng(41)
    calibration = {f"cal-{i}": np.abs(rng.normal(size=500)) for i in range(4)}
    heldout = {f"test-{i}": np.abs(rng.normal(size=300)) for i in range(2)}
    result = split_conformal(calibration, heldout, alpha=0.1)
    assert result.coverage is not None and 0.85 <= result.coverage <= 0.95
    with pytest.raises(ValueError, match="overlap"):
        split_conformal({"same": [1]}, {"same": [1]}, alpha=0.1)


def test_t1_residual_pipeline_refuses_below_explicit_d1_threshold() -> None:
    with pytest.raises(ValueError, match="plot-seasons"):
        run_pipeline("T1", n_plot_seasons=299, min_plot_seasons=300, skill_vs_best_baseline=-0.1)
    with pytest.raises(ValueError, match="best simpler baseline"):
        run_pipeline("T1", n_plot_seasons=300, min_plot_seasons=300, skill_vs_best_baseline=0.0)
    assert run_pipeline("T1", n_plot_seasons=300, min_plot_seasons=300, skill_vs_best_baseline=0.02)["status"] == "CANDIDATE"


def test_thin_pipeline_registry_calls_service() -> None:
    result = run_pipeline("T2", runner=lambda **kwargs: {"yield_gap": 0.4}, plot_id="p1")
    assert result["result"]["yield_gap"] == 0.4
