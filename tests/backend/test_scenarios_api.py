"""No-DB tests for /api/v1/scenarios."""
import json
import os

import pytest
from fastapi.testclient import TestClient

from backend.app.api.v1 import scenarios as scenarios_api
from backend.app.errors import DomainError
from backend.app.main import app

BASE = "/api/v1/scenarios"

VALID = {
    "name": "yaml_detect",
    "states": [{"name": "red_screen", "anchors": [{"name": "red_box", "template_path": "templates/red.png", "threshold": 0.9}]}],
    "steps": [{"name": "verify", "action": {"kind": "noop"}, "expected_after_states": ["red_screen"]}],
}
VALID_JSON = json.dumps(VALID)
VALID_YAML = """\
name: yaml_detect
states:
  - name: red_screen
    anchors:
      - name: red_box
        template_path: templates/red.png
        threshold: 0.9
steps:
  - name: verify
    action: {kind: noop}
    expected_after_states: [red_screen]
"""


@pytest.fixture
def root(tmp_path, monkeypatch):
    path = tmp_path / "scenarios"
    path.mkdir()
    monkeypatch.setenv("QA_SCENARIOS_ROOT", str(path))
    return path


@pytest.fixture
def client():
    return TestClient(app)  # no lifespan -> no DB


def test_list_empty_when_root_missing(tmp_path, monkeypatch, client):
    monkeypatch.setenv("QA_SCENARIOS_ROOT", str(tmp_path / "nope"))
    response = client.get(BASE)
    assert response.status_code == 200
    assert response.json() == {"items": []}


def test_list_and_get(root, client):
    (root / "b.json").write_text(VALID_JSON, encoding="utf-8")
    (root / "a.yaml").write_text(VALID_YAML, encoding="utf-8", newline="\n")
    (root / "broken.yml").write_text("name: [", encoding="utf-8")
    (root / "ignored.txt").write_text("x", encoding="utf-8")

    items = client.get(BASE).json()["items"]
    assert [i["filename"] for i in items] == ["a.yaml", "b.json", "broken.yml"]
    a = items[0]
    assert (a["format"], a["name"], a["state_count"], a["step_count"], a["valid"], a["error"]) == ("yaml", "yaml_detect", 1, 1, True, None)
    assert a["size_bytes"] == len(VALID_YAML.encode()) and a["updated_at"]
    assert items[2]["valid"] is False and items[2]["error"]

    detail = client.get(f"{BASE}/a.yaml").json()
    assert detail["content"] == VALID_YAML
    assert detail["valid"] is True
    assert detail["parsed_summary"]["states"] == 1 and detail["parsed_summary"]["steps"] == 1
    assert detail["parsed_summary"]["name"] == "yaml_detect"
    assert "ambiguity_margin" in detail["parsed_summary"]

    assert client.get(f"{BASE}/missing.yaml").status_code == 404


def test_validate_valid_yaml_and_json(root, client):
    r = client.post(f"{BASE}/validate", json={"content": VALID_YAML})
    assert r.status_code == 200 and r.json()["valid"] is True and r.json()["summary"]["states"] == 1
    r = client.post(f"{BASE}/validate", json={"format": "json", "content": VALID_JSON})
    assert r.json()["valid"] is True and r.json()["error"] is None
    assert list(root.iterdir()) == []  # nothing written


def test_validate_invalid(root, client):
    bad_yaml = client.post(f"{BASE}/validate", json={"format": "yaml", "content": "a: [unclosed"}).json()
    assert bad_yaml["valid"] is False and bad_yaml["error"] and bad_yaml["summary"] is None
    bad_schema = client.post(f"{BASE}/validate", json={"content": "name: x\nstates: []\n"}).json()
    assert bad_schema["valid"] is False and bad_schema["error"]
    bad_json = client.post(f"{BASE}/validate", json={"format": "json", "content": "{"}).json()
    assert bad_json["valid"] is False
    not_obj = client.post(f"{BASE}/validate", json={"content": "- 1\n- 2\n"}).json()
    assert not_obj["valid"] is False


