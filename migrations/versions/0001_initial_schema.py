"""Initial PostGIS schema from the preserved project schema specification."""

from __future__ import annotations

from pathlib import Path
from alembic import op

revision = "0001_initial_schema"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    sql_path = Path(__file__).resolve().parents[2] / "farm_twin" / "db" / "schema.sql"
    sql = sql_path.read_text(encoding="utf-8")
    # The schema is a static, reviewed migration input. op.execute supports both
    # online execution and offline SQL script generation.
    op.execute(sql)


def downgrade() -> None:
    tables = [
        "sat_scene",
        "weather_daily",
        "price_observation",
        "audit_log",
        "tool_call",
        "agent_run",
        "calibration_run",
        "event_outbox",
        "outcome",
        "approval",
        "recommendation",
        "intervention",
        "state_delta",
        "prediction",
        "sim_run",
        "parameter_set",
        "estimate",
        "observation",
        "async_job",
        "api_idempotency",
        "scenario",
        "dataset",
        "variable_def",
        "plot",
        "property",
    ]
    for table in tables:
        op.execute(f"DROP TABLE IF EXISTS {table} CASCADE")
    op.execute("DROP VIEW IF EXISTS v_prediction_vs_outcome CASCADE")
    op.execute("DROP VIEW IF EXISTS v_latest_soil_by_plot CASCADE")
    op.execute("DROP FUNCTION IF EXISTS enforce_observation_append_only() CASCADE")
