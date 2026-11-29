"""Shared structured coach contracts for values that remain unidentified."""

from pydantic import BaseModel, ConfigDict, Field


class NotIdentifiedState(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    param: str
    reason: str
    suggested_measurement: str
    expected_gain: float | None = Field(default=None, ge=0)
