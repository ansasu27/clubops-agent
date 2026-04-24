from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class SeasonCreate(BaseModel):
    label: str
    starts_on: date | None = None
    ends_on: date | None = None


class SeasonRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    label: str
    starts_on: date | None
    ends_on: date | None
    created_at: datetime
