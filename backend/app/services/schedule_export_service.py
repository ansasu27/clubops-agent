from __future__ import annotations

from collections import defaultdict
from datetime import date
from uuid import UUID

from sqlalchemy.orm import Session

from app.core.exceptions import AppError
from app.core.weekday import canonical_weekday
from app.services.agents.schedule_export_agent import (
    ScheduleExportRow,
    build_schedule_workbook_bytes,
)
from app.services import applications_service


def export_announced_semester_schedule_workbook(
    db: Session, *, season_id: UUID | None
) -> tuple[bytes, str]:
    """
    Build an Excel workbook of ANNOUNCED club rows suitable for a semester schedule.

    Excludes applications without a recognizable weekday (export is per weekday sheet).
    """
    applications = applications_service.list_announced_applications(db, season_id=season_id)
    rows_by_day: dict[str, list[ScheduleExportRow]] = defaultdict(list)

    for a in applications:
        canon = canonical_weekday(a.class_day_of_week)
        if canon is None:
            continue
        rows_by_day[canon].append(
            ScheduleExportRow(
                class_day_of_week=canon,
                proposed_club_name=a.proposed_club_name,
                teacher_name=a.teacher_name,
                room_or_location_text=a.room_or_location_text,
                class_time_text=(a.class_time_text or "").strip(),
                calculated_fee_amount=a.calculated_fee_amount,
                minimum_required_students=a.minimum_required_students,
                course_outline=a.course_outline,
                required_materials=a.required_materials,
            )
        )

    if not rows_by_day:
        raise AppError(
            "NO_EXPORT_ROWS",
            "No announced clubs with a recognized class day were found for this export. "
            "Announcements must be in ANNOUNCED state and include a weekday (for example, Monday).",
            status_code=404,
            details={"season_id": str(season_id) if season_id is not None else None},
        )

    for day in list(rows_by_day.keys()):
        rows_by_day[day].sort(key=lambda r: (r.class_time_text or "").lower())

    content = build_schedule_workbook_bytes(dict(rows_by_day))
    slug = str(season_id) if season_id is not None else "all-seasons"
    today = date.today().isoformat()
    filename = f"club_semester_schedule_{slug}_{today}.xlsx"
    return content, filename
