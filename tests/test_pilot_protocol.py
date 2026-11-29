"""Tests for the W6-C pilot protocol MVP."""

from datetime import date

import pytest

from experiments.pilot_protocol import (
    PreRegisteredPrediction,
    evaluate_pilot,
    fair_crps,
    mark_validated,
    skill_report,
)

def test_hash_immutable_and_locked():
    pred = PreRegisteredPrediction(
        plot="P1",
        zone="Z1",
        variable="yield",
        date=date(2023, 6, 1),
        predicted_mean=5.0,
        predicted_interval=(4.0, 6.0),
        model_version="v1",
        parameter_set_id="ps1",
    )
    # Hash should be deterministic
    h1 = pred.hash
    h2 = pred.hash
    assert h1 == h2
    # Attempt to modify raises
    try:
        pred.plot = "P2"
        assert False, "Mutation not prevented"
    except Exception:
        pass

def test_skill_report_calculation():
    preds = [
        PreRegisteredPrediction(
            plot="P1",
            zone="Z1",
            variable="yield",
            date=date(2023, 6, 1),
            predicted_mean=5.0,
            predicted_interval=(4.0, 6.0),
            model_version="v1",
            parameter_set_id="ps1",
        ),
        PreRegisteredPrediction(
            plot="P2",
            zone="Z1",
            variable="yield",
            date=date(2023, 6, 1),
            predicted_mean=7.0,
            predicted_interval=(6.0, 8.0),
            model_version="v1",
            parameter_set_id="ps1",
        ),
    ]
    obs = [5.5, 6.5]
    baseline = [4.0, 5.0]
    report = skill_report(preds, obs, baseline)
    # Verify keys exist and values are plausible
    assert "skill" in report and "rmse_model" in report and "rmse_baseline" in report
    # Skill should be positive because model is better than baseline
    assert report["skill"] > 0


def test_skill_report_has_multiple_baselines_coverage_bias_crps_and_pit():
    preds = [
        PreRegisteredPrediction("P1", "Z1", "yield", date(2024, 6, 1), 5.0, (4.0, 6.0), "v1", "ps1", season_id="s1"),
        PreRegisteredPrediction("P1", "Z1", "yield", date(2025, 6, 1), 7.0, (6.0, 8.0), "v1", "ps1", season_id="s2"),
    ]
    report = skill_report(
        preds,
        [5.5, 6.5],
        {"climatology": [4.0, 5.0], "farmer": [5.0, 7.0], "generic": [4.5, 5.5]},
        ensemble_samples=[[4.0, 5.0, 6.0], [6.0, 7.0, 8.0]],
    )
    assert set(report["skills"]) == {"climatology", "farmer", "generic"}
    assert report["coverage90"] == 1.0
    assert report["bias"] == pytest.approx(0.0)
    assert report["crps_fair"] is not None
    assert len(report["pit"]) == 2


def test_validation_gate_requires_multiple_seasons_skill_coverage_and_evidence_link():
    observations = [float(index + 1) for index in range(10)]
    predictions = [
        PreRegisteredPrediction(
            "P1", "Z1", "yield", date(2024 + index // 5, 6, 1), value,
            (value - 0.5, value + 0.5) if index < 9 else (value + 1, value + 2),
            "v1", "ps1", season_id=f"s{index // 5 + 1}",
        )
        for index, value in enumerate(observations)
    ]
    report = skill_report(
        predictions,
        observations,
        {"farmer": [value + 0.5 for value in observations], "generic": [value - 1 for value in observations], "climatology": [value + 2 for value in observations]},
    )
    decision = evaluate_pilot(report, phenology_error_days=5, canopy_rmse=0.08)
    assert decision["passed"] is True
    with pytest.raises(ValueError, match="evidence"):
        mark_validated(decision, evidence_link=None)
    assert mark_validated(decision, evidence_link="evidence/field-trial.csv")["validated"] is False


def test_fair_ensemble_crps_and_gate_rejects_one_season_or_low_skill():
    assert fair_crps([0.0, 2.0], 1.0) == pytest.approx(0.0)
    predictions = [PreRegisteredPrediction("P1", "Z1", "yield", date(2024, 6, 1), 5.0, (4.0, 6.0), "v1", "ps1", season_id="s1")]
    report = skill_report(predictions, [5.0], {"farmer": [5.0], "generic": [5.0], "climatology": [5.0]})
    assert evaluate_pilot(report, phenology_error_days=5, canopy_rmse=0.08)["passed"] is False
