from __future__ import annotations

from app.core.enums import REQUIRED_DOCUMENT_TYPES
from app.schemas.intake import IntakeAgentInput, IntakeAgentOutput, IntakeFieldError


def _non_empty(value: str | None, field_key: str, missing: list[str]) -> None:
    if value is None or not value.strip():
        missing.append(field_key)


def evaluate_intake(agent_input: IntakeAgentInput) -> IntakeAgentOutput:
    """
    Deterministic Intake Agent.

    Primary schedule semantics: `class_day_of_week` + `class_time_text`.
    `meeting_schedule_text` is optional supporting text only.
    Fee and roster target are derived from cost planning (not teacher-entered).
    """
    missing_fields: list[str] = []
    field_errors: list[IntakeFieldError] = []

    _non_empty(agent_input.proposed_club_name, "proposed_club_name", missing_fields)
    _non_empty(agent_input.teacher_name, "teacher_name", missing_fields)
    _non_empty(agent_input.teacher_email, "teacher_email", missing_fields)
    _non_empty(agent_input.class_day_of_week, "class_day_of_week", missing_fields)
    _non_empty(agent_input.class_time_text, "class_time_text", missing_fields)
    _non_empty(agent_input.room_or_location_text, "room_or_location_text", missing_fields)
    _non_empty(agent_input.course_outline, "course_outline", missing_fields)
    _non_empty(agent_input.required_materials, "required_materials", missing_fields)

    if agent_input.start_date > agent_input.end_date:
        field_errors.append(
            IntakeFieldError(
                field_key="end_date",
                code="DATE_RANGE_INVALID",
                message="start_date must be on or before end_date.",
            )
        )

    if agent_input.session_count is None:
        missing_fields.append("session_count")
    elif not isinstance(agent_input.session_count, int) or agent_input.session_count < 1:
        field_errors.append(
            IntakeFieldError(
                field_key="session_count",
                code="SESSION_COUNT_INVALID",
                message="session_count must be a positive integer.",
            )
        )

    if agent_input.session_count is not None and agent_input.session_count >= 1:
        fee_amount = agent_input.fee_amount
        if fee_amount is None or fee_amount <= 0:
            field_errors.append(
                IntakeFieldError(
                    field_key="fee_amount",
                    code="FEE_NOT_DERIVED",
                    message="Fee could not be derived from cost planning; re-save after setting session_count.",
                )
            )
        target_size = agent_input.target_size
        if target_size is None or target_size <= 0:
            field_errors.append(
                IntakeFieldError(
                    field_key="target_size",
                    code="TARGET_NOT_DERIVED",
                    message="Minimum roster target could not be derived from cost planning; re-save after setting session_count.",
                )
            )

    present = {dt.value for dt in agent_input.present_doc_types}
    missing_docs = [dt.value for dt in REQUIRED_DOCUMENT_TYPES if dt.value not in present]

    email = agent_input.teacher_email
    if email.strip() and "@" not in email.strip():
        field_errors.append(
            IntakeFieldError(
                field_key="teacher_email",
                code="EMAIL_INVALID",
                message="teacher_email must contain '@'.",
            )
        )

    is_complete = not missing_fields and not missing_docs and not field_errors

    return IntakeAgentOutput(
        is_complete=is_complete,
        missing_required_fields=sorted(set(missing_fields)),
        missing_required_doc_types=missing_docs,
        field_errors=field_errors,
        risk_flags=[],
    )
