"""farm_twin/spacing/engine.py

Planting point generator inside 2D boundary polygons with border setbacks,
orientation, and stand feasibility rules.
"""

from __future__ import annotations

from typing import Sequence, Tuple


class InfeasibleStandError(ValueError):
    """Raised when stand has < 2 full rows or < 4 plants/row."""
    pass


def calculate_border_fraction(width_m: float, length_m: float, border_setback_m: float) -> float:
    """Calculates border area fraction for a rectangular plot.

    Formula:
        f_border = 1 - ((W - 2b)(L - 2b)) / (W * L)
    """
    if width_m <= 0.0 or length_m <= 0.0:
        raise ValueError("Width and length must be strictly positive")
    if 2.0 * border_setback_m >= width_m or 2.0 * border_setback_m >= length_m:
        return 1.0  # entire plot is border

    net_area = (width_m - 2.0 * border_setback_m) * (length_m - 2.0 * border_setback_m)
    gross_area = width_m * length_m
    return 1.0 - (net_area / gross_area)


def _point_in_polygon(x: float, y: float, poly: Sequence[Tuple[float, float]]) -> bool:
    """Ray-casting algorithm to test if (x, y) is inside poly."""
    n = len(poly)
    inside = False
    p1x, p1y = poly[0]
    for i in range(1, n + 1):
        p2x, p2y = poly[i % n]
        if y > min(p1y, p2y):
            if y <= max(p1y, p2y):
                if x <= max(p1x, p2x):
                    if p1y != p2y:
                        xinters = (y - p1y) * (p2x - p1x) / (p2y - p1y) + p1x
                    if p1x == p2x or x <= xinters:
                        inside = not inside
        p1x, p1y = p2x, p2y
    return inside


class PlantingGridEngine:
    """Generates planting point coordinates inside boundary polygons."""

    def generate_grid(
        self,
        polygon_coords: Sequence[Tuple[float, float]],
        row_spacing_m: float,
        plant_spacing_m: float,
        border_setback_m: float = 0.5,
    ) -> Tuple[list[Tuple[float, float]], dict[str, int]]:
        """Generates planting points on an axis-aligned grid inside polygon_coords.

        Args:
            polygon_coords: Sequence of (x, y) vertices defining plot boundary.
            row_spacing_m: Distance between rows (y-axis step).
            plant_spacing_m: Distance between plants within a row (x-axis step).
            border_setback_m: Minimum buffer distance from boundary edge.

        Returns:
            Tuple of (points, info_dict) where points is a list of (x, y) coords.

        Raises:
            InfeasibleStandError: If < 2 full rows or < 4 plants/row are feasible.
        """
        if len(polygon_coords) < 3:
            raise ValueError("Polygon must have at least 3 vertices")
        if row_spacing_m <= 0.0 or plant_spacing_m <= 0.0:
            raise ValueError("Row and plant spacing must be positive")

        min_x = min(p[0] for p in polygon_coords)
        max_x = max(p[0] for p in polygon_coords)
        min_y = min(p[1] for p in polygon_coords)
        max_y = max(p[1] for p in polygon_coords)

        # Inset by border setback
        start_x = min_x + border_setback_m
        end_x = max_x - border_setback_m
        start_y = min_y + border_setback_m
        end_y = max_y - border_setback_m

        if start_x >= end_x or start_y >= end_y:
            raise InfeasibleStandError(
                f"Stand rejected: plot dimensions after border setback {border_setback_m}m "
                "leave no plantable interior area."
            )

        points: list[Tuple[float, float]] = []
        rows: list[list[Tuple[float, float]]] = []

        curr_y = start_y
        while curr_y <= end_y + 1e-6:
            row_points: list[Tuple[float, float]] = []
            curr_x = start_x
            while curr_x <= end_x + 1e-6:
                if _point_in_polygon(curr_x, curr_y, polygon_coords):
                    row_points.append((round(curr_x, 4), round(curr_y, 4)))
                curr_x += plant_spacing_m
            if row_points:
                rows.append(row_points)
                points.extend(row_points)
            curr_y += row_spacing_m

        num_rows = len(rows)
        plants_per_row = max((len(r) for r in rows), default=0)

        # Stand feasibility rule: < 2 full rows or < 4 plants/row rejected
        if num_rows < 2 or plants_per_row < 4:
            raise InfeasibleStandError(
                f"Stand rejected: insufficient viable geometry. "
                f"Found {num_rows} rows (minimum 2 required) and max {plants_per_row} "
                f"plants/row (minimum 4 required)."
            )

        info = {
            "num_rows": num_rows,
            "plants_per_row": plants_per_row,
            "total_points": len(points),
        }
        return points, info
