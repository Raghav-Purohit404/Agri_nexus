from datetime import datetime, timezone
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, delete
from sqlalchemy.orm import sessionmaker

from farm_twin.api.routers import create_app
from farm_twin.api.service import SQLApplicationService
from farm_twin.core.config import Settings
from farm_twin.db.models import RateLimitBucketORM


class UploadService:
    def __init__(self, scanner=None):
        self.scanner = scanner

    def authenticate(self, token):
        return {"sub": "upload-test", "roles": ["FARMER"]} if token else None

    def authorize(self, principal, operation, resource):
        return True

    def consume_rate_limit(self, key, *, now, window_seconds, maximum):
        return True

    def ingest_soil_report(self, filename, data, content_type):
        return {"accepted": True}

    def scan_upload(self, data, filename, content_type):
        return self.scanner(data, filename, content_type) if self.scanner else False


def test_postgres_rate_limiter_is_shared_between_service_instances():
    engine = create_engine(Settings().db.url)
    sessions = sessionmaker(bind=engine, expire_on_commit=False)
    key = f"security-multiworker-{uuid4()}"
    first, second = SQLApplicationService(sessions), SQLApplicationService(sessions)
    now = datetime(2026, 12, 13, 12, 0, tzinfo=timezone.utc)
    try:
        assert first.consume_rate_limit(key, now=now, window_seconds=60, maximum=1)
        assert not second.consume_rate_limit(key, now=now, window_seconds=60, maximum=1)
    finally:
        with sessions.begin() as session:
            session.execute(delete(RateLimitBucketORM).where(RateLimitBucketORM.bucket_key == key))
        engine.dispose()


def test_upload_scan_hook_fails_closed_when_unavailable_or_rejects_file():
    class NoScanner:
        def authenticate(self, token): return {"sub": "upload-test", "roles": ["FARMER"]}
        def authorize(self, principal, operation, resource): return True
        def consume_rate_limit(self, key, *, now, window_seconds, maximum): return True
        def ingest_soil_report(self, filename, data, content_type): return {"accepted": True}

    data = {"file": ("soil.csv", b"ph\n7\n", "text/csv")}
    headers = {"Authorization": "Bearer token"}
    unavailable = TestClient(create_app(NoScanner())).post("/api/v1/uploads/soil-report", headers=headers, files=data)
    assert unavailable.status_code == 503
    assert "scanning is not configured" in unavailable.json()["detail"]
    rejected = TestClient(create_app(UploadService())).post("/api/v1/uploads/soil-report", headers=headers, files=data)
    assert rejected.status_code == 422
    accepted = TestClient(create_app(UploadService(lambda *_: True))).post("/api/v1/uploads/soil-report", headers=headers, files=data)
    assert accepted.status_code == 202


def test_rbac_role_operation_matrix_uses_least_privilege():
    service = SQLApplicationService(lambda: None)
    cases = [
        ({"roles": ["VIEWER"]}, "properties_list", True),
        ({"roles": ["VIEWER"]}, "properties_create", False),
        ({"roles": ["ADVISER"]}, "plots_create", False),
        ({"roles": ["AGRONOMIST_ADVISOR"]}, "plots_create", True),
        ({"roles": ["FARMER"]}, "recommendation_approve", True),
        ({"roles": ["VIEWER"]}, "recommendation_approve", False),
        ({"roles": ["FARMER"]}, "calibration_promote", False),
        ({"roles": ["ADMIN"]}, "calibration_promote", True),
        ({"roles": []}, "properties_list", False),
    ]
    for principal, operation, expected in cases:
        assert service.authorize(principal, operation, {}) is expected, (principal, operation)
