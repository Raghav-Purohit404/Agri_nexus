"""Persistent PostgreSQL job queue with leases, idempotent enqueue, and retryable workers."""

from __future__ import annotations

import asyncio
from contextvars import ContextVar
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json
import inspect
import logging
from typing import Any, Awaitable, Callable
from uuid import UUID, uuid4

from sqlalchemy import or_, select, text
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session


def _canonical_hash(value: Any) -> str:
    payload = json.dumps(value, sort_keys=True, separators=(",", ":"), default=str)
    return sha256(payload.encode("utf-8")).hexdigest()


class LeaseLostError(ValueError):
    """The worker no longer owns this attempt."""


current_job_claim: ContextVar[tuple[UUID, int] | None] = ContextVar("current_job_claim", default=None)


def verify_current_job_claim(session: Session) -> None:
    """Lock and verify the active lease in the same transaction as a handler write."""
    claim = current_job_claim.get()
    if claim is not None:
        job_id, attempt = claim
        schema = session.info.get("research_lease_schema")
        if schema is not None:
            from farm_twin.db.research_permissions import identifier

            function = f"{identifier(schema)}.research_claim_valid"
            valid = session.scalar(text(f"SELECT {function}(:job, :attempt)"), {"job": job_id, "attempt": attempt})
            if not valid:
                raise LeaseLostError("job lease is no longer owned")
        else:
            PostgresJobQueue(session)._claimed(job_id, attempt, datetime.now(timezone.utc))


class PostgresJobQueue:
    """Job persistence operations; transaction ownership remains with the caller."""

    def __init__(self, session: Session, model: type[Any] | None = None) -> None:
        if model is None:
            from farm_twin.db.models import AsyncJobORM
            model = AsyncJobORM
        self.session = session
        self.model = model

    def enqueue(
        self, tenant_id: str, kind: str, payload: dict[str, Any], idempotency_key: str,
    ) -> dict[str, Any]:
        if not tenant_id or not kind or not idempotency_key:
            raise ValueError("tenant, job kind, and idempotency key are required")
        digest = _canonical_hash(payload)
        statement = (
            insert(self.model)
            .values(id=uuid4(), tenant_id=tenant_id, kind=kind, payload=payload, status="QUEUED",
                    idempotency_key=idempotency_key, request_hash=digest)
            .on_conflict_do_nothing(index_elements=[self.model.tenant_id, self.model.kind, self.model.idempotency_key])
        )
        inserted = getattr(self.session.execute(statement), "rowcount", 0)
        row = self.session.scalar(
            select(self.model).where(self.model.tenant_id == tenant_id,
                                     self.model.kind == kind,
                                     self.model.idempotency_key == idempotency_key)
        )
        if row is None:
            raise RuntimeError("idempotent job insertion did not return a job")
        if row.request_hash != digest:
            raise ValueError("Idempotency-Key was already used with a different request payload")
        return {"job_id": str(row.id), "status": row.status, "created": bool(inserted)}

    def claim(
        self, *, limit: int = 1, lease_seconds: int = 300, now: datetime | None = None,
        kind: str | None = None, idempotency_key: str | None = None,
        max_attempts: int | None = None,
    ) -> list[Any]:
        if limit < 1 or lease_seconds < 1:
            raise ValueError("limit and lease duration must be positive")
        if max_attempts is not None and max_attempts < 1:
            raise ValueError("max_attempts must be positive")
        instant = now or datetime.now(timezone.utc)
        statement = (
            select(self.model)
            .where(self.model.created_at <= instant,
                   or_(self.model.status == "QUEUED",
                       (self.model.status == "RUNNING") & (self.model.lease_expires_at <= instant)))
            .order_by(self.model.created_at, self.model.id)
            .limit(limit)
            .with_for_update(skip_locked=True)
        )
        if kind is not None:
            statement = statement.where(self.model.kind == kind)
        if idempotency_key is not None:
            statement = statement.where(self.model.idempotency_key == idempotency_key)
        rows = list(self.session.scalars(statement))
        claimed = []
        for row in rows:
            if max_attempts is not None and row.attempts >= max_attempts:
                row.status = "FAILED"
                row.error = {"type": "AttemptsExhausted", "message": "Job exhausted its allowed attempts"}
                row.finished_at = instant
                row.lease_expires_at = None
                continue
            claimed.append(row)
            row.status = "RUNNING"
            row.started_at = instant
            row.lease_expires_at = instant + timedelta(seconds=lease_seconds)
            row.attempts += 1
        self.session.flush()
        return claimed

    def _claimed(self, job_id: UUID, attempt: int, instant: datetime) -> Any:
        row = self.session.scalar(select(self.model).where(self.model.id == job_id).with_for_update())
        if (row is None or row.status != "RUNNING" or
            row.attempts != attempt or row.lease_expires_at is None or row.lease_expires_at <= instant):
            raise LeaseLostError("job lease is no longer owned")
        return row

    def heartbeat(self, job_id: UUID, attempt: int, *, lease_seconds: int,
                  now: datetime | None = None) -> None:
        if lease_seconds < 1:
            raise ValueError("lease duration must be positive")
        instant = now or datetime.now(timezone.utc)
        row = self._claimed(job_id, attempt, instant)
        row.lease_expires_at = instant + timedelta(seconds=lease_seconds)
        self.session.flush()

    def complete(self, job_id: UUID, result: dict[str, Any], now: datetime | None = None,
                 *, attempt: int) -> None:
        row = self._claimed(job_id, attempt, now or datetime.now(timezone.utc))
        if row is None or row.status != "RUNNING":
            raise ValueError("only a claimed job can be completed")
        row.status = "SUCCEEDED"
        row.result = result
        row.error = None
        row.finished_at = now or datetime.now(timezone.utc)
        row.lease_expires_at = None
        self.session.flush()

    def fail(self, job_id: UUID, error: dict[str, Any], *, attempt: int, max_attempts: int = 5,
             retry_delay_seconds: int = 30, now: datetime | None = None) -> None:
        instant = now or datetime.now(timezone.utc)
        row = self._claimed(job_id, attempt, instant)
        row.error = error
        row.lease_expires_at = None
        if row.attempts >= max_attempts:
            row.status = "FAILED"
            row.finished_at = instant
        else:
            row.status = "QUEUED"
            row.created_at = instant + timedelta(seconds=retry_delay_seconds * min(32, 2 ** (row.attempts - 1)))
        self.session.flush()


