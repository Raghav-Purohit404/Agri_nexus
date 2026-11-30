"""PostgreSQL-backed worker loop integration checks."""
import asyncio
from uuid import uuid4

from sqlalchemy import create_engine, select, text

from farm_twin.api.jobs import PostgresJobQueue, run_worker
from farm_twin.core.config import Settings
from farm_twin.runtime_services import create_worker
from farm_twin.db.models import AsyncJobORM


def test_postgres_worker_executes_an_optimization_job() -> None:
    engine = create_engine(Settings().db.url, connect_args={"connect_timeout": 1})
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT PostGIS_Version()"))
    except Exception:
        engine.dispose()
        import pytest
        pytest.skip("requires live PostGIS")
    engine.dispose()
    session_factory, handlers = create_worker()
    key = f"worker-integration-{uuid4()}"
    with session_factory() as session, session.begin():
        queued = PostgresJobQueue(session).enqueue(
            "worker-integration", "optimize",
            {"payoff": [[[5, 6], [3, 10]]], "capex": [[1, 2]], "budget": 2,
             "alpha": 0.5, "risk_lambda": 0}, key,
        )
    job_id = queued["job_id"]

    async def run_until_complete() -> None:
        stop = asyncio.Event()
        task = asyncio.create_task(run_worker(session_factory, handlers, stop, poll_seconds=0.02))
        try:
            for _ in range(100):
                await asyncio.sleep(0.02)
                with session_factory() as session:
                    row = session.get(AsyncJobORM, job_id)
                    if row and row.status in {"SUCCEEDED", "FAILED"}:
                        assert row.status == "SUCCEEDED", row.error
                        assert row.result["option_indices"] == [1]
                        return
            raise AssertionError("PostgreSQL worker did not complete the optimization job")
        finally:
            stop.set()
            await asyncio.wait_for(task, timeout=2)

    asyncio.run(run_until_complete())
