"""GET /cases — paginated history for the authenticated user.

T1.1: returns an empty list (no DB yet). T1.4 + T1.7 will persist cases on
/analyze and return them here.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends

from app import contract
from app.auth import require_authenticated
from app.auth.dependencies import AuthedUser

router = APIRouter(tags=["cases"])


@router.get("/cases", response_model=contract.CaseListResponse)
def list_cases(
    _user: AuthedUser = Depends(require_authenticated),
    limit: int = 20,
    cursor: str | None = None,
) -> contract.CaseListResponse:
    del limit, cursor  # consumed once persistence lands (T1.4).
    return contract.CaseListResponse(items=[], next_cursor=None)
