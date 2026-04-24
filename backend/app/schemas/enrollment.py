from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from app.core.enums import EnrollmentRecommendation


class EnrollmentDecisionInput(BaseModel):
    application_id: UUID
    minimum_required_students: int
    enrollment_count: int


class EnrollmentDecisionOutput(BaseModel):
    recommended_decision: EnrollmentRecommendation
    reason_codes: list[str] = Field(default_factory=list)
    borderline: bool
    metrics: dict[str, int | float]


class EnrollmentDecisionRead(BaseModel):
    id: UUID
    created_at: datetime
    output: EnrollmentDecisionOutput
