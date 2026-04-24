from __future__ import annotations

from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined

from app.core.enums import DocType

_TEMPLATE_DIR = Path(__file__).resolve().parent / "templates"
_ENV = Environment(
    loader=FileSystemLoader(str(_TEMPLATE_DIR)),
    autoescape=False,
    undefined=StrictUndefined,
    trim_blocks=True,
    lstrip_blocks=True,
)

_TEMPLATE_FILES: dict[DocType, str] = {
    DocType.BROCHURE: "brochure.md.j2",
    DocType.ANNOUNCEMENT: "announcement.md.j2",
    DocType.TEACHER_STATUS_EMAIL: "teacher_status_email.md.j2",
}

RENDERER_VERSION = "jinja-md/1.0.0"


def render_document(doc_type: DocType, context: dict[str, object]) -> tuple[str, str]:
    """
    Render a single document type to (title, body_markdown).

    Templates live under `app/services/documents/templates/` as `.md.j2` files.
    """
    template_name = _TEMPLATE_FILES[doc_type]
    template = _ENV.get_template(template_name)
    rendered = template.render(**context)
    lines = rendered.strip().splitlines()
    title = str(context.get("club_name") or "Club")
    if lines and lines[0].startswith("# "):
        title = lines[0][2:].strip()
        body = "\n".join(lines[1:]).lstrip()
    else:
        body = rendered.strip()
    return title, body
