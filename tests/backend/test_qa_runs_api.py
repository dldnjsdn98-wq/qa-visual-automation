"""No-DB tests for /api/v1/qa-runs and /api/v1/scenarios/crop-template.

Uses an injected fake Black Box adapter and a fake ROI OCR extractor so the
tests are fast and deterministic (no adb, no PaddleOCR).
"""
import io
import json

import pytest
from fastapi.testclient import TestClient
from PIL import Image, ImageDraw

from agent.visual_automation.core.models import AdapterCapabilities, Frame
from backend.app.main import app
from backend.app.services import device_manager as dm
from backend.app.services import qa_runner

BASE = "/api/v1/qa-runs"
SERIAL = "OPD2413"
W, H = 160, 120
GOLD = {"x": 80, "y": 60, "width": 60, "height": 20}
client = TestClient(app)  # no lifespan -> no DB


def _screen(gold_color=(200, 170, 40), extra_ui=False) -> bytes:
    img = Image.new("RGB", (W, H), (40, 40, 60))
    draw = ImageDraw.Draw(img)
    # Patterned anchor (checker) at (10, 10) 20x20.
    for i in range(4):
        for j in range(4):
            color = (230, 30, 30) if (i + j) % 2 == 0 else (250, 250, 250)
            draw.rectangle([10 + i * 5, 10 + j * 5, 14 + i * 5, 14 + j * 5], fill=color)
    draw.rectangle([GOLD["x"], GOLD["y"], GOLD["x"] + GOLD["width"] - 1, GOLD["y"] + GOLD["height"] - 1], fill=gold_color)
    if extra_ui:
        draw.rectangle([GOLD["x"] + 5, GOLD["y"] + 5, GOLD["x"] + 40, GOLD["y"] + 15], fill=(0, 200, 255))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _crop(png: bytes, box) -> bytes:
    with Image.open(io.BytesIO(png)) as img:
        out = img.convert("RGB").crop(box)
    buf = io.BytesIO()
    out.save(buf, format="PNG")
    return buf.getvalue()


class FakeAdapter:
    adapter_id = "FAKE-OPD2413"
    capabilities = AdapterCapabilities(adapter_kind="fake_blackbox", black_box_only=True)

    def __init__(self, png: bytes):
        self.png = png
        self.actions = []

    def list_devices(self):
        return []

    def capture_screenshot(self) -> Frame:
        with Image.open(io.BytesIO(self.png)) as img:
            width, height = img.size
        return Frame(image_bytes=self.png, width=width, height=height, device_id=self.adapter_id, adapter_kind="fake_blackbox")

    def perform_action(self, action) -> None:
        self.actions.append(action)


def _scenario(watch_extra=None) -> dict:
    watch = {"name": "gold", "region": GOLD}
    watch.update(watch_extra or {})
    return {
        "name": "qa_demo",
        "states": [{"name": "home", "anchors": [{
            "name": "logo", "template_path": "templates/anchor.png", "threshold": 0.9,
            "region": {"x": 0, "y": 0, "width": 60, "height": 60},
        }]}],
        "steps": [{
            "name": "home screen",
            "action": {"kind": "noop"},
            "expected_after_states": ["home"],
            "polling": {"timeout_s": 1, "interval_s": 0, "max_attempts": 1},
            "watch_regions": [watch],
        }],
    }


@pytest.fixture
def env(tmp_path, monkeypatch):
    scen = tmp_path / "scenarios"
    (scen / "templates").mkdir(parents=True)
    runs = tmp_path / "qa_runs"
    monkeypatch.setenv("QA_SCENARIOS_ROOT", str(scen))
    monkeypatch.setenv("QA_RUNS_ROOT", str(runs))
    (scen / "templates" / "anchor.png").write_bytes(_crop(_screen(), (10, 10, 30, 30)))
    (scen / "demo.json").write_text(json.dumps(_scenario()), encoding="utf-8")
    (scen / "regress.json").write_text(json.dumps(_scenario({"expected_text": "300 G"})), encoding="utf-8")

    state = {"adapter": FakeAdapter(_screen()), "text": "300 G", "ocr_calls": []}

    def fake_ocr(png, region, *, language="ko"):
        state["ocr_calls"].append((region.to_dict(), language))
        return state["text"], None

    monkeypatch.setattr(qa_runner, "ADAPTER_FACTORY", lambda serial: state["adapter"])
    monkeypatch.setattr(qa_runner, "OCR_EXTRACTOR", fake_ocr)
    state.update(scen=scen, runs=runs)
    return state


