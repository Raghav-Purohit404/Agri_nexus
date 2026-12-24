"""
FILE: farm_twin/calibration/promotion_gate.py
PURPOSE: No calibrated parameter set is used in production unless it PROVES it predicts held-out data better than the parent set. This is the safety mechanism behind 'the model learns without degrading'.

PROCEDURE promote(candidate_set):
   1. Temporal blocked cross-validation (leave-one-season-out, never random splits - weather autocorrelation) producing out-of-sample predictions for candidate and for the current ACTIVE parent.
   2. Metrics per variable: RMSE, MAE, bias, NSE, KGE, and PROBABILISTIC: CRPS and 90 % interval coverage (should be 0.85-0.95) and PIT histogram check.
   3. Criteria (all must hold): CRPS(candidate) <= 0.95*CRPS(parent) on pooled held-out data; no variable's RMSE worsens by > 10 %; coverage within 0.80-0.97; physical-sanity checks pass (parameters in valid ranges; simulated mass balances unchanged); minimum evidence: >= 2 independent seasons or >= 8 independent observation points at that level; stability: parameters change < 3 posterior SD vs the previous promoted set unless justified.
   4. Decision logged in calibration_run(decision, reason, metrics_before/after). PROMOTE -> status VALIDATED then ACTIVE (previous ACTIVE -> RETIRED, kept for rollback). REJECT -> status REJECTED with reasons.
   5. DRIFT MONITOR (post-promotion): rolling prediction-error z-scores; if |mean z| > 2 for 3 consecutive outcomes or coverage collapses -> auto-ROLLBACK to previous ACTIVE and raise AnomalyDetected.
   6. Human override: agent cannot promote; only the gate (or a human with ApprovalToken for model changes).
TESTS: candidate trained on noise fails; genuinely better synthetic candidate passes; rollback triggers on injected bias.
"""

from __future__ import annotations
from typing import Any
from numpy.typing import NDArray

from dataclasses import dataclass
from typing import Mapping
import numpy as np


@dataclass(frozen=True)
class PromotionDecision:
    promote: bool
    reasons: tuple[str, ...]


def evaluate_candidate(
    parent_crps: Mapping[str, float],
    candidate_crps: Mapping[str, float],
    parent_rmse: Mapping[str, float],
    candidate_rmse: Mapping[str, float],
    coverage90: float,
    n_seasons: int,
    n_points: int,
    physical_sanity: bool,
    parameter_sd_change: float | None,
) -> PromotionDecision:
    reasons = []
    keys = set(parent_crps) & set(candidate_crps)
    if set(parent_crps) != set(candidate_crps) or set(parent_rmse) != set(candidate_rmse):
        reasons.append("metrics must cover the same variables")
    metrics = [*parent_crps.values(), *candidate_crps.values(), *parent_rmse.values(), *candidate_rmse.values()]
    if any(not np.isfinite(v) or v < 0 for v in metrics) or not np.isfinite(coverage90):
        reasons.append("metrics must be finite and nonnegative")
    if not keys:
        reasons.append("no comparable held-out CRPS")
    elif sum(candidate_crps[k] for k in keys) > 0.95 * sum(parent_crps[k] for k in keys):
        reasons.append("pooled CRPS improvement below required 5 percent")
    for key in set(parent_rmse) & set(candidate_rmse):
        if candidate_rmse[key] > 1.10 * parent_rmse[key]:
            reasons.append(f"RMSE worsened >10% for {key}")
    if not 0.80 <= coverage90 <= 0.97:
        reasons.append("90% interval coverage outside 0.80-0.97")
    if n_seasons < 2 or n_points < 1:
        reasons.append("insufficient independent evidence")
    if not physical_sanity:
        reasons.append("physical sanity check failed")
    if parameter_sd_change is None:
        reasons.append("parameter stability gate not evaluable: no previous promoted parameter set")
    elif not np.isfinite(parameter_sd_change):
        reasons.append("parameter stability gate has non-finite evidence")
    elif parameter_sd_change >= 3:
        reasons.append("parameter change exceeds stability threshold")
    return PromotionDecision(not reasons, tuple(reasons))


