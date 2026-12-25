"""PNG helpers shared by the QA run modules (decode, size, crop).

Responsibility: in-memory image bytes only. No storage, device or report knowledge,
so ``qa_ocr``, ``qa_report`` and ``qa_runner`` can all depend on it.
"""
from __future__ import annotations

import io

from PIL import Image

from agent.visual_automation.core.coordinates import Resolution
from agent.visual_automation.core.models import Region

__all__ = ["_crop_png", "_png_resolution", "_to_png"]

_PNG_SIG = b"\x89PNG\r\n\x1a\n"


def _to_png(data: bytes) -> bytes:
    if data.startswith(_PNG_SIG):
        return data
    with Image.open(io.BytesIO(data)) as img:
        buf = io.BytesIO()
        img.convert("RGB").save(buf, format="PNG")
        return buf.getvalue()


def _png_resolution(png: bytes) -> Resolution | None:
    try:
        with Image.open(io.BytesIO(png)) as img:
            return Resolution(width=img.width, height=img.height)
    except Exception:
        return None


def _crop_png(png: bytes, region: Region, *, pad: int = 0) -> tuple[bytes, int, int] | None:
    with Image.open(io.BytesIO(png)) as raw:
        img = raw.convert("RGB")
    clipped = region.clip_to(img.width, img.height)
    if clipped is None:
        return None
    crop = img.crop((clipped.x, clipped.y, clipped.right, clipped.bottom))
    if pad > 0:
        fill = crop.getpixel((0, 0))
        padded = Image.new("RGB", (crop.width + 2 * pad, crop.height + 2 * pad), fill)
        padded.paste(crop, (pad, pad))
        crop = padded
    buf = io.BytesIO()
    crop.save(buf, format="PNG")
    return buf.getvalue(), crop.width, crop.height
