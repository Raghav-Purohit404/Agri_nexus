"""Persist the study identity for resumable research executions."""
from alembic import op
import sqlalchemy as sa

revision = "0009_research_studies"
down_revision = "0008_research_owner"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("research_execution", sa.Column(
        "study", sa.String(32), nullable=False, server_default="synthetic_heat"
    ))
    op.add_column("research_execution", sa.Column("mode", sa.String(16), nullable=False, server_default="smoke"))


def downgrade() -> None:
    count = op.get_bind().execute(sa.text(
        "SELECT count(*) FROM research_execution WHERE study <> 'synthetic_heat'"
    )).scalar_one()
    if count:
        raise RuntimeError("Cannot remove study identity while study executions exist")
    op.drop_column("research_execution", "mode")
    op.drop_column("research_execution", "study")
