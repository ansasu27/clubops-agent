"""
Canonical weekday strings for scheduling and exports.

All persisted `class_day_of_week` values should match `CANONICAL_WEEKDAY_ORDER` entries
(Monday–Sunday) so grouping and Excel sheet names stay stable.
"""

from __future__ import annotations

CANONICAL_WEEKDAY_ORDER: tuple[str, ...] = (
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
)

# First three letters of English weekday names (lowercase) → canonical label
_PREFIX3_TO_CANONICAL: dict[str, str] = {
    "mon": "Monday",
    "tue": "Tuesday",
    "wed": "Wednesday",
    "thu": "Thursday",
    "fri": "Friday",
    "sat": "Saturday",
    "sun": "Sunday",
}


def canonical_weekday(raw: str | None) -> str | None:
    """
    Map free text to a canonical weekday, or None if unrecognized.

    Accepts full names (any casing, extra spaces) or common 3-letter prefixes (Mon, tue, …).
    No clock-time parsing — weekday only.
    """
    if raw is None:
        return None
    collapsed = " ".join(raw.split()).strip()
    if not collapsed:
        return None
    key = collapsed.lower()
    for w in CANONICAL_WEEKDAY_ORDER:
        if w.lower() == key:
            return w
    if len(key) >= 3:
        prefix = key[:3]
        if prefix in _PREFIX3_TO_CANONICAL:
            return _PREFIX3_TO_CANONICAL[prefix]
    return None
