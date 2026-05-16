"""T1.1 (POC) /cases — empty paginated payload pre-DB."""

from __future__ import annotations

from app import contract


def test_cases_empty_initially(client) -> None:
    resp = client.get("/api/cases")
    assert resp.status_code == 200
    body = contract.CaseListResponse.model_validate(resp.json())
    assert body.items == []
    assert body.next_cursor is None
