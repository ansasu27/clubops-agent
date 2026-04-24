from io import BytesIO
from uuid import UUID

from fastapi import APIRouter, Body, File, Form, Query, UploadFile
from fastapi.responses import StreamingResponse

from app.api.deps import DbSession, SettingsDep
from app.core.enums import DocType, WorkflowState
from app.schemas.applications import (
    ApplicationAggregate,
    ApplicationCreate,
    ApplicationDocumentRead,
    ApplicationRead,
    ApplicationUpdate,
    EnrollmentDecisionRunResult,
    GeneratedDocumentsBundleResult,
    SubmitApplicationBody,
    SubmitResult,
)
from app.schemas.workflow_actions import (
    AuthorizeEnrollmentBody,
    CancelOperationalBody,
    CloseEnrollmentBody,
    CommitteeConfirmBody,
    ConfirmEnrollmentRecommendationBody,
    GenerateDocumentsBody,
    OpenEnrollmentBody,
    PublishAnnouncementBody,
    ResolveCommitteeEnrollmentBody,
    RunEnrollmentDecisionBody,
    SetEnrollmentCountBody,
)
from app.services import applications_service, documents_service
from app.services.workflow_documents_service import generate_documents, publish_announcement
from app.services.workflow_enrollment_service import (
    cancel_operational,
    close_enrollment,
    confirm_enrollment_recommendation,
    open_enrollment,
    resolve_committee_enrollment,
    run_enrollment_decision,
    set_enrollment_count,
)
from app.services.workflow_review_service import (
    authorize_enrollment_after_review,
    confirm_committee_decision,
)
from app.services.schedule_export_service import export_announced_semester_schedule_workbook
from app.services.workflow_submit_service import submit_application as run_submit_intake_pipeline

router = APIRouter(prefix="/applications", tags=["applications"])


@router.post("/", response_model=ApplicationRead)
def create_application(db: DbSession, body: ApplicationCreate) -> ApplicationRead:
    application = applications_service.create_application(db, body)
    return ApplicationRead.model_validate(application)


@router.get("/", response_model=list[ApplicationRead])
def list_applications(
    db: DbSession,
    season_id: UUID | None = None,
    workflow_state: WorkflowState | None = Query(default=None),
) -> list[ApplicationRead]:
    applications = applications_service.list_applications(db, season_id=season_id, workflow_state=workflow_state)
    return [ApplicationRead.model_validate(a) for a in applications]


@router.get("/queues/review", response_model=list[ApplicationRead])
def review_queue(db: DbSession, season_id: UUID | None = None) -> list[ApplicationRead]:
    applications = applications_service.list_applications(
        db, season_id=season_id, workflow_state=WorkflowState.READY_FOR_REVIEW
    )
    return [ApplicationRead.model_validate(a) for a in applications]


@router.get("/queues/awaiting-enrollment-decision-run", response_model=list[ApplicationRead])
def enrollment_decision_run_queue(db: DbSession, season_id: UUID | None = None) -> list[ApplicationRead]:
    rows = applications_service.list_applications_awaiting_enrollment_decision_run(db, season_id=season_id)
    return [ApplicationRead.model_validate(a) for a in rows]


@router.get("/queues/awaiting-enrollment-confirmation", response_model=list[ApplicationRead])
def enrollment_confirmation_queue(db: DbSession, season_id: UUID | None = None) -> list[ApplicationRead]:
    rows = applications_service.list_applications_awaiting_enrollment_confirmation(db, season_id=season_id)
    return [ApplicationRead.model_validate(a) for a in rows]


@router.get("/queues/awaiting-committee-enrollment-resolution", response_model=list[ApplicationRead])
def committee_enrollment_resolution_queue(db: DbSession, season_id: UUID | None = None) -> list[ApplicationRead]:
    rows = applications_service.list_applications_awaiting_committee_enrollment_resolution(db, season_id=season_id)
    return [ApplicationRead.model_validate(a) for a in rows]


