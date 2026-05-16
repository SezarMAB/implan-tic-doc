"""GET /cases — minimal history (POC, no auth, single-user).

Returns past cases ordered newest-first with a top-1 label summary. The
contract paginates by cursor; the POC implementation supports `limit` and
a simple `cursor` of the created_at-iso of the oldest item seen so far.
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from fastapi import APIRouter, Depends, Query
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app import contract
from app.api.dependencies import get_session
from app.db.models import Case, ImplantPrediction

router = APIRouter(tags=["cases"])


def _as_utc(dt: datetime) -> datetime:
    """SQLite returns naive datetimes even for DateTime(timezone=True);
    coerce missing tzinfo to UTC so the contract's `format: date-time`
    validation (which insists on a zone) is satisfied."""

    return dt if dt.tzinfo is not None else dt.replace(tzinfo=UTC)


def _summary_for(case: Case, predictions: list[ImplantPrediction]) -> dict[str, Any]:
    """Build the contract `CaseSummary` shape from ORM rows."""

    if predictions:
        first = predictions[0]
        top_decision = first.decision
        # Safety invariant: on the 'unknown' decision path the history
        # row MUST NOT surface a prediction name — matches the contract
        # example payload and the result-screen behaviour.
        if top_decision == "unknown" or not first.predictions:
            label = "unknown"
        else:
            top = first.predictions[0]
            label = f"{top.get('manufacturer', '?')} {top.get('system', '?')}".strip()
    else:
        label = "unknown"
        top_decision = "unknown"

    return {
        "case_id": str(case.id),
        "created_at": _as_utc(case.created_at).isoformat().replace("+00:00", "Z"),
        "image_quality": case.image_quality,
        "implant_count": len(predictions),
        "top_decision": top_decision,
        "top_prediction_label": label,
    }


@router.get("/cases", response_model=contract.CaseListResponse)
def list_cases(
    session: Session = Depends(get_session),
    limit: int = Query(default=20, ge=1, le=100),
    cursor: str | None = Query(default=None),
) -> contract.CaseListResponse:
    stmt = select(Case).order_by(desc(Case.created_at), desc(Case.id)).limit(limit + 1)
    if cursor:
        try:
            cursor_dt = datetime.fromisoformat(cursor.replace("Z", "+00:00"))
            stmt = (
                select(Case)
                .where(Case.created_at < cursor_dt)
                .order_by(desc(Case.created_at), desc(Case.id))
                .limit(limit + 1)
            )
        except ValueError:
            pass

    rows = list(session.execute(stmt).scalars().all())

    next_cursor: str | None = None
    if len(rows) > limit:
        rows = rows[:limit]
        next_cursor = _as_utc(rows[-1].created_at).isoformat().replace("+00:00", "Z")

    items: list[dict[str, Any]] = []
    for case in rows:
        preds = list(case.predictions)
        items.append(_summary_for(case, preds))

    return contract.CaseListResponse.model_validate({"items": items, "next_cursor": next_cursor})
