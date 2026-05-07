from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    youtube_api_key: str = Field(default="", alias="YOUTUBE_API_KEY")
    openai_api_key: str = Field(default="", alias="OPENAI_API_KEY")
    sqlite_path: str = Field(default="./data/autokey.db", alias="AUTOKEY_SQLITE_PATH")
    database_url: str = Field(default="", alias="AUTOKEY_DATABASE_URL")
    async_database_url: str = Field(default="", alias="AUTOKEY_ASYNC_DATABASE_URL")
    keyword_model: str = Field(default="gpt-4o-mini", alias="AUTOKEY_KEYWORD_MODEL")

    log_level: str = Field(default="INFO", alias="AUTOKEY_LOG_LEVEL")
    cache_ttl_seconds: int = Field(default=600, alias="AUTOKEY_CACHE_TTL_SECONDS")
    youtube_retry_attempts: int = Field(default=5, alias="AUTOKEY_YOUTUBE_RETRY_ATTEMPTS")
    youtube_retry_base_seconds: float = Field(default=1.0, alias="AUTOKEY_YOUTUBE_RETRY_BASE_SECONDS")
    youtube_daily_quota: int = Field(default=10000, alias="AUTOKEY_YOUTUBE_DAILY_QUOTA")
    youtube_quota_warn_ratio: float = Field(default=0.85, alias="AUTOKEY_YOUTUBE_QUOTA_WARN_RATIO")
    recommendation_profile: str = Field(default="balanced", alias="AUTOKEY_REC_PROFILE")
    db_pool_size: int = Field(default=10, alias="AUTOKEY_DB_POOL_SIZE")
    db_max_overflow: int = Field(default=20, alias="AUTOKEY_DB_MAX_OVERFLOW")
    db_pool_timeout: int = Field(default=30, alias="AUTOKEY_DB_POOL_TIMEOUT")
    db_pool_recycle: int = Field(default=1800, alias="AUTOKEY_DB_POOL_RECYCLE")
    redis_url: str = Field(default="redis://localhost:6379/0", alias="AUTOKEY_REDIS_URL")
    cache_backend: str = Field(default="memory", alias="AUTOKEY_CACHE_BACKEND")
    app_profile: str = Field(default="dev", alias="AUTOKEY_APP_PROFILE")
    celery_broker_url: str = Field(default="redis://localhost:6379/1", alias="AUTOKEY_CELERY_BROKER_URL")
    celery_result_backend: str = Field(default="redis://localhost:6379/2", alias="AUTOKEY_CELERY_RESULT_BACKEND")
    api_host: str = Field(default="0.0.0.0", alias="AUTOKEY_API_HOST")
    api_port: int = Field(default=8080, alias="AUTOKEY_API_PORT")
    api_base_url: str = Field(default="http://localhost:8080", alias="AUTOKEY_API_BASE_URL")
    otel_enabled: bool = Field(default=False, alias="AUTOKEY_OTEL_ENABLED")
    otel_service_name: str = Field(default="autokey-api", alias="AUTOKEY_OTEL_SERVICE_NAME")

    @property
    def effective_database_url(self) -> str:
        if self.database_url.strip():
            return self.database_url.strip()
        sqlite_abs = Path(self.sqlite_path).expanduser().resolve()
        return f"sqlite:///{sqlite_abs.as_posix()}"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
