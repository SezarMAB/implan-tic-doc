"""T1.5 — Deterministic explanation template engine.

Acceptance:
  * Top-match (confident) renders the confident template.
  * Unknown renders the unknown template and DOES NOT surface any
    prediction.
  * Look-alike case renders the look-alike template.
  * No free-text / LLM path: the explanation is byte-equal to one of the
    fixed templates with slots filled, and the module imports no LLM
    library.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

from app.explanation import (
    POC_BANNER,
    TEMPLATES,
    DecisionLabel,
    ExplanationInput,
    TemplateKind,
    TopPrediction,
    build_explanation,
)


@pytest.fixture
def top() -> TopPrediction:
    return TopPrediction(
        manufacturer="Stub Manufacturer A",
        system="Stub System A",
        connection="internal hex",
    )


def test_confident_template(top: TopPrediction) -> None:
    out = build_explanation(
        ExplanationInput(decision=DecisionLabel.confident, top=top, look_alikes=())
    )
    assert out == (
        "Closest match: Stub Manufacturer A Stub System A (high confidence). "
        "Connection family: internal hex. " + POC_BANNER
    )


def test_review_required_no_lookalikes(top: TopPrediction) -> None:
    out = build_explanation(
        ExplanationInput(decision=DecisionLabel.review_required, top=top, look_alikes=())
    )
    assert "(moderate confidence)" in out
    assert "Look-alike" not in out
    assert out.endswith(POC_BANNER)


def test_review_required_with_lookalikes(top: TopPrediction) -> None:
    out = build_explanation(
        ExplanationInput(
            decision=DecisionLabel.review_required,
            top=top,
            look_alikes=("Stub Manufacturer B Stub System C", "Stub Manufacturer C Stub System E"),
        )
    )
    assert (
        "Look-alike systems: Stub Manufacturer B Stub System C, Stub Manufacturer C Stub System E"
        in out
    )
    assert "(moderate confidence)" in out
    assert out.endswith(POC_BANNER)


def test_unknown_template_does_not_surface_prediction(top: TopPrediction) -> None:
    out = build_explanation(
        ExplanationInput(decision=DecisionLabel.unknown, top=top, look_alikes=())
    )
    # Safety invariant: never present a low-confidence guess as an answer.
    assert top.manufacturer not in out
    assert top.system not in out
    assert "too low to suggest" in out
    assert out.endswith(POC_BANNER)


def test_unknown_with_lookalikes_still_uses_unknown_template(top: TopPrediction) -> None:
    """Look-alikes alongside an unknown decision must NOT change template:
    the unknown wording is non-negotiable."""

    out = build_explanation(
        ExplanationInput(
            decision=DecisionLabel.unknown,
            top=top,
            look_alikes=("Stub Manufacturer C Stub System E",),
        )
    )
    assert "Look-alike" not in out
    assert "too low to suggest" in out


def test_deterministic_same_input_same_output(top: TopPrediction) -> None:
    inp = ExplanationInput(decision=DecisionLabel.confident, top=top, look_alikes=())
    a = build_explanation(inp)
    b = build_explanation(inp)
    assert a == b


@pytest.mark.parametrize(
    "kind,decision,has_la",
    [
        (TemplateKind.confident, DecisionLabel.confident, False),
        (TemplateKind.review_no_lookalikes, DecisionLabel.review_required, False),
        (TemplateKind.review_with_lookalikes, DecisionLabel.review_required, True),
        (TemplateKind.unknown, DecisionLabel.unknown, False),
    ],
)
def test_template_selection_is_complete(
    kind: TemplateKind, decision: DecisionLabel, has_la: bool, top: TopPrediction
) -> None:
    look_alikes = ("Stub Manufacturer B Stub System C",) if has_la else ()
    out = build_explanation(ExplanationInput(decision=decision, top=top, look_alikes=look_alikes))
    # The output must materially match the chosen template (up to slot
    # substitutions). We confirm this by checking the static prefix.
    template = TEMPLATES[kind]
    static_prefix = template.split("{", 1)[0]
    assert out.startswith(static_prefix)


def test_disallowed_slot_chars_rejected(top: TopPrediction) -> None:
    bad = TopPrediction(
        manufacturer="injected\n<script>alert(1)</script>",
        system=top.system,
        connection=top.connection,
    )
    with pytest.raises(ValueError):
        build_explanation(
            ExplanationInput(decision=DecisionLabel.confident, top=bad, look_alikes=())
        )


def test_empty_slot_rejected(top: TopPrediction) -> None:
    bad = TopPrediction(manufacturer="", system=top.system, connection=top.connection)
    with pytest.raises(ValueError):
        build_explanation(
            ExplanationInput(decision=DecisionLabel.confident, top=bad, look_alikes=())
        )


def test_no_llm_import_in_templates_module() -> None:
    """Defence-in-depth: the templates module's source must not reference
    any known generative-text dependency."""

    spec = importlib.util.find_spec("app.explanation.templates")
    assert spec is not None and spec.origin
    source = Path(spec.origin).read_text(encoding="utf-8")
    forbidden = (
        "openai",
        "anthropic",
        "transformers",
        "langchain",
        "llama",
        "ollama",
        "google.generativeai",
        "cohere",
        "huggingface_hub",
    )
    found = [name for name in forbidden if name.lower() in source.lower()]
    assert not found, f"explanation engine must stay LLM-free, found: {found}"


def test_banner_string_matches_contract_const() -> None:
    """The banner constant in this module must be the exact contract
    banner string. Drift here breaks the safety-invariant tripwire in
    test_contract_examples."""

    import yaml  # local to keep this module dependency-light.

    contract_path = Path(__file__).resolve().parents[2] / "shared" / "contract" / "openapi.yaml"
    contract = yaml.safe_load(contract_path.read_text())
    schemas = contract["components"]["schemas"]
    assert POC_BANNER == schemas["AnalyzeResponse"]["properties"]["warning_banner"]["const"]
    assert POC_BANNER == schemas["Implant"]["properties"]["warning"]["const"]
