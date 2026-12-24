"""Relational research records. Import this module when assembling database metadata."""
from datetime import datetime
from uuid import UUID
from typing import Any

from sqlalchemy import CheckConstraint, DateTime, Float, ForeignKey, ForeignKeyConstraint, Index, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column

from farm_twin.db.models import Base


class ResearchDataset(Base):
    __tablename__ = "research_dataset"
    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    schema_version: Mapped[int] = mapped_column(Integer, nullable=False)
    owner_id: Mapped[str | None] = mapped_column(Text)


class ResearchRevision(Base):
    __tablename__ = "research_revision"
    dataset_id: Mapped[UUID] = mapped_column(ForeignKey("research_dataset.id"), primary_key=True)
    event_id: Mapped[str] = mapped_column(Text, primary_key=True)
    revision: Mapped[int] = mapped_column(Integer, primary_key=True)
    farm_id: Mapped[str] = mapped_column(Text, nullable=False)
    plot_id: Mapped[str] = mapped_column(Text, nullable=False)
    source_id: Mapped[str] = mapped_column(Text, nullable=False)
    variable: Mapped[str] = mapped_column(Text, nullable=False)
    evidence_class: Mapped[str] = mapped_column(String(20), nullable=False)
    provenance: Mapped[str] = mapped_column(String(24), nullable=False)
    value: Mapped[float | None] = mapped_column(Float)
    unit: Mapped[str] = mapped_column(Text, nullable=False)
    valid_from: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    valid_to: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    observed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    issued_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    available_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    ingested_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    revised_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    consent_scope: Mapped[str] = mapped_column(Text, nullable=False)
    digest: Mapped[str] = mapped_column(String(64), nullable=False)
    details: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    __table_args__ = (
        CheckConstraint("revision > 0"),
        CheckConstraint("valid_to >= valid_from AND ingested_at >= available_at AND ingested_at >= revised_at"),
        CheckConstraint("(value IS NULL) = (provenance = 'MISSING')"),
        Index("ix_research_asof", "dataset_id", "farm_id", "consent_scope", "available_at"),
    )


class ResearchSnapshot(Base):
    __tablename__ = "research_snapshot"
    dataset_id: Mapped[UUID] = mapped_column(ForeignKey("research_dataset.id"), primary_key=True)
    digest: Mapped[str] = mapped_column(String(64), primary_key=True)
    as_of: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    manifest: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)


class ResearchSnapshotMember(Base):
    __tablename__ = "research_snapshot_member"
    dataset_id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    snapshot_digest: Mapped[str] = mapped_column(String(64), primary_key=True)
    event_id: Mapped[str] = mapped_column(Text, primary_key=True)
    revision: Mapped[int] = mapped_column(Integer, nullable=False)
    __table_args__ = (
        ForeignKeyConstraint(["dataset_id", "snapshot_digest"], ["research_snapshot.dataset_id", "research_snapshot.digest"]),
        ForeignKeyConstraint(["dataset_id", "event_id", "revision"],
                             ["research_revision.dataset_id", "research_revision.event_id", "research_revision.revision"]),
    )


class ResearchExecution(Base):
    __tablename__ = "research_execution"
    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    dataset_id: Mapped[UUID] = mapped_column(ForeignKey("research_dataset.id"), nullable=False)
    protocol_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    study: Mapped[str] = mapped_column(String(32), nullable=False, server_default="synthetic_heat")
    mode: Mapped[str] = mapped_column(String(16), nullable=False, server_default="smoke")
    seed: Mapped[int] = mapped_column(Integer, nullable=False)
    state: Mapped[str] = mapped_column(String(32), nullable=False)
    completed: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    total: Mapped[int] = mapped_column(Integer, nullable=False)
    checkpoint_hash: Mapped[str | None] = mapped_column(String(64))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    __table_args__ = (
        CheckConstraint("completed >= 0 AND total >= completed"),
        CheckConstraint("state IN ('PENDING','QUEUED','RUNNING','CHECKPOINTED','CANCEL_REQUESTED','CANCELLED','FAILED','COMPLETED','INSUFFICIENT_EVIDENCE')"),
    )


class ResearchDecision(Base):
    __tablename__ = "research_decision"
    execution_id: Mapped[UUID] = mapped_column(ForeignKey("research_execution.id"), primary_key=True)
    step: Mapped[int] = mapped_column(Integer, primary_key=True)
    snapshot_digest: Mapped[str] = mapped_column(String(64), nullable=False)
    action: Mapped[str] = mapped_column(Text, nullable=False)
    digest: Mapped[str] = mapped_column(String(64), nullable=False)


class ResearchOutcome(Base):
    """Evaluation-only record, deliberately separate from policy-visible revisions."""
    __tablename__ = "research_outcome"
    execution_id: Mapped[UUID] = mapped_column(ForeignKey("research_execution.id"), primary_key=True)
    step: Mapped[int] = mapped_column(Integer, primary_key=True)
    available_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    evidence_class: Mapped[str] = mapped_column(String(24), nullable=False)
    value: Mapped[float | None] = mapped_column(Float)
    source: Mapped[str] = mapped_column(Text, nullable=False)
    digest: Mapped[str] = mapped_column(String(64), nullable=False)
    __table_args__ = (CheckConstraint("evidence_class IN ('evaluation', 'synthetic')"),)


class ResearchArtifact(Base):
    __tablename__ = "research_artifact"
    execution_id: Mapped[UUID] = mapped_column(ForeignKey("research_execution.id"), primary_key=True)
    name: Mapped[str] = mapped_column(Text, primary_key=True)
    digest: Mapped[str] = mapped_column(String(64), nullable=False)
    media_type: Mapped[str] = mapped_column(Text, nullable=False)
    uri: Mapped[str] = mapped_column(Text, nullable=False)
