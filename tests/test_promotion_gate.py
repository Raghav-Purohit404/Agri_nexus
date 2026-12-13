"""tests/test_promotion_gate.py

Tests for Wave 3 Promotion Gate:
- Leave-one-season-out evaluation
- CRPS <= 0.95 * parent, RMSE +10% rule, coverage 0.80-0.97
- Baseline ladder (D1) skill score
- DriftMonitor rollback & agents cannot promote
"""

from __future__ import annotations

import numpy as np
import pytest

from farm_twin.calibration.promotion_gate import (
    BASELINE_LADDER,
    DriftMonitor,
    ParameterSetLifecycle,
    PromotionDecision,
    enforce_agent_cannot_promote,
    evaluate_candidate,
    fair_loso_comparison,
    leave_one_season_out_eval,
    skill_score,
)


def test_promotion_gate_criteria_and_loso() -> None:
    """Candidate must achieve CRPS <= 0.95*parent, no RMSE > +10%, coverage in [0.80, 0.97]."""
    seasons = {
        "2023": (np.array([4.0, 4.2, 3.8, 4.1]), np.array([4.02, 4.18, 3.85, 4.05]), np.array([0.2, 0.2, 0.2, 0.2])),
        "2024": (np.array([3.5, 3.9, 4.3, 4.0]), np.array([3.55, 3.88, 4.25, 4.02]), np.array([0.2, 0.2, 0.2, 0.2])),
    }
    loso = leave_one_season_out_eval(seasons)
    assert 0.80 <= loso["coverage90"] <= 1.0
    assert loso["rmse"] < 0.1

    # Passing candidate
    dec_ok = evaluate_candidate(
        parent_crps={"yield": 0.50},
        candidate_crps={"yield": 0.45},
        parent_rmse={"yield": 0.60, "sm": 0.03},
        candidate_rmse={"yield": 0.55, "sm": 0.031},
        coverage90=0.90,
        n_seasons=3,
        n_points=12,
        physical_sanity=True,
        parameter_sd_change=1.2,
    )
    assert dec_ok.promote is True

    # Failing candidate (RMSE worsens > 10% on sm)
    dec_bad = evaluate_candidate(
        parent_crps={"yield": 0.50},
        candidate_crps={"yield": 0.45},
        parent_rmse={"yield": 0.60, "sm": 0.03},
        candidate_rmse={"yield": 0.55, "sm": 0.035},
        coverage90=0.90,
        n_seasons=3,
        n_points=12,
        physical_sanity=True,
        parameter_sd_change=1.2,
    )
    assert dec_bad.promote is False
    assert any("RMSE worsened >10%" in r for r in dec_bad.reasons)


def test_ladder_drift_rollback_and_agent_block() -> None:
    """D1 baseline ladder skill score, DriftMonitor rollback, and agent promotion guard."""
    assert BASELINE_LADDER == ("GENERIC", "MULTIPLIER", "CALIBRATED_PHYSICAL", "HYBRID_ML")
    assert skill_score(candidate_rmse=0.45, baseline_rmse=0.60) == pytest.approx(0.25)

    with pytest.raises(PermissionError):
        enforce_agent_cannot_promote("agent")

    lc = ParameterSetLifecycle()
    lc.register_candidate("p_v1")
    ok = evaluate_candidate({"y": 1.0}, {"y": 0.9}, {"y": 1.0}, {"y": 0.9}, 0.90, 2, 8, True, 0.5)
    assert lc.apply_gate("farm:1", "p_v1", ok) == "PROMOTED"

    lc.register_candidate("p_v2")
    assert lc.apply_gate("farm:1", "p_v2", ok) == "PROMOTED"

    dm = DriftMonitor(threshold=2.0, consecutive=3)
    assert dm.add(2.5) is False
    assert dm.add(2.4) is False
    assert dm.add(2.6) is True
    rolled = lc.rollback("farm:1", "drift_detected")
    assert rolled == "p_v1"
    assert lc.active_by_scope["farm:1"] == "p_v1"


def test_candidate_without_previous_promoted_parameter_set_is_not_promoted() -> None:
    decision = evaluate_candidate(
        {"yield": 1.0}, {"yield": 0.9}, {"yield": 1.0}, {"yield": 0.9},
        0.90, 12, 100, True, None,
    )
    assert decision.promote is False
    assert any("stability gate not evaluable" in reason for reason in decision.reasons)


