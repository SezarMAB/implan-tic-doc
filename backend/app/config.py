"""Runtime configuration loaded from environment / .env.

POC build: SQLite single-file DB, no auth, localhost only. Cloud / auth /
access-list settings deliberately absent (see DECISIONS.md D0.1).
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

REPO_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="IMPLANTIC_",
        extra="ignore",
    )

    version: str = "0.2.0"

    # Local Vite dev server is the only allowed origin in the POC.
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:5173"])

    # Inference backend selector — 'stub' until T3.6 lands.
    inference_source: str = "stub"

    # Stub model version strings surfaced to the UI for transparency.
    stub_detector_version: str = "yolo11-stub-v0"
    stub_classifier_version: str = "effnetv2-stub-v0"

    # Synthetic fixture set used by the stub InferenceSource (T1.3). Falls
    # back to a placeholder in-memory manifest if the file is missing.
    fixtures_manifest_path: Path = REPO_ROOT / "ml" / "fixtures" / "out" / "labels.json"
    fixtures_dir: Path = REPO_ROOT / "ml" / "fixtures" / "out"

    # SQLite POC DB file. Cross-dialect SQLAlchemy URL so a future MVP can
    # swap to PostgreSQL by overriding IMPLANTIC_DATABASE_URL.
    database_url: str = f"sqlite:///{REPO_ROOT / 'backend' / 'poc.db'}"

    # Image ingest limits.
    max_image_bytes: int = 8 * 1024 * 1024  # 8 MiB.
    accepted_mime_types: tuple[str, ...] = ("image/png", "image/jpeg")

    # Confidence + unknown gate (T1.6).
    confidence_threshold: float = 0.60
    margin_threshold: float = 0.10


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
