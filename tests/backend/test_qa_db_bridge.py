"""No-DB tests for the M4-2a QA run -> DB OCR bridge and the M4-3b HTTP surface.

* ``services.qa_db_bridge`` unit tests: the real ``qa_runner`` reads run reports/PNG
  artifacts from a pytest ``tmp_path`` (``QA_RUNS_ROOT``); the DB-facing collaborators
  (``validate_references``, ``repo.get``, ``screenshots.upload_agent``,
  ``verification_runs.create_or_replay``) are in-memory fakes that model receipt
  idempotency keyed by ``client_upload_id`` / ``client_run_id``.
* HTTP route tests use ``TestClient`` without lifespan and override ``get_session`` /
  ``get_storage`` (no PostgreSQL, no real storage, no devices).
* Storage cleanup tests never reach the real Recycle Bin: ``resolve_trash`` is always a
  fake, and dry-run paths assert the tree is untouched. Nothing is permanently deleted.
"""
from __future__ import annotations

import hashlib
import io
import json
import threading
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from unittest.mock import MagicMock
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from PIL import Image
from pydantic import ValidationError

from backend.app.api.dependencies import get_session, get_storage
from backend.app.api.v1 import devices as devices_api
from backend.app.api.v1.qa_bridge import RegisterScreenshotsRequest
from backend.app.errors import DomainError, not_found
from backend.app.main import app
from backend.app.services import qa_db_bridge, qa_job_manager, qa_runner, storage_maintenance
from backend.app.services.qa_job_manager import QaJobManager

api = TestClient(app)  # no lifespan -> no DB

PROJECT_ID = UUID("11111111-1111-4111-8111-111111111111")
BUILD_ID = UUID("22222222-2222-4222-8222-222222222222")
LOCALE_ID = UUID("33333333-3333-4333-8333-333333333333")
CATEGORY_ID = UUID("44444444-4444-4444-8444-444444444444")
SITUATION_A = UUID("55555555-5555-4555-8555-555555555555")
SITUATION_B = UUID("66666666-6666-4666-8666-666666666666")
SITUATION_C = UUID("77777777-7777-4777-8777-777777777777")
PROFILE = "paddleocr-korean-medium-windows-amd64-cpython312-v1"
RUN_ID = f"{0xA11CE:032x}"
LOCALE_CODE = "ko-KR"

ITEM_KEYS = {
    "step_index", "step_name", "situation_id", "screenshot_id", "screenshot_replayed",
    "verification_run_id", "verification_replayed", "error",
}
RESPONSE_KEYS = {"run_id", "project_id", "registered_count", "replayed_count", "verification_triggered_count", "items"}


def _png(color=(10, 20, 30), size=(8, 6)) -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", size, color).save(buf, format="PNG")
    return buf.getvalue()


STEP1_PNG = _png((1, 2, 3))
STEP2_PNG = _png((4, 5, 6))


# ---------------------------------------------------------------------------
# Fixtures / fakes
# ---------------------------------------------------------------------------

@pytest.fixture
def runs_root(tmp_path, monkeypatch) -> Path:
    root = tmp_path / "qa_runs"
    root.mkdir()
    monkeypatch.setenv("QA_RUNS_ROOT", str(root))
    return root


def _write_run(root: Path, run_id: str, steps: list[dict], artifacts: dict[str, bytes]) -> Path:
    run_dir = root / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    report = {
        "run_id": run_id,
        "mode": "baseline",
        "scenario_filename": "demo.yaml",
        "serial": "emulator-5554",
        "platform": "android",
        "created_at": "2026-12-01T00:00:00Z",
        "summary": {"status": "BASELINE_SAVED"},
        "steps": steps,
    }
    (run_dir / "report.json").write_text(json.dumps(report), encoding="utf-8")
    for name, blob in artifacts.items():
        (run_dir / name).write_bytes(blob)
    return run_dir


@pytest.fixture
def qa_run(runs_root) -> str:
    """Steps: 1 & 2 have PNGs, 3 has no screenshot, 4 references a missing file,
    5 references a traversal name (never readable)."""
    _write_run(
        runs_root,
        RUN_ID,
        [
            {"step_index": 1, "name": "open_lobby", "screenshot_artifact": "step_01.png"},
            {"step_index": 2, "name": "open_shop", "screenshot_artifact": "step_02.png"},
            {"step_index": 3, "name": "wait_only"},
            {"step_index": 4, "name": "lost_file", "screenshot_artifact": "step_04.png"},
            {"step_index": 5, "name": "evil", "screenshot_artifact": "../outside.png"},
        ],
        {"step_01.png": STEP1_PNG, "step_02.png": STEP2_PNG},
    )
    (runs_root / "outside.png").write_bytes(_png((255, 0, 0)))
    return RUN_ID


