# Appendix B — Notation and units

## Shared symbols and units

| Symbol | Meaning | Typical unit or note |
|---|---|---|
| $t$ | time | day or timestamp |
| $	heta$ | model parameter vector | parameter-specific |
| $x$ | latent state or simulator output | typed state units |
| $y$ | observation | measurement-specific |
| $p(	heta)$ | prior density | density in declared coordinates |
| $p(	heta|y)$ | posterior density | conditional on model and evidence |
| $\sigma$ | standard uncertainty | same unit as value |
| $\Sigma$ | covariance matrix | products of variable units |
| $P$ | precipitation | mm/day internally |
| ET_0 | reference evapotranspiration | mm/day |
| $	heta_v$ | volumetric soil-water content | m³/m³ |
| $A$ | area | m² |
| $Y$ | yield | t/ha |
| $C$ | carbon stock or cash flow | state explicitly |
| $EIG$ | expected information gain | nats when natural log |
| $U$ | utility | scenario-specific |
| $K$ | kernel or Gram matrix | symmetric for standard kernels |

Symbols can be reused with different meanings in different disciplines; the chapter-local definition takes precedence. Internal engineering units follow the project convention: water mm and mm/day, lengths m, area m², soil water m³/m³, temperature °C, daily radiation MJ/m²/day, yield t/ha, nutrient kg/ha, finance INR, and energy kWh. Convert only at input/output boundaries and retain original imported values with provenance. Variance uses squared units; standard deviation uses the variable's unit. Do not compare quantities with different support, depth, averaging period or crop calendar merely because their symbols match.
