from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):

    PROJECT_NAME: str = "AI Credit Card Fraud Detection Platform"

    PROJECT_VERSION: str = "1.0.0"

    API_V1_PREFIX: str = "/api/v1"

    DEBUG: bool = False

    DB_HOST: str = Field(...)

    DB_PORT: int = Field(...)

    DB_NAME: str = Field(...)

    DB_USER: str = Field(...)

    DB_PASSWORD: str = Field(...)

    SECRET_KEY: str = Field(...)

    ALGORITHM: str = "HS256"

    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(
        default=30,
        ge=1,
    )

    REFRESH_TOKEN_EXPIRE_DAYS: int = Field(
        default=7,
        ge=1,
    )

    CORS_ORIGINS: list[str] = Field(
        default_factory=lambda: [
            "http://localhost:3000",
            "http://127.0.0.1:3000",
            "http://localhost:5500",
            "http://127.0.0.1:5500",
            "http://localhost:5501",
            "http://127.0.0.1:5501",
            "http://localhost:8000",
            "http://127.0.0.1:8000",
        ]
    )

    UPLOAD_DIRECTORY: str = "uploads"

    REPORT_DIRECTORY: str = "reports"

    LOG_DIRECTORY: str = "storage/logs"

    MODEL_DIRECTORY: str = "ml/models"

    MAX_CSV_FILE_SIZE: int = Field(
        default=10 * 1024 * 1024,
        gt=0,
    )

    SMTP_HOST: str | None = None

    SMTP_PORT: int | None = None

    SMTP_USERNAME: str | None = None

    SMTP_PASSWORD: str | None = None

    SMTP_FROM: str | None = None

    SMS_ENABLED: bool = False

    TWILIO_ACCOUNT_SID: str | None = None

    TWILIO_AUTH_TOKEN: str | None = None

    TWILIO_PHONE_NUMBER: str | None = None

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()