def test_put_saves_and_reads_back(root, client):
    r = client.put(f"{BASE}/new.yaml", json={"content": VALID_YAML})
    assert r.status_code == 200, r.text
    assert r.json()["filename"] == "new.yaml" and r.json()["valid"] is True
    assert (root / "new.yaml").read_text(encoding="utf-8") == VALID_YAML
    assert client.get(f"{BASE}/new.yaml").json()["content"] == VALID_YAML
    # overwrite works, no temp leftovers
    assert client.put(f"{BASE}/new.yaml", json={"content": VALID_YAML + "\n"}).status_code == 200
    assert [p.name for p in root.iterdir()] == ["new.yaml"]


def test_put_rejects_invalid_without_writing(root, client):
    r = client.put(f"{BASE}/bad.yaml", json={"content": "name: x\nstates: []\n"})
    assert r.status_code == 422
    assert r.json()["error"]["message"]
    assert list(root.iterdir()) == []
    assert client.put(f"{BASE}/bad.json", json={"content": "{"}).status_code == 422
    assert list(root.iterdir()) == []


def test_put_rejects_oversize(root, client):
    big = VALID_YAML + "# " + "x" * (1024 * 1024)
    assert client.put(f"{BASE}/big.yaml", json={"content": big}).status_code == 422
    assert list(root.iterdir()) == []


@pytest.mark.parametrize("name", ["../x.yaml", "bad.txt", "a/b.yaml", "a%2Fb.yaml", "..%2Fx.yaml", "a%5Cb.yaml", ".hidden.yaml", "x%00.yaml"])
def test_bad_filenames_rejected(root, client, name):
    for method, kwargs in (("get", {}), ("put", {"json": {"content": VALID_YAML}})):
        r = getattr(client, method)(f"{BASE}/{name}", **kwargs)
        assert r.status_code in (400, 404, 422), (method, name, r.status_code)
    assert not list(root.rglob("*.yaml"))
    assert not (root.parent / "x.yaml").exists()


def test_bad_extension_is_400(root, client):
    assert client.get(f"{BASE}/bad.txt").status_code == 400
    assert client.put(f"{BASE}/bad.txt", json={"content": VALID_YAML}).status_code == 400


# ---------------------------------------------------------------------------
# M1-2a: project_slug isolation
# ---------------------------------------------------------------------------

def _code(response):
    return response.json()["error"]["code"]


def _names(client, slug=None):
    params = {"project_slug": slug} if slug is not None else None
    r = client.get(BASE, params=params)
    assert r.status_code == 200, r.text
    return [i["filename"] for i in r.json()["items"]]


def test_project_slug_put_get_list_isolation(root, client):
    r = client.put(f"{BASE}/a.yaml", params={"project_slug": "game-a"}, json={"content": VALID_YAML})
    assert r.status_code == 200, r.text
    assert (root / "projects" / "game-a" / "a.yaml").read_text(encoding="utf-8") == VALID_YAML
    assert not (root / "a.yaml").exists()

    assert _names(client, "game-a") == ["a.yaml"]
    assert _names(client) == []  # shared root does not list the project namespace dir
    assert _names(client, "") == []  # empty slug == shared root
    assert _names(client, "game-b") == []
    assert not (root / "projects" / "game-b").exists()  # GET never creates a namespace

    assert client.get(f"{BASE}/a.yaml", params={"project_slug": "game-a"}).json()["content"] == VALID_YAML
    assert client.get(f"{BASE}/a.yaml").status_code == 404
    assert client.get(f"{BASE}/a.yaml", params={"project_slug": "game-b"}).status_code == 404

    # shared save does not leak into projects either
    assert client.put(f"{BASE}/shared.yaml", json={"content": VALID_YAML}).status_code == 200
    assert _names(client) == ["shared.yaml"]
    assert _names(client, "game-a") == ["a.yaml"]


