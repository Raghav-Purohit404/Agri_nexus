"""Vision and measurement helpers with unvalidated estimates explicitly flagged."""

from .canopy import CanopyObservation, estimate_green_fraction
from .counting import PlantCounter, gaussian_density_loss, gaussian_point_target, integrate_density_map
from .design_power import PowerDesign, calculate_design_power
from .metrics import emergence_error_pp, relative_count_error
from .photo_protocol import PhotoMetadata, PhotoValidation, validate_photo_metadata
from .splits import assert_no_split_leakage, split_by_date_field

__all__ = [
    "CanopyObservation",
    "PhotoMetadata",
    "PhotoValidation",
    "PlantCounter",
    "PowerDesign",
    "assert_no_split_leakage",
    "calculate_design_power",
    "emergence_error_pp",
    "estimate_green_fraction",
    "gaussian_density_loss",
    "gaussian_point_target",
    "integrate_density_map",
    "relative_count_error",
    "split_by_date_field",
    "validate_photo_metadata",
]
