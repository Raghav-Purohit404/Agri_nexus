from uuid import uuid4

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from farm_twin.core.config import Settings
from farm_twin.db.mlops_repositories import PostgresCheckpointStore


def test_checkpoint_can_be_restored_after_database_session_and_engine_restart():
    thread_id, checkpoint_id = f"restart-{uuid4()}", f"checkpoint-{uuid4()}"
    first_engine = create_engine(Settings().db.url)
    first_sessions = sessionmaker(bind=first_engine, expire_on_commit=False)
    with first_sessions() as session, session.begin():
        PostgresCheckpointStore(session).put(
            thread_id, checkpoint_id,
            {"step": 3, "state": {"plot": "plot-id", "evidence_ids": ["obs-1"]}},
            {"provider": "fake", "test_scope": "synthetic-control-only"},
        )
    first_engine.dispose()

    restarted_engine = create_engine(Settings().db.url)
    restarted_sessions = sessionmaker(bind=restarted_engine, expire_on_commit=False)
    try:
        with restarted_sessions() as session:
            restored = PostgresCheckpointStore(session).get(thread_id, checkpoint_id)
            assert restored == {
                "checkpoint": {"step": 3, "state": {"plot": "plot-id", "evidence_ids": ["obs-1"]}},
                "metadata": {"provider": "fake", "test_scope": "synthetic-control-only"},
            }
    finally:
        restarted_engine.dispose()
