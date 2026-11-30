"""Add demo provenance fields and local-only demo identities."""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0003_demo_data_and_accounts"
down_revision = "0002_mlops_consent_persistence"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("property", sa.Column("metadata", postgresql.JSONB(), nullable=False, server_default=sa.text("'{}'::jsonb")))
    op.add_column("plot", sa.Column("metadata", postgresql.JSONB(), nullable=False, server_default=sa.text("'{}'::jsonb")))
    op.create_table(
        "demo_account",
        sa.Column("username", sa.Text(), primary_key=True),
        sa.Column("role", sa.Text(), nullable=False),
        sa.Column("password_hash", sa.Text(), nullable=False),
        sa.Column("property_ids", postgresql.ARRAY(sa.Text()), nullable=False, server_default=sa.text("'{}'::text[]")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.CheckConstraint("role IN ('FARMER','AGRONOMIST_ADVISOR','VIEWER','ADMIN')", name="demo_account_role_check"),
    )


def downgrade() -> None:
    op.drop_table("demo_account")
    op.drop_column("plot", "metadata")
    op.drop_column("property", "metadata")
