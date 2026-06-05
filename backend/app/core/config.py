"""Application settings loaded from environment variables."""

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration settings."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Network Health Checker API"
    app_version: str = "1.0.0"
    api_prefix: str = "/api/v1"
    environment: str = Field(default="dev")
    default_timeout_seconds: float = Field(default=5.0, ge=0.5, le=30.0)


settings = Settings()
