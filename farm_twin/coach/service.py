"""
FILE: farm_twin/coach/service.py
PURPOSE: Farm Coach vernacular workflow: situation questionnaire, Today screen cards,
demo-mode explicit bannering, and printable stake-out sheet summary.
"""

from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel


class CoachLanguage(str, Enum):
    EN = "en"
    HI = "hi"


class SituationQuestionnaire(BaseModel):
    farmer_name: str
    language: CoachLanguage = CoachLanguage.EN
    water_source: str = "borewell"
    soil_type: str = "sandy_loam"
    budget_inr: float = 20000.0


class TodayScreenCard(BaseModel):
    title: str
    summary: str
    urgency: str
    demo_mode: bool = False
    banner: str = ""


class FarmCoachService:
    """Generates farmer-facing Today screen cards without silent fixture fallback."""

    def build_today_screen(
        self,
        questionnaire: SituationQuestionnaire,
        live_state: dict[str, Any] | None,
        *,
        demo: bool = False,
    ) -> list[TodayScreenCard]:
        if live_state is None:
            if not demo:
                raise ValueError("production Today screen requires live plot state; silent fixture fallback is forbidden")
            state: dict[str, Any] = {"dr_fraction": 0.40, "next_irrigation_mm": 15.0, "crop_id": "wheat"}
            banner = "डेमो मोड (सिम्युलेटेड डेटा)" if questionnaire.language == CoachLanguage.HI else "DEMO MODE (simulated fixture)"
        else:
            state = live_state
            banner = ""

        irr_mm = float(state.get("next_irrigation_mm", 0.0))
        crop = str(state.get("crop_id", "crop"))
        if questionnaire.language == CoachLanguage.HI:
            title = f"{questionnaire.farmer_name}: आज की सिंचाई सलाह ({crop})"
            summary = f"आज {irr_mm:.1f} मिमी सिंचाई करें (मृदा नमी कमी {float(state.get('dr_fraction', 0.0))*100:.0f}%)."
        else:
            title = f"{questionnaire.farmer_name}: Today's Irrigation ({crop})"
            summary = f"Apply {irr_mm:.1f} mm irrigation today (root-zone depletion {float(state.get('dr_fraction', 0.0))*100:.0f}%)."

        return [
            TodayScreenCard(
                title=title,
                summary=summary,
                urgency="HIGH" if irr_mm > 12.0 else "NORMAL",
                demo_mode=demo,
                banner=banner,
            )
        ]


def generate_stakeout_summary(
    *,
    plot_name: str,
    crop_id: str,
    row_spacing_m: float,
    plant_spacing_m: float,
    n_rows: int,
    plants_per_row: int,
) -> str:
    """Generate printable field stake-out sheet summary."""
    total = n_rows * plants_per_row
    row_ft = row_spacing_m / 0.3048
    plant_in = plant_spacing_m / 0.0254
    return (
        f"STAKE-OUT SHEET: {plot_name} | Crop: {crop_id}\n"
        f"Row spacing: {row_spacing_m:.2f} m ({row_ft:.2f} ft) | Plant spacing: {plant_spacing_m:.2f} m ({plant_in:.1f} in)\n"
        f"Layout: {n_rows} rows x {plants_per_row} plants/row = {total} plants\n"
    )
