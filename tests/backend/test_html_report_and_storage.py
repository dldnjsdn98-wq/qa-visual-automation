"""No-DB tests for M4-3b: offline HTML report (``services.html_report`` + ``GET
/api/v1/qa-runs/{run_id}/report.html``) and ``services.storage_maintenance``.

All run directories live under pytest ``tmp_path`` (QA_RUNS_ROOT / QA_RECORDINGS_ROOT /
STORAGE_ROOT redirected). The Recycle Bin helper is always an injected fake; nothing is
ever moved to the real OS Recycle Bin or permanently deleted by these tests.
"""
from __future__ import annotations

import base64
import io
import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from backend.app.errors import DomainError
from backend.app.main import app
from backend.app.services import html_report, storage_maintenance

client = TestClient(app)  # no lifespan -> no DB

NOW = datetime(2026, 12, 1, 12, 0, 0, tzinfo=timezone.utc)
XSS = '<script>alert("x")</script><img src=x onerror=alert(1)>"\'&'


def _png(color=(10, 20, 30), size=(8, 6)) -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", size, color).save(buf, format="PNG")
    return buf.getvalue()


def _hex(n: int) -> str:
    return f"{n:032x}"


def _write_run(root: Path, run_id: str, report: dict, artifacts: dict[str, bytes] | None = None) -> Path:
    run_dir = root / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    data = {"run_id": run_id, **report}
    (run_dir / "report.json").write_text(json.dumps(data), encoding="utf-8")
    for name, blob in (artifacts or {}).items():
        (run_dir / name).write_bytes(blob)
    return run_dir


@pytest.fixture
def roots(tmp_path, monkeypatch):
    runs = tmp_path / "qa_runs"
    recs = tmp_path / "recordings"
    shots = tmp_path / "screens"
    for p in (runs, recs, shots):
        p.mkdir()
    monkeypatch.setenv("QA_RUNS_ROOT", str(runs))
    monkeypatch.setenv("QA_RECORDINGS_ROOT", str(recs))
    monkeypatch.setattr(storage_maintenance, "_screenshots_root", lambda: shots)
    return {"runs": runs, "recs": recs, "shots": shots}


# ---------------------------------------------------------------------------
# HTML report
# ---------------------------------------------------------------------------

def _xss_report(run_id: str) -> dict:
    return {
        "mode": "compare",
        "scenario_filename": "demo.yaml",
        "scenario_name": XSS,
        "serial": "SER<b>1</b>",
        "platform": "android",
        "created_at": "2026-11-30T00:00:00Z",
        "summary": {"status": 'REGRESSION" onmouseover="x', "headline": XSS, "total_steps": 1},
        "steps": [{
            "step_index": 1,
            "name": XSS,
            "success": False,
            "reason": XSS,
            "error": XSS,
            "detected_state": "home",
            "screenshot_artifact": "step_01.png",
            "baseline_artifact": "base_01.png",
            "full_diff": {"diff_artifact": "diff_01.png", "visual_similarity": 0.91, "visual_changed": True},
            "rois": [{
                "name": XSS, "status": "REGRESSION", "reason": XSS,
                "expected_text": XSS, "baseline_text": "100", "current_text": "<i>200</i>",
                "current_artifact": "roi_cur.png",
                # Traversal / external attempts must never be inlined or linked.
                "baseline_artifact": "../outside.png",
                "diff_artifact": "https://evil.example/x.png",
            }],
        }],
    }


def _artifacts() -> dict[str, bytes]:
    return {
        "step_01.png": _png((1, 2, 3)),
        "base_01.png": _png((4, 5, 6)),
        "diff_01.png": _png((7, 8, 9)),
        "roi_cur.png": _png((9, 9, 9)),
    }


@pytest.fixture
def xss_run(roots):
    run_id = _hex(0xABC)
    _write_run(roots["runs"], run_id, _xss_report(run_id), _artifacts())
    (roots["runs"] / "outside.png").write_bytes(_png((255, 0, 0)))
    return run_id, roots["runs"] / run_id


