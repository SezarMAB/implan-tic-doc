"""GET /health — liveness + version probe.

Unauthenticated. Returns a schema-valid HealthResponse including the active
model_versions block so operators can tell which inference source is wired up.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends

from app import contract
from app.config import Settings, get_settings

router = APIRouter(tags=["health"])


@router.get("/health", response_model=contract.HealthResponse)
def get_health(settings: Settings = Depends(get_settings)) -> contract.HealthResponse:
    return contract.HealthResponse(
        status=contract.HealthStatus.ok,
        version=settings.version,
        research_only=True,
        model_versions=contract.ModelVersions(
            detector=settings.stub_detector_version,
            classifier=settings.stub_classifier_version,
            source=contract.ModelSource(settings.inference_source),
        ),
    )
