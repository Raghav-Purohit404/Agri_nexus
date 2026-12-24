"""Exercise prediction/evaluation grants in an isolated PostGIS transaction."""
from uuid import uuid4

import pytest
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError
from sqlalchemy.orm import sessionmaker


def test_research_role_grants_deny_prediction_outcomes(research_engine):
    from farm_twin.db.research_permissions import grant_research_roles, verify_research_connection

    prediction = "ft_pred_" + uuid4().hex
    evaluation = "ft_eval_" + uuid4().hex
    with research_engine.connect() as conn:
        transaction = conn.begin()
        try:
            schema = conn.scalar(text("SELECT current_schema()"))
            conn.execute(text(f'CREATE ROLE "{prediction}" NOLOGIN NOINHERIT NOSUPERUSER NOCREATEROLE'))
            conn.execute(text(f'CREATE ROLE "{evaluation}" NOLOGIN NOINHERIT NOSUPERUSER NOCREATEROLE'))
            grant_research_roles(conn, schema=schema, prediction_role=prediction, evaluation_role=evaluation)
            conn.execute(text(f'SET LOCAL ROLE "{prediction}"'))
            verify_research_connection(conn, schema=schema, kind="prediction")
            conn.execute(text(f'SELECT count(*) FROM "{schema}".research_revision'))
            with pytest.raises(DBAPIError):
                with conn.begin_nested():
                    conn.execute(text(f'SELECT count(*) FROM "{schema}".research_outcome'))
            conn.execute(text("RESET ROLE"))
            conn.execute(text(f'SET LOCAL ROLE "{evaluation}"'))
            verify_research_connection(conn, schema=schema, kind="evaluation")
            conn.execute(text(f'SELECT count(*) FROM "{schema}".research_outcome'))
            with pytest.raises(DBAPIError):
                with conn.begin_nested():
                    conn.execute(text(f'DELETE FROM "{schema}".research_decision'))
            conn.execute(text("RESET ROLE"))
        finally:
            transaction.rollback()


def test_restricted_prediction_worker_can_fence_and_publish(research_engine):
    from uuid import UUID
    from farm_twin.api.jobs import PostgresJobQueue, current_job_claim
    from farm_twin.db.research_permissions import grant_research_roles
    from farm_twin.research.persistence import ResearchRepository
    from farm_twin.research.worker import run_chunks

    prediction, evaluation = "ft_pred_" + uuid4().hex, "ft_eval_" + uuid4().hex
    with research_engine.connect() as conn:
        transaction = conn.begin()
        try:
            schema = conn.scalar(text("SELECT current_schema()"))
            for role in (prediction, evaluation):
                conn.execute(text(f'CREATE ROLE "{role}" NOLOGIN NOINHERIT NOSUPERUSER NOCREATEROLE'))
            grant_research_roles(conn, schema=schema, prediction_role=prediction, evaluation_role=evaluation)
            admin = sessionmaker(bind=conn, expire_on_commit=False, join_transaction_mode="create_savepoint")
            with admin.begin() as session:
                repo = ResearchRepository(session)
                dataset = repo.create_dataset("synthetic", "restricted worker")
                execution = repo.create_execution(dataset, protocol_hash="b"*64, seed=7, total=1, study="FT03")
                repo.transition(execution, "QUEUED")
                queue = PostgresJobQueue(session)
                key = str(uuid4())
                job = queue.enqueue("test-owner", "research_chunks", {"execution_id": str(execution)}, key)
                attempt = queue.claim(kind="research_chunks", idempotency_key=key)[0].attempts
            conn.execute(text(f'SET LOCAL ROLE "{prediction}"'))
            restricted = sessionmaker(bind=conn, expire_on_commit=False, join_transaction_mode="create_savepoint",
                                      info={"research_lease_schema": schema})
            token = current_job_claim.set((UUID(job["job_id"]), attempt))
            try:
                result = run_chunks({"execution_id": str(execution)}, restricted)
            finally:
                current_job_claim.reset(token)
            assert result["state"] == "COMPLETED"
            assert result["study"] == "FT03"
            conn.execute(text("RESET ROLE"))
        finally:
            transaction.rollback()
