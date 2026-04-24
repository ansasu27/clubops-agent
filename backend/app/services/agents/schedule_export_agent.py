from __future__ import annotations

import re
from dataclasses import dataclass
from io import BytesIO
from typing import Iterable

from openpyxl import Workbook
from openpyxl.worksheet.worksheet import Worksheet

from app.core.weekday import CANONICAL_WEEKDAY_ORDER, canonical_weekday

HEADER: tuple[str, ...] = (
    "class_day_of_week",
    "proposed_club_name",
    "teacher_name",
    "room_or_location_text",
    "class_time_text",
    "calculated_fee_amount",
    "minimum_required_students",
    "course_outline",
    "required_materials",
)


@dataclass(frozen=True, slots=True)
class ScheduleExportRow:
    class_day_of_week: str
    proposed_club_name: str
    teacher_name: str
    room_or_location_text: str
    class_time_text: str
    calculated_fee_amount: int | None
    minimum_required_students: int | None
    course_outline: str | None
    required_materials: str | None


def _sheet_title(day: str) -> str:
    """Excel worksheet title: max 31 chars, no []:*?/\\"""
    safe = re.sub(r"[\[\]:*?/\\]", "_", day)[:31]
    return safe or "Day"


def _write_rows(ws: Worksheet, rows: Iterable[ScheduleExportRow]) -> None:
    ws.append(list(HEADER))
    for r in rows:
        ws.append(
            [
                r.class_day_of_week,
                r.proposed_club_name,
                r.teacher_name,
                r.room_or_location_text,
                r.class_time_text,
                r.calculated_fee_amount,
                r.minimum_required_students,
                r.course_outline or "",
                r.required_materials or "",
            ]
        )


def build_schedule_workbook_bytes(rows_by_weekday: dict[str, list[ScheduleExportRow]]) -> bytes:
    """
    Deterministic XLSX: one worksheet per canonical weekday, only for days with rows.
    Rows within each sheet are expected to be sorted by class_time_text (plain string, case-insensitive).
    """
    if not rows_by_weekday:
        raise ValueError("rows_by_weekday must not be empty")

    ordered_days = [d for d in CANONICAL_WEEKDAY_ORDER if d in rows_by_weekday and rows_by_weekday[d]]
    if not ordered_days:
        raise ValueError("no weekdays with rows")

    wb = Workbook()
    first = True
    for day in ordered_days:
        rows = rows_by_weekday[day]
        if first:
            ws = wb.active
            ws.title = _sheet_title(day)
            first = False
        else:
            ws = wb.create_sheet(_sheet_title(day))
        _write_rows(ws, rows)

    buf = BytesIO()
    wb.save(buf)
    return buf.getvalue()


__all__ = [
    "HEADER",
    "ScheduleExportRow",
    "build_schedule_workbook_bytes",
    "canonical_weekday",
]
