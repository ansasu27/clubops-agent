from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.enums import EnrollmentHumanResolution, EnrollmentRecommendation, WorkflowEventType, WorkflowState
from app.core.exceptions import AppError
from app.models.club_application import ClubApplication
from app.models.enrollment_decision import EnrollmentDecision
from app.models.workflow_event import WorkflowEvent
from app.schemas.applications import ApplicationRead, EnrollmentDecisionRunResult
from app.schemas.enrollment import EnrollmentDecisionInput, EnrollmentDecisionOutput
from app.schemas.workflow_actions import (
    CancelOperationalBody,
    CloseEnrollmentBody,
    ConfirmEnrollmentRecommendationBody,
    OpenEnrollmentBody,
    ResolveCommitteeEnrollmentBody,
    SetEnrollmentCountBody,
)
from app.services.agents.enrollment_decision_agent import evaluate_enrollment_decision
from app.services.workflow_state_utils import parse_workflow_state


def run_enrollment_decision(db: Session, application_id: UUID, *, actor: str) -> EnrollmentDecisionRunResult:
    """
    Append-only enrollment decision runs.

    **Reruns:** While `workflow_state` remains `ENROLLMENT_CLOSED`, this may be invoked multiple
    times. Each call appends a new `enrollment_decisions` row and refreshes
    `latest_enrollment_recommendation` to match the newest evaluation (snapshot).

    Does **not** change `workflow_state`; human confirmation is a separate action.
    """
    with db.begin():
        application = db.get(ClubApplication, application_id)
        if application is None:
            raise AppError("NOT_FOUND", "Application not found.", status_code=404)

        current = parse_workflow_state(application.workflow_state)
        if current != WorkflowState.ENROLLMENT_CLOSED:
            raise AppError(
                "ILLEGAL_TRANSITION",
                "Enrollment decision runs are only allowed from ENROLLMENT_CLOSED.",
                status_code=409,
                details={"from_state": application.workflow_state},
            )

        minimum_required = application.minimum_required_students
        if minimum_required is None or minimum_required < 1:
            raise AppError(
                "VALIDATION_ERROR",
                "We can't run the enrollment check yet because the minimum number of students "
                "(from your session count and cost plan) hasn't been calculated. "
                "Make sure the application includes a valid session count and saved cost planning, then try again.",
                status_code=422,
                details={"application_id": str(application.id)},
            )

        agent_input = EnrollmentDecisionInput(
            application_id=application.id,
            minimum_required_students=minimum_required,
            enrollment_count=application.enrollment_count,
        )
        output = evaluate_enrollment_decision(agent_input)

        db.add(
            EnrollmentDecision(
                application_id=application.id,
                input_json=agent_input.model_dump(mode="json"),
                output_json=output.model_dump(mode="json"),
            )
        )
        application.latest_enrollment_recommendation = output.recommended_decision.value

        db.add(
            WorkflowEvent(
                application_id=application.id,
                from_state=application.workflow_state,
                to_state=application.workflow_state,
                event_type=WorkflowEventType.RUN_ENROLLMENT_DECISION.value,
                actor=actor,
                payload_json={"decision": output.model_dump(mode="json")},
            )
        )
        db.flush()

        return EnrollmentDecisionRunResult(
            application=ApplicationRead.model_validate(application),
            decision=output,
        )


def open_enrollment(db: Session, application_id: UUID, body: OpenEnrollmentBody) -> ClubApplication:
    with db.begin():
        application = db.get(ClubApplication, application_id)
        if application is None:
            raise AppError("NOT_FOUND", "Application not found.", status_code=404)

        current = parse_workflow_state(application.workflow_state)
        if current != WorkflowState.APPROVED_FOR_ENROLLMENT:
            raise AppError(
                "ILLEGAL_TRANSITION",
                "Enrollment can only be opened from APPROVED_FOR_ENROLLMENT.",
                status_code=409,
                details={"from_state": application.workflow_state},
            )

        actor = body.confirmation.acknowledged_by
        previous = application.workflow_state
        application.workflow_state = str(WorkflowState.ENROLLMENT_OPEN)
        db.add(
            WorkflowEvent(
                application_id=application.id,
                from_state=previous,
                to_state=str(WorkflowState.ENROLLMENT_OPEN),
                event_type=WorkflowEventType.OPEN_ENROLLMENT.value,
                actor=actor,
                payload_json={
                    "confirmation": {
                        "acknowledged": body.confirmation.acknowledged,
                        "acknowledged_by": body.confirmation.acknowledged_by,
                    }
                },
            )
        )
        db.flush()
        return application


