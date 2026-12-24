"""SQLAlchemy 2 mappings for persistence; observation, estimate and prediction remain separate."""

from __future__ import annotations

from datetime import date, datetime
from typing import Any
from uuid import UUID

from geoalchemy2 import Geometry
from sqlalchemy import (
    ARRAY,
    BigInteger,
    CHAR,
    CheckConstraint,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    LargeBinary,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID as PGUUID
from sqlalchemy.dialects.postgresql import TSTZRANGE
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class PropertyORM(Base):
    __tablename__ = "property"
    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    owner_id: Mapped[str | None] = mapped_column(Text)
    country_iso: Mapped[str] = mapped_column(CHAR(2), nullable=False)
    region_code: Mapped[str | None] = mapped_column(Text)
    tz: Mapped[str] = mapped_column(Text, nullable=False, server_default="Asia/Kolkata")
    ref_point: Mapped[Any | None] = mapped_column(Geometry("POINT", srid=4326, spatial_index=False), nullable=True)
    local_epsg: Mapped[int] = mapped_column(Integer, nullable=False)
    currency: Mapped[str] = mapped_column(CHAR(3), nullable=False, server_default="INR")
    land_unit_factors: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, server_default=text("'{}'::jsonb"))
    metadata_json: Mapped[dict[str, Any]] = mapped_column("metadata", JSONB, nullable=False, server_default=text("'{}'::jsonb"))
    created_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), server_default=text("now()"))
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class PlotORM(Base):
    __tablename__ = "plot"
    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    property_id: Mapped[UUID | None] = mapped_column(ForeignKey("property.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(Text, nullable=False)
    geom: Mapped[Any | None] = mapped_column(Geometry("POLYGON", srid=4326, spatial_index=False), nullable=True)
    area_m2: Mapped[float | None] = mapped_column(Float, nullable=True)
    eligible_uses: Mapped[list[str]] = mapped_column(ARRAY(Text), nullable=False)
    land_use: Mapped[str] = mapped_column(Text, nullable=False)
    elevation_m: Mapped[float | None] = mapped_column(Float)
    slope_deg: Mapped[float | None] = mapped_column(Float)
    aspect_deg: Mapped[float | None] = mapped_column(Float)
    metadata_json: Mapped[dict[str, Any]] = mapped_column("metadata", JSONB, nullable=False, server_default=text("'{}'::jsonb"))
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    __table_args__ = (
        UniqueConstraint("property_id", "name"),
        Index("plot_geom_gix", "geom", postgresql_using="gist"),
    )


class VariableDefORM(Base):
    __tablename__ = "variable_def"
    code: Mapped[str] = mapped_column(Text, primary_key=True)
    label: Mapped[str | None] = mapped_column(Text)
    canonical_unit: Mapped[str] = mapped_column(Text, nullable=False)
    min_valid: Mapped[float | None] = mapped_column(Float)
    max_valid: Mapped[float | None] = mapped_column(Float)
    domain: Mapped[str | None] = mapped_column(Text)


class DatasetORM(Base):
    __tablename__ = "dataset"
    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    kind: Mapped[str | None] = mapped_column(Text)
    provider: Mapped[str | None] = mapped_column(Text)
    uri: Mapped[str | None] = mapped_column(Text)
    content_sha256: Mapped[str | None] = mapped_column(Text)
    license: Mapped[str | None] = mapped_column(Text)
    retrieved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    spatial_extent: Mapped[Any | None] = mapped_column(Geometry("POLYGON", srid=4326, spatial_index=False))
    time_start: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    time_end: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    meta: Mapped[dict[str, Any] | None] = mapped_column(JSONB)


class DocumentUploadORM(Base):
    __tablename__ = "document_upload"
    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    owner_id: Mapped[str] = mapped_column(Text, nullable=False)
    property_id: Mapped[UUID] = mapped_column(ForeignKey("property.id", ondelete="CASCADE"), nullable=False)
    plot_id: Mapped[UUID | None] = mapped_column(ForeignKey("plot.id", ondelete="CASCADE"))
    category: Mapped[str] = mapped_column(Text, nullable=False)
    filename: Mapped[str] = mapped_column(Text, nullable=False)
    content_type: Mapped[str] = mapped_column(Text, nullable=False)
    content_sha256: Mapped[str] = mapped_column(CHAR(64), nullable=False)
    content_bytes: Mapped[bytes] = mapped_column(LargeBinary, nullable=False)
    byte_size: Mapped[int] = mapped_column(BigInteger, nullable=False)
    source: Mapped[str | None] = mapped_column(Text)
    observation_start: Mapped[date | None] = mapped_column(Date)
    observation_end: Mapped[date | None] = mapped_column(Date)
    provenance: Mapped[str] = mapped_column(Text, nullable=False, server_default="IMPORTED")
    processing_status: Mapped[str] = mapped_column(Text, nullable=False, server_default="PENDING_PARSER")
    validation_status: Mapped[str] = mapped_column(Text, nullable=False, server_default="PENDING_REVIEW")
    metadata_json: Mapped[dict[str, Any]] = mapped_column("metadata", JSONB, nullable=False, server_default=text("'{}'::jsonb"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=text("now()"))
    __table_args__ = (
        Index("document_property_created_idx", "property_id", "created_at"),
        Index("document_owner_hash_idx", "owner_id", "content_sha256"),
        CheckConstraint("category IN ('soil_report','weather_climate','crop_cultivation','irrigation_water','groundwater_quality','farm_gis','satellite_remote_sensing','solar_energy','machinery_infrastructure','market_economics','sensor_iot','other')", name="document_upload_category_check"),
        CheckConstraint("byte_size > 0 AND byte_size <= 26214400", name="document_upload_size_check"),
        CheckConstraint("observation_start IS NULL OR observation_end IS NULL OR observation_start <= observation_end", name="document_upload_period_check"),
    )


class ScenarioORM(Base):
    __tablename__ = "scenario"
    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    property_id: Mapped[UUID] = mapped_column(ForeignKey("property.id", ondelete="CASCADE"), nullable=False)
    owner_id: Mapped[str] = mapped_column(Text, nullable=False)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    config: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=text("now()"))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=text("now()"))
    __table_args__ = (Index("scenario_property_owner_idx", "property_id", "owner_id"),)


class ApiIdempotencyORM(Base):
    __tablename__ = "api_idempotency"
    tenant_id: Mapped[str] = mapped_column(Text, primary_key=True)
    key: Mapped[str] = mapped_column(Text, primary_key=True)
    operation: Mapped[str] = mapped_column(Text, nullable=False)
    request_hash: Mapped[str] = mapped_column(Text, nullable=False)
    response: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=text("now()"))


