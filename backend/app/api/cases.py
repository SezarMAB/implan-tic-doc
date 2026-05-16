"""GET /cases — paginated history.

POC: no auth, single-user mode. Returns an empty list until T1.4 / T1.7
land persistence.
"""

from __future__ import annotations

from fastapi import APIRouter

from app import contract

router = APIRouter(tags=["cases"])


@router.get("/cases", response_model=contract.CaseListResponse)
def list_cases(
    limit: int = 20,
    cursor: str | None = None,
) -> contract.CaseListResponse:
    del limit, cursor  # consumed once persistence lands (T1.4).
    return contract.CaseListResponse(items=[], next_cursor=None)
