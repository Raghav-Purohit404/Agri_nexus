"""Thin, provenance-ready wrappers around existing tested services."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Callable
from typing import Any

import numpy as np


pipelines: dict[str, str] = {
    "T13": "FastTwin emulator wrapper",
    "T2": "Zone yield-gap model service wrapper",
    "T5": "Weather-bias model service wrapper",
    "T1": "D1-gated residual model promotion candidate",
}
_custom: dict[str, tuple[Callable[..., Any], str]] = {}


def register_pipeline(name: str, runner: Callable[..., Any], version_hash: str) -> None:
    if name in pipelines or name in _custom:
        raise ValueError(f"pipeline {name} is already registered")
    if not version_hash:
        raise ValueError("pipeline version hash is required")
    _custom[name] = (runner, version_hash)


def _hash_value(value: Any) -> str:
    hasher = hashlib.sha256()
    def update(item: Any) -> None:
        if isinstance(item, np.ndarray):
            hasher.update(str(item.dtype).encode())
            hasher.update(str(item.shape).encode())
            hasher.update(np.ascontiguousarray(item).tobytes())
        elif isinstance(item, dict):
            for key in sorted(item):
                hasher.update(str(key).encode())
                update(item[key])
        elif isinstance(item, (list, tuple)):
            for child in item:
                update(child)
        else:
            hasher.update(json.dumps(item, sort_keys=True, default=str).encode())
    update(value)
    return hasher.hexdigest()


def run_pipeline(name: str, **kwargs: Any) -> dict[str, Any]:
    """Run T13/T2/T5 wrappers or apply the explicit D1 residual gate."""
    if name == "T1":
        count = int(kwargs["n_plot_seasons"])
        minimum = int(kwargs["min_plot_seasons"])
        skill = float(kwargs["skill_vs_best_baseline"])
        if count < minimum:
            raise ValueError(f"T1 requires at least {minimum} pooled plot-seasons per D1; got {count}")
        if skill <= 0:
            raise ValueError("T1 residual model must beat the best simpler baseline")
        return {
            "pipeline": name,
            "status": "CANDIDATE",
            "n_plot_seasons": count,
            "minimum_plot_seasons": minimum,
            "skill_vs_best_simpler_model": skill,
            "requires_promotion_gate": True,
        }

    if name == "T13":
        emulator = kwargs.pop("emulator")
        batch = kwargs.pop("batch")
        fallback = kwargs.pop("full_simulator", None)
        version_hash = str(getattr(emulator, "version_hash", ""))
        inside = bool(emulator.in_range(batch))
        if not inside and fallback is None:
            raise ValueError("T13 out-of-range prediction requires the full-simulator fallback")
        if fallback is None:
            mean, interval = emulator.predict(batch)
            used_fallback = False
        else:
            mean, interval, used_fallback = emulator.predict_with_fallback(batch, fallback)
        return {
            "pipeline": name,
            "version_hash": version_hash,
            "data_hash": _hash_value(batch),
            "prediction": mean,
            "interval": interval,
            "used_full_simulator_fallback": used_fallback,
        }

    if name in {"T2", "T5"}:
        runner = kwargs.pop("runner", None)
        if runner is None and name in _custom:
            runner, _ = _custom[name]
        if runner is None:
            raise ValueError(f"{name} requires an injected tested model service")
        result = runner(**kwargs)
        return {"pipeline": name, "data_hash": _hash_value(kwargs), "result": result}

    if name in _custom:
        runner, version_hash = _custom[name]
        result = runner(**kwargs)
        return {"pipeline": name, "version_hash": version_hash, "data_hash": _hash_value(kwargs), "result": result}
    raise KeyError(f"unknown MLOps pipeline {name}")
