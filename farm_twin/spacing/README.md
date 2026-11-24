# Spacing Package (`farm_twin.spacing`)

The `spacing` package provides crop geometry taxonomies (C1–C14), density calculations, Initial Canopy Cover ($\text{CC}_0$) estimation, planting point generation inside 2D boundary polygons, Holliday/Duncan yield-density response modeling, and physical farmer stake-out guides.

---

## Public Entry Points

- `CropGeometryCategory`: C1 to C14 geometric classification of crops (broadacre cereals, pulses, solanaceous, orchard trees, etc.).
- `CropSpacingProfile`: Row and plant spacing parameters, theoretical densities, and $\text{CC}_0$ calculation.
- `SPACING_LIBRARY`: Agronomic defaults for key Indian arid and semi-arid crops.
- `PlantingGridEngine`: Generates discrete $(x_i, y_i)$ planting coordinates inside arbitrary convex or concave boundary polygons with border buffer setbacks.
- `holliday_yield` / `holliday_economic_optimum_density`: Economic optimum density $\rho^*$ maximizing net farm profit under seed costs.
- `duncan_yield`: Parabolic yield-density model capturing high-density yield depression.
- `generate_stakeout_sheet`: Printable farmer guide in local units (feet, inches, meters).

---

## Minimal Runnable Example

```python
from farm_twin.spacing import (
    SPACING_LIBRARY,
    PlantingGridEngine,
    holliday_economic_optimum_density,
    holliday_yield,
    generate_stakeout_sheet,
)

# 1. Lookup spacing profile and compute density and CC0
sorghum = SPACING_LIBRARY["sorghum"]
density = sorghum.calculate_density(row_spacing_m=0.45, plant_spacing_m=0.15)
# density -> 148,148 plants/ha
cc0 = sorghum.calculate_initial_canopy_cover(density)
# cc0 -> ~0.00963

# 2. Economic optimum density under Holliday yield model
# alpha = 0.5, beta = 0.01, P = 20 INR/kg, seed/planting cost = 0.40 INR/plant
rho_opt = holliday_economic_optimum_density(alpha=0.5, beta=0.01, price=20.0, c_plant=0.40)
# rho_opt -> 450 plants/ha
yield_opt = holliday_yield(rho_opt, alpha=0.5, beta=0.01)
# yield_opt -> 90 t/ha

# 3. Generate planting coordinates in a 10m x 10m plot
engine = PlantingGridEngine()
poly = [(0, 0), (10, 0), (10, 10), (0, 10)]
points, info = engine.generate_grid(poly, row_spacing_m=0.45, plant_spacing_m=0.15, border_setback_m=0.5)

# 4. Generate farmer stake-out sheet
sheet = generate_stakeout_sheet(
    crop_name="Sorghum (Jowar)",
    plot_name="Plot 1",
    area_m2=100.0,
    row_spacing_m=0.45,
    plant_spacing_m=0.15,
    border_setback_m=0.5,
    total_plants=len(points),
    display_unit="feet_inches",
)
```

---

## Known Limitations & Stand Feasibility Invariants

- **Stand Feasibility Rule**: Stand generation is rejected (`InfeasibleStandError`) if $< 2$ full rows or $< 4$ plants/row can fit inside the interior polygon after border setbacks.
- **Border Effects**: Small plots ($< 100\text{ m}^2$) have border area fractions exceeding $20\%$; edge plants experience higher solar radiation and lower competition, which must be accounted for during field yield extrapolations.
