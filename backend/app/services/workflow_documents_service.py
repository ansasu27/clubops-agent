from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.enums import DocType, EnrollmentHumanResolution, WorkflowEventType, WorkflowState
from app.core.exceptions import AppError
from app.models.club_application import ClubApplication
from app.models.generated_document import GeneratedDocument
from app.models.workflow_event import WorkflowEvent
from app.schemas.applications import ApplicationRead, GeneratedDocumentsBundleResult
from app.schemas.workflow_actions import GenerateDocumentsBody, PublishAnnouncementBody
from app.services.documents.document_agent import GENERATED_SLICE_DOC_TYPES, build_generated_document_bundle
from app.services.documents.renderer import RENDERER_VERSION
from app.services.workflow_state_utils import parse_workflow_state


def _next_generated_version(db: Session, application_id: UUID, doc_type: DocType) -> int:
    current = db.scalar(
        select(func.max(GeneratedDocument.version)).where(
            GeneratedDocument.application_id == application_id,
            GeneratedDocument.doc_type == doc_type.value,
        )
    )
    return 1 if current is None else int(current) + 1


def generate_documents(
    db: Session, application_id: UUID, body: GenerateDocumentsBody
) -> GeneratedDocumentsBundleResult:
    """
    Append one new version per generated doc type (brochure, announcement, teacher email).

    Allowed while the application is `DECISION_CONFIRMED` or `ANNOUNCED` so staff can refresh
    copy before or after the publish milestone.
    """
    with db.begin():
        application = db.get(ClubApplication, application_id)
        if application is None:
            raise AppError("NOT_FOUND", "Application not found.", status_code=404)

        current = parse_workflow_state(application.workflow_state)
        if current not in (WorkflowState.DECISION_CONFIRMED, WorkflowState.ANNOUNCED):
            raise AppError(
                "ILLEGAL_TRANSITION",
                "Document generation is only allowed in DECISION_CONFIRMED or ANNOUNCED.",
                status_code=409,
                details={"from_state": application.workflow_state},
            )

        actor = body.confirmation.acknowledged_by
        polish_requested = bool(body.polish_with_llm)

        bundle = build_generated_document_bundle(db, application, polish_requested=polish_requested)
        created_ids: dict[DocType, UUID] = {}
        for doc_type in GENERATED_SLICE_DOC_TYPES:
            draft = bundle[doc_type]
            version = _next_generated_version(db, application.id, doc_type)
            row = GeneratedDocument(
                application_id=application.id,
                doc_type=doc_type.value,
                version=version,
                title=draft.title,
                body_markdown=draft.body_markdown,
                body_markdown_polished=draft.body_markdown_polished,
                renderer_version=RENDERER_VERSION,
                llm_polish=draft.llm_polish,
            )
            db.add(row)
            db.flush()
            created_ids[doc_type] = row.id

        db.add(
            WorkflowEvent(
                application_id=application.id,
                from_state=application.workflow_state,
                to_state=application.workflow_state,
                event_type=WorkflowEventType.GENERATE_DOCUMENTS.value,
                actor=actor,
                payload_json={
                    "confirmation": {
                        "acknowledged": body.confirmation.acknowledged,
                        "acknowledged_by": body.confirmation.acknowledged_by,
                    },
                    "polish_with_llm": polish_requested,
                    "created_document_ids": {k.value: str(v) for k, v in created_ids.items()},
                },
            )
        )
        db.flush()

        return GeneratedDocumentsBundleResult(
            application=ApplicationRead.model_validate(application),
            created_document_ids=created_ids,
        )


def publish_announcement(db: Session, application_id: UUID, body: PublishAnnouncementBody) -> ClubApplication:
    """
    Human-confirmed publish after `DECISION_CONFIRMED`.

    **State semantics (explicit):**
    - `workflow_state == DECISION_CONFIRMED` records that a human confirmed the enrollment phase;
      the **go / cancel outcome** is always `enrollment_decision_resolved`, not the workflow label.
    - After publish:
      - `enrollment_decision_resolved == OPEN` → transition to **`ANNOUNCED`** (offering is live).
      - `enrollment_decision_resolved == CANCEL` → transition to **`CANCELLED`** (operational
        terminal — the cancellation notice was published; we do **not** use `ANNOUNCED` for cancel).
    """
    with db.begin():
        application = db.get(ClubApplication, application_id)
        if application is None:
            raise AppError("NOT_FOUND", "Application not found.", status_code=404)

        current = parse_workflow_state(application.workflow_state)
        if current != WorkflowState.DECISION_CONFIRMED:
            raise AppError(
                "ILLEGAL_TRANSITION",
                "Publish announcement is only allowed from DECISION_CONFIRMED.",
                status_code=409,
                details={"from_state": application.workflow_state},
            )

        resolved = application.enrollment_decision_resolved
        if resolved is None:
            raise AppError(
                "MISSING_RESOLUTION",
                "Cannot publish: enrollment_decision_resolved is not set.",
                status_code=409,
            )

        try:
            resolution = EnrollmentHumanResolution(resolved)
        except ValueError as exc:
            raise AppError(
                "INVALID_RESOLUTION",
                "Cannot publish: unrecognized enrollment_decision_resolved value.",
                status_code=500,
                details={"enrollment_decision_resolved": resolved},
            ) from exc

        actor = body.confirmation.acknowledged_by
        now = datetime.now(timezone.utc)
        previous = application.workflow_state

        if resolution == EnrollmentHumanResolution.OPEN:
            application.workflow_state = str(WorkflowState.ANNOUNCED)
            to_state = WorkflowState.ANNOUNCED
        elif resolution == EnrollmentHumanResolution.CANCEL:
            application.workflow_state = str(WorkflowState.CANCELLED)
            to_state = WorkflowState.CANCELLED
        else:
            raise AppError(
                "INVALID_RESOLUTION",
                "Publish is only defined for OPEN or CANCEL resolutions.",
                status_code=409,
                details={"enrollment_decision_resolved": resolution.value},
            )

        application.announcement_published_at = now
        application.announcement_published_by = actor

        db.add(
            WorkflowEvent(
                application_id=application.id,
                from_state=previous,
                to_state=str(to_state),
                event_type=WorkflowEventType.PUBLISH_ANNOUNCEMENT.value,
                actor=actor,
                payload_json={
                    "enrollment_decision_resolved": resolution.value,
                    "confirmation": {
                        "acknowledged": body.confirmation.acknowledged,
                        "acknowledged_by": body.confirmation.acknowledged_by,
                    },
                },
            )
        )
        db.flush()
        return application
