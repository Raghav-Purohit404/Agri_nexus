"""farm_twin/spacing/stakeout.py

Stakeout sheet generator translating agronomic planting grids into farmer-friendly
physical instructions in vernacular and local units (feet, inches, meters).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

DisplayUnitType = Literal["metric", "feet_inches"]


@dataclass
class StakeoutSheet:
    """Farmer-facing physical field planting layout sheet.

    Attributes:
        crop_name: Vernacular / English crop label.
        plot_name: Name of the plot or zone.
        area_m2: Ground area in square meters.
        row_spacing_m: Distance between rows in meters.
        plant_spacing_m: Distance between plants in meters.
        border_setback_m: Buffer setback from plot edge in meters.
        total_plants: Total seed or sapling count required.
        row_spacing_display: Formatted row spacing in display units.
        plant_spacing_display: Formatted in-row spacing in display units.
        border_setback_display: Formatted border setback in display units.
        instructions: Step-by-step physical alignment guidance for field workers.
    """

    crop_name: str
    plot_name: str
    area_m2: float
    row_spacing_m: float
    plant_spacing_m: float
    border_setback_m: float
    total_plants: int
    row_spacing_display: str
    plant_spacing_display: str
    border_setback_display: str
    instructions: list[str]


def _format_distance(meters: float, display_unit: DisplayUnitType) -> str:
    """Formats distance into vernacular feet/inches or meters."""
    if display_unit == "feet_inches":
        total_inches = meters / 0.0254
        feet = int(total_inches // 12)
        inches = round(total_inches % 12, 1)
        if feet > 0 and inches > 0:
            return f"{feet} ft {inches} in ({meters:.2f} m)"
        elif feet > 0:
            return f"{feet} ft ({meters:.2f} m)"
        return f"{inches} in ({meters:.2f} m)"
    return f"{meters:.2f} m ({meters * 100:.0f} cm)"


def generate_stakeout_sheet(
    crop_name: str,
    plot_name: str,
    area_m2: float,
    row_spacing_m: float,
    plant_spacing_m: float,
    border_setback_m: float,
    total_plants: int,
    display_unit: DisplayUnitType = "feet_inches",
) -> StakeoutSheet:
    """Generates a field stakeout guide with measurements converted to farmer units."""
    row_disp = _format_distance(row_spacing_m, display_unit)
    plant_disp = _format_distance(plant_spacing_m, display_unit)
    border_disp = _format_distance(border_setback_m, display_unit)

    instructions = [
        f"1. Measure a perimeter boundary setback of {border_disp} inward from all plot boundaries.",
        f"2. Drive reference wooden stakes along the baseline at row intervals of {row_disp}.",
        "3. Stretch alignment twine between opposing boundary stakes to mark straight planting furrows.",
        f"4. Dibble seeds or transplant seedlings along each twine line at {plant_disp} spacing.",
        f"5. Total seed/sapling requirement for this area: {total_plants} units (+5% extra buffer).",
    ]

    return StakeoutSheet(
        crop_name=crop_name,
        plot_name=plot_name,
        area_m2=area_m2,
        row_spacing_m=row_spacing_m,
        plant_spacing_m=plant_spacing_m,
        border_setback_m=border_setback_m,
        total_plants=total_plants,
        row_spacing_display=row_disp,
        plant_spacing_display=plant_disp,
        border_setback_display=border_disp,
        instructions=instructions,
    )