def test_project_slug_put_invalid_content_does_not_create_namespace(root, client):
    r = client.put(f"{BASE}/bad.yaml", params={"project_slug": "game-a"}, json={"content": "name: x\nstates: []\n"})
    assert r.status_code == 422
    assert not (root / "projects").exists()


BAD_SLUGS = ["../escape", "BadSlug", "-bad", "a/b", "a\\b", "..", "a" * 65, "a b"]


@pytest.mark.parametrize("slug", BAD_SLUGS)
def test_invalid_project_slug_is_400_on_all_routes(root, client, slug):
    q = {"project_slug": slug}
    responses = [
        client.get(BASE, params=q),
        client.get(f"{BASE}/a.yaml", params=q),
        client.put(f"{BASE}/a.yaml", params=q, json={"content": VALID_YAML}),
        client.post(f"{BASE}/validate", params=q, json={"content": VALID_YAML}),
        client.post(f"{BASE}/validate", json={"content": VALID_YAML, "project_slug": slug}),
    ]
    for r in responses:
        assert r.status_code == 400, (slug, r.request.method, str(r.request.url), r.text)
        assert _code(r) == "INVALID_PROJECT_SLUG"
    assert list(root.iterdir()) == []
    assert not (root.parent / "escape").exists()


def test_validate_with_project_slug_query_or_body(root, client):
    for kwargs in (
        {"params": {"project_slug": "game-a"}, "json": {"content": VALID_YAML}},
        {"json": {"content": VALID_YAML, "project_slug": "game-a"}},
        {"params": {"project_slug": "game-a"}, "json": {"content": VALID_YAML, "project_slug": "game-a"}},
    ):
        r = client.post(f"{BASE}/validate", **kwargs)
        assert r.status_code == 200, r.text
        assert r.json()["valid"] is True
    assert list(root.iterdir()) == []  # validate never creates the namespace


def test_validate_mismatched_query_and_body_slug_is_400(root, client):
    r = client.post(f"{BASE}/validate", params={"project_slug": "game-a"}, json={"content": VALID_YAML, "project_slug": "game-b"})
    assert r.status_code == 400
    assert _code(r) == "PROJECT_SLUG_MISMATCH"
    assert list(root.iterdir()) == []


def _make_dir_link(link, target):
    """Directory symlink, falling back to an NTFS junction on Windows; skip if neither is possible."""
    try:
        os.symlink(target, link, target_is_directory=True)
        return
    except (OSError, NotImplementedError) as exc:
        symlink_error = exc
    if os.name == "nt":
        try:
            import _winapi
            _winapi.CreateJunction(str(target), str(link))
            return
        except (ImportError, AttributeError, OSError):
            pass
    pytest.skip(f"host disallows symlink/junction creation: {symlink_error}")


def test_project_namespace_symlink_rejected(root, client, tmp_path):
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "leak.yaml").write_text(VALID_YAML, encoding="utf-8")
    _make_dir_link(root / "projects", outside)
    q = {"project_slug": "game-a"}
    r = client.get(BASE, params=q)
    assert r.status_code == 400 and _code(r) == "INVALID_PROJECT_SLUG"
    r = client.put(f"{BASE}/x.yaml", params=q, json={"content": VALID_YAML})
    assert r.status_code == 400 and _code(r) == "INVALID_PROJECT_SLUG"
    assert sorted(p.name for p in outside.iterdir()) == ["leak.yaml"]


def test_project_slug_dir_link_rejected(root, client, tmp_path):
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "leak.yaml").write_text(VALID_YAML, encoding="utf-8")
    (root / "projects").mkdir()
    _make_dir_link(root / "projects" / "game-a", outside)
    q = {"project_slug": "game-a"}
    for r in (
        client.get(BASE, params=q),
        client.get(f"{BASE}/leak.yaml", params=q),
        client.put(f"{BASE}/x.yaml", params=q, json={"content": VALID_YAML}),
        client.post(f"{BASE}/validate", params=q, json={"content": VALID_YAML}),
        client.post(f"{BASE}/import-shared", json={"project_slug": "game-a", "filenames": ["a.yaml"]}),
    ):
        assert r.status_code == 400, (r.request.method, str(r.request.url), r.text)
        assert _code(r) == "INVALID_PROJECT_SLUG"
    assert sorted(p.name for p in outside.iterdir()) == ["leak.yaml"]


