"""Application settings loaded from environment variables (and the repo-root .env file)."""

import os
from pathlib import Path

from dotenv import load_dotenv

REPO_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(REPO_ROOT / ".env")

DEFAULT_GEMINI_MODEL = "gemini-3.5-flash-lite"
DEFAULT_DATABASE_PATH = REPO_ROOT / "backend" / "data" / "analyses.db"
DEFAULT_CORS_ORIGINS = "http://localhost:5173,http://127.0.0.1:5173"


def get_gemini_api_key() -> str | None:
    return os.getenv("GEMINI_API_KEY") or None


def get_gemini_model() -> str:
    return os.getenv("GEMINI_MODEL") or DEFAULT_GEMINI_MODEL


def get_database_path() -> Path:
    """Return the SQLite file path; a relative DATABASE_PATH counts from the repo root."""
    raw = os.getenv("DATABASE_PATH")
    return REPO_ROOT / raw if raw else DEFAULT_DATABASE_PATH


def get_cors_origins() -> list[str]:
    raw = os.getenv("CORS_ORIGINS") or DEFAULT_CORS_ORIGINS
    return [origin.strip() for origin in raw.split(",") if origin.strip()]