class FakeDb:
    """In-memory model of the receipt-idempotent upload / verification services."""

    def __init__(self) -> None:
        self.uploads: dict[UUID, UUID] = {}
        self.runs: dict[UUID, UUID] = {}
        self.upload_calls: list[dict[str, Any]] = []
        self.verify_calls: list[dict[str, Any]] = []
        self.validate_calls: list[dict[str, Any]] = []
        self.upload_error: dict[str, BaseException] = {}  # keyed by checkpoint step name
        self.verify_error: dict[UUID, BaseException] = {}  # keyed by screenshot id
        self.validate_error: BaseException | None = None

    # services.catalog.validate_references
    def validate_references(self, session, project_id, values, field_prefix="body", lock=False):
        self.validate_calls.append({"project_id": project_id, **values})
        if self.validate_error is not None:
            raise self.validate_error

    # repositories.catalog.get
    def repo_get(self, session, model, identity, project_id=None, **_: Any):
        if getattr(model, "__name__", "") == "Project":
            assert identity == PROJECT_ID
            return SimpleNamespace(id=PROJECT_ID, slug=getattr(self, "project_slug", "alpha"))
        assert identity == LOCALE_ID and project_id == PROJECT_ID
        return SimpleNamespace(code=LOCALE_CODE)

    # services.screenshots.upload_agent
    def upload_agent(self, session, storage, project_id, metadata, stream, filename, media_type):
        data = stream.read()
        call = {
            "project_id": project_id,
            "metadata": metadata,
            "sha256": hashlib.sha256(data).hexdigest(),
            "filename": filename,
            "media_type": media_type,
            "storage": storage,
        }
        self.upload_calls.append(call)
        checkpoint = metadata.metadata.get("checkpoint")
        if checkpoint in self.upload_error:
            raise self.upload_error[checkpoint]
        assert call["sha256"] == metadata.expected_file_hash
        key = metadata.client_upload_id
        replayed = key in self.uploads
        if not replayed:
            self.uploads[key] = uuid4()
        return SimpleNamespace(screenshot={"id": self.uploads[key]}, replayed=replayed)

    # services.verification_runs.create_or_replay
    def create_or_replay(self, session, project_id, screenshot_id, body):
        self.verify_calls.append({"project_id": project_id, "screenshot_id": screenshot_id, "body": body})
        if screenshot_id in self.verify_error:
            raise self.verify_error[screenshot_id]
        key = body.client_run_id
        replayed = key in self.runs
        if not replayed:
            self.runs[key] = uuid4()
        return SimpleNamespace(run={"id": self.runs[key]}, replayed=replayed)


@pytest.fixture
def fake_db(monkeypatch) -> FakeDb:
    fake = FakeDb()
    monkeypatch.setattr(qa_db_bridge, "validate_references", fake.validate_references)
    monkeypatch.setattr(qa_db_bridge, "repo", SimpleNamespace(get=fake.repo_get))
    monkeypatch.setattr(qa_db_bridge.screenshots, "upload_agent", fake.upload_agent)
    monkeypatch.setattr(qa_db_bridge.verification_runs, "create_or_replay", fake.create_or_replay)
    monkeypatch.setattr(
        qa_runner, "resolve_ocr_profile_id",
        lambda *a, **k: pytest.fail("resolve_ocr_profile_id must not be called"),
    )
    return fake


def _payload(steps=((1, SITUATION_A), (2, SITUATION_B)), **overrides) -> RegisterScreenshotsRequest:
    body = {
        "build_id": str(BUILD_ID),
        "locale_id": str(LOCALE_ID),
        "category_id": str(CATEGORY_ID),
        "step_mappings": [{"step_index": i, "situation_id": str(s)} for i, s in steps],
        **overrides,
    }
    return RegisterScreenshotsRequest.model_validate(body)


def _register(payload, run_id=RUN_ID, session=None, storage: Any = "STORAGE") -> dict[str, Any]:
    return qa_db_bridge.register_run_screenshots(session or MagicMock(), storage, PROJECT_ID, run_id, payload)


def _by_step(result) -> dict[int, dict[str, Any]]:
    return {item["step_index"]: item for item in result["items"]}


# ---------------------------------------------------------------------------
# Deterministic UUIDv5 (v4-stamped) idempotency keys
# ---------------------------------------------------------------------------

def _reference_uuid(name: str) -> UUID:
    """Independent derivation of the documented algorithm."""
    namespace = uuid.uuid5(uuid.NAMESPACE_URL, "urn:qa-visual-automation:qa-run-db-bridge:v1")
    raw = bytearray(hashlib.sha1(namespace.bytes + name.encode("utf-8")).digest()[:16])
    raw[6] = (raw[6] & 0x0F) | 0x40
    raw[8] = (raw[8] & 0x3F) | 0x80
    return UUID(bytes=bytes(raw))


def test_client_ids_are_pinned_v4_layout_and_stable():
    sha = "a" * 64
    run = f"{1:032x}"
    upload = qa_db_bridge.client_upload_id_for(str(PROJECT_ID), run, 1, sha)
    verify = qa_db_bridge.client_run_id_for(str(PROJECT_ID), run, 1, sha, "prof-1")
    # Pinned literals: a namespace/name-format change would silently break replay of
    # already-registered runs, so it must show up as a test failure.
    assert str(upload) == "5c3aa320-99d4-47ff-8a5f-cb66dbccefc5"
    assert str(verify) == "c785cb87-3463-479b-8985-cc7c5051ea1c"
    assert upload == _reference_uuid(f"qa-run:{PROJECT_ID}:{run}:step:1:{sha}")
    assert verify == _reference_uuid(f"qa-run-verify:{PROJECT_ID}:{run}:step:1:{sha}:prof-1")
    for value in (upload, verify):
        assert value.version == 4 and value.variant == uuid.RFC_4122
    # Stable across repeated calls; UUID and str project ids are the same key.
    for _ in range(5):
        assert qa_db_bridge.client_upload_id_for(PROJECT_ID, run, 1, sha) == upload
        assert qa_db_bridge.client_run_id_for(PROJECT_ID, run, 1, sha, "prof-1") == verify