def _assert_offline(doc: str) -> None:
    assert re.search(r"https?://", doc, re.IGNORECASE) is None
    assert "//cdn" not in doc.lower()
    # No <script>, <link>, <iframe>, <object> elements at all.
    for tag in ("<script", "<link", "<iframe", "<object", "<embed", "@import"):
        assert tag not in doc.lower(), tag
    for src in re.findall(r'src="([^"]*)"', doc):
        assert src.startswith("data:image/"), src


def _assert_escaped(doc: str) -> None:
    assert XSS not in doc
    assert "<script>alert" not in doc
    assert "<img src=x" not in doc
    assert "onerror=alert(1)>" not in doc
    assert "&lt;script&gt;alert(&quot;x&quot;)&lt;/script&gt;" in doc
    assert "<i>200</i>" not in doc and "&lt;i&gt;200&lt;/i&gt;" in doc
    assert "SER<b>1</b>" not in doc
    # Status cannot break out of the class attribute.
    assert 'onmouseover="x' not in doc


@pytest.mark.parametrize("engine", ["stdlib", "auto"])
def test_render_html_self_contained_offline_and_escaped(xss_run, engine):
    run_id, run_dir = xss_run
    doc = html_report.render_qa_run_html(_xss_report(run_id), run_dir, engine=engine)
    assert doc.startswith("<!DOCTYPE html>")
    assert "Content-Security-Policy" in doc and "default-src &#x27;none&#x27;" in doc
    _assert_offline(doc)
    _assert_escaped(doc)
    # Step screenshot inlined as Base64 PNG data URI and decodes back to the artifact bytes.
    expected = base64.b64encode(_artifacts()["step_01.png"]).decode("ascii")
    assert f"data:image/png;base64,{expected}" in doc
    uris = re.findall(r'src="data:image/png;base64,([A-Za-z0-9+/=]+)"', doc)
    assert uris and all(base64.b64decode(u).startswith(b"\x89PNG") for u in uris)
    # Traversal artifact never inlined.
    outside = base64.b64encode(_png((255, 0, 0))).decode("ascii")
    assert outside not in doc


def test_render_jinja2_engine_escapes_when_installed(xss_run):
    pytest.importorskip("jinja2")
    run_id, run_dir = xss_run
    doc = html_report.render_qa_run_html(_xss_report(run_id), run_dir, engine="jinja2")
    _assert_offline(doc)
    _assert_escaped(doc)


def test_jinja2_engine_without_jinja2_raises_but_auto_falls_back(xss_run, monkeypatch):
    run_id, run_dir = xss_run
    monkeypatch.setattr(html_report, "render_view_model_jinja", lambda vm: None)
    with pytest.raises(RuntimeError):
        html_report.render_qa_run_html(_xss_report(run_id), run_dir, engine="jinja2")
    doc = html_report.render_qa_run_html(_xss_report(run_id), run_dir, engine="auto")
    _assert_escaped(doc)


def test_image_budget_omits_oversized_images(xss_run, monkeypatch):
    run_id, run_dir = xss_run
    monkeypatch.setattr(html_report, "MAX_INLINE_IMAGE_BYTES", 10)
    doc = html_report.render_qa_run_html(_xss_report(run_id), run_dir, engine="stdlib")
    assert "data:image/" not in doc
    assert "image(s) omitted" in doc


def test_safe_run_id():
    assert html_report.safe_run_id('a"b\r\nc/../d') == "a_b_c_d"
    assert html_report.safe_run_id("") == "run"
    assert html_report.safe_run_id(None) == "run"


def test_report_html_endpoint_headers_and_body(xss_run):
    run_id, _ = xss_run
    res = client.get(f"/api/v1/qa-runs/{run_id}/report.html")
    assert res.status_code == 200
    assert res.headers["content-type"] == "text/html; charset=utf-8"
    disposition = res.headers["content-disposition"]
    assert disposition == f'attachment; filename="qa_report_{run_id}.html"'
    assert res.headers["x-content-type-options"] == "nosniff"
    assert res.headers["cache-control"] == "no-store"
    doc = res.content.decode("utf-8")
    _assert_offline(doc)
    _assert_escaped(doc)
    assert "data:image/png;base64," in doc