JobHandler = Callable[[dict[str, Any]], dict[str, Any] | Awaitable[dict[str, Any]]]


async def run_worker(
    session_factory: Callable[[], Session],
    handlers: dict[str, JobHandler],
    stop: asyncio.Event,
    *,
    poll_seconds: float = 1.0,
    lease_seconds: int = 300,
    max_attempts: int = 5,
) -> None:
    """Run one worker process. Handlers must be idempotent because leases provide at-least-once delivery."""
    if poll_seconds <= 0 or lease_seconds < 1 or max_attempts < 1:
        raise ValueError("poll interval, lease duration and attempt limit must be positive")
    while not stop.is_set():
        with session_factory() as session, session.begin():
            rows = PostgresJobQueue(session).claim(limit=1, lease_seconds=lease_seconds, max_attempts=max_attempts)
            claimed = [(row.id, row.kind, dict(row.payload), row.attempts) for row in rows]
        if not claimed:
            try:
                await asyncio.wait_for(stop.wait(), timeout=poll_seconds)
            except TimeoutError:
                pass
            continue
        job_id, kind, payload, attempts = claimed[0]
        handler = handlers.get(kind)
        async def renew_lease() -> None:
            while True:
                await asyncio.sleep(max(0.1, lease_seconds / 3))
                def renew() -> None:
                    with session_factory() as session, session.begin():
                        PostgresJobQueue(session).heartbeat(job_id, attempts, lease_seconds=lease_seconds)
                await asyncio.to_thread(renew)

        heartbeat_task = asyncio.create_task(renew_lease())
        claim_token = current_job_claim.set((job_id, attempts))
        try:
            if handler is None:
                raise LookupError(f"no worker handler registered for {kind!r}")
            if inspect.iscoroutinefunction(handler):
                result = await handler(payload)
            else:
                result = await asyncio.to_thread(handler, payload)
                if inspect.isawaitable(result):
                    result = await result
            if not isinstance(result, dict):
                raise TypeError("job handler must return a JSON object")
            with session_factory() as session, session.begin():
                PostgresJobQueue(session).complete(job_id, result, attempt=attempts)
        except LeaseLostError:
            pass
        except Exception as exc:
            try:
                with session_factory() as session, session.begin():
                    PostgresJobQueue(session).fail(
                        job_id, {"type": type(exc).__name__, "message": str(exc)},
                        max_attempts=max_attempts, attempt=attempts,
                    )
            except LeaseLostError:
                pass
        finally:
            current_job_claim.reset(claim_token)
            heartbeat_task.cancel()
            try:
                await heartbeat_task
            except (asyncio.CancelledError, LeaseLostError):
                pass
            except Exception:
                logging.getLogger(__name__).exception("Job lease heartbeat failed")
