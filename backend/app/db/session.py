from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import get_settings

_settings = get_settings()

engine = create_engine(
    _settings.database_url,
    echo=_settings.database_echo,
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
    class_=Session,
    expire_on_commit=False,
)


def get_db() -> Generator[Session, None, None]:
    """
    Request-scoped session.

    Transaction boundaries are owned by command-style service/workflow functions
    (typically `with session.begin(): ...`) so multi-step workflows stay explicit
    and composable.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
