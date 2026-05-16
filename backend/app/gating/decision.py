"""Confidence + unknown decision rule.

Inputs:
  * `predictions`  — ranked descending by confidence (top-1 first).
  * `confidence_threshold` — top-1 must clear this or `unknown` wins.
  * `margin_threshold` — top-1 minus top-2 must clear this or
    `review_required` wins (even if top-1 is high in absolute terms).

Decision precedence (strict order):
  1. `unknown`           if top-1 < confidence_threshold
  2. `review_required`   if (top-1 - top-2) < margin_threshold
  3. `confident`

Empty `predictions` is a programming error and raises `ValueError`.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from enum import StrEnum

DEFAULT_CONFIDENCE_THRESHOLD: float = 0.60
DEFAULT_MARGIN_THRESHOLD: float = 0.10


class GateDecision(StrEnum):
    """Mirror of `contract.Decision`. Local copy keeps this module
    importable without the API layer."""

    confident = "confident"
    review_required = "review_required"
    unknown = "unknown"


@dataclass(frozen=True)
class GatedPrediction:
    """One prediction's confidence. Manufacturer / system are kept opaque
    so the rule stays purely about probabilities."""

    confidence: float


@dataclass(frozen=True)
class Gate:
    """Threshold pair. Built from `Settings` at the call site."""

    confidence_threshold: float = DEFAULT_CONFIDENCE_THRESHOLD
    margin_threshold: float = DEFAULT_MARGIN_THRESHOLD


def _check(value: float, *, field: str) -> float:
    if not (0.0 <= value <= 1.0):
        raise ValueError(f"{field} must be in [0, 1], got {value}")
    return value


def decide(
    predictions: Sequence[GatedPrediction],
    gate: Gate = Gate(),
) -> GateDecision:
    """Apply the gate to a ranked prediction list. Pure function."""

    if not predictions:
        raise ValueError("predictions must not be empty")

    _check(gate.confidence_threshold, field="confidence_threshold")
    _check(gate.margin_threshold, field="margin_threshold")

    top1 = predictions[0]
    _check(top1.confidence, field="top1.confidence")

    if top1.confidence < gate.confidence_threshold:
        return GateDecision.unknown

    # If there is no top-2 we cannot evaluate the margin — treat that as
    # 'no ambiguity available' and let the confidence threshold be the
    # sole gate.
    if len(predictions) < 2:
        return GateDecision.confident

    top2 = predictions[1]
    _check(top2.confidence, field="top2.confidence")

    if (top1.confidence - top2.confidence) < gate.margin_threshold:
        return GateDecision.review_required

    return GateDecision.confident
