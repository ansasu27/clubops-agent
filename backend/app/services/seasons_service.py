from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import AppError
from app.models.season import Season
from app.schemas.seasons import SeasonCreate


def create_season(db: Session, body: SeasonCreate) -> Season:
    with db.begin():
        season = Season(label=body.label.strip(), starts_on=body.starts_on, ends_on=body.ends_on)
        db.add(season)
        db.flush()
        return season


def list_seasons(db: Session) -> list[Season]:
    return list(db.scalars(select(Season).order_by(Season.created_at.desc())))


def get_season_or_raise(db: Session, season_id) -> Season:
    season = db.get(Season, season_id)
    if not season:
        raise AppError("NOT_FOUND", "Season not found.", status_code=404)
    return season
