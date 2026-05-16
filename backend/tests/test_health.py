"""T1.1 /health — schema-valid, unauthenticated, advertises model_versions."""

from __future__ import annotations

from app import contract


def test_health_returns_schema_valid_payload(client) -> None:
    resp = client.get("/api/health")
    assert resp.status_code == 200
    # The response is validated against the contract simply by parsing it
    # through the generated Pydantic model — extra fields would fail
    # `extra="forbid"`, and missing/typed-wrong fields would raise here.
    parsed = contract.HealthResponse.model_validate(resp.json())
    assert parsed.status == contract.HealthStatus.ok
    assert parsed.research_only is True
    assert parsed.model_versions.source in {contract.ModelSource.stub, contract.ModelSource.real}


def test_health_does_not_require_auth(client) -> None:
    # No Authorization header — must still succeed.
    assert client.get("/api/health").status_code == 200
