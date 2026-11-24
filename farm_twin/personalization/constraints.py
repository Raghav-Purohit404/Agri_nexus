"""farm_twin/personalization/constraints.py

Operational, financial, and physical constraint sets for a farm holding.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Mapping, Sequence


@dataclass(frozen=True)
class ConstraintSet:
    """Operational and financial constraints bound to a farm holding.

    Attributes:
        labour_person_days_per_week: Monthly availability of farm labour in person-days per week (month 1-12).
        monthly_cash: Working capital / cash reserve available per calendar month in INR (month 1-12).
        credit_limit_inr: Maximum borrowing capacity in INR.
        credit_interest_annual_pct: Annual borrowing interest rate as a percentage.
        power_supply_hours_per_day: Daily three-phase electricity availability in hours (0 to 24).
        equipment: List of available machinery, implements, and irrigation infrastructure.
    """

    labour_person_days_per_week: Mapping[int, float] = field(default_factory=dict)
    monthly_cash: Mapping[int, float] = field(default_factory=dict)
    credit_limit_inr: float = 0.0
    credit_interest_annual_pct: float = 7.0
    power_supply_hours_per_day: float = 6.0
    equipment: Sequence[str] = field(default_factory=tuple)

    def __post_init__(self) -> None:
        for month, days in self.labour_person_days_per_week.items():
            if days < 0.0:
                raise ValueError(f"labour person-days must be non-negative for month {month}, got {days}")
        if self.credit_limit_inr < 0.0:
            raise ValueError(f"credit_limit_inr must be non-negative, got {self.credit_limit_inr}")
        if self.credit_interest_annual_pct < 0.0:
            raise ValueError(
                f"credit_interest_annual_pct must be non-negative, got {self.credit_interest_annual_pct}"
            )
        if not (0.0 <= self.power_supply_hours_per_day <= 24.0):
            raise ValueError(
                f"power_supply_hours_per_day must be in [0, 24], got {self.power_supply_hours_per_day}"
            )
