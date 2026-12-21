"""FHIR bundle storage: patient, fhir_bundle, fhir_resource, load_run, timeline_item.

Revision ID: 0002
Revises: 0001
"""

import sqlalchemy as sa
from alembic import op

revision: str = "0002"
down_revision: str | None = "0001"
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    op.create_table(
        "patient",
        sa.Column("id", sa.String(36), primary_key=True, nullable=False),
        sa.Column("persona_id", sa.String(32), nullable=False, unique=True),
        sa.Column("birth_date", sa.Date(), nullable=True),
        sa.Column("sex", sa.String(16), nullable=True),
        sa.Column("is_synthetic", sa.Boolean(), nullable=False),
        sa.Column("loaded_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("is_synthetic = true", name="ck_patient_synthetic"),
    )
    op.create_table(
        "fhir_bundle",
        sa.Column("id", sa.String(36), primary_key=True, nullable=False),
        sa.Column("patient_id", sa.String(36), sa.ForeignKey("patient.id"), nullable=False),
        sa.Column("source_file", sa.String(255), nullable=False),
        sa.Column("raw", sa.JSON(), nullable=False),
    )
    op.create_index("ix_fhir_bundle_patient_id", "fhir_bundle", ["patient_id"])
    op.create_table(
        "fhir_resource",
        sa.Column("id", sa.String(36), primary_key=True, nullable=False),
        sa.Column("bundle_id", sa.String(36), sa.ForeignKey("fhir_bundle.id"), nullable=False),
        sa.Column("patient_id", sa.String(36), sa.ForeignKey("patient.id"), nullable=False),
        sa.Column("resource_type", sa.String(64), nullable=False),
        sa.Column("fhir_id", sa.String(128), nullable=False),
        sa.Column("effective_date", sa.Date(), nullable=True),
        sa.Column("evidence_eligible", sa.Boolean(), nullable=False),
        sa.Column("raw", sa.JSON(), nullable=False),
    )
    op.create_index("ix_fhir_resource_bundle_id", "fhir_resource", ["bundle_id"])
    op.create_index("ix_fhir_resource_patient_id", "fhir_resource", ["patient_id"])
    op.create_table(
        "load_run",
        sa.Column("id", sa.String(36), primary_key=True, nullable=False),
        sa.Column("persona_id", sa.String(32), nullable=False),
        sa.Column("status", sa.String(16), nullable=False),
        sa.Column("messages", sa.JSON(), nullable=False),
        sa.Column("ran_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_load_run_persona_id", "load_run", ["persona_id"])
    op.create_table(
        "timeline_item",
        sa.Column("id", sa.String(36), primary_key=True, nullable=False),
        sa.Column("patient_id", sa.String(36), sa.ForeignKey("patient.id"), nullable=False),
        sa.Column("source_tag", sa.String(32), nullable=False),
        sa.Column(
            "fhir_resource_id", sa.String(36), sa.ForeignKey("fhir_resource.id"), nullable=True
        ),
        sa.Column("item_date", sa.Date(), nullable=False),
        sa.Column("description", sa.String(500), nullable=False),
        sa.Column("provider", sa.String(255), nullable=True),
    )
    op.create_index("ix_timeline_item_patient_id", "timeline_item", ["patient_id"])


def downgrade() -> None:
    op.drop_table("timeline_item")
    op.drop_table("load_run")
    op.drop_table("fhir_resource")
    op.drop_table("fhir_bundle")
    op.drop_table("patient")
