"""farm_twin/personalization/profile.py

FarmerProfile and PreferenceProfile with Constant Relative Risk Aversion (CRRA) utility.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import math
from typing import Any, Mapping


@dataclass
class FarmerProfile:
    """Farmer personal and operational profile.

    Attributes:
        farmer_id: Unique identifier for the farmer.
        name: Farmer name.
        language: Interface language code ('hi', 'en', 'raj', etc.).
        literacy_mode: Literacy tier ('text', 'voice_preferred', 'icon_only').
        land_unit: Local display land unit ('bigha', 'sq_ft', 'acre', 'hectare').
        land_unit_sq_m: Conversion factor to square meters (e.g. 2500.0 for Jodhpur pucca bigha).
        consent: Explicit privacy and data usage consents.
    """

    farmer_id: str
    name: str = "Anonymous Farmer"
    language: str = "hi"
    literacy_mode: str = "text"
    land_unit: str = "bigha"
    land_unit_sq_m: float = 2500.0
    consent: dict[str, bool] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.literacy_mode not in ("text", "voice_preferred", "icon_only"):
            raise ValueError(f"Invalid literacy_mode: {self.literacy_mode}")
        if self.land_unit_sq_m <= 0:
            raise ValueError("land_unit_sq_m must be strictly positive")

    def to_square_meters(self, local_units: float) -> float:
        """Converts local land unit value to square meters."""
        return local_units * self.land_unit_sq_m

    def from_square_meters(self, sq_meters: float) -> float:
        """Converts square meters to local land unit value."""
        return sq_meters / self.land_unit_sq_m


@dataclass(frozen=True)
class PreferenceProfile:
    """Farmer financial risk preferences using CRRA utility and CVaR weighting.

    CRRA Utility Function:
        U(w) = w^(1 - gamma) / (1 - gamma)  if gamma != 1
        U(w) = ln(w)                       if gamma == 1

    Attributes:
        gamma: CRRA coefficient of relative risk aversion (gamma >= 0, typical range [0, 5]).
               gamma=0 is risk-neutral; gamma=1 is logarithmic; gamma > 1 is risk-averse.
        cvar_weight: Weight lambda in [0, 1] applied to the CVaR risk term in multi-objective planning.
        elicitation_answers: Questionnaire responses or lottery choices used to fit preferences.
        version: Profile elicitation version.
    """

    gamma: float = 1.0
    cvar_weight: float = 0.5
    elicitation_answers: Mapping[str, Any] = field(default_factory=dict)
    version: str = "1.0"

    def __post_init__(self) -> None:
        if self.gamma < 0.0 or self.gamma > 10.0:
            raise ValueError(f"gamma must be in [0, 10], got {self.gamma}")
        if not (0.0 <= self.cvar_weight <= 1.0):
            raise ValueError(f"cvar_weight must be in [0, 1], got {self.cvar_weight}")

    def utility(self, wealth: float) -> float:
        """Computes CRRA utility of non-zero positive wealth w.

        Raises:
            ValueError: If wealth <= 0 (CRRA utility is only defined on positive wealth).
        """
        if wealth <= 0.0:
            raise ValueError(f"Wealth must be strictly positive for CRRA evaluation, got {wealth}")

        if abs(self.gamma - 1.0) < 1e-9:
            return math.log(wealth)
        return math.pow(wealth, 1.0 - self.gamma) / (1.0 - self.gamma)