def _run(scenario="demo.json", mode="compare", **extra):
    return client.post(f"{BASE}/execute", json={"serial": SERIAL, "scenario_filename": scenario, "mode": mode, **extra})


def _roi(report):
    return report["steps"][0]["rois"][0]


def test_baseline_saves_report_screens_and_ocr(env):
    r = _run(mode="baseline")
    assert r.status_code == 200, r.text
    rep = r.json()
    assert rep["summary"]["status"] == "BASELINE_SAVED"
    step = rep["steps"][0]
    assert step["success"] is True and step["detected_state"] == "home"
    assert step["screenshot_artifact"] == "step_01_home_screen.png"
    assert _roi(rep)["current_text"] == "300 G"
    assert _roi(rep)["current_artifact"] == "roi_step_01_gold.png"
    assert env["ocr_calls"] == [(GOLD, "ko")]
    run_dir = env["runs"] / rep["run_id"]
    assert (run_dir / "report.json").is_file()
    assert (run_dir / "step_01_home_screen.png").is_file()

    art = client.get(f"{BASE}/{rep['run_id']}/artifacts/step_01_home_screen.png")
    assert art.status_code == 200 and art.headers["content-type"] == "image/png"
    assert client.get(f"{BASE}/{rep['run_id']}").json()["run_id"] == rep["run_id"]
    listing = client.get(BASE).json()
    assert listing["items"][0]["run_id"] == rep["run_id"]
    assert listing["latest_baselines"] == {"demo.json": rep["run_id"]}


def test_compare_identical_is_unchanged(env):
    base = _run(mode="baseline").json()
    rep = _run().json()
    assert rep["baseline_run_id"] == base["run_id"]
    assert rep["summary"]["status"] == "UNCHANGED"
    assert rep["summary"]["has_changes"] is False
    roi = _roi(rep)
    assert roi["status"] == "UNCHANGED"
    assert roi["baseline_text"] == roi["current_text"] == "300 G"
    assert rep["steps"][0]["full_diff"]["visual_changed"] is False


def test_compare_changed_value_and_pixels(env):
    _run(mode="baseline")
    env["adapter"].png = _screen(gold_color=(90, 200, 90))
    env["text"] = "400 G"
    rep = _run().json()
    roi = _roi(rep)
    assert roi["status"] == "DATA_CHANGED"
    assert roi["visual_changed"] is True and roi["data_changed"] is True
    assert (roi["baseline_text"], roi["current_text"]) == ("300 G", "400 G")
    assert rep["summary"]["status"] == "CHANGED" and rep["summary"]["has_changes"] is True
    assert rep["summary"]["data_changed_rois"] == 1
    diff = client.get(f"{BASE}/{rep['run_id']}/artifacts/{roi['diff_artifact']}")
    assert diff.status_code == 200 and diff.headers["content-type"] == "image/png"
    for key in ("baseline_artifact", "current_artifact"):
        assert client.get(f"{BASE}/{rep['run_id']}/artifacts/{roi[key]}").status_code == 200


def test_compare_ui_only_change(env):
    _run(mode="baseline")
    env["adapter"].png = _screen(extra_ui=True)
    rep = _run().json()
    assert _roi(rep)["status"] == "UI_CHANGED"
    assert rep["summary"]["ui_changed_rois"] == 1 and rep["summary"]["status"] == "CHANGED"


def test_compare_expected_text_mismatch_is_regression(env):
    base = _run("regress.json", mode="baseline").json()
    assert base["summary"]["status"] == "BASELINE_SAVED"
    env["text"] = "400 G"
    rep = _run("regress.json").json()
    assert _roi(rep)["status"] == "REGRESSION"
    assert rep["summary"]["status"] == "REGRESSION"
    assert rep["summary"]["regression_rois"] == 1


