import uuid
from pathlib import Path
from uuid import UUID

from app.core.config import Settings


def ensure_upload_root(settings: Settings) -> Path:
    root = Path(settings.upload_dir).resolve()
    root.mkdir(parents=True, exist_ok=True)
    return root


def build_object_path(settings: Settings, application_id: UUID, doc_type: str) -> Path:
    root = ensure_upload_root(settings)
    safe_doc = doc_type.replace("/", "_").replace("..", "_")
    return root / str(application_id) / f"{safe_doc}_{uuid.uuid4().hex}.pdf"


def delete_file_quietly(path: str) -> None:
    p = Path(path)
    if p.exists():
        p.unlink()