@router.get("/exports/semester-schedule")
def download_semester_schedule_workbook(
    db: DbSession,
    season_id: UUID | None = Query(default=None, description="Limit export to one season; omit for all seasons."),
) -> StreamingResponse:
    data, filename = export_announced_semester_schedule_workbook(db, season_id=season_id)
    return StreamingResponse(
        BytesIO(data),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/{application_id}", response_model=ApplicationRead)
def get_application(db: DbSession, application_id: UUID) -> ApplicationRead:
    application = applications_service.get_application_or_raise(db, application_id)
    return ApplicationRead.model_validate(application)


@router.get("/{application_id}/aggregate", response_model=ApplicationAggregate)
def get_application_aggregate(db: DbSession, application_id: UUID) -> ApplicationAggregate:
    return applications_service.get_application_aggregate(db, application_id)


@router.patch("/{application_id}", response_model=ApplicationRead)
def update_application(db: DbSession, application_id: UUID, body: ApplicationUpdate) -> ApplicationRead:
    application = applications_service.update_application(db, application_id, body)
    return ApplicationRead.model_validate(application)


@router.post("/{application_id}/documents", response_model=ApplicationDocumentRead)
async def upload_document(
    db: DbSession,
    settings: SettingsDep,
    application_id: UUID,
    doc_type: DocType = Form(...),
    file: UploadFile = File(...),
) -> ApplicationDocumentRead:
    data = await file.read()
    document = documents_service.add_or_replace_document(
        db,
        settings,
        application_id,
        doc_type,
        original_filename=file.filename or "upload.pdf",
        mime_type=file.content_type or "application/octet-stream",
        data=data,
    )
    return ApplicationDocumentRead.model_validate(document)


@router.post("/{application_id}/actions/submit", response_model=SubmitResult)
def submit_application(
    db: DbSession,
    application_id: UUID,
    body: SubmitApplicationBody | None = Body(default=None),
) -> SubmitResult:
    actor = body.actor.strip() if body else "admin"
    application, intake = run_submit_intake_pipeline(db, application_id, actor=actor)
    return SubmitResult(application=ApplicationRead.model_validate(application), intake=intake)


@router.post("/{application_id}/actions/committee-confirm", response_model=ApplicationRead)
def committee_confirm(
    db: DbSession, application_id: UUID, body: CommitteeConfirmBody
) -> ApplicationRead:
    application = confirm_committee_decision(db, application_id, body)
    return ApplicationRead.model_validate(application)


@router.post("/{application_id}/actions/authorize-enrollment", response_model=ApplicationRead)
def authorize_enrollment(db: DbSession, application_id: UUID, body: AuthorizeEnrollmentBody) -> ApplicationRead:
    application = authorize_enrollment_after_review(db, application_id, body)
    return ApplicationRead.model_validate(application)


@router.post("/{application_id}/actions/open-enrollment", response_model=ApplicationRead)
def open_enrollment_action(
    db: DbSession, application_id: UUID, body: OpenEnrollmentBody
) -> ApplicationRead:
    application = open_enrollment(db, application_id, body)
    return ApplicationRead.model_validate(application)


@router.post("/{application_id}/actions/close-enrollment", response_model=ApplicationRead)
def close_enrollment_action(
    db: DbSession, application_id: UUID, body: CloseEnrollmentBody
) -> ApplicationRead:
    application = close_enrollment(db, application_id, body)
    return ApplicationRead.model_validate(application)


@router.post("/{application_id}/actions/set-enrollment-count", response_model=ApplicationRead)
def set_enrollment_count_action(
    db: DbSession, application_id: UUID, body: SetEnrollmentCountBody
) -> ApplicationRead:
    application = set_enrollment_count(db, application_id, body)
    return ApplicationRead.model_validate(application)


@router.post("/{application_id}/actions/run-enrollment-decision", response_model=EnrollmentDecisionRunResult)
def run_enrollment_decision_action(
    db: DbSession,
    application_id: UUID,
    body: RunEnrollmentDecisionBody | None = Body(default=None),
) -> EnrollmentDecisionRunResult:
    actor = body.actor.strip() if body else "admin"
    return run_enrollment_decision(db, application_id, actor=actor)


@router.post("/{application_id}/actions/confirm-enrollment-recommendation", response_model=ApplicationRead)
def confirm_enrollment_recommendation_action(
    db: DbSession, application_id: UUID, body: ConfirmEnrollmentRecommendationBody
) -> ApplicationRead:
    application = confirm_enrollment_recommendation(db, application_id, body)
    return ApplicationRead.model_validate(application)


@router.post("/{application_id}/actions/resolve-committee-enrollment", response_model=ApplicationRead)
def resolve_committee_enrollment_action(
    db: DbSession, application_id: UUID, body: ResolveCommitteeEnrollmentBody
) -> ApplicationRead:
    application = resolve_committee_enrollment(db, application_id, body)
    return ApplicationRead.model_validate(application)


@router.post("/{application_id}/actions/cancel-operational", response_model=ApplicationRead)
def cancel_operational_action(
    db: DbSession, application_id: UUID, body: CancelOperationalBody
) -> ApplicationRead:
    application = cancel_operational(db, application_id, body)
    return ApplicationRead.model_validate(application)


@router.post("/{application_id}/actions/generate-documents", response_model=GeneratedDocumentsBundleResult)
def generate_documents_action(
    db: DbSession, application_id: UUID, body: GenerateDocumentsBody
) -> GeneratedDocumentsBundleResult:
    return generate_documents(db, application_id, body)


@router.post("/{application_id}/actions/publish-announcement", response_model=ApplicationRead)
def publish_announcement_action(
    db: DbSession, application_id: UUID, body: PublishAnnouncementBody
) -> ApplicationRead:
    application = publish_announcement(db, application_id, body)
    return ApplicationRead.model_validate(application)
