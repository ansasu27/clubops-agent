from fastapi import APIRouter

from app.api.deps import DbSession
from app.schemas.seasons import SeasonCreate, SeasonRead
from app.services import seasons_service

router = APIRouter(prefix="/seasons", tags=["seasons"])


@router.post("/", response_model=SeasonRead)
def create_season(db: DbSession, body: SeasonCreate) -> SeasonRead:
    season = seasons_service.create_season(db, body)
    return SeasonRead.model_validate(season)


@router.get("/", response_model=list[SeasonRead])
def list_seasons(db: DbSession) -> list[SeasonRead]:
    seasons = seasons_service.list_seasons(db)
    return [SeasonRead.model_validate(s) for s in seasons]
