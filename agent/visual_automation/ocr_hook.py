"""Concrete OcrHook implementation bridging Phase 4 StateDetector to Phase 3 worker.ocr."""

from __future__ import annotations

from hashlib import sha256
from io import BytesIO
import os
from pathlib import Path
import platform
from typing import Any, Callable, Mapping, Sequence

from PIL import Image

from .core.errors import AdapterError
from .core.models import Frame, Region
from .vision.matching import OcrTextMatch, clamp_unit_score


OcrExecuteFn = Callable[[bytes, Mapping[str, object], Mapping[str, object]], Mapping[str, Any]]


def _select_default_profile_manifest(ocr_language: str) -> Mapping[str, Any]:
    """Select an available qualified registered OCR profile for the current OS."""
    from worker.ocr.profiles import iter_profile_documents

    current_os = platform.system()
    candidates = [
        doc
        for doc in sorted(iter_profile_documents(), key=lambda d: d.profile_id)
        if doc.production_eligible and doc.availability == "AVAILABLE"
    ]
    if not candidates:
        raise AdapterError(f"No available OCR profile found for platform '{current_os}'")

    lang_lower = ocr_language.strip().lower()
    if lang_lower.startswith("ko"):
        for doc in candidates:
            if "korean" in doc.profile_id:
                return doc.manifest
    for doc in candidates:
        if "unified" in doc.profile_id:
            return doc.manifest
    return candidates[0].manifest


class WorkerOcrHook:
    """Phase 4 OcrHook backed by Phase 3 ``worker.ocr.ocr_execute``.

    Keeps the Phase 4 black-box boundary intact: only operates on captured
    screenshot image bytes (optionally cropped to the anchor ROI) and converts
    Phase 3 OCR output regions back to full-frame ``Region`` coordinates.
    """

    def __init__(
        self,
        *,
        profile_id: str | None = None,
        profile_manifest: Mapping[str, Any] | None = None,
        locale_code: str = "en",
        ocr_language: str = "en",
        executor: OcrExecuteFn | None = None,
    ) -> None:
        if not isinstance(locale_code, str) or not locale_code.strip():
            raise ValueError("locale_code must be a non-empty string")
        if not isinstance(ocr_language, str) or not ocr_language.strip():
            raise ValueError("ocr_language must be a non-empty string")
        if profile_id is not None and profile_manifest is not None:
            raise ValueError("Provide either profile_id or profile_manifest, not both")

        self._profile_id = profile_id
        self._profile_manifest = dict(profile_manifest) if profile_manifest is not None else None
        self._locale_code = locale_code.strip()
        self._ocr_language = ocr_language.strip()
        self._executor = executor

    @property
    def locale_code(self) -> str:
        return self._locale_code

    @property
    def ocr_language(self) -> str:
        return self._ocr_language

    def _resolve_manifest(self) -> Mapping[str, Any]:
        if self._profile_manifest is not None:
            return self._profile_manifest

        from worker.ocr.profiles import load_profile_document

        if self._profile_id is not None:
            try:
                doc = load_profile_document(self._profile_id)
            except Exception as exc:
                raise AdapterError(
                    f"Failed to load OCR profile '{self._profile_id}': {exc}"
                ) from exc
            if doc.availability != "AVAILABLE":
                raise AdapterError(
                    f"OCR profile '{self._profile_id}' is unavailable: {doc.unavailable_code}"
                )
            self._profile_manifest = dict(doc.manifest)
            return self._profile_manifest

        self._profile_manifest = dict(_select_default_profile_manifest(self._ocr_language))
        return self._profile_manifest

    def _run_ocr(
        self,
        image_bytes: bytes,
        facts: Mapping[str, object],
        manifest: Mapping[str, Any],
    ) -> Mapping[str, Any]:
        if self._executor is not None:
            return self._executor(image_bytes, facts, manifest)

        from worker.ocr import ocr_execute

        # Ensure PaddleX cache stays inside a writable local path if not configured.
        if not os.environ.get("PADDLE_PDX_CACHE_HOME"):
            default_cache = Path.cwd() / ".pytest_cache" / "phase3-ocr-05" / "model-cache"
            if default_cache.is_dir():
                os.environ["PADDLE_PDX_CACHE_HOME"] = str(default_cache)
        return ocr_execute(image_bytes, facts, manifest)

    def extract_text(
        self,
        frame: Frame,
        *,
        region: Region | None = None,
    ) -> Sequence[OcrTextMatch]:
        offset_x = 0
        offset_y = 0
        target_bytes = frame.image_bytes
        target_w = frame.width
        target_h = frame.height
        mime_type = frame.media_type

        if region is not None:
            clipped = region.clip_to(frame.width, frame.height)
            if clipped is None:
                return ()
            offset_x = clipped.x
            offset_y = clipped.y
            try:
                with Image.open(BytesIO(frame.image_bytes)) as raw_img:
                    cropped = raw_img.convert("RGB").crop(
                        (clipped.x, clipped.y, clipped.right, clipped.bottom)
                    )
                    buf = BytesIO()
                    cropped.save(buf, format="PNG")
                    target_bytes = buf.getvalue()
                    target_w = cropped.width
                    target_h = cropped.height
                    mime_type = "image/png"
            except Exception as exc:
                raise AdapterError(f"Failed to crop frame for OCR region: {exc}") from exc

        facts: dict[str, object] = {
            "source_sha256": sha256(target_bytes).hexdigest(),
            "size": len(target_bytes),
            "width": target_w,
            "height": target_h,
            "mime_type": mime_type,
            "locale_code": self._locale_code,
            "ocr_language": self._ocr_language,
        }
        manifest = self._resolve_manifest()
        output = self._run_ocr(target_bytes, facts, manifest)

        raw_regions = output.get("regions") if isinstance(output, Mapping) else None
        if not isinstance(raw_regions, Sequence) or isinstance(raw_regions, (str, bytes)):
            raise AdapterError("OCR output did not contain a valid regions sequence")

        matches: list[OcrTextMatch] = []
        for item in raw_regions:
            if not isinstance(item, Mapping):
                continue
            text = item.get("text")
            if not isinstance(text, str) or not text:
                continue
            conf = clamp_unit_score(item.get("confidence", 0.0))
            raw_bbox = item.get("bbox")
            hit_bbox: Region | None = None
            if isinstance(raw_bbox, Mapping):
                try:
                    bx = int(raw_bbox["x"])
                    by = int(raw_bbox["y"])
                    bw = int(raw_bbox["width"])
                    bh = int(raw_bbox["height"])
                    if bx >= 0 and by >= 0 and bw > 0 and bh > 0:
                        hit_bbox = Region(
                            x=offset_x + bx,
                            y=offset_y + by,
                            width=bw,
                            height=bh,
                        )
                except (KeyError, TypeError, ValueError):
                    hit_bbox = None
            matches.append(OcrTextMatch(text=text, confidence=conf, bbox=hit_bbox))
        return tuple(matches)
