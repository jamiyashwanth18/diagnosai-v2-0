"""Widen assessment.tier to hold 'Insufficient history'.

Revision ID: 0008
Revises: 0007
"""

import sqlalchemy as sa
from alembic import op

revision: str = "0709704b89d9"
down_revision: str | None = "0008"
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    with op.batch_alter_table("assessment") as batch:
        batch.alter_column("tier", existing_type=sa.String(16), type_=sa.String(32))


def downgrade() -> None:
    with op.batch_alter_table("assessment") as batch:
        batch.alter_column("tier", existing_type=sa.String(32), type_=sa.String(16))
