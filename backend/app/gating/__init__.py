"""Confidence + unknown gate (T1.6).

Pure function. Given a ranked list of top predictions, returns the
contract `Decision` enum value: `confident`, `review_required`, or
`unknown`. Two thresholds drive the rule:

  * `confidence_threshold` — top-1 must clear this or the gate falls
    into `unknown`.
  * `margin_threshold` — top-1 minus top-2 must clear this or the gate
    falls into `review_required` even when top-1 is high.

The function is **the only place** a prediction becomes 'a definitive
answer'. The safety invariant 'never present a low-confidence guess as
an answer' is enforced here, not by caller discipline.
"""

from .decision import (
    DEFAULT_CONFIDENCE_THRESHOLD,
    DEFAULT_MARGIN_THRESHOLD,
    Gate,
    GateDecision,
    GatedPrediction,
    decide,
)

__all__ = [
    "DEFAULT_CONFIDENCE_THRESHOLD",
    "DEFAULT_MARGIN_THRESHOLD",
    "Gate",
    "GateDecision",
    "GatedPrediction",
    "decide",
]
