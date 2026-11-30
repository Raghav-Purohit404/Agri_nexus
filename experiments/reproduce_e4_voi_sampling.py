"""experiments/reproduce_e4_voi_sampling.py

Build-Your-Own Farm Brain: Experiment E4 Reproduction Script.
Value of Information (VoI) and EVSI Active Sensing Ranking.
Calculates Expected Value of Sample Information across sensor modalities.
"""

from __future__ import annotations

import hashlib
import json
from typing import Any
try:
    from .rerun_status import not_run
except ImportError:
    from rerun_status import not_run

EXPERIMENT_ID = "E4_VOI_SAMPLING"


def compute_manifest_hash(config: dict[str, Any]) -> str:
    serialized = json.dumps(config, sort_keys=True).encode("utf-8")
    return hashlib.sha256(serialized).hexdigest()


def run_experiment_e4(seed: int = 42) -> dict[str, Any]:
    """Report missing verified costs/prices; do not regenerate copied INR ranks."""
    config = {
        "experiment_id": EXPERIMENT_ID,
        "n_mc_draws": 1000,
        "decision_context": "irrigation_scheduling_and_nitrogen_topdress",
        "currency": "INR",
        "plot_area_m2": 120.77,
        "seed": seed,
    }
    return not_run(
        EXPERIMENT_ID, seed, config,
        "NOT RUN: no verified prices for sensors, inputs, or user-supplied decision payoffs exist; R12 requires MissingDataError instead of invented INR rankings.",
    )


if __name__ == "__main__":
    res = run_experiment_e4()
    print(json.dumps(res, indent=2))
