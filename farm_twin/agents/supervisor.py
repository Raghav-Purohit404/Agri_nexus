"""Deterministic task-plan helpers for the optional agent runtime."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml  # type: ignore[import-untyped]


_PLAN_DATA = yaml.safe_load((Path(__file__).with_name("plans.yaml")).read_text(encoding="utf-8"))
_PLANS = {str(name): tuple(steps) for name, steps in _PLAN_DATA.items()}
PLAN_LANDUSE = _PLANS["PLAN_LANDUSE"]


def build_supervisor_plan(kind: str, *, plot_ids: list[str] | None = None) -> list[dict[str, Any]]:
    if kind not in _PLANS:
        raise ValueError(f"unknown deterministic plan template {kind}")
    return [
        {"name": name, "worker": name, "status": "PENDING", "plot_ids": list(plot_ids or [])}
        for name in _PLANS[kind]
    ]


def limit_clarifications(questions: list[Any], limit: int = 3) -> list[Any]:
    if limit < 0:
        raise ValueError("limit must be non-negative")
    return list(questions[: min(limit, 3)])