class AsyncJobORM(Base):
    __tablename__ = "async_job"
    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    tenant_id: Mapped[str] = mapped_column(Text, nullable=False)
    kind: Mapped[str] = mapped_column(Text, nullable=False)
    payload: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    status: Mapped[str] = mapped_column(Text, nullable=False, server_default="QUEUED")
    idempotency_key: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=text("now()"))
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    lease_expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    attempts: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))
    request_hash: Mapped[str] = mapped_column(Text, nullable=False)
    result: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    error: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    __table_args__ = (
        UniqueConstraint("tenant_id", "kind", "idempotency_key"),
        Index("async_job_queue_idx", "created_at", "id", postgresql_where=text("status='QUEUED'")),
    )


class ObservationORM(Base):
    __tablename__ = "observation"
    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    plot_id: Mapped[UUID | None] = mapped_column(ForeignKey("plot.id"))
    property_id: Mapped[UUID | None] = mapped_column(ForeignKey("property.id"))
    variable: Mapped[str | None] = mapped_column(ForeignKey("variable_def.code"))
    depth_top_m: Mapped[float | None] = mapped_column(Float)
    depth_bottom_m: Mapped[float | None] = mapped_column(Float)
    observed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    value: Mapped[float] = mapped_column(Float, nullable=False)
    unit: Mapped[str] = mapped_column(Text, nullable=False)
    source: Mapped[str | None] = mapped_column(Text)
    method: Mapped[str | None] = mapped_column(Text)
    dataset_id: Mapped[UUID | None] = mapped_column(ForeignKey("dataset.id"))
    uncertainty_sd: Mapped[float | None] = mapped_column(Float)
    quality_flags: Mapped[list[str] | None] = mapped_column(ARRAY(Text), server_default=text("'{}'"))
    superseded_by: Mapped[UUID | None] = mapped_column(ForeignKey("observation.id"))
    __table_args__ = (
        UniqueConstraint("plot_id", "variable", "depth_top_m", "depth_bottom_m", "observed_at", "dataset_id"),
        Index("obs_plot_var_t", "plot_id", "variable", "observed_at"),
    )


