"""M1-1a: multi-project workspace isolation + project profile API."""
from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.app.errors import DomainError
from backend.app.main import app
from backend.app.services import project_workspace as pw


@pytest.fixture()
def projects_env(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    root = tmp_path / "projects"
    monkeypatch.setenv("QA_PROJECTS_ROOT", str(root))
    monkeypatch.setenv("QA_SCENARIOS_ROOT", str(tmp_path / "legacy_scenarios"))
    monkeypatch.setenv("QA_RUNS_ROOT", str(tmp_path / "legacy_runs"))
    monkeypatch.setenv("QA_RECORDINGS_ROOT", str(tmp_path / "legacy_recordings"))
    return root


@pytest.mark.parametrize("slug", ["game-a", "a", "0", "proj_1-x", "a" * 64])
def test_valid_slugs(slug):
    assert pw.validate_project_slug(slug) == slug


@pytest.mark.parametrize("slug", ["Game", "..", "../x", "a/b", "a\\b", "a\x00b", "-a", "_a", "a" * 65, "a.b", " a", None])
def test_invalid_slugs_rejected(slug):
    with pytest.raises(DomainError) as exc:
        pw.validate_project_slug(slug)
    assert exc.value.status == 400 and exc.value.code == "INVALID_PROJECT_SLUG"


def test_legacy_roots_preserved_and_project_isolated(projects_env, tmp_path):
    legacy = pw.resolve_project_roots(None)
    assert legacy == pw.resolve_project_roots("")
    assert legacy.project_slug is None and legacy.profile_path is None
    assert legacy.scenarios_root == tmp_path / "legacy_scenarios"
    assert legacy.qa_runs_root == tmp_path / "legacy_runs"
    assert legacy.recordings_root == tmp_path / "legacy_recordings"

    a = pw.resolve_project_roots("game-a", create=True)
    b = pw.resolve_project_roots("game-b")
    assert a.scenarios_root == projects_env / "game-a" / "scenarios"
    assert a.qa_runs_root == projects_env / "game-a" / "qa_runs"
    assert a.recordings_root == projects_env / "game-a" / "recordings"
    assert a.profile_path == projects_env / "game-a" / "profile.json"
    for p in (a.scenarios_root, a.qa_runs_root, a.recordings_root):
        assert p.is_dir()
    assert not (projects_env / "game-b").exists()
    assert {a.scenarios_root, a.qa_runs_root, a.recordings_root}.isdisjoint(
        {b.scenarios_root, b.qa_runs_root, b.recordings_root, legacy.scenarios_root, legacy.qa_runs_root, legacy.recordings_root})
    with pytest.raises(DomainError):
        pw.resolve_project_roots("../escape")


def test_projects_base_dir_modes(tmp_path):
    assert pw.projects_base_dir({"QA_PROJECTS_ROOT": str(tmp_path)}) == tmp_path
    assert pw.projects_base_dir({"QA_APP_DATA_DIR": str(tmp_path / "app")}) == tmp_path / "app" / "projects"
    assert pw.projects_base_dir({}) == pw.runtime_paths.REPO_ROOT / "storage" / "projects"


def test_symlinked_project_dir_rejected(projects_env, tmp_path):
    projects_env.mkdir(parents=True)
    target = tmp_path / "elsewhere"
    target.mkdir()
    try:
        (projects_env / "linked").symlink_to(target, target_is_directory=True)
    except (OSError, NotImplementedError):
        pytest.skip("symlink creation not permitted on this host")
    with pytest.raises(DomainError) as exc:
        pw.resolve_project_roots("linked")
    assert exc.value.status == 400
    assert [p["project_slug"] for p in pw.list_project_profiles()] == []


def test_profile_api_roundtrip(projects_env):
    client = TestClient(app)
    assert client.get("/api/v1/project-profiles").json() == {"items": []}

    r = client.get("/api/v1/project-profiles/game-a")
    assert r.status_code == 200
    body = r.json()
    assert body["exists"] is False and body["platform"] == "android"
    assert body["visual_threshold"] == 0.98 and body["default_ocr_language"] == "ko"

    payload = {
        "platform": "both",
        "android_package": "com.example.gamea",
        "ios_bundle_id": "com.example.GameA",
        "app_artifact_path": "C:/builds/game-a.apk",
        "default_ocr_language": "ja-JP",
        "reference_resolution": {"width": 1920, "height": 1080},
        "visual_threshold": 0.95,
        "notes": "메모",
    }
    r = client.put("/api/v1/project-profiles/game-a", json=payload)
    assert r.status_code == 200, r.text
    saved = r.json()
    assert saved["exists"] is True and saved["updated_at"]
    for k, v in payload.items():
        assert saved[k] == v
    assert (projects_env / "game-a" / "profile.json").is_file()
    assert not list((projects_env / "game-a").glob(".profile-*.tmp"))

    got = client.get("/api/v1/project-profiles/game-a").json()
    assert got == saved

    # partial update keeps other fields
    r = client.put("/api/v1/project-profiles/game-a", json={"notes": None})
    assert r.status_code == 200 and r.json()["notes"] is None and r.json()["android_package"] == "com.example.gamea"

    client.put("/api/v1/project-profiles/game-0", json={})
    items = client.get("/api/v1/project-profiles").json()["items"]
    assert [i["project_slug"] for i in items] == ["game-0", "game-a"]
    assert all(i["exists"] for i in items)


@pytest.mark.parametrize("payload,status", [
    ({"android_package": "not a package"}, 400),
    ({"android_package": "nodots"}, 400),
    ({"ios_bundle_id": "nodot"}, 400),
    ({"ios_bundle_id": "com..bad"}, 400),
    ({"visual_threshold": 1.5}, 400),
    ({"visual_threshold": -0.1}, 400),
    ({"default_ocr_language": "korean!"}, 400),
    ({"app_artifact_path": "../../etc/passwd"}, 400),
    ({"platform": "windows"}, 422),
    ({"reference_resolution": {"width": 0, "height": 10}}, 422),
    ({"notes": "x" * 1001}, 422),
    ({"unknown": 1}, 422),
])
def test_profile_api_rejects_invalid(projects_env, payload, status):
    client = TestClient(app)
    r = client.put("/api/v1/project-profiles/game-a", json=payload)
    assert r.status_code == status, r.text
    assert not (projects_env / "game-a" / "profile.json").exists()


def test_profile_api_invalid_slug(projects_env):
    client = TestClient(app)
    assert client.get("/api/v1/project-profiles/Game-A").status_code == 400
    assert client.put("/api/v1/project-profiles/Game-A", json={}).status_code == 400
    assert client.get("/api/v1/project-profiles/..%2Fx").status_code in (400, 404)
