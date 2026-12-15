"""Application settings loader backed by environment variables (.env)."""

import os
from pathlib import Path
from typing import List

from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parent.parent.parent
PROJECT_ROOT = BACKEND_DIR.parent

# Load backend/.env first, fallback to root .env
load_dotenv(BACKEND_DIR / ".env")
load_dotenv(PROJECT_ROOT / ".env")


class Settings:
    """Centralized runtime settings with safe defaults for local development."""

    APP_NAME: str = os.getenv("APP_NAME", "ScamShield AI")
    APP_ENV: str = os.getenv("APP_ENV", "development")
    DEBUG: bool = os.getenv("DEBUG", "true").lower() == "true"

    HOST: str = os.getenv("HOST", "127.0.0.1")
    PORT: int = int(os.getenv("PORT", "8000"))

    CORS_ORIGINS: List[str] = [
        origin.strip()
        for origin in os.getenv(
            "CORS_ORIGINS",
            "http://localhost:5173,http://127.0.0.1:5173",
        ).split(",")
        if origin.strip()
    ]

    MONGODB_URI: str = os.getenv("MONGODB_URI", "mongodb://127.0.0.1:27017")
    MONGODB_DB_NAME: str = os.getenv("MONGODB_DB_NAME", "scamshield_ai")

    JWT_SECRET_KEY: str = os.getenv(
        "JWT_SECRET_KEY",
        "scamshield-dev-secret-change-in-production-64chars-minimum",
    )
    JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(
        os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "1440")
    )

    SEED_DEFAULT_ADMIN: bool = os.getenv("SEED_DEFAULT_ADMIN", "true").lower() == "true"
    DEFAULT_ADMIN_NAME: str = os.getenv("DEFAULT_ADMIN_NAME", "ScamShield Admin")
    DEFAULT_ADMIN_EMAIL: str = os.getenv("DEFAULT_ADMIN_EMAIL", "admin@scamshield.ai")
    DEFAULT_ADMIN_PASSWORD: str = os.getenv(
        "DEFAULT_ADMIN_PASSWORD", "Admin@ScamShield123"
    )

    ML_MODELS_DIR: Path = (
        BACKEND_DIR / os.getenv("ML_MODELS_DIR", "../machine_learning/models")
    ).resolve()
    ML_EVAL_DIR: Path = (PROJECT_ROOT / "machine_learning" / "evaluation").resolve()


settings = Settings()
