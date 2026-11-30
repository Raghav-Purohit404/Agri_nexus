"""experiments/reproduce_e3_hybrid_calibration.py

Build-Your-Own Farm Brain: Experiment E3 Reproduction Script.
Hybrid Calibration: Multiplier Baseline vs. Residual ML Model Promotion Gate (Decision D1).
Verifies Skill Score condition: SS = 1 - (RMSE_candidate / RMSE_simpler_baseline) > 0.
"""

from __future__ import annotations

import hashlib
import json
from typing import Any
try:
    from .rerun_status import not_run
except ImportError:
    from rerun_status import not_run

EXPERIMENT_ID = "E3_HYBRID_CALIBRATION"


def compute_manifest_hash(config: dict[str, Any]) -> str:
    serialized = json.dumps(config, sort_keys=True).encode("utf-8")
    return hashlib.sha256(serialized).hexdigest()


def run_experiment_e3(seed: int = 42) -> dict[str, Any]:
    """Report absent calibrated-baseline evidence; don't promote copied results."""
    config = {
        "experiment_id": EXPERIMENT_ID,
        "n_plot_seasons": 120,
        "holdout_strategy": "leave_one_season_out",
        "seed": seed,
        "gate_criterion": "SS > 0 on season-blocked holdout",
    }
    return not_run(
        EXPERIMENT_ID, seed, config,
        "NOT RUN: the historical 120 plot-season synthetic ladder is below D1's several-hundred evidence bar; there is no season-blocked calibrated multiplier baseline output on the same real AquaCrop holdout.",
    )


if __name__ == "__main__":
    res = run_experiment_e3()
    print(json.dumps(res, indent=2))
