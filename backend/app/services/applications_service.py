from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.enums import DocType, WorkflowState
from app.core.exceptions import AppError
from app.core.weekday import canonical_weekday
from app.models.application_document import ApplicationDocument
from app.models.club_application import ClubApplication
from app.models.enrollment_decision import EnrollmentDecision
from app.models.generated_document import GeneratedDocument
from app.models.intake_run import IntakeRun
from app.models.review_summary import ReviewSummary
from app.models.workflow_event import WorkflowEvent
from app.schemas.applications import (
    ApplicationAggregate,
    ApplicationCreate,
    ApplicationDocumentRead,
    ApplicationRead,
    ApplicationUpdate,
    IntakeRunRead,
    WorkflowEventRead,
)
from app.schemas.documents import GeneratedDocumentRead
from app.schemas.enrollment import EnrollmentDecisionOutput, EnrollmentDecisionRead
from app.schemas.intake import IntakeAgentOutput
from app.schemas.review import ReviewSummaryRead
from app.services.agents.cost_planning_agent import apply_cost_planning_to_application
from app.services.documents.document_agent import GENERATED_SLICE_DOC_TYPES
from app.services.seasons_service import get_season_or_raise
from app.services.text.normalize import normalize_club_name
from app.services.workflow_state_utils import parse_workflow_state


def _optional_non_empty_strip(value: str | None) -> str | None:
    if value is None:
        return None
    stripped = value.strip()
    return stripped or None


def _canonical_class_day_or_raise(value: str) -> str:
    c = canonical_weekday(value)
    if c is None:
        raise AppError(
            "INVALID_WEEKDAY",
            "class_day_of_week must be a weekday from Monday through Sunday (for example, Monday or Tue).",
            status_code=422,
            details={"field": "class_day_of_week"},
        )
    return c


def _sync_fee_target_from_cost_plan(application: ClubApplication) -> None:
    """Mirror cost planning onto legacy columns used by documents and workflow snapshots."""
    if application.calculated_fee_amount is not None and application.minimum_required_students is not None:
        application.fee_amount = application.calculated_fee_amount
        application.target_size = application.minimum_required_students


def create_application(db: Session, body: ApplicationCreate) -> ClubApplication:
    with db.begin():
        get_season_or_raise(db, body.season_id)

        normalized = normalize_club_name(body.proposed_club_name)
        application = ClubApplication(
            season_id=body.season_id,
            proposed_club_name=body.proposed_club_name.strip(),
            proposed_club_name_normalized=normalized,
            teacher_name=body.teacher_name.strip(),
            teacher_email=str(body.teacher_email).strip(),
            meeting_schedule_text=_optional_non_empty_strip(body.meeting_schedule_text),
            class_day_of_week=_canonical_class_day_or_raise(body.class_day_of_week),
            class_time_text=body.class_time_text.strip(),
            room_or_location_text=body.room_or_location_text.strip(),
            start_date=body.start_date,
            end_date=body.end_date,
            session_count=body.session_count,
            course_outline=body.course_outline.strip(),
            required_materials=body.required_materials.strip(),
            workflow_state=str(WorkflowState.DRAFT),
        )
        apply_cost_planning_to_application(application)
        _sync_fee_target_from_cost_plan(application)
        db.add(application)
        try:
            db.flush()
        except IntegrityError as exc:
            raise AppError(
                "CONFLICT_DUPLICATE_CLUB_NAME",
                "A club application with this normalized name already exists for the season.",
                status_code=409,
                details={"constraint": "uq_season_club_norm"},
            ) from exc

        return application


