"""Presentation-only Today screen models; all numeric values come from services."""

from __future__ import annotations

from datetime import date
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator

from .i18n import t
from .questionnaire import Provenance


class ValueWithProv(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    value: float
    unit: str
    uncertainty: float | None = None
    provenance: Provenance

    @field_validator("uncertainty")
    @classmethod
    def uncertainty_is_nonnegative(cls, value: float | None) -> float | None:
        if value is not None and value < 0:
            raise ValueError("uncertainty must be non-negative")
        return value


class TodayCard(BaseModel):
    title: str
    summary: str
    urgency: str = "NORMAL"
    demo_mode: bool = False
    banner: str = ""


class TodayScreen(BaseModel):
    date: str = Field(default_factory=lambda: date.today().isoformat())
    cards: list[TodayCard]
    water: ValueWithProv | None = None
    water_by_zone: dict[str, ValueWithProv] = Field(default_factory=dict)
    money: ValueWithProv | None = None


def _value(
    raw: Any,
    *,
    default_unit: str,
    field_name: str,
    demo: bool,
    uncertainty: float | None = None,
) -> ValueWithProv | None:
    if raw is None:
        return None
    if isinstance(raw, dict) and {"value", "unit", "provenance"} <= raw.keys():
        return ValueWithProv.model_validate({**raw, "uncertainty": raw.get("uncertainty", uncertainty)})
    if isinstance(raw, (int, float)) and demo:
        return ValueWithProv(
            value=float(raw),
            unit=default_unit,
            uncertainty=uncertainty,
            provenance=Provenance(source="MODEL_PREDICTED demo fixture", details={"field": field_name, "warning": "DEMO"}),
        )
    raise ValueError(f"{field_name} must be a value with unit and provenance")


def build_today(
    farm_state: dict[str, Any],
    plan: dict[str, Any] | None = None,
    forecast: dict[str, Any] | None = None,
    *,
    demo: bool = False,
) -> TodayScreen:
    """Package a supplied plan/state/forecast; this function performs no science."""
    state = dict(farm_state)
    forecast = forecast or {}
    plan = plan or {}
    if "next_irrigation_mm" not in state:
        if not demo:
            raise ValueError("production Today screen requires supplied irrigation data")
        state["next_irrigation_mm"] = 15.0
    if "cash_available" not in state and demo:
        state["cash_available"] = 50_000.0

    uncertainty_map = forecast.get("uncertainty", {})
    water = _value(
        state.get("next_irrigation_mm"),
        default_unit="mm",
        field_name="next_irrigation_mm",
        demo=demo,
        uncertainty=uncertainty_map.get("water_mm"),
    )
    money = _value(
        state.get("cash_available"),
        default_unit="INR",
        field_name="cash_available",
        demo=demo,
        uncertainty=uncertainty_map.get("money_INR"),
    )
    by_zone: dict[str, ValueWithProv] = {}
    for zone, raw in state.get("water_by_zone_litres", {}).items():
        value = _value(raw, default_unit="L", field_name=f"water_by_zone_litres.{zone}", demo=demo)
        if value is not None:
            by_zone[zone] = value

    actions = plan.get("actions", [])
    card_text = "; ".join(str(action.get("label", action.get("instruction", ""))) for action in actions if isinstance(action, dict))
    if not card_text:
        card_text = t("today_default_action", "en")
    banner = t("demo_banner", "en") if demo else ""
    card = TodayCard(title=t("today_title", "en"), summary=card_text, demo_mode=demo, banner=banner)
    return TodayScreen(cards=[card], water=water, water_by_zone=by_zone, money=money)
