"""A local PostgreSQL that is switched off must fail fast instead of blocking every request for connect_timeout."""
import socket
import time

import pytest
from sqlalchemy.exc import OperationalError

from backend.app import db


def _connect(host, port):
    return db._fail_fast_when_local_db_is_off(None, None, [], {"host": host, "port": port})


def _closed_port() -> int:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


def test_closed_loopback_port_raises_sqlalchemy_operational_error_quickly():
    from sqlalchemy import create_engine, event

    engine = create_engine(f"postgresql+psycopg://u:p@127.0.0.1:{_closed_port()}/x", connect_args={"connect_timeout": 5})
    event.listen(engine, "do_connect", db._fail_fast_when_local_db_is_off)
    started = time.monotonic()
    with pytest.raises(OperationalError):
        engine.connect()
    assert time.monotonic() - started < 2


def test_listening_loopback_port_defers_to_the_real_connect():
    with socket.socket() as server:
        server.bind(("127.0.0.1", 0))
        server.listen()
        assert _connect("127.0.0.1", server.getsockname()[1]) is None


def test_remote_hosts_are_not_probed(monkeypatch):
    monkeypatch.setattr(db.socket, "create_connection", lambda *a, **k: pytest.fail("remote host must not be probed"))
    assert _connect("db.example.internal", 5432) is None
