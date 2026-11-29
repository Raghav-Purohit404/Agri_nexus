"""Retryable offline upload queue; transport is supplied by the caller."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable


@dataclass
class QueueItem:
    id: int | str
    kind: str
    payload: Any
    idempotency_key: str
    status: str = "pending"
    attempts: int = 0
    last_error: str | None = None


@dataclass
class OfflineQueue:
    _items: list[QueueItem] = field(default_factory=list)
    _session: Any = field(default=None, repr=False)

    @classmethod
    def for_session(cls, session: Any) -> OfflineQueue:
        """Create the durable queue adapter used by production services."""
        return cls(_session=session)

    def enqueue(self, kind: str, payload: Any, *, idempotency_key: str) -> QueueItem:
        if self._session is not None:
            from farm_twin.db.mlops_repositories import PostgresOfflineQueue

            row = PostgresOfflineQueue(self._session).enqueue(kind, payload, idempotency_key=idempotency_key)
            return QueueItem(row["id"], row["kind"], row["payload"], row["idempotency_key"],
                             row["status"], row["attempts"], row["last_error"])
        if not idempotency_key:
            raise ValueError("idempotency_key is required")
        for item in self._items:
            if item.idempotency_key == idempotency_key:
                if item.kind != kind or item.payload != payload:
                    raise ValueError("idempotency key reused for different content")
                return item
        item = QueueItem(len(self._items) + 1, kind, payload, idempotency_key)
        self._items.append(item)
        return item

    def flush(self, sender: Callable[[str, Any, str], Any]) -> list[QueueItem]:
        if self._session is not None:
            from farm_twin.db.mlops_repositories import PostgresOfflineQueue

            sent = PostgresOfflineQueue(self._session).flush(sender)
            return [QueueItem(row["id"], row["kind"], row["payload"], row["idempotency_key"],
                              row["status"], row["attempts"], row["last_error"]) for row in sent]
        for item in self._items:
            if item.status not in {"pending", "retry"}:
                continue
            item.attempts += 1
            try:
                sender(item.kind, item.payload, item.idempotency_key)
            except Exception as error:  # transport errors are recorded; no network is performed here
                item.status = "retry"
                item.last_error = type(error).__name__
            else:
                item.status = "sent"
                item.last_error = None
        return [item for item in self._items if item.status == "sent"]

    @property
    def items(self) -> tuple[QueueItem, ...]:
        if self._session is not None:
            from sqlalchemy import select
            from farm_twin.db.models import OfflineQueueORM

            rows = self._session.scalars(select(OfflineQueueORM).order_by(OfflineQueueORM.created_at)).all()
            return tuple(QueueItem(str(row.id), row.kind, row.payload, row.idempotency_key,
                                   row.status, row.attempts, row.last_error) for row in rows)
        return tuple(self._items)
