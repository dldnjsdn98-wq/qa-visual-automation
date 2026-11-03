"""Bounded synthetic HTTP smoke; no persistence or native qualification claim.

BACKEND-OCR-001 existing03 / prototype-first-cut-20261009-01.
Requested gpt-6.1-sol/medium; actual unverified. Execution belongs to the main
agent's integrated fixed-source cycle (default 1, maximum 2); NOT_RUN here.
No database/client/catalog/resource fixtures, profile admission, or inference.
"""

from copy import deepcopy
from uuid import UUID

import pytest
from fastapi.testclient import TestClient

from backend.app.api.dependencies import get_session
from backend.app.errors import DomainError
from backend.app.main import app
from backend.app.schemas.verification import ProfileList, VerificationRun
from backend.app.services import verification_runs as service


PROJECT_ID = UUID("10000000-0000-4000-8000-000000000001")
SCREENSHOT_ID = UUID("20000000-0000-4000-8000-000000000002")
RUN_ID = UUID("30000000-0000-4000-8000-000000000003")
CLIENT_RUN_ID = UUID("40000000-0000-4000-8000-000000000004")
PROFILE_ID = "synthetic-prototype-available"
UNAVAILABLE_ID = "synthetic-prototype-unavailable"
PROFILE_DIGEST = "a" * 64
PROJECT_PATH = f"/api/v1/projects/{PROJECT_ID}"
RUNS_PATH = f"{PROJECT_PATH}/screenshots/{SCREENSHOT_ID}/verification-runs"
RUN_PATH = f"{RUNS_PATH}/{RUN_ID}"
ORIGINS = ("http://localhost:3001", "http://127.0.0.1:3001")


def _body(profile_id=PROFILE_ID):
    return {
        "protocol_version": 1,
        "client_run_id": str(CLIENT_RUN_ID),
        "profile_id": profile_id,
    }


@pytest.fixture
def frozen_run():
    """Fixed queued snapshot, independent of any real catalog or screenshot."""
    captured_at = "2026-10-09T00:00:00Z"
    return VerificationRun.model_validate({
        "id": RUN_ID,
        "project_id": PROJECT_ID,
        "screenshot_id": SCREENSHOT_ID,
        "client_run_id": CLIENT_RUN_ID,
        "protocol_version": 1,
        "profile_id": PROFILE_ID,
        "profile_digest": PROFILE_DIGEST,
        "status": "PENDING",
        "stage": "QUEUED",
        "created_at": captured_at,
        "updated_at": captured_at,
        "started_at": None,
        "completed_at": None,
        "attempt_count": 0,
        "next_attempt_at": None,
        "verification_status": None,
        "error": None,
        "snapshot": {
            "version": 1, "sha256": "b" * 64, "captured_at": captured_at,
            "item_count": 2, "missing_count": 1,
            "locale_code": "ja-JP", "ocr_language": "ja",
            "screenshot_file_hash": "c" * 64, "width": 1280, "height": 720,
        },
        "configuration": {
            "profile_id": PROFILE_ID, "profile_digest": PROFILE_DIGEST,
            "normalization_version": "norm-v1",
            "matching_version": "one-to-one-levenshtein-v1",
            "pass_threshold": 95, "review_threshold": 85,
        },
        "ocr_result_id": None,
        "verification_result_id": None,
        "links": {
            "self": RUN_PATH, "expected": RUN_PATH + "/expected",
            "ocr": RUN_PATH + "/ocr", "regions": RUN_PATH + "/ocr/regions",
            "verification": RUN_PATH + "/verification",
            "items": RUN_PATH + "/verification/items",
        },
    }).model_dump(mode="json")


@pytest.fixture
def synthetic_api(monkeypatch):
    inert_session = object()
    monkeypatch.setitem(app.dependency_overrides, get_session, lambda: inert_session)

    def unexpected_operation(*args, **kwargs):
        pytest.fail("Unexpected service operation in synthetic HTTP smoke")

    # Fail closed before any unpatched operation can reach persistence/runtime.
    for name in (
        "list_profiles", "create_or_replay", "list_runs", "get_run",
        "list_expected", "get_ocr", "list_regions", "get_verification",
        "list_verification_items",
    ):
        monkeypatch.setattr(service, name, unexpected_operation)

    # No lifespan/startup execution: only the existing HTTP boundary is needed.
    client = TestClient(app)
    try:
        yield client, inert_session
    finally:
        client.close()


def _assert_cors(response, origin):
    assert response.headers["access-control-allow-origin"] == origin
    assert "access-control-allow-credentials" not in response.headers
    exposed = {
        value.strip().lower()
        for value in response.headers["access-control-expose-headers"].split(",")
    }
    assert {"location", "retry-after", "idempotency-replayed", "x-request-id"} <= exposed


def _assert_safe_error(response, status, code, message):
    assert response.status_code == status, response.text
    payload = response.json()
    request_id = response.headers["x-request-id"]
    assert UUID(request_id).version == 4
    assert payload == {"error": {
        "code": code, "message": message, "details": [],
        "request_id": request_id,
    }}