def test_compare_without_baseline_conflicts(env):
    assert _run().status_code == 409


def test_ocr_failure_is_graceful(env, monkeypatch):
    monkeypatch.setattr(qa_runner, "OCR_EXTRACTOR", lambda png, region, *, language="ko": (None, "ocr_model_unavailable"))
    rep = _run(mode="baseline").json()
    assert rep["summary"]["status"] == "BASELINE_SAVED"
    assert _roi(rep)["current_text"] is None
    assert _roi(rep)["ocr_error"] == "ocr_model_unavailable"


def test_invalid_inputs_rejected(env):
    assert _run("../demo.json").status_code == 400
    assert _run(mode="nope").status_code == 422
    assert client.get(f"{BASE}/not-a-run").status_code == 400
    assert client.get(f"{BASE}/{'0' * 32}").status_code == 404
    rid = _run(mode="baseline").json()["run_id"]
    assert client.get(f"{BASE}/{rid}/artifacts/report.json").status_code == 400
    assert client.get(f"{BASE}/{rid}/artifacts/a..b.png").status_code == 400
    assert client.get(f"{BASE}/{rid}/artifacts/missing.png").status_code == 404


# ---------------------------------------------------------------------------
# M1-2b: project_slug isolation
# ---------------------------------------------------------------------------

def _seed_project(env, slug: str):
    """Write the same demo scenario + anchor template into scenarios/projects/<slug>."""
    scen = env["scen"] / "projects" / slug
    (scen / "templates").mkdir(parents=True, exist_ok=True)
    (scen / "templates" / "anchor.png").write_bytes(_crop(_screen(), (10, 10, 30, 30)))
    (scen / "demo.json").write_text(json.dumps(_scenario()), encoding="utf-8")
    return scen


def _err_code(resp):
    return resp.json()["error"]["code"]


def test_project_baseline_is_isolated_from_shared_and_other_projects(env):
    _seed_project(env, "game-a")
    _seed_project(env, "game-b")

    r = _run(mode="baseline", project_slug="game-a")
    assert r.status_code == 200, r.text
    rep = r.json()
    rid = rep["run_id"]
    assert rep["project_slug"] == "game-a"
    assert (env["runs"] / "projects" / "game-a" / rid / "report.json").is_file()
    assert not (env["runs"] / rid).exists()  # never written into the shared root

    own = client.get(BASE, params={"project_slug": "game-a"}).json()
    assert [i["run_id"] for i in own["items"]] == [rid]
    assert own["items"][0]["project_slug"] == "game-a"
    assert own["latest_baselines"] == {"demo.json": rid}

    for params in ({}, {"project_slug": "game-b"}, {"project_slug": ""}):
        other = client.get(BASE, params=params)
        assert other.status_code == 200, (params, other.text)
        assert other.json()["items"] == [], params
        assert other.json()["latest_baselines"] == {}, params


def test_project_run_and_artifact_are_not_readable_cross_project(env):
    _seed_project(env, "game-a")
    rid = _run(mode="baseline", project_slug="game-a").json()["run_id"]
    art = f"{BASE}/{rid}/artifacts/step_01_home_screen.png"

    assert client.get(f"{BASE}/{rid}", params={"project_slug": "game-a"}).json()["run_id"] == rid
    ok = client.get(art, params={"project_slug": "game-a"})
    assert ok.status_code == 200 and ok.headers["content-type"] == "image/png"

    for params in ({}, {"project_slug": "game-b"}):
        run_resp = client.get(f"{BASE}/{rid}", params=params)
        assert run_resp.status_code == 404, params
        assert _err_code(run_resp) == "RESOURCE_NOT_FOUND"
        art_resp = client.get(art, params=params)
        assert art_resp.status_code == 404, params
        assert _err_code(art_resp) == "RESOURCE_NOT_FOUND"


