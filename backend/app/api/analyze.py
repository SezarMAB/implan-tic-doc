"""POST /analyze — accepts a radiograph upload, returns ranked top-3 stub
predictions.

T1.1 wiring: the route returns a schema-valid fixed stub response so the
endpoint is reachable end-to-end while T1.3 (real stub InferenceSource) and
T1.7 (full pipeline) are built. The stub case_id and timestamps are still
unique per call so client behaviour is exercised realistically.
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any
from uuid import uuid4

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status

from app import contract
from app.auth import require_authenticated
from app.auth.dependencies import AuthedUser
from app.config import Settings, get_settings
from app.logging import get_logger

router = APIRouter(tags=["analyze"])
log = get_logger(__name__)


_BANNER = "POC — not for clinical use, synthetic data only."
_IMPLANT_WARNING = "POC — not for clinical use, synthetic data only."


def _stub_response_dict(settings: Settings) -> dict[str, Any]:
    """Schema-valid 'unknown' stub payload, built as a dict so the strict
    literal types on the generated models do not fight Python's defaults.

    T1.3 replaces this with deterministic fixture-derived predictions;
    T1.7 wires the full pipeline.
    """

    case_id = uuid4()
    return {
        "case_id": str(case_id),
        "status": "ok",
        "image_quality": "warn",
        "research_only": True,
        "warning_banner": _BANNER,
        "implants": [
            {
                "index": 0,
                "box": [0, 0, 1, 1],
                "crop_url": f"/api/cases/{case_id}/crops/0.png",
                "predictions": [
                    {
                        "manufacturer": "stub-manufacturer-a",
                        "system": "stub-system-a",
                        "connection": "internal hex",
                        "confidence": 0.33,
                    },
                    {
                        "manufacturer": "stub-manufacturer-b",
                        "system": "stub-system-b",
                        "connection": "internal hex",
                        "confidence": 0.33,
                    },
                    {
                        "manufacturer": "stub-manufacturer-c",
                        "system": "stub-system-c",
                        "connection": "conical",
                        "confidence": 0.34,
                    },
                ],
                "decision": "unknown",
                "catalog": {"look_alikes": [], "component_refs": []},
                "explanation": (
                    "Confidence is too low to suggest a system. Re-take with higher "
                    "resolution and tighter crop. Research use only — verify against records."
                ),
                "warning": _IMPLANT_WARNING,
            }
        ],
        "model_versions": {
            "detector": settings.stub_detector_version,
            "classifier": settings.stub_classifier_version,
            "source": "stub",
        },
        "created_at": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
    }


@router.post(
    "/analyze",
    response_model=contract.AnalyzeResponse,
    status_code=status.HTTP_200_OK,
)
async def analyze(
    image: UploadFile = File(..., description="PNG or JPEG radiograph image."),
    client_hints: str | None = Form(default=None),
    _user: AuthedUser = Depends(require_authenticated),
    settings: Settings = Depends(get_settings),
) -> contract.AnalyzeResponse:
    del client_hints  # consumed in T1.7
    if image.content_type and image.content_type not in settings.accepted_mime_types:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail={
                "error": "unsupported_media_type",
                "message": f"image content-type must be one of {settings.accepted_mime_types}",
            },
        )
    body = await image.read()
    if len(body) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": "empty_image", "message": "Uploaded image is empty."},
        )
    if len(body) > settings.max_image_bytes:
        raise HTTPException(
            status_code=413,
            detail={
                "error": "payload_too_large",
                "message": f"image exceeds {settings.max_image_bytes} bytes",
            },
        )

    payload = _stub_response_dict(settings)
    response = contract.AnalyzeResponse.model_validate(payload)
    log.info(
        "analyze.stub",
        case_id=str(response.case_id),
        bytes=len(body),
        implants=len(response.implants),
    )
    return response
