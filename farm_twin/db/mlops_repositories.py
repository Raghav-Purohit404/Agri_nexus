"""Durable repositories for model governance, features, learning, consent and offline work."""

from __future__ import annotations

from copy import deepcopy
from datetime import datetime
from typing import TYPE_CHECKING, Any, Callable
from uuid import uuid4

from sqlalchemy import delete, func, select, text
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from farm_twin.calibration.promotion_gate import PromotionDecision
from farm_twin.db.models import (
    AgentCheckpointORM,
    ConsentEventORM,
    FeatureRecordORM,
    LearningLedgerORM,
    ModelRegistryEventORM,
    OfflineQueueORM,
    UserDataORM,
    UserDataTombstoneORM,
)

if TYPE_CHECKING:
    from farm_twin.mlops.feedback import LearningLedgerEntry
    from farm_twin.mlops.registry import ModelState


class PostgresModelRegistry:
    """Event-sourced model states; every transition survives process restart."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def _latest(self, model_id: str) -> ModelRegistryEventORM | None:
        return self.session.scalar(
            select(ModelRegistryEventORM).where(ModelRegistryEventORM.model_id == model_id)
            .order_by(ModelRegistryEventORM.sequence.desc()).limit(1)
        )

    def _append(self, model_id: str, action: str, state: str, decision: dict[str, Any] | None = None) -> None:
        self.session.execute(text("SELECT pg_advisory_xact_lock(hashtext(:model_id))"), {"model_id": model_id})
        sequence = self.session.scalar(
            select(func.coalesce(func.max(ModelRegistryEventORM.sequence), 0) + 1)
            .where(ModelRegistryEventORM.model_id == model_id)
        )
        if sequence is None:
            raise RuntimeError("could not allocate model registry sequence")
        self.session.add(ModelRegistryEventORM(
            model_id=model_id, sequence=int(sequence), action=action, state=state, decision=decision
        ))
        self.session.flush()

    def register(self, model_id: str) -> None:
        if self._latest(model_id):
            raise ValueError(f"Model {model_id} already registered")
        self._append(model_id, "REGISTER", "candidate")

    def state(self, model_id: str) -> ModelState:
        from farm_twin.mlops.registry import ModelState

        row = self._latest(model_id)
        if row is None:
            raise KeyError(f"Model {model_id} not known")
        return ModelState(row.state)

    def promote(self, model_id: str, decision: PromotionDecision) -> None:
        if not isinstance(decision, PromotionDecision):
            raise TypeError("promotion requires a PromotionDecision from the calibration gate")
        current = self.state(model_id)
        if not decision.promote:
            detail = {"promote": False, "reasons": list(decision.reasons)}
            self._append(model_id, "GATE_REJECT", "rejected", detail)
            raise ValueError("promotion gate rejected the candidate: " + "; ".join(decision.reasons))
        if current.value == "candidate":
            next_state = "validated"
        elif current.value == "validated":
            next_state = "active"
        else:
            raise ValueError(f"Cannot promote model from state {current}")
        self._append(model_id, "GATE_PROMOTE", next_state, {"promote": True, "reasons": list(decision.reasons)})

    def retire(self, model_id: str) -> None:
        if self.state(model_id).value != "active":
            raise ValueError("only active models can be retired")
        self._append(model_id, "RETIRE", "retired")

    def reject(self, model_id: str) -> None:
        self.state(model_id)
        self._append(model_id, "REJECT", "rejected")

    def updated_because(self, model_id: str) -> str:
        row = self._latest(model_id)
        if row is None:
            raise KeyError(f"Model {model_id} not known")
        decision = row.decision
        if not decision:
            return f"Model {model_id} remains a candidate; no promotion gate decision exists."
        if decision.get("promote"):
            return f"Model {model_id} changed because the calibration promotion gate passed."
        return f"Model {model_id} was rejected because the promotion gate found: {'; '.join(decision.get('reasons', []))}."


class PostgresFeatureStore:
    def __init__(self, session: Session) -> None:
        self.session = session

    def add(self, feature: Any) -> None:
        if feature.available_at.tzinfo is None:
            raise ValueError("available_at must be timezone-aware")
        self.session.add(FeatureRecordORM(
            id=uuid4(), entity_id=feature.entity_id, name=feature.name,
            value=feature.value, available_at=feature.available_at, provenance=feature.provenance,
        ))
        self.session.flush()

    def get_features(self, entity_id: str, as_of: datetime) -> list[Any]:
        if as_of.tzinfo is None:
            raise ValueError("as_of must be timezone-aware")
        from farm_twin.mlops.feature_store import Feature

        rows = self.session.scalars(select(FeatureRecordORM).where(
            FeatureRecordORM.entity_id == entity_id, FeatureRecordORM.available_at <= as_of
        ).order_by(FeatureRecordORM.available_at, FeatureRecordORM.id))
        return [Feature(row.entity_id, row.name, row.value, row.available_at, row.provenance) for row in rows]


class PostgresLearningLedger:
    def __init__(self, session: Session) -> None:
        self.session = session

    def record(self, **values: Any) -> LearningLedgerEntry:
        if float(values["sd"]) <= 0 or not 0 <= float(values["pit"]) <= 1:
            raise ValueError("invalid predictive distribution or interval")
        lower, upper = float(values["lower90"]), float(values["upper90"])
        attribution = values["attribution"]
        if lower > upper or set(attribution) != {"weather", "management", "model"}:
            raise ValueError("invalid interval or attribution categories")
        error = float(values["observed"]) - float(values["mean"])
        if abs(sum(attribution.values()) - error) > max(1e-9, abs(error) * 1e-9):
            raise ValueError("error attribution does not sum to observed minus predicted")
        from farm_twin.mlops.feedback import LearningLedgerEntry

        entry = LearningLedgerEntry(
            recommendation_id=values["recommendation_id"], prediction_id=values["prediction_id"],
            intervention_id=values["intervention_id"], outcome_id=values["outcome_id"],
            z=(float(values["observed"]) - float(values["mean"])) / float(values["sd"]),
            pit=float(values["pit"]), in90=lower <= float(values["observed"]) <= upper,
            model_error=float(attribution["model"]),
        )
        self.session.add(LearningLedgerORM(
            id=uuid4(), recommendation_id=entry.recommendation_id, prediction_id=entry.prediction_id,
            intervention_id=entry.intervention_id, outcome_id=entry.outcome_id, z=entry.z,
            pit=entry.pit, in90=entry.in90, model_error=entry.model_error,
        ))
        self.session.flush()
        return entry

    @property
    def calibration_residuals(self) -> list[float]:
        return list(self.session.scalars(select(LearningLedgerORM.model_error).order_by(LearningLedgerORM.created_at)))


class PostgresConsentLedger:
    """Append-only consent history, mutable user payloads, permanent deletion tombstones."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def record_consent(self, user_id: str, *, purpose: str, granted: bool) -> None:
        if self.session.get(UserDataTombstoneORM, user_id):
            raise ValueError("deleted user data cannot be re-added to this record")
        self.session.add(ConsentEventORM(id=uuid4(), user_id=user_id, purpose=purpose, granted=granted))
        self.session.flush()

    def add_user_data(self, user_id: str, key: str, value: Any) -> None:
        if self.session.get(UserDataTombstoneORM, user_id):
            raise ValueError("deleted user data cannot be re-added to this record")
        statement = insert(UserDataORM).values(user_id=user_id, key=key, value=deepcopy(value))
        statement = statement.on_conflict_do_update(
            index_elements=[UserDataORM.user_id, UserDataORM.key],
            set_={"value": statement.excluded.value, "updated_at": func.now()},
        )
        self.session.execute(statement)

    def export_user_data(self, user_id: str) -> dict[str, Any]:
        consents = self.session.scalars(select(ConsentEventORM).where(
            ConsentEventORM.user_id == user_id
        ).order_by(ConsentEventORM.recorded_at, ConsentEventORM.id))
        values = self.session.scalars(select(UserDataORM).where(UserDataORM.user_id == user_id))
        tombstone = self.session.get(UserDataTombstoneORM, user_id)
        return {
            "user_id": user_id,
            "consents": [{"purpose": row.purpose, "granted": row.granted, "recorded_at": row.recorded_at.isoformat()} for row in consents],
            "data": {row.key: deepcopy(row.value) for row in values},
            "tombstone": {"deleted": True, "deleted_at": tombstone.deleted_at.isoformat()} if tombstone else None,
        }

    def delete_user_data(self, user_id: str) -> None:
        self.session.execute(delete(UserDataORM).where(UserDataORM.user_id == user_id))
        self.session.execute(insert(UserDataTombstoneORM).values(user_id=user_id).on_conflict_do_nothing())
        self.session.flush()