@pytest.mark.parametrize("origin", ORIGINS)
def test_synthetic_profile_projection_and_loopback_cors(synthetic_api, monkeypatch, origin):
    client, session = synthetic_api
    common = {
        "engine_name": "synthetic-engine", "engine_version": "1",
        "model_ids": ["synthetic-model"], "language_tags": ["ja", "ja-JP"],
        "coordinate_space": "original-raster-v1",
        "normalization_version": "norm-v1",
        "matching_version": "one-to-one-levenshtein-v1",
    }
    projection = ProfileList.model_validate({"items": [
        dict(common, profile_id=PROFILE_ID, profile_digest=PROFILE_DIGEST,
             availability="AVAILABLE", unavailable_code=None),
        dict(common, profile_id=UNAVAILABLE_ID, profile_digest="d" * 64,
             availability="UNAVAILABLE", unavailable_code="UNQUALIFIED_RUNTIME"),
    ]}).model_dump(mode="json")

    def list_profiles(actual_session, project_id):
        assert actual_session is session
        assert project_id == PROJECT_ID
        return deepcopy(projection)

    monkeypatch.setattr(service, "list_profiles", list_profiles)
    preflight = client.options(RUNS_PATH, headers={
        "Origin": origin, "Access-Control-Request-Method": "POST",
        "Access-Control-Request-Headers": "content-type",
    })
    assert preflight.status_code == 200, preflight.text
    assert preflight.headers["access-control-allow-origin"] == origin
    assert "POST" in preflight.headers["access-control-allow-methods"].split(", ")
    assert "content-type" in preflight.headers["access-control-allow-headers"].lower()
    response = client.get(PROJECT_PATH + "/ocr-profiles", headers={"Origin": origin})
    assert response.status_code == 200, response.text
    assert response.json() == projection
    _assert_cors(response, origin)


def test_synthetic_create_replay_and_pending_poll(synthetic_api, frozen_run, monkeypatch):
    client, session = synthetic_api
    calls = []

    def create_or_replay(actual_session, project_id, screenshot_id, body):
        assert actual_session is session
        assert (project_id, screenshot_id) == (PROJECT_ID, SCREENSHOT_ID)
        assert body.client_run_id == CLIENT_RUN_ID
        assert body.profile_id == PROFILE_ID
        assert body.protocol_version == 1
        assert body.verification.pass_threshold == 95
        assert body.verification.review_threshold == 85
        calls.append(body.model_dump(mode="json"))
        assert len(calls) <= 2
        return service.CreateOutcome(deepcopy(frozen_run), replayed=len(calls) == 2)

    def get_run(actual_session, project_id, screenshot_id, run_id):
        assert actual_session is session
        assert (project_id, screenshot_id, run_id) == (PROJECT_ID, SCREENSHOT_ID, RUN_ID)
        return deepcopy(frozen_run)

    monkeypatch.setattr(service, "create_or_replay", create_or_replay)
    monkeypatch.setattr(service, "get_run", get_run)
    first = client.post(RUNS_PATH, json=_body(), headers={"Origin": ORIGINS[0]})
    assert first.status_code == 202, first.text
    assert first.json() == frozen_run
    assert first.headers["location"] == RUN_PATH
    assert first.headers["retry-after"] == "2"
    assert first.headers["idempotency-replayed"] == "false"
    assert UUID(first.headers["x-request-id"]).version == 4
    _assert_cors(first, ORIGINS[0])

    replay = client.post(RUNS_PATH, json=_body())
    assert replay.status_code == 200, replay.text
    assert replay.json() == first.json()
    assert replay.json()["id"] == str(RUN_ID)
    assert replay.headers["location"] == first.headers["location"]
    assert replay.headers["idempotency-replayed"] == "true"
    assert "retry-after" not in replay.headers
    assert len(calls) == 2 and calls[0] == calls[1]

    pending = client.get(RUN_PATH)
    assert pending.status_code == 200, pending.text
    assert pending.json() == frozen_run
    assert pending.headers["retry-after"] == "2"


@pytest.mark.parametrize("operation,suffix", [
    ("get_ocr", "/ocr"), ("get_verification", "/verification"),
    ("list_regions", "/ocr/regions"),
    ("list_verification_items", "/verification/items"),
])
def test_synthetic_result_not_ready_safe_envelope(synthetic_api, monkeypatch, operation, suffix):
    client, session = synthetic_api

    def not_ready(actual_session, project_id, screenshot_id, run_id, *paging):
        assert actual_session is session
        assert (project_id, screenshot_id, run_id) == (PROJECT_ID, SCREENSHOT_ID, RUN_ID)
        assert paging == ((50, 0) if operation.startswith("list_") else ())
        raise DomainError(409, "RESULT_NOT_READY", "Result is not ready")

    monkeypatch.setattr(service, operation, not_ready)
    response = client.get(RUN_PATH + suffix, headers={"Origin": ORIGINS[1]})
    _assert_safe_error(response, 409, "RESULT_NOT_READY", "Result is not ready")
    assert "retry-after" not in response.headers
    _assert_cors(response, ORIGINS[1])


@pytest.mark.parametrize("profile_id,status,code,message", [
    ("synthetic-unknown", 422, "OCR_PROFILE_UNKNOWN", "OCR profile is unknown"),
    (UNAVAILABLE_ID, 503, "OCR_PROFILE_UNAVAILABLE", "OCR profile unavailable"),
])
def test_synthetic_profile_errors(synthetic_api, monkeypatch, profile_id, status, code, message):
    client, session = synthetic_api

    def reject_profile(actual_session, project_id, screenshot_id, body):
        assert actual_session is session
        assert (project_id, screenshot_id) == (PROJECT_ID, SCREENSHOT_ID)
        assert body.profile_id == profile_id
        raise DomainError(status, code, message, retry_after=5 if status == 503 else None)

    monkeypatch.setattr(service, "create_or_replay", reject_profile)
    response = client.post(RUNS_PATH, json=_body(profile_id), headers={"Origin": ORIGINS[0]})
    _assert_safe_error(response, status, code, message)
    if status == 503:
        assert response.headers["retry-after"] == "5"
    else:
        assert "retry-after" not in response.headers
    assert "location" not in response.headers
    assert "idempotency-replayed" not in response.headers
    _assert_cors(response, ORIGINS[0])
