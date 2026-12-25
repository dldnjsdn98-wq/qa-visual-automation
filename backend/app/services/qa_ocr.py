"""ROI OCR for QA runs: local cached PaddleOCR in a ``shell=False`` subprocess.

Responsibility: interpreter/model lookup, OCR profile selection per OS and language,
the process-wide subprocess concurrency limit, and text extraction for one region.
Extraction never raises; it degrades to ``(None, reason)``.

Change here: OCR engine options, profiles, timeouts, concurrency, reading order.
"""
from __future__ import annotations

import json
import os
import platform
import subprocess
import threading
from pathlib import Path
from typing import Any, Callable

from agent.visual_automation.core.models import Region
from backend.app import runtime_paths
from backend.app.services.qa_image import _crop_png

__all__ = [
    "DEFAULT_OCR_MAX_CONCURRENCY",
    "MAX_OCR_CONCURRENCY_CAP",
    "OCR_PROFILE_KO",
    "OCR_PROFILE_UNIFIED",
    "OCR_TIMEOUT_S",
    "OcrExtractor",
    "extract_roi_ocr_text",
    "get_ocr_max_concurrency",
    "reset_ocr_semaphore",
    "resolve_ocr_profile_id",
]

REPO_ROOT = Path(__file__).resolve().parents[3]

OCR_TIMEOUT_S = 45
DEFAULT_OCR_MAX_CONCURRENCY = 2
MAX_OCR_CONCURRENCY_CAP = 8
OCR_PROFILE_KO = "paddleocr-korean-medium-windows-amd64-cpython312-v1"
OCR_PROFILE_UNIFIED = "paddleocr-unified-medium-windows-amd64-cpython312-v1"

OcrExtractor = Callable[..., "tuple[str | None, str | None]"]


def get_ocr_max_concurrency() -> int:
    """Resolve the process-wide PaddleOCR subprocess concurrency limit (1..8, default 2)."""
    raw = os.environ.get("QA_OCR_MAX_CONCURRENCY", "").strip()
    if not raw:
        return DEFAULT_OCR_MAX_CONCURRENCY
    try:
        value = int(raw)
    except ValueError:
        return DEFAULT_OCR_MAX_CONCURRENCY
    return max(1, min(MAX_OCR_CONCURRENCY_CAP, value))


_OCR_SEMAPHORE = threading.BoundedSemaphore(get_ocr_max_concurrency())


def reset_ocr_semaphore(limit: int | None = None) -> int:
    """Rebuild the OCR concurrency semaphore (mainly for tests / runtime tuning)."""
    global _OCR_SEMAPHORE
    bound = get_ocr_max_concurrency() if limit is None else max(1, min(MAX_OCR_CONCURRENCY_CAP, int(limit)))
    _OCR_SEMAPHORE = threading.BoundedSemaphore(bound)
    return bound


_OCR_CHILD = r"""
import io, json, sys, hashlib
root, profile_id, lang = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0, root)
def emit(obj):
    sys.stdout.write("\n" + json.dumps(obj, ensure_ascii=True) + "\n")
    sys.stdout.flush()
try:
    data = sys.stdin.buffer.read()
    from PIL import Image
    with Image.open(io.BytesIO(data)) as im:
        w, h = im.size
    from worker.ocr import load_profile_document, ocr_execute
    doc = load_profile_document(profile_id)
    facts = {"source_sha256": hashlib.sha256(data).hexdigest(), "size": len(data), "width": w,
             "height": h, "mime_type": "image/png", "locale_code": lang, "ocr_language": lang}
    out = ocr_execute(data, facts, dict(doc.manifest))
    regions = [{"text": r.get("text"), "bbox": r.get("bbox")} for r in out.get("regions", []) if isinstance(r, dict)]
    emit({"ok": True, "regions": regions})
except BaseException as exc:
    emit({"ok": False, "error": type(exc).__name__ + ": " + str(getattr(exc, "code", "") or exc)[:200]})
"""


def _ocr_python() -> Path:
    # Explicit QA_OCR_PYTHON is returned verbatim (caller's is_file check reports
    # "ocr_interpreter_unavailable"); otherwise bundle -> app data -> legacy cache.
    configured = os.environ.get("QA_OCR_PYTHON")
    if configured:
        return Path(configured)
    path, _source = runtime_paths.resolve_ocr_python_path()
    return path if path is not None else runtime_paths.legacy_ocr_python_path()


def _ocr_model_root() -> Path:
    configured = os.environ.get("QA_OCR_MODEL_ROOT")
    if configured:
        return Path(configured)
    path, _source = runtime_paths.resolve_ocr_model_root_path()
    return path if path is not None else runtime_paths.legacy_ocr_model_root()