class PostgresOfflineQueue:
    def __init__(self, session: Session) -> None:
        self.session = session

    def enqueue(self, kind: str, payload: Any, *, idempotency_key: str) -> dict[str, Any]:
        if not idempotency_key:
            raise ValueError("idempotency_key is required")
        row = self.session.scalar(select(OfflineQueueORM).where(OfflineQueueORM.idempotency_key == idempotency_key))
        if row:
            if row.kind != kind or row.payload != payload:
                raise ValueError("idempotency key reused for different content")
            return self._item(row)
        row = OfflineQueueORM(id=uuid4(), kind=kind, payload=deepcopy(payload), idempotency_key=idempotency_key)
        self.session.add(row)
        self.session.flush()
        return self._item(row)

    def flush(self, sender: Callable[[str, Any, str], Any]) -> list[dict[str, Any]]:
        rows = self.session.scalars(select(OfflineQueueORM).where(
            OfflineQueueORM.status.in_(["pending", "retry"])
        ).order_by(OfflineQueueORM.created_at, OfflineQueueORM.id)).all()
        sent = []
        for row in rows:
            row.attempts += 1
            try:
                sender(row.kind, row.payload, row.idempotency_key)
            except Exception as error:
                row.status, row.last_error = "retry", type(error).__name__
            else:
                row.status, row.last_error = "sent", None
                sent.append(self._item(row))
        self.session.flush()
        return sent

    @staticmethod
    def _item(row: OfflineQueueORM) -> dict[str, Any]:
        return {"id": str(row.id), "kind": row.kind, "payload": deepcopy(row.payload),
                "idempotency_key": row.idempotency_key, "status": row.status,
                "attempts": row.attempts, "last_error": row.last_error}


class PostgresCheckpointStore:
    """Minimal durable checkpoint API; checkpoint events are immutable by DB trigger."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def put(self, thread_id: str, checkpoint_id: str, checkpoint: dict[str, Any], metadata: dict[str, Any] | None = None) -> None:
        self.session.add(AgentCheckpointORM(thread_id=thread_id, checkpoint_id=checkpoint_id,
                                           checkpoint=checkpoint, metadata_json=metadata or {}))
        self.session.flush()

    def get(self, thread_id: str, checkpoint_id: str) -> dict[str, Any] | None:
        row = self.session.get(AgentCheckpointORM, (thread_id, checkpoint_id))
        return {"checkpoint": deepcopy(row.checkpoint), "metadata": deepcopy(row.metadata_json)} if row else None
