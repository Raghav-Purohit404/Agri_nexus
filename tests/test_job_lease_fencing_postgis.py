from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

from farm_twin.api.jobs import LeaseLostError, PostgresJobQueue
from farm_twin.core.config import Settings


def test_reclaimed_job_rejects_stale_attempt_and_honours_retry_delay():
    engine = create_engine(Settings().db.url, connect_args={"connect_timeout": 1})
    try:
        connection = engine.connect()
        connection.execute(text("SELECT PostGIS_Version()"))
        connection.rollback()
    except Exception:
        engine.dispose()
        pytest.skip("requires live PostGIS")
    try:
        transaction = connection.begin()
        with Session(bind=connection, join_transaction_mode="rollback_only") as session:
            queue = PostgresJobQueue(session)
            key = str(uuid4())
            job = queue.enqueue("lease-test", "lease-test", {}, key)
            ident = UUID(job["job_id"])
            now = datetime.now(timezone.utc) + timedelta(seconds=2)
            first = queue.claim(kind="lease-test", idempotency_key=key, now=now, lease_seconds=3)[0]
            attempt = first.attempts
            queue.heartbeat(ident, attempt, lease_seconds=3, now=now+timedelta(seconds=1))
            second = queue.claim(kind="lease-test", idempotency_key=key, now=now+timedelta(seconds=5))[0]
            assert second.attempts == attempt+1
            with pytest.raises(LeaseLostError):
                queue.complete(ident, {"stale": True}, now=now+timedelta(seconds=6), attempt=attempt)
            queue.fail(ident, {"error": "retry"}, now=now+timedelta(seconds=6),
                       retry_delay_seconds=10, attempt=attempt+1)
            assert queue.claim(kind="lease-test", idempotency_key=key, now=now+timedelta(seconds=7)) == []
            assert len(queue.claim(kind="lease-test", idempotency_key=key,
                                   now=now+timedelta(seconds=27))) == 1
        transaction.rollback()
    finally:
        connection.close()
        engine.dispose()
