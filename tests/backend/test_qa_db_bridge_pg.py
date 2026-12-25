"""PostgreSQL integration tests for M4-2a QA run -> DB OCR bridge (register-screenshots).

Exercises the real SQLAlchemy session, ``upload_receipts`` fencing/idempotency protocol,
and ``LocalStorage`` against an isolated PostgreSQL 17 database (via ``tests/backend/conftest.py``).
Run with: ``python backend/tools/run_postgres_tests.py tests/backend/test_qa_db_bridge_pg.py``
"""
from __future__ import annotations

import io
import json
from pathlib import Path

import pytest
from PIL import Image

from conftest import created

RUN_ID = f"{0xBEEF01:032x}"


def _png_bytes(color: tuple[int, int, int]) -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", (16, 12), color).save(buf, format="PNG")
    return buf.getvalue()


def _seed_qa_run(root: Path, slug: str, run_id: str) -> Path:
    run_dir = root / "projects" / slug / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "step_01.png").write_bytes(_png_bytes((20, 40, 80)))
    (run_dir / "step_02.png").write_bytes(_png_bytes((80, 40, 20)))
    report = {
        "run_id": run_id,
        "mode": "baseline",
        "scenario_filename": "pg_bridge_demo.yaml",
        "serial": "emulator-5554",
        "platform": "android",
        "created_at": "2026-12-08T00:00:00Z",
        "summary": {"status": "BASELINE_SAVED"},
        "steps": [
            {"step_index": 1, "name": "lobby", "screenshot_artifact": "step_01.png"},
            {"step_index": 2, "name": "shop", "screenshot_artifact": "step_02.png"},
        ],
    }
    (run_dir / "report.json").write_text(json.dumps(report), encoding="utf-8")
    return run_dir


def test_register_screenshots_real_pg_idempotency_and_remapping(client, catalog, tmp_path, monkeypatch):
    runs_root = tmp_path / "qa_runs"
    slug = catalog["project"]["slug"]
    _seed_qa_run(runs_root, slug, RUN_ID)
    monkeypatch.setenv("QA_RUNS_ROOT", str(runs_root))

    situation_b = created(
        client,
        catalog["p"] + "/situations",
        {"category_id": catalog["category"]["id"], "slug": "shop", "name": "Shop"},
    )
    url = f"{catalog['p']}/qa-runs/{RUN_ID}/register-screenshots"
    body = {
        "build_id": catalog["build"]["id"],
        "locale_id": catalog["locale"]["id"],
        "category_id": catalog["category"]["id"],
        "project_slug": slug,
        "trigger_ocr": False,
        "step_mappings": [
            {"step_index": 1, "situation_id": catalog["situation"]["id"]},
            {"step_index": 2, "situation_id": situation_b["id"]},
        ],
    }

    first = client.post(url, json=body)
    assert first.status_code == 200, first.text
    d1 = first.json()
    assert (d1["registered_count"], d1["replayed_count"]) == (2, 0)
    assert all(item["error"] is None and item["screenshot_replayed"] is False for item in d1["items"])

    # Exact replay reuses the existing receipts/screenshots without duplicating rows.
    replay = client.post(url, json=body)
    assert replay.status_code == 200, replay.text
    d2 = replay.json()
    assert (d2["registered_count"], d2["replayed_count"]) == (2, 2)
    assert [i["screenshot_id"] for i in d2["items"]] == [i["screenshot_id"] for i in d1["items"]]

    # Remapping step 1 to situation_b succeeds instead of hitting receipt IDEMPOTENCY_CONFLICT.
    remap = client.post(
        url,
        json={
            **body,
            "step_mappings": [{"step_index": 1, "situation_id": situation_b["id"]}],
        },
    )
    assert remap.status_code == 200, remap.text
    d3 = remap.json()
    assert (d3["registered_count"], d3["replayed_count"]) == (1, 0)
    assert d3["items"][0]["error"] is None
    assert d3["items"][0]["screenshot_id"] != d1["items"][0]["screenshot_id"]

    # Cross-project slug mismatch is rejected before touching storage or receipts.
    wrong_slug = client.post(url, json={**body, "project_slug": "other-project"})
    assert wrong_slug.status_code == 400
    assert wrong_slug.json()["error"]["code"] == "PROJECT_SLUG_MISMATCH"
