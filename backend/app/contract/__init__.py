"""Public re-exports for the contract-generated Pydantic models.

`shared/contract/openapi.yaml` is the source of truth. `models.py` is regenerated
by `scripts/generate-contract.sh`; this module simply gives the awkward
generator-assigned names (`Status1`, `Verdict1`, ...) friendlier handles so
application code stays readable.
"""

from __future__ import annotations

from .generated import models as _m

# Top-level request/response shapes.
AnalyzeRequest = _m.AnalyzeRequest
AnalyzeResponse = _m.AnalyzeResponse
CaseListResponse = _m.CaseListResponse
CaseSummary = _m.CaseSummary
ClientHints = _m.ClientHints
QualityGate = _m.QualityGate
CatalogRefs = _m.CatalogRefs
CorrectedLabel = _m.CorrectedLabel
Error = _m.Error
FeedbackRequest = _m.FeedbackRequest
FeedbackResponse = _m.FeedbackResponse
HealthResponse = _m.HealthResponse
Implant = _m.Implant
LoginRequest = _m.LoginRequest
LoginResponse = _m.LoginResponse
ModelVersions = _m.ModelVersions
Prediction = _m.Prediction
BoxItem = _m.BoxItem

# Enums — generator picks `Status`, `Status1`, `Verdict`, `Verdict1` based on
# declaration order; alias to readable names.
HealthStatus = _m.Status  # always "ok" on /health.
AnalyzeStatus = _m.Status1  # ok | no_implants_detected
ImageQuality = _m.ImageQuality  # acceptable | warn | reject
Decision = _m.Decision  # confident | review_required | unknown
TopDecision = _m.TopDecision  # same as Decision but on CaseSummary
QualityGateVerdict = _m.Verdict  # pass | warn
FeedbackVerdict = _m.Verdict1  # correct | wrong | corrected
ModelSource = _m.Source  # stub | real

__all__ = [
    "AnalyzeRequest",
    "AnalyzeResponse",
    "AnalyzeStatus",
    "BoxItem",
    "CaseListResponse",
    "CaseSummary",
    "CatalogRefs",
    "ClientHints",
    "CorrectedLabel",
    "Decision",
    "Error",
    "FeedbackRequest",
    "FeedbackResponse",
    "FeedbackVerdict",
    "HealthResponse",
    "HealthStatus",
    "ImageQuality",
    "Implant",
    "LoginRequest",
    "LoginResponse",
    "ModelSource",
    "ModelVersions",
    "Prediction",
    "QualityGate",
    "QualityGateVerdict",
    "TopDecision",
]
