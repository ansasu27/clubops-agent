from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.core.enums import (
    CommitteeDecision,
    DocType,
    EnrollmentHumanResolution,
    EnrollmentRecommendation,
    WorkflowEventType,
    WorkflowState,
)
from app.schemas.documents import GeneratedDocumentRead
from app.schemas.enrollment import EnrollmentDecisionOutput, EnrollmentDecisionRead
from app.schemas.intake import IntakeAgentOutput
from app.schemas.review import ReviewSummaryRead


class ApplicationCreate(BaseModel):
    season_id: UUID
    proposed_club_name: str = Field(min_length=1, max_length=500)
    teacher_name: str = Field(min_length=1, max_length=200)
    teacher_email: EmailStr
    meeting_schedule_text: str | None = Field(default=None, max_length=5000)
    class_day_of_week: str = Field(min_length=1, max_length=32)
    class_time_text: str = Field(min_length=1, max_length=2000)
    room_or_location_text: str = Field(min_length=1, max_length=2000)
    start_date: date
    end_date: date
    session_count: int = Field(ge=1)
    course_outline: str = Field(min_length=1, max_length=50000)
    required_materials: str = Field(min_length=1, max_length=50000)


class ApplicationUpdate(BaseModel):
    proposed_club_name: str | None = Field(default=None, min_length=1, max_length=500)
    teacher_name: str | None = Field(default=None, min_length=1, max_length=200)
    teacher_email: EmailStr | None = None
    meeting_schedule_text: str | None = Field(default=None, max_length=5000)
    class_day_of_week: str | None = Field(default=None, min_length=1, max_length=32)
    class_time_text: str | None = Field(default=None, min_length=1, max_length=2000)
    room_or_location_text: str | None = Field(default=None, min_length=1, max_length=2000)
    start_date: date | None = None
    end_date: date | None = None
    session_count: int | None = Field(default=None, ge=1)
    course_outline: str | None = Field(default=None, min_length=1, max_length=50000)
    required_materials: str | None = Field(default=None, min_length=1, max_length=50000)


class ApplicationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    season_id: UUID
    workflow_state: WorkflowState
    proposed_club_name: str
    teacher_name: str
    teacher_email: str
    meeting_schedule_text: str | None
    class_day_of_week: str | None
    class_time_text: str | None
    room_or_location_text: str
    start_date: date
    end_date: date
    fee_amount: int | None
    target_size: int | None
    session_count: int | None
    course_outline: str | None
    required_materials: str | None
    teacher_cost_total: int | None
    total_cost: int | None
    minimum_required_students: int | None
    calculated_fee_amount: int | None
    enrollment_count: int
    committee_decision: CommitteeDecision | None
    committee_notes: str
    committee_confirmed_at: datetime | None
    enrollment_decision_resolved: EnrollmentHumanResolution | None
    enrollment_resolution_notes: str
    enrollment_resolution_confirmed_at: datetime | None
    announcement_published_at: datetime | None
    announcement_published_by: str | None
    latest_intake_is_complete: bool | None
    latest_enrollment_recommendation: EnrollmentRecommendation | None
    latest_review_summary_version: int | None
    created_at: datetime
    updated_at: datetime


class ApplicationDocumentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    application_id: UUID
    doc_type: DocType
    original_filename: str
    mime_type: str
    size_bytes: int
    uploaded_at: datetime


class WorkflowEventRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    from_state: WorkflowState | None
    to_state: WorkflowState
    event_type: WorkflowEventType
    actor: str
    payload_json: dict
    created_at: datetime


class IntakeRunRead(BaseModel):
    id: UUID
    created_at: datetime
    output: IntakeAgentOutput


class ApplicationAggregate(BaseModel):
    application: ApplicationRead
    documents: list[ApplicationDocumentRead]
    latest_intake_run: IntakeRunRead | None
    latest_review_summary: ReviewSummaryRead | None
    latest_enrollment_decision: EnrollmentDecisionRead | None
    latest_generated_documents: dict[DocType, GeneratedDocumentRead | None] = Field(
        default_factory=dict,
        description="Latest version per generated doc type (brochure, announcement, teacher email).",
    )
    workflow_timeline: list[WorkflowEventRead]


class EnrollmentDecisionRunResult(BaseModel):
    application: ApplicationRead
    decision: EnrollmentDecisionOutput


class SubmitApplicationBody(BaseModel):
    actor: str = Field(default="admin", min_length=1, max_length=200)


class SubmitResult(BaseModel):
    application: ApplicationRead
    intake: IntakeAgentOutput


class GeneratedDocumentsBundleResult(BaseModel):
    application: ApplicationRead
    created_document_ids: dict[DocType, UUID] = Field(
        description="New row ids for this generation pass, keyed by doc type."
    )