def resolve_ocr_profile_id(language: str, *, platform_system: str | None = None) -> str:
    """Resolve a qualified registered OCR profile for the target language and OS."""
    lang = (language or "ko").strip().lower()
    want_ko = lang.startswith("ko")
    target_os = platform.system() if platform_system is None else platform_system
    try:
        from worker.ocr.profiles import iter_profile_documents

        docs = [
            doc
            for doc in sorted(iter_profile_documents(), key=lambda d: d.profile_id)
            if doc.production_eligible
            and isinstance(doc.manifest.get("qualification"), dict)
            and doc.manifest["qualification"].get("status") == "QUALIFIED"
        ]
    except Exception:
        docs = []

    def _os_of(doc: Any) -> str | None:
        for opt in doc.manifest.get("engine_options") or []:
            if isinstance(opt, dict) and opt.get("name") == "platform_system":
                val = opt.get("value")
                return val if isinstance(val, str) else None
        return None

    os_docs = [d for d in docs if not target_os or _os_of(d) == target_os] or docs
    if want_ko:
        for doc in os_docs:
            if "korean" in doc.profile_id.lower():
                return doc.profile_id
    else:
        for doc in os_docs:
            if "unified" in doc.profile_id.lower():
                return doc.profile_id
    if os_docs:
        return os_docs[0].profile_id
    return OCR_PROFILE_KO if want_ko else OCR_PROFILE_UNIFIED


def _reading_order(regions: list[Any]) -> str:
    items: list[tuple[float, int, int, str]] = []
    for r in regions:
        if not isinstance(r, dict):
            continue
        text = r.get("text")
        if not isinstance(text, str) or not text.strip():
            continue
        bbox = r.get("bbox") if isinstance(r.get("bbox"), dict) else {}
        try:
            x, y, h = int(bbox.get("x", 0)), int(bbox.get("y", 0)), max(1, int(bbox.get("height", 1)))
        except (TypeError, ValueError):
            x, y, h = 0, 0, 1
        items.append((y + h / 2.0, h, x, text.strip()))
    items.sort(key=lambda t: (t[0], t[2]))
    rows: list[list[tuple[float, int, int, str]]] = []
    for it in items:
        if rows and abs(it[0] - rows[-1][0][0]) <= max(rows[-1][0][1], it[1]) / 2.0:
            rows[-1].append(it)
        else:
            rows.append([it])
    return " ".join(t[3] for row in rows for t in sorted(row, key=lambda t: t[2]))


def extract_roi_ocr_text(
    png_bytes: bytes,
    region: Region,
    *,
    language: str = "ko",
    ocr_extractor: OcrExtractor | None = None,
    cancel_check: Callable[[], bool] | None = None,
) -> tuple[str | None, str | None]:
    """Return ``(text, None)`` or ``(None, reason)``; never raises."""
    if ocr_extractor is not None:
        return _call_extractor(ocr_extractor, png_bytes, region, language)
    if cancel_check is not None and cancel_check():
        return None, "cancelled"
    try:
        cropped = _crop_png(png_bytes, region, pad=8)
    except Exception as exc:  # undecodable image
        return None, f"ocr_crop_failed: {type(exc).__name__}"
    if cropped is None:
        return None, "roi_outside_frame"
    python, model_root = _ocr_python(), _ocr_model_root()
    if not python.is_file():
        return None, "ocr_interpreter_unavailable"
    if not model_root.is_dir():
        return None, "ocr_model_unavailable"
    lang = (language or "ko").strip()
    profile = resolve_ocr_profile_id(lang)
    env = dict(os.environ)
    env.update({
        "QA_OCR_MODEL_ROOT": str(model_root),
        "PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK": "True",
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTHONIOENCODING": "utf-8",
    })
    env.setdefault("PADDLE_PDX_CACHE_HOME", str(model_root.parent))
    sem = _OCR_SEMAPHORE
    acquired = False
    try:
        while not sem.acquire(timeout=0.25):
            if cancel_check is not None and cancel_check():
                return None, "cancelled"
        acquired = True
        if cancel_check is not None and cancel_check():
            return None, "cancelled"
        completed = subprocess.run(
            [str(python), "-I", "-c", _OCR_CHILD, str(REPO_ROOT), profile, lang],
            input=cropped[0],
            capture_output=True,
            shell=False,
            timeout=OCR_TIMEOUT_S,
            env=env,
            cwd=str(REPO_ROOT),
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
    except subprocess.TimeoutExpired:
        return None, "ocr_timeout"
    except OSError as exc:
        return None, f"ocr_launch_failed: {exc.__class__.__name__}"
    finally:
        if acquired:
            sem.release()
    payload = None
    for line in reversed(completed.stdout.decode("utf-8", errors="replace").splitlines()):
        line = line.strip()
        if line.startswith("{"):
            try:
                payload = json.loads(line)
                break
            except json.JSONDecodeError:
                continue
    if not isinstance(payload, dict):
        return None, f"ocr_no_output (exit {completed.returncode})"
    if not payload.get("ok"):
        return None, f"ocr_failed: {payload.get('error', 'unknown')}"[:300]
    return _reading_order(payload.get("regions") or []), None


def _call_extractor(extractor: OcrExtractor, png: bytes, region: Region, language: str) -> tuple[str | None, str | None]:
    try:
        result = extractor(png, region, language=language)
    except Exception as exc:
        return None, f"ocr_error: {type(exc).__name__}: {exc}"[:300]
    if not isinstance(result, tuple) or len(result) != 2:
        return None, "ocr_error: extractor returned invalid result"
    text, reason = result
    return (text if isinstance(text, str) else None), (str(reason) if reason is not None else None)
