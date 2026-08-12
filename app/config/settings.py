import os
from dataclasses import dataclass

from dotenv import load_dotenv


load_dotenv()


@dataclass(frozen=True)
class Settings:
    """Application configuration loaded from environment variables."""

    app_name: str = os.getenv("APP_NAME", "ElectroAssist")
    openai_api_key: str | None = os.getenv("OPENAI_API_KEY") or None
    database_path: str = os.getenv(
        "DATABASE_PATH",
        "data/electroassist.db",
    )
    log_file: str = os.getenv(
        "LOG_FILE",
        "logs/electroassist.log",
    )


settings = Settings()