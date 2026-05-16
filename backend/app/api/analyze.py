"""POST /analyze — full stub-backed pipeline (T1.7)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app import contract
from app.api.dependencies import get_catalog_service, get_inference_source, get_session
from app.catalog import CatalogService
from app.config import Settings, get_settings
from app.inference.interface import InferenceSource
from app.logging import get_logger
from app.pipeline import run_analysis

router = APIRouter(tags=["analyze"])
log = get_logger(__name__)


@router.post(
    "/analyze",
    response_model=contract.AnalyzeResponse,
    status_code=status.HTTP_200_OK,
)
async def analyze(
    image: UploadFile = File(..., description="PNG or JPEG radiograph image."),
    client_hints: str | None = Form(default=None),
    settings: Settings = Depends(get_settings),
    session: Session = Depends(get_session),
    catalog: CatalogService = Depends(get_catalog_service),
    inference_source: InferenceSource = Depends(get_inference_source),
) -> contract.AnalyzeResponse:
    del client_hints  # consumed in T2.3 client-side gate, server is authoritative.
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

    outcome = run_analysis(
        image_bytes=body,
        session=session,
        catalog=catalog,
        inference_source=inference_source,
        settings=settings,
    )
    log.info(
        "analyze.case_created",
        case_id=str(outcome.case_id),
        content_hash_prefix=outcome.content_hash[:8],
        bytes=len(body),
        implants=len(outcome.response.implants),
    )
    return outcome.response
