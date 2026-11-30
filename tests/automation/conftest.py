"""Shared synthetic PNG image helpers for visual automation tests."""

from __future__ import annotations

from io import BytesIO
from typing import Iterable

from PIL import Image, ImageDraw


def make_png(
    width: int,
    height: int,
    bg_rgb: tuple[int, int, int] = (20, 24, 32),
    rects: Iterable[tuple[int, int, int, int, tuple[int, int, int]]] = (),
) -> bytes:
    """Create a deterministic RGB PNG in memory with optional colored rectangles."""
    img = Image.new("RGB", (width, height), bg_rgb)
    draw = ImageDraw.Draw(img)
    for x, y, w, h, color in rects:
        draw.rectangle([x, y, x + w - 1, y + h - 1], fill=color)
    buf = BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def crop_png(png_bytes: bytes, x: int, y: int, width: int, height: int) -> bytes:
    """Crop a rectangular sub-image from PNG bytes as a template PNG."""
    with Image.open(BytesIO(png_bytes)) as img:
        cropped = img.crop((x, y, x + width, y + height))
        buf = BytesIO()
        cropped.save(buf, format="PNG")
        return buf.getvalue()
