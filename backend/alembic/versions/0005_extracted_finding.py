"""Extracted findings linked to their source fhir_resource.

Revision ID: 0005
Revises: 0002
"""

import sqlalchemy as sa
from alembic import op

revision: str = "0005"
down_revision: str | None = "0003"
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    op.create_table(
        "extracted_finding",
        sa.Column("id", sa.String(36), primary_key=True, nullable=False),
        sa.Column(
            "fhir_resource_id", sa.String(36), sa.ForeignKey("fhir_resource.id"), nullable=False
        ),
        sa.Column("patient_id", sa.String(36), sa.ForeignKey("patient.id"), nullable=False),
        sa.Column("code", sa.String(64), nullable=False),
        sa.Column("label", sa.String(128), nullable=False),
        sa.Column("negated", sa.Boolean(), nullable=False),
        sa.Column("laterality", sa.String(32), nullable=True),
        sa.Column("snippet", sa.String(500), nullable=False),
        sa.Column("method", sa.String(16), nullable=False),
    )
    op.create_index(
        "ix_extracted_finding_fhir_resource_id", "extracted_finding", ["fhir_resource_id"]
    )
    op.create_index("ix_extracted_finding_patient_id", "extracted_finding", ["patient_id"])


def downgrade() -> None:
    op.drop_table("extracted_finding")
