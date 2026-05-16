"""POST /feedback — append-only human feedback for prior cases.

POC: no auth. Persists into `feedback_events` (append-only).
"""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import contract
from app.api.dependencies import get_session
from app.db.models import Case, FeedbackEvent
from app.logging import get_logger

router = APIRouter(tags=["feedback"])
log = get_logger(__name__)


def _enforce_conditional(body: contract.FeedbackRequest) -> None:
    """Contract conditional: verdict='corrected' ⇒ corrected_label required."""

    verdict = body.verdict.value if hasattr(body.verdict, "value") else str(body.verdict)
    if verdict == "corrected" and body.corrected_label is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "error": "invalid_request",
                "message": "corrected_label is required when verdict='corrected'.",
            },
        )


def _case_id_as_uuid(raw: object) -> UUID:
    if isinstance(raw, UUID):
        return raw
    return UUID(str(raw))


@router.post(
    "/feedback",
    response_model=contract.FeedbackResponse,
    status_code=status.HTTP_201_CREATED,
)
def submit_feedback(
    body: contract.FeedbackRequest,
    session: Session = Depends(get_session),
) -> contract.FeedbackResponse:
    _enforce_conditional(body)

    case_uuid = _case_id_as_uuid(body.case_id)
    case = session.get(Case, case_uuid)
    if case is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "error": "case_not_found",
                "message": "Referenced case_id does not exist.",
            },
        )

    verdict_value = body.verdict.value if hasattr(body.verdict, "value") else str(body.verdict)
    corrected_payload: dict[str, object] | None = None
    if body.corrected_label is not None:
        corrected_payload = body.corrected_label.model_dump(exclude_none=True)

    event = FeedbackEvent(
        case_id=case_uuid,
        implant_index=body.implant_index,
        verdict=verdict_value,
        corrected_label=corrected_payload,
    )
    session.add(event)
    session.flush()

    log.info(
        "feedback.recorded",
        feedback_event_id=str(event.id),
        case_id=str(case_uuid),
        implant_index=body.implant_index,
        verdict=verdict_value,
    )
    return contract.FeedbackResponse(feedback_event_id=event.id, accepted=True)
