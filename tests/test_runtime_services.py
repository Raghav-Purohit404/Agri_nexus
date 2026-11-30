"""Runtime authentication and API persistence are integration-tested with real PostGIS."""
from dotenv import dotenv_values
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text

from farm_twin.api.routers import create_app
from farm_twin.core.config import Settings
from farm_twin.runtime_services import create_service


@pytest.mark.skipif(not Settings().db.url, reason="database config is required")
def test_runtime_service_authenticates_seed_user_and_reads_postgis_property() -> None:
    engine = create_engine(Settings().db.url, connect_args={"connect_timeout": 1})
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT PostGIS_Version()"))
    except Exception:
        pytest.skip("requires live PostGIS")
    finally:
        engine.dispose()

    password = dotenv_values(".env.local-credentials")["FARM_TWIN_DEMO_FARMER_PASSWORD"]
    with TestClient(create_app(create_service())) as client:
        login = client.post("/api/v1/auth/demo-login", json={"username": "farmer", "password": password})
        assert login.status_code == 200
        token = login.json()["access_token"]
        properties = client.get("/api/v1/properties", headers={"Authorization": f"Bearer {token}"})
        assert properties.status_code == 200
        assert any("DEMO DATA" in item["name"] for item in properties.json())
