"""Synthetic claims: claim_line, load_run source columns, timeline_item claim link.

Revision ID: 0003
Revises: 0002
"""

import sqlalchemy as sa
from alembic import op

revision: str = "0003"
down_revision: str | None = "0002"
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    op.add_column(
        "load_run",
        sa.Column("source_kind", sa.String(16), nullable=False, server_default="fhir"),
    )
    op.add_column(
        "load_run", sa.Column("skipped_rows", sa.JSON(), nullable=False, server_default="[]")
    )
    op.create_table(
        "claim_line",
        sa.Column("id", sa.String(36), primary_key=True, nullable=False),
        sa.Column("patient_id", sa.String(36), sa.ForeignKey("patient.id"), nullable=False),
        sa.Column("load_run_id", sa.String(36), sa.ForeignKey("load_run.id"), nullable=False),
        sa.Column("row_number", sa.Integer(), nullable=False),
        sa.Column("source_file", sa.String(255), nullable=False),
        sa.Column("service_date", sa.Date(), nullable=False),
        sa.Column("provider", sa.String(255), nullable=True),
        sa.Column("diagnosis_code", sa.String(32), nullable=True),
        sa.Column("claim_type", sa.String(32), nullable=True),
    )
    op.create_index("ix_claim_line_patient_id", "claim_line", ["patient_id"])
    with op.batch_alter_table("timeline_item") as batch:
        batch.add_column(sa.Column("claim_line_id", sa.String(36), nullable=True))
        batch.create_foreign_key(
            "fk_timeline_item_claim_line", "claim_line", ["claim_line_id"], ["id"]
        )


def downgrade() -> None:
    with op.batch_alter_table("timeline_item") as batch:
        batch.drop_constraint("fk_timeline_item_claim_line", type_="foreignkey")
        batch.drop_column("claim_line_id")
    op.drop_table("claim_line")
    op.drop_column("load_run", "skipped_rows")
    op.drop_column("load_run", "source_kind")
