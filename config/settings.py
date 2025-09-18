"""
Centralized configuration for the Lexanova project.

- Loads environment variables (optionally via .env if python-dotenv is installed)
- Exposes typed, reusable settings for all modules
- Avoids hardcoding secrets in source files

Usage:
    from config.settings import BOT_TOKEN, OPENWEATHER_API_KEY, configure_logging

Environment variables (see also .env.example you should create):
    BOT_TOKEN
    OPENWEATHER_API_KEY
    NEWS_API_KEY
    COHERE_API_KEY
    ORS_API_KEY
    UNSPLASH_ACCESS_KEY
    TRANSFORMERS_CACHE
    CODEBANKER_CSV_PATH
    INTERVIEW_URL
    LEXANOVA_URL
    TODO_LIST_URL
    LOG_LEVEL
"""
from __future__ import annotations

import os
from pathlib import Path
import logging
from typing import Any, Callable, Optional

# Optional dotenv support
try:
    from dotenv import load_dotenv  # type: ignore

    load_dotenv()
except Exception:
    # It's safe to ignore if python-dotenv is not installed
    pass


# Paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CODEBANKER_CSV = PROJECT_ROOT / "lexanova-bot" / "codebanker.csv"


# Helpers
Cast = Optional[Callable[[str], Any]]

def env(name: str, default: Optional[str] = None, cast: Cast = None) -> Any:
    """Read an environment variable with optional casting and default.

    Example:
        PORT = env("PORT", 8000, cast=int)
    """
    raw = os.getenv(name)
    if raw is None:
        return default
    if cast:
        try:
            return cast(raw)
        except Exception:
            return default
    return raw


def configure_logging(level: Optional[str] = None) -> None:
    """Configure global logging level and format.

    Level can be provided via parameter or LOG_LEVEL env variable
    (e.g. DEBUG, INFO, WARNING, ERROR).
    """
    resolved = (level or env("LOG_LEVEL", "INFO")).upper()
    logging.basicConfig(
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        level=getattr(logging, resolved, logging.INFO),
    )


# Security-sensitive tokens/keys
BOT_TOKEN = env("BOT_TOKEN")
OPENWEATHER_API_KEY = env("OPENWEATHER_API_KEY")
NEWS_API_KEY = env("NEWS_API_KEY")
COHERE_API_KEY = env("COHERE_API_KEY")
ORS_API_KEY = env("ORS_API_KEY")
UNSPLASH_ACCESS_KEY = env("UNSPLASH_ACCESS_KEY")

# Resources and caches
TRANSFORMERS_CACHE = env("TRANSFORMERS_CACHE")
# Resolve CODEBANKER_CSV_PATH robustly: ignore invalid paths (e.g., Windows paths on Linux)
_raw_csv = env("CODEBANKER_CSV_PATH", str(DEFAULT_CODEBANKER_CSV))
try:
    from pathlib import Path as _Path
    if not _Path(_raw_csv).is_file():
        _raw_csv = str(DEFAULT_CODEBANKER_CSV)
except Exception:
    _raw_csv = str(DEFAULT_CODEBANKER_CSV)
CODEBANKER_CSV_PATH = _raw_csv

# External URLs (configurable)
INTERVIEW_URL = env("INTERVIEW_URL", "http://127.0.0.1:8000")
LEXANOVA_URL = env("LEXANOVA_URL", "https://padmapriyanh.github.io/lexanova/")
TODO_LIST_URL = env("TODO_LIST_URL", "https://padmapriyanh.github.io/todo-list/")


__all__ = [
    "PROJECT_ROOT",
    "configure_logging",
    "env",
    # Keys
    "BOT_TOKEN",
    "OPENWEATHER_API_KEY",
    "NEWS_API_KEY",
    "COHERE_API_KEY",
    "ORS_API_KEY",
    "UNSPLASH_ACCESS_KEY",
    # Paths
    "TRANSFORMERS_CACHE",
    "CODEBANKER_CSV_PATH",
    # URLs
    "INTERVIEW_URL",
    "LEXANOVA_URL",
    "TODO_LIST_URL",
]