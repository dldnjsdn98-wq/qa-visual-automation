"""Phase 4 vision layer: template matching and state detection (no device I/O)."""

from .detector import StateDetector, TemplateLoader
from .matching import (
    OcrHook,
    OcrTextMatch,
    OpenCvTemplateMatcher,
    PillowTemplateMatcher,
    TemplateMatcher,
    TemplateMatchResult,
    clamp_unit_score,
    create_default_matcher,
    opencv_available,
)

__all__ = [
    "OcrHook",
    "OcrTextMatch",
    "OpenCvTemplateMatcher",
    "PillowTemplateMatcher",
    "StateDetector",
    "TemplateLoader",
    "TemplateMatchResult",
    "TemplateMatcher",
    "clamp_unit_score",
    "create_default_matcher",
    "opencv_available",
]
