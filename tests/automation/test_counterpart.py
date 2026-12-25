"""Finding the tapped button on another device's screen."""
from __future__ import annotations

from io import BytesIO

import pytest
from PIL import Image

from agent.visual_automation.core.models import ActionKind, InputAction
from agent.visual_automation.execution.mirroring import plan_mirrored_action
from agent.visual_automation.vision.counterpart import find_counterpart
from tests.two_device_game import ITEMS, SIZES, boxes, screen, spot

OTHER = {"tab": "pad", "pad": "tab"}


def _find(source: str, state: str, name: str, target_state: str | None = None):
    target = OTHER[source]
    return find_counterpart(screen(source, state), spot(source, name), screen(target, target_state or state))


@pytest.mark.parametrize("source", ["tab", "pad"])
@pytest.mark.parametrize(("state", "name"), [("lobby", "SHOP"), ("lobby", "GUILD"), ("shop", "buy Shield"), ("shop", "buy Bow"), ("shop popup", "ok")])
def test_same_button_is_found_on_a_differently_laid_out_screen(source: str, state: str, name: str) -> None:
    found = _find(source, state, name)
    left, top, right, bottom = boxes(OTHER[source])[name]
    assert found.reason == "found"
    assert left <= found.x < right and top <= found.y < bottom


def test_button_behind_a_popup_is_not_pressed() -> None:
    assert not _find("tab", "shop", "buy Potion", "shop popup").found


def _shop_without(device: str, item: str) -> bytes:
    """The item is not sold on this device: the rows below moved up."""
    places, (width, height) = boxes(device), SIZES[device]
    row, pitch = places[item], places["Shield"][1] - places["Potion"][1]
    with Image.open(BytesIO(screen(device, "shop"))) as raw:
        image = raw.convert("RGB")
    below = image.crop((0, row[1] + pitch - 2, width, height)) if row[1] + pitch < height else None
    image.paste(image.getpixel((2, height - 2)), (0, row[1] - 2, width, height))
    if below is not None:
        image.paste(below, (0, row[1] - 2))
    out = BytesIO()
    image.save(out, format="PNG")
    return out.getvalue()


@pytest.mark.parametrize("source", ["tab", "pad"])
@pytest.mark.parametrize("item", ITEMS)
def test_same_button_of_another_row_is_not_pressed_when_the_row_is_missing(source: str, item: str) -> None:
    result = find_counterpart(screen(source, "shop"), spot(source, f"buy {item}"), _shop_without(OTHER[source], item))
    assert not result.found


def test_another_screen_is_refused() -> None:
    assert not _find("tab", "lobby", "GUILD", "shop").found
    assert not _find("pad", "shop", "buy Bow", "lobby").found


def test_empty_area_is_refused() -> None:
    result = find_counterpart(screen("tab", "lobby"), (1300, 900), screen("pad", "lobby"))
    assert (result.found, result.reason) == (False, "plain_area")


def _swipe(x: int, y: int, x2: int, y2: int) -> InputAction:
    return InputAction(kind=ActionKind.SWIPE, x=x, y=y, x2=x2, y2=y2, duration_ms=400)


def test_swipe_moves_the_other_list_by_the_same_share_of_an_item() -> None:
    x, y = spot("tab", "Bow")
    plan = plan_mirrored_action(screen("tab", "shop"), screen("pad", "shop"), _swipe(x - 500, y, x - 500, y - 300))
    moved = plan.action.y - plan.action.y2
    assert moved == pytest.approx(300 * 0.8, rel=0.15)  # the pad draws everything at 0.8
    assert plan.action.duration_ms == 400


def test_swipe_that_would_leave_the_screen_keeps_its_length() -> None:
    plan = plan_mirrored_action(screen("tab", "lobby"), screen("pad", "lobby"), _swipe(1300, 930, 1300, 600))
    width, height = SIZES["pad"]
    assert 0 <= plan.action.x < width and 0 <= plan.action.y2 < plan.action.y < height


def test_swipe_on_another_screen_is_refused() -> None:
    x, y = spot("tab", "Potion")
    plan = plan_mirrored_action(screen("tab", "shop"), screen("pad", "lobby"), _swipe(x - 600, y, x - 600, y + 200))
    assert plan.action is None


def test_swipe_on_an_empty_area_is_refused_behind_a_popup() -> None:
    plan = plan_mirrored_action(screen("tab", "lobby"), screen("pad", "lobby popup"), _swipe(1300, 930, 1300, 700))
    assert (plan.action, plan.reason) == (None, "not_similar")


def test_key_is_passed_on_unchanged() -> None:
    home = InputAction(kind=ActionKind.KEYEVENT, keycode="HOME")
    assert plan_mirrored_action(b"", b"", home).action is home
