"""T1.1 /feedback — auth-gated, returns accepted=true with feedback_event_id.

Conditional schema rule (verdict=corrected ⇒ corrected_label required) is
enforced by the generated Pydantic model from the contract; the test confirms
it bubbles up as a 400.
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


def test_feedback_requires_auth(client) -> None:
    resp = client.post("/api/feedback", json=_payload())
    assert resp.status_code == 401


def test_feedback_correct_accepted(client, auth_headers) -> None:
    resp = client.post("/api/feedback", json=_payload(verdict="correct"), headers=auth_headers)
    assert resp.status_code == 201
    body = contract.FeedbackResponse.model_validate(resp.json())
    assert body.accepted is True
    assert str(body.feedback_event_id)


def test_feedback_wrong_accepted(client, auth_headers) -> None:
    resp = client.post("/api/feedback", json=_payload(verdict="wrong"), headers=auth_headers)
    assert resp.status_code == 201


def test_feedback_corrected_requires_label(client, auth_headers) -> None:
    # `corrected_label` omitted ⇒ contract rejects.
    resp = client.post("/api/feedback", json=_payload(verdict="corrected"), headers=auth_headers)
    assert resp.status_code == 400


def test_feedback_corrected_with_label_accepted(client, auth_headers) -> None:
    payload = _payload(
        verdict="corrected",
        corrected_label={
            "manufacturer": "Straumann",
            "system": "BLT",
            "connection": "conical",
            "note": "Re-checked against records.",
        },
    )
    resp = client.post("/api/feedback", json=payload, headers=auth_headers)
    assert resp.status_code == 201


def test_feedback_unknown_verdict_rejected(client, auth_headers) -> None:
    resp = client.post(
        "/api/feedback",
        json=_payload(verdict="maybe"),
        headers=auth_headers,
    )
    assert resp.status_code == 400