def test_client_ids_change_with_every_identity_component():
    sha = "b" * 64
    run = f"{2:032x}"
    base = qa_db_bridge.client_upload_id_for(PROJECT_ID, run, 1, sha)
    variants = {
        qa_db_bridge.client_upload_id_for(uuid4(), run, 1, sha),
        qa_db_bridge.client_upload_id_for(PROJECT_ID, f"{3:032x}", 1, sha),
        qa_db_bridge.client_upload_id_for(PROJECT_ID, run, 2, sha),
        qa_db_bridge.client_upload_id_for(PROJECT_ID, run, 1, "c" * 64),
    }
    assert base not in variants and len(variants) == 4
    v1 = qa_db_bridge.client_run_id_for(PROJECT_ID, run, 1, sha, "p1")
    v2 = qa_db_bridge.client_run_id_for(PROJECT_ID, run, 1, sha, "p2")
    assert v1 != v2 and base not in (v1, v2)


def test_bridge_sends_same_client_ids_on_repeated_registration(qa_run, fake_db):
    payload = _payload(trigger_ocr=True, profile_id=PROFILE)
    res1 = _register(payload)
    _register(payload)
    first, second = fake_db.upload_calls[:2], fake_db.upload_calls[2:]
    assert [c["metadata"].client_upload_id for c in first] == [c["metadata"].client_upload_id for c in second]
    expected = qa_db_bridge.client_upload_id_for(
        PROJECT_ID,
        RUN_ID,
        1,
        hashlib.sha256(STEP1_PNG).hexdigest(),
        build_id=BUILD_ID,
        locale_id=LOCALE_ID,
        category_id=CATEGORY_ID,
        situation_id=SITUATION_A,
    )
    assert first[0]["metadata"].client_upload_id == expected
    run_ids = [c["body"].client_run_id for c in fake_db.verify_calls]
    assert run_ids[:2] == run_ids[2:]
    step1_screenshot_id = _by_step(res1)[1]["screenshot_id"]
    assert run_ids[0] == qa_db_bridge.client_run_id_for(
        PROJECT_ID,
        RUN_ID,
        1,
        hashlib.sha256(STEP1_PNG).hexdigest(),
        PROFILE,
        screenshot_id=step1_screenshot_id,
    )


def test_remapping_same_step_to_different_situation_uses_distinct_upload_id(qa_run, fake_db):
    first = _register(_payload(steps=((1, SITUATION_A),), trigger_ocr=True, profile_id=PROFILE))
    remapped = _register(_payload(steps=((1, SITUATION_B),), trigger_ocr=True, profile_id=PROFILE))
    item1 = _by_step(first)[1]
    item2 = _by_step(remapped)[1]
    assert item1["error"] is None and item2["error"] is None
    assert item1["screenshot_id"] != item2["screenshot_id"]
    assert item2["screenshot_replayed"] is False
    assert item1["verification_run_id"] != item2["verification_run_id"]


def test_project_slug_mismatch_is_rejected_before_run_lookup(runs_root, fake_db):
    fake_db.project_slug = "alpha"
    # Even when the run does not exist under "beta", PROJECT_SLUG_MISMATCH must fire before 404.
    with pytest.raises(DomainError) as exc:
        _register(_payload(steps=((1, SITUATION_A),), project_slug="beta"))
    assert exc.value.status == 400 and exc.value.code == "PROJECT_SLUG_MISMATCH"


# ---------------------------------------------------------------------------
# Registration / replay counting
# ---------------------------------------------------------------------------

def test_first_registration_then_full_replay(qa_run, fake_db):
    first = _register(_payload())
    assert first["run_id"] == RUN_ID and first["project_id"] == PROJECT_ID
    assert (first["registered_count"], first["replayed_count"], first["verification_triggered_count"]) == (2, 0, 0)
    items = _by_step(first)
    assert items[1]["screenshot_replayed"] is False and items[2]["screenshot_replayed"] is False
    assert items[1]["step_name"] == "open_lobby" and items[1]["situation_id"] == SITUATION_A
    assert all(i["error"] is None and i["verification_run_id"] is None for i in first["items"])
    assert all(set(i) == ITEM_KEYS for i in first["items"])

    second = _register(_payload())
    assert (second["registered_count"], second["replayed_count"], second["verification_triggered_count"]) == (2, 2, 0)
    again = _by_step(second)
    assert all(again[i]["screenshot_replayed"] is True for i in (1, 2))
    assert [again[i]["screenshot_id"] for i in (1, 2)] == [items[i]["screenshot_id"] for i in (1, 2)]
    assert len(fake_db.uploads) == 2  # no duplicate rows


def test_partial_replay_counts_only_replayed_subset(qa_run, fake_db):
    _register(_payload(steps=((1, SITUATION_A),)))
    result = _register(_payload())
    items = _by_step(result)
    assert result["registered_count"] == 2 and result["replayed_count"] == 1
    assert items[1]["screenshot_replayed"] is True and items[2]["screenshot_replayed"] is False


def test_items_sorted_and_upload_metadata(qa_run, fake_db):
    storage = object()
    result = _register(_payload(steps=((2, SITUATION_B), (1, SITUATION_A))), storage=storage)
    assert [i["step_index"] for i in result["items"]] == [1, 2]
    call = fake_db.upload_calls[0]
    meta = call["metadata"]
    assert call["storage"] is storage and call["project_id"] == PROJECT_ID
    assert call["filename"] == "step_01.png" and call["media_type"] == "image/png"
    assert meta.source == "automation" and meta.upload_protocol_version == 1
    assert meta.situation_id == SITUATION_A and meta.build_id == BUILD_ID
    assert meta.expected_file_hash == hashlib.sha256(STEP1_PNG).hexdigest()
    assert meta.metadata == {
        "run_id": str(UUID(hex=RUN_ID)),
        "scenario": "demo.yaml",
        "checkpoint": "open_lobby",
        "device": "emulator-5554",
    }


