# Zones Package (`farm_twin.zones`)

The `zones` package provides spatial partitioning of plots into granular management zones and 3D obstacle modeling.

---

## Public Entry Points

- `Zone`: Represents a distinct management unit within a plot with independent crop, planting system, and irrigation technology.
- `ZoneLayout`: The complete spatial layout of a plot, enforcing strict area conservation.
- `Obstacle`: 3D obstacles (trees, buildings, agrivoltaic arrays) with height and uncertainty for shadow modeling.
- `ZoneAreaConservationError`: Exception raised when zone areas do not sum to plot area.

---

## Minimal Runnable Example

```python
from farm_twin.zones import Zone, ZoneLayout, Obstacle

# 1. Define zones summing to plot area (74.3224 m² = 800 sq ft)
plot_area = 74.322429
z1 = Zone(
    zone_id="z_01",
    plot_id="plot_01",
    name="Zone A - Drip Wheat",
    area_m2=40.0,
    land_use="cropland",
    crop_id="wheat",
    irrigation_type="drip",
)
z2 = Zone(
    zone_id="z_02",
    plot_id="plot_01",
    name="Zone B - Mustard",
    area_m2=34.322429,
    land_use="cropland",
    crop_id="mustard",
    irrigation_type="drip",
)

# 2. Attach an obstacle (e.g. boundary tree casting shadows)
tree = Obstacle(
    obstacle_id="obs_01",
    name="Field Boundary Khejri",
    geometry=[(0, 0), (2, 0), (2, 2), (0, 2)],
    height_m=5.0,
    height_sigma_m=0.3,
    kind="tree",
)

# 3. Assemble layout (enforces Rule R14: residual <= 0.05 sq ft / 0.0046 m²)
layout = ZoneLayout(
    layout_id="lay_01",
    plot_id="plot_01",
    plot_area_m2=plot_area,
    zones=[z1, z2],
    obstacles=[tree],
)
```

---

## Invariants & Warnings

- **Rule R14 Conservation**: $\left|\sum \text{area}(\text{zone}_i) - \text{plot\_area}\right| \le 0.004645\text{ m}^2$ (0.05 sq ft). Violations immediately raise `ZoneAreaConservationError`.
- **Lock Flag**: Optimizers and autonomous agents must check `zone.lock_flag` before reallocating crop choices or changing land use.
