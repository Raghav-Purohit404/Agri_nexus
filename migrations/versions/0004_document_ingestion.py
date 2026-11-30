"""Persist categorized farm and plot documents for later review and parsing."""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0004_document_ingestion"
down_revision = "0003_demo_data_and_accounts"
branch_labels = None
depends_on = None

CATEGORIES = (
    "soil_report", "weather_climate", "crop_cultivation", "irrigation_water",
    "groundwater_quality", "farm_gis", "satellite_remote_sensing", "solar_energy",
    "machinery_infrastructure", "market_economics", "sensor_iot", "other",
)


def upgrade() -> None:
    allowed = ", ".join(f"'{value}'" for value in CATEGORIES)
    op.create_table(
        "document_upload",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("owner_id", sa.Text(), nullable=False),
        sa.Column("property_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("property.id", ondelete="CASCADE"), nullable=False),
        sa.Column("plot_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("plot.id", ondelete="CASCADE")),
        sa.Column("category", sa.Text(), nullable=False),
        sa.Column("filename", sa.Text(), nullable=False),
        sa.Column("content_type", sa.Text(), nullable=False),
        sa.Column("content_sha256", sa.CHAR(64), nullable=False),
        sa.Column("content_bytes", sa.LargeBinary(), nullable=False),
        sa.Column("byte_size", sa.BigInteger(), nullable=False),
        sa.Column("source", sa.Text()),
        sa.Column("observation_start", sa.Date()),
        sa.Column("observation_end", sa.Date()),
        sa.Column("provenance", sa.Text(), nullable=False, server_default="IMPORTED"),
        sa.Column("processing_status", sa.Text(), nullable=False, server_default="PENDING_PARSER"),
        sa.Column("validation_status", sa.Text(), nullable=False, server_default="PENDING_REVIEW"),
        sa.Column("metadata", postgresql.JSONB(), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.CheckConstraint(f"category IN ({allowed})", name="document_upload_category_check"),
        sa.CheckConstraint("byte_size > 0 AND byte_size <= 26214400", name="document_upload_size_check"),
        sa.CheckConstraint("observation_start IS NULL OR observation_end IS NULL OR observation_start <= observation_end", name="document_upload_period_check"),
    )
    op.create_index("document_property_created_idx", "document_upload", ["property_id", "created_at"])
    op.create_index("document_owner_hash_idx", "document_upload", ["owner_id", "content_sha256"])


def downgrade() -> None:
    op.drop_index("document_owner_hash_idx", table_name="document_upload")
    op.drop_index("document_property_created_idx", table_name="document_upload")
    op.drop_table("document_upload")
