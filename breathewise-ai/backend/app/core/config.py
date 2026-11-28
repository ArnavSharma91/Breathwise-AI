"""Centralized application configuration using Pydantic Settings."""

from functools import lru_cache
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed configuration loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    APP_NAME: str = "BreatheWise AI API"
    APP_ENV: Literal["development", "test", "production"] = "development"
    DEBUG: bool = False
    API_PREFIX: str = "/api"

    # Security & CORS
    SESSION_SECRET: str = Field(
        default="dev-only-breathewise-local-secret-change-in-production-32chars",
        min_length=32,
    )
    AUTH_MODE: Literal["local_demo", "firebase"] = "local_demo"
    ALLOWED_ORIGINS: str = "http://localhost:3000,http://127.0.0.1:3000"
    MAX_REQUEST_BYTES: int = 65_536

    # Rate Limiting
    AI_RATE_LIMIT_REQUESTS: int = 15
    AI_RATE_LIMIT_WINDOW_SECONDS: int = 60

    # Gemini
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-4-hydrogen"
    GEMINI_TIMEOUT_SECONDS: float = 25.0

    # Environmental Data
    OPENAQ_API_KEY: str = ""
    OPENAQ_BASE_URL: str = "https://api.openaq.org/v3"
    WEATHER_BASE_URL: str = "https://api.open-meteo.com/v1"
    WEATHER_GEOCODE_URL: str = "https://geocoding-api.open-meteo.com/v1"
    ENV_CACHE_TTL_SECONDS: int = 600
    ENV_MAX_FRESHNESS_SECONDS: int = 1800
    EXTERNAL_API_TIMEOUT_SECONDS: float = 10.0

    # Demo / Offline behavior
    DEMO_MODE_DEFAULT: bool = False
    AI_FALLBACK_ON_MISSING_KEY: bool = True

    # Repository / Firebase
    REPOSITORY_MODE: Literal["mock", "firestore"] = "mock"
    FIREBASE_PROJECT_ID: str = ""
    FIREBASE_CREDENTIALS_PATH: str = ""
    FIREBASE_CREDENTIALS_JSON: str = ""

    @field_validator("ALLOWED_ORIGINS")
    @classmethod
    def validate_origins(cls, value: str) -> str:
        origins = [o.strip() for o in value.split(",") if o.strip()]
        if not origins:
            raise ValueError("ALLOWED_ORIGINS must specify at least one origin.")
        return value

    @property
    def cors_origins(self) -> list[str]:
        return [o.strip() for o in self.ALLOWED_ORIGINS.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    """Return cached settings instance."""
    return Settings()
