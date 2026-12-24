"""Declare crop capabilities independently from parameter availability."""
from dataclasses import dataclass

from farm_twin.models.crop.crop_library import list_crops


@dataclass(frozen=True)
class CropCapability:
    crop: str
    weather_exposure: bool
    stage_model: str
    soil_water: bool
    yield_model: str
    field_validated: bool
    cycles: str


def crop_capability(crop: str) -> CropCapability:
    key = crop.lower().replace(" ", "_")
    library = {c.crop_id: c for c in list_crops()}
    if key == "guava":
        return CropCapability(key, True, "requires fitted bahar-specific records", True, "UNSUPPORTED", False, "multiple")
    if key not in library:
        return CropCapability(key, True, "requires dated stage records", True, "UNSUPPORTED", False, "unspecified")
    params = library[key]
    return CropCapability(key, True, "requires dated stage records", True,
                          "reference fixture only" if params.status == "REFERENCE_PARAMS_UNVALIDATED" else "PLACEHOLDER",
                          params.validated, "annual or crop-specific")
