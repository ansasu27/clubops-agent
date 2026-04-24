from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.core.enums import DocType


class GeneratedDocumentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    application_id: UUID
    doc_type: DocType
    version: int
    title: str
    body_markdown: str
    body_markdown_polished: str | None
    renderer_version: str
    llm_polish: bool
    created_at: datetime
