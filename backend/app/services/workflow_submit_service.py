from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.enums import DocType, WorkflowEventType, WorkflowState
from app.core.exceptions import AppError
from app.models.application_document import ApplicationDocument
from app.models.club_application import ClubApplication
from app.models.intake_run import IntakeRun
from app.models.workflow_event import WorkflowEvent
from app.schemas.intake import IntakeAgentInput, IntakeAgentOutput
from app.services.agents.intake_agent import evaluate_intake
from app.services.workflow_state_utils import parse_workflow_state


def build_intake_agent_input(
    application: ClubApplication, documents: list[ApplicationDocument]
) -> IntakeAgentInput:
    present: list[DocType] = []
    for doc in documents:
        try:
            present.append(DocType(doc.doc_type))
        except ValueError:
            continue

    return IntakeAgentInput(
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
        course_outline=application.course_outline,
        required_materials=application.required_materials,
        fee_amount=application.fee_amount,
        target_size=application.target_size,
        present_doc_types=present,
    )


def submit_application(db: Session, application_id: UUID, *, actor: str) -> tuple[ClubApplication, IntakeAgentOutput]:
    with db.begin():
        application = db.get(ClubApplication, application_id)
        if application is None:
            raise AppError("NOT_FOUND", "Application not found.", status_code=404)

        current_state = parse_workflow_state(application.workflow_state)
        if current_state not in (WorkflowState.DRAFT, WorkflowState.INCOMPLETE):
            raise AppError(
                "ILLEGAL_TRANSITION",
                "Submit is only allowed from DRAFT or INCOMPLETE.",
                status_code=409,
                details={"from_state": application.workflow_state},
            )

        documents = list(
            db.scalars(
                select(ApplicationDocument).where(ApplicationDocument.application_id == application.id)
            )
        )

        agent_input = build_intake_agent_input(application, documents)
        output = evaluate_intake(agent_input)

        previous_state = application.workflow_state
        application.workflow_state = str(WorkflowState.SUBMITTED)
        db.add(
            WorkflowEvent(
                application_id=application.id,
                from_state=previous_state,
                to_state=str(WorkflowState.SUBMITTED),
                event_type=WorkflowEventType.SUBMIT.value,
                actor=actor,
                payload_json={"phase": "submit"},
            )
        )
        db.flush()

        db.add(
            IntakeRun(
                application_id=application.id,
                input_json=agent_input.model_dump(mode="json"),
                output_json=output.model_dump(mode="json"),
            )
        )

        next_state = WorkflowState.READY_FOR_REVIEW if output.is_complete else WorkflowState.INCOMPLETE
        application.workflow_state = str(next_state)
        application.latest_intake_is_complete = output.is_complete

        db.add(
            WorkflowEvent(
                application_id=application.id,
                from_state=str(WorkflowState.SUBMITTED),
                to_state=str(next_state),
                event_type=WorkflowEventType.INTAKE_RERUN.value,
                actor=actor,
                payload_json={"intake": output.model_dump(mode="json")},
            )
        )

        db.flush()
        return application, output
