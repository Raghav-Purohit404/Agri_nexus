"""farm_twin.spacing

Crop planting geometry, C1-C14 taxonomy, yield-density models, and stake-out tools.
"""

from __future__ import annotations

from farm_twin.spacing.taxonomy import CropGeometryCategory, get_crop_geometry_category
from farm_twin.spacing.profile import CropSpacingProfile, SPACING_LIBRARY
from farm_twin.spacing.engine import (
    PlantingGridEngine,
    InfeasibleStandError,
    calculate_border_fraction,
)
from farm_twin.spacing.density import (
    holliday_yield,
    holliday_economic_optimum_density,
    duncan_yield,
)
from farm_twin.spacing.stakeout import StakeoutSheet, generate_stakeout_sheet

__all__ = [
    "CropGeometryCategory",
    "get_crop_geometry_category",
    "CropSpacingProfile",
    "SPACING_LIBRARY",
    "PlantingGridEngine",
    "InfeasibleStandError",
    "calculate_border_fraction",
    "holliday_yield",
    "holliday_economic_optimum_density",
    "duncan_yield",
    "StakeoutSheet",
    "generate_stakeout_sheet",
]
