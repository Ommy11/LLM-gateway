from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str
    redis_url: str
    log_level: str = "INFO"
    health_timeout_seconds: float = 2.0


@lru_cache
def get_settings() -> Settings:
    return Settings()