def test_per_step_artifact_problems_do_not_abort_batch(qa_run, fake_db):
    steps = ((1, SITUATION_A), (3, SITUATION_B), (4, SITUATION_C), (5, SITUATION_A), (99, SITUATION_B))
    result = _register(_payload(steps=steps))
    items = _by_step(result)
    assert result["registered_count"] == 1 and items[1]["screenshot_id"] is not None
    assert items[3]["error"].startswith("SCREENSHOT_MISSING")
    assert items[4]["error"].startswith("RESOURCE_NOT_FOUND")
    assert items[5]["error"].startswith("INVALID_FILENAME")
    # Missing step_index is reported per item (STEP_NOT_FOUND), not as a whole-request 404.
    assert items[99]["error"].startswith("STEP_NOT_FOUND") and items[99]["step_name"] is None
    assert [c["filename"] for c in fake_db.upload_calls] == ["step_01.png"]  # traversal never read


def test_upload_domain_error_is_item_error(qa_run, fake_db):
    fake_db.upload_error["open_lobby"] = DomainError(409, "RECEIPT_CONFLICT", "hash differs", field="x", reason="mismatch")
    session = MagicMock()
    result = _register(_payload(trigger_ocr=True, profile_id=PROFILE), session=session)
    items = _by_step(result)
    assert items[1]["screenshot_id"] is None and items[1]["verification_run_id"] is None
    assert items[1]["error"] == "RECEIPT_CONFLICT: hash differs (x=mismatch)"
    assert items[2]["screenshot_id"] is not None and items[2]["verification_run_id"] is not None
    assert result["registered_count"] == 1 and result["verification_triggered_count"] == 1
    assert session.rollback.called


def test_upload_unexpected_error_is_redacted(qa_run, fake_db):
    fake_db.upload_error["open_lobby"] = RuntimeError("C:/secret/path leaked")
    result = _register(_payload())
    assert _by_step(result)[1]["error"] == "INTERNAL_ERROR: RuntimeError"
    assert "secret" not in json.dumps(result, default=str)


# ---------------------------------------------------------------------------
# OCR verification trigger
# ---------------------------------------------------------------------------

def test_trigger_ocr_false_never_calls_verification(qa_run, fake_db):
    _register(_payload())
    assert fake_db.verify_calls == []


def test_trigger_ocr_with_explicit_profile_then_replay(qa_run, fake_db):
    first = _register(_payload(trigger_ocr=True, profile_id=PROFILE))
    assert first["verification_triggered_count"] == 2
    items = _by_step(first)
    for idx in (1, 2):
        assert items[idx]["verification_run_id"] is not None and items[idx]["verification_replayed"] is False
    call = fake_db.verify_calls[0]
    assert call["screenshot_id"] == items[1]["screenshot_id"] and call["project_id"] == PROJECT_ID
    assert call["body"].profile_id == PROFILE and call["body"].protocol_version == 1

    second = _register(_payload(trigger_ocr=True, profile_id=PROFILE))
    again = _by_step(second)
    assert second["verification_triggered_count"] == 2 and second["replayed_count"] == 2
    assert all(again[i]["verification_replayed"] is True for i in (1, 2))
    assert [again[i]["verification_run_id"] for i in (1, 2)] == [items[i]["verification_run_id"] for i in (1, 2)]


def test_trigger_ocr_without_profile_resolves_from_locale(qa_run, fake_db, monkeypatch):
    seen: list[str] = []
    monkeypatch.setattr(qa_runner, "resolve_ocr_profile_id", lambda lang: seen.append(lang) or PROFILE)
    result = _register(_payload(trigger_ocr=True))
    assert seen == [LOCALE_CODE]  # resolved once per request
    assert {c["body"].profile_id for c in fake_db.verify_calls} == {PROFILE}
    assert result["verification_triggered_count"] == 2


def test_verification_domain_error_keeps_screenshot_registered(qa_run, fake_db):
    first = _register(_payload())  # learn screenshot ids
    shot2 = _by_step(first)[2]["screenshot_id"]
    fake_db.verify_error[shot2] = DomainError(503, "OCR_UNAVAILABLE", "OCR worker unavailable")
    session = MagicMock()
    result = _register(_payload(trigger_ocr=True, profile_id=PROFILE), session=session)
    items = _by_step(result)
    assert items[2]["screenshot_id"] == shot2 and items[2]["screenshot_replayed"] is True
    assert items[2]["verification_run_id"] is None and items[2]["verification_replayed"] is None
    assert items[2]["error"] == "OCR_UNAVAILABLE: OCR worker unavailable"
    assert items[1]["error"] is None and items[1]["verification_run_id"] is not None
    assert result["registered_count"] == 2 and result["verification_triggered_count"] == 1
    assert session.rollback.called


def test_verification_unexpected_error_keeps_screenshot_and_redacts(qa_run, fake_db):
    first = _register(_payload())
    shot1 = _by_step(first)[1]["screenshot_id"]
    fake_db.verify_error[shot1] = ValueError("password=hunter2")
    result = _register(_payload(trigger_ocr=True, profile_id=PROFILE))
    item = _by_step(result)[1]
    assert item["screenshot_id"] == shot1 and item["error"] == "INTERNAL_ERROR: ValueError"
    assert "hunter2" not in json.dumps(result, default=str)


# ---------------------------------------------------------------------------
# Whole-request failures (404 / 400 / 422) happen before any upload
# ---------------------------------------------------------------------------

def test_missing_run_is_404_before_validation_or_upload(runs_root, fake_db):
    with pytest.raises(DomainError) as exc:
        _register(_payload(), run_id=f"{0xDEAD:032x}")
    assert exc.value.status == 404 and exc.value.code == "RESOURCE_NOT_FOUND"
    assert fake_db.validate_calls == [] and fake_db.upload_calls == []