def test_project_compare_resolves_baseline_only_inside_its_project(env):
    _seed_project(env, "game-a")
    _seed_project(env, "game-b")
    base_a = _run(mode="baseline", project_slug="game-a").json()["run_id"]

    cmp_a = _run(project_slug="game-a")
    assert cmp_a.status_code == 200, cmp_a.text
    assert cmp_a.json()["baseline_run_id"] == base_a
    assert cmp_a.json()["summary"]["status"] == "UNCHANGED"

    # game-b has the same scenario filename but no baseline of its own: no leak from game-a.
    cmp_b = _run(project_slug="game-b")
    assert cmp_b.status_code == 409, cmp_b.text
    assert _err_code(cmp_b) == "BASELINE_NOT_FOUND"
    # Explicitly naming game-a's baseline from game-b is also not found.
    cmp_b_explicit = _run(project_slug="game-b", baseline_run_id=base_a)
    assert cmp_b_explicit.status_code == 404, cmp_b_explicit.text
    assert _err_code(cmp_b_explicit) == "BASELINE_NOT_FOUND"
    # The shared namespace does not see game-a's baseline either.
    cmp_shared = _run()
    assert cmp_shared.status_code == 409 and _err_code(cmp_shared) == "BASELINE_NOT_FOUND"
    assert client.get(BASE, params={"project_slug": "game-b"}).json()["items"] == []

    # A shared baseline does not satisfy a project compare either.
    _run(mode="baseline")
    assert _err_code(_run(project_slug="game-b")) == "BASELINE_NOT_FOUND"


def test_project_scenario_is_resolved_inside_its_namespace(env):
    # Shared demo.json exists, but game-c has no scenarios: must not fall back to shared.
    r = _run(mode="baseline", project_slug="game-c")
    assert r.status_code == 404, r.text
    assert not (env["runs"] / "projects" / "game-c").exists()


@pytest.mark.parametrize("slug", ["../escape", "BadSlug", "a\\b", "a/b", ".."])
def test_invalid_project_slug_rejected_without_side_effects(env, slug):
    before_scen = sorted(p.name for p in env["scen"].iterdir())
    responses = [
        _run(mode="baseline", project_slug=slug),
        client.post(f"{BASE}/execute", params={"project_slug": slug},
                    json={"serial": SERIAL, "scenario_filename": "demo.json", "mode": "baseline"}),
        client.get(BASE, params={"project_slug": slug}),
        client.get(f"{BASE}/{'0' * 32}", params={"project_slug": slug}),
        client.get(f"{BASE}/{'0' * 32}/artifacts/step_01_home_screen.png", params={"project_slug": slug}),
    ]
    for resp in responses:
        assert resp.status_code == 400, (slug, resp.request.url, resp.text)
        assert _err_code(resp) == "INVALID_PROJECT_SLUG"
    assert not env["runs"].exists()  # no runs root / namespace created
    assert sorted(p.name for p in env["scen"].iterdir()) == before_scen
    assert not (env["scen"] / "projects").exists()
    assert env["adapter"].actions == []


def test_execute_query_body_project_slug_mismatch_rejected(env):
    _seed_project(env, "game-a")
    _seed_project(env, "game-b")
    body = {"serial": SERIAL, "scenario_filename": "demo.json", "mode": "baseline", "project_slug": "game-b"}
    r = client.post(f"{BASE}/execute", params={"project_slug": "game-a"}, json=body)
    assert r.status_code == 400, r.text
    assert _err_code(r) == "INVALID_PROJECT_SLUG"
    assert not env["runs"].exists()

    # Matching query/body, and query-only, both target the project namespace.
    same = client.post(f"{BASE}/execute", params={"project_slug": "game-b"}, json=body)
    assert same.status_code == 200 and same.json()["project_slug"] == "game-b"
    query_only = client.post(f"{BASE}/execute", params={"project_slug": "game-a"},
                             json={k: v for k, v in body.items() if k != "project_slug"})
    assert query_only.status_code == 200 and query_only.json()["project_slug"] == "game-a"
    assert (env["runs"] / "projects" / "game-a" / query_only.json()["run_id"]).is_dir()


# ---------------------------------------------------------------------------
# M2-1b (PLAN-GAP-01): platform-separated baselines, pin / promote
# ---------------------------------------------------------------------------

