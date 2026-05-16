"""End-to-end analysis pipeline (T1.7).

Composes the stub inference, the confidence/unknown gate, the
deterministic explanation engine, and the catalog lookup into a single
function that turns image bytes + a DB session into a contract-shaped
`AnalyzeResponse` and persists the case + predictions + audit row.
"""

from .analyze import (
    POC_BANNER,
    AnalysisOutcome,
    run_analysis,
)

__all__ = ["POC_BANNER", "AnalysisOutcome", "run_analysis"]
