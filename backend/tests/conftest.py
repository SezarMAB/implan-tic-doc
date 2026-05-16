"""Shared pytest fixtures."""

from __future__ import annotations

import sys
from collections.abc import Iterator
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
ML_ROOT = REPO_ROOT / "ml"
# Make the ml/fixtures package importable everywhere — the stub
# InferenceSource consumes it.
if str(ML_ROOT) not in sys.path:
    sys.path.insert(0, str(ML_ROOT))

from fastapi.testclient import TestClient  # noqa: E402

from app.auth import create_token  # noqa: E402
from app.config import Settings, get_settings  # noqa: E402
from app.main import create_app  # noqa: E402

CONTRACT_PATH = REPO_ROOT / "shared" / "contract" / "openapi.yaml"


@pytest.fixture(scope="session")
def contract_path() -> Path:
    return CONTRACT_PATH


@pytest.fixture
def settings() -> Settings:
    return Settings(
        # 32+ bytes — silences PyJWT's InsecureKeyLengthWarning.
        jwt_secret="unit-test-secret-with-32-plus-bytes-of-entropy",
        jwt_ttl_seconds=300,
        access_list=["allowed@example.org", "MIXED@Example.org"],
        cors_origins=["http://localhost:5173"],
    )


@pytest.fixture
def client(settings: Settings) -> Iterator[TestClient]:
    app = create_app(settings=settings)
    app.dependency_overrides[get_settings] = lambda: settings
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def access_token(settings: Settings) -> str:
    token, _ttl = create_token("allowed@example.org", settings)
    return token


@pytest.fixture
def auth_headers(access_token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {access_token}"}