def test_report_html_endpoint_404_and_400(roots):
    res = client.get(f"/api/v1/qa-runs/{_hex(0xDEAD)}/report.html")
    assert res.status_code == 404
    assert res.json()["error"]["code"] == "RESOURCE_NOT_FOUND"
    bad = client.get("/api/v1/qa-runs/not-a-run/report.html")
    assert bad.status_code == 400 and bad.json()["error"]["code"] == "INVALID_RUN_ID"


def test_report_html_endpoint_project_slug_namespace(roots):
    run_id = _hex(0xBEEF)
    ns = roots["runs"] / "projects" / "alpha"
    _write_run(ns, run_id, {"mode": "baseline", "scenario_filename": "a.yaml", "summary": {}, "steps": []})
    assert client.get(f"/api/v1/qa-runs/{run_id}/report.html").status_code == 404
    res = client.get(f"/api/v1/qa-runs/{run_id}/report.html", params={"project_slug": "alpha"})
    assert res.status_code == 200
    assert client.get(f"/api/v1/qa-runs/{run_id}/report.html", params={"project_slug": "../x"}).status_code == 400


# ---------------------------------------------------------------------------
# Storage summary
# ---------------------------------------------------------------------------

def _iso(days_ago: float) -> str:
    return (NOW - timedelta(days=days_ago)).isoformat().replace("+00:00", "Z")


def _baseline(days_ago: float, scenario="s.yaml", pinned=False, platform="android") -> dict:
    report = {"mode": "baseline", "scenario_filename": scenario, "platform": platform,
              "created_at": _iso(days_ago), "summary": {"status": "BASELINE_SAVED"}}
    if pinned:
        report["pinned"] = True
    return report


def _compare(days_ago: float, scenario="s.yaml") -> dict:
    return {"mode": "compare", "scenario_filename": scenario, "platform": "android",
            "created_at": _iso(days_ago), "summary": {"status": "UNCHANGED"}}


def _report_bytes(run_dir: Path) -> int:
    return sum(p.stat().st_size for p in run_dir.rglob("*") if p.is_file())


def test_storage_summary_global_and_project(roots):
    runs, recs, shots = roots["runs"], roots["recs"], roots["shots"]
    a = _write_run(runs, _hex(1), _baseline(1, pinned=True), {"x.png": b"a" * 100})
    b = _write_run(runs, _hex(2), _compare(1), {"y.png": b"b" * 50})
    c = _write_run(runs / "projects" / "alpha", _hex(3), _compare(1), {"z.png": b"c" * 70})
    (runs / "not-a-run").mkdir()
    (runs / "not-a-run" / "junk.bin").write_bytes(b"j" * 9)
    rec = recs / _hex(10)
    rec.mkdir()
    (rec / "f.png").write_bytes(b"r" * 33)
    rec2 = recs / "projects" / "alpha" / _hex(11)
    rec2.mkdir(parents=True)
    (rec2 / "f.png").write_bytes(b"r" * 17)
    (shots / "obj.bin").write_bytes(b"s" * 21)

    total_runs = _report_bytes(a) + _report_bytes(b) + _report_bytes(c) + 9
    glob = storage_maintenance.get_storage_summary()
    assert glob["project_slug"] is None
    assert glob["qa_runs_bytes"] == total_runs
    assert glob["recordings_bytes"] == 50
    assert glob["screenshots_bytes"] == 21
    assert glob["total_bytes"] == total_runs + 50 + 21
    assert glob["run_count"] == 3
    assert glob["pinned_run_count"] == 1
    assert glob["recording_count"] == 2

    proj = storage_maintenance.get_storage_summary("alpha")
    assert proj["project_slug"] == "alpha"
    assert proj["qa_runs_bytes"] == _report_bytes(c)
    assert proj["recordings_bytes"] == 17
    assert proj["screenshots_bytes"] == 21  # shared global object store
    assert proj["run_count"] == 1 and proj["pinned_run_count"] == 0 and proj["recording_count"] == 1

    with pytest.raises(DomainError) as exc:
        storage_maintenance.get_storage_summary("../evil")
    assert exc.value.status == 400 and exc.value.code == "INVALID_PROJECT_SLUG"


