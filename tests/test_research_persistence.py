"""Research persistence and deterministic checkpoint recovery on PostGIS."""
from datetime import datetime
from uuid import uuid4

import pytest
from sqlalchemy.orm import Session

from farm_twin.research.persistence import ResearchRepository
from farm_twin.research.checkpoint import execute_chunks
from farm_twin.research.persistence import EvaluationRepository
from farm_twin.research.worker import run_chunks
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient
from farm_twin.api.routers import create_app
from farm_twin.api.service import SQLApplicationService
from test_research_temporal import event



def test_persistent_snapshot_and_revision(research_engine):
    engine = research_engine
    with Session(engine) as session:
        with session.begin():
            repo = ResearchRepository(session)
            dataset = repo.create_dataset(str(uuid4()), "synthetic")
            first = event()
            repo.append(dataset, [first, first])
            repo.append(dataset, [event(2, "2023-05-01T09:00:00+05:30", value=38)])
            cut = datetime.fromisoformat("2023-05-01T08:00:00+05:30")
            state = repo.snapshot(dataset, as_of=cut, farm_id="f", split_id="s",
                                  transform_hash="v1", consent_scope="research")
            assert [e.revision_id for e in state.events] == [1]
            assert repo.snapshot(dataset, as_of=cut, farm_id="f", split_id="s",
                                 transform_hash="v1", consent_scope="research").content_hash == state.content_hash
            with pytest.raises(ValueError):
                repo.append(dataset, [event(value=99)])
        session.rollback()
    engine.dispose()


def test_checkpoint_resume_matches_uninterrupted(tmp_path):
    from farm_twin.research.checkpoint import FileCheckpoint
    def compute(i, rng):
        return int(rng.integers(100000))
    saved = FileCheckpoint(tmp_path / "checkpoint.json", "protocol", 17)
    partial = execute_chunks(saved, total=8, compute=compute, stop=lambda: saved.count >= 3)
    assert len(partial) == 3
    resumed = execute_chunks(FileCheckpoint(tmp_path / "checkpoint.json", "protocol", 17),
                             total=8, compute=compute)
    fresh = execute_chunks(FileCheckpoint(tmp_path / "fresh.json", "protocol", 17), total=8, compute=compute)
    assert resumed == fresh
    with pytest.raises(ValueError):
        FileCheckpoint(tmp_path / "checkpoint.json", "different", 17)


def test_execution_lifecycle_and_outcome_order(research_engine):
    sessions = sessionmaker(research_engine, expire_on_commit=False)
    with sessions.begin() as session:
        repo = ResearchRepository(session)
        dataset = repo.create_dataset("synthetic", "test")
        execution = repo.create_execution(dataset, protocol_hash="a"*64, seed=12, total=205)
        repo.transition(execution, "QUEUED")
        with pytest.raises(ValueError):
            EvaluationRepository(session).record(execution, 0, available_at=datetime.now().astimezone(),
                                                 value=1, source="synthetic", synthetic=True)
    result = run_chunks({"execution_id": str(execution)}, sessions)
    assert result["state"] == "COMPLETED"
    result = run_chunks({"execution_id": str(execution)}, sessions)
    assert result["state"] == "COMPLETED"
    with sessions.begin() as session:
        repo = ResearchRepository(session)
        cancelled = repo.create_execution(dataset, protocol_hash="b"*64, seed=12, total=3)
        repo.transition(cancelled, "QUEUED")
        repo.transition(cancelled, "CANCELLED")
        with pytest.raises(ValueError):
            repo.transition(cancelled, "COMPLETED")
        repo.transition(cancelled, "QUEUED")
    assert run_chunks({"execution_id": str(cancelled)}, sessions)["state"] == "COMPLETED"


def test_worker_rejects_corrupted_checkpoint_before_publishing(research_engine):
    from farm_twin.research.contracts import digest
    from farm_twin.research.worker import synthetic_case

    sessions = sessionmaker(research_engine, expire_on_commit=False)
    with sessions.begin() as session:
        repo = ResearchRepository(session)
        dataset = repo.create_dataset("synthetic", "checkpoint integrity")
        execution = repo.create_execution(dataset, protocol_hash="c"*64, seed=8, total=105)
        repo.transition(execution, "QUEUED")
        repo.transition(execution, "RUNNING")
        valid = digest([synthetic_case(8, i) for i in range(100)])
        repo.transition(execution, "CHECKPOINTED", completed=100, checkpoint_hash=valid)
    result = run_chunks({"execution_id": str(execution)}, sessions)
    assert result["state"] == "COMPLETED"
    assert result["manifest"]["seed"] == 8
    assert result["manifest"]["protocol_hash"] == "c"*64
    assert result["manifest"]["data_hash"] == result["digest"]
    assert len(result["manifest"]["simulator_sha256"]) == 64

    with sessions.begin() as session:
        repo = ResearchRepository(session)
        broken = repo.create_execution(dataset, protocol_hash="d"*64, seed=8, total=105)
        repo.transition(broken, "QUEUED")
        repo.transition(broken, "RUNNING")
        repo.transition(broken, "CHECKPOINTED", completed=100, checkpoint_hash="invalid")
    with pytest.raises(ValueError, match="checkpoint integrity"):
        run_chunks({"execution_id": str(broken)}, sessions)
    with sessions.begin() as session:
        from farm_twin.db.research_models import ResearchArtifact, ResearchExecution
        row = session.get(ResearchExecution, broken)
        assert row.state == "CHECKPOINTED"
        assert row.completed == 100
        assert session.get(ResearchArtifact, (broken, "summary")) is None