class EstimateORM(Base):
    __tablename__ = "estimate"
    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    plot_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True))
    variable: Mapped[str | None] = mapped_column(Text)
    depth_top_m: Mapped[float | None] = mapped_column(Float)
    depth_bottom_m: Mapped[float | None] = mapped_column(Float)
    valid_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    value: Mapped[float] = mapped_column(Float, nullable=False)
    unit: Mapped[str] = mapped_column(Text, nullable=False)
    method: Mapped[str] = mapped_column(Text, nullable=False)
    uncertainty_sd: Mapped[float] = mapped_column(Float, nullable=False)
    parent_ids: Mapped[list[UUID]] = mapped_column(ARRAY(PGUUID(as_uuid=True)), nullable=False)


class PredictionORM(Base):
    __tablename__ = "prediction"
    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    sim_run_id: Mapped[UUID | None] = mapped_column(ForeignKey("sim_run.id"))
    plot_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True))
    variable: Mapped[str | None] = mapped_column(Text)
    valid_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    depth_top_m: Mapped[float | None] = mapped_column(Float)
    depth_bottom_m: Mapped[float | None] = mapped_column(Float)
    mean: Mapped[float | None] = mapped_column(Float)
    sd: Mapped[float | None] = mapped_column(Float)
    q05: Mapped[float | None] = mapped_column(Float)
    q50: Mapped[float | None] = mapped_column(Float)
    q95: Mapped[float | None] = mapped_column(Float)
    unit: Mapped[str | None] = mapped_column(Text)


class ParameterSetORM(Base):
    __tablename__ = "parameter_set"
    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    model: Mapped[str] = mapped_column(Text, nullable=False)
    model_version: Mapped[str] = mapped_column(Text, nullable=False)
    level: Mapped[str | None] = mapped_column(Text)
    scope_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True))
    parent_set_id: Mapped[UUID | None] = mapped_column(ForeignKey("parameter_set.id"))
    params: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    posterior: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    status: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), server_default=text("now()"))
    promoted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    validation_report_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True))


class SimRunORM(Base):
    __tablename__ = "sim_run"
    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    scenario_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True))
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    config: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    config_hash: Mapped[str] = mapped_column(Text, nullable=False)
    input_hash: Mapped[str] = mapped_column(Text, nullable=False)
    rng_seed: Mapped[int] = mapped_column(BigInteger, nullable=False)
    model_versions: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    parameter_set_ids: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    code_git_sha: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str | None] = mapped_column(Text)
    error: Mapped[dict[str, Any] | None] = mapped_column(JSONB)


class StateDeltaORM(Base):
    __tablename__ = "state_delta"
    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    sim_run_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True))
    state_date: Mapped[date | None] = mapped_column(Date)
    parent_state_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True))
    delta: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    is_snapshot: Mapped[bool | None] = mapped_column(server_default=text("false"))


class InterventionORM(Base):
    __tablename__ = "intervention"
    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    plot_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True))
    kind: Mapped[str] = mapped_column(Text, nullable=False)
    payload: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    proposed_by: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(Text, nullable=False)
    recommendation_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True))
    approval_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True))
    planned_date: Mapped[date | None] = mapped_column(Date)
    executed_date: Mapped[date | None] = mapped_column(Date)
    actual_payload: Mapped[dict[str, Any] | None] = mapped_column(JSONB)


class CalibrationRunORM(Base):
    __tablename__ = "calibration_run"
    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    model: Mapped[str | None] = mapped_column(Text)
    level: Mapped[str | None] = mapped_column(Text)
    scope_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True))
    method: Mapped[str | None] = mapped_column(Text)
    data_window: Mapped[Any | None] = mapped_column(TSTZRANGE)
    n_obs: Mapped[int | None] = mapped_column(Integer)
    train_idx: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    holdout_idx: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    metrics_before: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    metrics_after: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    decision: Mapped[str | None] = mapped_column(Text)
    reason: Mapped[str | None] = mapped_column(Text)
    candidate_set_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True))
    created_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), server_default=text("now()"))


class AgentRunORM(Base):
    __tablename__ = "agent_run"
    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    thread_id: Mapped[str | None] = mapped_column(Text)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    user_request: Mapped[str | None] = mapped_column(Text)
    graph_version: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str | None] = mapped_column(Text)


class ToolCallORM(Base):
    __tablename__ = "tool_call"
    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    agent_run_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True))
    agent: Mapped[str | None] = mapped_column(Text)
    tool: Mapped[str | None] = mapped_column(Text)
    args: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    result_summary: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    result_hash: Mapped[str | None] = mapped_column(Text)
    ok: Mapped[bool | None] = mapped_column()
    error: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    duration_ms: Mapped[int | None] = mapped_column(Integer)
    approval_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True))


