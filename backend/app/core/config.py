"""Application configuration loaded from environment variables (.env)."""
from __future__ import annotations

from functools import lru_cache
from typing import List

from pydantic import AnyUrl, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # App
    ENVIRONMENT: str = "development"
    APP_NAME: str = "eBay Lead Generation Platform"
    API_V1_PREFIX: str = "/api/v1"
    SECRET_KEY: str = "insecure-dev-key-change-me"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    BACKEND_CORS_ORIGINS: List[str] = ["http://localhost:3000"]

    # Database
    DATABASE_URL: str = "sqlite+aiosqlite:///./leadgen.db"

    # Redis / Celery
    REDIS_URL: str = "redis://localhost:6379/0"
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    USE_CELERY: bool = False

    # eBay Developer API
    EBAY_CLIENT_ID: str = ""
    EBAY_CLIENT_SECRET: str = ""
    EBAY_ENV: str = "PRODUCTION"  # PRODUCTION | SANDBOX
    EBAY_MARKETPLACE_ID: str = "EBAY_US"

    # SerpAPI (https://serpapi.com) — used to find seller websites/LinkedIn pages
    SERPAPI_KEY: str = ""

    # OpenAI
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4.1-mini"

    # Rate limiting
    RATE_LIMIT_PER_MINUTE: int = 60

    @field_validator("BACKEND_CORS_ORIGINS", mode="before")
    @classmethod
    def _split_cors(cls, v):
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        return v

    @property
    def ebay_base_url(self) -> str:
        return (
            "https://api.ebay.com"
            if self.EBAY_ENV == "PRODUCTION"
            else "https://api.sandbox.ebay.com"
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
