"""Deterministic templates.

The whole point of this module: no free-text path. Every explanation comes
from one of the four templates in `TEMPLATES`. The selection rule is a
deterministic mapping of (decision, has-look-alikes) → template.

These are **product** strings. Any wording change is a contract-adjacent
change that needs to be reviewed alongside the contract / safety
invariants — this is why the templates are constants and the test in
`test_explanation.py` snapshots them.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

# The exact POC banner phrase, kept in sync with the contract's
# `warning_banner` / per-implant `warning` const strings.
POC_BANNER: str = "POC — not for clinical use, synthetic data only."


class DecisionLabel(StrEnum):
    """Mirror of `contract.Decision` — duplicated here so this module is
    self-contained and importable in tests that do not pull in the API
    layer."""

    confident = "confident"
    review_required = "review_required"
    unknown = "unknown"


class TemplateKind(StrEnum):
    confident = "confident"
    review_with_lookalikes = "review_with_lookalikes"
    review_no_lookalikes = "review_no_lookalikes"
    unknown = "unknown"


# Fixed template set. `{...}` slots are filled from a structured input —
# no f-string interpolation of unbounded content is allowed.
TEMPLATES: dict[TemplateKind, str] = {
    TemplateKind.confident: (
        "Closest match: {manufacturer} {system} (high confidence). "
        "Connection family: {connection}. {banner}"
    ),
    TemplateKind.review_with_lookalikes: (
        "Closest match: {manufacturer} {system} (moderate confidence). "
        "Look-alike systems: {look_alikes}. Connection family: {connection}. {banner}"
    ),
    TemplateKind.review_no_lookalikes: (
        "Closest match: {manufacturer} {system} (moderate confidence). "
        "Connection family: {connection}. {banner}"
    ),
    TemplateKind.unknown: (
        "Confidence is too low to suggest a system. "
        "Re-take with higher resolution and tighter crop. {banner}"
    ),
}


# Allowed substring whitelist for slot values. Any value containing chars
# outside this set is rejected (defence-in-depth against a future caller
# that smuggles arbitrary text into the explanation).
_SLOT_ALLOWED = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 -_./,'()&")


@dataclass(frozen=True)
class TopPrediction:
    manufacturer: str
    system: str
    connection: str


@dataclass(frozen=True)
class ExplanationInput:
    decision: DecisionLabel
    top: TopPrediction
    look_alikes: tuple[str, ...] = ()


def _validate_slot(value: str, *, field: str) -> str:
    if not value:
        raise ValueError(f"explanation slot {field!r} must be non-empty")
    illegal = set(value) - _SLOT_ALLOWED
    if illegal:
        raise ValueError(
            f"explanation slot {field!r} contains disallowed characters {sorted(illegal)!r}"
        )
    return value


def _select_template(*, decision: DecisionLabel, has_look_alikes: bool) -> TemplateKind:
    if decision is DecisionLabel.confident:
        return TemplateKind.confident
    if decision is DecisionLabel.unknown:
        return TemplateKind.unknown
    # review_required
    return (
        TemplateKind.review_with_lookalikes
        if has_look_alikes
        else TemplateKind.review_no_lookalikes
    )


def build_explanation(inp: ExplanationInput) -> str:
    """Produce the explanation string for one detected implant.

    Deterministic: same input → byte-identical output. Pure: no I/O, no
    randomness, no clock reads, no env reads.
    """

    template_kind = _select_template(decision=inp.decision, has_look_alikes=bool(inp.look_alikes))
    template = TEMPLATES[template_kind]

    if template_kind is TemplateKind.unknown:
        # The unknown template has only a banner slot — top prediction is
        # intentionally NOT surfaced (safety invariant: never present a
        # low-confidence guess as if it were an answer).
        return template.format(banner=POC_BANNER)

    manufacturer = _validate_slot(inp.top.manufacturer, field="manufacturer")
    system = _validate_slot(inp.top.system, field="system")
    connection = _validate_slot(inp.top.connection, field="connection")

    if template_kind is TemplateKind.review_with_lookalikes:
        validated = ", ".join(_validate_slot(a, field="look_alike") for a in inp.look_alikes)
        return template.format(
            manufacturer=manufacturer,
            system=system,
            connection=connection,
            look_alikes=validated,
            banner=POC_BANNER,
        )

    return template.format(
        manufacturer=manufacturer,
        system=system,
        connection=connection,
        banner=POC_BANNER,
    )