class AuditLogORM(Base):
    __tablename__ = "audit_log"
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), server_default=text("now()"))
    actor: Mapped[str | None] = mapped_column(Text)
    action: Mapped[str | None] = mapped_column(Text)
    entity: Mapped[str | None] = mapped_column(Text)
    entity_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True))
    before: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    after: Mapped[dict[str, Any] | None] = mapped_column(JSONB)


class RateLimitBucketORM(Base):
    """Shared fixed-window request counters; atomically mutated by PostgreSQL."""
    __tablename__ = "rate_limit_bucket"
    bucket_key: Mapped[str] = mapped_column(Text, primary_key=True)
    window_start: Mapped[datetime] = mapped_column(DateTime(timezone=True), primary_key=True)
    count: Mapped[int] = mapped_column(Integer, nullable=False)


def make_engine(database_url: str, **kwargs: Any) -> Any:
    from sqlalchemy import create_engine

    return create_engine(database_url, pool_pre_ping=True, **kwargs)


class OutboxORM(Base):
    __tablename__ = "event_outbox"
    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    event_id: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    event_type: Mapped[str] = mapped_column(Text, nullable=False)
    plot_id: Mapped[UUID | None] = mapped_column(ForeignKey("plot.id", ondelete="SET NULL"))
    payload: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=text("now()"))
    attempts: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))
    delivered_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    __table_args__ = (
        Index("event_outbox_pending_idx", "created_at", postgresql_where=text("delivered_at IS NULL")),
    )


class RecommendationORM(Base):
    __tablename__ = "recommendation"
    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    created_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), server_default=text("now()"))
    scenario_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True))
    sim_run_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True))
    summary: Mapped[str | None] = mapped_column(Text)
    expected: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    evidence_refs: Mapped[list[Any]] = mapped_column(JSONB, nullable=False)
    assumptions: Mapped[list[Any]] = mapped_column(JSONB, nullable=False)
    status: Mapped[str | None] = mapped_column(Text)


class ApprovalORM(Base):
    __tablename__ = "approval"
    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    recommendation_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True))
    decided_by: Mapped[str] = mapped_column(Text, nullable=False)
    decision: Mapped[str | None] = mapped_column(Text)
    note: Mapped[str | None] = mapped_column(Text)
    decided_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), server_default=text("now()"))
    token_hash: Mapped[str | None] = mapped_column(Text)


class OutcomeORM(Base):
    __tablename__ = "outcome"
    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    intervention_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True))
    variable: Mapped[str | None] = mapped_column(Text)
    observed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    value: Mapped[float | None] = mapped_column(Float)
    unit: Mapped[str | None] = mapped_column(Text)
    prediction_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True))
    error: Mapped[float | None] = mapped_column(Float)


class PriceObservationORM(Base):
    __tablename__ = "price_observation"
    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    commodity: Mapped[str | None] = mapped_column(Text)
    market: Mapped[str | None] = mapped_column(Text)
    observed_on: Mapped[date | None] = mapped_column(Date)
    modal_price_inr_per_quintal: Mapped[float | None] = mapped_column(Float)
    min_price: Mapped[float | None] = mapped_column(Float)
    max_price: Mapped[float | None] = mapped_column(Float)
    arrivals_t: Mapped[float | None] = mapped_column(Float)
    dataset_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True))


class WeatherDailyORM(Base):
    __tablename__ = "weather_daily"
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    location_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True))
    date: Mapped[date | None] = mapped_column(Date)
    tmax: Mapped[float | None] = mapped_column(Float)
    tmin: Mapped[float | None] = mapped_column(Float)
    rain_mm: Mapped[float | None] = mapped_column(Float)
    rs_mj_m2: Mapped[float | None] = mapped_column(Float)
    rh_mean: Mapped[float | None] = mapped_column(Float)
    u2_ms: Mapped[float | None] = mapped_column(Float)
    et0_mm: Mapped[float | None] = mapped_column(Float)
    provider: Mapped[str | None] = mapped_column(Text)
    is_forecast: Mapped[bool | None] = mapped_column()
    retrieved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    __table_args__ = (UniqueConstraint("location_id", "date", "provider", "is_forecast"),)