# ---------------------------------------------------------------------------
# M1-2a: POST /scenarios/import-shared
# ---------------------------------------------------------------------------

PNG_RED = b"\x89PNG\r\n\x1a\nred-template-bytes"
PNG_BLUE = b"\x89PNG\r\n\x1a\nblue-template-bytes"


def _seed_shared(root, *, red_png=True):
    (root / "a.yaml").write_text(VALID_YAML, encoding="utf-8", newline="\n")
    (root / "b.json").write_text(VALID_JSON, encoding="utf-8")
    (root / "ignored.txt").write_text("x", encoding="utf-8")
    (root / "templates").mkdir()
    if red_png:
        (root / "templates" / "red.png").write_bytes(PNG_RED)
    (root / "templates" / "unused.png").write_bytes(PNG_BLUE)


def _snapshot(path):
    return {p.relative_to(path).as_posix(): p.read_bytes() for p in path.rglob("*") if p.is_file()}


def test_import_shared_copies_scenarios_and_templates(root, client):
    _seed_shared(root)
    before = _snapshot(root)

    r = client.post(f"{BASE}/import-shared", json={"project_slug": "game-a"})
    assert r.status_code == 200, r.text
    assert r.json() == {"project_slug": "game-a", "imported": ["a.yaml", "b.json"], "skipped": [], "errors": []}

    target = root / "projects" / "game-a"
    assert (target / "a.yaml").read_bytes() == (root / "a.yaml").read_bytes()
    assert (target / "b.json").read_bytes() == (root / "b.json").read_bytes()
    assert (target / "templates" / "red.png").read_bytes() == PNG_RED
    assert not (target / "templates" / "unused.png").exists()  # only referenced templates
    assert not (target / "ignored.txt").exists()
    assert not list(target.rglob("*.tmp"))

    # shared files untouched
    after = {k: v for k, v in _snapshot(root).items() if not k.startswith("projects/")}
    assert after == before

    # imported project is usable through the isolated API; other projects stay empty
    assert _names(client, "game-a") == ["a.yaml", "b.json"]
    assert client.get(f"{BASE}/a.yaml", params={"project_slug": "game-a"}).json()["valid"] is True
    assert _names(client, "game-b") == []


def test_import_shared_selected_filenames_only(root, client):
    _seed_shared(root)
    r = client.post(f"{BASE}/import-shared", json={"project_slug": "game-a", "filenames": ["b.json", "b.json"]})
    assert r.status_code == 200, r.text
    assert r.json()["imported"] == ["b.json"]
    assert sorted(p.name for p in (root / "projects" / "game-a").iterdir()) == ["b.json", "templates"]


def test_import_shared_overwrite_false_skips_and_true_overwrites(root, client):
    _seed_shared(root)
    assert client.post(f"{BASE}/import-shared", json={"project_slug": "game-a"}).status_code == 200
    target = root / "projects" / "game-a"
    (target / "a.yaml").write_text(VALID_YAML + "# project edit\n", encoding="utf-8", newline="\n")
    (target / "templates" / "red.png").write_bytes(b"project-local")

    second = client.post(f"{BASE}/import-shared", json={"project_slug": "game-a"}).json()
    assert second["imported"] == [] and second["skipped"] == ["a.yaml", "b.json"] and second["errors"] == []
    assert (target / "a.yaml").read_text(encoding="utf-8").endswith("# project edit\n")
    assert (target / "templates" / "red.png").read_bytes() == b"project-local"

    third = client.post(f"{BASE}/import-shared", json={"project_slug": "game-a", "overwrite": True}).json()
    assert third["imported"] == ["a.yaml", "b.json"] and third["skipped"] == [] and third["errors"] == []
    assert (target / "a.yaml").read_bytes() == (root / "a.yaml").read_bytes()
    assert (target / "templates" / "red.png").read_bytes() == PNG_RED
    assert not list(target.rglob("*.tmp"))


