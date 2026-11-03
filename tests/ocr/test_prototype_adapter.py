"""Deterministic prototype regressions; no native decoding or inference.

Execution belongs to the parent's combined bounded cycle (agent: NOT_RUN).
"""

from __future__ import annotations

import builtins
import hashlib
from copy import deepcopy
from types import ModuleType
from unittest.mock import Mock

import pytest

from worker.ocr import AdapterError, ocr_execute
from worker.ocr import paddle_engine
from worker.ocr.profiles import (
    iter_profile_documents,
    load_fixture_profile_document,
    load_profile_document,
)
from worker.ocr.schemas import validate_schema_instance


SOURCE = b"synthetic source; never sent to a native decoder"
WINDOWS_PROFILE = "paddleocr-unified-medium-windows-amd64-cpython312-v1"


def _facts() -> dict[str, object]:
    return {
        "source_sha256": hashlib.sha256(SOURCE).hexdigest(),
        "size": len(SOURCE),
        "width": 1,
        "height": 1,
        "mime_type": "image/png",
        "locale_code": "en-US",
        "ocr_language": "en",
    }


def _profile() -> dict[str, object]:
    # Only the in-memory copy is mutated; registered evidence stays untouched.
    return deepcopy(dict(load_profile_document(WINDOWS_PROFILE).manifest))


@pytest.fixture(autouse=True)
def native_import_guard(monkeypatch: pytest.MonkeyPatch) -> None:
    original_import = builtins.__import__

    def guarded_import(name, globals=None, locals=None, fromlist=(), level=0):
        if level == 0 and name.split(".")[0] in {
            "numpy", "PIL", "cv2", "paddle", "paddleocr", "paddlex"
        }:
            pytest.fail(f"unexpected native import: {name}")
        return original_import(name, globals, locals, fromlist, level)

    monkeypatch.setattr(builtins, "__import__", guarded_import)


def _stub_decode_imports(
    monkeypatch: pytest.MonkeyPatch,
    *,
    missing: str | None = None,
    decode_error: Exception | None = None,
) -> tuple[list[str], Mock]:
    guarded_import = builtins.__import__
    numpy_stub = ModuleType("numpy")
    pil_stub = ModuleType("PIL")
    image_stub = ModuleType("PIL.Image")
    image_stub.open = Mock(side_effect=decode_error)  # type: ignore[attr-defined]
    pil_stub.Image = image_stub  # type: ignore[attr-defined]
    pil_stub.UnidentifiedImageError = StubUnidentifiedImageError  # type: ignore[attr-defined]
    imports: list[str] = []

    def stub_import(name, globals=None, locals=None, fromlist=(), level=0):
        root = name.split(".")[0]
        if level == 0 and root in {"numpy", "PIL"}:
            imports.append(root)
            if root == missing:
                raise ModuleNotFoundError(f"stub missing dependency: {root}", name=root)
            if root == "numpy":
                return numpy_stub
            if name == "PIL.Image" and fromlist:
                return image_stub
            return pil_stub
        return guarded_import(name, globals, locals, fromlist, level)

    monkeypatch.setattr(builtins, "__import__", stub_import)
    return imports, image_stub.open  # type: ignore[attr-defined]


class StubUnidentifiedImageError(Exception):
    """Separate exception type to exercise the PIL-specific catch branch."""


@pytest.mark.parametrize("missing", ["numpy", "PIL"])
def test_decode_missing_dependency_is_engine_unavailable(
    monkeypatch: pytest.MonkeyPatch, missing: str
) -> None:
    imports, image_open = _stub_decode_imports(monkeypatch, missing=missing)

    with pytest.raises(AdapterError) as raised:
        paddle_engine._decode(SOURCE, 1, 1)

    assert raised.value.code == "ENGINE_UNAVAILABLE"
    assert raised.value.stage == "OCR"
    assert isinstance(raised.value.__cause__, ImportError)
    assert missing in imports
    image_open.assert_not_called()


