"""Alternative name and counter-evidence on the assessment.

Revision ID: 0008
Revises: 0007
"""

import sqlalchemy as sa
from alembic import op

revision: str = "0008"
down_revision: str | None = "0007"
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    op.add_column("assessment", sa.Column("alternative", sa.String(255), nullable=True))
    op.add_column("assessment", sa.Column("counter_evidence", sa.JSON(), nullable=True))


def downgrade() -> None:
    op.drop_column("assessment", "counter_evidence")
    op.drop_column("assessment", "alternative")