@pytest.mark.parametrize("study", ["FT01", "FT02", "FT03", "FT04"])
def test_persistent_study_dispatch_and_replay(research_engine, study):
    from farm_twin.db.research_models import ResearchArtifact

    sessions = sessionmaker(research_engine, expire_on_commit=False)
    with sessions.begin() as session:
        repo = ResearchRepository(session)
        dataset = repo.create_dataset("synthetic", "study dispatch")
        execution = repo.create_execution(dataset, protocol_hash="e"*64, seed=12, total=2, study=study)
        repo.transition(execution, "QUEUED")
    result = run_chunks({"execution_id": str(execution)}, sessions)
    assert result["study"] == study
    assert result["state"] == "COMPLETED"
    assert run_chunks({"execution_id": str(execution)}, sessions) == result
    with sessions.begin() as session:
        assert session.get(ResearchArtifact, (execution, "unit:00000")) is not None
        assert session.get(ResearchArtifact, (execution, "unit:00001")) is not None


def test_stale_worker_cannot_publish_study_checkpoint(research_engine):
    from datetime import timedelta, timezone
    from farm_twin.api.jobs import LeaseLostError, PostgresJobQueue, current_job_claim

    sessions = sessionmaker(research_engine, expire_on_commit=False)
    with sessions.begin() as session:
        repo = ResearchRepository(session)
        dataset = repo.create_dataset("synthetic", "lease test")
        execution = repo.create_execution(dataset, protocol_hash="f"*64, seed=2, total=1, study="FT03")
        repo.transition(execution, "QUEUED")
        queue = PostgresJobQueue(session)
        key = str(uuid4())
        job = queue.enqueue("test-owner", "research_chunks", {"execution_id": str(execution)}, key)
        now = datetime.now(timezone.utc) + timedelta(seconds=2)
        first = queue.claim(kind="research_chunks", idempotency_key=key, now=now, lease_seconds=1)[0]
        old_attempt = first.attempts
        queue.claim(kind="research_chunks", idempotency_key=key, now=now+timedelta(seconds=2))
    from uuid import UUID
    token = current_job_claim.set((UUID(job["job_id"]), old_attempt))
    try:
        with pytest.raises(LeaseLostError):
            run_chunks({"execution_id": str(execution)}, sessions)
    finally:
        current_job_claim.reset(token)
    with sessions.begin() as session:
        from farm_twin.db.research_models import ResearchExecution
        assert session.get(ResearchExecution, execution).state == "QUEUED"


def test_cancel_during_study_does_not_publish(research_engine, monkeypatch):
    from farm_twin.db.research_models import ResearchArtifact

    sessions = sessionmaker(research_engine, expire_on_commit=False)
    with sessions.begin() as session:
        repo = ResearchRepository(session)
        dataset = repo.create_dataset("synthetic", "cancel test")
        execution = repo.create_execution(dataset, protocol_hash="a"*64, seed=2, total=1, study="FT03")
        repo.transition(execution, "QUEUED")

    def cancel_then_compute(study, mode, seed):
        with sessions.begin() as session:
            ResearchRepository(session).transition(execution, "CANCEL_REQUESTED")
        return {"synthetic": True}

    monkeypatch.setattr("farm_twin.research.experiments.run.study_results", cancel_then_compute)
    assert run_chunks({"execution_id": str(execution)}, sessions)["state"] == "CANCELLED"
    with sessions.begin() as session:
        assert session.get(ResearchArtifact, (execution, "unit:00000")) is None


def test_research_workspace_api(research_engine):
    sessions = sessionmaker(research_engine, expire_on_commit=False)
    service = SQLApplicationService(sessions, authenticate_token=lambda t: {"sub": t, "roles": ["FARMER"]})
    headers = {"Authorization": "Bearer researcher", "Idempotency-Key": str(uuid4())}
    with TestClient(create_app(service)) as client:
        response = client.post("/api/v1/research/datasets", headers=headers,
                               json={"name": "synthetic", "events": [event().model_dump(mode="json")]})
        assert response.status_code == 200, response.text
        dataset = response.json()["dataset_id"]
        body = dict(dataset_id=dataset, farm_id="f", consent_scope="research",
                    as_of="2023-05-01T08:00:00+05:30", split_id="s", transform_hash="v")
        headers["Idempotency-Key"] = str(uuid4())
        assert client.post("/api/v1/research/snapshots", headers=headers, json=body).json()["records"] == 1
        assert client.post("/api/v1/research/snapshots", headers={"Authorization": "Bearer other"},
                           json=body).status_code == 404
        headers["Idempotency-Key"] = str(uuid4())
        response = client.post("/api/v1/research/executions", headers=headers,
                               json=dict(dataset_id=dataset, seed=4, total=3))
        assert response.status_code == 200, response.text
        execution = response.json()["execution_id"]
        assert client.get(f"/api/v1/research/executions/{execution}", headers=headers).status_code == 200
        headers["Idempotency-Key"] = str(uuid4())
        assert client.post(f"/api/v1/research/executions/{execution}/cancel", headers=headers).json()["state"] == "CANCELLED"
        headers["Idempotency-Key"] = str(uuid4())
        assert client.post(f"/api/v1/research/executions/{execution}/resume", headers=headers).json()["state"] == "QUEUED"
