from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.club_application import ClubApplication
from app.models.review_summary import ReviewSummary
from app.models.season import Season


def build_document_render_context(db: Session, application: ClubApplication) -> dict[str, object]:
    """
    Normalized dict passed into Jinja templates for deterministic document generation.

    Callers must supply an active SQLAlchemy session (read-only queries are fine).
    """
    season = db.get(Season, application.season_id)
    season_label = season.label if season is not None else "Unknown season"

    review_headline: str | None = None
    if application.latest_review_summary_version is not None:
        review = db.scalar(
            select(ReviewSummary).where(
                ReviewSummary.application_id == application.id,
                ReviewSummary.version == application.latest_review_summary_version,
            )
        )
        if review is not None and isinstance(review.structured_json, dict):
            headline = review.structured_json.get("headline")
            review_headline = str(headline) if headline is not None else None

    eff_fee = application.fee_amount
    if eff_fee is None:
        eff_fee = application.calculated_fee_amount
    eff_target = application.target_size
    if eff_target is None:
        eff_target = application.minimum_required_students

    return {
        "club_name": application.proposed_club_name,
        "teacher_name": application.teacher_name,
        "teacher_email": application.teacher_email,
        "season_label": season_label,
        "meeting_schedule": application.meeting_schedule_text,
        "room_location": application.room_or_location_text,
        "start_date": application.start_date.isoformat(),
        "end_date": application.end_date.isoformat(),
        "fee_amount": eff_fee,
        "target_size": eff_target,
        "enrollment_count": application.enrollment_count,
        "workflow_state": application.workflow_state,
        "enrollment_decision_resolved": application.enrollment_decision_resolved,
        "committee_decision": application.committee_decision,
        "review_headline": review_headline,
    }
