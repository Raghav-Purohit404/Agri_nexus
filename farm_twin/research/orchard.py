"""Perennial observations with distinct flowering cycles and evidence classes."""
from datetime import date

from pydantic import BaseModel, ConfigDict, Field, model_validator


class OrchardCycle(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")
    orchard_id: str
    cycle_id: str
    bahar: str | None = None
    cultivar: str | None = None
    tree_age_years: float | None = Field(default=None, ge=0)
    bearing: bool | None = None
    irrigation_available: bool | None = None
    flowering_start: date | None = None
    flowering_end: date | None = None
    fruit_set_count: int | None = Field(default=None, ge=0)
    fruit_drop_count: int | None = Field(default=None, ge=0)
    marketable_kg: float | None = Field(default=None, ge=0)
    source: str
    provenance: str

    @model_validator(mode="after")
    def dates(self) -> "OrchardCycle":
        if self.flowering_start and self.flowering_end and self.flowering_end < self.flowering_start:
            raise ValueError("flowering interval is reversed")
        if (self.fruit_set_count is not None and self.fruit_drop_count is not None
                and self.fruit_drop_count > self.fruit_set_count):
            raise ValueError("fruit drop exceeds recorded set")
        return self


def exposure_conclusion(*, anomaly: bool, exposed: bool | None, damage: float | None = None) -> dict[str, object]:
    return dict(climate_anomaly=anomaly, vulnerable_stage_exposure=exposed, observed_damage=damage,
                estimated_yield_loss=None, causal_attribution="INSUFFICIENT_EVIDENCE")
