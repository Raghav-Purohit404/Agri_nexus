"""farm_twin/spacing/profile.py

CropSpacingProfile and standard crop spacing parameters.
Calculates rectangular and triangular densities, border fractions, and CC0.
"""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Mapping

from farm_twin.spacing.taxonomy import CropGeometryCategory


@dataclass(frozen=True)
class CropSpacingProfile:
    """Plant spacing geometry and initial canopy cover parameters for a crop.

    Attributes:
        crop_id: Unique crop identifier.
        category: C1-C14 crop geometry classification.
        row_spacing_min_m: Minimum recommended row spacing in meters.
        row_spacing_typ_m: Typical recommended row spacing in meters.
        row_spacing_max_m: Maximum recommended row spacing in meters.
        plant_spacing_min_m: Minimum in-row plant spacing in meters.
        plant_spacing_typ_m: Typical in-row plant spacing in meters.
        plant_spacing_max_m: Maximum in-row plant spacing in meters.
        seed_cover_cm2: Canopy cover of a single seedling at emergence in cm².
        citation: Agronomic reference or field trial provenance.
        provenance: 5-way provenance classification ('MEASURED', 'ESTIMATED', 'IMPORTED').
    """

    crop_id: str
    category: CropGeometryCategory
    row_spacing_min_m: float
    row_spacing_typ_m: float
    row_spacing_max_m: float
    plant_spacing_min_m: float
    plant_spacing_typ_m: float
    plant_spacing_max_m: float
    seed_cover_cm2: float = 6.0
    citation: str = "Indian Council of Agricultural Research (ICAR) Package of Practices"
    provenance: str = "IMPORTED"

    def calculate_density(self, row_spacing_m: float | None = None, plant_spacing_m: float | None = None) -> float:
        """Calculates planting density in plants/ha for rectangular arrangement.

        Formula: rho = 10000 / (s_row * s_plant)
        """
        sr = row_spacing_m if row_spacing_m is not None else self.row_spacing_typ_m
        sp = plant_spacing_m if plant_spacing_m is not None else self.plant_spacing_typ_m
        if sr <= 0.0 or sp <= 0.0:
            raise ValueError("Row and plant spacing must be strictly positive")
        return 10000.0 / (sr * sp)

    @staticmethod
    def calculate_triangular_density(spacing_m: float) -> float:
        """Calculates planting density in plants/ha for equilateral triangular / hexagonal grid.

        Area of equilateral triangle of side s is sqrt(3)/2 * s^2.
        Formula: rho = 10000 / ((sqrt(3)/2) * s^2) = 11547.005 / s^2
        """
        if spacing_m <= 0.0:
            raise ValueError("Spacing must be strictly positive")
        hex_factor = 2.0 / math.sqrt(3.0)  # ~1.1547
        return (10000.0 * hex_factor) / (spacing_m ** 2)

    def calculate_initial_canopy_cover(self, density_plants_per_ha: float | None = None) -> float:
        """Calculates Initial Canopy Cover (CC0) in m²/m² (dimensionless fraction).

        Formula: CC0 = rho * seed_cover(cm²) * 1e-8
        """
        rho = density_plants_per_ha if density_plants_per_ha is not None else self.calculate_density()
        return rho * self.seed_cover_cm2 * 1e-8


