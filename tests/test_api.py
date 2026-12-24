"""tests/test_api.py

Integration & contract tests for Wave 4B FastAPI REST Runtime & Worker against REAL PostGIS:
- Health & OpenAPI schema (/api/v1/health, /api/v1/openapi.json)
- Bearer authentication (401) & RBAC enforcement (403 for VIEWER on approve)
- Real PostGIS Property + Plot GeoJSON CRUD with Idempotency-Key
- Append-only AuditRepo & PostgresJobQueue enqueue/claim/complete cycle
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.exc import DBAPIError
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
    assert len(operation_ids) == 65
    assert {
        "/api/v1/plots/{plot_id}/zones", "/api/v1/evaluate", "/api/v1/spacing/plan",
        "/api/v1/hydraulics/design", "/api/v1/shading/evaluate", "/api/v1/emulator/what-if",
        "/api/v1/farmer/profile", "/api/v1/farmer/preferences",
        "/api/v1/research/runs", "/api/v1/research/runs/{job_id}",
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
    consent = api_client.post("/api/v1/privacy/consent", headers={"Authorization": "Bearer admin-tok"},
                              json={"purpose": "farm_document_processing", "granted": True})
    assert consent.status_code == 200, consent.text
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

        @staticmethod
        def consume_rate_limit(key: str, *, now, window_seconds: int, maximum: int) -> bool:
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
    service = SQLApplicationService(sessionmaker(bind=create_engine(DB_URL), expire_on_commit=False),
                                    authenticate_token=_auth_token)
    client = TestClient(create_app(service), client=(f"198.51.100.{uuid4().int % 200 + 1}", 9020))
    headers = {"Authorization": "Bearer farmer-tok"}
    assert client.get("/api/v1/properties", headers=headers).status_code == 200
    assert client.get("/api/v1/properties", headers=headers).status_code == 200
    limited = client.get("/api/v1/properties", headers=headers)
    assert limited.status_code == 429


def test_privacy_consent_export_delete_round_trip_on_postgis() -> None:
    """Real API lifecycle covers consent, category review, byte export, deletion and tombstone."""
    engine = create_engine(DB_URL, future=True)
    SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)
    actor = f"privacy-{uuid4()}"
    service = SQLApplicationService(SessionLocal, authenticate_token=lambda token: {
        "sub": actor, "roles": ["FARMER"], "property_ids": ["*"]
    } if token == "privacy-token" else None)
    client = TestClient(create_app(service), client=(f"203.0.113.{uuid4().int % 200 + 1}", 9021))
    headers = {"Authorization": "Bearer privacy-token"}
    try:
        consent = client.post("/api/v1/privacy/consent", headers=headers,
                              json={"purpose": "farm_document_processing", "granted": True})
        assert consent.status_code == 200, consent.text
        property_response = client.post("/api/v1/properties", headers=headers, json={
            "name": f"Privacy test {uuid4()}", "country_iso": "IN", "reference_point": [73.0243, 26.2389]
        })
        assert property_response.status_code == 200, property_response.text
        property_id = property_response.json()["id"]
        plot_response = client.post(f"/api/v1/properties/{property_id}/plots", headers=headers, json={
            "name": "Water and soil test", "geometry": {"type": "Polygon", "coordinates": [[[73.024,26.238],[73.025,26.238],[73.025,26.239],[73.024,26.239],[73.024,26.238]]]}
        })
        assert plot_response.status_code == 200, plot_response.text
        upload = client.post("/api/v1/uploads/documents", headers=headers,
            data={"metadata": json.dumps([{"category": "soil_report", "property_id": property_id,
                                           "plot_id": plot_response.json()["id"], "source": "test lab"}])},
            files=[("files", ("analysis.csv", b"pH,EC (dS/m)\n7.2,1.4\n", "text/csv"))])
        assert upload.status_code == 202, upload.text
        doc = upload.json()["documents"][0]
        parsed = client.post(f"/api/v1/documents/{doc['id']}/parse", headers=headers)
        assert parsed.status_code == 200, parsed.text
        candidates = parsed.json()["candidates"]
        assert {item["field"] for item in candidates} == {"ph", "electrical_conductivity"}
        assert all(item["needs_confirmation"] for item in candidates)
        denied_confirmation = client.post(f"/api/v1/documents/{doc['id']}/confirm", headers=headers,
                                          json={"confirmations": []})
        assert denied_confirmation.status_code == 422
        confirmed = client.post(f"/api/v1/documents/{doc['id']}/confirm", headers=headers,
                                json={"confirmations": [{**item, "confirmed": True} for item in candidates]})
        assert confirmed.status_code == 200, confirmed.text
        assert confirmed.json()["observations_created"] == 0
        from farm_twin.db.models import ObservationORM, VariableDefORM
        variable = f"privacy_test_{uuid4().hex}"
        raw_plot_id = plot_response.json()["id"].removeprefix("plot_")
        raw_property_id = property_id.removeprefix("property_")
        with SessionLocal.begin() as session:
            session.add(VariableDefORM(code=variable, canonical_unit="pH"))
            session.flush()
            session.add(ObservationORM(id=uuid4(), plot_id=UUID(raw_plot_id),
                property_id=UUID(raw_property_id), variable=variable, observed_at=datetime.now(timezone.utc),
                value=7.2, unit="pH", source="MEASURED", method="test-only privacy lifecycle fixture"))
        exported = client.get("/api/v1/privacy/export", headers=headers)
        assert exported.status_code == 200, exported.text
        body = exported.json()
        assert len(body["properties"]) == len(body["plots"]) == len(body["documents"]) == 1
        assert body["documents"][0]["content_base64"]
        deleted = client.delete("/api/v1/privacy/data", headers=headers)
        assert deleted.status_code == 200, deleted.text
        after = client.get("/api/v1/privacy/export", headers=headers).json()
        assert after["properties"] == after["plots"] == after["documents"] == []
        assert after["profile"]["tombstone"]["deleted"] is True
        with SessionLocal() as session:
            from farm_twin.db.models import UserDataTombstoneORM
            assert session.get(UserDataTombstoneORM, actor) is not None
            assert session.scalar(text("SELECT count(*) FROM audit_log WHERE actor=:actor AND action='privacy.delete'"), {"actor": actor}) == 1
            observation = session.scalar(text("SELECT id FROM observation WHERE variable=:variable"), {"variable": variable})
            assert observation is not None
            assert session.scalar(text("SELECT count(*) FROM plot WHERE id=:id AND geom IS NULL AND deleted_at IS NOT NULL"), {"id": raw_plot_id}) == 1
            assert session.scalar(text("SELECT count(*) FROM property WHERE id=:id AND ref_point IS NULL AND deleted_at IS NOT NULL"), {"id": raw_property_id}) == 1
    finally:
        engine.dispose()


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
    assert rp.json()["geometry_crs"] == "EPSG:4326"
    assert rp.json()["area_crs_epsg"] == 32643
    assert 90.0 < rp.json()["area_m2"] < 125.0
    updated = api_client.put(
        f"/api/v1/plots/{plot_id}", headers={"Authorization": "Bearer admin-tok"},
        json={"name": "Plot 1 edited", "geometry": {"type": "Polygon", "coordinates": [[[73.0243, 26.2389], [73.0245, 26.2389], [73.0245, 26.2390], [73.0243, 26.2390], [73.0243, 26.2389]]]}},
    )
    assert updated.status_code == 200, updated.text
    assert updated.json()["name"] == "Plot 1 edited"
    assert updated.json()["area_m2"] > rp.json()["area_m2"]
    deleted = api_client.delete(f"/api/v1/plots/{plot_id}", headers={"Authorization": "Bearer admin-tok"})
    assert deleted.status_code == 200, deleted.text
    assert deleted.json()["deleted"] is True and deleted.json()["observations_retained"] is True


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


def test_postgis_audit_rows_are_durable_and_append_only() -> None:
    engine = create_engine(DB_URL, future=True)
    actor, action = f"audit-{uuid4()}", f"immutable-{uuid4()}"
    try:
        with engine.begin() as connection:
            audit_id = connection.execute(text("""
                INSERT INTO audit_log(actor, action, entity, before, after)
                VALUES (:actor, :action, 'test', NULL, CAST(:after AS jsonb)) RETURNING id
            """), {"actor": actor, "action": action, "after": '{"ok":true}'}).scalar_one()
        with pytest.raises(DBAPIError):
            with engine.begin() as connection:
                connection.execute(text("UPDATE audit_log SET action='changed' WHERE id=:id"), {"id": audit_id})
        with engine.connect() as connection:
            assert connection.execute(text("SELECT action FROM audit_log WHERE id=:id"), {"id": audit_id}).scalar_one() == action
    finally:
        engine.dispose()