def test_storage_summary_empty_roots(tmp_path, monkeypatch):
    monkeypatch.setenv("QA_RUNS_ROOT", str(tmp_path / "missing_runs"))
    monkeypatch.setenv("QA_RECORDINGS_ROOT", str(tmp_path / "missing_recs"))
    monkeypatch.setattr(storage_maintenance, "_screenshots_root", lambda: tmp_path / "missing_shots")
    summary = storage_maintenance.get_storage_summary()
    assert summary["total_bytes"] == 0 and summary["run_count"] == 0 and summary["recording_count"] == 0


# ---------------------------------------------------------------------------
# Cleanup
# ---------------------------------------------------------------------------

def _snapshot(root: Path) -> dict[str, bytes]:
    return {str(p.relative_to(root)): p.read_bytes() for p in sorted(root.rglob("*")) if p.is_file()}


@pytest.fixture
def aged_runs(roots):
    runs = roots["runs"]
    ids = {
        "old_compare": _hex(0x101),
        "old_pinned": _hex(0x102),          # older than threshold but pinned -> never touched
        "old_baseline_superseded": _hex(0x103),
        "newest_baseline": _hex(0x104),     # unpinned latest baseline -> protected fallback
        "recent_compare": _hex(0x105),
        "bad_time": _hex(0x106),
        "proj_old": _hex(0x107),
    }
    _write_run(runs, ids["old_compare"], _compare(90), {"a.png": b"1" * 40})
    _write_run(runs, ids["old_pinned"], _baseline(400, scenario="p.yaml", pinned=True), {"a.png": b"2" * 40})
    _write_run(runs, ids["old_baseline_superseded"], _baseline(120), {"a.png": b"3" * 40})
    _write_run(runs, ids["newest_baseline"], _baseline(60), {"a.png": b"4" * 40})
    _write_run(runs, ids["recent_compare"], _compare(2), {"a.png": b"5" * 40})
    _write_run(runs, ids["bad_time"], {**_compare(0), "created_at": "not-a-date"})
    _write_run(runs / "projects" / "alpha", ids["proj_old"], _compare(45), {"a.png": b"6" * 40})
    # In-flight run without report.json is never a candidate.
    (runs / _hex(0x108)).mkdir()
    return ids


def test_cleanup_dry_run_previews_without_touching_files(roots, aged_runs):
    before = _snapshot(roots["runs"])
    calls = []
    result = storage_maintenance.cleanup_old_qa_runs(30, dry_run=True, now=NOW, trash=calls.append)
    assert calls == []
    assert _snapshot(roots["runs"]) == before
    ids = {c["run_id"] for c in result["candidates"]}
    assert ids == {aged_runs["old_compare"], aged_runs["old_baseline_superseded"], aged_runs["proj_old"]}
    assert aged_runs["old_pinned"] not in ids
    assert result["dry_run"] is True
    assert result["moved_count"] == 0 and result["moved_bytes"] == 0
    assert all(c["moved"] is False for c in result["candidates"])
    assert result["skipped_pinned_count"] == 1
    assert result["skipped_latest_baseline_count"] == 1
    assert result["skipped_unreadable_count"] == 2  # bad timestamp + dir without report
    assert result["candidate_bytes"] == sum(c["bytes"] for c in result["candidates"]) > 0
    proj = [c for c in result["candidates"] if c["run_id"] == aged_runs["proj_old"]]
    assert proj[0]["project_slug"] == "alpha"


