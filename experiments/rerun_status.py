"""Honest report helper for experiment reruns missing required real inputs."""
from __future__ import annotations

from typing import Any


def not_run(experiment_id: str, seed: int, config: dict[str, Any], reason: str) -> dict[str, Any]:
    """Return a hash-pinned run manifest without claiming unmeasured metrics."""
    import hashlib
    import json

    return {
        "config": config,
        "manifest_sha256": hashlib.sha256(json.dumps(config, sort_keys=True).encode("utf-8")).hexdigest(),
        "experiment_id": experiment_id,
        "seed": seed,
        "status": "NOT RUN",
        "measured": "NOT MEASURED",
        "reason": reason,
    }
