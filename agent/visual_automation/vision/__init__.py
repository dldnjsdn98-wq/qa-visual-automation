"""Phase 4 vision layer: template matching and state detection (no device I/O)."""

from .counterpart import CounterpartResult, find_counterpart
from .detector import StateDetector, TemplateLoader
from .diff import (
    RoiComparisonResult,
    VisualDiffResult,
    compare_roi,
    compute_visual_diff,
)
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
    "CounterpartResult",
    "OcrHook",
    "OcrTextMatch",
    "OpenCvTemplateMatcher",
    "PillowTemplateMatcher",
    "RoiComparisonResult",
    "StateDetector",
    "TemplateLoader",
    "TemplateMatchResult",
    "TemplateMatcher",
    "VisualDiffResult",
    "clamp_unit_score",
    "compare_roi",
    "compute_visual_diff",
    "create_default_matcher",
    "find_counterpart",
    "opencv_available",
]
