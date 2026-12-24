from __future__ import annotations

from logging.config import fileConfig
import os

from alembic import context
from sqlalchemy import engine_from_config, pool

from farm_twin.db.models import Base
import farm_twin.db.research_models  # register research tables
from farm_twin.core.config import Settings

config = context.config


def configured_database_url() -> str:
    """Resolve the URL for each invocation, including isolated migration tests."""
    database_url = config.attributes.get("database_url") or os.environ.get("FARM_TWIN_DB__URL") or Settings().db.url
    config.set_main_option("sqlalchemy.url", database_url.replace("%", "%%"))
    return database_url


if config.config_file_name:
    fileConfig(config.config_file_name)
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    database_url = configured_database_url()
    context.configure(
        url=database_url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    configured_database_url()
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}), prefix="sqlalchemy.", poolclass=pool.NullPool
    )
    with connectable.connect() as connection:
        from sqlalchemy import text
        schema = connection.execute(text("select current_schema()")).scalar_one()
        connection.commit()
        context.configure(connection=connection, target_metadata=target_metadata, compare_type=True,
                          version_table_schema=schema)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
