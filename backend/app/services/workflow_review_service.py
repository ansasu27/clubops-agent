from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.enums import CommitteeDecision, DocType, WorkflowEventType, WorkflowState
from app.core.exceptions import AppError
from app.models.application_document import ApplicationDocument
from app.models.club_application import ClubApplication
from app.models.intake_run import IntakeRun
from app.models.review_summary import ReviewSummary
from app.models.workflow_event import WorkflowEvent
from app.schemas.intake import IntakeAgentOutput
from app.schemas.review import ReviewAgentInput
from app.schemas.workflow_actions import AuthorizeEnrollmentBody, CommitteeConfirmBody
from app.services.agents.review_agent import generate_review_packet
from app.services.workflow_state_utils import parse_workflow_state


def _next_review_version(db: Session, application_id: UUID) -> int:
    current = db.scalar(select(func.max(ReviewSummary.version)).where(ReviewSummary.application_id == application_id))
    return int(current or 0) + 1


def build_review_agent_input(
    application: ClubApplication,
    documents: list[ApplicationDocument],
    *,
    intake_latest: IntakeAgentOutput | None,
) -> ReviewAgentInput:
    doc_types: list[DocType] = []
    for doc in documents:
        try:
            doc_types.append(DocType(doc.doc_type))
        except ValueError:
            continue

    return ReviewAgentInput(
        application_id=application.id,
        season_id=application.season_id,
        proposed_club_name=application.proposed_club_name,
        teacher_name=application.teacher_name,
        teacher_email=application.teacher_email,
        meeting_schedule_text=application.meeting_schedule_text or "",
        class_day_of_week=application.class_day_of_week,
        class_time_text=application.class_time_text,
        room_or_location_text=application.room_or_location_text,
        start_date=application.start_date,
        end_date=application.end_date,
        session_count=application.session_count,
        teacher_cost_total=application.teacher_cost_total,
        total_cost=application.total_cost,
        minimum_required_students=application.minimum_required_students,
        calculated_fee_amount=application.calculated_fee_amount,
        course_outline=application.course_outline,
        required_materials=application.required_materials,
        enrollment_count=application.enrollment_count,
        document_types_on_file=doc_types,
        intake_latest=intake_latest,
    )


def confirm_committee_decision(
    db: Session, application_id: UUID, body: CommitteeConfirmBody
) -> ClubApplication:
    with db.begin():
        application = db.get(ClubApplication, application_id)
        if application is None:
            raise AppError("NOT_FOUND", "Application not found.", status_code=404)

        current_state = parse_workflow_state(application.workflow_state)
        if current_state != WorkflowState.READY_FOR_REVIEW:
            raise AppError(
                "ILLEGAL_TRANSITION",
                "Committee confirmation is only allowed from READY_FOR_REVIEW.",
                status_code=409,
                details={"from_state": application.workflow_state},
            )

        now = datetime.now(timezone.utc)
        actor = body.confirmation.acknowledged_by

        if body.decision == CommitteeDecision.APPROVE:
            latest_intake = db.scalar(
                select(IntakeRun)
                .where(IntakeRun.application_id == application.id)
                .order_by(IntakeRun.created_at.desc())
                .limit(1)
            )
            intake_latest = (
                IntakeAgentOutput.model_validate(latest_intake.output_json) if latest_intake is not None else None
            )

            documents = list(
                db.scalars(select(ApplicationDocument).where(ApplicationDocument.application_id == application.id))
            )

            review_input = build_review_agent_input(application, documents, intake_latest=intake_latest)
            review_output = generate_review_packet(review_input)

            version = _next_review_version(db, application.id)
            db.add(
                ReviewSummary(
                    application_id=application.id,
                    version=version,
                    structured_json=review_output.structured.model_dump(mode="json"),
                    markdown=review_output.markdown,
                )
            )
            db.flush()

            application.committee_decision = CommitteeDecision.APPROVE.value
            application.committee_notes = body.notes
            application.committee_confirmed_at = now
            application.workflow_state = str(WorkflowState.REVIEW_COMPLETED)
            application.latest_review_summary_version = version

            db.add(
                WorkflowEvent(
                    application_id=application.id,
                    from_state=str(WorkflowState.READY_FOR_REVIEW),
                    to_state=str(WorkflowState.REVIEW_COMPLETED),
                    event_type=WorkflowEventType.COMMITTEE_CONFIRM.value,
                    actor=actor,
                    payload_json={
                        "decision": CommitteeDecision.APPROVE.value,
                        "notes": body.notes,
                        "confirmation": {
                            "acknowledged": body.confirmation.acknowledged,
                            "acknowledged_by": body.confirmation.acknowledged_by,
                        },
                        "review_summary_version": version,
                    },
                )
            )
            db.flush()
            return application

        application.committee_decision = CommitteeDecision.REJECT.value
        application.committee_notes = body.notes
        application.committee_confirmed_at = now
        application.workflow_state = str(WorkflowState.REJECTED)

        db.add(
            WorkflowEvent(
                application_id=application.id,
                from_state=str(WorkflowState.READY_FOR_REVIEW),
                to_state=str(WorkflowState.REJECTED),
                event_type=WorkflowEventType.COMMITTEE_CONFIRM.value,
                actor=actor,
                payload_json={
                    "decision": CommitteeDecision.REJECT.value,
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


def authorize_enrollment_after_review(
    db: Session, application_id: UUID, body: AuthorizeEnrollmentBody
) -> ClubApplication:
    with db.begin():
        application = db.get(ClubApplication, application_id)
        if application is None:
            raise AppError("NOT_FOUND", "Application not found.", status_code=404)

        current_state = parse_workflow_state(application.workflow_state)
        if current_state != WorkflowState.REVIEW_COMPLETED:
            raise AppError(
                "ILLEGAL_TRANSITION",
                "Enrollment authorization is only allowed from REVIEW_COMPLETED.",
                status_code=409,
                details={"from_state": application.workflow_state},
            )

        actor = body.confirmation.acknowledged_by
        application.workflow_state = str(WorkflowState.APPROVED_FOR_ENROLLMENT)

        db.add(
            WorkflowEvent(
                application_id=application.id,
                from_state=str(WorkflowState.REVIEW_COMPLETED),
                to_state=str(WorkflowState.APPROVED_FOR_ENROLLMENT),
                event_type=WorkflowEventType.AUTHORIZE_ENROLLMENT.value,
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
