import uuid
from datetime import date, datetime

from sqlalchemy import Boolean, CheckConstraint, Date, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func

from app.core.enums import WorkflowState
from app.db.base import Base


class ClubApplication(Base):
    """
    One row = one club proposal for one season (proposal → approved offering by state).

    **DECISION_CONFIRMED vs enrollment outcome:** `workflow_state == DECISION_CONFIRMED` means the
    enrollment outcome was **human-confirmed** at the workflow level. The **actual** confirmed
    outcome (open vs cancel) must always be read from `enrollment_decision_resolved` — do not
    infer it from `workflow_state` alone.

    Denormalized columns (latest_intake_*, latest_enrollment_*, latest_review_*) mirror the
    latest effective values for dashboards and list queries. Append-only tables
    (intake_runs, enrollment_decisions, review_summaries, workflow_events, generated_documents)
    are the source of truth for history and auditing.
    """

    __tablename__ = "club_applications"
    __table_args__ = (
        UniqueConstraint("season_id", "proposed_club_name_normalized", name="uq_season_club_norm"),
        CheckConstraint("target_size IS NULL OR target_size > 0", name="ck_target_positive_when_set"),
        CheckConstraint("enrollment_count >= 0", name="ck_enrollment_nonnegative"),
        CheckConstraint("fee_amount IS NULL OR fee_amount > 0", name="ck_fee_positive_when_set"),
        CheckConstraint("session_count IS NULL OR session_count >= 1", name="ck_session_count_positive"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    season_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("seasons.id", ondelete="RESTRICT"), nullable=False
    )

    proposed_club_name: Mapped[str] = mapped_column(Text, nullable=False)
    proposed_club_name_normalized: Mapped[str] = mapped_column(Text, nullable=False)

    teacher_name: Mapped[str] = mapped_column(Text, nullable=False)
    teacher_email: Mapped[str] = mapped_column(Text, nullable=False)

    meeting_schedule_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    class_day_of_week: Mapped[str | None] = mapped_column(String(32), nullable=True)
    class_time_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    room_or_location_text: Mapped[str] = mapped_column(Text, nullable=False)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    fee_amount: Mapped[int | None] = mapped_column(Integer, nullable=True)
    target_size: Mapped[int | None] = mapped_column(Integer, nullable=True)
    session_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    course_outline: Mapped[str | None] = mapped_column(Text, nullable=True)
    required_materials: Mapped[str | None] = mapped_column(Text, nullable=True)
    teacher_cost_total: Mapped[int | None] = mapped_column(Integer, nullable=True)
    total_cost: Mapped[int | None] = mapped_column(Integer, nullable=True)
    minimum_required_students: Mapped[int | None] = mapped_column(Integer, nullable=True)
    calculated_fee_amount: Mapped[int | None] = mapped_column(Integer, nullable=True)
    enrollment_count: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")

    workflow_state: Mapped[str] = mapped_column(String(64), nullable=False, default=WorkflowState.DRAFT)

    committee_decision: Mapped[str | None] = mapped_column(String(16), nullable=True)
    committee_notes: Mapped[str] = mapped_column(Text, nullable=False, default="")
    committee_confirmed_at: Mapped[datetime | None] = mapped_column(nullable=True)

    enrollment_decision_resolved: Mapped[str | None] = mapped_column(String(16), nullable=True)
    enrollment_resolution_notes: Mapped[str] = mapped_column(Text, nullable=False, default="")
    enrollment_resolution_confirmed_at: Mapped[datetime | None] = mapped_column(nullable=True)

    announcement_published_at: Mapped[datetime | None] = mapped_column(nullable=True)
    announcement_published_by: Mapped[str | None] = mapped_column(Text, nullable=True)

    latest_intake_is_complete: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    latest_enrollment_recommendation: Mapped[str | None] = mapped_column(String(16), nullable=True)
    latest_review_summary_version: Mapped[int | None] = mapped_column(Integer, nullable=True)

    created_at: Mapped[datetime] = mapped_column(nullable=False, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(nullable=False, server_default=func.now(), onupdate=func.now())