@pytest.mark.parametrize("slug", ["", "../x", "BadSlug", "a/b"])
def test_import_shared_invalid_slug_is_400(root, client, slug):
    _seed_shared(root)
    before = _snapshot(root)
    r = client.post(f"{BASE}/import-shared", json={"project_slug": slug})
    assert r.status_code == 400, r.text
    assert _code(r) == "INVALID_PROJECT_SLUG"
    assert _snapshot(root) == before
    assert not (root / "projects").exists()
    assert not (root.parent / "x").exists()


def test_import_shared_missing_slug_is_422(root, client):
    assert client.post(f"{BASE}/import-shared", json={}).status_code == 422


def test_import_shared_nul_filename_rejected_by_request_validation(root, client):
    _seed_shared(root)
    r = client.post(f"{BASE}/import-shared", json={"project_slug": "game-a", "filenames": ["x\x00.yaml"]})
    assert r.status_code == 422, r.text  # app-wide request validation rejects U+0000 before the handler
    assert not (root / "projects").exists()


@pytest.mark.parametrize("name", ["../a.yaml", "a/b.yaml", "a\\b.yaml", ".hidden.yaml", "bad.txt", "a%2Fb.yaml"])
def test_import_shared_invalid_filename_reported_and_not_copied(root, client, name):
    # Current contract (backend/app/api/v1/scenarios.py import_shared): batch import reports
    # invalid filenames per item in `errors` with 200 rather than failing the whole request.
    _seed_shared(root)
    (root.parent / "a.yaml").write_text(VALID_YAML, encoding="utf-8")  # escape target if traversal worked
    r = client.post(f"{BASE}/import-shared", json={"project_slug": "game-a", "filenames": [name]})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["imported"] == [] and body["skipped"] == []
    assert body["errors"] == [{"filename": name, "reason": "invalid filename"}]
    assert not (root / "projects").exists()  # nothing valid -> namespace not created


def test_import_shared_missing_source_and_unsafe_template_refs(root, client, tmp_path):
    _seed_shared(root)
    (tmp_path / "secret.png").write_bytes(b"secret")
    escaping = {
        "name": "escape",
        "states": [{"name": "s", "anchors": [
            {"name": "up", "template_path": "templates/../../secret.png", "threshold": 0.9},
            {"name": "abs", "template_path": str(tmp_path / "secret.png"), "threshold": 0.9},
            {"name": "missing", "template_path": "templates/missing.png", "threshold": 0.9},
        ]}],
        "steps": [{"name": "v", "action": {"kind": "noop"}, "expected_after_states": ["s"]}],
    }
    (root / "esc.json").write_text(json.dumps(escaping), encoding="utf-8")

    r = client.post(f"{BASE}/import-shared", json={"project_slug": "game-a", "filenames": ["esc.json", "nope.yaml"]})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["imported"] == ["esc.json"]
    errors = {e["filename"]: e["reason"] for e in body["errors"]}
    assert errors["nope.yaml"] == "source not found or not a regular file"
    assert errors["templates/missing.png"] == "source template missing or not a regular file"
    assert not list(root.rglob("secret.png"))  # escaping refs never copied anywhere under root


def test_import_shared_skips_symlinked_shared_template(root, client, tmp_path):
    _seed_shared(root, red_png=False)
    outside = tmp_path / "outside.png"
    outside.write_bytes(b"outside-bytes")
    try:
        os.symlink(outside, root / "templates" / "red.png")
    except (OSError, NotImplementedError) as exc:
        pytest.skip(f"host disallows symlink creation: {exc}")
    body = client.post(f"{BASE}/import-shared", json={"project_slug": "game-a", "filenames": ["a.yaml"]}).json()
    assert body["imported"] == ["a.yaml"]
    assert {"filename": "templates/red.png", "reason": "source template missing or not a regular file"} in body["errors"]
    assert not (root / "projects" / "game-a" / "templates" / "red.png").exists()


