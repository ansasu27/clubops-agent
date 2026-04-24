"""
Deterministic "Document Agent": builds markdown artifacts from Jinja templates + application context.

Rendering is intentionally separate from workflow transitions; orchestrators compose both inside
their own transaction boundaries when needed.
"""

from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.core.enums import DocType
from app.models.club_application import ClubApplication
from app.services.documents.context import build_document_render_context
from app.services.documents.polish import maybe_polish_markdown
from app.services.documents.renderer import render_document


GENERATED_SLICE_DOC_TYPES: tuple[DocType, ...] = (
    DocType.BROCHURE,
    DocType.ANNOUNCEMENT,
    DocType.TEACHER_STATUS_EMAIL,
)


@dataclass(frozen=True, slots=True)
class GeneratedDocumentDraft:
    title: str
    body_markdown: str
    body_markdown_polished: str | None
    llm_polish: bool


def build_generated_document_bundle(
    db: Session,
    application: ClubApplication,
    *,
    polish_requested: bool,
) -> dict[DocType, GeneratedDocumentDraft]:
    """
    For each slice-5 doc type, build rows to persist into `generated_documents`.

    When `polish_requested` is false, `body_markdown_polished` is left **null** in the draft (DB
    stores only the deterministic template output in `body_markdown`). When true, the polished
    column is populated (today identical to `body_markdown` — see `maybe_polish_markdown`).
    """
    context = build_document_render_context(db, application)
    out: dict[DocType, GeneratedDocumentDraft] = {}
    for doc_type in GENERATED_SLICE_DOC_TYPES:
        title, body = render_document(doc_type, context)
        polished = maybe_polish_markdown(body, polish_requested=polish_requested)
        out[doc_type] = GeneratedDocumentDraft(
            title=title,
            body_markdown=body,
            body_markdown_polished=polished if polish_requested else None,
            llm_polish=polish_requested,
        )
    return out
