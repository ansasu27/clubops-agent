"""add workflow_state index for review queues

Revision ID: 002_workflow_state_idx
Revises: 001_initial
Create Date: 2026-04-13

"""

from typing import Sequence, Union

from alembic import op

revision: str = "002_workflow_state_idx"
down_revision: Union[str, None] = "001_initial"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_index(
        "ix_club_applications_workflow_state",
        "club_applications",
        ["workflow_state"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_club_applications_workflow_state", table_name="club_applications")