@pytest.fixture
def ordered_clock(monkeypatch):
    """Strictly increasing ``created_at`` so "newest baseline" ordering is deterministic."""
    from datetime import datetime, timedelta, timezone

    base = datetime(2026, 12, 6, tzinfo=timezone.utc)
    tick = {"n": 0}

    def fake_now() -> str:
        tick["n"] += 1
        return (base + timedelta(seconds=tick["n"])).isoformat()

    monkeypatch.setattr(qa_runner, "_now", fake_now)
    return tick


def _ok(resp):
    assert resp.status_code == 200, resp.text
    return resp.json()


def _baseline(platform=None, scenario="demo.json"):
    extra = {"platform": platform} if platform else {}
    rep = _ok(_run(scenario, mode="baseline", **extra))
    assert rep["summary"]["status"] == "BASELINE_SAVED"
    return rep["run_id"]


def _compare(platform=None, scenario="demo.json", **extra):
    if platform:
        extra["platform"] = platform
    return _run(scenario, **extra)


def _pin(run_id, pinned=True, **params):
    return client.post(f"{BASE}/{run_id}/pin-baseline", json={"pinned": pinned}, params=params or None)


def _listing():
    return _ok(client.get(BASE))


def test_platform_baselines_are_listed_separately(env, ordered_clock):
    ios = _baseline("ios")
    android = _baseline("android")

    listing = _listing()
    assert listing["latest_baselines_by_platform"] == {"demo.json::android": android, "demo.json::ios": ios}
    assert listing["latest_baselines"] == {"demo.json": android}  # legacy key: newest of any platform
    assert listing["pinned_baselines"] == {}
    by_id = {item["run_id"]: item for item in listing["items"]}
    assert by_id[ios]["platform"] == "ios" and by_id[android]["platform"] == "android"
    for item in by_id.values():
        assert item["screen_size"] == {"width": W, "height": H}
        assert item["pinned"] is False
        assert "promoted_from_run_id" in item
    assert _ok(client.get(f"{BASE}/{ios}"))["platform"] == "ios"


def test_compare_never_crosses_platform_baselines(env, ordered_clock):
    ios = _baseline("ios")
    android = _baseline("android")  # newer than the ios baseline

    cmp_ios = _ok(_compare("ios"))
    assert cmp_ios["baseline_run_id"] == ios
    assert cmp_ios["platform"] == "ios"
    assert cmp_ios["summary"]["status"] == "UNCHANGED"
    cmp_android = _ok(_compare("android"))
    assert cmp_android["baseline_run_id"] == android
    # Default (no platform) is android.
    assert _ok(_compare())["baseline_run_id"] == android

    # Explicitly naming another platform's baseline is a mismatch, not a silent cross-match.
    explicit = _compare("ios", baseline_run_id=android)
    assert explicit.status_code == 409, explicit.text
    assert _err_code(explicit) == "BASELINE_MISMATCH"


def test_compare_on_platform_without_baseline_conflicts(env, ordered_clock):
    _baseline("android")
    missing = _compare("ios")
    assert missing.status_code == 409, missing.text
    assert _err_code(missing) == "BASELINE_NOT_FOUND"

    # Symmetric: an ios-only baseline does not satisfy an android compare.
    _baseline("ios", scenario="regress.json")
    for platform in ("android", None):
        resp = _compare(platform, scenario="regress.json")
        assert resp.status_code == 409, (platform, resp.text)
        assert _err_code(resp) == "BASELINE_NOT_FOUND"
    assert _compare("ios", scenario="regress.json").status_code == 200


def test_invalid_platform_rejected(env):
    assert _run(mode="baseline", platform="windows").status_code == 422
    assert not env["runs"].exists()
    assert env["adapter"].actions == []


def test_pinned_baseline_wins_over_newer_unpinned(env, ordered_clock):
    old = _baseline()
    pinned = _ok(_pin(old))
    assert pinned == {
        "run_id": old, "pinned": True, "scenario_filename": "demo.json",
        "platform": "android", "unpinned_run_ids": [],
    }
    newer = _baseline()

    assert _ok(_compare())["baseline_run_id"] == old
    listing = _listing()
    assert listing["pinned_baselines"] == {"demo.json::android": old}
    assert listing["latest_baselines_by_platform"]["demo.json::android"] == newer
    assert {i["run_id"]: i["pinned"] for i in listing["items"] if i["mode"] == "baseline"} == {old: True, newer: False}
    assert _ok(client.get(f"{BASE}/{old}"))["pinned"] is True


