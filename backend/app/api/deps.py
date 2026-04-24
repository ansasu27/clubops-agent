from typing import Annotated

from fastapi import Depends

from app.core.config import Settings, get_settings
from app.db.session import get_db
from sqlalchemy.orm import Session

DbSession = Annotated[Session, Depends(get_db)]
SettingsDep = Annotated[Settings, Depends(get_settings)]
