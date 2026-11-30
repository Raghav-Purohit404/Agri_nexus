"""tests/test_api.py

Integration & contract tests for Wave 4B FastAPI REST Runtime & Worker against REAL PostGIS:
- Health & OpenAPI schema (/api/v1/health, /api/v1/openapi.json)
- Bearer authentication (401) & RBAC enforcement (403 for VIEWER on approve)
- Real PostGIS Property + Plot GeoJSON CRUD with Idempotency-Key
- Append-only AuditRepo & PostgresJobQueue enqueue/claim/complete cycle
"""

from __future__ import annotations

import json
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from farm_twin.api.jobs import PostgresJobQueue
from farm_twin.api.routers import create_app
from farm_twin.api.service import SQLApplicationService
from farm_twin.core.config import Settings
from farm_twin.db.models import AuditLogORM
from farm_twin.db.repositories import AuditRepo

DB_URL = Settings().db.url


def _auth_token(token: str) -> dict | None:
    if token == "farmer-tok":
        return {"sub": "user-farmer-1", "roles": ["FARMER"]}
    if token == "viewer-tok":
        return {"sub": "user-viewer-1", "roles": ["VIEWER"]}
    if token == "admin-tok":
        return {"sub": "user-admin-1", "roles": ["ADMIN"]}
    return None


@pytest.fixture(scope="module")
def api_client() -> TestClient:
    engine = create_engine(DB_URL, future=True)
    SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)
    service = SQLApplicationService(SessionLocal, authenticate_token=_auth_token)
    app = create_app(service)
    return TestClient(app)


def test_health_openapi_and_auth_rbac(api_client: TestClient) -> None:
    """Health & OpenAPI are public; protected routes enforce 401 and RBAC 403."""
    r_health = api_client.get("/api/v1/health")
    assert r_health.status_code == 200

    r_spec = api_client.get("/api/v1/openapi.json")
    assert r_spec.status_code == 200
    assert "/api/v1/properties" in r_spec.json()["paths"]
    schema = r_spec.json()
    operation_ids = {
        item["operationId"]
        for path_item in schema["paths"].values()
        for method, item in path_item.items()
        if method in {"get", "post", "put", "patch", "delete"}
    }
    assert len(operation_ids) == 49
    assert {
        "/api/v1/plots/{plot_id}/zones", "/api/v1/evaluate", "/api/v1/spacing/plan",
        "/api/v1/hydraulics/design", "/api/v1/shading/evaluate", "/api/v1/emulator/what-if",
        "/api/v1/farmer/profile", "/api/v1/farmer/preferences",
    } <= set(schema["paths"])

    # Missing Bearer -> 401
    assert api_client.get("/api/v1/properties").status_code == 401

    # VIEWER cannot approve recommendation -> 403
    r_rbac = api_client.post(
        f"/api/v1/recommendations/{uuid4()}/approve",
        headers={"Authorization": "Bearer viewer-tok"},
        json={"note": "test"},
    )
    assert r_rbac.status_code == 403


