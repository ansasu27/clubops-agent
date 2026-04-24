"""initial schema

Revision ID: 001_initial
Revises:
Create Date: 2026-04-13

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB, UUID

revision: str = "001_initial"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "seasons",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("label", sa.Text(), nullable=False),
        sa.Column("starts_on", sa.Date(), nullable=True),
        sa.Column("ends_on", sa.Date(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )
    op.create_table(
        "club_applications",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("season_id", UUID(as_uuid=True), sa.ForeignKey("seasons.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("proposed_club_name", sa.Text(), nullable=False),
        sa.Column("proposed_club_name_normalized", sa.Text(), nullable=False),
        sa.Column("teacher_name", sa.Text(), nullable=False),
        sa.Column("teacher_email", sa.Text(), nullable=False),
        sa.Column("meeting_schedule_text", sa.Text(), nullable=False),
        sa.Column("room_or_location_text", sa.Text(), nullable=False),
        sa.Column("start_date", sa.Date(), nullable=False),
        sa.Column("end_date", sa.Date(), nullable=False),
        sa.Column("fee_amount", sa.Integer(), nullable=False),
        sa.Column("target_size", sa.Integer(), server_default="20", nullable=False),
        sa.Column("enrollment_count", sa.Integer(), server_default="0", nullable=False),
        sa.Column("workflow_state", sa.String(length=64), nullable=False),
        sa.Column("committee_decision", sa.String(length=16), nullable=True),
        sa.Column("committee_notes", sa.Text(), server_default="", nullable=False),
        sa.Column("committee_confirmed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("enrollment_decision_resolved", sa.String(length=16), nullable=True),
        sa.Column("enrollment_resolution_notes", sa.Text(), server_default="", nullable=False),
        sa.Column("enrollment_resolution_confirmed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("announcement_published_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("announcement_published_by", sa.Text(), nullable=True),
        sa.Column("latest_intake_is_complete", sa.Boolean(), nullable=True),
        sa.Column("latest_enrollment_recommendation", sa.String(length=16), nullable=True),
        sa.Column("latest_review_summary_version", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.CheckConstraint("target_size > 0", name="ck_target_positive"),
        sa.CheckConstraint("enrollment_count >= 0", name="ck_enrollment_nonnegative"),
        sa.CheckConstraint("fee_amount > 0", name="ck_fee_positive_int"),
        sa.UniqueConstraint("season_id", "proposed_club_name_normalized", name="uq_season_club_norm"),
    )
    op.create_table(
        "application_documents",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("application_id", UUID(as_uuid=True), nullable=False),
        sa.Column("doc_type", sa.String(length=64), nullable=False),
        sa.Column("original_filename", sa.Text(), nullable=False),
        sa.Column("storage_path", sa.Text(), nullable=False),
        sa.Column("mime_type", sa.Text(), nullable=False),
        sa.Column("size_bytes", sa.Integer(), nullable=False),
        sa.Column("uploaded_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.CheckConstraint("size_bytes > 0", name="ck_doc_size_positive"),
        sa.ForeignKeyConstraint(["application_id"], ["club_applications.id"], ondelete="CASCADE"),
        sa.UniqueConstraint("application_id", "doc_type", name="uq_application_doc_type"),
    )
    op.create_table(
        "intake_runs",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("application_id", UUID(as_uuid=True), nullable=False),
        sa.Column("input_json", JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("output_json", JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["application_id"], ["club_applications.id"], ondelete="CASCADE"),
    )
    op.create_table(
        "review_summaries",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("application_id", UUID(as_uuid=True), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("structured_json", JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("markdown", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["application_id"], ["club_applications.id"], ondelete="CASCADE"),
        sa.UniqueConstraint("application_id", "version", name="uq_review_app_version"),
    )
    op.create_table(
        "enrollment_decisions",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("application_id", UUID(as_uuid=True), nullable=False),
        sa.Column("input_json", JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("output_json", JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["application_id"], ["club_applications.id"], ondelete="CASCADE"),
    )
    op.create_table(
        "generated_documents",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("application_id", UUID(as_uuid=True), nullable=False),
        sa.Column("doc_type", sa.String(length=64), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("body_markdown", sa.Text(), nullable=False),
        sa.Column("body_markdown_polished", sa.Text(), nullable=True),
        sa.Column("renderer_version", sa.Text(), nullable=False),
        sa.Column("llm_polish", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["application_id"], ["club_applications.id"], ondelete="CASCADE"),
        sa.UniqueConstraint("application_id", "doc_type", "version", name="uq_gen_doc_version"),
    )
    op.create_table(
        "workflow_events",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("application_id", UUID(as_uuid=True), nullable=False),
        sa.Column("from_state", sa.String(length=64), nullable=True),
        sa.Column("to_state", sa.String(length=64), nullable=False),
        sa.Column("event_type", sa.String(length=64), nullable=False),
        sa.Column("actor", sa.Text(), server_default="admin", nullable=False),
        sa.Column("payload_json", JSONB(astext_type=sa.Text()), server_default=sa.text("'{}'::jsonb"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["application_id"], ["club_applications.id"], ondelete="CASCADE"),
    )


def downgrade() -> None:
    op.drop_table("workflow_events")
    op.drop_table("generated_documents")
    op.drop_table("enrollment_decisions")
    op.drop_table("review_summaries")
    op.drop_table("intake_runs")
    op.drop_table("application_documents")
    op.drop_table("club_applications")
    op.drop_table("seasons")