# Standard Spacing Library for Jodhpur Arid Pilot & Key Indian Crops
SPACING_LIBRARY: Mapping[str, CropSpacingProfile] = {
    "wheat": CropSpacingProfile(
        crop_id="wheat",
        category=CropGeometryCategory.C1_CLOSE_ROW_CEREALS,
        row_spacing_min_m=0.18,
        row_spacing_typ_m=0.225,
        row_spacing_max_m=0.25,
        plant_spacing_min_m=0.03,
        plant_spacing_typ_m=0.05,
        plant_spacing_max_m=0.08,
        seed_cover_cm2=4.5,
    ),
    "sorghum": CropSpacingProfile(
        crop_id="sorghum",
        category=CropGeometryCategory.C2_WIDE_ROW_CEREALS,
        row_spacing_min_m=0.40,
        row_spacing_typ_m=0.45,
        row_spacing_max_m=0.60,
        plant_spacing_min_m=0.10,
        plant_spacing_typ_m=0.15,
        plant_spacing_max_m=0.20,
        seed_cover_cm2=6.5,
    ),
    "pearl_millet": CropSpacingProfile(
        crop_id="pearl_millet",
        category=CropGeometryCategory.C2_WIDE_ROW_CEREALS,
        row_spacing_min_m=0.40,
        row_spacing_typ_m=0.45,
        row_spacing_max_m=0.50,
        plant_spacing_min_m=0.10,
        plant_spacing_typ_m=0.12,
        plant_spacing_max_m=0.15,
        seed_cover_cm2=5.0,
    ),
    "chickpea": CropSpacingProfile(
        crop_id="chickpea",
        category=CropGeometryCategory.C3_PULSES,
        row_spacing_min_m=0.25,
        row_spacing_typ_m=0.30,
        row_spacing_max_m=0.40,
        plant_spacing_min_m=0.08,
        plant_spacing_typ_m=0.10,
        plant_spacing_max_m=0.15,
        seed_cover_cm2=6.0,
    ),
    "mustard": CropSpacingProfile(
        crop_id="mustard",
        category=CropGeometryCategory.C4_OILSEEDS,
        row_spacing_min_m=0.30,
        row_spacing_typ_m=0.45,
        row_spacing_max_m=0.50,
        plant_spacing_min_m=0.10,
        plant_spacing_typ_m=0.15,
        plant_spacing_max_m=0.20,
        seed_cover_cm2=4.0,
    ),
    "cotton": CropSpacingProfile(
        crop_id="cotton",
        category=CropGeometryCategory.C5_FIBRE,
        row_spacing_min_m=0.75,
        row_spacing_typ_m=0.90,
        row_spacing_max_m=1.20,
        plant_spacing_min_m=0.15,
        plant_spacing_typ_m=0.225,
        plant_spacing_max_m=0.30,
        seed_cover_cm2=10.0,
    ),
    "tomato": CropSpacingProfile(
        crop_id="tomato",
        category=CropGeometryCategory.C6_SOLANACEOUS,
        row_spacing_min_m=0.60,
        row_spacing_typ_m=0.75,
        row_spacing_max_m=0.90,
        plant_spacing_min_m=0.30,
        plant_spacing_typ_m=0.45,
        plant_spacing_max_m=0.60,
        seed_cover_cm2=12.0,
    ),
    "potato": CropSpacingProfile(
        crop_id="potato",
        category=CropGeometryCategory.C8_ROOT_TUBER,
        row_spacing_min_m=0.50,
        row_spacing_typ_m=0.60,
        row_spacing_max_m=0.70,
        plant_spacing_min_m=0.15,
        plant_spacing_typ_m=0.20,
        plant_spacing_max_m=0.25,
        seed_cover_cm2=8.0,
    ),
    "cumin": CropSpacingProfile(
        crop_id="cumin",
        category=CropGeometryCategory.C10_SPICES,
        row_spacing_min_m=0.20,
        row_spacing_typ_m=0.30,
        row_spacing_max_m=0.35,
        plant_spacing_min_m=0.08,
        plant_spacing_typ_m=0.10,
        plant_spacing_max_m=0.12,
        seed_cover_cm2=3.5,
    ),
    "pomegranate": CropSpacingProfile(
        crop_id="pomegranate",
        category=CropGeometryCategory.C11_ORCHARD,
        row_spacing_min_m=4.0,
        row_spacing_typ_m=4.5,
        row_spacing_max_m=5.0,
        plant_spacing_min_m=3.5,
        plant_spacing_typ_m=4.0,
        plant_spacing_max_m=4.5,
        seed_cover_cm2=400.0,  # sapling initial crown cover
    ),
}
