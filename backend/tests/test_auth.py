"""T1.1 /auth/login — access-list gate.

Acceptance:
  * Listed users receive a short-lived bearer token (with research_only:true).
  * Non-listed users get 401.
  * Comparison is case-insensitive.
"""

from __future__ import annotations

from app import contract


def test_login_listed_user_receives_token(client) -> None:
    resp = client.post("/api/auth/login", json={"email": "allowed@example.org"})
    assert resp.status_code == 200
    body = contract.LoginResponse.model_validate(resp.json())
    assert body.access_token
    assert body.token_type == "bearer"
    assert body.research_only is True
    assert 60 <= body.expires_in <= 86400


def test_login_is_case_insensitive(client) -> None:
    resp = client.post("/api/auth/login", json={"email": "Mixed@Example.ORG"})
    assert resp.status_code == 200


def test_login_non_listed_rejected(client) -> None:
    resp = client.post("/api/auth/login", json={"email": "stranger@example.org"})
    assert resp.status_code == 401
    body = resp.json()
    assert body["error"] == "not_on_access_list"


def test_login_invalid_email_schema_rejected(client) -> None:
    resp = client.post("/api/auth/login", json={"email": "not-an-email"})
    assert resp.status_code == 400
    assert resp.json()["error"] == "invalid_request"


def test_protected_route_rejects_missing_token(client) -> None:
    # /cases is protected; verifies the bearer dependency wires the 401.
    resp = client.get("/api/cases")
    assert resp.status_code == 401


def test_protected_route_rejects_garbage_token(client) -> None:
    resp = client.get("/api/cases", headers={"Authorization": "Bearer not-a-jwt"})
    assert resp.status_code == 401
