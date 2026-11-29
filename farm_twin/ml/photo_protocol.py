"""Field photo metadata protocol and validation flags."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, field_validator


class PhotoMetadata(BaseModel):
    model_config = ConfigDict(extra="forbid")
    captured_at: datetime | None = None
    field_id: str | None = None
    camera_height_m: float | None = None
    row_marker_length_m: float | None = None
    photo_kind: str | None = None
    days_after_sowing: int | None = None
    days_since_last_canopy: int | None = None

    @field_validator("captured_at")
    @classmethod
    def timestamp_is_aware(cls, value: datetime | None) -> datetime | None:
        if value is not None and value.tzinfo is None:
            raise ValueError("captured_at must be timezone-aware")
        return value


class PhotoValidation(BaseModel):
    valid: bool
    flags: list[str]


def validate_photo_metadata(metadata: dict[str, object]) -> PhotoValidation:
    photo = PhotoMetadata.model_validate(metadata)
    flags: list[str] = []
    for key in ("captured_at", "field_id", "camera_height_m", "row_marker_length_m"):
        if getattr(photo, key) is None:
            flags.append(f"missing_{key}")
    if photo.camera_height_m is not None and not 1.0 <= photo.camera_height_m <= 1.2:
        flags.append("camera_height_out_of_protocol")
    if photo.row_marker_length_m is not None and photo.row_marker_length_m != 1.0:
        flags.append("one_metre_row_marker_missing")
    if photo.photo_kind == "stand_count" and photo.days_after_sowing != 14:
        flags.append("stand_count_should_be_14_days_after_sowing")
    if photo.photo_kind == "canopy" and photo.days_since_last_canopy is not None and photo.days_since_last_canopy > 7:
        flags.append("weekly_canopy_photo_overdue")
    return PhotoValidation(valid=not flags, flags=flags)