def test_crps_closed_form_zero_error() -> None:
    """Closed-form Gaussian CRPS at y == mu equals sigma * (2/sqrt(2*pi) - 1/sqrt(pi)) ~ 0.2337*sigma."""
    import math

    sigma = 0.5
    y = np.full(10, 4.0)
    seasons = {"s1": (y, y, np.full(10, sigma)), "s2": (y, y, np.full(10, sigma))}
    res = leave_one_season_out_eval(seasons)
    expected_crps = sigma * (2.0 / math.sqrt(2.0 * math.pi) - 1.0 / math.sqrt(math.pi))
    assert res["crps"] == pytest.approx(expected_crps, rel=1e-5)


def test_gate_fair_crps_uses_identical_season_blocks_and_refuses_mismatch() -> None:
    truth = np.array([1.0, 2.0, 3.0])
    parent = {"2024": (truth, truth + 0.3, np.ones(3)), "2025": (truth, truth + 0.3, np.ones(3))}
    candidate = {"2024": (truth, truth + 0.1, np.ones(3)), "2025": (truth, truth + 0.1, np.ones(3))}
    parent_scores, candidate_scores = fair_loso_comparison(parent, candidate)
    assert candidate_scores["crps"] < parent_scores["crps"]
    assert candidate_scores["coverage90"] == parent_scores["coverage90"]
    with pytest.raises(ValueError, match="identical held-out seasons"):
        fair_loso_comparison(parent, {"2025": candidate["2025"]})
    altered_truth = {**candidate, "2024": (truth + 1, candidate["2024"][1], candidate["2024"][2])}
    with pytest.raises(ValueError, match="truth values differ"):
        fair_loso_comparison(parent, altered_truth)


def test_gate_rejects_missing_comparison_evidence_and_failed_safety_criteria() -> None:
    no_comparison = evaluate_candidate({}, {}, {}, {}, 0.9, 2, 10, True, 0.0)
    assert no_comparison.promote is False
    assert "no comparable held-out CRPS" in no_comparison.reasons

    rejected = evaluate_candidate(
        {"yield": 1.0}, {"yield": 0.99}, {"yield": 1.0}, {"yield": 1.2},
        coverage90=0.99, n_seasons=1, n_points=7, physical_sanity=False, parameter_sd_change=3.0,
    )
    assert rejected.promote is False
    assert any("CRPS" in reason for reason in rejected.reasons)
    assert any("RMSE worsened" in reason for reason in rejected.reasons)
    assert any("coverage" in reason for reason in rejected.reasons)
    assert any("evidence" in reason for reason in rejected.reasons)
    assert any("physical sanity" in reason for reason in rejected.reasons)
    assert any("stability" in reason for reason in rejected.reasons)


def test_lifecycle_duplicate_rejection_and_rollback_preconditions() -> None:
    lifecycle = ParameterSetLifecycle()
    with pytest.raises(ValueError, match="no previous active"):
        lifecycle.rollback("farm", "drift")
    lifecycle.register_candidate("bad")
    with pytest.raises(ValueError, match="already registered"):
        lifecycle.register_candidate("bad")
    assert lifecycle.apply_gate("farm", "bad", PromotionDecision(False, ("no evidence",))) == "REJECTED"
    with pytest.raises(ValueError, match="only a registered candidate"):
        lifecycle.apply_gate("farm", "bad", PromotionDecision(True, ()))
    with pytest.raises(PermissionError, match="agents cannot promote"):
        enforce_agent_cannot_promote("assistant")


def test_loso_requires_two_seasons_and_fair_compare_checks_counts() -> None:
    with pytest.raises(ValueError, match="requires >= 2 seasons"):
        leave_one_season_out_eval({"2024": (np.array([1.0]), np.array([1.0]), np.array([1.0]))})
    truth = np.array([1.0, 2.0])
    parent = {"2024": (truth, truth, np.ones(2)), "2025": (truth, truth, np.ones(2))}
    different_count = {"2024": (truth[:1], truth[:1], np.ones(1)), "2025": parent["2025"]}
    with pytest.raises(ValueError, match="observation count differs"):
        fair_loso_comparison(parent, different_count)
