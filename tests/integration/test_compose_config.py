"""Static reproducibility and Docker Compose configuration checks (AC-P7-02)."""

from __future__ import annotations

import os
from pathlib import Path
import shutil
import subprocess

import pytest
import yaml


REPO_ROOT = Path(__file__).resolve().parents[2]
COMPOSE_FILE = REPO_ROOT / "docker-compose.yml"
BACKEND_DOCKERFILE = REPO_ROOT / "backend" / "Dockerfile"
FRONTEND_DOCKERFILE = REPO_ROOT / "frontend" / "Dockerfile"


def test_compose_structure_ports_healthchecks_and_dependencies() -> None:
    raw_text = COMPOSE_FILE.read_text(encoding="utf-8")
    doc = yaml.safe_load(raw_text)

    assert isinstance(doc, dict)
    services = doc.get("services")
    assert isinstance(services, dict)
    assert {"postgres", "backend", "frontend"} <= set(services.keys())

    # Required volumes and secret guard
    assert "postgres_data" in (doc.get("volumes") or {})
    assert "${POSTGRES_PASSWORD:?" in raw_text

    # Loopback-only host bindings preserved (5433 / 8001 / 3001)
    assert services["postgres"]["ports"] == ["127.0.0.1:5433:5432"]
    assert services["backend"]["ports"] == ["127.0.0.1:8001:8000"]
    assert services["frontend"]["ports"] == ["127.0.0.1:3001:3000"]

    # Backend local storage mount preserved
    assert "./storage/local:/app/storage/local" in services["backend"]["volumes"]

    # Healthchecks defined on all services
    for name in ("postgres", "backend", "frontend"):
        hc = services[name].get("healthcheck")
        assert isinstance(hc, dict) and hc.get("test"), f"missing healthcheck on {name}"

    # Startup dependency chain: frontend -> backend(healthy) -> postgres(healthy)
    assert services["backend"]["depends_on"]["postgres"]["condition"] == "service_healthy"
    assert services["frontend"]["depends_on"]["backend"]["condition"] == "service_healthy"


def test_docker_compose_config_cli_validation() -> None:
    if shutil.which("docker") is None:
        pytest.skip("docker CLI is not installed in this environment")

    env_with_pw = os.environ.copy()
    env_with_pw["POSTGRES_PASSWORD"] = "integration_static_check_password"
    ok = subprocess.run(
        ["docker", "compose", "-f", str(COMPOSE_FILE), "config", "--quiet"],
        cwd=REPO_ROOT,
        env=env_with_pw,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    assert ok.returncode == 0, f"docker compose config failed: {ok.stderr}"

    # Verify required POSTGRES_PASSWORD guard fails when unset (with empty env-file)
    env_without_pw = {k: v for k, v in os.environ.items() if k != "POSTGRES_PASSWORD"}
    missing = subprocess.run(
        [
            "docker",
            "compose",
            "--env-file",
            os.devnull,
            "-f",
            str(COMPOSE_FILE),
            "config",
            "--quiet",
        ],
        cwd=REPO_ROOT,
        env=env_without_pw,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    assert missing.returncode != 0, "compose config should reject unset POSTGRES_PASSWORD"


def test_dockerfiles_reproducibility_contracts() -> None:
    backend_df = BACKEND_DOCKERFILE.read_text(encoding="utf-8")
    assert "alembic upgrade head" in backend_df
    assert "backend.app.main:app" in backend_df
    assert "--require-hashes" in backend_df

    frontend_df = FRONTEND_DOCKERFILE.read_text(encoding="utf-8")
    assert "EXPOSE 3000" in frontend_df
    assert 'CMD ["node", "server.js"]' in frontend_df
