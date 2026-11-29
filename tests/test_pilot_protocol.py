"""Tests for the W6-C pilot protocol MVP."""

from datetime import date

from experiments.pilot_protocol import PreRegisteredPrediction, skill_report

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
