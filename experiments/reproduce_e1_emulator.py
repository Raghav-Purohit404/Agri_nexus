"""experiments/reproduce_e1_emulator.py

Build-Your-Own Farm Brain: Experiment E1 Reproduction Script.
FastTwin Surrogate Emulator: Pinned to AquaCrop-OSPy 3.1.0 baseline (Decision D3).
Reports whether a D3-compatible rerun can be reproduced from local inputs.
"""

from __future__ import annotations

import hashlib
import json
from typing import Any
try:
    from .rerun_status import not_run
except ImportError:  # Supports direct execution as documented below.
    from rerun_status import not_run

EXPERIMENT_ID = "E1_EMULATOR"
AQUACROP_VERSION_PINNED = "3.1.0"


def compute_manifest_hash(config: dict[str, Any]) -> str:
    serialized = json.dumps(config, sort_keys=True).encode("utf-8")
    return hashlib.sha256(serialized).hexdigest()


def run_experiment_e1(seed: int = 42) -> dict[str, Any]:
    """Report the D3-blocked historical rerun; never emit the old copied metrics."""
    config = {
        "experiment_id": EXPERIMENT_ID,
        "simulator": "AquaCrop-OSPy",
        "simulator_version": AQUACROP_VERSION_PINNED,
        "seed": seed,
        "n_samples": 2048,
        "sampling_method": "Sobol_sequence",
        "features": ["soil_cn", "soil_ksat", "crop_ccx", "crop_cgc", "crop_wp", "irrigation_mm"],
        "target": "biomass_and_yield",
    }
    return not_run(
        EXPERIMENT_ID, seed, config,
        "NOT RUN: pinned simulator is AquaCrop-OSPy 3.1.0; this checkout provides 3.1.2. "
        "A separate 3.1.2 benchmark exists, but it is not a D3-compatible E1 rerun; the original 2048-sample E1 inputs are not present.",
    )


if __name__ == "__main__":
    res = run_experiment_e1()
    print(json.dumps(res, indent=2))