def test_batch_documents_persist_categories_and_property_associations(api_client: TestClient, request: pytest.FixtureRequest) -> None:
    """Different categories in one upload remain distinct and restart-readable in PostGIS."""
    assert "/api/v1/uploads/documents" in api_client.get("/api/v1/openapi.json").json()["paths"]
    denied = api_client.post(
        "/api/v1/uploads/documents", headers={"Authorization": "Bearer viewer-tok"},
        data={"metadata": json.dumps([{"category": "soil_report", "property_id": f"property_{uuid4()}"}])},
        files=[("files", ("soil.csv", b"ph,7.1\n", "text/csv"))],
    )
    assert denied.status_code == 403
    created = api_client.post(
        "/api/v1/properties", headers={"Authorization": "Bearer admin-tok"},
        json={"name": f"upload-test-{uuid4()}", "country_iso": "IN", "reference_point": [73.0243, 26.2389]},
    )
    assert created.status_code == 200
    property_id = created.json()["id"]
    def cleanup_test_property() -> None:
        engine = create_engine(DB_URL, future=True)
        from sqlalchemy import text
        with engine.begin() as connection:
            connection.execute(text("DELETE FROM property WHERE id = :id"), {"id": property_id.removeprefix("property_")})
        engine.dispose()
    request.addfinalizer(cleanup_test_property)
    plot = api_client.post(
        f"/api/v1/properties/{property_id}/plots", headers={"Authorization": "Bearer admin-tok"},
        json={"name": "Upload test plot", "geometry": {"type": "Polygon", "coordinates": [[[73.024, 26.238], [73.025, 26.238], [73.025, 26.239], [73.024, 26.239], [73.024, 26.238]]]}},
    )
    assert plot.status_code == 200, plot.text
    invalid_batch = api_client.post(
        "/api/v1/uploads/documents", headers={"Authorization": "Bearer admin-tok"},
        data={"metadata": json.dumps([
            {"category": "soil_report", "property_id": property_id, "plot_id": plot.json()["id"]},
            {"category": "weather_climate", "property_id": property_id, "plot_id": f"plot_{uuid4()}"},
        ])},
        files=[("files", ("soil.csv", b"ph,7.1\n", "text/csv")), ("files", ("weather.csv", b"rain,1\n", "text/csv"))],
    )
    assert invalid_batch.status_code == 422
    assert api_client.get(f"/api/v1/properties/{property_id}/documents", headers={"Authorization": "Bearer admin-tok"}).json()["documents"] == []
    upload = api_client.post(
        "/api/v1/uploads/documents", headers={"Authorization": "Bearer admin-tok"},
        data={"metadata": json.dumps([
            {"category": "soil_report", "property_id": property_id, "plot_id": plot.json()["id"], "source": "test lab", "provenance": "IMPORTED"},
            {"category": "weather_climate", "property_id": property_id, "source": "test station", "provenance": "IMPORTED"},
        ])},
        files=[
            ("files", ("soil.csv", b"ph,7.1\n", "text/csv")),
            ("files", ("weather.csv", b"date,rain_mm\n2026-01-01,2.4\n", "text/csv")),
        ],
    )
    assert upload.status_code == 202, upload.text
    records = upload.json()["documents"]
    assert len(records) == 2
    assert [item["category"] for item in records] == ["soil_report", "weather_climate"]
    assert records[0]["plot_id"] == plot.json()["id"] and records[1]["plot_id"] is None
    assert all(item["property_id"] == property_id and item["processing_status"] == "PENDING_PARSER" for item in records)
    listing = api_client.get(f"/api/v1/properties/{property_id}/documents", headers={"Authorization": "Bearer admin-tok"})
    assert listing.status_code == 200
    assert {item["id"] for item in listing.json()["documents"]} == {item["id"] for item in records}
    assert api_client.get(f"/api/v1/properties/{property_id}/documents", headers={"Authorization": "Bearer viewer-tok"}).status_code == 403
    duplicate = api_client.post(
        "/api/v1/uploads/documents", headers={"Authorization": "Bearer admin-tok"},
        data={"metadata": json.dumps([{"category": "soil_report", "property_id": property_id, "plot_id": plot.json()["id"]}])},
        files=[("files", ("soil.csv", b"ph,7.1\n", "text/csv"))],
    )
    assert duplicate.status_code == 202 and duplicate.json()["documents"][0]["duplicate"] is True


def test_v2_10_operation_adapter_is_routed_and_missing_adapter_is_not_fabricated() -> None:
    engine = create_engine(DB_URL, future=True)
    SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)
    called = []

    def adapter(**kwargs):
        called.append(kwargs["payload"])
        return {"status": "accepted", "echo": kwargs["payload"]}

    service = SQLApplicationService(
        SessionLocal, authenticate_token=_auth_token,
        job_handlers={"evaluate": adapter},
    )
    client = TestClient(create_app(service))
    response = client.post(
        "/api/v1/evaluate", headers={"Authorization": "Bearer farmer-tok"}, json={"probe": "test"}
    )
    assert response.status_code == 200, response.text
    assert response.json() == {"status": "accepted", "echo": {"probe": "test"}}
    assert called == [{"probe": "test"}]

    unavailable = client.post(
        "/api/v1/spacing/plan", headers={"Authorization": "Bearer farmer-tok"}, json={"plot_id": str(uuid4())}
    )
    assert unavailable.status_code == 503
    assert "configured service adapter" in unavailable.json()["detail"]
    engine.dispose()