def test_pinning_second_baseline_unpins_first_and_unpin_reverts_to_newest(env, ordered_clock):
    first = _baseline()
    second = _baseline()
    newest = _baseline()
    ios = _baseline("ios")
    assert _ok(_pin(ios))["pinned"] is True

    _ok(_pin(first))
    assert _ok(_compare())["baseline_run_id"] == first

    swapped = _ok(_pin(second))
    assert swapped["unpinned_run_ids"] == [first]  # ios pin is a different key: untouched
    assert _ok(client.get(f"{BASE}/{first}"))["pinned"] is False
    assert _ok(client.get(f"{BASE}/{ios}"))["pinned"] is True
    assert _ok(_compare())["baseline_run_id"] == second
    assert _listing()["pinned_baselines"] == {"demo.json::android": second, "demo.json::ios": ios}

    # Re-pinning the same run is idempotent.
    assert _ok(_pin(second))["unpinned_run_ids"] == []

    unpinned = _ok(_pin(second, pinned=False))
    assert unpinned["pinned"] is False and unpinned["unpinned_run_ids"] == []
    assert _ok(_compare())["baseline_run_id"] == newest
    assert _listing()["pinned_baselines"] == {"demo.json::ios": ios}
    assert _ok(_compare("ios"))["baseline_run_id"] == ios


def test_pin_rejects_non_baseline_and_bad_ids(env, ordered_clock):
    _baseline()
    cmp_id = _ok(_compare())["run_id"]
    for pinned in (True, False):
        resp = _pin(cmp_id, pinned=pinned)
        assert resp.status_code in (400, 409), resp.text
        assert _err_code(resp) == "NOT_A_BASELINE"
    assert _ok(client.get(f"{BASE}/{cmp_id}"))["pinned"] is False
    assert _listing()["pinned_baselines"] == {}

    assert _pin("not-a-run").status_code == 400
    missing = _pin("0" * 32)
    assert missing.status_code == 404 and _err_code(missing) == "RESOURCE_NOT_FOUND"


def test_pin_rejects_failed_baseline(env, ordered_clock):
    # A frame without the checker anchor makes the step fail -> baseline status FAILED.
    gradient = Image.new("RGB", (W, H))
    gradient.putdata([((x * 3) % 256, (y * 5) % 256, (x + y) % 256) for y in range(H) for x in range(W)])
    buf = io.BytesIO()
    gradient.save(buf, format="PNG")
    env["adapter"].png = buf.getvalue()
    rep = _ok(_run(mode="baseline"))
    assert rep["summary"]["status"] == "FAILED"
    resp = _pin(rep["run_id"])
    assert resp.status_code == 409 and _err_code(resp) == "NOT_A_BASELINE"


def test_pin_is_isolated_per_project(env, ordered_clock):
    _seed_project(env, "game-a")
    rid = _ok(_run(mode="baseline", project_slug="game-a"))["run_id"]
    # Not visible from the shared namespace.
    assert _pin(rid).status_code == 404
    assert _ok(_pin(rid, project_slug="game-a"))["pinned"] is True
    assert _ok(client.get(BASE, params={"project_slug": "game-a"}))["pinned_baselines"] == {"demo.json::android": rid}


