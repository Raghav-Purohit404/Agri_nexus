"""farm_twin.coach.today

Utilities for creating the *Today* screen displayed to the farmer.
The function does *not* perform scientific calculations – it expects a ready‑made
``farm_state`` dictionary (e.g. from the engine) and simply packages the values
with units, uncertainties and provenance.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import date
from typing import Any, Dict, List

from pydantic import BaseModel, Field, validator

from .i18n import t
from .questionnaire import Provenance

# -----------------------------------------------------------------------------
# Helper models – every numeric field is wrapped together with its provenance.
# -----------------------------------------------------------------------------

class ValueWithProv(BaseModel):
    value: float
    unit: str
    uncertainty: float | None = None
    provenance: Provenance

    @validator("uncertainty")
    def _uncertainty_non_negative(cls, v):  # pragma: no cover – simple guard
        if v is not None and v < 0:
            raise ValueError("uncertainty must be non‑negative")
        return v

class TodayCard(BaseModel):
    title: str
    summary: str
    urgency: str
    demo_mode: bool = False
    banner: str = ""

class TodayScreen(BaseModel):
    date: str = Field(default_factory=lambda: date.today().isoformat())
    cards: List[TodayCard]
    water: ValueWithProv | None = None
    money: ValueWithProv | None = None
    # Additional fields can be added by callers.

# -----------------------------------------------------------------------------
# Core builder – thin wrapper around the supplied ``farm_state`` dict.
# -----------------------------------------------------------------------------

def build_today(farm_state: Dict[str, Any], plan: Dict[str, Any] | None = None, forecast: Dict[str, Any] | None = None, *, demo: bool = False) -> TodayScreen:
    """Construct a :class:`TodayScreen` from raw state.

    The caller must provide ``farm_state`` containing at least the keys
    ``"next_irrigation_mm"`` and ``"dr_fraction"`` (root‑zone depletion) and a
    ``"cash_available"`` amount.  All numbers are wrapped in :class:`ValueWithProv`
    with appropriate units and provenance describing the source of the data.
    """
    # Guard against missing data – production mode forbids silent fallback.
    required_keys = {"next_irrigation_mm", "dr_fraction", "cash_available"}
    missing = required_keys - farm_state.keys()
    if missing and not demo:
        raise ValueError(f"production Today screen requires keys {missing}; silent fallback is forbidden")

    # Use demo defaults if needed.
    state = farm_state.copy()
    if demo:
        state.setdefault("next_irrigation_mm", 15.0)
        state.setdefault("dr_fraction", 0.40)
        state.setdefault("cash_available", 50000.0)
        banner = t("demo_banner", "hi")
    else:
        banner = ""

    # Build cards – a single generic card suffices for MVP.
    title = t("today_title", "en")
    summary = (
        f"Apply {state['next_irrigation_mm']:.1f} mm irrigation today "
        f"(root‑zone depletion {state['dr_fraction'] * 100:.0f}%)."
    )
    urgency = "HIGH" if state["next_irrigation_mm"] > 12.0 else "NORMAL"
    card = TodayCard(title=title, summary=summary, urgency=urgency, demo_mode=demo, banner=banner)

    # Wrap numeric fields with provenance.
    prov_src = "farm_state service"
    water = ValueWithProv(
        value=state["next_irrigation_mm"], unit="mm", uncertainty=None,
        provenance=Provenance(source=prov_src, details={"field": "next_irrigation_mm"}),
    )
    money = ValueWithProv(
        value=state["cash_available"], unit="INR", uncertainty=None,
        provenance=Provenance(source=prov_src, details={"field": "cash_available"}),
    )

    return TodayScreen(cards=[card], water=water, money=money)
