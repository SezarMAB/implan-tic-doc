"""Runtime configuration loaded from environment / .env.

Self-hosted only. Defaults are research-friendly but must be overridden in
production (`JWT_SECRET` in particular — the default is unsafe).
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="IMPLANTIC_",
        extra="ignore",
    )

    version: str = "0.1.0"

    # Same-origin SPA proxy in development; tighten to host(s) in production.
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:5173"])

    # JWT — short-lived bearer tokens, access-list gated.
    jwt_secret: str = Field(default="dev-only-do-not-use-in-production-CHANGE-ME")
    jwt_algorithm: str = "HS256"
    jwt_ttl_seconds: int = 900  # 15 minutes.

    # Access list — list of emails allowed to log in. Maps to research-pilot
    # participants. Empty list = nobody can log in (fail closed).
    access_list: list[str] = Field(
        default_factory=lambda: [
            "researcher@example.org",
            "reviewer@example.org",
        ]
    )

    # Inference backend selector — "stub" until T3.6 lands.
    inference_source: str = "stub"

    # Stub model version strings surfaced to the UI for transparency.
    stub_detector_version: str = "yolo11-stub-v0"
    stub_classifier_version: str = "effnetv2-stub-v0"

    # Synthetic fixture set used by the stub InferenceSource (T1.3). Falls
    # back to a placeholder in-memory manifest if the file is missing.
    fixtures_manifest_path: Path = (
        Path(__file__).resolve().parents[2] / "ml" / "fixtures" / "out" / "labels.json"
    )
    fixtures_dir: Path = Path(__file__).resolve().parents[2] / "ml" / "fixtures" / "out"

    # Image ingest limits.
    max_image_bytes: int = 8 * 1024 * 1024  # 8 MiB.
    accepted_mime_types: tuple[str, ...] = ("image/png", "image/jpeg")


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
