"""T1.1 /analyze — schema-valid stub response, auth-gated, MIME/size checks."""

from __future__ import annotations

import io

from app import contract


def _png_bytes() -> bytes:
    # 1x1 PNG, big enough to pass the empty-image check.
    return (
        b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
        b"\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\rIDATx\x9cc\xfc\xff"
        b"\xff?\x03\x18\x00\x00\xa6\x01\x01\x0eW\xf8\xb6\x00\x00\x00\x00IEND\xaeB`\x82"
    )


def test_analyze_requires_auth(client) -> None:
    resp = client.post(
        "/api/analyze",
        files={"image": ("x.png", io.BytesIO(_png_bytes()), "image/png")},
    )
    assert resp.status_code == 401


def test_analyze_returns_schema_valid_stub(client, auth_headers) -> None:
    resp = client.post(
        "/api/analyze",
        files={"image": ("x.png", io.BytesIO(_png_bytes()), "image/png")},
        headers=auth_headers,
    )
    assert resp.status_code == 200, resp.text
    body = contract.AnalyzeResponse.model_validate(resp.json())

    # Safety invariants on the wire.
    assert body.research_only is True
    assert body.warning_banner == "Research use only — not for clinical decisions."
    assert len(body.implants) >= 1
    for implant in body.implants:
        # Top-3 cardinality is a fixed contract invariant.
        assert len(implant.predictions) == 3
        assert implant.warning == "Research use only. Not for clinical decisions."
        # Decision is one of the contract enum values.
        assert implant.decision in {
            contract.Decision.confident,
            contract.Decision.review_required,
            contract.Decision.unknown,
        }
        assert implant.explanation  # non-empty per contract.


def test_analyze_rejects_bad_mime(client, auth_headers) -> None:
    resp = client.post(
        "/api/analyze",
        files={"image": ("x.gif", io.BytesIO(_png_bytes()), "image/gif")},
        headers=auth_headers,
    )
    assert resp.status_code == 415
    assert resp.json()["error"] == "unsupported_media_type"


def test_analyze_rejects_empty(client, auth_headers) -> None:
    resp = client.post(
        "/api/analyze",
        files={"image": ("x.png", io.BytesIO(b""), "image/png")},
        headers=auth_headers,
    )
    assert resp.status_code == 400
    assert resp.json()["error"] == "empty_image"


def test_analyze_rejects_oversized(client, auth_headers, settings) -> None:
    too_big = b"\x00" * (settings.max_image_bytes + 1)
    resp = client.post(
        "/api/analyze",
        files={"image": ("big.png", io.BytesIO(too_big), "image/png")},
        headers=auth_headers,
    )
    assert resp.status_code == 413
    assert resp.json()["error"] == "payload_too_large"


def test_analyze_returns_unique_case_ids(client, auth_headers) -> None:
    ids = set()
    for _ in range(3):
        resp = client.post(
            "/api/analyze",
            files={"image": ("x.png", io.BytesIO(_png_bytes()), "image/png")},
            headers=auth_headers,
        )
        assert resp.status_code == 200
        ids.add(resp.json()["case_id"])
    assert len(ids) == 3