def test_import_shared_skips_linked_shared_templates_dir(root, client, tmp_path):
    (root / "a.yaml").write_text(VALID_YAML, encoding="utf-8", newline="\n")
    outside = tmp_path / "outside_templates"
    outside.mkdir()
    (outside / "red.png").write_bytes(b"outside-bytes")
    _make_dir_link(root / "templates", outside)
    body = client.post(f"{BASE}/import-shared", json={"project_slug": "game-a"}).json()
    assert body["imported"] == ["a.yaml"]
    assert body["errors"] == [{"filename": "templates/red.png", "reason": "source template directory missing or not a regular directory"}]
    assert not list((root / "projects" / "game-a").rglob("red.png"))


# ---------------------------------------------------------------------------
# GET /scenarios/templates/{template_path}
# ---------------------------------------------------------------------------

TPL = f"{BASE}/templates"


def _write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


@pytest.mark.parametrize("requested", ["foo.png", "templates/foo.png"])
def test_get_template_with_or_without_prefix(root, client, requested):
    _write(root / "templates" / "foo.png", PNG_RED)
    r = client.get(f"{TPL}/{requested}")
    assert r.status_code == 200, r.text
    assert r.content == PNG_RED
    assert r.headers["content-type"] == "image/png"
    assert r.headers["cache-control"] == "private, max-age=60"
    assert r.headers["x-content-type-options"] == "nosniff"


@pytest.mark.parametrize("name,media_type", [
    ("a.jpg", "image/jpeg"), ("a.jpeg", "image/jpeg"), ("a.webp", "image/webp"), ("A.PNG", "image/png"),
    ("한글 버튼.png", "image/png"),
])
def test_get_template_nested_media_types(root, client, name, media_type):
    _write(root / "templates" / "demo" / name, b"bytes")
    for prefix in ("demo", "templates/demo"):
        r = client.get(f"{TPL}/{prefix}/{name}")
        assert r.status_code == 200, r.text
        assert (r.headers["content-type"], r.content) == (media_type, b"bytes")


def test_get_template_project_isolation(root, client):
    _write(root / "templates" / "same.png", PNG_RED)
    _write(root / "templates" / "shared.png", PNG_RED)
    _write(root / "projects" / "game-a" / "templates" / "same.png", PNG_BLUE)
    _write(root / "projects" / "game-a" / "templates" / "own.png", PNG_BLUE)
    a, b = {"project_slug": "game-a"}, {"project_slug": "game-b"}

    assert client.get(f"{TPL}/same.png", params=a).content == PNG_BLUE
    assert client.get(f"{TPL}/templates/own.png", params=a).content == PNG_BLUE
    assert client.get(f"{TPL}/same.png").content == PNG_RED

    for name, params in (("shared.png", a), ("own.png", None), ("own.png", b), ("same.png", b)):
        r = client.get(f"{TPL}/{name}", params=params)
        assert r.status_code == 404 and _code(r) == "TEMPLATE_NOT_FOUND", (name, params)
    assert not (root / "projects" / "game-b").exists()  # GET never creates a namespace


@pytest.mark.parametrize("slug", BAD_SLUGS)
def test_get_template_invalid_project_slug(root, client, slug):
    r = client.get(f"{TPL}/foo.png", params={"project_slug": slug})
    assert r.status_code == 400 and _code(r) == "INVALID_PROJECT_SLUG"


