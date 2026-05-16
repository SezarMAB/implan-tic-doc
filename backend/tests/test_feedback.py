"""T1.1 (POC) /feedback — returns accepted=true with feedback_event_id.

Conditional schema rule (verdict=corrected ⇒ corrected_label required) is
enforced at the route because datamodel-codegen does not translate OpenAPI
`if/then` conditionals into Pydantic validators.
"""

from __future__ import annotations

from uuid import uuid4

from app import contract


def _payload(case_id=None, verdict: str = "correct", **extra) -> dict:
    payload = {
        "case_id": str(case_id or uuid4()),
        "implant_index": 0,
        "verdict": verdict,
    }
    payload.update(extra)
    return payload


def test_feedback_correct_accepted(client) -> None:
    resp = client.post("/api/feedback", json=_payload(verdict="correct"))
    assert resp.status_code == 201
    body = contract.FeedbackResponse.model_validate(resp.json())
    assert body.accepted is True
    assert str(body.feedback_event_id)


def test_feedback_wrong_accepted(client) -> None:
    resp = client.post("/api/feedback", json=_payload(verdict="wrong"))
    assert resp.status_code == 201


def test_feedback_corrected_requires_label(client) -> None:
    resp = client.post("/api/feedback", json=_payload(verdict="corrected"))
    assert resp.status_code == 400


def test_feedback_corrected_with_label_accepted(client) -> None:
    payload = _payload(
        verdict="corrected",
        corrected_label={
            "manufacturer": "Straumann",
            "system": "BLT",
            "connection": "conical",
            "note": "Re-checked against records.",
        },
    )
    resp = client.post("/api/feedback", json=payload)
    assert resp.status_code == 201


def test_feedback_unknown_verdict_rejected(client) -> None:
    resp = client.post("/api/feedback", json=_payload(verdict="maybe"))
    assert resp.status_code == 400
