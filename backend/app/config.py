import os
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # App
    APP_NAME: str = "TalentInsight"
    DEBUG: bool = True
    SECRET_KEY: str = "change-me-to-a-random-secret-key"

    # Database
    # Dev (SQLite):   sqlite+aiosqlite:///./talentinsight.db
    # Prod (Postgres): postgresql+asyncpg://postgres:postgres@localhost:5432/talentinsight
    DATABASE_URL: str = "sqlite+aiosqlite:///./talentinsight.db"
    # Sync URL for Alembic migrations
    @property
    def DATABASE_URL_SYNC(self) -> str:
        """Return the synchronous equivalent of DATABASE_URL for Alembic."""
        if self.DATABASE_URL.startswith("postgresql+asyncpg"):
            return self.DATABASE_URL.replace("postgresql+asyncpg", "postgresql+psycopg2")
        elif self.DATABASE_URL.startswith("sqlite+aiosqlite"):
            return self.DATABASE_URL.replace("sqlite+aiosqlite", "sqlite")
        return self.DATABASE_URL

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # JWT
    JWT_SECRET_KEY: str = "change-me-jwt-secret"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    # DeepSeek
    DEEPSEEK_API_KEY: str = "sk-8149352081f44f3bac56a659556e05ef"
    DEEPSEEK_BASE_URL: str = "https://api.deepseek.com/anthropic"
    DEEPSEEK_MODEL: str = "DeepSeek-V4-pro"

    # Dify
    DIFY_API_KEY: Optional[str] = None
    DIFY_BASE_URL: Optional[str] = None

    # NL2SQL
    NL2SQL_API_URL: Optional[str] = None
    NL2SQL_API_KEY: Optional[str] = None

    # MinIO
    MINIO_ENDPOINT: str = "localhost:9000"
    MINIO_ACCESS_KEY: str = "minioadmin"
    MINIO_SECRET_KEY: str = "minioadmin"
    MINIO_BUCKET: str = "talentinsight-files"
    MINIO_SECURE: bool = False

    # Celery
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