def update_application(db: Session, application_id: UUID, body: ApplicationUpdate) -> ClubApplication:
    with db.begin():
        application = db.get(ClubApplication, application_id)
        if application is None:
            raise AppError("NOT_FOUND", "Application not found.", status_code=404)

        current_state = parse_workflow_state(application.workflow_state)
        if current_state not in (WorkflowState.DRAFT, WorkflowState.INCOMPLETE):
            raise AppError(
                "INVALID_STATE_FOR_UPDATE",
                "Applications can only be edited in DRAFT or INCOMPLETE.",
                status_code=409,
                details={"workflow_state": application.workflow_state},
            )

        if body.proposed_club_name is not None:
            application.proposed_club_name = body.proposed_club_name.strip()
            application.proposed_club_name_normalized = normalize_club_name(application.proposed_club_name)
        if body.teacher_name is not None:
            application.teacher_name = body.teacher_name.strip()
        if body.teacher_email is not None:
            application.teacher_email = str(body.teacher_email).strip()
        if body.meeting_schedule_text is not None:
            application.meeting_schedule_text = _optional_non_empty_strip(body.meeting_schedule_text)
        if body.class_day_of_week is not None:
            application.class_day_of_week = _canonical_class_day_or_raise(body.class_day_of_week)
        if body.class_time_text is not None:
            application.class_time_text = body.class_time_text.strip()
        if body.room_or_location_text is not None:
            application.room_or_location_text = body.room_or_location_text.strip()
        if body.start_date is not None:
            application.start_date = body.start_date
        if body.end_date is not None:
            application.end_date = body.end_date
        if body.session_count is not None:
            application.session_count = body.session_count
        if body.course_outline is not None:
            application.course_outline = body.course_outline.strip()
        if body.required_materials is not None:
            application.required_materials = body.required_materials.strip()

        if application.start_date > application.end_date:
            raise AppError(
                "VALIDATION_ERROR",
                "start_date must be on or before end_date.",
                status_code=422,
                details={"start_date": str(application.start_date), "end_date": str(application.end_date)},
            )

        apply_cost_planning_to_application(application)
        _sync_fee_target_from_cost_plan(application)

        try:
            db.flush()
        except IntegrityError as exc:
            raise AppError(
                "CONFLICT_DUPLICATE_CLUB_NAME",
                "A club application with this normalized name already exists for the season.",
                status_code=409,
                details={"constraint": "uq_season_club_norm"},
            ) from exc

        return application


def get_application_or_raise(db: Session, application_id: UUID) -> ClubApplication:
    application = db.get(ClubApplication, application_id)
    if application is None:
        raise AppError("NOT_FOUND", "Application not found.", status_code=404)
    return application


def list_applications(
    db: Session, *, season_id: UUID | None, workflow_state: WorkflowState | None
) -> list[ClubApplication]:
    stmt = select(ClubApplication).order_by(ClubApplication.created_at.desc())
    if season_id is not None:
        stmt = stmt.where(ClubApplication.season_id == season_id)
    if workflow_state is not None:
        stmt = stmt.where(ClubApplication.workflow_state == str(workflow_state))
    return list(db.scalars(stmt))


def list_announced_applications(db: Session, *, season_id: UUID | None) -> list[ClubApplication]:
    stmt = (
        select(ClubApplication)
        .where(ClubApplication.workflow_state == str(WorkflowState.ANNOUNCED))
        .order_by(
            ClubApplication.class_day_of_week.asc().nulls_last(),
            ClubApplication.class_time_text.asc().nulls_last(),
            ClubApplication.proposed_club_name.asc(),
        )
    )
    if season_id is not None:
        stmt = stmt.where(ClubApplication.season_id == season_id)
    return list(db.scalars(stmt))


def list_applications_awaiting_enrollment_decision_run(
    db: Session, *, season_id: UUID | None
) -> list[ClubApplication]:
    stmt = (
        select(ClubApplication)
        .where(ClubApplication.workflow_state == str(WorkflowState.ENROLLMENT_CLOSED))
        .where(ClubApplication.latest_enrollment_recommendation.is_(None))
        .order_by(ClubApplication.created_at.desc())
    )
    if season_id is not None:
        stmt = stmt.where(ClubApplication.season_id == season_id)
    return list(db.scalars(stmt))


