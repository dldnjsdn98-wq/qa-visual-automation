"""M1-1b: DB-backed GET/PUT /api/v1/projects/{project_id}/profile against PostgreSQL."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from uuid import uuid4

import pytest
from sqlalchemy import text

from conftest import created


def _project(client):
    row = created(client, "/api/v1/projects", {"slug": "p-" + uuid4().hex, "name": "profile"})
    return row["id"], "/api/v1/projects/" + row["id"] + "/profile"


def _profile_rows(client, project_id):
    with client.factory() as session:
        return session.execute(
            text("SELECT count(*) FROM project_profiles WHERE project_id = CAST(:pid AS uuid)"), {"pid": project_id}
        ).scalar_one()


def test_get_unknown_project_is_404(client):
    response = client.get("/api/v1/projects/" + str(uuid4()) + "/profile")
    assert response.status_code == 404, response.text
    assert response.json()["error"]["code"] == "RESOURCE_NOT_FOUND"


def test_get_before_put_returns_unsaved_default_without_insert(client):
    project_id, path = _project(client)
    response = client.get(path)
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["exists"] is False
    assert body["project_id"] == project_id
    assert body["preset"] == "landscape_game"
    assert body["platform"] == "both"
    assert body["expected_orientation"] == "landscape"
    assert (body["reference_width"], body["reference_height"]) == (1920, 1080)
    assert body["visual_threshold"] == pytest.approx(0.98)
    assert body["default_ocr_language"] == "ko"
    assert body["android_package"] is None
    assert body["created_at"] is None and body["updated_at"] is None
    assert _profile_rows(client, project_id) == 0
    # GET is idempotent and stays side-effect free.
    assert client.get(path).json()["exists"] is False
    assert _profile_rows(client, project_id) == 0


def test_put_creates_then_full_replace_clears_omitted_fields(client):
    project_id, path = _project(client)
    first = client.put(path, json={"preset": "portrait_app", "android_package": "com.example.game"})
    assert first.status_code == 200, first.text
    one = first.json()
    assert one["exists"] is True
    assert one["preset"] == "portrait_app"
    assert one["platform"] == "android"
    assert one["expected_orientation"] == "portrait"
    assert (one["reference_width"], one["reference_height"]) == (1080, 2400)
    assert one["visual_threshold"] == pytest.approx(0.98)
    assert one["android_package"] == "com.example.game"
    assert one["created_at"] is not None and one["updated_at"] is not None
    assert _profile_rows(client, project_id) == 1
    assert client.get(path).json() == one

    second = client.put(path, json={"preset": "cross_platform"})
    assert second.status_code == 200, second.text
    two = second.json()
    assert two["exists"] is True
    assert two["preset"] == "cross_platform"
    assert two["platform"] == "both"
    assert two["expected_orientation"] == "any"
    assert (two["reference_width"], two["reference_height"]) == (1920, 1080)
    assert two["visual_threshold"] == pytest.approx(0.97)
    assert two["android_package"] is None  # full replacement, not a merge
    assert two["created_at"] == one["created_at"]
    assert datetime.fromisoformat(two["updated_at"]) > datetime.fromisoformat(one["updated_at"])
    assert _profile_rows(client, project_id) == 1
    assert client.get(path).json() == two


@pytest.mark.parametrize("payload", [
    {"visual_threshold": 10**400},
    {"visual_threshold": 1.5},
    {"visual_threshold": -0.01},
    {"reference_width": 1080},
    {"reference_height": 1920},
    {"android_package": "not a package"},
    {"android_package": "com..example"},
    {"app_artifact_path": "../outside.apk"},
    {"app_artifact_path": "builds/../../secret.apk"},
    {"platform": None},
    {"preset": "unknown"},
    {"unexpected_field": 1},
], ids=["huge-int", "above-one", "negative", "width-only", "height-only", "package-space", "package-dots",
        "artifact-parent", "artifact-nested-parent", "null-platform", "bad-preset", "extra-field"])
def test_put_invalid_input_is_422_and_does_not_write(client, payload):
    _, path = _project(client)
    baseline = client.put(path, json={"preset": "portrait_app", "android_package": "com.example.keep"})
    assert baseline.status_code == 200, baseline.text
    response = client.put(path, json=payload)
    assert response.status_code == 422, response.text
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"
    assert client.get(path).json() == baseline.json()


def test_put_unknown_project_is_404(client):
    response = client.put("/api/v1/projects/" + str(uuid4()) + "/profile", json={"preset": "custom"})
    assert response.status_code == 404, response.text


def test_project_delete_cascades_profile(client):
    project_id, path = _project(client)
    assert client.put(path, json={"preset": "custom", "notes": "to be removed"}).status_code == 200
    assert _profile_rows(client, project_id) == 1
    response = client.delete("/api/v1/projects/" + project_id)
    assert response.status_code == 204, response.text
    assert _profile_rows(client, project_id) == 0
    assert client.get(path).status_code == 404


def test_concurrent_first_puts_do_not_conflict(client):
    project_id, path = _project(client)
    payloads = [
        {"preset": "landscape_game", "notes": "w0"},
        {"preset": "portrait_app", "android_package": "com.example.w1"},
        {"preset": "cross_platform", "notes": "w2"},
        {"preset": "custom", "reference_width": 800, "reference_height": 600},
    ] * 2
    with ThreadPoolExecutor(max_workers=4) as pool:
        responses = list(pool.map(lambda body: client.put(path, json=body), payloads))
    assert [r.status_code for r in responses] == [200] * len(payloads), [r.text for r in responses if r.status_code != 200]
    assert _profile_rows(client, project_id) == 1
    final = client.get(path).json()
    assert final["exists"] is True
    # The stored row is exactly what the last committed writer returned.
    assert final in [r.json() for r in responses]
