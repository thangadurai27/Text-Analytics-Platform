"""Application configuration and sample dataset registry for TextInsight Pro."""

from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

APP_NAME = "TextInsight Pro"
APP_TAGLINE = "Intelligent Text Analytics & Statistics Platform"
APP_VERSION = "1.0.0"

SUPPORTED_EXTENSIONS: tuple[str, ...] = (".txt",)
DEFAULT_MAX_FILE_SIZE_MB = 5
DEFAULT_MAX_TEXT_LENGTH = 1_000_000
DEFAULT_WORDS_PER_MINUTE = 200

# Sample datasets mapped to relative filenames inside the repository data/ directory.
SAMPLE_DATASET_FILES: dict[str, dict[str, str]] = {
    "Technology & Artificial Intelligence": {
        "filename": "sample_article.txt",
        "category": "Technology & AI",
        "description": "Overview of artificial intelligence, machine learning, and modern software systems.",
    },
    "Cybersecurity": {
        "filename": "sample_cybersecurity.txt",
        "category": "Cybersecurity",
        "description": "Modern threat landscapes, zero-trust architecture, and defensive engineering.",
    },
    "Environmental Awareness": {
        "filename": "sample_environment.txt",
        "category": "Environment",
        "description": "Climate resilience, renewable energy transitions, and sustainable resource stewardship.",
    },
    "Education & Research": {
        "filename": "sample_research.txt",
        "category": "Education & Research",
        "description": "Academic inquiry, evidence-based pedagogy, and interdisciplinary scientific research.",
    },
}


def get_project_root() -> Path:
    """Return the repository root directory resolved relative to this module."""
    return Path(__file__).resolve().parents[2]


def get_data_dir() -> Path:
    """Return the path to the bundled sample datasets directory."""
    return get_project_root() / "data"


def get_assets_dir() -> Path:
    """Return the path to the bundled static assets directory."""
    return get_project_root() / "assets"


def list_sample_datasets() -> dict[str, dict[str, str]]:
    """Return metadata and resolved paths for available sample datasets."""
    data_dir = get_data_dir()
    datasets: dict[str, dict[str, str]] = {}
    for title, meta in SAMPLE_DATASET_FILES.items():
        file_path = data_dir / meta["filename"]
        datasets[title] = {
            **meta,
            "path": str(file_path),
            "exists": str(file_path.is_file()),
        }
    return datasets


def _parse_positive_int(raw_value: str | None, default: int) -> int:
    """Parse a positive integer from environment configuration safely."""
    if raw_value is None:
        return default
    try:
        parsed = int(raw_value.strip())
        return parsed if parsed > 0 else default
    except ValueError:
        return default


@dataclass(frozen=True)
class AppSettings:
    """Runtime settings resolved from environment variables or secrets."""

    max_file_size_bytes: int
    max_text_length: int
    words_per_minute: int
    auth_enabled: bool


def load_settings(secrets: Mapping[str, object] | None = None) -> AppSettings:
    """Load application settings from environment variables and optional secrets."""

    def _get(key: str) -> str | None:
        env_val = os.getenv(key)
        if env_val is not None:
            return env_val
        if secrets is not None and key in secrets:
            return str(secrets[key])
        return None

    max_mb = _parse_positive_int(
        _get("TEXTINSIGHT_MAX_FILE_SIZE_MB"),
        DEFAULT_MAX_FILE_SIZE_MB,
    )
    wpm = _parse_positive_int(
        _get("TEXTINSIGHT_WORDS_PER_MINUTE"),
        DEFAULT_WORDS_PER_MINUTE,
    )
    auth_raw = (_get("TEXTINSIGHT_AUTH_ENABLED") or "true").strip().lower()
    auth_enabled = auth_raw not in {"false", "0", "no", "off"}

    return AppSettings(
        max_file_size_bytes=max_mb * 1024 * 1024,
        max_text_length=DEFAULT_MAX_TEXT_LENGTH,
        words_per_minute=wpm,
        auth_enabled=auth_enabled,
    )