@pytest.mark.parametrize(
    "error_type", [OSError, ValueError, StubUnidentifiedImageError]
)
def test_decode_malformed_image_is_source_decode_error(
    monkeypatch: pytest.MonkeyPatch, error_type: type[Exception]
) -> None:
    decode_error = error_type("synthetic malformed image")
    _, image_open = _stub_decode_imports(monkeypatch, decode_error=decode_error)

    with pytest.raises(AdapterError) as raised:
        paddle_engine._decode(SOURCE, 1, 1)

    assert raised.value.code == "SOURCE_DECODE_ERROR"
    assert raised.value.stage == "OCR"
    assert raised.value.__cause__ is decode_error
    image_open.assert_called_once()
    assert image_open.call_args.args[0].getvalue() == SOURCE


@pytest.fixture
def engine_dispatch(monkeypatch: pytest.MonkeyPatch) -> Mock:
    dispatch = Mock(side_effect=AssertionError("invalid input reached engine dispatch"))
    monkeypatch.setattr(paddle_engine, "execute_paddle", dispatch)
    return dispatch


@pytest.mark.parametrize("defect", ["missing-required", "extra-root", "extra-nested"])
def test_malformed_profile_schema_is_profile_digest_mismatch_before_dispatch(
    engine_dispatch: Mock, defect: str
) -> None:
    profile = _profile()
    if defect == "missing-required":
        del profile["coordinate_space"]
    elif defect == "extra-root":
        profile["unexpected"] = True
    else:
        profile["engine"]["unexpected"] = True

    with pytest.raises(AdapterError) as raised:
        ocr_execute(SOURCE, _facts(), profile)

    assert raised.value.code == "PROFILE_DIGEST_MISMATCH"
    assert raised.value.stage == "OCR"
    engine_dispatch.assert_not_called()


@pytest.mark.parametrize("field,value", [("mime_type", ""), ("ocr_language", "fr")])
def test_invalid_source_schema_is_engine_output_invalid_before_dispatch(
    engine_dispatch: Mock, field: str, value: str
) -> None:
    facts = _facts()
    facts[field] = value

    with pytest.raises(AdapterError) as raised:
        ocr_execute(SOURCE, facts, _profile())

    assert raised.value.code == "ENGINE_OUTPUT_INVALID"
    assert raised.value.stage == "OCR"
    engine_dispatch.assert_not_called()


def test_source_hash_mismatch_precedes_language_schema_validation(
    engine_dispatch: Mock,
) -> None:
    facts = _facts()
    facts.update(source_sha256="0" * 64, ocr_language="fr")

    with pytest.raises(AdapterError) as raised:
        ocr_execute(SOURCE, facts, _profile())

    assert raised.value.code == "INPUT_HASH_MISMATCH"
    assert raised.value.stage == "OCR"
    engine_dispatch.assert_not_called()


def test_all_four_registered_profiles_pass_manifest_schema() -> None:
    documents = iter_profile_documents()
    assert len(documents) == 4
    for document in documents:
        assert validate_schema_instance(
            "profile-manifest", document.manifest, stage="OCR"
        ) is document.manifest


def test_valid_registered_profile_reaches_stub_dispatch(engine_dispatch: Mock) -> None:
    profile = _profile()
    facts = _facts()
    sentinel = {"stub_only": True}
    engine_dispatch.side_effect = None
    engine_dispatch.return_value = sentinel

    assert ocr_execute(SOURCE, facts, profile) is sentinel

    engine_dispatch.assert_called_once()
    arguments = engine_dispatch.call_args.kwargs
    assert arguments["source_bytes"] == SOURCE
    assert arguments["source_facts"] == facts
    assert arguments["profile_manifest"] == profile
    assert len(arguments["profile_sha256"]) == 64


def test_valid_test_only_profile_remains_model_unavailable(engine_dispatch: Mock) -> None:
    fixture = load_fixture_profile_document("fixture-contract-v1")

    with pytest.raises(AdapterError) as raised:
        ocr_execute(SOURCE, _facts(), fixture.manifest)

    assert raised.value.code == "MODEL_UNAVAILABLE"
    assert raised.value.stage == "OCR"
    assert fixture.production_eligible is False
    engine_dispatch.assert_not_called()
