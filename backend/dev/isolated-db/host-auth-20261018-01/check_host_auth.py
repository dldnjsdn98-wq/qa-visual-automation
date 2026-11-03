"""Runtime only. One fixed host connection and one read-only assertion SELECT.

Never run this file directly during preparation or outside the reviewed parent.
"""
import contextlib
import importlib.util
import io
import json
import logging
import os
from pathlib import Path
import re
import sys
import warnings

ROOT = Path("C:/Dev/qa-visual-automation")
SETTINGS_FILE = ROOT / "backend/app/config.py"
SITE_PACKAGES = ROOT / ".venv/Lib/site-packages"
DB_RUN = "c85d2ff4075a401a99823b6cd657459e"
ENV_KEYS = ("POSTGRES_DB", "POSTGRES_USER", "POSTGRES_PASSWORD", "DATABASE_HOST", "DATABASE_PORT", "STORAGE_ROOT")
OPTIONS = "-c default_transaction_read_only=on -c statement_timeout=5000 -c lock_timeout=1000 -c idle_in_transaction_session_timeout=5000 -c timezone=UTC"
IDENTITY_QUERY = (
    "SELECT 1, current_database(), current_user, inet_server_port(), "
    "current_setting('transaction_read_only') = 'on', "
    "current_setting('statement_timeout') = '5s', current_setting('lock_timeout') = '1s'"
)


class DiscardText(io.TextIOBase):
    def write(self, text):
        return len(text)

    def flush(self):
        return None


def run():
    # Fixed enums/counts/booleans only. No exception/object/URL/row serialization.
    check_run = os.environ.pop("QA_HOST_AUTH_CHECK", "")
    db_run = os.environ.pop("QA_HOST_AUTH_DB_RUN", "")
    values = {key: os.environ.pop(key, None) for key in ENV_KEYS}
    result = {
        "schema_version": 1, "check_run": check_run if re.fullmatch(r"[0-9a-f]{32}", check_run) else "UNVERIFIED", "db_run": DB_RUN,
        "status": "INTERNAL_ERROR", "connect_attempts": 0, "query_attempts": 0,
        "connection_closed": False, "readonly_confirmed": False,
        "identity_confirmed": False, "password_used": False, "close_failed": False,
        "driver": "postgresql+psycopg", "target": "ISOLATED_5434",
    }
    conn = None
    stage = "ENV_TARGET_REJECTED"
    sink = DiscardText()
    logging.disable(logging.CRITICAL)
    warnings.filterwarnings("ignore")
    with contextlib.redirect_stdout(sink), contextlib.redirect_stderr(sink):
        try:
            if not re.fullmatch(r"[0-9a-f]{32}", check_run) or db_run != DB_RUN:
                raise ValueError()
            expected = {
                "POSTGRES_DB": "qa_visual_proto_isolated", "POSTGRES_USER": "qa_visual",
                "DATABASE_HOST": "127.0.0.1", "DATABASE_PORT": "5434",
                "STORAGE_ROOT": str(ROOT / "storage/prototype-isolated-20261014").replace("\\", "/"),
            }
            if any(values[key] != value for key, value in expected.items()):
                raise ValueError()
            password = values["POSTGRES_PASSWORD"]
            if not isinstance(password, str) or not re.fullmatch(r"[A-Za-z0-9_-]{43}", password):
                raise ValueError()
            # The parent also removes these. Refuse any routing/service/password fallback.
            if any(key.upper().startswith("PG") for key in os.environ):
                raise ValueError()
            if os.environ.get("PSYCOPG_IMPL") != "binary":
                raise ValueError()
            stage = "RUNTIME_MISMATCH"
            if sys.version_info[:3] != (3, 12, 10) or not sys.flags.isolated or not sys.flags.no_site or not sys.dont_write_bytecode:
                raise ValueError()
            if Path(__file__).resolve() != ROOT / "backend/dev/isolated-db/host-auth-20261018-01/check_host_auth.py":
                raise ValueError()
            # -S skips .pth/site startup hooks. Add only this explicit installed package directory.
            sys.path.insert(0, str(SITE_PACKAGES))
            stage = "IMPORT_UNAVAILABLE"
            spec = importlib.util.spec_from_file_location("_isolated_backend_settings", SETTINGS_FILE)
            if spec is None or spec.loader is None or Path(spec.origin).resolve() != SETTINGS_FILE:
                raise ValueError()
            module = importlib.util.module_from_spec(spec)
            sys.modules[spec.name] = module
            spec.loader.exec_module(module)
            import psycopg
            if psycopg.pq.__impl__ != "binary":
                raise ValueError()
            stage = "SETTINGS_REJECTED"
            # All six keys are explicit; no get_settings cache, .env, db.py or app engine import.
            settings = module.Settings(
                postgres_db=values["POSTGRES_DB"], postgres_user=values["POSTGRES_USER"],
                postgres_password=password, database_host=values["DATABASE_HOST"],
                database_port=int(values["DATABASE_PORT"]), storage_root=values["STORAGE_ROOT"],
                _env_file=None, _secrets_dir=None,
            )
            url = settings.database_url
            if (url.get_backend_name(), url.get_driver_name(), url.host, url.port, url.database, url.username) != (
                "postgresql", "psycopg", "127.0.0.1", 5434, "qa_visual_proto_isolated", "qa_visual"
            ) or url.password != password:
                raise ValueError()
            stage = "CONNECT_FAILED"
            result["connect_attempts"] = 1
            conn = psycopg.connect(
                host=url.host, hostaddr="127.0.0.1", port=url.port,
                dbname=url.database, user=url.username, password=password,
                connect_timeout=5, client_encoding="utf8", options=OPTIONS,
                sslmode="disable", gssencmode="disable", channel_binding="disable",
                passfile=os.devnull, autocommit=True,
            )
            stage = "IDENTITY_REJECTED"
            if conn.info.hostaddr != "127.0.0.1" or conn.info.port != 5434:
                raise ValueError()
            stage = "PASSWORD_NOT_USED"
            if conn.pgconn.used_password is not True:
                raise ValueError()
            result["password_used"] = True
            stage = "QUERY_FAILED"
            with conn.cursor() as cursor:
                result["query_attempts"] = 1
                cursor.execute(IDENTITY_QUERY)
                row = cursor.fetchone()
            stage = "IDENTITY_REJECTED"
            if row != (1, "qa_visual_proto_isolated", "qa_visual", 5432, True, True, True):
                raise ValueError()
            result["identity_confirmed"] = True
            result["readonly_confirmed"] = True
            result["status"] = "HOST_AUTH_SELECT1_CONFIRMED"
        except BaseException:
            result["status"] = stage
        finally:
            if conn is not None:
                try:
                    conn.close()
                    result["connection_closed"] = conn.closed is True
                except BaseException:
                    result["close_failed"] = True
                if not result["connection_closed"] or result["close_failed"]:
                    result["status"] = "CLOSE_UNCONFIRMED"
            values.clear()
            password = None
            url = None
            settings = None
            conn = None
    # Exactly one bounded protocol document; parent discards all nonconforming/raw output.
    sys.stdout.write(json.dumps(result, separators=(",", ":"), ensure_ascii=True))
    sys.stdout.flush()
    return 0 if result["status"] == "HOST_AUTH_SELECT1_CONFIRMED" else 2


if __name__ == "__main__":
    raise SystemExit(run())
