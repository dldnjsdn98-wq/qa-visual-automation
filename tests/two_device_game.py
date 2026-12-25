"""One fake game on two devices whose screens differ in size, shape, spacing and top bar."""
from __future__ import annotations

import functools
from io import BytesIO

from PIL import Image, ImageDraw, ImageFont

from agent.visual_automation.core.models import ActionKind, InputAction

SIZES = {"tab": (1520, 952), "pad": (1112, 834)}
LABELS = ("QUEST", "SHOP", "HEROES", "GUILD")
ITEMS = ("Potion", "Shield", "Bow")


def _layout(device: str) -> dict[str, float]:
    # Element sizes do not follow the screen size, and the pad has a browser bar on top.
    return {"unit": 1.0, "top": 0, "gap": 36} if device == "tab" else {"unit": 0.8, "top": 70, "gap": 22}


def spot(device: str, name: str) -> tuple[int, int]:
    """Center of a button on this device."""
    left, top, right, bottom = boxes(device)[name]
    return (left + right) // 2, (top + bottom) // 2


def boxes(device: str) -> dict[str, tuple[int, int, int, int]]:
    w, _ = SIZES[device]
    look = _layout(device)
    unit, top, gap = look["unit"], look["top"], look["gap"]
    out = {}
    card_w, card_h = (w - 3 * gap) / 2, 190 * unit
    for i, label in enumerate(LABELS):
        x, y = gap + (i % 2) * (card_w + gap), top + 150 * unit + (i // 2) * (card_h + gap)
        out[label] = (x, y, x + card_w, y + card_h)
    for i, item in enumerate(ITEMS):
        y = top + 150 * unit + i * (150 * unit + gap)
        out[item] = (gap, y, w - gap, y + 150 * unit)
        out[f"buy {item}"] = (w - gap - 220 * unit, y + 40 * unit, w - gap - 20 * unit, y + 110 * unit)
    out["ok"] = (w / 2 - 110 * unit, top + 560 * unit, w / 2 + 110 * unit, top + 630 * unit)
    return {name: tuple(round(v) for v in box) for name, box in out.items()}


@functools.lru_cache(maxsize=None)
def screen(device: str, state: str) -> bytes:
    w, h = SIZES[device]
    unit, top = _layout(device)["unit"], _layout(device)["top"]
    places = boxes(device)
    img = Image.new("RGB", (w, h), (22, 30, 66))
    draw = ImageDraw.Draw(img)

    def text(x: float, y: float, value: str, size: float, fill) -> None:
        draw.text((x, y), value, font=ImageFont.load_default(size=round(size * unit)), fill=fill)

    if top:
        draw.rectangle((0, 0, w, top), fill=(240, 240, 244))
    text(30, top + 30 * unit, "Star Forest" if state.startswith("lobby") else "Item shop", 60, (255, 255, 255))
    if state.startswith("lobby"):
        for i, label in enumerate(LABELS):
            box = places[label]
            draw.rounded_rectangle(box, 18, fill=[(120, 70, 200), (40, 130, 160), (180, 90, 40), (60, 140, 70)][i])
            text(box[0] + 30, box[1] + 40 * unit, label, 58, (255, 255, 255))
            text(box[0] + 30, box[1] + 120 * unit, f"{label.lower()} level {i + 2}", 30, (230, 230, 240))
    else:
        bought = state.removeprefix("shop").strip()
        for item in ITEMS:
            draw.rounded_rectangle(places[item], 18, fill=(44, 56, 104))
            text(places[item][0] + 30, places[item][1] + 30 * unit, item, 54, (255, 230, 150))
            button = places[f"buy {item}"]
            sold = item in bought.split()
            draw.rounded_rectangle(button, 12, fill=(90, 96, 120) if sold else (250, 190, 40))
            text(button[0] + 40 * unit, button[1] + 12 * unit, "SOLD" if sold else "BUY", 40, (20, 20, 30))
    if state.endswith("popup"):
        img = Image.blend(img, Image.new("RGB", img.size, (0, 0, 0)), 0.7)
        draw = ImageDraw.Draw(img)
        draw.rounded_rectangle((w * 0.2, top + 220 * unit, w * 0.8, top + 680 * unit), 24, fill=(250, 250, 252))
        text(w * 0.27, top + 280 * unit, "Daily gift arrived", 56, (30, 30, 50))
        draw.rounded_rectangle(places["ok"], 12, fill=(60, 110, 240))
        text(places["ok"][0] + 70 * unit, places["ok"][1] + 10 * unit, "OK", 44, (255, 255, 255))
    buf = BytesIO()
    img.save(buf, format="PNG", compress_level=1)
    return buf.getvalue()


class Devices:
    """Both devices as the recorder sees them: capture and input by serial."""

    def __init__(self, **states: str) -> None:
        self.states = {"tab": "lobby", "pad": "lobby", **states}
        self.sent: list[tuple[str, InputAction]] = []
        self.offline: set[str] = set()

    def capture(self, serial: str) -> tuple[bytes, int, int]:
        if serial in self.offline:
            raise RuntimeError("device offline")
        return (screen(serial, self.states[serial]), *SIZES[serial])

    def send(self, serial: str, action: InputAction) -> dict:
        self.sent.append((serial, action))
        if action.kind is ActionKind.TAP:
            self.states[serial] = self._tapped(serial, self.states[serial], action.x, action.y)
        elif action.kind is ActionKind.KEYEVENT:
            self.states[serial] = "lobby"
        return {"ok": True}

    @staticmethod
    def _tapped(serial: str, state: str, x: int, y: int) -> str:
        def hit(name: str) -> bool:
            left, top, right, bottom = boxes(serial)[name]
            return left <= x < right and top <= y < bottom

        if state.endswith("popup"):
            return state.removesuffix("popup").strip() if hit("ok") else state
        if state == "lobby":
            return "shop" if hit("SHOP") else state
        for item in ITEMS:
            if hit(f"buy {item}"):
                return f"{state} {item}"
        return state