class DriftMonitor:
    def __init__(self, threshold: float = 2.0, consecutive: int = 3):
        self.threshold = threshold
        self.consecutive = consecutive
        self._z: list[float] = []

    def add(self, z: float, coverage: float | None = None) -> bool:
        self._z.append(float(z))
        self._z = self._z[-self.consecutive :]
        return (len(self._z) == self.consecutive and abs(float(np.mean(self._z))) > self.threshold) or (
            coverage is not None and coverage < 0.8
        )


class ParameterSetLifecycle:
    """Explicit in-memory promotion/rollback state machine; persistence must use CalibrationRepo."""

    def __init__(self) -> None:
        self.status: dict[str, str] = {}
        self.active_by_scope: dict[str, str] = {}
        self.previous_by_scope: dict[str, str] = {}
        self.history: list[dict[str, str]] = []

    def register_candidate(self, candidate_id: str) -> None:
        if candidate_id in self.status:
            raise ValueError("parameter set id already registered")
        self.status[candidate_id] = "CANDIDATE"

    def apply_gate(self, scope: str, candidate_id: str, decision: PromotionDecision) -> str:
        if self.status.get(candidate_id) != "CANDIDATE":
            raise ValueError("only a registered candidate can be evaluated")
        if not decision.promote:
            self.status[candidate_id] = "REJECTED"
            self.history.append({"scope": scope, "candidate": candidate_id, "decision": "REJECTED"})
            return "REJECTED"
        previous = self.active_by_scope.get(scope)
        if previous:
            self.status[previous] = "RETIRED"
            self.previous_by_scope[scope] = previous
        self.status[candidate_id] = "ACTIVE"
        self.active_by_scope[scope] = candidate_id
        self.history.append({"scope": scope, "candidate": candidate_id, "decision": "PROMOTED"})
        return "PROMOTED"

    def rollback(self, scope: str, reason: str) -> str:
        active = self.active_by_scope.get(scope)
        previous = self.previous_by_scope.get(scope)
        if active is None or previous is None:
            raise ValueError("no previous active parameter set available for rollback")
        self.status[active] = "ROLLED_BACK"
        self.status[previous] = "ACTIVE"
        self.active_by_scope[scope] = previous
        self.history.append({"scope": scope, "candidate": active, "decision": "ROLLBACK", "reason": reason})
        return previous


BASELINE_LADDER: tuple[str, ...] = ("GENERIC", "MULTIPLIER", "CALIBRATED_PHYSICAL", "HYBRID_ML")


def skill_score(candidate_rmse: float, baseline_rmse: float) -> float:
    """D1 ladder skill score: SS = 1 - RMSE_candidate / RMSE_baseline."""
    if baseline_rmse <= 0:
        raise ValueError("baseline_rmse must be positive")
    return 1.0 - candidate_rmse / baseline_rmse