def list_applications_awaiting_enrollment_confirmation(
    db: Session, *, season_id: UUID | None
) -> list[ClubApplication]:
    stmt = (
        select(ClubApplication)
        .where(ClubApplication.workflow_state == str(WorkflowState.ENROLLMENT_CLOSED))
        .where(ClubApplication.latest_enrollment_recommendation.is_not(None))
        .order_by(ClubApplication.created_at.desc())
    )
    if season_id is not None:
        stmt = stmt.where(ClubApplication.season_id == season_id)
    return list(db.scalars(stmt))


def list_applications_awaiting_committee_enrollment_resolution(
    db: Session, *, season_id: UUID | None
) -> list[ClubApplication]:
    stmt = (
        select(ClubApplication)
        .where(ClubApplication.workflow_state == str(WorkflowState.PENDING_COMMITTEE_DECISION))
        .order_by(ClubApplication.created_at.desc())
    )
    if season_id is not None:
        stmt = stmt.where(ClubApplication.season_id == season_id)
    return list(db.scalars(stmt))


def get_application_aggregate(db: Session, application_id: UUID) -> ApplicationAggregate:
    application = get_application_or_raise(db, application_id)

    documents = list(
        db.scalars(
            select(ApplicationDocument)
            .where(ApplicationDocument.application_id == application_id)
            .order_by(ApplicationDocument.uploaded_at.asc())
        )
    )

    latest_run = db.scalar(
        select(IntakeRun)
        .where(IntakeRun.application_id == application_id)
        .order_by(IntakeRun.created_at.desc())
        .limit(1)
    )

    events = list(
        db.scalars(
            select(WorkflowEvent)
            .where(WorkflowEvent.application_id == application_id)
            .order_by(WorkflowEvent.created_at.asc())
        )
    )

    intake_read = None
    if latest_run is not None:
        intake_read = IntakeRunRead(
            id=latest_run.id,
            created_at=latest_run.created_at,
            output=IntakeAgentOutput.model_validate(latest_run.output_json),
        )

    latest_review = None
    if application.latest_review_summary_version is not None:
        review_row = db.scalar(
            select(ReviewSummary).where(
                ReviewSummary.application_id == application_id,
                ReviewSummary.version == application.latest_review_summary_version,
            )
        )
        if review_row is not None:
            latest_review = ReviewSummaryRead.model_validate(review_row)

    latest_enrollment = db.scalar(
        select(EnrollmentDecision)
        .where(EnrollmentDecision.application_id == application_id)
        .order_by(EnrollmentDecision.created_at.desc())
        .limit(1)
    )
    enrollment_read = None
    if latest_enrollment is not None:
        enrollment_read = EnrollmentDecisionRead(
            id=latest_enrollment.id,
            created_at=latest_enrollment.created_at,
            output=EnrollmentDecisionOutput.model_validate(latest_enrollment.output_json),
        )

    latest_generated_documents: dict[DocType, GeneratedDocumentRead | None] = {}
    for gen_doc_type in GENERATED_SLICE_DOC_TYPES:
        gen_row = db.scalar(
            select(GeneratedDocument)
            .where(
                GeneratedDocument.application_id == application_id,
                GeneratedDocument.doc_type == gen_doc_type.value,
            )
            .order_by(GeneratedDocument.version.desc())
            .limit(1)
        )
        latest_generated_documents[gen_doc_type] = (
            GeneratedDocumentRead.model_validate(gen_row) if gen_row is not None else None
        )

    return ApplicationAggregate(
        application=ApplicationRead.model_validate(application),
        documents=[ApplicationDocumentRead.model_validate(d) for d in documents],
        latest_intake_run=intake_read,
        latest_review_summary=latest_review,
        latest_enrollment_decision=enrollment_read,
        latest_generated_documents=latest_generated_documents,
        workflow_timeline=[WorkflowEventRead.model_validate(e) for e in events],
    )
