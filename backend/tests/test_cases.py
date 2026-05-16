"""T1.1 /cases — auth-gated, returns empty paginated payload pre-DB."""

from __future__ import annotations

from app import contract


def test_cases_requires_auth(client) -> None:
    assert client.get("/api/cases").status_code == 401


def test_cases_empty_initially(client, auth_headers) -> None:
    resp = client.get("/api/cases", headers=auth_headers)
    assert resp.status_code == 200
    body = contract.CaseListResponse.model_validate(resp.json())
    assert body.items == []
    assert body.next_cursor is None
