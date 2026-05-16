"""T1.6 — Confidence + unknown gate.

Acceptance:
  * confident path
  * ambiguous (high top-1, small margin) → review_required
  * below-threshold (low top-1) → unknown
"""

from __future__ import annotations

import pytest

from app.gating import (
    DEFAULT_CONFIDENCE_THRESHOLD,
    DEFAULT_MARGIN_THRESHOLD,
    Gate,
    GateDecision,
    GatedPrediction,
    decide,
)


def _g(*confs: float) -> list[GatedPrediction]:
    return [GatedPrediction(confidence=c) for c in confs]


def test_clear_winner_is_confident() -> None:
    assert decide(_g(0.85, 0.10, 0.05)) is GateDecision.confident


def test_small_margin_is_review_required() -> None:
    """High top-1 but the runner-up is within `margin_threshold` →
    `review_required` (look-alike territory)."""

    assert decide(_g(0.65, 0.62, 0.10)) is GateDecision.review_required


def test_below_threshold_is_unknown() -> None:
    """Top-1 < confidence_threshold short-circuits the margin check."""

    assert decide(_g(0.45, 0.30, 0.25)) is GateDecision.unknown


def test_below_threshold_overrides_large_margin() -> None:
    """A clear winner that is *still* below the confidence floor must
    NOT be reported as confident — safety invariant."""

    assert decide(_g(0.55, 0.10, 0.05)) is GateDecision.unknown


def test_at_confidence_boundary_is_confident() -> None:
    # Equality on the threshold passes (>= semantics).
    assert decide(_g(0.60, 0.30, 0.10)) is GateDecision.confident


def test_margin_just_below_threshold_is_review_required() -> None:
    # 0.09 < 0.10 margin threshold → review_required even though top-1
    # is well above the confidence floor. (Boundary equality is avoided
    # in the test on purpose — float subtraction near the threshold is
    # not the system's contract; the contract is the gating semantics.)
    assert decide(_g(0.75, 0.66, 0.10)) is GateDecision.review_required


def test_margin_clearly_above_threshold_is_confident() -> None:
    assert decide(_g(0.85, 0.60, 0.10)) is GateDecision.confident


def test_single_prediction_uses_only_confidence_threshold() -> None:
    """Top-2 absent → margin is not evaluable. Fall back to confidence
    threshold."""

    assert decide(_g(0.80)) is GateDecision.confident
    assert decide(_g(0.40)) is GateDecision.unknown


def test_empty_predictions_raises() -> None:
    with pytest.raises(ValueError):
        decide([])


@pytest.mark.parametrize(
    "confs,expected",
    [
        # ([top1, top2, top3], expected decision)
        ([0.90, 0.05, 0.05], GateDecision.confident),
        ([0.62, 0.55, 0.05], GateDecision.review_required),
        ([0.30, 0.25, 0.20], GateDecision.unknown),
        ([0.61, 0.59, 0.00], GateDecision.review_required),
        ([0.59, 0.05, 0.05], GateDecision.unknown),
    ],
)
def test_truth_table(confs: list[float], expected: GateDecision) -> None:
    assert decide(_g(*confs)) is expected


def test_custom_gate_overrides_defaults() -> None:
    """A consumer with stricter thresholds should be able to enforce
    them without changing the call site contract."""

    strict = Gate(confidence_threshold=0.80, margin_threshold=0.25)
    # Would be 'confident' at defaults but is 'unknown' under strict.
    assert decide(_g(0.70, 0.10, 0.05), gate=strict) is GateDecision.unknown
    # Would be 'confident' at defaults; margin too small under strict.
    assert decide(_g(0.85, 0.70, 0.10), gate=strict) is GateDecision.review_required
    # Still confident.
    assert decide(_g(0.95, 0.50, 0.00), gate=strict) is GateDecision.confident


def test_pure_no_side_effects() -> None:
    """Calling decide() must not mutate its arguments and must be
    referentially transparent."""

    preds = _g(0.70, 0.55, 0.10)
    snapshot = list(preds)
    a = decide(preds)
    b = decide(preds)
    assert a is b
    assert preds == snapshot


def test_thresholds_must_be_in_unit_interval() -> None:
    with pytest.raises(ValueError):
        decide(_g(0.9, 0.1), gate=Gate(confidence_threshold=1.2))
    with pytest.raises(ValueError):
        decide(_g(0.9, 0.1), gate=Gate(margin_threshold=-0.1))


def test_confidence_must_be_in_unit_interval() -> None:
    with pytest.raises(ValueError):
        decide([GatedPrediction(confidence=1.5)])


def test_default_thresholds_documented() -> None:
    """The module exports the defaults so they can be referenced from
    Settings / docs without duplication."""

    assert DEFAULT_CONFIDENCE_THRESHOLD == 0.60
    assert DEFAULT_MARGIN_THRESHOLD == 0.10