def test_promote_compare_run_to_pinned_baseline(env, ordered_clock):
    original = _baseline()
    env["adapter"].png = _screen(gold_color=(90, 200, 90))
    env["text"] = "400 G"
    changed = _ok(_compare())
    assert changed["baseline_run_id"] == original
    assert changed["summary"]["status"] == "CHANGED"

    promoted = _ok(client.post(f"{BASE}/{changed['run_id']}/promote-baseline", json={"pin": True}))
    new_id = promoted["run_id"]
    assert new_id not in (original, changed["run_id"])
    assert promoted["mode"] == "baseline"
    assert promoted["promoted_from_run_id"] == changed["run_id"]
    assert promoted["pinned"] is True
    assert promoted["platform"] == "android"
    assert promoted["screen_size"] == {"width": W, "height": H}
    assert promoted["summary"]["status"] == "BASELINE_SAVED"
    step = promoted["steps"][0]
    assert step["screenshot_artifact"] == "step_01_home_screen.png"
    assert step["rois"][0]["current_text"] == "400 G" and step["rois"][0]["status"] == "BASELINE"
    assert client.get(f"{BASE}/{new_id}/artifacts/step_01_home_screen.png").status_code == 200
    assert (env["runs"] / new_id / "report.json").is_file()

    # Persisted state and listing agree; the source compare run is untouched.
    stored = _ok(client.get(f"{BASE}/{new_id}"))
    assert stored["pinned"] is True and stored["promoted_from_run_id"] == changed["run_id"]
    source = _ok(client.get(f"{BASE}/{changed['run_id']}"))
    assert source["mode"] == "compare" and source["summary"]["status"] == "CHANGED"
    listing = _listing()
    assert listing["pinned_baselines"] == {"demo.json::android": new_id}
    item = next(i for i in listing["items"] if i["run_id"] == new_id)
    assert item["promoted_from_run_id"] == changed["run_id"] and item["pinned"] is True

    # A newer unpinned baseline with the *old* look does not displace the pinned promotion.
    env["adapter"].png = _screen()
    env["text"] = "300 G"
    _baseline()
    env["adapter"].png = _screen(gold_color=(90, 200, 90))
    env["text"] = "400 G"
    after = _ok(_compare())
    assert after["baseline_run_id"] == new_id
    assert after["summary"]["status"] == "UNCHANGED"
    assert _roi(after)["baseline_text"] == "400 G"


def test_promote_without_pin_and_invalid_sources(env, ordered_clock):
    base = _baseline("ios")
    cmp_id = _ok(_compare("ios"))["run_id"]
    # Empty JSON body -> default pin=False. (A body-less POST is rejected 415 by the
    # JSON content-type middleware even though the route declares the body optional.)
    promoted = _ok(client.post(f"{BASE}/{cmp_id}/promote-baseline", json={}))
    assert promoted["pinned"] is False and promoted["platform"] == "ios"
    # Unpinned promotion is simply the newest ios baseline.
    assert _listing()["latest_baselines_by_platform"]["demo.json::ios"] == promoted["run_id"]
    assert _ok(_compare("ios"))["baseline_run_id"] == promoted["run_id"]
    assert _compare("android").status_code == 409  # promotion never crosses platforms

    for bad in (base, promoted["run_id"]):  # baselines cannot be promoted
        resp = client.post(f"{BASE}/{bad}/promote-baseline", json={"pin": True})
        assert resp.status_code == 409, resp.text
        assert _err_code(resp) == "BASELINE_PROMOTION_INVALID"
    assert client.post(f"{BASE}/{'0' * 32}/promote-baseline", json={}).status_code == 404
    assert client.post(f"{BASE}/bad/promote-baseline", json={}).status_code == 400


# ---------------------------------------------------------------------------
# M2-2c: execute_qa_run end-to-end regressions (normalized coords, orientation)
# ---------------------------------------------------------------------------

NORM_GOLD = {"x": 0.5, "y": 0.5, "width": 0.375, "height": 0.25}  # -> 80,60 60x30 on 160x120


def _normalized_scenario() -> dict:
    scenario = _scenario()
    step = scenario["steps"][0]
    step["action"] = {"kind": "tap", "nx": 0.5, "ny": 0.5}
    step["watch_regions"] = [{"name": "gold", "normalized_region": NORM_GOLD}]
    scenario["ignore_regions"] = [
        {"normalized_region": {"x": 0.9, "y": 0.0, "width": 0.1, "height": 0.1}},
        {"region": {"x": 0, "y": 110, "width": 20, "height": 10}},
    ]
    return scenario