def test_cleanup_default_is_dry_run(roots, aged_runs):
    before = _snapshot(roots["runs"])
    result = storage_maintenance.cleanup_old_qa_runs(now=NOW, trash=lambda p: pytest.fail("trash called"))
    assert result["dry_run"] is True
    assert _snapshot(roots["runs"]) == before


def test_cleanup_project_scope_only(roots, aged_runs):
    result = storage_maintenance.cleanup_old_qa_runs(30, dry_run=True, project_slug="alpha", now=NOW)
    assert [c["run_id"] for c in result["candidates"]] == [aged_runs["proj_old"]]
    assert result["project_slug"] == "alpha"


def test_cleanup_never_touches_pinned_even_when_ancient(roots):
    runs = roots["runs"]
    pinned = [_hex(0x201), _hex(0x202)]
    _write_run(runs, pinned[0], _baseline(3000, scenario="a.yaml", pinned=True))
    _write_run(runs, pinned[1], {**_compare(3000), "pinned": True})
    calls: list[Path] = []
    result = storage_maintenance.cleanup_old_qa_runs(1, dry_run=False, now=NOW, trash=calls.append)
    assert calls == []
    assert result["candidate_count"] == 0 and result["skipped_pinned_count"] == 2
    assert all((runs / r / "report.json").is_file() for r in pinned)


def _fake_recycler(bin_dir: Path, calls: list[Path]):
    """Simulates the OS Recycle Bin by moving the dir into a tmp 'bin' (no deletion)."""
    bin_dir.mkdir(exist_ok=True)

    def move(path: Path) -> None:
        calls.append(path)
        path.rename(bin_dir / path.name)

    return move


def test_cleanup_real_run_moves_only_expired_unpinned(roots, aged_runs, tmp_path):
    runs = roots["runs"]
    calls: list[Path] = []
    result = storage_maintenance.cleanup_old_qa_runs(
        30, dry_run=False, now=NOW, trash=_fake_recycler(tmp_path / "bin", calls)
    )
    expected = {aged_runs["old_compare"], aged_runs["old_baseline_superseded"], aged_runs["proj_old"]}
    assert {p.name for p in calls} == expected
    base = runs.resolve()
    for p in calls:
        p.resolve(strict=False).relative_to(base)  # inside storage root
        assert storage_maintenance.qa_run_store.RUN_ID_RE.fullmatch(p.name)
    assert result["dry_run"] is False
    assert result["moved_count"] == 3 and result["errors"] == []
    assert result["moved_bytes"] == result["candidate_bytes"]
    for key in ("old_pinned", "newest_baseline", "recent_compare", "bad_time"):
        assert (runs / aged_runs[key] / "report.json").is_file(), key
    assert (runs / _hex(0x108)).is_dir()
    assert {p.name for p in (tmp_path / "bin").iterdir()} == expected


def test_cleanup_fails_closed_when_recycle_bin_unavailable(roots, aged_runs, monkeypatch):
    before = _snapshot(roots["runs"])
    monkeypatch.setattr(storage_maintenance, "resolve_trash", lambda sample: None)
    with pytest.raises(DomainError) as exc:
        storage_maintenance.cleanup_old_qa_runs(30, dry_run=False, now=NOW)
    assert exc.value.status == 503 and exc.value.code == "RECYCLE_BIN_UNAVAILABLE"
    assert _snapshot(roots["runs"]) == before


def test_cleanup_recycle_failure_keeps_dirs_and_reports_errors(roots, aged_runs):
    before = _snapshot(roots["runs"])
    calls: list[Path] = []

    def broken(path: Path) -> None:
        calls.append(path)
        raise OSError("SHFileOperationW failed")

    result = storage_maintenance.cleanup_old_qa_runs(30, dry_run=False, now=NOW, trash=broken)
    assert len(calls) == 3
    assert result["moved_count"] == 0 and result["moved_bytes"] == 0
    assert {e["error"] for e in result["errors"]} == {"RECYCLE_FAILED: OSError"}
    assert _snapshot(roots["runs"]) == before