def close_enrollment(db: Session, application_id: UUID, body: CloseEnrollmentBody) -> ClubApplication:
    with db.begin():
        application = db.get(ClubApplication, application_id)
        if application is None:
            raise AppError("NOT_FOUND", "Application not found.", status_code=404)

        current = parse_workflow_state(application.workflow_state)
        if current != WorkflowState.ENROLLMENT_OPEN:
            raise AppError(
                "ILLEGAL_TRANSITION",
                "Enrollment can only be closed from ENROLLMENT_OPEN.",
                status_code=409,
                details={"from_state": application.workflow_state},
            )

        actor = body.confirmation.acknowledged_by
        previous = application.workflow_state
        application.workflow_state = str(WorkflowState.ENROLLMENT_CLOSED)
        db.add(
            WorkflowEvent(
                application_id=application.id,
                from_state=previous,
                to_state=str(WorkflowState.ENROLLMENT_CLOSED),
                event_type=WorkflowEventType.CLOSE_ENROLLMENT.value,
                actor=actor,
                payload_json={
                    "confirmation": {
                        "acknowledged": body.confirmation.acknowledged,
                        "acknowledged_by": body.confirmation.acknowledged_by,
                    }
                },
            )
        )
        db.flush()
        return application


def set_enrollment_count(db: Session, application_id: UUID, body: SetEnrollmentCountBody) -> ClubApplication:
    with db.begin():
        application = db.get(ClubApplication, application_id)
        if application is None:
            raise AppError("NOT_FOUND", "Application not found.", status_code=404)

        current = parse_workflow_state(application.workflow_state)
        if current not in (WorkflowState.ENROLLMENT_OPEN, WorkflowState.ENROLLMENT_CLOSED):
            raise AppError(
                "ILLEGAL_TRANSITION",
                "Enrollment count can only be updated during ENROLLMENT_OPEN or ENROLLMENT_CLOSED.",
                status_code=409,
                details={"from_state": application.workflow_state},
            )

        actor = body.confirmation.acknowledged_by
        application.enrollment_count = body.enrollment_count
        db.add(
            WorkflowEvent(
                application_id=application.id,
                from_state=application.workflow_state,
                to_state=application.workflow_state,
                event_type=WorkflowEventType.SET_ENROLLMENT_COUNT.value,
                actor=actor,
                payload_json={
                    "enrollment_count": body.enrollment_count,
                    "confirmation": {
                        "acknowledged": body.confirmation.acknowledged,
                        "acknowledged_by": body.confirmation.acknowledged_by,
                    },
                },
            )
        )
        db.flush()
        return application


def confirm_enrollment_recommendation(
    db: Session, application_id: UUID, body: ConfirmEnrollmentRecommendationBody
) -> ClubApplication:
    with db.begin():
        application = db.get(ClubApplication, application_id)
        if application is None:
            raise AppError("NOT_FOUND", "Application not found.", status_code=404)

        current = parse_workflow_state(application.workflow_state)
        if current != WorkflowState.ENROLLMENT_CLOSED:
            raise AppError(
                "ILLEGAL_TRANSITION",
                "Enrollment recommendation confirmation is only allowed from ENROLLMENT_CLOSED.",
                status_code=409,
                details={"from_state": application.workflow_state},
            )

        if application.latest_enrollment_recommendation is None:
            raise AppError(
                "NO_ENROLLMENT_RECOMMENDATION",
                "Run enrollment decision before confirming a recommendation.",
                status_code=409,
            )

        decision_run_count = db.scalar(
            select(func.count()).select_from(EnrollmentDecision).where(
                EnrollmentDecision.application_id == application.id
            )
        )
        if not decision_run_count:
            raise AppError(
                "NO_ENROLLMENT_DECISION_RUN",
                "At least one persisted enrollment decision run is required before confirming a recommendation.",
                status_code=409,
            )

        recommendation = EnrollmentRecommendation(application.latest_enrollment_recommendation)
        actor = body.confirmation.acknowledged_by
        now = datetime.now(timezone.utc)
        previous = application.workflow_state

        if recommendation == EnrollmentRecommendation.COMMITTEE:
            application.workflow_state = str(WorkflowState.PENDING_COMMITTEE_DECISION)
            db.add(
                WorkflowEvent(
                    application_id=application.id,
                    from_state=previous,
                    to_state=str(WorkflowState.PENDING_COMMITTEE_DECISION),
                    event_type=WorkflowEventType.CONFIRM_ENROLLMENT_RECOMMENDATION.value,
                    actor=actor,
                    payload_json={
                        "recommendation": recommendation.value,
                        "notes": body.notes,
                        "confirmation": {
                            "acknowledged": body.confirmation.acknowledged,
                            "acknowledged_by": body.confirmation.acknowledged_by,
                        },
                    },
                )
            )
            db.flush()
            return application

        if recommendation not in (EnrollmentRecommendation.OPEN, EnrollmentRecommendation.CANCEL):
            raise AppError(
                "INVALID_RECOMMENDATION",
                "Unsupported enrollment recommendation value on application snapshot.",
                status_code=500,
                details={"recommendation": recommendation.value},
            )

        application.workflow_state = str(WorkflowState.DECISION_CONFIRMED)
        application.enrollment_decision_resolved = recommendation.value
        application.enrollment_resolution_notes = body.notes
        application.enrollment_resolution_confirmed_at = now

        db.add(
            WorkflowEvent(
                application_id=application.id,
                from_state=previous,
                to_state=str(WorkflowState.DECISION_CONFIRMED),
                event_type=WorkflowEventType.CONFIRM_ENROLLMENT_RECOMMENDATION.value,
                actor=actor,
                payload_json={
                    "recommendation": recommendation.value,
                    "notes": body.notes,
                    "confirmation": {
                        "acknowledged": body.confirmation.acknowledged,
                        "acknowledged_by": body.confirmation.acknowledged_by,
                    },
                },
            )
        )
        db.flush()
        return application


