"""In-memory consent/data lifecycle adapter with append-only audit tombstones."""

from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timezone
from typing import Any


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class ConsentLedger:
    """Small injectable store; production callers should persist behind a service."""

    def __init__(self) -> None:
        self._consents: dict[str, list[dict[str, Any]]] = {}
        self._data: dict[str, dict[str, Any]] = {}
        self._audit: list[dict[str, Any]] = []
        self._tombstones: dict[str, dict[str, Any]] = {}

    def record_consent(self, user_id: str, *, purpose: str, granted: bool) -> None:
        event = {"purpose": purpose, "granted": granted, "recorded_at": _now()}
        self._consents.setdefault(user_id, []).append(event)
        self._audit.append({"user_id": user_id, "event": "consent_recorded", "at": event["recorded_at"]})

    def add_user_data(self, user_id: str, key: str, value: Any) -> None:
        if user_id in self._tombstones:
            raise ValueError("deleted user data cannot be re-added to this record")
        self._data.setdefault(user_id, {})[key] = deepcopy(value)

    def export_user_data(self, user_id: str) -> dict[str, Any]:
        return {
            "user_id": user_id,
            "consents": deepcopy(self._consents.get(user_id, [])),
            "data": deepcopy(self._data.get(user_id, {})),
            "tombstone": deepcopy(self._tombstones.get(user_id)),
        }

    def delete_user_data(self, user_id: str) -> None:
        self._data.pop(user_id, None)
        self._consents.pop(user_id, None)
        tombstone = {"deleted": True, "deleted_at": _now()}
        self._tombstones[user_id] = tombstone
        self._audit.append({"user_id": user_id, "event": "user_data_deleted", "at": tombstone["deleted_at"]})

    @property
    def audit_events(self) -> tuple[dict[str, Any], ...]:
        return tuple(deepcopy(self._audit))