@pytest.mark.parametrize("run_id", ["not-a-run", "A" * 32, "../" + "0" * 29])
def test_invalid_run_id_is_400(runs_root, fake_db, run_id):
    with pytest.raises(DomainError) as exc:
        _register(_payload(), run_id=run_id)
    assert exc.value.status == 400 and exc.value.code == "INVALID_RUN_ID"


def test_run_in_other_project_namespace_is_404(runs_root, fake_db):
    _write_run(runs_root / "projects" / "alpha", RUN_ID, [{"step_index": 1, "screenshot_artifact": "s.png"}], {"s.png": STEP1_PNG})
    with pytest.raises(DomainError) as exc:
        _register(_payload(steps=((1, SITUATION_A),)))
    assert exc.value.status == 404
    result = _register(_payload(steps=((1, SITUATION_A),), project_slug="alpha"))
    assert result["registered_count"] == 1
    with pytest.raises(DomainError) as bad:
        _register(_payload(steps=((1, SITUATION_A),), project_slug="../x"))
    assert bad.value.status == 400 and bad.value.code == "INVALID_PROJECT_SLUG"


def test_duplicate_step_index_is_422(qa_run, fake_db):
    with pytest.raises(DomainError) as exc:
        _register(_payload(steps=((1, SITUATION_A), (1, SITUATION_B))))
    assert exc.value.status == 422 and exc.value.code == "VALIDATION_ERROR"
    assert exc.value.details == [{"field": "body.step_mappings", "reason": "duplicate step_index 1"}]
    assert fake_db.upload_calls == []


@pytest.mark.parametrize(
    "error",
    [
        not_found(),  # build/locale/category/situation not in this project
        DomainError(code="RELATIONSHIP_MISMATCH", field="body.situation_id", reason="situation does not belong to category"),
    ],
    ids=["project-mismatch-404", "category-mismatch-422"],
)
def test_reference_validation_errors_abort_whole_request(qa_run, fake_db, error):
    fake_db.validate_error = error
    with pytest.raises(DomainError) as exc:
        _register(_payload(trigger_ocr=True, profile_id=PROFILE))
    assert exc.value is error
    assert fake_db.upload_calls == [] and fake_db.verify_calls == []


def test_validation_covers_base_refs_and_each_distinct_situation(qa_run, fake_db):
    session = MagicMock()
    _register(_payload(steps=((1, SITUATION_A), (2, SITUATION_A))), session=session)
    assert fake_db.validate_calls[0] == {
        "project_id": PROJECT_ID, "build_id": BUILD_ID, "locale_id": LOCALE_ID, "category_id": CATEGORY_ID,
    }
    assert fake_db.validate_calls[1:] == [
        {"project_id": PROJECT_ID, "category_id": CATEGORY_ID, "situation_id": SITUATION_A},
    ]
    session.rollback.assert_called()  # read snapshot released before file I/O


@pytest.mark.parametrize(
    "mutate",
    [
        lambda b: b.update(step_mappings=[]),
        lambda b: b["step_mappings"][0].update(step_index=0),
        lambda b: b["step_mappings"][0].update(step_index=10001),
        lambda b: b["step_mappings"][0].update(situation_id="nope"),
        lambda b: b.update(build_id="not-a-uuid"),
        lambda b: b.update(profile_id="bad profile!"),
        lambda b: b.update(unexpected=1),
        lambda b: b["step_mappings"][0].update(extra=1),
    ],
    ids=["empty", "step0", "step-too-big", "bad-situation", "bad-build", "bad-profile", "extra-key", "extra-mapping-key"],
)
def test_request_schema_rejects_invalid_mappings(mutate):
    body = {
        "build_id": str(BUILD_ID), "locale_id": str(LOCALE_ID), "category_id": str(CATEGORY_ID),
        "step_mappings": [{"step_index": 1, "situation_id": str(SITUATION_A)}],
    }
    mutate(body)
    with pytest.raises(ValidationError):
        RegisterScreenshotsRequest.model_validate(body)


# ---------------------------------------------------------------------------
# HTTP: POST /projects/{project_id}/qa-runs/{run_id}/register-screenshots
# ---------------------------------------------------------------------------

@pytest.fixture
def http_overrides():
    session = MagicMock()
    storage = object()

    def sessions():
        yield session

    app.dependency_overrides[get_session] = sessions
    app.dependency_overrides[get_storage] = lambda: storage
    try:
        yield SimpleNamespace(session=session, storage=storage)
    finally:
        app.dependency_overrides.pop(get_session, None)
        app.dependency_overrides.pop(get_storage, None)


def _register_url(run_id: str = RUN_ID, project_id: Any = PROJECT_ID) -> str:
    return f"/api/v1/projects/{project_id}/qa-runs/{run_id}/register-screenshots"


def _http_body(**overrides) -> dict[str, Any]:
    return {
        "build_id": str(BUILD_ID), "locale_id": str(LOCALE_ID), "category_id": str(CATEGORY_ID),
        "step_mappings": [
            {"step_index": 2, "situation_id": str(SITUATION_B)},
            {"step_index": 1, "situation_id": str(SITUATION_A)},
            {"step_index": 3, "situation_id": str(SITUATION_C)},
        ],
        **overrides,
    }