def test_cleanup_noop_mover_reported_incomplete(roots, aged_runs):
    """A helper that 'succeeds' but leaves the directory is not counted as moved."""
    result = storage_maintenance.cleanup_old_qa_runs(30, dry_run=False, now=NOW, trash=lambda p: None)
    assert result["moved_count"] == 0
    assert {e["error"] for e in result["errors"]} == {"RECYCLE_INCOMPLETE"}


def test_cleanup_rejects_paths_outside_storage_root(roots, aged_runs, monkeypatch):
    calls: list[Path] = []
    monkeypatch.setattr(storage_maintenance, "_inside", lambda child, parent: False)
    result = storage_maintenance.cleanup_old_qa_runs(30, dry_run=False, now=NOW, trash=calls.append)
    assert calls == []
    assert {e["error"] for e in result["errors"]} == {"PATH_REJECTED"}


def test_resolve_trash_uses_recycle_bin_only(monkeypatch, tmp_path):
    if storage_maintenance.sys.platform != "win32":
        pytest.skip("Windows Recycle Bin probe")
    monkeypatch.setattr(storage_maintenance, "_windows_recycle_available", lambda p: False)
    assert storage_maintenance.resolve_trash(tmp_path) is None
    monkeypatch.setattr(storage_maintenance, "_windows_recycle_available", lambda p: True)
    assert storage_maintenance.resolve_trash(tmp_path) is storage_maintenance._windows_recycle

    def boom(p):
        raise OSError("probe failed")

    monkeypatch.setattr(storage_maintenance, "_windows_recycle_available", boom)
    assert storage_maintenance.resolve_trash(tmp_path) is None


@pytest.mark.parametrize("days", [0, -1, 3651, 1.5, True, "30"])
def test_cleanup_rejects_invalid_threshold(roots, days):
    with pytest.raises(DomainError) as exc:
        storage_maintenance.cleanup_old_qa_runs(days, now=NOW)
    assert exc.value.status == 422


def test_cleanup_does_not_hold_baseline_lock_during_trash_io(roots, aged_runs, tmp_path):
    """_BASELINE_LOCK must be released before calling the OS Recycle Bin mover."""
    lock_was_free: list[bool] = []
    recycler = _fake_recycler(tmp_path / "bin", [])

    def check_lock_mover(path: Path) -> None:
        acquired = storage_maintenance.qa_run_store.BASELINE_LOCK.acquire(blocking=False)
        if acquired:
            storage_maintenance.qa_run_store.BASELINE_LOCK.release()
        lock_was_free.append(acquired)
        recycler(path)

    result = storage_maintenance.cleanup_old_qa_runs(30, dry_run=False, now=NOW, trash=check_lock_mover)
    assert result["moved_count"] == 3
    assert lock_was_free == [True, True, True]


def test_pin_and_promote_rejected_while_cleanup_is_moving_run(roots, aged_runs, tmp_path):
    """Concurrent pin/promote on a run currently being recycled must return 409 RUN_CLEANUP_IN_PROGRESS."""
    from backend.app.services import qa_runner

    recycler = _fake_recycler(tmp_path / "bin", [])
    seen_conflicts: list[str] = []

    def racing_mover(path: Path) -> None:
        run_id = path.name
        for fn in (
            lambda: qa_runner.pin_baseline(run_id, pinned=True, runs_root=roots["runs"]),
            lambda: qa_runner.promote_run_to_baseline(run_id, runs_root=roots["runs"]),
        ):
            with pytest.raises(DomainError) as exc:
                fn()
            assert exc.value.status == 409 and exc.value.code == "RUN_CLEANUP_IN_PROGRESS"
            seen_conflicts.append(exc.value.code)
        recycler(path)

    result = storage_maintenance.cleanup_old_qa_runs(30, dry_run=False, now=NOW, trash=racing_mover)
    assert result["moved_count"] == 3
    assert len(seen_conflicts) == 6
    assert not storage_maintenance.qa_run_store.CLEANUP_IN_PROGRESS
