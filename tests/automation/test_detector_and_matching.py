"""Tests for template matchers, optional OCR hook, and anchor-based StateDetector (AC-P4-02)."""

from __future__ import annotations

from io import BytesIO
from typing import Sequence

from PIL import Image
import pytest

from agent.visual_automation import (
    AnchorKind,
    AnchorRole,
    AnchorSpec,
    Frame,
    MatcherUnavailableError,
    OcrTextMatch,
    OpenCvTemplateMatcher,
    PillowTemplateMatcher,
    Region,
    StateDetector,
    StateSpec,
    StateStatus,
    TemplateMatchResult,
    create_default_matcher,
    opencv_available,
)
from agent.visual_automation.vision.matching import _find_exact_row_candidates, clamp_unit_score

from .conftest import crop_png, make_png


class _StubOcrHook:
    def __init__(self, hits: Sequence[OcrTextMatch]) -> None:
        self._hits = list(hits)
        self.calls: list[Region | None] = []

    def extract_text(self, frame: Frame, *, region: Region | None = None) -> Sequence[OcrTextMatch]:
        self.calls.append(region)
        return list(self._hits)


def _add_mild_noise(png_bytes: bytes, delta: int = 8) -> bytes:
    with Image.open(BytesIO(png_bytes)) as img:
        rgb = img.convert("RGB")
        px = rgb.load()
        assert px is not None
        for y in range(rgb.height):
            for x in range(rgb.width):
                r, g, b = px[x, y]
                px[x, y] = (min(255, r + delta), max(0, g - delta), min(255, b + delta // 2))
        buf = BytesIO()
        rgb.save(buf, format="PNG")
        return buf.getvalue()


def test_pillow_matcher_exact_noisy_and_region_matching() -> None:
    frame_png = make_png(
        160,
        120,
        bg_rgb=(15, 20, 30),
        rects=[(60, 40, 24, 20, (220, 60, 40))],
    )
    template_png = crop_png(frame_png, 60, 40, 24, 20)
    matcher = PillowTemplateMatcher()

    exact = matcher.match(frame_png, template_png, threshold=0.95)
    assert exact.matched is True
    assert exact.score == pytest.approx(1.0)
    assert exact.bbox == Region(x=60, y=40, width=24, height=20)
    assert exact.backend == "pillow_fallback"

    noisy_frame = _add_mild_noise(frame_png, delta=8)
    noisy = matcher.match(noisy_frame, template_png, threshold=0.90)
    assert noisy.matched is True
    assert noisy.score > 0.94
    assert noisy.bbox == Region(x=60, y=40, width=24, height=20)

    # Shifted non-grid-aligned coordinates with noise (exercises coarse-to-fine refinement)
    shifted_png = make_png(
        160,
        120,
        bg_rgb=(15, 20, 30),
        rects=[(63, 42, 24, 20, (220, 60, 40))],
    )
    shifted_noisy = _add_mild_noise(shifted_png, delta=6)
    shifted_res = matcher.match(shifted_noisy, template_png, threshold=0.90)
    assert shifted_res.matched is True
    assert shifted_res.bbox == Region(x=63, y=42, width=24, height=20)

    # Matching inside ROI succeeds, outside ROI fails
    in_roi = matcher.match(frame_png, template_png, threshold=0.95, region=Region(50, 30, 50, 40))
    assert in_roi.matched is True
    assert in_roi.bbox == Region(x=60, y=40, width=24, height=20)

    out_roi = matcher.match(frame_png, template_png, threshold=0.95, region=Region(0, 0, 40, 40))
    assert out_roi.matched is False


def test_default_matcher_and_opencv_unavailable_behavior() -> None:
    default_matcher = create_default_matcher(prefer_opencv=True)
    if not opencv_available():
        assert default_matcher.backend_name == "pillow_fallback"
        with pytest.raises(MatcherUnavailableError):
            OpenCvTemplateMatcher()
    else:
        assert default_matcher.backend_name == "opencv"


def test_state_detector_required_optional_forbidden_and_uncertain() -> None:
    lobby_png = make_png(
        120,
        90,
        bg_rgb=(10, 15, 25),
        rects=[
            (10, 10, 20, 16, (40, 200, 80)),   # lobby green play button
            (90, 10, 16, 16, (230, 200, 40)),  # optional yellow badge
        ],
    )
    play_tmpl = crop_png(lobby_png, 10, 10, 20, 16)
    badge_tmpl = crop_png(lobby_png, 90, 10, 16, 16)

    # Popup screen contains the lobby button PLUS a forbidden modal red banner
    popup_png = make_png(
        120,
        90,
        bg_rgb=(10, 15, 25),
        rects=[
            (10, 10, 20, 16, (40, 200, 80)),
            (40, 35, 36, 20, (220, 30, 30)),   # forbidden red popup
        ],
    )
    popup_tmpl = crop_png(popup_png, 40, 35, 36, 20)

    blank_png = make_png(120, 90, bg_rgb=(10, 15, 25))

    lobby_state = StateSpec(
        name="lobby",
        anchors=(
            AnchorSpec(
                name="play_btn",
                role=AnchorRole.REQUIRED,
                kind=AnchorKind.TEMPLATE,
                template_bytes=play_tmpl,
                region=Region(5, 5, 30, 26),
                threshold=0.95,
            ),
            AnchorSpec(
                name="event_badge",
                role=AnchorRole.OPTIONAL,
                kind=AnchorKind.TEMPLATE,
                template_bytes=badge_tmpl,
                region=Region(85, 5, 26, 26),
                threshold=0.95,
            ),
            AnchorSpec(
                name="error_popup",
                role=AnchorRole.FORBIDDEN,
                kind=AnchorKind.TEMPLATE,
                template_bytes=popup_tmpl,
                region=Region(35, 30, 46, 30),
                threshold=0.95,
            ),
        ),
    )

    detector = StateDetector([lobby_state], template_matcher=PillowTemplateMatcher())

    # 1. Valid lobby frame -> MATCHED
    res_lobby = detector.detect(Frame(image_bytes=lobby_png, width=120, height=90))
    assert res_lobby.status is StateStatus.MATCHED
    assert res_lobby.state_name == "lobby"
    assert res_lobby.confidence == pytest.approx(1.0)
    assert res_lobby.scores[0].optional_matched == 1

    # 2. Forbidden popup present -> vetoed -> UNCERTAIN (forbidden_veto)
    res_popup = detector.detect(Frame(image_bytes=popup_png, width=120, height=90))
    assert res_popup.status is StateStatus.UNCERTAIN
    assert res_popup.state_name is None
    assert res_popup.reason == "forbidden_veto"
    assert res_popup.scores[0].vetoed_by_forbidden is True

    # 3. Blank frame -> UNCERTAIN (no_state_matched)
    res_blank = detector.detect(Frame(image_bytes=blank_png, width=120, height=90))
    assert res_blank.status is StateStatus.UNCERTAIN
    assert res_blank.state_name is None
    assert res_blank.reason == "no_state_matched"


def test_state_detector_ambiguous_states_become_uncertain() -> None:
    frame_png = make_png(100, 80, rects=[(10, 10, 20, 20, (50, 180, 220))])
    tmpl = crop_png(frame_png, 10, 10, 20, 20)

    state_a = StateSpec(
        name="shop_tab_a",
        anchors=(AnchorSpec(name="common", template_bytes=tmpl, region=Region(5, 5, 30, 30), threshold=0.9),),
    )
    state_b = StateSpec(
        name="shop_tab_b",
        anchors=(AnchorSpec(name="common", template_bytes=tmpl, region=Region(5, 5, 30, 30), threshold=0.9),),
    )
    detector = StateDetector([state_a, state_b], template_matcher=PillowTemplateMatcher(), ambiguity_margin=0.05)

    res = detector.detect(Frame(image_bytes=frame_png, width=100, height=80))
    assert res.status is StateStatus.UNCERTAIN
    assert res.state_name is None
    assert res.reason == "ambiguous_states"
    assert set(res.ambiguous_candidates) == {"shop_tab_a", "shop_tab_b"}


def test_state_detector_ocr_assist_hook_and_graceful_missing_hook() -> None:
    frame = Frame(image_bytes=make_png(100, 60), width=100, height=60)
    settings_state = StateSpec(
        name="settings",
        anchors=(
            AnchorSpec(
                name="title_ocr",
                role=AnchorRole.REQUIRED,
                kind=AnchorKind.OCR,
                ocr_text="settings",
                threshold=0.80,
                region=Region(0, 0, 100, 25),
            ),
        ),
    )

    # Without OCR hook configured: no crash, cleanly UNCERTAIN with diagnostic error
    no_ocr_detector = StateDetector([settings_state], ocr_hook=None)
    no_ocr_res = no_ocr_detector.detect(frame)
    assert no_ocr_res.status is StateStatus.UNCERTAIN
    assert no_ocr_res.scores[0].anchor_matches[0].error == "ocr_hook is not configured"

    # With OCR hook returning matching text above threshold -> MATCHED
    hook = _StubOcrHook([OcrTextMatch(text="Game Settings", confidence=0.93, bbox=Region(10, 4, 70, 16))])
    ocr_detector = StateDetector([settings_state], ocr_hook=hook)
    res = ocr_detector.detect(frame)
    assert res.status is StateStatus.MATCHED
    assert res.state_name == "settings"
    assert res.confidence == pytest.approx(0.93)
    assert hook.calls == [Region(0, 0, 100, 25)]


def test_state_detector_handles_missing_template_file_gracefully(tmp_path) -> None:
    missing_path = tmp_path / "does_not_exist.png"
    state = StateSpec(
        name="missing_tmpl_state",
        anchors=(AnchorSpec(name="missing_btn", template_path=missing_path, threshold=0.9),),
    )
    detector = StateDetector([state], template_matcher=PillowTemplateMatcher())
    res = detector.detect(Frame(image_bytes=make_png(80, 60), width=80, height=60))
    assert res.status is StateStatus.UNCERTAIN
    assert res.reason == "no_state_matched"
    assert res.scores[0].anchor_matches[0].error is not None
    assert "template_load_error" in res.scores[0].anchor_matches[0].error


def test_nan_and_inf_scores_never_false_match() -> None:
    assert clamp_unit_score(float("nan")) == 0.0
    assert clamp_unit_score(float("inf")) == 0.0
    assert clamp_unit_score(float("-inf")) == 0.0

    frame = Frame(image_bytes=make_png(80, 60), width=80, height=60)
    ocr_state = StateSpec(
        name="ocr_nan",
        anchors=(AnchorSpec(name="txt", kind=AnchorKind.OCR, ocr_text="Play", threshold=0.8),),
    )
    ocr_detector = StateDetector([ocr_state], ocr_hook=_StubOcrHook([OcrTextMatch(text="Play", confidence=float("nan"))]))
    ocr_res = ocr_detector.detect(frame)
    assert ocr_res.status is StateStatus.UNCERTAIN
    assert ocr_res.scores[0].anchor_matches[0].score == 0.0
    assert ocr_res.scores[0].anchor_matches[0].matched is False

    class _NanMatcher:
        backend_name = "nan_stub"

        def match(self, frame_bytes: bytes, template_bytes: bytes, *, threshold: float = 0.85, region: Region | None = None) -> TemplateMatchResult:
            return TemplateMatchResult(matched=True, score=float("nan"), bbox=None, backend=self.backend_name)

    tmpl_state = StateSpec(
        name="tmpl_nan",
        anchors=(AnchorSpec(name="btn", template_bytes=make_png(10, 10), threshold=0.8),),
    )
    tmpl_detector = StateDetector([tmpl_state], template_matcher=_NanMatcher())
    tmpl_res = tmpl_detector.detect(frame)
    assert tmpl_res.status is StateStatus.UNCERTAIN
    assert tmpl_res.scores[0].anchor_matches[0].score == 0.0
    assert tmpl_res.scores[0].anchor_matches[0].matched is False


def test_exact_row_candidates_does_not_skip_pixel_boundary() -> None:
    # Byte stream: [99, 10, 20, 10, 20, 10] -> false match at idx=1 (idx%3==1), true pixel at idx=3 (x=1, y=0)
    search_img = Image.frombytes("RGB", (2, 1), bytes([99, 10, 20, 10, 20, 10]))
    tmpl_img = Image.frombytes("RGB", (1, 1), bytes([10, 20, 10]))
    assert _find_exact_row_candidates(search_img, tmpl_img) == [(1, 0)]


