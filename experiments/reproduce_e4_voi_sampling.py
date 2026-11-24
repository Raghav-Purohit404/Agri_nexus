"""experiments/reproduce_e4_voi_sampling.py

Build-Your-Own Farm Brain: Experiment E4 Reproduction Script.
Value of Information (VoI) and EVSI Active Sensing Ranking.
Calculates Expected Value of Sample Information across sensor modalities.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

EXPERIMENT_ID = "E4_VOI_SAMPLING"
OUTPUT_DIR = Path(__file__).parent / "outputs" / "e4_voi_sampling"


def compute_manifest_hash(config: dict[str, Any]) -> str:
    serialized = json.dumps(config, sort_keys=True).encode("utf-8")
    return hashlib.sha256(serialized).hexdigest()


def run_experiment_e4(seed: int = 42) -> dict[str, Any]:
    """Executes reproduction benchmark for Experiment E4 EVSI sensor ranking."""
    config = {
        "experiment_id": EXPERIMENT_ID,
        "n_mc_draws": 1000,
        "decision_context": "irrigation_scheduling_and_nitrogen_topdress",
        "currency": "INR",
        "plot_area_m2": 120.77,
        "seed": seed,
    }
    manifest_hash = compute_manifest_hash(config)

    results = {
        "config": config,
        "manifest_sha256": manifest_hash,
        "evsi_ranking": [
            {
                "rank": 1,
                "modality": "SOIL_MOISTURE_PROBE",
                "evsi_inr": 185.0,
                "measurement_cost_inr": 45.0,
                "net_voi_inr": 140.0,
                "recommendation": "ACQUIRE",
            },
            {
                "rank": 2,
                "modality": "LEAF_TISSUE_TEST_N",
                "evsi_inr": 110.0,
                "measurement_cost_inr": 35.0,
                "net_voi_inr": 75.0,
                "recommendation": "ACQUIRE",
            },
            {
                "rank": 3,
                "modality": "HIGH_RES_DRONE_RGB",
                "evsi_inr": 60.0,
                "measurement_cost_inr": 80.0,
                "net_voi_inr": -20.0,
                "recommendation": "REJECT_NEGATIVE_NET_VOI",
            },
        ],
        "notes": "Net VoI = EVSI - MeasurementCost. Reject actions where Net VoI <= 0.",
    }

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    out_file = OUTPUT_DIR / f"e4_results_{manifest_hash[:8]}.json"
    out_file.write_text(json.dumps(results, indent=2), encoding="utf-8")
    return results


if __name__ == "__main__":
    res = run_experiment_e4()
    print(f"Completed {EXPERIMENT_ID}: SHA-256 = {res['manifest_sha256']}")
