"""cost planning columns and optional meeting schedule

Revision ID: 003_cost_planning
Revises: 002_workflow_state_idx
Create Date: 2026-04-13

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "003_cost_planning"
down_revision: Union[str, None] = "002_workflow_state_idx"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column(
        "club_applications",
        "meeting_schedule_text",
        existing_type=sa.Text(),
        nullable=True,
    )
    op.add_column("club_applications", sa.Column("class_day_of_week", sa.String(length=32), nullable=True))
    op.add_column("club_applications", sa.Column("class_time_text", sa.Text(), nullable=True))
    op.add_column("club_applications", sa.Column("session_count", sa.Integer(), nullable=True))
    op.add_column("club_applications", sa.Column("course_outline", sa.Text(), nullable=True))
    op.add_column("club_applications", sa.Column("required_materials", sa.Text(), nullable=True))
    op.add_column("club_applications", sa.Column("teacher_cost_total", sa.Integer(), nullable=True))
    op.add_column("club_applications", sa.Column("total_cost", sa.Integer(), nullable=True))
    op.add_column("club_applications", sa.Column("minimum_required_students", sa.Integer(), nullable=True))
    op.add_column("club_applications", sa.Column("calculated_fee_amount", sa.Integer(), nullable=True))
    op.create_check_constraint(
        "ck_session_count_positive",
        "club_applications",
        "session_count IS NULL OR session_count >= 1",
    )


def downgrade() -> None:
    op.drop_constraint("ck_session_count_positive", "club_applications", type_="check")
    op.drop_column("club_applications", "calculated_fee_amount")
    op.drop_column("club_applications", "minimum_required_students")
    op.drop_column("club_applications", "total_cost")
    op.drop_column("club_applications", "teacher_cost_total")
    op.drop_column("club_applications", "required_materials")
    op.drop_column("club_applications", "course_outline")
    op.drop_column("club_applications", "session_count")
    op.drop_column("club_applications", "class_time_text")
    op.drop_column("club_applications", "class_day_of_week")
    op.alter_column(
        "club_applications",
        "meeting_schedule_text",
        existing_type=sa.Text(),
        nullable=False,
    )
