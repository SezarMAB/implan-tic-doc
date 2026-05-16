"""POST /feedback — append-only human feedback for prior cases.

POC: no auth. T1.4 persists the event into the feedback_events table; the
route shape is fixed by the contract.
"""

from __future__ import annotations

from uuid import uuid4

from fastapi import APIRouter, HTTPException, status

from app import contract
from app.logging import get_logger

router = APIRouter(tags=["feedback"])
log = get_logger(__name__)


def _enforce_conditional(body: contract.FeedbackRequest) -> None:
    """Contract conditional: verdict='corrected' ⇒ corrected_label required.

    Implemented here because datamodel-codegen does not translate OpenAPI
    `if/then` conditionals into Pydantic validators. The route is the only
    enforcement point so this rule cannot be silently dropped.
    """

    verdict = body.verdict.value if hasattr(body.verdict, "value") else str(body.verdict)
    if verdict == "corrected" and body.corrected_label is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "error": "invalid_request",
                "message": "corrected_label is required when verdict='corrected'.",
            },
        )


@router.post(
    "/feedback",
    response_model=contract.FeedbackResponse,
    status_code=status.HTTP_201_CREATED,
)
def submit_feedback(body: contract.FeedbackRequest) -> contract.FeedbackResponse:
    _enforce_conditional(body)
    event_id = uuid4()
    log.info(
        "feedback.recorded",
        feedback_event_id=str(event_id),
        case_id=str(body.case_id),
        implant_index=body.implant_index,
        verdict=body.verdict.value if hasattr(body.verdict, "value") else str(body.verdict),
    )
    return contract.FeedbackResponse(feedback_event_id=event_id, accepted=True)
