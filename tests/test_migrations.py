"""tests/test_migrations.py

Alembic migration tests and ORM-schema divergence checks.
Verifies clean upgrade -> downgrade -> upgrade cycles against PostGIS.
In environments without a live PostGIS container, tests skip with clear
unblock instructions (Rule R3).
"""

from __future__ import annotations

from pathlib import Path
import socket
from typing import Any
from urllib.parse import urlparse
from uuid import uuid4

from alembic import command
from alembic.config import Config
import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from farm_twin.core.config import Settings

ALEMBIC_INI = Path(__file__).parent.parent / "alembic.ini"
def get_db_url() -> str:
    return Settings().db.url


def is_postgis_available() -> bool:
    """Fast socket-level check followed by PostGIS version query."""
    url = get_db_url()
    try:
        parsed = urlparse(url)
        host = parsed.hostname or "localhost"
        port = parsed.port or 5432
        with socket.create_connection((host, port), timeout=0.5):
            pass
    except Exception:
        return False

    try:
        engine = create_engine(url, connect_args={"connect_timeout": 1})
        with engine.connect() as conn:
            result = conn.execute(text("SELECT PostGIS_Version();")).scalar()
            return result is not None
    except Exception:
        return False


def test_alembic_offline_sql_generation(capsys: pytest.CaptureFixture[str]) -> None:
    """Verifies that Alembic can generate offline SQL migration script from base to head."""
    cfg = Config(str(ALEMBIC_INI))
    # Generate offline SQL without requiring live DB connection
    command.upgrade(cfg, "head", sql=True)
    captured = capsys.readouterr()
    assert "CREATE TABLE property" in captured.out
    assert "CREATE TABLE plot" in captured.out
    assert "CREATE EXTENSION IF NOT EXISTS postgis;" in captured.out


def test_alembic_upgrade_downgrade_postgis(monkeypatch: pytest.MonkeyPatch) -> None:
    """Tests full upgrade -> downgrade -> upgrade migration cycle against real PostGIS."""
    if not is_postgis_available():
        pytest.skip(
            "PostGIS database not reachable at FARM_TWIN_DB__URL. "
            "To unblock: run 'docker compose up -d postgis' and set FARM_TWIN_DB__URL."
        )

    base_url = get_db_url()
    schema = f"farm_migration_{uuid4().hex}"
    admin_engine = create_engine(base_url)
    try:
        with admin_engine.begin() as connection:
            connection.execute(text(f'CREATE SCHEMA "{schema}"'))
            connection.execute(text(
                f'CREATE TABLE "{schema}".alembic_version (version_num VARCHAR(32) NOT NULL)'
            ))
        isolated_url = make_url(base_url).set(
            query={**make_url(base_url).query, "options": f"-csearch_path={schema},public"}
        )
        monkeypatch.setenv("FARM_TWIN_DB__URL", isolated_url.render_as_string(hide_password=False))
        cfg = Config(str(ALEMBIC_INI))
        cfg.attributes["database_url"] = isolated_url.render_as_string(hide_password=False)

        # Run the full cycle in an isolated schema on real PostGIS. This protects
        # application data and append-only observations from destructive rollback.
        command.upgrade(cfg, "head")
        command.downgrade(cfg, "base")
        command.upgrade(cfg, "head")
    finally:
        with admin_engine.begin() as connection:
            connection.execute(text(f'DROP SCHEMA IF EXISTS "{schema}" CASCADE'))
        admin_engine.dispose()


def test_orm_schema_divergence(research_engine) -> None:
    """Checks for schema divergence between SQLAlchemy ORM models and live PostGIS DB."""
    if not is_postgis_available():
        pytest.skip(
            "PostGIS database not reachable at FARM_TWIN_DB__URL. "
            "To unblock: run 'docker compose up -d postgis' and set FARM_TWIN_DB__URL."
        )

    from alembic.autogenerate import compare_metadata
    from alembic.migration import MigrationContext
    from farm_twin.db.models import Base

    def include_object(obj: Any, name: str | None, type_: str, reflected: bool, compare_to: Any) -> bool:
        if type_ == "table":
            return name in Base.metadata.tables
        return True

    engine = research_engine
    with engine.connect() as connection:
        mc = MigrationContext.configure(connection, opts={"include_object": include_object})
        diff = compare_metadata(mc, Base.metadata)
        # diff should be empty if models match the applied migrations
        assert diff == [], f"Detected schema divergence between ORM and DB: {diff}"
