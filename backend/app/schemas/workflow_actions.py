from pydantic import BaseModel, Field, field_validator

from app.core.enums import CommitteeDecision, EnrollmentHumanResolution


class HumanConfirmation(BaseModel):
    acknowledged: bool
    acknowledged_by: str = Field(min_length=1, max_length=200)

    @field_validator("acknowledged")
    @classmethod
    def acknowledged_must_be_true(cls, value: bool) -> bool:
        if value is not True:
            raise ValueError("acknowledged must be true")
        return value


class CommitteeConfirmBody(BaseModel):
    decision: CommitteeDecision
    notes: str = Field(default="", max_length=8000)
    confirmation: HumanConfirmation


class AuthorizeEnrollmentBody(BaseModel):
    confirmation: HumanConfirmation


class OpenEnrollmentBody(BaseModel):
    confirmation: HumanConfirmation


class CloseEnrollmentBody(BaseModel):
    confirmation: HumanConfirmation


class SetEnrollmentCountBody(BaseModel):
    enrollment_count: int = Field(ge=0)
    confirmation: HumanConfirmation


class ConfirmEnrollmentRecommendationBody(BaseModel):
    notes: str = Field(default="", max_length=8000)
    confirmation: HumanConfirmation


class ResolveCommitteeEnrollmentBody(BaseModel):
    resolution: EnrollmentHumanResolution
    notes: str = Field(default="", max_length=8000)
    confirmation: HumanConfirmation


class RunEnrollmentDecisionBody(BaseModel):
    actor: str = Field(default="admin", min_length=1, max_length=200)


class GenerateDocumentsBody(BaseModel):
    """
    Human-confirmed command: appends a new `generated_documents` version for each generated type.

    `polish_with_llm` is reserved for a future no-workflow-impact hook; today it only toggles whether
    `body_markdown_polished` is populated (still identical to `body_markdown`).
    """

    polish_with_llm: bool = False
    confirmation: HumanConfirmation


class PublishAnnouncementBody(BaseModel):
    confirmation: HumanConfirmation


class CancelOperationalBody(BaseModel):
    """
    Human-confirmed operational cancellation (post-review).

    This transitions the application to `CANCELLED` (terminal) and records the cancellation
    as the resolved enrollment outcome for consistency with downstream copy/docs.
    """

    notes: str = Field(default="", max_length=8000)
    confirmation: HumanConfirmation
