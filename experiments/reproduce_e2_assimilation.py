"""experiments/reproduce_e2_assimilation.py

Build-Your-Own Farm Brain: Experiment E2 Reproduction Script.
Data Assimilation: EnKF state filtering on canopy cover (CC) and root zone water content (theta).
Reports whether the observation-backed E2 rerun inputs exist locally.
"""

from __future__ import annotations

import hashlib
import json
from typing import Any
try:
    from .rerun_status import not_run
except ImportError:
    from rerun_status import not_run

EXPERIMENT_ID = "E2_ASSIMILATION"


def compute_manifest_hash(config: dict[str, Any]) -> str:
    serialized = json.dumps(config, sort_keys=True).encode("utf-8")
    return hashlib.sha256(serialized).hexdigest()


def run_experiment_e2(seed: int = 42) -> dict[str, Any]:
    """Report missing observed E2 data instead of reprinting historical metrics."""
    config = {
        "experiment_id": EXPERIMENT_ID,
        "method": "EnKF_inflation_localization",
        "ensemble_size": 50,
        "covariance_inflation": 1.05,
        "seed": seed,
        "state_variables": ["canopy_cover", "soil_water_profile", "root_depth_m"],
        "observation_frequency_days": 5,
        "obs_noise_sd_cc": 0.05,
        "obs_noise_sd_soil_m3_m3": 0.02,
    }
    return not_run(
        EXPERIMENT_ID, seed, config,
        "NOT RUN: no measured canopy-cover or soil-water observation series and no immutable E2 input manifest are present in this checkout; synthetic observations cannot reproduce the historical field-facing claim.",
    )


if __name__ == "__main__":
    res = run_experiment_e2()
    print(json.dumps(res, indent=2))
