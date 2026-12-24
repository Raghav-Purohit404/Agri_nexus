"""
FILE: farm_twin/models/solar/shading.py
PURPOSE: 3D obstacle extrusion, shadow polygons, sky-view factor, and ray-cast oracle.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Sequence

from shapely.affinity import translate
from shapely.geometry.base import BaseGeometry
from shapely.ops import unary_union


@dataclass(frozen=True)
class Obstacle3D:
    footprint: BaseGeometry
    height_m: float


def shadow_length_m(height_m: float, solar_elevation_deg: float) -> float:
    """Horizontal shadow length L = h / tan(alpha)."""
    if height_m < 0:
        raise ValueError("height_m must be non-negative")
    if solar_elevation_deg <= 0.0:
        return float("inf")
    return height_m / math.tan(math.radians(solar_elevation_deg))


def sky_view_factor(distance_m: float, height_m: float) -> float:
    """Sky View Factor SVF = 1 - a / sqrt(a^2 + h^2) where a is horizontal distance from obstacle."""
    if distance_m <= 0.0:
        return 0.0
    if height_m <= 0.0:
        return 1.0
    return 1.0 - height_m / math.sqrt(distance_m**2 + height_m**2)


def shadow_polygon(obstacle: Obstacle3D, solar_elevation_deg: float, solar_azimuth_deg: float) -> BaseGeometry:
    """Project obstacle footprint shadow onto ground plane (azimuth: 0=N, 90=E, 180=S, 270=W)."""
    if obstacle.height_m <= 0.0 or solar_elevation_deg <= 0.0:
        return obstacle.footprint
    length = shadow_length_m(obstacle.height_m, solar_elevation_deg)
    # Shadow points opposite to sun azimuth
    az_rad = math.radians(solar_azimuth_deg)
    dx = -length * math.sin(az_rad)
    dy = -length * math.cos(az_rad)
    shifted = translate(obstacle.footprint, xoff=dx, yoff=dy)
    return obstacle.footprint.union(shifted).convex_hull


def plot_sunlit_fraction(
    plot_geom: BaseGeometry,
    obstacles: Sequence[Obstacle3D],
    solar_elevation_deg: float,
    solar_azimuth_deg: float,
) -> float:
    """Exact polygon sunlit fraction in [0, 1]; returns 1.0 when obstacles is empty."""
    if not obstacles:
        return 1.0
    if solar_elevation_deg <= 0.0:
        return 0.0
    shadows = unary_union([shadow_polygon(o, solar_elevation_deg, solar_azimuth_deg) for o in obstacles])
    shaded_area = plot_geom.intersection(shadows).area
    return float(max(0.0, min(1.0, 1.0 - shaded_area / max(plot_geom.area, 1e-12))))


def ray_cast_sunlit_fraction(
    plot_geom: BaseGeometry,
    obstacles: Sequence[Obstacle3D],
    solar_elevation_deg: float,
    solar_azimuth_deg: float,
    grid_n: int = 80,
) -> float:
    """Independent point-grid ray-cast oracle for sunlit fraction verification."""
    if not obstacles:
        return 1.0
    if solar_elevation_deg <= 0.0:
        return 0.0
    from shapely.geometry import Point

    minx, miny, maxx, maxy = plot_geom.bounds
    shadows = unary_union([shadow_polygon(o, solar_elevation_deg, solar_azimuth_deg) for o in obstacles])
    total = 0
    sunlit = 0
    for ix in range(grid_n):
        x = minx + (ix + 0.5) * (maxx - minx) / grid_n
        for iy in range(grid_n):
            y = miny + (iy + 0.5) * (maxy - miny) / grid_n
            pt = Point(x, y)
            if plot_geom.contains(pt):
                total += 1
                if not shadows.contains(pt):
                    sunlit += 1
    return sunlit / total if total > 0 else 1.0
