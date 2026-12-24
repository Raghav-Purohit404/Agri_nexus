from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text

from farm_twin.api.routers import create_app
from farm_twin.core.config import Settings


def test_root_health_and_ready_report_real_postgis_state() -> None:
    engine = create_engine(Settings().db.url)
    with engine.connect() as connection:
        assert connection.execute(text("SELECT PostGIS_Version()")).scalar()
        assert connection.execute(text("SELECT version_num FROM alembic_version")).scalar()
    engine.dispose()

    client = TestClient(create_app(service=object()))
    health = client.get("/health")
    ready = client.get("/ready")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"
    assert ready.status_code == 200
    body = ready.json()
    assert body["database"] == "ok"
    from alembic.config import Config
    from alembic.script import ScriptDirectory
    assert body["migration"] == ScriptDirectory.from_config(Config("alembic.ini")).get_current_head()
    assert body["providers"]["AGMARKNET"] == "not_configured"
    assert body["providers"]["IMD"] == "not_configured"
    assert body["engine"]["id"] == "aquacrop_ospy"
    assert body["engine"]["must_show"] == "AquaCrop-OSPy reference fixture matched; not field-validated"
    assert body["model_status"]
