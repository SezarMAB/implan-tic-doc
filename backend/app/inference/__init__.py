"""Inference layer — `InferenceSource` interface + stub implementation.

T1.3 ships the stub. T3.6 ships the real (YOLO11 + calibrated EfficientNetV2)
implementation behind the same interface so /analyze never needs to know
which is wired in.
"""

from .interface import (
    InferenceSource,
    StubAnalysis,
    StubDetection,
    StubPrediction,
)
from .stub import StubInferenceSource, load_stub_inference_source

__all__ = [
    "InferenceSource",
    "StubAnalysis",
    "StubDetection",
    "StubInferenceSource",
    "StubPrediction",
    "load_stub_inference_source",
]
