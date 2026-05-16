"""T1.7 (POC) /cases — newest-first list backed by SQLite."""

from __future__ import annotations

import io

from app import contract


def _png_bytes() -> bytes:
    return (
        b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
        b"\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\rIDATx\x9cc\xfc\xff"
        b"\xff?\x03\x18\x00\x00\xa6\x01\x01\x0eW\xf8\xb6\x00\x00\x00\x00IEND\xaeB`\x82"
    )


def _create_case(client) -> str:
    resp = client.post(
        "/api/analyze",
        files={"image": ("x.png", io.BytesIO(_png_bytes()), "image/png")},
    )
    return resp.json()["case_id"]


def test_cases_empty_initially(client) -> None:
    resp = client.get("/api/cases")
    assert resp.status_code == 200
    body = contract.CaseListResponse.model_validate(resp.json())
    assert body.items == []
    assert body.next_cursor is None


def test_cases_lists_after_analyze(client) -> None:
    a = _create_case(client)
    b = _create_case(client)
    resp = client.get("/api/cases")
    assert resp.status_code == 200
    body = contract.CaseListResponse.model_validate(resp.json())
    ids = [str(item.case_id) for item in body.items]
    assert set(ids) == {a, b}
    # Most-recent first.
    assert body.items[0].created_at >= body.items[1].created_at
    for item in body.items:
        assert item.implant_count >= 0
        assert item.top_decision in {"confident", "review_required", "unknown"}


def test_cases_respects_limit(client) -> None:
    for _ in range(3):
        _create_case(client)
    resp = client.get("/api/cases?limit=2")
    assert resp.status_code == 200
    body = contract.CaseListResponse.model_validate(resp.json())
    assert len(body.items) == 2
    assert body.next_cursor is not None
