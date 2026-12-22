"""Add the workup_suggestion table.

Revision ID: 0009
Revises: 0709704b89d9
"""

import sqlalchemy as sa
from alembic import op

revision: str = "0009"
down_revision: str | None = "0709704b89d9"
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    op.create_table(
        "workup_suggestion",
        sa.Column("id", sa.String(36), primary_key=True, nullable=False),
        sa.Column("assessment_id", sa.String(36), sa.ForeignKey("assessment.id"), nullable=False),
        sa.Column("text", sa.String(255), nullable=False),
        sa.Column("reason", sa.String(500), nullable=True),
        sa.Column("evidence", sa.JSON, nullable=False),
    )
    op.create_index("ix_workup_suggestion_assessment_id", "workup_suggestion", ["assessment_id"])


def downgrade() -> None:
    op.drop_index("ix_workup_suggestion_assessment_id", table_name="workup_suggestion")
    op.drop_table("workup_suggestion")
