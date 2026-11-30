"""Shared pytest options and markers for Phase 7 cross-component integration tests."""

from __future__ import annotations

import os

import pytest


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption(
        "--run-live-db",
        action="store_true",
        default=False,
        help="Run opt-in live PostgreSQL + Alembic + FastAPI E2E integration tests.",
    )


def pytest_configure(config: pytest.Config) -> None:
    config.addinivalue_line(
        "markers",
        "live_db: opt-in integration test requiring reachable PostgreSQL (--run-live-db or QA_RUN_LIVE_DB=1)",
    )


@pytest.fixture
def live_db_enabled(request: pytest.FixtureRequest) -> bool:
    return bool(request.config.getoption("--run-live-db")) or os.environ.get("QA_RUN_LIVE_DB") == "1"
