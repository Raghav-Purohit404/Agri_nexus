"""Isolated real PostGIS schemas for integration tests."""
from uuid import uuid4

from alembic import command
from alembic.config import Config
import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

from farm_twin.core.config import Settings


@pytest.fixture
def research_engine():
    url = make_url(Settings().db.url)
    schema = "research_test_" + uuid4().hex
    admin = create_engine(url)
    with admin.begin() as connection:
        connection.execute(text(f'CREATE SCHEMA "{schema}"'))
        connection.execute(text(f'CREATE TABLE "{schema}".alembic_version (version_num VARCHAR(32) PRIMARY KEY)'))
    isolated = url.set(query={**url.query, "options": f"-csearch_path={schema},public"})
    config = Config("alembic.ini")
    config.attributes["database_url"] = isolated.render_as_string(hide_password=False)
    engine = create_engine(isolated)
    try:
        command.upgrade(config, "head")
        yield engine
    finally:
        engine.dispose()
        with admin.begin() as connection:
            connection.execute(text(f'DROP SCHEMA "{schema}" CASCADE'))
        admin.dispose()

