import os
from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.enums import DocType, WorkflowState
from app.core.exceptions import AppError
from app.models.application_document import ApplicationDocument
from app.models.club_application import ClubApplication
from app.services.storage.local_files import build_object_path, delete_file_quietly
from app.services.workflow_state_utils import parse_workflow_state


ALLOWED_UPLOAD_DOC_TYPES: set[DocType] = {
    DocType.SYLLABUS_PDF,
    DocType.DEGREE_CERTIFICATE_PDF,
    DocType.SAFETY_PLAN_PDF,
}


def add_or_replace_document(
    db: Session,
    settings: Settings,
    application_id: UUID,
    doc_type: DocType,
    *,
    original_filename: str,
    mime_type: str,
    data: bytes,
) -> ApplicationDocument:
    """
    Upload or replace a required document for an application.

    Replace semantics (MVP tradeoffs):
    - The DB row update/insert happens inside an explicit SQLAlchemy transaction (`session.begin()`).
    - The bytes are written to a new object path **inside that same transaction** (MVP simplicity).
    - The previous file (if any) is deleted **only after** the DB transaction commits successfully.

    Failure / orphan tradeoffs:
    - If the DB transaction fails **after** the new file was written, the new file can remain on disk
      as an **orphan** (no DB row points to it). MVP-acceptable; production would add a sweeper/outbox.
    - If the process crashes **after commit** but before deleting the old file, the old file may
      become an orphan. MVP-acceptable.
    """
    if doc_type not in ALLOWED_UPLOAD_DOC_TYPES:
        raise AppError(
            "INVALID_DOC_TYPE",
            "Unsupported doc_type for upload.",
            status_code=400,
            details={"allowed": sorted(dt.value for dt in ALLOWED_UPLOAD_DOC_TYPES)},
        )

    if len(data) > settings.max_upload_bytes:
        raise AppError(
            "FILE_TOO_LARGE",
            "Uploaded file exceeds configured max_upload_bytes.",
            status_code=413,
            details={"max_upload_bytes": settings.max_upload_bytes},
        )

    if mime_type != "application/pdf":
        raise AppError(
            "INVALID_MIME",
            "Only application/pdf uploads are supported in the MVP.",
            status_code=415,
            details={"mime_type": mime_type},
        )

    safe_name = os.path.basename(original_filename) or "upload.pdf"

    old_path: str | None = None
    new_path: str | None = None
    doc: ApplicationDocument | None = None

    try:
        with db.begin():
            application = db.get(ClubApplication, application_id)
            if application is None:
                raise AppError("NOT_FOUND", "Application not found.", status_code=404)

            current_state = parse_workflow_state(application.workflow_state)
            if current_state not in (WorkflowState.DRAFT, WorkflowState.INCOMPLETE):
                raise AppError(
                    "INVALID_STATE_FOR_UPLOAD",
                    "Documents can only be uploaded while the application is in DRAFT or INCOMPLETE.",
                    status_code=409,
                    details={"workflow_state": application.workflow_state},
                )

            existing = db.scalar(
                select(ApplicationDocument).where(
                    ApplicationDocument.application_id == application_id,
                    ApplicationDocument.doc_type == doc_type.value,
                )
            )
            if existing is not None:
                old_path = existing.storage_path

            object_path = build_object_path(settings, application_id, doc_type.value)
            object_path.parent.mkdir(parents=True, exist_ok=True)
            object_path.write_bytes(data)
            new_path = str(object_path)

            now = datetime.now(timezone.utc)
            if existing is not None:
                existing.original_filename = safe_name
                existing.storage_path = new_path
                existing.mime_type = mime_type
                existing.size_bytes = len(data)
                existing.uploaded_at = now
                db.flush()
                doc = existing
            else:
                doc = ApplicationDocument(
                    application_id=application_id,
                    doc_type=doc_type.value,
                    original_filename=safe_name,
                    storage_path=new_path,
                    mime_type=mime_type,
                    size_bytes=len(data),
                    uploaded_at=now,
                )
                db.add(doc)
                db.flush()
    except AppError:
        if new_path:
            delete_file_quietly(new_path)
        raise
    except Exception:
        if new_path:
            delete_file_quietly(new_path)
        raise

    assert doc is not None

    if old_path and new_path and old_path != new_path:
        delete_file_quietly(old_path)

    return doc