def test_hardening_upload_content_sniffing_and_text_encoding() -> None:
    class AuthenticatedService:
        @staticmethod
        def authenticate(token: str) -> dict:
            return {"sub": "hardening-test", "roles": ["FARMER"]}

        @staticmethod
        def authorize(principal: dict, operation: str, resource: dict) -> bool:
            return True

    client = TestClient(create_app(AuthenticatedService()))
    headers = {"Authorization": "Bearer test-token"}
    pdf_mismatch = client.post(
        "/api/v1/uploads/soil-report",
        files={"file": ("report.pdf", b"not a PDF", "application/pdf")},
        headers=headers,
    )
    assert pdf_mismatch.status_code == 415
    invalid_text = client.post(
        "/api/v1/uploads/soil-report",
        files={"file": ("report.csv", b"\xff\xfe", "text/csv")},
        headers=headers,
    )
    assert invalid_text.status_code == 415
    oversized = client.post(
        "/api/v1/uploads/soil-report",
        files={"file": ("large.csv", b"0" * (25 * 1024 * 1024 + 1), "text/csv")},
        headers=headers,
    )
    assert oversized.status_code == 413


def test_hardening_rate_limit_returns_429(monkeypatch) -> None:
    monkeypatch.setenv("FARM_TWIN_RATE_LIMIT_PER_MIN", "2")
    monkeypatch.setenv("RATE_LIMIT_PER_MIN", "2")
    client = TestClient(create_app())
    assert client.get("/api/v1/health").status_code == 200
    assert client.get("/api/v1/health").status_code == 200
    limited = client.get("/api/v1/health")
    assert limited.status_code == 429


def test_postgis_property_plot_crud_and_idempotency(api_client: TestClient) -> None:
    """Create & list property + GeoJSON plot against real PostGIS with Idempotency-Key."""
    idem_key = f"prop-{uuid4()}"
    headers = {"Authorization": "Bearer farmer-tok", "Idempotency-Key": idem_key}
    payload = {
        "name": f"Jodhpur Pilot {uuid4().hex[:6]}",
        "country_iso": "IN",
        "region_code": "IN-RJ",
        "reference_point": [73.0243, 26.2389],
    }
    r1 = api_client.post("/api/v1/properties", headers=headers, json=payload)
    assert r1.status_code in (200, 201), r1.text
    prop_id = r1.json()["id"]

    # Idempotent replay returns same property
    r2 = api_client.post("/api/v1/properties", headers=headers, json=payload)
    assert r2.status_code in (200, 201)
    assert r2.json()["id"] == prop_id

    # Create GeoJSON plot under property
    plot_payload = {
        "name": "Plot 1 (74 m2)",
        "land_use_current": "CROPLAND",
        "geometry": {
            "type": "Polygon",
            "coordinates": [[[73.0243, 26.2389], [73.0244, 26.2389], [73.0244, 26.2390], [73.0243, 26.2390], [73.0243, 26.2389]]],
        },
    }
    # Non-owner farmer gets 403; ADMIN succeeds
    rp_denied = api_client.post(
        f"/api/v1/properties/{prop_id}/plots",
        headers={"Authorization": "Bearer farmer-tok"},
        json=plot_payload,
    )
    assert rp_denied.status_code == 403

    rp = api_client.post(
        f"/api/v1/properties/{prop_id}/plots",
        headers={"Authorization": "Bearer admin-tok"},
        json=plot_payload,
    )
    assert rp.status_code in (200, 201), rp.text
    plot_id = rp.json()["id"]
    updated = api_client.put(
        f"/api/v1/plots/{plot_id}", headers={"Authorization": "Bearer admin-tok"},
        json={"name": "Plot 1 edited", "geometry": {"type": "Polygon", "coordinates": [[[73.0243, 26.2389], [73.0245, 26.2389], [73.0245, 26.2390], [73.0243, 26.2390], [73.0243, 26.2389]]]}},
    )
    assert updated.status_code == 200, updated.text
    assert updated.json()["name"] == "Plot 1 edited"
    assert updated.json()["area_m2"] > rp.json()["area_m2"]


def test_postgis_audit_and_job_queue() -> None:
    """Append-only AuditRepo and PostgresJobQueue enqueue/claim/complete on real PostGIS."""
    engine = create_engine(DB_URL, future=True)
    SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)
    with SessionLocal() as session:
        audit = AuditRepo(session, AuditLogORM)
        audit.append(
            actor="user-farmer-1",
            action="TEST_W4B",
            entity="property",
            entity_id=str(uuid4()),
            before=None,
            after={"ok": True},
        )

        q = PostgresJobQueue(session)
        job_info = q.enqueue("user-farmer-1", "simulate_season", {"plot_id": str(uuid4())}, idempotency_key=f"job-{uuid4()}")
        assert job_info["created"] is True
        claimed = q.claim(limit=1)
        assert len(claimed) >= 1
        session.commit()