# Dots and slashes are percent-encoded so the HTTP client cannot normalize the traversal away.
@pytest.mark.parametrize("requested", [
    "%2E%2E/secret.png", "%2E%2E%2Fsecret.png", "a/%2E%2E/b.png", "templates/%2E%2E/%2E%2E/secret.png",
    "%2Fsecret.png", "a%2F%2Fb.png", "templates%2F%2Fb.png", "%2E/b.png", "a%5Cb.png", "%2E%2E%5Csecret.png",
    "C:/secret.png", "b.png:stream.png", "a%20/b.png", "a%2E/b.png",
    "", "templates", "templates/", "a", "a.yaml", "a.txt", "a.svg", "a.png.txt", ".png",
])
def test_get_template_invalid_path_is_400(root, client, requested):
    _write(root.parent / "secret.png", b"secret")
    _write(root / "secret.png", b"secret")
    for name in ("b.png", "a/b.png", "a.yaml", "a.txt", "a.svg", "a.png.txt", ".png"):
        _write(root / "templates" / name, b"data")
    r = client.get(f"{TPL}/{requested}")
    assert r.status_code == 400, (requested, r.status_code, r.text)
    assert _code(r) == "INVALID_TEMPLATE_PATH"


def test_get_template_nul_rejected(root, client):
    _write(root / "templates" / "foo.png", PNG_RED)
    # App-wide middleware rejects U+0000 in any URL first (422); the handler's own guard is a 400.
    assert client.get(f"{TPL}/foo%00.png").status_code == 422
    with pytest.raises(DomainError) as exc:
        scenarios_api.get_template("foo\x00.png")
    assert (exc.value.status, exc.value.code) == (400, "INVALID_TEMPLATE_PATH")


def test_get_template_missing_is_404(root, client):
    r = client.get(f"{TPL}/nope.png")  # no templates/ directory at all
    assert r.status_code == 404 and _code(r) == "TEMPLATE_NOT_FOUND"
    _write(root / "templates" / "file.png", PNG_RED)
    (root / "templates" / "dir.png").mkdir()
    for name in ("nope.png", "nope/x.png", "file.png/x.png", "dir.png", "x" * 300 + ".png"):
        r = client.get(f"{TPL}/{name}")
        assert r.status_code == 404 and _code(r) == "TEMPLATE_NOT_FOUND", name


def test_get_template_too_large_is_413(root, client, monkeypatch):
    monkeypatch.setattr(scenarios_api, "MAX_TEMPLATE_BYTES", 8)
    _write(root / "templates" / "ok.png", b"x" * 8)
    _write(root / "templates" / "big.png", b"x" * 9)
    assert client.get(f"{TPL}/ok.png").status_code == 200
    r = client.get(f"{TPL}/big.png")
    assert r.status_code == 413 and _code(r) == "TEMPLATE_TOO_LARGE"


def test_get_template_file_symlink_rejected(root, client, tmp_path):
    outside = tmp_path / "outside.png"
    outside.write_bytes(b"outside-bytes")
    (root / "templates").mkdir()
    try:
        os.symlink(outside, root / "templates" / "link.png")
    except (OSError, NotImplementedError) as exc:
        pytest.skip(f"host disallows symlink creation: {exc}")
    r = client.get(f"{TPL}/link.png")
    assert r.status_code == 404 and _code(r) == "TEMPLATE_NOT_FOUND"


@pytest.mark.parametrize("link_parts,requested", [(("templates",), "x.png"), (("templates", "sub"), "sub/x.png")])
def test_get_template_directory_link_rejected(root, client, tmp_path, link_parts, requested):
    outside = tmp_path / "outside"
    _write(outside / "x.png", b"outside-bytes")
    link = root.joinpath(*link_parts)
    link.parent.mkdir(exist_ok=True)
    _make_dir_link(link, outside)
    r = client.get(f"{TPL}/{requested}")
    assert r.status_code == 404 and _code(r) == "TEMPLATE_NOT_FOUND"


def test_template_route_does_not_shadow_scenario_routes(root, client):
    (root / "templates.yaml").write_text(VALID_YAML, encoding="utf-8")
    assert client.get(f"{BASE}/templates.yaml").json()["filename"] == "templates.yaml"
    r = client.get(TPL)  # no trailing segment: still handled as an (invalid) scenario filename
    assert r.status_code == 400 and _code(r) == "INVALID_FILENAME"
