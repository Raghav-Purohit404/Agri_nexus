"""Associate research datasets with their application owner."""
from alembic import op
import sqlalchemy as sa

revision = "0008_research_owner"
down_revision = "0007_research_evidence"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("research_dataset", sa.Column("owner_id", sa.Text(), nullable=True))


def downgrade() -> None:
    op.drop_column("research_dataset", "owner_id")
