from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "ClubOps Agent API"
    database_url: str = "postgresql+psycopg2://clubops:clubops@127.0.0.1:5432/clubops"
    database_echo: bool = False
    upload_dir: str = "./uploads"
    max_upload_bytes: int = 10_485_760


@lru_cache
def get_settings() -> Settings:
    return Settings()
