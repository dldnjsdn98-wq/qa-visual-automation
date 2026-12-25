from contextlib import contextmanager

import pytest
from alembic.util.exc import CommandError
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError
from backend.app.main import app

client = TestClient(app)


def test_liveness():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_readiness_returns_unavailable_without_exposing_db_error(monkeypatch):
    def fail():
        raise OperationalError("secret query", {}, Exception("secret credential"))
    monkeypatch.setattr("backend.app.main.engine.connect", fail)
    response = client.get("/ready")
    assert response.status_code == 503
    assert response.json() == {"detail": "Database unavailable"}


@pytest.mark.parametrize("current_heads,expected_status", [
    (("0005_project_profiles",), 200),
    ((), 503),
    (("0003_phase2_upload_receipts",), 503),
    (("0004_phase3_ocr_verification",), 503),
    (("unexpected-private-revision",), 503),
    (("0005_project_profiles", "unexpected-private-revision"), 503),
])
def test_readiness_requires_current_schema_heads(monkeypatch, current_heads, expected_status):
    statements = []

    class Connection:
        def execute(self, statement):
            statements.append(str(statement))

    connection = Connection()

    @contextmanager
    def connect():
        yield connection

    class Context:
        def get_current_heads(self):
            return current_heads

    def configure(actual_connection):
        assert actual_connection is connection
        return Context()

    monkeypatch.setattr("backend.app.main.engine.connect", connect)
    monkeypatch.setattr("backend.app.main.MigrationContext.configure", configure)
    response = client.get("/ready")
    assert response.status_code == expected_status
    expected_body = {"status": "ready"} if expected_status == 200 else {"detail": "Database unavailable"}
    assert response.json() == expected_body
    assert statements == ["SELECT 1"]
    assert "unexpected-private-revision" not in response.text
    assert "OCR" not in response.text


def test_readiness_fails_closed_when_migration_sources_unavailable(monkeypatch):
    def fail(self):
        raise CommandError("private migration path")

    def no_database_access():
        pytest.fail("Database should not be queried without migration heads")

    monkeypatch.setattr("backend.app.main.ScriptDirectory.get_heads", fail)
    monkeypatch.setattr("backend.app.main.engine.connect", no_database_access)
    response = client.get("/ready")
    assert response.status_code == 503
    assert response.json() == {"detail": "Database unavailable"}
    assert "private" not in response.text


def test_liveness_does_not_query_database_or_claim_ocr_readiness(monkeypatch):
    def no_database_access():
        pytest.fail("Liveness must not query the database")

    monkeypatch.setattr("backend.app.main.engine.connect", no_database_access)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_openapi_contains_operations_and_current_routes():
    paths = client.get("/openapi.json").json()["paths"]
    assert {
        "/health",
        "/ready",
        "/api/v1/projects",
        "/api/v1/projects/{project_id}/screenshots/{screenshot_id}/verification-runs",
        "/api/v1/projects/{project_id}/ocr-profiles",
    } <= set(paths)
