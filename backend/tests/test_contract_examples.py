"""T0.3 acceptance: every example payload in openapi.yaml validates against its
referenced schema, on a single source-of-truth schema file.

This is the contract's tripwire — if anyone edits the schema in a way that
breaks the examples we shipped (or vice versa), this test goes red.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml
from jsonschema import Draft202012Validator
from referencing import Registry


# Maps the named example in `components.examples` to the schema it is supposed
# to satisfy (one of `components.schemas`). This table is *deliberately* hand
# written: it documents which example proves which schema and surfaces any
# omissions if the contract grows new shapes without coverage.
EXAMPLE_TO_SCHEMA: dict[str, str] = {
    "HealthOk": "HealthResponse",
    "LoginRequestExample": "LoginRequest",
    "LoginResponseExample": "LoginResponse",
    "AnalyzeConfident": "AnalyzeResponse",
    "AnalyzeUnknown": "AnalyzeResponse",
    "AnalyzeMultiImplant": "AnalyzeResponse",
    "AnalyzeNoImplants": "AnalyzeResponse",
    "FeedbackCorrect": "FeedbackRequest",
    "FeedbackWrong": "FeedbackRequest",
    "FeedbackCorrected": "FeedbackRequest",
    "FeedbackResponseExample": "FeedbackResponse",
    "CaseListExample": "CaseListResponse",
}


def _load_contract(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as fh:
        contract = yaml.safe_load(fh)
    assert isinstance(contract, dict), "openapi.yaml must be a mapping at root"
    return contract


def _make_registry(contract: dict[str, Any]) -> Registry[Any]:
    """Build a `referencing` registry that resolves `#/components/schemas/X`."""

    from referencing.jsonschema import DRAFT202012

    base_resource = DRAFT202012.create_resource(contract)
    return Registry().with_resource("urn:implantic:openapi", base_resource)


def _schema_for(contract: dict[str, Any], name: str) -> dict[str, Any]:
    schemas = contract["components"]["schemas"]
    assert name in schemas, f"missing schema '{name}' in components.schemas"
    schema = dict(schemas[name])
    # Inject a $ref base so relative refs inside the schema resolve.
    schema.setdefault("$schema", "https://json-schema.org/draft/2020-12/schema")
    return schema


def _validator(contract: dict[str, Any], schema: dict[str, Any]) -> Draft202012Validator:
    registry = _make_registry(contract)
    return Draft202012Validator(schema, registry=registry)


def _resolve_refs(node: Any, registry: Registry[Any]) -> Any:
    """Walk a sub-schema and replace local `$ref` strings with their pointed-at
    contents so the validator can run without rewriting them. We use the
    referencing registry to do the resolution.
    """

    if isinstance(node, dict):
        if "$ref" in node and isinstance(node["$ref"], str):
            ref = node["$ref"]
            if ref.startswith("#/"):
                resolver = registry.resolver(base_uri="urn:implantic:openapi")
                resolved = resolver.lookup(ref).contents
                return _resolve_refs(resolved, registry)
        return {k: _resolve_refs(v, registry) for k, v in node.items()}
    if isinstance(node, list):
        return [_resolve_refs(i, registry) for i in node]
    return node


@pytest.fixture(scope="session")
def contract(contract_path: Path) -> dict[str, Any]:
    return _load_contract(contract_path)


def test_contract_loads(contract: dict[str, Any]) -> None:
    assert contract["openapi"].startswith("3.1")
    assert contract["info"]["title"] == "Implantic API"


def test_examples_table_is_complete(contract: dict[str, Any]) -> None:
    """Every example defined in the spec must appear in EXAMPLE_TO_SCHEMA."""

    declared = set(contract["components"]["examples"].keys())
    mapped = set(EXAMPLE_TO_SCHEMA.keys())
    missing = declared - mapped
    extra = mapped - declared
    assert not missing, f"examples in spec but not validated: {missing}"
    assert not extra, f"validation table references unknown examples: {extra}"


@pytest.mark.parametrize("example_name,schema_name", sorted(EXAMPLE_TO_SCHEMA.items()))
def test_example_validates(
    contract: dict[str, Any], example_name: str, schema_name: str
) -> None:
    """The §7 / T0.3 example payloads validate against their referenced schemas."""

    registry = _make_registry(contract)
    schema = _resolve_refs(_schema_for(contract, schema_name), registry)
    validator = Draft202012Validator(schema)

    example_value = contract["components"]["examples"][example_name]["value"]
    errors = sorted(validator.iter_errors(example_value), key=lambda e: e.path)
    assert not errors, "\n".join(
        f"  - {'/'.join(map(str, list(e.path)))}: {e.message}" for e in errors
    )


def test_safety_invariants_baked_in(contract: dict[str, Any]) -> None:
    """The contract itself must encode the non-negotiable safety invariants:

    * AnalyzeResponse.research_only is `const: true`.
    * AnalyzeResponse.warning_banner is the exact research-only banner string.
    * Implant.predictions has minItems == maxItems == 3 (top-3 invariant).
    * Implant.decision enum contains `unknown` (explicit unknown path).
    * Implant.warning is the exact per-implant research-only string.
    * Implant.explanation requires `minLength: 1`.
    """

    schemas = contract["components"]["schemas"]

    ar = schemas["AnalyzeResponse"]["properties"]
    assert ar["research_only"].get("const") is True
    assert ar["warning_banner"]["const"] == "Research use only — not for clinical decisions."

    implant = schemas["Implant"]["properties"]
    preds = implant["predictions"]
    assert preds["minItems"] == 3 and preds["maxItems"] == 3, "top-3 invariant lost"
    assert "unknown" in implant["decision"]["enum"], "unknown decision must remain"
    assert implant["warning"]["const"] == "Research use only. Not for clinical decisions."
    assert implant["explanation"].get("minLength", 0) >= 1

    health = schemas["HealthResponse"]["properties"]
    assert health["research_only"].get("const") is True