def residual_promotion_gate(
    heldout: Mapping[str, Mapping[str, Mapping[str, tuple[float, float]]]], *,
    training_seasons: tuple[str, ...], calibration_seasons: tuple[str, ...],
) -> PromotionDecision:
    """Compare paired squared errors on unseen seasons against all simpler baselines."""
    required = set(BASELINE_LADDER)
    reasons = []
    if len(heldout) < 2 or set(heldout) & (set(training_seasons) | set(calibration_seasons)):
        reasons.append("promotion requires at least two untouched holdout seasons")
    if set(training_seasons) & set(calibration_seasons) or not training_seasons or not calibration_seasons:
        reasons.append("training and calibration seasons must be distinct and identified")
    errors: dict[str, list[float]] = {name: [] for name in required}
    for rows in heldout.values():
        if not rows:
            reasons.append("empty holdout season")
        for predictions in rows.values():
            if set(predictions) != required:
                reasons.append("each observation requires every baseline and hybrid prediction")
                continue
            truths = [pair[0] for pair in predictions.values()]
            if not all(np.isfinite(v) for pair in predictions.values() for v in pair) or len(set(truths)) != 1:
                reasons.append("paired finite observations and predictions required")
                continue
            for name, (truth, prediction) in predictions.items():
                errors[name].append((truth - prediction) ** 2)
    if not reasons:
        rmse = {name: float(np.sqrt(np.mean(values))) for name, values in errors.items()}
        best = min(rmse[name] for name in BASELINE_LADDER[:-1])
        if best <= 0 or skill_score(rmse["HYBRID_ML"], best) <= 0:
            reasons.append("hybrid does not beat the strongest simpler baseline")
    return PromotionDecision(not reasons, tuple(dict.fromkeys(reasons)))


def enforce_agent_cannot_promote(actor_role: str) -> None:
    """Human/gate-only promotion rule: agents cannot promote parameter sets."""
    if actor_role.lower() in {"agent", "llm", "assistant"}:
        raise PermissionError("agents cannot promote parameter sets; requires PromotionGate or human ApprovalToken")


def leave_one_season_out_eval(
    seasons_data: Mapping[str, tuple[NDArray[Any], NDArray[Any], NDArray[Any]]],
) -> dict[str, float]:
    """Compute pooled leave-one-season-out RMSE, CRPS-proxy (MAE/Gaussian), and 90% coverage.

    seasons_data maps season_id -> (y_true, pred_mean, pred_std) arrays.
    """
    if len(seasons_data) < 2:
        raise ValueError("leave-one-season-out requires >= 2 seasons")
    all_true, all_mean, all_std = [], [], []
    for _, (yt, ym, ys) in seasons_data.items():
        all_true.append(np.asarray(yt, dtype=float))
        all_mean.append(np.asarray(ym, dtype=float))
        all_std.append(np.asarray(ys, dtype=float))
    y_t = np.concatenate(all_true)
    y_m = np.concatenate(all_mean)
    y_s = np.maximum(1e-6, np.concatenate(all_std))
    rmse = float(np.sqrt(np.mean((y_t - y_m) ** 2)))
    # Closed-form Gaussian CRPS approximation
    z = (y_t - y_m) / y_s
    # Standard normal PDF & CDF via erf
    import math

    phi = np.exp(-0.5 * z**2) / math.sqrt(2.0 * math.pi)
    Phi = 0.5 * (1.0 + np.vectorize(math.erf)(z / math.sqrt(2.0)))
    crps = float(np.mean(y_s * (z * (2.0 * Phi - 1.0) + 2.0 * phi - 1.0 / math.sqrt(math.pi))))
    cov90 = float(np.mean(np.abs(y_t - y_m) <= 1.645 * y_s))
    return {"rmse": rmse, "crps": crps, "coverage90": cov90, "n_seasons": float(len(seasons_data)), "n_points": float(len(y_t))}


def fair_loso_comparison(
    parent: Mapping[str, tuple[NDArray[Any], NDArray[Any], NDArray[Any]]],
    candidate: Mapping[str, tuple[NDArray[Any], NDArray[Any], NDArray[Any]]],
) -> tuple[dict[str, float], dict[str, float]]:
    """Evaluate parent and candidate on exactly the same named held-out seasons."""
    if set(parent) != set(candidate):
        raise ValueError("fair comparison requires identical held-out seasons")
    for season in parent:
        if len(parent[season][0]) != len(candidate[season][0]):
            raise ValueError(f"fair comparison observation count differs in season {season}")
        if not np.array_equal(parent[season][0], candidate[season][0]):
            raise ValueError(f"fair comparison truth values differ in season {season}")
    return leave_one_season_out_eval(parent), leave_one_season_out_eval(candidate)
