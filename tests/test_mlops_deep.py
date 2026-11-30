"""Branch and contract coverage for MLOps pipeline routing and registry state."""
from uuid import uuid4

import numpy as np
import pytest

from farm_twin.calibration.promotion_gate import PromotionDecision
from farm_twin.emulator.fast_twin import FastTwinEmulator
from farm_twin.mlops.pipelines import _hash_value, register_pipeline, run_pipeline
from farm_twin.mlops.registry import ModelRegistry, ModelState


def _fitted_emulator() -> FastTwinEmulator:
    X = np.linspace(0.0, 1.0, 24).reshape(-1, 1)
    y = 2.0 * X[:, 0] + 1.0
    seasons = np.repeat(np.arange(4), 6)
    return FastTwinEmulator(n_estimators=4, seed=11).fit_season_blocked(X, y, seasons, {3})


def test_t13_pipeline_runs_emulator_and_requires_full_simulator_out_of_range() -> None:
    emulator = _fitted_emulator()
    inside = run_pipeline("T13", emulator=emulator, batch=np.array([[0.4]]))
    assert inside["pipeline"] == "T13"
    assert inside["used_full_simulator_fallback"] is False
    assert inside["data_hash"] == _hash_value(np.array([[0.4]]))
    assert inside["prediction"].shape == (1,)

    with pytest.raises(ValueError, match="requires the full-simulator fallback"):
        run_pipeline("T13", emulator=emulator, batch=np.array([[2.0]]))
    fallback = run_pipeline(
        "T13", emulator=emulator, batch=np.array([[2.0]]),
        full_simulator=lambda values: values[:, 0] * 3.0,
    )
    assert fallback["used_full_simulator_fallback"] is True
    assert fallback["prediction"].tolist() == [6.0]
    assert fallback["interval"] is None


def test_named_model_pipelines_require_and_call_tested_runners() -> None:
    for name in ("T2", "T5"):
        with pytest.raises(ValueError, match="requires an injected tested model service"):
            run_pipeline(name, feature=3)
        result = run_pipeline(name, runner=lambda **kwargs: {"value": kwargs["feature"]}, feature=3)
        assert result["pipeline"] == name
        assert result["result"] == {"value": 3}
        assert len(result["data_hash"]) == 64


def test_custom_pipeline_registration_guards_and_versioned_result() -> None:
    name = f"test-{uuid4()}"
    with pytest.raises(ValueError, match="version hash"):
        register_pipeline(f"{name}-empty", lambda **_: None, "")
    with pytest.raises(ValueError, match="already registered"):
        register_pipeline("T13", lambda **_: None, "v1")
    register_pipeline(name, lambda **kwargs: kwargs["value"] + 1, "runner-v1")
    with pytest.raises(ValueError, match="already registered"):
        register_pipeline(name, lambda **_: None, "runner-v2")
    result = run_pipeline(name, value=4)
    assert result["version_hash"] == "runner-v1"
    assert result["result"] == 5
    assert len(result["data_hash"]) == 64
    with pytest.raises(KeyError, match="unknown MLOps pipeline"):
        run_pipeline(f"unknown-{uuid4()}")


def test_mlop_hash_is_mapping_order_independent_and_array_content_sensitive() -> None:
    assert _hash_value({"a": 1, "b": [2, 3]}) == _hash_value({"b": [2, 3], "a": 1})
    assert _hash_value(np.array([1, 2])) != _hash_value(np.array([1, 3]))


def test_registry_rejected_candidate_cannot_be_retired_or_promoted() -> None:
    registry = ModelRegistry()
    registry.register("candidate")
    rejected = PromotionDecision(False, ("coverage failed",))
    with pytest.raises(ValueError, match="rejected the candidate"):
        registry.promote("candidate", rejected)
    assert registry.state("candidate") is ModelState.REJECTED
    assert "coverage failed" in registry.updated_because("candidate")
    with pytest.raises(ValueError, match="only active models"):
        registry.retire("candidate")
    with pytest.raises(ValueError, match="Cannot promote"):
        registry.promote("candidate", PromotionDecision(True, ()))
    with pytest.raises(KeyError, match="not known"):
        registry.state("missing")