def test_normalized_tap_and_watch_region_run_end_to_end(env):
    (env["scen"] / "norm.json").write_text(json.dumps(_normalized_scenario()), encoding="utf-8")
    expected_region = {"x": 80, "y": 60, "width": 60, "height": 30}

    base = _ok(_run("norm.json", mode="baseline"))
    assert base["summary"]["status"] == "BASELINE_SAVED", base
    step = base["steps"][0]
    assert step["success"] is True and step["reason"] == "step_succeeded"

    actions = env["adapter"].actions
    assert len(actions) == 1
    tap = actions[0]
    assert tap.kind.value == "tap"
    assert (tap.x, tap.y) == (80, 60)
    assert type(tap.x) is int and type(tap.y) is int
    assert tap.is_normalized is False

    roi = _roi(base)
    assert roi["region"] == expected_region  # resolved pixels, not the authored fractions
    assert roi["normalized_region"] == NORM_GOLD
    assert roi["current_artifact"] == "roi_step_01_gold.png"
    assert env["ocr_calls"] == [(expected_region, "ko")]

    cmp_rep = _ok(_run("norm.json"))
    assert cmp_rep["baseline_run_id"] == base["run_id"]
    assert cmp_rep["summary"]["status"] == "UNCHANGED", cmp_rep["summary"]
    assert cmp_rep["steps"][0]["success"] is True
    cmp_roi = _roi(cmp_rep)
    assert cmp_roi["region"] == expected_region
    assert cmp_roi["status"] == "UNCHANGED"
    assert cmp_rep["steps"][0]["full_diff"]["visual_changed"] is False
    assert cmp_rep["steps"][0]["full_diff"]["ignored_pixel_ratio"] > 0.0
    assert len(env["adapter"].actions) == 2
    assert all((a.x, a.y) == (80, 60) for a in env["adapter"].actions)


def test_expected_orientation_mismatch_fails_without_dispatch(env):
    portrait = Image.new("RGB", (108, 192), (40, 40, 60))
    buf = io.BytesIO()
    portrait.save(buf, format="PNG")
    env["adapter"].png = buf.getvalue()
    scenario = _normalized_scenario()
    scenario["expected_orientation"] = "landscape"
    (env["scen"] / "landscape.json").write_text(json.dumps(scenario), encoding="utf-8")

    rep = _ok(_run("landscape.json", mode="baseline"))
    step = rep["steps"][0]
    assert step["success"] is False
    assert step["reason"] == "ORIENTATION_MISMATCH"
    assert "landscape" in (step["error"] or "") and "portrait" in step["error"]
    assert rep["summary"]["status"] == "FAILED"
    assert env["adapter"].actions == []  # 0 perform_action calls
    assert step["screenshot_artifact"] == "step_01_home_screen.png"
    assert _roi(rep)["region"] == {"x": 54, "y": 96, "width": 41, "height": 48}  # resolved on the portrait frame


def test_crop_template_saves_png_and_rejects_traversal(env, monkeypatch):
    monkeypatch.setattr(dm, "capture_screen", lambda serial: (_screen(), W, H))
    url = "/api/v1/scenarios/crop-template"
    r = client.post(url, json={"serial": SERIAL, "name": "logo", "region": {"x": 10, "y": 10, "width": 20, "height": 20}})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["template_path"] == "templates/logo.png"
    assert (body["width"], body["height"]) == (20, 20)
    assert len(body["sha256"]) == 64
    assert (env["scen"] / "templates" / "logo.png").is_file()

    clamped = client.post(url, json={"serial": SERIAL, "name": "edge.png", "region": {"x": 150, "y": 0, "width": 50, "height": 10}}).json()
    assert clamped["template_path"] == "templates/edge.png" and clamped["width"] == 10

    for bad in ("../evil", "a/b", "a\\b", "..png", ".hidden"):
        resp = client.post(url, json={"serial": SERIAL, "name": bad, "region": {"x": 0, "y": 0, "width": 5, "height": 5}})
        assert resp.status_code == 400, bad
    assert not (env["scen"].parent / "evil.png").exists()
    outside = client.post(url, json={"serial": SERIAL, "name": "off", "region": {"x": 500, "y": 500, "width": 5, "height": 5}})
    assert outside.status_code == 400
