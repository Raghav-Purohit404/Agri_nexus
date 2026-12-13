"""Explicit selection of the reference crop engine or gated native experiment."""
from __future__ import annotations

import os
from collections.abc import Mapping


REFERENCE_ENGINE = "aquacrop_ospy"
EXPERIMENTAL_ENGINE = "aquacrop_native"


def resolve_crop_engine_id(
    requested: str | None = None,
    *,
    environ: Mapping[str, str] | None = None,
) -> str:
    """Resolve the engine without fallback; native requires explicit opt-in.

    The reference engine is the production default. An explicit native request
    is rejected unless ``FARM_TWIN_ALLOW_EXPERIMENTAL_NATIVE_ENGINE=true``.
    """
    env = os.environ if environ is None else environ
    selected = (requested or env.get("FARM_TWIN_CROP_ENGINE") or REFERENCE_ENGINE).strip().lower()
    if selected not in {REFERENCE_ENGINE, EXPERIMENTAL_ENGINE}:
        raise ValueError(f"unsupported crop engine: {selected}")
    if selected == EXPERIMENTAL_ENGINE and env.get(
        "FARM_TWIN_ALLOW_EXPERIMENTAL_NATIVE_ENGINE", ""
    ).strip().lower() not in {"1", "true", "yes"}:
        raise ValueError(
            "aquacrop_native is experimental and the experimental gate is disabled; "
            "set FARM_TWIN_ALLOW_EXPERIMENTAL_NATIVE_ENGINE=true "
            "and explicitly request engine_id='aquacrop_native'"
        )
    return selected
