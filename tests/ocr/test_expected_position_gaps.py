"""Public verification regressions for sparse, nonnegative snapshot positions.

All inputs are plain dictionaries. No OCR engine, DB, HTTP, model or installer
is involved; exact-string assignment avoids the optional native distance port.
"""

import builtins
from copy import deepcopy

import pytest

from worker.ocr.errors import AdapterError
from worker.ocr.schemas import validate_schema_instance
from worker.verification import verify_execute


CONFIG = {
    "configuration_sha256": "b" * 64,
    "pass_threshold": 95,
    "review_threshold": 85,
    "normalization_version": "norm-v1",
    "matching_version": "one-to-one-levenshtein-v1",
}


@pytest.fixture(autouse=True)
def no_engine_or_service_imports(monkeypatch):
    original = builtins.__import__
    blocked = []

    def guarded(name, globals=None, locals=None, fromlist=(), level=0):
        if name.split(".", 1)[0] in {"paddle", "paddleocr", "paddlex", "numpy", "PIL", "cv2", "rapidfuzz", "socket", "subprocess", "psycopg"}:
            blocked.append(name)
            raise AssertionError("Pure verification test attempted native/service import")
        return original(name, globals, locals, fromlist, level)

    monkeypatch.setattr(builtins, "__import__", guarded)
    yield
    assert blocked == []


def snapshot(positions, text="Play"):
    return {
        "snapshot_version": 1,
        "sha256": "a" * 64,
        "items": [{
            "position": position,
            "string_key_id": f"key-{index}",
            "string_id": f"string-{index}",
            "entry_id": f"entry-{index}",
            "expected_text": text,
            "translation_status": "present",
        } for index, position in enumerate(positions)],
    }


def play_region():
    return {
        "region_index": 0, "text": "Play", "confidence": 0.9,
        "confidence_semantics": "recognition", "detection_confidence": None,
        "detection_confidence_unavailable_reason": "NOT_EXPOSED_BY_PROFILE",
        "polygon": [[0, 0], [1, 0], [1, 1], [0, 1]],
        "bbox": {"x": 0, "y": 0, "width": 1, "height": 1},
        "clipped": False, "engine_region_index": 0,
    }


def test_reversed_sparse_positions_preserve_identity_and_assign_once():
    expected = snapshot([1000, 2])
    original = deepcopy(expected)
    result = verify_execute(expected, [play_region()], CONFIG)
    assert expected == original
    assert [item["expected_position"] for item in result["items"]] == [2, 1000]
    low, high = result["items"]
    assert (low["string_key_id"], low["region_index"], low["match_method"], low["verification_status"], low["reason"]) == (
        "key-1", 0, "EXACT", "PASS", "MATCHED")
    assert (high["string_key_id"], high["region_index"], high["match_method"], high["verification_status"], high["reason"]) == (
        "key-0", None, "NONE", "FAIL", "NO_MATCH")
    assert result["summary"]["pass_count"] == result["summary"]["fail_count"] == 1
    assert result["summary"]["total_count"] == 2
    validate_schema_instance("verification-adapter-output", result, stage="VERIFY")


@pytest.mark.parametrize("position", [1000, 1_000_000])
def test_single_high_position_is_not_an_item_count(position):
    result = verify_execute(snapshot([position]), [play_region()], CONFIG)
    assert result["items"][0]["expected_position"] == position
    assert result["items"][0]["match_method"] == "EXACT"
    assert result["summary"]["verification_status"] == "PASS"


@pytest.mark.parametrize("position", [-1, True, False, 1.5, "1000"])
def test_invalid_position_types_and_negative_still_rejected(position):
    with pytest.raises(AdapterError) as raised:
        verify_execute(snapshot([position]), [], CONFIG)
    assert (raised.value.code, raised.value.stage) == ("ENGINE_OUTPUT_INVALID", "VERIFY")


def test_duplicate_positions_still_rejected():
    with pytest.raises(AdapterError) as raised:
        verify_execute(snapshot([1000, 1000]), [], CONFIG)
    assert (raised.value.code, raised.value.stage) == ("SNAPSHOT_INTEGRITY_ERROR", "VERIFY")


@pytest.mark.parametrize("field", ["string_key_id", "string_id"])
def test_duplicate_expected_identifiers_still_rejected(field):
    expected = snapshot([1000, 2])
    expected["items"][1][field] = expected["items"][0][field]
    with pytest.raises(AdapterError) as raised:
        verify_execute(expected, [], CONFIG)
    assert (raised.value.code, raised.value.stage) == ("SNAPSHOT_INTEGRITY_ERROR", "VERIFY")


def test_exactly_1000_sparse_items_preserved_in_sorted_order():
    positions = [1000 + 2 * index for index in reversed(range(1000))]
    result = verify_execute(snapshot(positions, text=""), [], CONFIG)
    assert [item["expected_position"] for item in result["items"]] == list(reversed(positions))
    assert result["summary"]["total_count"] == result["summary"]["unverified_count"] == 1000
    assert all(item["reason"] == "EMPTY_EXPECTED" for item in result["items"])


def test_1001_items_still_exceed_item_count_cap():
    with pytest.raises(AdapterError) as raised:
        verify_execute(snapshot(range(1001), text=""), [], CONFIG)
    assert (raised.value.code, raised.value.stage) == ("ENGINE_OUTPUT_INVALID", "VERIFY")
