"""farm_twin/zones/layout.py

Management zones, obstacles, and strict zone area conservation enforcement (Rule R14).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Sequence

# Rule R14: Zone areas must sum to plot area within 0.05 sq ft (0.004645152 m²)
ZONE_AREA_CONSERVATION_TOLERANCE_M2 = 0.05 * 0.09290304


class ZoneAreaConservationError(ValueError):
    """Raised when zone areas do not sum to the parent plot area within tolerance."""
    pass


@dataclass
class Zone:
    """A distinct management sub-zone within a plot.

    Attributes:
        zone_id: Unique identifier for the zone.
        plot_id: ID of parent plot.
        name: Human-readable name (e.g. "Zone A - Drip Intercropped").
        area_m2: Area of the zone in square meters.
        land_use: Zone land use category ('cropland', 'orchard', 'fallow', 'pv_strip').
        crop_id: Active crop ID if cropland.
        planting_system: Planting geometry or system ID (e.g. 'single_row', 'paired_row', 'basin').
        irrigation_type: Irrigation technology ('drip', 'flood', 'sprinkler', 'rainfed').
        amendments: Soil amendments applied to this specific zone.
        lock_flag: If True, mathematical optimizers cannot modify the allocation or crop choice.
        geometry: Optional list of (x, y) coordinates defining boundary polygon.
    """

    zone_id: str
    plot_id: str
    name: str
    area_m2: float
    land_use: str = "cropland"
    crop_id: str | None = None
    planting_system: str | None = None
    irrigation_type: str = "drip"
    amendments: list[str] = field(default_factory=list)
    lock_flag: bool = False
    geometry: Sequence[tuple[float, float]] | None = None

    def __post_init__(self) -> None:
        if self.area_m2 <= 0.0:
            raise ValueError(f"Zone area must be strictly positive, got {self.area_m2}")


@dataclass(frozen=True)
class Obstacle:
    """A 3D physical obstacle that casts shadows or occupies ground area.

    Attributes:
        obstacle_id: Unique obstacle identifier.
        name: Description (e.g. "Boundary Khejri Tree").
        geometry: Base polygon coordinates as sequence of (x, y) points in plot-local CRS.
        height_m: Height of the obstacle in meters.
        height_sigma_m: Uncertainty (1-sigma standard deviation) in obstacle height.
        kind: Classification ('tree', 'building', 'pv_array', 'pole', 'wall').
    """

    obstacle_id: str
    name: str
    geometry: Sequence[tuple[float, float]]
    height_m: float
    height_sigma_m: float = 0.0
    kind: str = "tree"

    def __post_init__(self) -> None:
        if self.height_m < 0.0:
            raise ValueError(f"Obstacle height must be non-negative, got {self.height_m}")
        if self.height_sigma_m < 0.0:
            raise ValueError(f"height_sigma_m must be non-negative, got {self.height_sigma_m}")
        valid_kinds = ("tree", "building", "pv_array", "pole", "wall")
        if self.kind not in valid_kinds:
            raise ValueError(f"Invalid obstacle kind: {self.kind}. Must be one of {valid_kinds}")


@dataclass
class ZoneLayout:
    """A versioned spatial partition of a plot into one or more management zones.

    Enforces Rule R14: The sum of zone areas must equal the plot area within
    0.05 sq ft (0.0046 m²).
    """

    layout_id: str
    plot_id: str
    plot_area_m2: float
    zones: Sequence[Zone]
    obstacles: Sequence[Obstacle] = field(default_factory=tuple)
    version: int = 1

    def __post_init__(self) -> None:
        if not self.zones:
            raise ValueError("ZoneLayout must contain at least one Zone")
        if self.plot_area_m2 <= 0.0:
            raise ValueError(f"plot_area_m2 must be positive, got {self.plot_area_m2}")

        total_area = sum(z.area_m2 for z in self.zones)
        residual = abs(total_area - self.plot_area_m2)
        if residual > ZONE_AREA_CONSERVATION_TOLERANCE_M2:
            raise ZoneAreaConservationError(
                f"Zone area conservation violated: zones sum to {total_area:.6f} m², "
                f"but plot area is {self.plot_area_m2:.6f} m² (discrepancy: {residual:.6f} m², "
                f"tolerance: {ZONE_AREA_CONSERVATION_TOLERANCE_M2:.6f} m² / 0.05 sq ft)."
            )

    @property
    def total_zone_area_m2(self) -> float:
        return sum(z.area_m2 for z in self.zones)

    @property
    def is_single_zone(self) -> bool:
        """Returns True if the plot is represented by a single monolithic zone."""
        return len(self.zones) == 1
