"""Stub-backed analysis pipeline.

Inputs:
  * image bytes (already MIME / size validated by the route)
  * DB session (catalog reads + case persistence)
  * stub `InferenceSource`
  * `Settings` for thresholds and model-version id

Outputs:
  * a `contract.AnalyzeResponse` (ready to return)
  * a persisted `Case` row + per-implant `ImplantPrediction` rows
  * an append-only `audit_log` row capturing the case creation
"""

from __future__ import annotations

__all__ = ["POC_BANNER", "AnalysisOutcome", "run_analysis"]

from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy.orm import Session

from app import contract
from app.catalog import CatalogService
from app.config import Settings
from app.db.models import AuditLog, Case, ImplantPrediction
from app.db.seed import STUB_MODEL_VERSION_ID
from app.explanation import (
    POC_BANNER,
    DecisionLabel,
    ExplanationInput,
    TopPrediction,
    build_explanation,
)
from app.gating import Gate, GatedPrediction, decide
from app.inference.interface import InferenceSource, StubAnalysis, StubDetection
from app.ingest import anonymise


@dataclass(frozen=True)
class AnalysisOutcome:
    response: contract.AnalyzeResponse
    case_id: UUID
    content_hash: str


def _decide_for(detection: StubDetection, gate: Gate) -> str:
    return decide(
        [GatedPrediction(confidence=p.confidence) for p in detection.predictions],
        gate=gate,
    ).value


def _implant_payload(
    detection: StubDetection,
    *,
    decision_value: str,
    catalog: CatalogService,
    crop_url: str,
    implant_index: int,
) -> dict[str, Any]:
    top = detection.predictions[0]
    refs = catalog.refs_for(top.class_id)

    if decision_value == DecisionLabel.confident.value:
        decision_label = DecisionLabel.confident
    elif decision_value == DecisionLabel.unknown.value:
        decision_label = DecisionLabel.unknown
    else:
        decision_label = DecisionLabel.review_required

    explanation = build_explanation(
        ExplanationInput(
            decision=decision_label,
            top=TopPrediction(
                manufacturer=top.manufacturer,
                system=top.system,
                connection=top.connection,
            ),
            look_alikes=tuple(refs.look_alikes),
        )
    )

    return {
        "index": implant_index,
        "box": list(detection.box),
        "crop_url": crop_url,
        "predictions": [
            {
                "manufacturer": p.manufacturer,
                "system": p.system,
                "connection": p.connection,
                "confidence": round(float(p.confidence), 4),
                "catalog_system_id": p.class_id,
            }
            for p in detection.predictions
        ],
        "decision": decision_value,
        "catalog": {
            "look_alikes": refs.look_alikes,
            "component_refs": refs.component_refs,
            "catalog_url": refs.catalog_url,
        }
        if refs.catalog_url
        else {
            "look_alikes": refs.look_alikes,
            "component_refs": refs.component_refs,
        },
        "explanation": explanation,
        "warning": POC_BANNER,
    }


def _persist_case(
    *,
    session: Session,
    case_id: UUID,
    content_hash: str,
    analysis: StubAnalysis,
    implants_payload: list[dict[str, Any]],
    decisions: list[str],
    status: str,
) -> None:
    """Persist the Case row, the per-implant predictions, and an audit row."""

    case = Case(
        id=case_id,
        content_hash=content_hash,
        image_quality=analysis.image_quality,
        status=status,
        model_version_id=STUB_MODEL_VERSION_ID,
    )
    session.add(case)
    session.flush()

    for payload, decision in zip(implants_payload, decisions, strict=True):
        box = payload["box"]
        session.add(
            ImplantPrediction(
                case_id=case.id,
                implant_index=payload["index"],
                box_x1=int(box[0]),
                box_y1=int(box[1]),
                box_x2=int(box[2]),
                box_y2=int(box[3]),
                decision=decision,
                explanation=payload["explanation"],
                predictions=payload["predictions"],
                look_alikes=payload["catalog"].get("look_alikes", []),
                component_refs=payload["catalog"].get("component_refs", []),
                model_version_id=STUB_MODEL_VERSION_ID,
            )
        )

    session.add(
        AuditLog(
            actor="anonymous",  # POC: no auth.
            action="case.created",
            entity="cases",
            entity_id=str(case.id),
            details={
                "content_hash": content_hash,
                "image_quality": analysis.image_quality,
                "implant_count": len(implants_payload),
                "decisions": decisions,
                "model_version_id": STUB_MODEL_VERSION_ID,
            },
        )
    )


def run_analysis(
    *,
    image_bytes: bytes,
    session: Session,
    catalog: CatalogService,
    inference_source: InferenceSource,
    settings: Settings,
) -> AnalysisOutcome:
    """End-to-end stub pipeline. Returns the contract response and
    persists the case + audit row in the same session."""

    # T1.8: strip metadata first. Everything downstream sees the clean
    # bytes, and the content hash refers to *that* image — no copy of the
    # original upload exists past this line.
    ingested = anonymise(image_bytes)
    content_hash = ingested.content_hash
    analysis = inference_source.infer(ingested.bytes)
    case_id = uuid4()

    gate = Gate(
        confidence_threshold=settings.confidence_threshold,
        margin_threshold=settings.margin_threshold,
    )

    decisions: list[str] = []
    implants_payload: list[dict[str, Any]] = []
    for idx, detection in enumerate(analysis.detections):
        decision_value = _decide_for(detection, gate)
        decisions.append(decision_value)
        implants_payload.append(
            _implant_payload(
                detection,
                decision_value=decision_value,
                catalog=catalog,
                crop_url=f"/api/cases/{case_id}/crops/{idx}.png",
                implant_index=idx,
            )
        )

    status = "ok" if analysis.detections else "no_implants_detected"

    response_payload: dict[str, Any] = {
        "case_id": str(case_id),
        "status": status,
        "image_quality": analysis.image_quality,
        "research_only": True,
        "warning_banner": POC_BANNER,
        "implants": implants_payload,
        "model_versions": {
            "detector": analysis.detector_version,
            "classifier": analysis.classifier_version,
            "source": analysis.source,
        },
        "created_at": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
    }
    response = contract.AnalyzeResponse.model_validate(response_payload)

    _persist_case(
        session=session,
        case_id=case_id,
        content_hash=content_hash,
        analysis=analysis,
        implants_payload=implants_payload,
        decisions=decisions,
        status=status,
    )

    return AnalysisOutcome(response=response, case_id=case_id, content_hash=content_hash)
