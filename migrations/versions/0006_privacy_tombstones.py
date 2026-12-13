"""Allow spatial identity scrubbing while append-only observations survive erasure."""

from alembic import op
import sqlalchemy as sa

revision = "0006_privacy_tombstones"
down_revision = "0005_shared_rate_limit"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("property", sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("plot", sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True))
    op.alter_column("property", "ref_point", nullable=True)
    op.alter_column("plot", "geom", nullable=True)
    op.alter_column("plot", "area_m2", nullable=True)


def downgrade() -> None:
    op.execute("DELETE FROM plot WHERE deleted_at IS NOT NULL")
    op.execute("DELETE FROM property WHERE deleted_at IS NOT NULL")
    op.alter_column("plot", "area_m2", nullable=False)
    op.alter_column("plot", "geom", nullable=False)
    op.alter_column("property", "ref_point", nullable=False)
    op.drop_column("plot", "deleted_at")
    op.drop_column("property", "deleted_at")
