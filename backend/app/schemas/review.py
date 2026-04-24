from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.core.enums import DocType
from app.schemas.intake import IntakeAgentOutput


class ReviewStructured(BaseModel):
    headline: str
    key_facts: list[str] = Field(default_factory=list)
    missing_or_risks: list[str] = Field(default_factory=list)
    open_questions: list[str] = Field(default_factory=list)


class ReviewAgentOutput(BaseModel):
    structured: ReviewStructured
    markdown: str


class ReviewAgentInput(BaseModel):
    application_id: UUID
    season_id: UUID
    proposed_club_name: str
    teacher_name: str
    teacher_email: str
    meeting_schedule_text: str
    class_day_of_week: str | None = None
    class_time_text: str | None = None
    room_or_location_text: str
    start_date: date
    end_date: date
    session_count: int | None = None
    teacher_cost_total: int | None = None
    total_cost: int | None = None
    minimum_required_students: int | None = None
    calculated_fee_amount: int | None = None
    course_outline: str | None = None
    required_materials: str | None = None
    enrollment_count: int
    document_types_on_file: list[DocType] = Field(default_factory=list)
    intake_latest: IntakeAgentOutput | None = None


class ReviewSummaryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: UUID
    application_id: UUID
    version: int
    structured: ReviewStructured = Field(validation_alias="structured_json")
    markdown: str
    created_at: datetime
