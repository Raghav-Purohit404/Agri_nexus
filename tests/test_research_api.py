"""Research job lifecycle through the application and real PostGIS."""

from uuid import UUID, uuid4
from time import monotonic, sleep

from sqlalchemy.orm import sessionmaker

from farm_twin.api.jobs import PostgresJobQueue
from farm_twin.api.service import SQLApplicationService
from farm_twin.api.routers import create_app
from fastapi.testclient import TestClient


def test_research_job_round_trip(tmp_path, monkeypatch, research_engine):
    engine = research_engine
    sessions = sessionmaker(bind=engine, expire_on_commit=False)
    service = SQLApplicationService(sessions, authenticate_token=lambda token: {
        "sub": f"research-{token}", "roles": ["FARMER" if token == "owner" else "VIEWER"]
    })
    monkeypatch.chdir(tmp_path)
    key = str(uuid4())
    headers = {"Authorization": "Bearer owner", "Idempotency-Key": key}
    with TestClient(create_app(service)) as client:
        response = client.post("/api/v1/research/runs", headers=headers, json={"study": "FT03"})
        assert response.status_code == 200, response.text
        job_id = response.json()["job_id"]
        again = client.post("/api/v1/research/runs", headers=headers, json={"study": "FT03"})
        assert again.json()["job_id"] == job_id
        assert client.get(f"/api/v1/research/runs/{job_id}", headers={"Authorization": "Bearer viewer"}).status_code == 404
        with sessions.begin() as session:
            queue = PostgresJobQueue(session)
            rows = queue.claim(kind="research_chunks", idempotency_key=key)
            payload = rows[0].payload if rows else None
            attempt = rows[0].attempts if rows else None
        if payload is not None:
            from farm_twin.api.jobs import current_job_claim
            from farm_twin.research.worker import run_chunks
            token = current_job_claim.set((UUID(job_id), attempt))
            try:
                result = run_chunks(payload, sessions)
            finally:
                current_job_claim.reset(token)
            with sessions.begin() as session:
                PostgresJobQueue(session).complete(UUID(job_id), result, attempt=attempt)
        deadline = monotonic() + 30
        while monotonic() < deadline:
            status = client.get(f"/api/v1/research/runs/{job_id}", headers=headers)
            if status.json()["status"] in {"SUCCEEDED", "FAILED"}:
                break
            sleep(.1)
        status = client.get(f"/api/v1/research/runs/{job_id}", headers=headers)
        assert status.status_code == 200
        assert status.json()["status"] == "SUCCEEDED"
        assert status.json()["result"]["study"] == "FT03"
    engine.dispose()