def test_http_register_contract_exact_keys(qa_run, fake_db, http_overrides):
    res = api.post(_register_url(), json=_http_body(trigger_ocr=True, profile_id=PROFILE))
    assert res.status_code == 200, res.text
    doc = res.json()
    assert set(doc) == RESPONSE_KEYS
    assert doc["run_id"] == RUN_ID and doc["project_id"] == str(PROJECT_ID)
    assert (doc["registered_count"], doc["replayed_count"], doc["verification_triggered_count"]) == (2, 0, 2)
    assert [i["step_index"] for i in doc["items"]] == [1, 2, 3]
    for item in doc["items"]:
        assert set(item) == ITEM_KEYS
    ok = doc["items"][0]
    UUID(ok["screenshot_id"])
    UUID(ok["verification_run_id"])
    assert ok["screenshot_replayed"] is False and ok["verification_replayed"] is False and ok["error"] is None
    missing = doc["items"][2]
    assert missing["screenshot_id"] is None and missing["error"].startswith("SCREENSHOT_MISSING")
    assert fake_db.upload_calls[0]["storage"] is http_overrides.storage

    replay = api.post(_register_url(), json=_http_body(trigger_ocr=True, profile_id=PROFILE)).json()
    assert (replay["registered_count"], replay["replayed_count"], replay["verification_triggered_count"]) == (2, 2, 2)


def test_http_register_missing_run_404(runs_root, fake_db, http_overrides):
    res = api.post(_register_url(run_id=f"{0xDEAD:032x}"), json=_http_body())
    assert res.status_code == 404 and res.json()["error"]["code"] == "RESOURCE_NOT_FOUND"


def test_http_register_invalid_run_id_400(runs_root, fake_db, http_overrides):
    res = api.post(_register_url(run_id="zz"), json=_http_body())
    assert res.status_code == 400 and res.json()["error"]["code"] == "INVALID_RUN_ID"


def test_http_register_project_mismatch_404(qa_run, fake_db, http_overrides):
    fake_db.validate_error = not_found()
    res = api.post(_register_url(project_id=uuid4()), json=_http_body())
    assert res.status_code == 404 and res.json()["error"]["code"] == "RESOURCE_NOT_FOUND"
    assert fake_db.upload_calls == []


@pytest.mark.parametrize(
    "body",
    [
        _http_body(step_mappings=[]),
        _http_body(step_mappings=[{"step_index": 0, "situation_id": str(SITUATION_A)}]),
        _http_body(step_mappings=[{"step_index": 1, "situation_id": str(SITUATION_A)}] * 2),
        _http_body(trigger_ocr="yes-please"),
        _http_body(surprise=True),
    ],
    ids=["empty", "step0", "duplicate", "bad-bool", "extra-key"],
)
def test_http_register_invalid_body_422(qa_run, fake_db, http_overrides, body):
    res = api.post(_register_url(), json=body)
    assert res.status_code == 422, res.text
    assert res.json()["error"]["code"] == "VALIDATION_ERROR"
    assert fake_db.upload_calls == []


def test_http_register_rejects_non_uuid_project_unknown_query_and_non_json(qa_run, fake_db, http_overrides):
    assert api.post(_register_url(project_id="not-a-uuid"), json=_http_body()).status_code == 422
    assert api.post(_register_url() + "?debug=1", json=_http_body()).status_code == 422
    raw = api.post(_register_url(), content=b"{}", headers={"Content-Type": "text/plain"})
    assert raw.status_code == 415
    assert fake_db.upload_calls == []


# ---------------------------------------------------------------------------
# HTTP: /system/storage and /system/storage/cleanup
# ---------------------------------------------------------------------------

NOW = datetime.now(timezone.utc)
STORAGE_KEYS = {
    "project_slug", "qa_runs_bytes", "recordings_bytes", "screenshots_bytes", "total_bytes",
    "run_count", "pinned_run_count", "recording_count",
    # frontend ``StorageSummary`` mirror
    "categories", "pinned_run_ids", "checked_at",
}


def _aged_report(run_id: str, days_ago: float, **extra) -> dict[str, Any]:
    return {
        "run_id": run_id, "mode": "compare", "scenario_filename": "s.yaml", "platform": "android",
        "created_at": (NOW - timedelta(days=days_ago)).isoformat().replace("+00:00", "Z"),
        "summary": {"status": "UNCHANGED"}, **extra,
    }


@pytest.fixture
def storage_roots(tmp_path, monkeypatch):
    runs, recs, shots = tmp_path / "runs", tmp_path / "recs", tmp_path / "shots"
    for p in (runs, recs, shots):
        p.mkdir()
    monkeypatch.setenv("QA_RUNS_ROOT", str(runs))
    monkeypatch.setenv("QA_RECORDINGS_ROOT", str(recs))
    monkeypatch.setattr(storage_maintenance, "_screenshots_root", lambda: shots)
    # Safety net: a test reaching the real Recycle Bin is a failure.
    monkeypatch.setattr(storage_maintenance, "resolve_trash", lambda sample: pytest.fail("real trash resolved"))
    old_id, pinned_id, fresh_id = f"{0x301:032x}", f"{0x302:032x}", f"{0x303:032x}"
    for rid, report in (
        (old_id, _aged_report(old_id, 90)),
        (pinned_id, _aged_report(pinned_id, 400, pinned=True)),
        (fresh_id, _aged_report(fresh_id, 1)),
    ):
        (runs / rid).mkdir()
        (runs / rid / "report.json").write_text(json.dumps(report), encoding="utf-8")
        (runs / rid / "a.png").write_bytes(b"x" * 40)
    (shots / "obj.bin").write_bytes(b"s" * 11)
    return SimpleNamespace(runs=runs, recs=recs, shots=shots, old=old_id, pinned=pinned_id, fresh=fresh_id)


def _tree(root: Path) -> dict[str, bytes]:
    return {str(p.relative_to(root)): p.read_bytes() for p in sorted(root.rglob("*")) if p.is_file()}


