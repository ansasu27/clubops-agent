from datetime import date
from uuid import UUID

from pydantic import BaseModel, Field

from app.core.enums import DocType


class IntakeFieldError(BaseModel):
    field_key: str
    code: str
    message: str


class IntakeRiskFlag(BaseModel):
    code: str
    message: str


class IntakeAgentInput(BaseModel):
    application_id: UUID
    season_id: UUID
    proposed_club_name: str
    teacher_name: str
    teacher_email: str
    meeting_schedule_text: str = ""
    class_day_of_week: str | None = None
    class_time_text: str | None = None
    room_or_location_text: str
    start_date: date
    end_date: date
    session_count: int | None = None
    course_outline: str | None = None
    required_materials: str | None = None
    fee_amount: int | None = None
    target_size: int | None = None
    present_doc_types: list[DocType] = Field(default_factory=list)


class IntakeAgentOutput(BaseModel):
    is_complete: bool
    missing_required_fields: list[str] = Field(default_factory=list)
    missing_required_doc_types: list[str] = Field(default_factory=list)
    field_errors: list[IntakeFieldError] = Field(default_factory=list)
    risk_flags: list[IntakeRiskFlag] = Field(default_factory=list)
