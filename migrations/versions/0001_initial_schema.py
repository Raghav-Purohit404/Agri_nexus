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
    op.execute("DROP SCHEMA public CASCADE")
    op.execute("CREATE SCHEMA public")
