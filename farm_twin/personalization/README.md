# Personalization Package (`farm_twin.personalization`)

The `personalization` package manages farmer-specific identity, vernacular display settings, CRRA risk preferences, capital and operational constraints, and local agronomic knowledge.

---

## Public Entry Points

- `FarmerProfile`: Vernacular language, literacy preference, land unit scaling, and consent.
- `PreferenceProfile`: Constant Relative Risk Aversion (CRRA) utility and CVaR weighting for economic optimization.
- `ConstraintSet`: Seasonal labour limits, cashflow caps, credit availability, and 3-phase power supply constraints.
- `LocalKnowledgeEntry`: Indigenous agronomic practices and observations with provenance confidence tracking.

---

## Minimal Runnable Example

```python
from farm_twin.personalization import FarmerProfile, PreferenceProfile, ConstraintSet

# 1. Instantiate farmer profile with Jodhpur vernacular units (1 pucca bigha = 2500 m²)
farmer = FarmerProfile(
    farmer_id="farmer_01",
    language="hi",
    literacy_mode="voice_preferred",
    land_unit="bigha",
    land_unit_sq_m=2500.0,
    consent={"satellite_tracking": True},
)

# 2. Evaluate CRRA utility under risk aversion gamma = 2.0
prefs = PreferenceProfile(gamma=2.0, cvar_weight=0.5)
wealth_inr = 50000.0
utility = prefs.utility(wealth_inr)

# 3. Define holding constraints
constraints = ConstraintSet(
    labour_person_days_per_week={1: 14.0, 2: 14.0, 10: 28.0},
    monthly_cash={1: 100000.0},
    credit_limit_inr=200000.0,
    power_supply_hours_per_day=6.0,
    equipment=["drip_lateral", "tractor_50hp"],
)
```

---

## Known Limitations & Warning

- **CRRA Domain**: CRRA utility requires strictly positive net wealth ($w > 0$). Negative returns or bankruptcies must be bounded or handled via piecewise penalty functions.
- **Vernacular Units**: Land units (bigha, biswa) vary across tehsils; conversion factors must always be explicitly validated against the holding's `local_epsg` and property registration.
