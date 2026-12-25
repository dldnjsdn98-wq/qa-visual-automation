import socket

import psycopg
from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from backend.app.config import get_settings


class Base(DeclarativeBase):
    pass


engine = create_engine(
    get_settings().database_url, pool_pre_ping=True,
    connect_args={"connect_timeout": 5, "client_encoding": "utf8", "options": "-c timezone=UTC"},
    isolation_level="REPEATABLE READ",
)

LOOPBACK_HOSTS = frozenset({"127.0.0.1", "::1", "localhost"})
LOOPBACK_PROBE_TIMEOUT_S = 0.5


@event.listens_for(engine, "do_connect")
def _fail_fast_when_local_db_is_off(dialect, conn_rec, cargs, cparams):
    """Without a local PostgreSQL, Windows keeps retrying the closed port until connect_timeout (5s) on every request.

    A listening loopback port accepts immediately, so a short probe is conclusive. Remote hosts are not probed.
    Returning None lets the dialect open the real connection.
    """
    host = cparams.get("host")
    if host not in LOOPBACK_HOSTS:
        return None
    port = cparams.get("port") or 5432
    try:
        socket.create_connection((host, int(port)), timeout=LOOPBACK_PROBE_TIMEOUT_S).close()
    except OSError as exc:
        raise psycopg.OperationalError(f"PostgreSQL is not listening on {host}:{port}") from exc
    return None


SessionFactory = sessionmaker(engine, expire_on_commit=False)
