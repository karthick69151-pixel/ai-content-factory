"""
Configuration for AI Content Factory.
Loads environment variables from .env and validates required settings.
"""

import os
import logging
from pathlib import Path
from dotenv import load_dotenv

from .logging_config import app_logger

# Base directory - absolute path to project root
BASE_DIR = Path(__file__).resolve().parent.parent.parent

# Load environment variables from .env file
load_dotenv(BASE_DIR / ".env", override=False)

# Ensure data directories exist
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
(DATA_DIR / "logs").mkdir(parents=True, exist_ok=True)
(DATA_DIR / "audio").mkdir(parents=True, exist_ok=True)
(DATA_DIR / "videos").mkdir(parents=True, exist_ok=True)

# AI Provider settings (provider-independent)
DEFAULT_AI_PROVIDER = os.getenv("DEFAULT_AI_PROVIDER", "gemini")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-flash-latest")
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "anthropic/claude-3.5-sonnet")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o")
AI_GENERATION_TIMEOUT = int(os.getenv("AI_GENERATION_TIMEOUT", "8"))

# Language settings
DEFAULT_LANGUAGES = [l.strip() for l in os.getenv("DEFAULT_LANGUAGES", "en,ta,hi").split(",")]
SUPPORTED_PLATFORMS = [p.strip() for p in os.getenv("SUPPORTED_PLATFORMS", "instagram,youtube").split(",")]

# Security
SECRET_KEY = os.getenv("SECRET_KEY", "change-this-in-production")
ALLOWED_ORIGINS = [o.strip() for o in os.getenv("ALLOWED_ORIGINS", "http://localhost:5173,http://localhost:3000,http://localhost:8000").split(",")]

# Database - use absolute path
DEFAULT_DB_PATH = str(DATA_DIR / "content_factory.db")
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{DEFAULT_DB_PATH}")

# Safety settings
NEVER_PUBLISH_WITHOUT_APPROVAL = os.getenv("NEVER_PUBLISH_WITHOUT_APPROVAL", "true").lower() == "true"
NEVER_OVERWRITE_ORIGINALS = os.getenv("NEVER_OVERWRITE_ORIGINALS", "true").lower() == "true"
REQUIRE_APPROVAL_RENEWAL = os.getenv("REQUIRE_APPROVAL_RENEWAL", "true").lower() == "true"

# Supported content niches
SUPPORTED_NICHES = [
    "technology", "education", "business", "entertainment",
    "science", "lifestyle", "finance",
]


def validate_config() -> list[str]:
    """Validate configuration and return list of warnings/errors."""
    issues = []

    # Check for placeholder API keys
    google_key = os.getenv("GOOGLE_API_KEY", "")
    if not google_key or google_key.startswith("your_") or "your_google_api_key" in google_key:
        issues.append("WARNING: GOOGLE_API_KEY not configured - AI will use placeholder mode")

    if SECRET_KEY == "change-this-in-production":
        issues.append("WARNING: SECRET_KEY is using default value - change for production")

    if DEFAULT_AI_PROVIDER not in ("gemini", "openrouter", "openai"):
        issues.append(f"WARNING: Unknown AI provider '{DEFAULT_AI_PROVIDER}'")

    return issues


# Run validation on import
_config_issues = validate_config()
for issue in _config_issues:
    app_logger.warning(issue)

app_logger.info(f"Configuration loaded - AI Provider: {DEFAULT_AI_PROVIDER}, Model: {GEMINI_MODEL}")
app_logger.info(f"Database path: {DEFAULT_DB_PATH}")


# Settings object for backward compatibility
class Settings:
    DEFAULT_AI_PROVIDER = DEFAULT_AI_PROVIDER
    GEMINI_MODEL = GEMINI_MODEL
    OPENROUTER_MODEL = OPENROUTER_MODEL
    OPENAI_MODEL = OPENAI_MODEL
    AI_GENERATION_TIMEOUT = AI_GENERATION_TIMEOUT
    DEFAULT_LANGUAGES = DEFAULT_LANGUAGES
    SUPPORTED_PLATFORMS = SUPPORTED_PLATFORMS
    SUPPORTED_NICHES = SUPPORTED_NICHES
    SECRET_KEY = SECRET_KEY
    ALLOWED_ORIGINS = ALLOWED_ORIGINS
    DATABASE_URL = DATABASE_URL
    NEVER_PUBLISH_WITHOUT_APPROVAL = NEVER_PUBLISH_WITHOUT_APPROVAL
    NEVER_OVERWRITE_ORIGINALS = NEVER_OVERWRITE_ORIGINALS
    REQUIRE_APPROVAL_RENEWAL = REQUIRE_APPROVAL_RENEWAL


settings = Settings()
