from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Database
    DATABASE_URL: str

    # Application
    SECRET_KEY: str = "dev-secret-key-change-me"
    DEBUG: bool = False
    ENVIRONMENT: str = "development"

    # FastF1
    FASTF1_CACHE_DIR: str = "./data/cache"

    # Data range
    DATA_START_YEAR_STANDINGS: int = 2000
    DATA_START_YEAR_TELEMETRY: int = 2018
    DATA_END_YEAR: int = 2025

    # CORS — comma-separated list of allowed origins
    CORS_ORIGINS: list[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]

    model_config = SettingsConfigDict(
        env_file=str(Path(__file__).resolve().parent.parent.parent / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
