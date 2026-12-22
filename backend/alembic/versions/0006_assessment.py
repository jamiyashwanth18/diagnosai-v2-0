"""Assessment and criterion_result tables.

Revision ID: 0007
Revises: 0006
"""

import sqlalchemy as sa
from alembic import op

revision: str = "0007"
down_revision: str | None = "0006"
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    op.create_table(
        "assessment",
        sa.Column("id", sa.String(36), primary_key=True, nullable=False),
        sa.Column("patient_id", sa.String(36), sa.ForeignKey("patient.id"), nullable=False),
        sa.Column("pack", sa.String(32), nullable=False),
        sa.Column("tier", sa.String(16), nullable=False),
        sa.Column("spartan_points", sa.Integer(), nullable=True),
        sa.Column("spartan_threshold", sa.Integer(), nullable=True),
    )
    op.create_index("ix_assessment_patient_id", "assessment", ["patient_id"])
    op.create_table(
        "criterion_result",
        sa.Column("id", sa.String(36), primary_key=True, nullable=False),
        sa.Column("assessment_id", sa.String(36), sa.ForeignKey("assessment.id"), nullable=False),
        sa.Column("criterion_key", sa.String(64), nullable=False),
        sa.Column("label", sa.String(255), nullable=False),
        sa.Column("met", sa.Boolean(), nullable=False),
        sa.Column("points", sa.Integer(), nullable=True),
        sa.Column("cited", sa.JSON(), nullable=False),
    )
    op.create_index("ix_criterion_result_assessment_id", "criterion_result", ["assessment_id"])


def downgrade() -> None:
    op.drop_table("criterion_result")
    op.drop_table("assessment")
