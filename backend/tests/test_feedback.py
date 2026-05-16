"""T1.7 (POC) /feedback — persistence into feedback_events (append-only)."""

from __future__ import annotations

import io
from uuid import uuid4

from app import contract
from app.db.models import FeedbackEvent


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
    assert resp.status_code == 200
    return resp.json()["case_id"]


def test_feedback_correct_persisted(client) -> None:
    case_id = _create_case(client)
    resp = client.post(
        "/api/feedback",
        json={"case_id": case_id, "implant_index": 0, "verdict": "correct"},
    )
    assert resp.status_code == 201
    body = contract.FeedbackResponse.model_validate(resp.json())
    assert body.accepted is True

    with client.app.state.session_factory() as s:
        events = s.query(FeedbackEvent).all()
        assert len(events) == 1
        assert events[0].verdict == "correct"
        assert str(events[0].case_id) == case_id


def test_feedback_wrong_persisted(client) -> None:
    case_id = _create_case(client)
    resp = client.post(
        "/api/feedback",
        json={"case_id": case_id, "implant_index": 0, "verdict": "wrong"},
    )
    assert resp.status_code == 201
    with client.app.state.session_factory() as s:
        assert s.query(FeedbackEvent).count() == 1


def test_feedback_corrected_requires_label(client) -> None:
    case_id = _create_case(client)
    resp = client.post(
        "/api/feedback",
        json={"case_id": case_id, "implant_index": 0, "verdict": "corrected"},
    )
    assert resp.status_code == 400


def test_feedback_corrected_with_label_persisted(client) -> None:
    case_id = _create_case(client)
    payload = {
        "case_id": case_id,
        "implant_index": 0,
        "verdict": "corrected",
        "corrected_label": {
            "manufacturer": "Straumann",
            "system": "BLT",
            "connection": "conical",
            "note": "Re-checked against records.",
        },
    }
    resp = client.post("/api/feedback", json=payload)
    assert resp.status_code == 201
    with client.app.state.session_factory() as s:
        ev = s.query(FeedbackEvent).one()
        assert ev.verdict == "corrected"
        assert ev.corrected_label is not None
        assert ev.corrected_label["manufacturer"] == "Straumann"


def test_feedback_unknown_verdict_rejected(client) -> None:
    case_id = _create_case(client)
    resp = client.post(
        "/api/feedback",
        json={"case_id": case_id, "implant_index": 0, "verdict": "maybe"},
    )
    assert resp.status_code == 400


def test_feedback_unknown_case_id_returns_404(client) -> None:
    resp = client.post(
        "/api/feedback",
        json={"case_id": str(uuid4()), "implant_index": 0, "verdict": "correct"},
    )
    assert resp.status_code == 404