def resolve_committee_enrollment(
    db: Session, application_id: UUID, body: ResolveCommitteeEnrollmentBody
) -> ClubApplication:
    with db.begin():
        application = db.get(ClubApplication, application_id)
        if application is None:
            raise AppError("NOT_FOUND", "Application not found.", status_code=404)

        current = parse_workflow_state(application.workflow_state)
        if current != WorkflowState.PENDING_COMMITTEE_DECISION:
            raise AppError(
                "ILLEGAL_TRANSITION",
                "Committee enrollment resolution is only allowed from PENDING_COMMITTEE_DECISION.",
                status_code=409,
                details={"from_state": application.workflow_state},
            )

        actor = body.confirmation.acknowledged_by
        now = datetime.now(timezone.utc)
        previous = application.workflow_state

        application.workflow_state = str(WorkflowState.DECISION_CONFIRMED)
        application.enrollment_decision_resolved = body.resolution.value
        application.enrollment_resolution_notes = body.notes
        application.enrollment_resolution_confirmed_at = now

        db.add(
            WorkflowEvent(
                application_id=application.id,
                from_state=previous,
                to_state=str(WorkflowState.DECISION_CONFIRMED),
                event_type=WorkflowEventType.RESOLVE_COMMITTEE_ENROLLMENT.value,
                actor=actor,
                payload_json={
                    "resolution": body.resolution.value,
                    "notes": body.notes,
                    "confirmation": {
                        "acknowledged": body.confirmation.acknowledged,
                        "acknowledged_by": body.confirmation.acknowledged_by,
                    },
                },
            )
        )
        db.flush()
        return application


def cancel_operational(db: Session, application_id: UUID, body: CancelOperationalBody) -> ClubApplication:
    """
    Admin-only operational cancellation that transitions to `CANCELLED`.

    Allowed only after committee review has completed (or later). This is distinct from
    a committee rejection (`REJECTED`).
    """

    with db.begin():
        application = db.get(ClubApplication, application_id)
        if application is None:
            raise AppError("NOT_FOUND", "Application not found.", status_code=404)

        current = parse_workflow_state(application.workflow_state)
        allowed_from = (
            WorkflowState.APPROVED_FOR_ENROLLMENT,
            WorkflowState.ENROLLMENT_OPEN,
            WorkflowState.ENROLLMENT_CLOSED,
            WorkflowState.PENDING_COMMITTEE_DECISION,
            WorkflowState.DECISION_CONFIRMED,
            WorkflowState.ANNOUNCED,
        )
        if current not in allowed_from:
            raise AppError(
                "ILLEGAL_TRANSITION",
                "Operational cancellation is only allowed after review (APPROVED_FOR_ENROLLMENT or later).",
                status_code=409,
                details={"from_state": application.workflow_state},
            )

        actor = body.confirmation.acknowledged_by
        now = datetime.now(timezone.utc)
        previous = application.workflow_state

        application.workflow_state = str(WorkflowState.CANCELLED)
        application.enrollment_decision_resolved = EnrollmentHumanResolution.CANCEL.value
        application.enrollment_resolution_notes = body.notes
        application.enrollment_resolution_confirmed_at = now

        db.add(
            WorkflowEvent(
                application_id=application.id,
                from_state=previous,
                to_state=str(WorkflowState.CANCELLED),
                event_type=WorkflowEventType.CANCEL_OPERATIONAL.value,
                actor=actor,
                payload_json={
                    "notes": body.notes,
                    "confirmation": {
                        "acknowledged": body.confirmation.acknowledged,
                        "acknowledged_by": body.confirmation.acknowledged_by,
                    },
                },
            )
        )
        db.flush()
        return application
