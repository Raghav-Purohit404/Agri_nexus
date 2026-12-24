"""Transactional repository for policy-visible research evidence."""
from datetime import datetime, timezone
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from farm_twin.db.research_models import (
    ResearchDataset, ResearchDecision, ResearchExecution, ResearchOutcome, ResearchRevision,
    ResearchSnapshot, ResearchSnapshotMember,
)
from farm_twin.research.contracts import EventRevision, EvidenceClass, digest
from farm_twin.research.snapshots import Snapshot, snapshot


class ResearchRepository:
    def __init__(self, session: Session):
        self.session = session

    def create_dataset(self, name: str, description: str, owner: str | None = None) -> UUID:
        ident = uuid4()
        self.session.add(ResearchDataset(id=ident, name=f"{name}: {description}",
                                        created_at=datetime.now(timezone.utc), schema_version=1, owner_id=owner))
        self.session.flush()
        return ident

    def append(self, dataset: UUID, events: list[EventRevision]) -> None:
        for e in events:
            if e.evidence_class in {EvidenceClass.OUTCOME, EvidenceClass.SIMULATION}:
                raise ValueError("outcomes and simulations belong in the evaluation store")
            key = (dataset, e.event_id, e.revision_id)
            existing = self.session.get(ResearchRevision, key)
            if existing:
                if existing.digest != e.integrity_digest:
                    raise ValueError("conflicting immutable revision")
                continue
            self.session.add(ResearchRevision(
                dataset_id=dataset, event_id=e.event_id, revision=e.revision_id, farm_id=e.farm_id,
                plot_id=e.plot_id, source_id=e.source_id, variable=e.variable,
                evidence_class=e.evidence_class.value, provenance=e.provenance.value, value=e.value,
                unit=e.unit, valid_from=e.valid_from, valid_to=e.valid_to, observed_at=e.observation_time,
                issued_at=e.forecast_issue_time, available_at=e.first_available_time, ingested_at=e.ingestion_time,
                revised_at=e.revision_time, consent_scope=e.consent_scope, digest=e.integrity_digest,
                details=e.model_dump(mode="json")))
            self.session.flush()

    def snapshot(self, dataset: UUID, *, as_of: datetime, farm_id: str, split_id: str,
                 transform_hash: str, consent_scope: str) -> Snapshot:
        rows = self.session.scalars(select(ResearchRevision).where(
            ResearchRevision.dataset_id == dataset, ResearchRevision.farm_id == farm_id,
            ResearchRevision.consent_scope == consent_scope, ResearchRevision.available_at <= as_of,
            ResearchRevision.ingested_at <= as_of, ResearchRevision.revised_at <= as_of))
        state = snapshot([EventRevision.model_validate(r.details) for r in rows], as_of=as_of, farm_id=farm_id,
                         split_id=split_id, transform_hash=transform_hash, consent_scope=consent_scope)
        key = (dataset, state.content_hash)
        if self.session.get(ResearchSnapshot, key) is None:
            self.session.add(ResearchSnapshot(dataset_id=dataset, digest=state.content_hash, as_of=as_of,
                                              manifest=state.model_dump(mode="json", exclude={"events"})))
            self.session.flush()
            for event in state.events:
                self.session.add(ResearchSnapshotMember(dataset_id=dataset, snapshot_digest=state.content_hash,
                                                       event_id=event.event_id, revision=event.revision_id))
            self.session.flush()
        return state

    def create_execution(self, dataset: UUID, *, protocol_hash: str, seed: int, total: int,
                         study: str = "synthetic_heat", mode: str = "smoke") -> UUID:
        if total < 1:
            raise ValueError("positive total required")
        if study not in {"synthetic_heat", "FT01", "FT02", "FT03", "FT04"}:
            raise ValueError("unknown study")
        if study != "synthetic_heat" and total > 20:
            raise ValueError("study repetitions cannot exceed 20")
        if mode not in {"smoke", "development", "benchmark"}:
            raise ValueError("unknown study mode")
        ident = uuid4()
        self.session.add(ResearchExecution(id=ident, dataset_id=dataset, protocol_hash=protocol_hash,
                                          study=study, mode=mode, seed=seed, state="PENDING", completed=0, total=total,
                                          updated_at=datetime.now(timezone.utc)))
        self.session.flush()
        return ident

    def transition(self, execution: UUID, state: str, *, completed: int | None = None,
                   checkpoint_hash: str | None = None) -> None:
        row = self.session.get(ResearchExecution, execution, with_for_update=True)
        allowed = {
            "PENDING": {"QUEUED", "CANCELLED"}, "QUEUED": {"RUNNING", "CANCELLED"},
            "RUNNING": {"CHECKPOINTED", "CANCEL_REQUESTED", "FAILED", "COMPLETED", "INSUFFICIENT_EVIDENCE"},
            "CHECKPOINTED": {"RUNNING", "QUEUED", "CANCEL_REQUESTED", "CANCELLED"}, "CANCEL_REQUESTED": {"CANCELLED"},
            "FAILED": {"QUEUED"}, "CANCELLED": {"QUEUED"},
        }
        if row is None or state not in allowed.get(row.state, set()):
            raise ValueError("invalid execution transition")
        if completed is not None:
            if not row.completed <= completed <= row.total:
                raise ValueError("invalid checkpoint progress")
            row.completed = completed
        if state == "COMPLETED" and row.completed != row.total:
            raise ValueError("cannot complete unfinished execution")
        if state == "CHECKPOINTED" and not checkpoint_hash:
            raise ValueError("checkpoint hash required")
        if checkpoint_hash:
            row.checkpoint_hash = checkpoint_hash
        row.state, row.updated_at = state, datetime.now(timezone.utc)
        self.session.flush()

    def decide(self, execution: UUID, step: int, state: Snapshot, action: str) -> str:
        body = dict(execution=str(execution), step=step, snapshot=state.content_hash, action=action)
        fingerprint = digest(body)
        existing = self.session.get(ResearchDecision, (execution, step))
        if existing is not None:
            if existing.digest != fingerprint:
                raise ValueError("conflicting decision")
            return fingerprint
        run = self.session.get(ResearchExecution, execution)
        if run is None or run.state != "RUNNING" or not 0 <= step < run.total:
            raise ValueError("execution is not accepting decisions")
        self.session.add(ResearchDecision(execution_id=execution, step=step,
                                          snapshot_digest=state.content_hash, action=action, digest=fingerprint))
        self.session.flush()
        return fingerprint


class EvaluationRepository:
    """Evaluation-side interface. The prediction worker receives ResearchRepository only."""
    def __init__(self, session: Session):
        self.session = session

    def record(self, execution: UUID, step: int, *, available_at: datetime, value: float | None,
               source: str, synthetic: bool) -> None:
        if available_at.utcoffset() is None:
            raise ValueError("timezone required")
        decision = self.session.get(ResearchDecision, (execution, step))
        if decision is None:
            raise ValueError("freeze the decision before recording an outcome")
        body = dict(execution=str(execution), step=step, available_at=available_at.isoformat(),
                    value=value, source=source, synthetic=synthetic)
        self.session.add(ResearchOutcome(execution_id=execution, step=step, available_at=available_at,
                                        evidence_class="synthetic" if synthetic else "evaluation",
                                        value=value, source=source, digest=digest(body)))
        self.session.flush()