class SatSceneORM(Base):
    __tablename__ = "sat_scene"
    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    plot_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True))
    scene_id: Mapped[str | None] = mapped_column(Text)
    acquired_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    cloud_pct: Mapped[float | None] = mapped_column(Float)
    ndvi_mean: Mapped[float | None] = mapped_column(Float)
    ndvi_sd: Mapped[float | None] = mapped_column(Float)
    evi_mean: Mapped[float | None] = mapped_column(Float)
    n_valid_pixels: Mapped[int | None] = mapped_column(Integer)
    valid_frac: Mapped[float | None] = mapped_column(Float)
    dataset_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True))


class ModelRegistryEventORM(Base):
    __tablename__ = "model_registry_event"
    model_id: Mapped[str] = mapped_column(Text, primary_key=True)
    sequence: Mapped[int] = mapped_column(Integer, primary_key=True)
    action: Mapped[str] = mapped_column(Text, nullable=False)
    state: Mapped[str] = mapped_column(Text, nullable=False)
    decision: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=text("now()"))


class FeatureRecordORM(Base):
    __tablename__ = "feature_record"
    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    entity_id: Mapped[str] = mapped_column(Text, nullable=False)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    value: Mapped[Any] = mapped_column(JSONB, nullable=False)
    available_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    provenance: Mapped[str] = mapped_column(Text, nullable=False)
    __table_args__ = (Index("feature_entity_available_idx", "entity_id", "available_at"),)


class LearningLedgerORM(Base):
    __tablename__ = "learning_ledger"
    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    recommendation_id: Mapped[str] = mapped_column(Text, nullable=False)
    prediction_id: Mapped[str] = mapped_column(Text, nullable=False)
    intervention_id: Mapped[str] = mapped_column(Text, nullable=False)
    outcome_id: Mapped[str] = mapped_column(Text, nullable=False)
    z: Mapped[float] = mapped_column(Float, nullable=False)
    pit: Mapped[float] = mapped_column(Float, nullable=False)
    in90: Mapped[bool] = mapped_column(nullable=False)
    model_error: Mapped[float] = mapped_column(Float, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=text("now()"))


class ConsentEventORM(Base):
    __tablename__ = "consent_event"
    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    user_id: Mapped[str] = mapped_column(Text, nullable=False)
    purpose: Mapped[str] = mapped_column(Text, nullable=False)
    granted: Mapped[bool] = mapped_column(nullable=False)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=text("now()"))


class UserDataORM(Base):
    __tablename__ = "user_data"
    user_id: Mapped[str] = mapped_column(Text, primary_key=True)
    key: Mapped[str] = mapped_column(Text, primary_key=True)
    value: Mapped[Any] = mapped_column(JSONB, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=text("now()"))


class UserDataTombstoneORM(Base):
    __tablename__ = "user_data_tombstone"
    user_id: Mapped[str] = mapped_column(Text, primary_key=True)
    deleted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=text("now()"))


class DemoAccountORM(Base):
    """Local demo identities; production authentication is delegated to an OIDC provider."""

    __tablename__ = "demo_account"
    username: Mapped[str] = mapped_column(Text, primary_key=True)
    role: Mapped[str] = mapped_column(Text, nullable=False)
    password_hash: Mapped[str] = mapped_column(Text, nullable=False)
    property_ids: Mapped[list[str]] = mapped_column(ARRAY(Text), nullable=False, server_default=text("'{}'::text[]"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=text("now()"))


class OfflineQueueORM(Base):
    __tablename__ = "offline_queue"
    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    kind: Mapped[str] = mapped_column(Text, nullable=False)
    payload: Mapped[Any] = mapped_column(JSONB, nullable=False)
    idempotency_key: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    status: Mapped[str] = mapped_column(Text, nullable=False, server_default="pending")
    attempts: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    last_error: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=text("now()"))
    __table_args__ = (
        Index("offline_queue_pending_idx", "created_at", postgresql_where=text("status IN ('pending', 'retry')")),
    )


class AgentCheckpointORM(Base):
    __tablename__ = "agent_checkpoint"
    thread_id: Mapped[str] = mapped_column(Text, primary_key=True)
    checkpoint_id: Mapped[str] = mapped_column(Text, primary_key=True)
    checkpoint: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    metadata_json: Mapped[dict[str, Any]] = mapped_column("metadata", JSONB, nullable=False, server_default=text("'{}'::jsonb"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=text("now()"))

# Register the research mappings for migrations and schema inspection.
import farm_twin.db.research_models  # noqa: E402,F401
