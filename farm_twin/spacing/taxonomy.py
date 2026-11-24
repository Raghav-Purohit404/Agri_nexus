"""farm_twin/spacing/taxonomy.py

C1-C14 Crop Geometry Categories and taxonomy mapping.
"""

from __future__ import annotations

from enum import Enum


class CropGeometryCategory(str, Enum):
    """Fourteen standard crop geometry categories C1 to C14."""
    C1_CLOSE_ROW_CEREALS = "C1"          # Wheat, barley (15-22.5 cm rows, solid drill)
    C2_WIDE_ROW_CEREALS = "C2"           # Maize, sorghum, pearl millet (45-75 cm rows)
    C3_PULSES = "C3"                     # Chickpea, mung, urad, pigeon pea (30-45 cm rows)
    C4_OILSEEDS = "C4"                   # Mustard, sesame, groundnut (30-45 cm rows)
    C5_FIBRE = "C5"                      # Cotton (60-120 cm rows)
    C6_SOLANACEOUS = "C6"                # Tomato, brinjal, chilli (60-90 cm rows, transplants)
    C7_CUCURBITS = "C7"                  # Watermelon, musk melon, cucumber (1.5-2.5 m rows, vines)
    C8_ROOT_TUBER = "C8"                 # Potato, onion, garlic (15-60 cm rows, ridges/beds)
    C9_LEAFY = "C9"                      # Spinach, fenugreek/methi, coriander (15-20 cm rows)
    C10_SPICES = "C10"                   # Cumin, fennel, coriander (25-30 cm rows)
    C11_ORCHARD = "C11"                  # Pomegranate, ber, date palm, citrus (3-6 m square/triangular)
    C12_AGROFORESTRY = "C12"             # Khejri, neem, subabul (border or 8-12 m grid)
    C13_FODDER = "C13"                   # Napier grass, lucerne (close rows or clumps)
    C14_PERENNIAL_PLANTATION = "C14"     # Sugarcane, banana (90-150 cm rows)


_CROP_TO_CATEGORY: dict[str, CropGeometryCategory] = {
    # C1
    "wheat": CropGeometryCategory.C1_CLOSE_ROW_CEREALS,
    "barley": CropGeometryCategory.C1_CLOSE_ROW_CEREALS,
    # C2
    "sorghum": CropGeometryCategory.C2_WIDE_ROW_CEREALS,
    "jowar": CropGeometryCategory.C2_WIDE_ROW_CEREALS,
    "pearl_millet": CropGeometryCategory.C2_WIDE_ROW_CEREALS,
    "bajra": CropGeometryCategory.C2_WIDE_ROW_CEREALS,
    "maize": CropGeometryCategory.C2_WIDE_ROW_CEREALS,
    # C3
    "chickpea": CropGeometryCategory.C3_PULSES,
    "gram": CropGeometryCategory.C3_PULSES,
    "mung": CropGeometryCategory.C3_PULSES,
    "urad": CropGeometryCategory.C3_PULSES,
    "pigeonpea": CropGeometryCategory.C3_PULSES,
    # C4
    "mustard": CropGeometryCategory.C4_OILSEEDS,
    "sarson": CropGeometryCategory.C4_OILSEEDS,
    "sesame": CropGeometryCategory.C4_OILSEEDS,
    "groundnut": CropGeometryCategory.C4_OILSEEDS,
    # C5
    "cotton": CropGeometryCategory.C5_FIBRE,
    # C6
    "tomato": CropGeometryCategory.C6_SOLANACEOUS,
    "brinjal": CropGeometryCategory.C6_SOLANACEOUS,
    "eggplant": CropGeometryCategory.C6_SOLANACEOUS,
    "chilli": CropGeometryCategory.C6_SOLANACEOUS,
    # C7
    "watermelon": CropGeometryCategory.C7_CUCURBITS,
    "muskmelon": CropGeometryCategory.C7_CUCURBITS,
    "cucumber": CropGeometryCategory.C7_CUCURBITS,
    # C8
    "potato": CropGeometryCategory.C8_ROOT_TUBER,
    "onion": CropGeometryCategory.C8_ROOT_TUBER,
    "garlic": CropGeometryCategory.C8_ROOT_TUBER,
    # C9
    "spinach": CropGeometryCategory.C9_LEAFY,
    "palak": CropGeometryCategory.C9_LEAFY,
    "fenugreek": CropGeometryCategory.C9_LEAFY,
    "methi": CropGeometryCategory.C9_LEAFY,
    # C10
    "cumin": CropGeometryCategory.C10_SPICES,
    "jeera": CropGeometryCategory.C10_SPICES,
    "coriander": CropGeometryCategory.C10_SPICES,
    "fennel": CropGeometryCategory.C10_SPICES,
    "saunf": CropGeometryCategory.C10_SPICES,
    # C11
    "pomegranate": CropGeometryCategory.C11_ORCHARD,
    "anar": CropGeometryCategory.C11_ORCHARD,
    "ber": CropGeometryCategory.C11_ORCHARD,
    "date_palm": CropGeometryCategory.C11_ORCHARD,
    "citrus": CropGeometryCategory.C11_ORCHARD,
    # C12
    "khejri": CropGeometryCategory.C12_AGROFORESTRY,
    "neem": CropGeometryCategory.C12_AGROFORESTRY,
    "subabul": CropGeometryCategory.C12_AGROFORESTRY,
    # C13
    "lucerne": CropGeometryCategory.C13_FODDER,
    "napier": CropGeometryCategory.C13_FODDER,
    # C14
    "sugarcane": CropGeometryCategory.C14_PERENNIAL_PLANTATION,
    "banana": CropGeometryCategory.C14_PERENNIAL_PLANTATION,
}


def get_crop_geometry_category(crop_name_or_id: str) -> CropGeometryCategory:
    """Returns the C1-C14 geometry category for a crop identifier or common name.

    Defaults to C1_CLOSE_ROW_CEREALS if unknown.
    """
    key = crop_name_or_id.lower().replace("-", "_").strip()
    return _CROP_TO_CATEGORY.get(key, CropGeometryCategory.C1_CLOSE_ROW_CEREALS)