def test_http_storage_summary(storage_roots):
    res = api.get("/api/v1/system/storage")
    assert res.status_code == 200, res.text
    doc = res.json()
    assert set(doc) == STORAGE_KEYS
    assert doc["project_slug"] is None and doc["run_count"] == 3 and doc["pinned_run_count"] == 1
    assert doc["screenshots_bytes"] == 11
    assert doc["total_bytes"] == doc["qa_runs_bytes"] + doc["recordings_bytes"] + doc["screenshots_bytes"]
    assert doc["pinned_run_ids"] == [storage_roots.pinned]
    cats = {c["key"]: c for c in doc["categories"]}
    assert set(cats) == {"qa_runs", "recordings", "screenshots"}
    assert cats["qa_runs"]["bytes"] == doc["qa_runs_bytes"] and cats["qa_runs"]["file_count"] == 3
    assert cats["screenshots"]["bytes"] == 11 and cats["screenshots"]["file_count"] is None
    datetime.fromisoformat(doc["checked_at"])
    assert str(storage_roots.runs) not in res.text  # absolute paths are never exposed
    scoped = api.get("/api/v1/system/storage", params={"project_slug": "alpha"})
    assert scoped.status_code == 200 and scoped.json()["project_slug"] == "alpha" and scoped.json()["run_count"] == 0
    bad = api.get("/api/v1/system/storage", params={"project_slug": "../evil"})
    assert bad.status_code == 400 and bad.json()["error"]["code"] == "INVALID_PROJECT_SLUG"


def test_http_cleanup_defaults_to_dry_run(storage_roots):
    before = _tree(storage_roots.runs)
    res = api.post("/api/v1/system/storage/cleanup", json={})
    assert res.status_code == 200, res.text
    doc = res.json()
    assert doc["dry_run"] is True and doc["moved_count"] == 0
    assert [c["run_id"] for c in doc["candidates"]] == [storage_roots.old]
    assert doc["skipped_pinned_count"] == 1
    assert _tree(storage_roots.runs) == before


@pytest.mark.parametrize(
    "body",
    [
        {"dry_run": "false"},          # lax string must not coerce into a real cleanup
        {"dry_run": 0},
        {"older_than_days": "30"},
        {"older_than_days": 1.5},
        {"older_than_days": 0},
        {"older_than_days": 3651},
        {"keep_latest": 3},            # unknown retention option rejected, not ignored
    ],
    ids=["str-bool", "int-bool", "str-days", "float-days", "zero-days", "too-many-days", "unknown-key"],
)
def test_http_cleanup_strict_body_rejected(storage_roots, body):
    before = _tree(storage_roots.runs)
    res = api.post("/api/v1/system/storage/cleanup", json=body)
    assert res.status_code == 422, res.text
    assert res.json()["error"]["code"] == "VALIDATION_ERROR"
    assert _tree(storage_roots.runs) == before


def test_http_cleanup_requires_json_and_rejects_slug_conflict(storage_roots):
    assert api.post("/api/v1/system/storage/cleanup").status_code == 415
    res = api.post("/api/v1/system/storage/cleanup?project_slug=alpha", json={"project_slug": "beta"})
    assert res.status_code == 400 and res.json()["error"]["code"] == "INVALID_PROJECT_SLUG"


def test_http_cleanup_real_run_uses_injected_recycler_only(storage_roots, tmp_path, monkeypatch):
    bin_dir = tmp_path / "fake_bin"
    bin_dir.mkdir()
    moved: list[Path] = []

    def recycler(path: Path) -> None:
        moved.append(path)
        path.rename(bin_dir / path.name)  # simulated Recycle Bin: a move, never a delete

    monkeypatch.setattr(storage_maintenance, "resolve_trash", lambda sample: recycler)
    res = api.post("/api/v1/system/storage/cleanup", json={"dry_run": False, "older_than_days": 30})
    assert res.status_code == 200, res.text
    doc = res.json()
    assert doc["dry_run"] is False and doc["moved_count"] == 1 and doc["errors"] == []
    assert [p.name for p in moved] == [storage_roots.old]
    assert (bin_dir / storage_roots.old / "report.json").is_file()
    assert (storage_roots.runs / storage_roots.pinned / "report.json").is_file()
    assert (storage_roots.runs / storage_roots.fresh / "report.json").is_file()


# ---------------------------------------------------------------------------
# CORS: Content-Disposition exposed on the HTML report download
# ---------------------------------------------------------------------------

def test_cors_exposes_content_disposition_on_report_html(runs_root):
    _write_run(runs_root, RUN_ID, [{"step_index": 1, "name": "s1", "screenshot_artifact": "step_01.png"}], {"step_01.png": STEP1_PNG})
    origin = "http://localhost:3000"
    res = api.get(f"/api/v1/qa-runs/{RUN_ID}/report.html", headers={"Origin": origin})
    assert res.status_code == 200
    assert res.headers["access-control-allow-origin"] == origin
    exposed = {h.strip().lower() for h in res.headers["access-control-expose-headers"].split(",")}
    assert "content-disposition" in exposed and "x-request-id" in exposed
    assert res.headers["content-disposition"] == f'attachment; filename="qa_report_{RUN_ID}.html"'

    foreign = api.get(f"/api/v1/qa-runs/{RUN_ID}/report.html", headers={"Origin": "https://evil.example"})
    assert "access-control-allow-origin" not in foreign.headers


# ---------------------------------------------------------------------------
# Device mutex on long-running device mutations
# ---------------------------------------------------------------------------

SERIAL = "EMU-MUTEX-1"

MUTATIONS = [
    ("install-app", "install_app", {"artifact_path": "demo_game/a.apk"}),
    ("ios-wda/restart", "restart_ios_wda", {}),
]


