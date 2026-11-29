"""Retryable offline upload queue; transport is supplied by the caller."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable


@dataclass
class QueueItem:
    id: int
    kind: str
    payload: Any
    idempotency_key: str
    status: str = "pending"
    attempts: int = 0
    last_error: str | None = None


@dataclass
class OfflineQueue:
    _items: list[QueueItem] = field(default_factory=list)

    def enqueue(self, kind: str, payload: Any, *, idempotency_key: str) -> QueueItem:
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
        return tuple(self._items)
