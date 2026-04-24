"""nullable fee_amount and target_size for cost-plan-driven defaults

Revision ID: 004_nullable_fee_target
Revises: 003_cost_planning
Create Date: 2026-04-13

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "004_nullable_fee_target"
down_revision: Union[str, None] = "003_cost_planning"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_constraint("ck_fee_positive_int", "club_applications", type_="check")
    op.drop_constraint("ck_target_positive", "club_applications", type_="check")
    op.alter_column("club_applications", "fee_amount", existing_type=sa.Integer(), nullable=True)
    op.alter_column(
        "club_applications",
        "target_size",
        existing_type=sa.Integer(),
        nullable=True,
        server_default=None,
    )
    op.create_check_constraint(
        "ck_fee_positive_when_set",
        "club_applications",
        "fee_amount IS NULL OR fee_amount > 0",
    )
    op.create_check_constraint(
        "ck_target_positive_when_set",
        "club_applications",
        "target_size IS NULL OR target_size > 0",
    )


def downgrade() -> None:
    op.drop_constraint("ck_target_positive_when_set", "club_applications", type_="check")
    op.drop_constraint("ck_fee_positive_when_set", "club_applications", type_="check")
    op.execute(
        sa.text(
            "UPDATE club_applications SET fee_amount = 1 WHERE fee_amount IS NULL"
        )
    )
    op.execute(
        sa.text(
            "UPDATE club_applications SET target_size = 20 WHERE target_size IS NULL"
        )
    )
    op.alter_column(
        "club_applications",
        "target_size",
        existing_type=sa.Integer(),
        nullable=False,
        server_default="20",
    )
    op.alter_column("club_applications", "fee_amount", existing_type=sa.Integer(), nullable=False)
    op.create_check_constraint("ck_target_positive", "club_applications", "target_size > 0")
    op.create_check_constraint("ck_fee_positive_int", "club_applications", "fee_amount > 0")