@pytest.fixture
def manager(tmp_path, monkeypatch) -> QaJobManager:
    mgr = QaJobManager(execute_fn=lambda **k: pytest.fail("no QA job expected"), runs_root=tmp_path / "jobs")
    monkeypatch.setattr(qa_job_manager, "_MANAGER", mgr)
    return mgr


@pytest.mark.parametrize("path,attr,body", MUTATIONS, ids=[m[0] for m in MUTATIONS])
def test_device_mutation_409_when_mutex_held(manager, monkeypatch, path, attr, body):
    monkeypatch.setattr(devices_api.dm, attr, lambda *a, **k: pytest.fail(f"{attr} called while busy"))
    with manager.acquire_device(SERIAL, owner_id="job-holder"):
        res = api.post(f"/api/v1/devices/{SERIAL}/{path}", json=body)
        assert res.status_code == 409, res.text
        assert res.json()["error"]["code"] == "DEVICE_BUSY"
        assert manager.is_device_busy(SERIAL)  # the holder's lock is untouched by the rejected request
    assert not manager.is_device_busy(SERIAL)


@pytest.mark.parametrize("path,attr,body", MUTATIONS, ids=[m[0] for m in MUTATIONS])
def test_device_mutation_holds_and_releases_mutex_on_success(manager, monkeypatch, path, attr, body):
    seen: list[bool] = []

    def fake(serial, *args, **kwargs):
        assert serial == SERIAL
        seen.append(manager.is_device_busy(SERIAL))
        return {"ok": True, "serial": serial}

    monkeypatch.setattr(devices_api.dm, attr, fake)
    res = api.post(f"/api/v1/devices/{SERIAL}/{path}", json=body)
    assert res.status_code == 200 and res.json() == {"ok": True, "serial": SERIAL}
    assert seen == [True]  # mutex held for the whole provider call
    assert not manager.is_device_busy(SERIAL) and manager.active_serials() == []
    # Immediately reusable after completion.
    assert api.post(f"/api/v1/devices/{SERIAL}/{path}", json=body).status_code == 200


@pytest.mark.parametrize("path,attr,body", MUTATIONS, ids=[m[0] for m in MUTATIONS])
@pytest.mark.parametrize(
    "error,status",
    [(DomainError(400, "INVALID_REQUEST", "bad artifact"), 400), (RuntimeError("adb exploded"), 500)],
    ids=["domain-error", "unexpected-error"],
)
def test_device_mutation_releases_mutex_on_failure(manager, monkeypatch, path, attr, body, error, status):
    def fake(*args, **kwargs):
        assert manager.is_device_busy(SERIAL)
        raise error

    monkeypatch.setattr(devices_api.dm, attr, fake)
    res = api.post(f"/api/v1/devices/{SERIAL}/{path}", json=body)
    assert res.status_code == status
    assert not manager.is_device_busy(SERIAL)


def test_concurrent_install_second_request_gets_409(manager, monkeypatch):
    entered, proceed = threading.Event(), threading.Event()

    def slow_install(serial, artifact_path, platform=None):
        entered.set()
        assert proceed.wait(timeout=5.0)
        return {"ok": True}

    monkeypatch.setattr(devices_api.dm, "install_app", slow_install)
    monkeypatch.setattr(devices_api.dm, "restart_ios_wda", lambda *a, **k: pytest.fail("must not run while busy"))
    results: dict[str, int] = {}
    worker = threading.Thread(
        target=lambda: results.setdefault(
            "first", api.post(f"/api/v1/devices/{SERIAL}/install-app", json={"artifact_path": "demo_game/a.apk"}).status_code
        )
    )
    worker.start()
    try:
        assert entered.wait(timeout=5.0)
        second = api.post(f"/api/v1/devices/{SERIAL}/ios-wda/restart", json={})
        assert second.status_code == 409 and second.json()["error"]["code"] == "DEVICE_BUSY"
    finally:
        proceed.set()
        worker.join(timeout=5.0)
    assert results == {"first": 200}
    assert not manager.is_device_busy(SERIAL)


def test_recording_start_and_action_respect_device_mutex(manager, monkeypatch):
    from backend.app.api.v1 import recordings as recordings_api

    monkeypatch.setattr(recordings_api.recorder, "start_recording", lambda **k: pytest.fail("must not start while busy"))
    monkeypatch.setattr(recordings_api.recorder, "get_recording", lambda rid, project_slug=None: {"recording_id": rid, "serial": SERIAL})
    monkeypatch.setattr(recordings_api.recorder, "record_action", lambda **k: pytest.fail("must not act while busy"))

    with manager.acquire_device(SERIAL):
        r1 = api.post("/api/v1/recordings/start", json={"serial": SERIAL})
        assert r1.status_code == 409 and r1.json()["error"]["code"] == "DEVICE_BUSY"
        r2 = api.post("/api/v1/recordings/rec123/action", json={"kind": "tap", "x": 10, "y": 20})
        assert r2.status_code == 409 and r2.json()["error"]["code"] == "DEVICE_BUSY"


def test_host_header_blocks_dns_rebinding_and_allows_loopback():
    for evil_host in ("evil.example.com:8000", "[localhost]evil.com", "[127.0.0.1].evil.com:80", "localhost:notaport"):
        blocked = api.get("/health", headers={"Host": evil_host})
        assert blocked.status_code == 403 and blocked.json()["error"]["code"] == "HOST_NOT_ALLOWED", evil_host
    for allowed_host in ("localhost:8000", "127.0.0.1:8000", "[::1]:8000", "[::1]", "testserver"):
        ok = api.get("/health", headers={"Host": allowed_host})
        assert ok.status_code == 200, f"expected 200 for {allowed_host}"
