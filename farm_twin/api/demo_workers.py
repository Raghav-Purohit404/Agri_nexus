"""Non-mocked queue handlers for Level-1 native crop simulation and allocation."""
from __future__ import annotations

from datetime import date
import hashlib
import json
import os
import subprocess
from typing import Any

import numpy as np
import pandas as pd


def _provenance(payload: dict[str, Any], simulator: str | None) -> dict[str, Any]:
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str).encode()
    commit = os.environ.get("CODE_COMMIT")
    if commit is None:
        try:
            commit = subprocess.run(
                ["git", "rev-parse", "HEAD"], capture_output=True, check=True, text=True, timeout=2
            ).stdout.strip()
        except (OSError, subprocess.SubprocessError):
            commit = None
    return {
        "data_hash": hashlib.sha256(encoded).hexdigest(),
        "code_commit": commit,
        "simulator_version": simulator,
        "prior_hash": None,
        "seeds": [],
        "needs_verification": ["code_commit"] if commit is None else [],
    }


def run_simulation_job(payload: dict[str, Any]) -> dict[str, Any]:
    """Execute native L1 from caller-supplied crop, weather, soil and management inputs."""
    from farm_twin.models.crop.aquacrop_native import run_season
    from farm_twin.models.soil.water_balance import WaterColumn, WaterLayer

    required = {"weather", "crop_parameters", "soil", "planting_date"}
    missing = sorted(required - payload.keys())
    if missing:
        raise ValueError("simulation payload missing required fields: " + ", ".join(missing))
    soil = payload["soil"]
    if not isinstance(soil, dict) or not isinstance(soil.get("layers"), list) or not soil["layers"]:
        raise ValueError("soil.layers must contain supplied hydraulic layer values")
    layers = [WaterLayer(**layer) for layer in soil["layers"]]
    initial = WaterColumn(rew_mm=float(soil["rew_mm"]), layers=layers)
    weather = pd.DataFrame(payload["weather"])
    result = run_season(
        weather,
        dict(payload["crop_parameters"]),
        initial,
        date.fromisoformat(str(payload["planting_date"])),
        irrigation_policy=payload.get("irrigation_policy"),
        area_m2=float(payload.get("area_m2", 1.0)),
    )
    return {
        "summary": result.summary.model_dump(mode="json"),
        "daily_rows": len(result.daily),
        "engine_id": result.summary.engine_id,
        "must_show": result.summary.must_show,
        "provenance": _provenance(payload, "aquacrop_native experimental"),
    }


def run_optimization_job(payload: dict[str, Any]) -> dict[str, Any]:
    """Optimize only the supplied payoff matrix; no costs, tariffs or payoffs are inferred."""
    from farm_twin.optimization.milp_cvar import solve_enumerated

    required = {"payoff", "capex", "budget"}
    missing = sorted(required - payload.keys())
    if missing:
        raise ValueError("optimization payload missing required fields: " + ", ".join(missing))
    result = solve_enumerated(
        np.asarray(payload["payoff"], dtype=float),
        np.asarray(payload["capex"], dtype=float),
        float(payload["budget"]),
        alpha=float(payload.get("alpha", 0.8)),
        risk_lambda=float(payload.get("risk_lambda", 0.0)),
    )
    return {
        "option_indices": list(result.option_indices) if result.option_indices is not None else None,
        "expected_npv": result.expected_npv,
        "cvar": result.cvar,
        "objective": result.objective,
        "status": result.status,
        "relaxation_report": list(result.relaxation_report),
        "provenance": _provenance(payload, None),
    }
