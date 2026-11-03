"""Pure counterexamples for BACKEND-OCR-001's new readiness composition.

Authoring only: no validation has been run for this submission. The parent owns
the fixed validate-pure wrapper, --noconftest, plugin/cache controls and ledger.
Requested implementation model: gpt-6.1-sol/xhigh; actual: unverified.

Only the owned ready.py is loaded, by file spec, without importing backend or
conftest. All connection/HTTP evidence below is fabricated in memory. Passing
these tests would establish neither REAL readiness nor native qualification.
There are no pytest fixtures, temporary files, credentials or runtime entry calls.
"""

# Preload the owned module's stdlib dependencies before patching socket classes:
# a first ssl/asyncio import must not inherit the deliberately blocked constructor.
import asyncio
import builtins
from contextlib import ExitStack, contextmanager, redirect_stderr, redirect_stdout
import importlib
import importlib.machinery
import importlib.util
import io
import json
import logging
import os
from pathlib import Path
import re
import shutil
import socket
import subprocess
import sys
import threading
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import warnings


_SOURCE = (
    Path(__file__).parents[2]
    / "backend/dev/isolated-db/api-ready-20261023-01/ready.py"
)
_CYCLE = "0123456789abcdef0123456789abcdef"
_OTHER_CYCLE = "fedcba9876543210fedcba9876543210"
_HEAD = "0004_phase3_ocr_verification"
_REQUEST_ID = b"12345678-1234-4123-8123-123456789abc"
_IDENTITY_QUERY = (
    "SELECT current_database(), current_user, inet_server_port(), "
    "current_setting('transaction_read_only') = 'on', "
    "current_setting('default_transaction_read_only') = 'on', "
    "current_setting('statement_timeout') = '2s', current_setting('lock_timeout') = '1s', "
    "(SELECT array_agg(version_num ORDER BY version_num) FROM public.alembic_version)"
)
_GOOD_ROW = (
    "qa_visual_proto_isolated", "qa_visual", 5432, True, True, True, True, [_HEAD]
)
_DB_PROOFS = (
    "identity_confirmed", "readonly_confirmed", "password_used", "head_confirmed"
)
_RESPONSE_FLAGS = ("response_received", "status_ok", "body_ok", "request_id_ok")
_LIFECYCLE_FLAGS = (
    "client_closed", "lifespan_stopped", "server_returned", "transports_closed",
    "listener_closed", "loop_idle", "connection_checked_in", "connection_closed",
    "engine_disposed",
)
_SUCCESS_FLAGS = (
    "config_confirmed", "engine_target_confirmed", "repository_head_confirmed",
    "socket_bound", "lifespan_started", "startup_confirmed",
    *_DB_PROOFS, *_RESPONSE_FLAGS, *_LIFECYCLE_FLAGS,
    "storage_absent_before", "storage_absent_after",
)
_FAILURE_FLAGS = (
    "startup_timed_out", "request_timed_out", "shutdown_timed_out",
    "forced_cancel", "cleanup_failed", "failure",
)
_COUNTS = {
    "request_attempts": 1, "accepted_ready_calls": 1, "http_scopes_seen": 1,
    "rejected_scopes": 0, "connect_attempts": 1, "physical_connections": 1,
    "identity_queries": 1, "sa_statements": 2,
}
_SAFE = {
    "accepted": False, "health_observation": "UNKNOWN", "lifecycle_complete": False
}
_MISSING = object()


class _SourceOnlyLoader(importlib.machinery.SourceFileLoader):
    """Read the approved source directly; never consult or create a pyc."""

    def get_code(self, fullname):
        return self.source_to_code(self.get_data(self.path), self.path)


@contextmanager
def _pure_ready():
    """Keep tripwires installed during both module load and each test body.

    Record denied attempts as well as raising, so catching an exception inside
    the module cannot conceal an attempted real effect. Read-only source/stdlib
    loading is allowed; filesystem mutation, network and processes are denied.
    """
    effects = []
    original_import = builtins.__import__
    original_import_module = importlib.import_module
    original_open = builtins.open
    original_io_open = io.open
    forbidden_roots = {
        "backend", "app", "conftest", "sqlalchemy", "psycopg", "psycopg2",
        "asyncpg", "uvicorn", "paddle", "paddleocr", "cv2", "alembic",
    }
    stdlib_roots = set(sys.stdlib_module_names) | set(sys.builtin_module_names)

    def deny(label):
        def blocked(*args, **kwargs):
            effects.append(label)
            raise AssertionError("Forbidden real effect: " + label)
        return blocked

    def check_import(name):
        root = name.lstrip(".").split(".", 1)[0]
        if root in forbidden_roots or root not in stdlib_roots:
            deny("import:" + root)()

    def guarded_import(name, globals=None, locals=None, fromlist=(), level=0):
        check_import(name)
        return original_import(name, globals, locals, fromlist, level)

    def guarded_import_module(name, package=None):
        check_import(name)
        return original_import_module(name, package)

    def read_only_opener(original):
        def opened(file, mode="r", *args, **kwargs):
            if not isinstance(mode, str) or any(c in mode for c in "wax+"):
                return deny("file:write-open")()
            return original(file, mode, *args, **kwargs)
        return opened

    with ExitStack() as stack:
        stack.enter_context(patch.object(sys, "dont_write_bytecode", True))
        stack.enter_context(patch.object(builtins, "__import__", guarded_import))
        stack.enter_context(patch.object(importlib, "import_module", guarded_import_module))
        stack.enter_context(patch.object(builtins, "open", read_only_opener(original_open)))
        stack.enter_context(patch.object(io, "open", read_only_opener(original_io_open)))

        def block_members(owner, names, prefix):
            for name in names:
                if hasattr(owner, name):
                    stack.enter_context(patch.object(owner, name, deny(prefix + name)))

        # Patch the class as well as constructors/aliases to catch native connects.
        block_members(socket.socket, (
            "connect", "connect_ex", "bind", "listen", "accept", "send",
            "sendall", "sendto", "recv", "recv_into", "recvfrom",
        ), "socket.")
        block_members(socket, (
            "socket", "SocketType", "socketpair", "fromfd", "fromshare",
            "create_connection", "create_server", "getaddrinfo", "gethostbyname",
            "gethostbyname_ex", "gethostbyaddr", "getnameinfo",
        ), "socket.")
        block_members(subprocess, (
            "Popen", "run", "call", "check_call", "check_output",
            "getoutput", "getstatusoutput",
        ), "subprocess.")
        block_members(threading.Thread, ("start",), "thread.")
        block_members(os, (
            "open", "write", "writev", "pwrite", "truncate", "ftruncate",
            "remove", "unlink", "rmdir", "removedirs", "mkdir", "makedirs",
            "rename", "renames", "replace", "link", "symlink", "chmod", "chown",
            "fchmod", "fchown", "lchmod", "lchown", "utime", "chdir",
            "system", "popen", "startfile", "fork", "forkpty",
            "posix_spawn", "posix_spawnp",
        ), "os.")
        block_members(os, tuple(
            name for name in dir(os)
            if name.startswith(("spawn", "exec")) and callable(getattr(os, name))
        ), "os.")
        block_members(Path, (
            "open", "write_text", "write_bytes", "touch", "mkdir", "unlink",
            "rmdir", "rename", "replace", "symlink_to", "hardlink_to", "chmod",
        ), "path.")
        block_members(shutil, (
            "copy", "copy2", "copyfile", "copytree", "move", "rmtree",
        ), "shutil.")

        try:
            name = "_prototype_ready_slice_owned_source"
            loader = _SourceOnlyLoader(name, str(_SOURCE))
            spec = importlib.util.spec_from_file_location(name, str(_SOURCE), loader=loader)
            if spec is None or spec.loader is None:
                raise AssertionError("Owned ready.py has no file spec")
            ready = importlib.util.module_from_spec(spec)
            stdout, stderr = io.StringIO(), io.StringIO()
            with redirect_stdout(stdout), redirect_stderr(stderr):
                spec.loader.exec_module(ready)
            if stdout.getvalue() or stderr.getvalue():
                raise AssertionError("Owned ready.py import must be silent")
            yield ready
        finally:
            if effects:
                raise AssertionError("Forbidden real effects attempted: " + ", ".join(effects))


def _candidate(ready, mode="REAL"):
    """Protocol data fixture only; these flags are not observed runtime proof."""
    record = ready.new_record(_CYCLE, mode)
    record.update({key: True for key in _SUCCESS_FLAGS})
    record.update(_COUNTS)
    record["stage"] = "COMPLETE"
    return record


def _values():
    # Deliberately invented text; never read environment, credentials or storage.
    return {
        "POSTGRES_DB": "qa_visual_proto_isolated",
        "POSTGRES_USER": "qa_visual",
        "POSTGRES_PASSWORD": "A" * 43,
        "DATABASE_HOST": "127.0.0.1",
        "DATABASE_PORT": "5434",
        "STORAGE_ROOT": "C:/Dev/qa-visual-automation/storage/prototype-api-ready-20261023-01",
    }


def _response(body=b'{"status":"ready"}', status=b"HTTP/1.1 200 OK",
              request_id=_REQUEST_ID, content_type=b"application/json",
              content_length=None, extra=()):
    """Parser input excludes the already-consumed CRLF/CRLF delimiter."""
    if content_length is None:
        content_length = str(len(body)).encode("ascii")
    fields = [
        status, b"Content-Length: " + content_length,
        b"Content-Type: " + content_type,
    ]
    if request_id is not None:
        fields.append(b"X-Request-ID: " + request_id)
    return b"\r\n".join([*fields, *extra]), body


def _observe(ready, record, **response):
    """Apply only the real pure parser's result to fabricated protocol data."""
    flags = ready.parse_response(*_response(**response))
    record["response_received"] = True
    record["status_ok"], record["body_ok"], record["request_id_ok"] = flags
    return flags


class _FakeCursor:
    def __init__(self, connection):
        self.connection = connection

    def __enter__(self):
        self.connection.entered.append(self.connection)
        return self

    def execute(self, query):
        self.connection.queries.append((self.connection, query))
        if self.connection.execute_error is not None:
            raise self.connection.execute_error

    def fetchone(self):
        self.connection.fetched.append(self.connection)
        return self.connection.row

    def __exit__(self, exc_type, exc_value, traceback):
        self.connection.exited.append((self.connection, exc_type))
        return False


class _FakeConnection:
    def __init__(self, *, row=_MISSING, hostaddr="127.0.0.1", port=5434,
                 used_password=True, execute_error=None):
        self.info = SimpleNamespace(hostaddr=hostaddr, port=port)
        self.pgconn = SimpleNamespace()
        if used_password is not _MISSING:
            self.pgconn.used_password = used_password
        self.row = (*_GOOD_ROW[:-1], [_HEAD]) if row is _MISSING else row
        self.closed = False
        self.execute_error = execute_error
        self.cursor_calls = []
        self.queries = []
        self.entered = []
        self.fetched = []
        self.exited = []
        self.close_calls = 0

    def cursor(self):
        self.cursor_calls.append(self)
        return _FakeCursor(self)

    def close(self):
        self.close_calls += 1
        self.closed = True


class _PureReadyCase(unittest.TestCase):
    def setUp(self):
        scope = _pure_ready()
        self.ready = scope.__enter__()
        self.addCleanup(scope.__exit__, None, None, None)

    def assert_rejected(self, record, *, health=None, lifecycle=None):
        result = self.ready.decision(record, _CYCLE)
        self.assertIs(result["accepted"], False)
        if health is not None:
            self.assertEqual(result["health_observation"], health)
        if lifecycle is not None:
            self.assertIs(result["lifecycle_complete"], lifecycle)
        return result


class TestReadyComposition(_PureReadyCase):
    def test_one_owned_connection_and_one_parsed_response_compose(self):
        ready = self.ready
        record = _candidate(ready)
        for key in (*_DB_PROOFS, *_RESPONSE_FLAGS, *_LIFECYCLE_FLAGS):
            record[key] = False
        for key in _COUNTS:
            record[key] = 0
        self.assertTrue(ready.validate_values(_values()))
        db = ready.ConnectionGate(record)
        request = ready.RequestGate(_CYCLE, record, db)
        conn = _FakeConnection()
        connector_calls = []

        def connector():
            connector_calls.append(conn)
            self.assertTrue(db.active)
            self.assertTrue(db.open_busy)
            self.assertFalse(db.can_dispose())
            return conn

        record["request_attempts"] = 1
        self.assertTrue(request.admit("GET", "/ready", b"", [_CYCLE.encode("ascii")]))
        raw = db.open(connector)
        db.managed = True
        self.assertIs(raw, conn)
        self.assertIs(db.raw, conn)
        ready.verify_connection(raw, record)
        self.assertEqual(connector_calls, [conn])
        self.assertEqual(conn.queries, [(conn, _IDENTITY_QUERY)])
        for observed in (conn.cursor_calls, conn.entered, conn.fetched):
            self.assertEqual(len(observed), 1)
            self.assertIs(observed[0], raw)
        self.assertEqual(conn.exited, [(conn, None)])
        self.assertEqual(record["identity_queries"], 1)
        self.assertTrue(all(record[key] for key in _DB_PROOFS))
        self.assertEqual(_observe(ready, record), (True, True, True))
        record["sa_statements"] = 2  # Protocol fixture, not SQLAlchemy execution.
        request.finished()
        self.assertFalse(db.can_dispose())  # Managed, still open, not checked in.
        conn.close()
        self.assertTrue(db.can_dispose())
        record.update({key: True for key in _LIFECYCLE_FLAGS})
        self.assertEqual(ready.decision(record, _CYCLE), {
            "accepted": True, "health_observation": "PASS", "lifecycle_complete": True,
        })
        self.assertEqual(conn.close_calls, 1)

    def test_rejected_identity_then_late_200_cannot_be_accepted(self):
        record = _candidate(self.ready)
        for key in _DB_PROOFS:
            record[key] = False
        record["identity_queries"] = 0
        db = self.ready.ConnectionGate(record)
        record["connect_attempts"] = record["physical_connections"] = 0
        record["accepted_ready_calls"] = record["http_scopes_seen"] = 0
        request = self.ready.RequestGate(_CYCLE, record, db)
        self.assertTrue(request.admit("GET", "/ready", b"", [_CYCLE.encode("ascii")]))
        wrong_row = (*_GOOD_ROW[:-1], ["stale_head"])
        conn = _FakeConnection(row=wrong_row)
        self.assertIs(db.open(lambda: conn), conn)
        with self.assertRaisesRegex(RuntimeError, "IDENTITY_OR_HEAD_REJECTED"):
            self.ready.verify_connection(conn, record)
        self.assertTrue(record["password_used"])
        self.assertFalse(record["head_confirmed"])
        request.finished()
        _observe(self.ready, record)
        self.assert_rejected(record, health="PASS", lifecycle=True)


class TestRecordAndDecision(_PureReadyCase):
    def test_new_record_is_independent_and_has_no_preexisting_proof(self):
        first = self.ready.new_record(_CYCLE)
        second = self.ready.new_record(_CYCLE)
        self.assertIsNot(first, second)
        self.assertEqual(first["cycle"], _CYCLE)
        self.assertEqual(first["mode"], "REAL")
        self.assertEqual(first["stage"], "ENV")
        self.assertEqual(set(first), {
            "protocol_version", "cycle", "db_run", "mode", "stage", "target",
            "endpoint", "expected_head", *_SUCCESS_FLAGS, *_FAILURE_FLAGS, *_COUNTS,
        })
        for key in (*_SUCCESS_FLAGS, *_FAILURE_FLAGS):
            self.assertIs(first[key], False)
        for key in _COUNTS:
            self.assertIs(type(first[key]), int)
            self.assertEqual(first[key], 0)
        first["failure"] = True
        self.assertIs(second["failure"], False)
        self.assert_rejected(second, health="NOT_ATTEMPTED", lifecycle=False)

    def test_record_nonce_and_mode_are_not_normalized(self):
        for cycle in ("", "a" * 31, "a" * 33, "A" * 32, "g" * 32, _CYCLE + "\n"):
            with self.subTest(cycle=cycle), self.assertRaises(ValueError):
                self.ready.new_record(cycle)
        for cycle in (None, 1, b"a" * 32):
            with self.subTest(cycle_type=type(cycle)), self.assertRaises((TypeError, ValueError)):
                self.ready.new_record(cycle)
        for mode in ("real", "synthetic", "", "REAL ", None, True):
            with self.subTest(mode=mode), self.assertRaises(ValueError):
                self.ready.new_record(_CYCLE, mode)

    def test_exact_configuration_only_and_no_environment_access(self):
        self.assertIs(self.ready.validate_values(_values()), True)
        wrong = {
            "POSTGRES_DB": ("postgres", "", None),
            "POSTGRES_USER": ("postgres", "", None),
            "DATABASE_HOST": ("localhost", "0.0.0.0", "::1"),
            "DATABASE_PORT": ("5433", "5432", 5434),
            "STORAGE_ROOT": ("storage/local", _values()["STORAGE_ROOT"] + "/child", None),
            "POSTGRES_PASSWORD": ("A" * 42, "A" * 44, "!" * 43, "A" * 42 + "\n", None, 43),
        }
        for key, invalids in wrong.items():
            for value in invalids:
                candidate = _values()
                candidate[key] = value
                with self.subTest(key=key, value=value):
                    self.assertIs(self.ready.validate_values(candidate), False)
        for key in _values():
            candidate = _values()
            del candidate[key]
            with self.subTest(missing=key):
                self.assertIs(self.ready.validate_values(candidate), False)
        for key in ("DATABASE_URL", "POSTGRES_PORT", "old_nonce"):
            candidate = _values()
            candidate[key] = "unused"
            with self.subTest(extra=key):
                self.assertIs(self.ready.validate_values(candidate), False)
        class DictSubclass(dict):
            pass
        for value in (None, [], tuple(_values().items()), DictSubclass(_values())):
            with self.subTest(container=type(value)):
                self.assertIs(self.ready.validate_values(value), False)

    def test_late_200_does_not_supply_missing_configuration_or_db_proof(self):
        for key in (
            "config_confirmed", "engine_target_confirmed", "repository_head_confirmed",
            *_DB_PROOFS, "storage_absent_before", "storage_absent_after",
        ):
            record = _candidate(self.ready)
            record[key] = False
            with self.subTest(missing=key):
                _observe(self.ready, record)
                self.assert_rejected(record, health="PASS", lifecycle=True)

    def test_late_200_does_not_supply_close_dispose_or_drain(self):
        for key in _LIFECYCLE_FLAGS:
            record = _candidate(self.ready)
            record[key] = False
            with self.subTest(missing=key):
                _observe(self.ready, record)
                self.assert_rejected(record, health="PASS", lifecycle=False)

    def test_late_200_does_not_erase_failure_or_timeout(self):
        for key in _FAILURE_FLAGS:
            record = _candidate(self.ready)
            record[key] = True
            with self.subTest(failure=key):
                _observe(self.ready, record)
                self.assert_rejected(record, health="PASS")

    def test_every_required_positive_flag_is_necessary(self):
        for key in _SUCCESS_FLAGS:
            record = _candidate(self.ready)
            record[key] = False
            with self.subTest(missing=key):
                self.assert_rejected(record)

    def test_synthetic_proof_is_never_real_acceptance(self):
        synthetic = _candidate(self.ready, mode="SYNTHETIC")
        _observe(self.ready, synthetic)
        self.assertEqual(self.ready.decision(synthetic, _CYCLE), _SAFE)
        self.assertEqual(self.ready.decision(synthetic, _CYCLE, "REAL"), _SAFE)
        self.assertEqual(
            self.ready.decision(_candidate(self.ready), _CYCLE, "SYNTHETIC"), _SAFE
        )

    def test_stale_binding_or_metadata_is_rejected(self):
        wrong = {
            "protocol_version": (True, 1.0, "1", 0, 2),
            "cycle": (_OTHER_CYCLE, _CYCLE.upper(), _CYCLE.encode("ascii")),
            "mode": ("SYNTHETIC", "real"),
            "db_run": ("old_db_run",),
            "target": ("ISOLATED_5433",),
            "endpoint": ("LOOPBACK_READY_8002",),
            "expected_head": ("stale_head",),
            "stage": ("complete", "", "ACCEPTED"),
        }
        for key, invalids in wrong.items():
            for value in invalids:
                record = _candidate(self.ready)
                record[key] = value
                with self.subTest(key=key, value=value):
                    self.assertEqual(self.ready.decision(record, _CYCLE), _SAFE)
        self.assertEqual(
            self.ready.decision(_candidate(self.ready), _OTHER_CYCLE), _SAFE
        )

    def test_extra_missing_or_old_schema_keys_are_rejected(self):
        baseline = _candidate(self.ready)
        for key in baseline:
            record = dict(baseline)
            del record[key]
            with self.subTest(missing=key):
                self.assertEqual(self.ready.decision(record, _CYCLE), _SAFE)
        for key in ("nonce", "run_id", "health_ok", "accepted", "old_receipt"):
            record = dict(baseline)
            record[key] = True
            with self.subTest(extra=key):
                self.assertEqual(self.ready.decision(record, _CYCLE), _SAFE)
        class DictSubclass(dict):
            pass
        for record in (None, [], tuple(baseline.items()), DictSubclass(baseline)):
            with self.subTest(container=type(record)):
                self.assertEqual(self.ready.decision(record, _CYCLE), _SAFE)

    def test_bool_fields_reject_integer_and_truthiness_substitutes(self):
        for key in (*_SUCCESS_FLAGS, *_FAILURE_FLAGS):
            for value in (0, 1, None, "true", [], {}):
                record = _candidate(self.ready)
                record[key] = value
                with self.subTest(key=key, substitute=repr(value)):
                    self.assertEqual(self.ready.decision(record, _CYCLE), _SAFE)

    def test_integer_fields_reject_bools_floats_strings_and_out_of_bounds(self):
        for key in _COUNTS:
            for value in (False, True, 1.0, "1", None, -1, 65):
                record = _candidate(self.ready)
                record[key] = value
                with self.subTest(key=key, substitute=repr(value)):
                    self.assertEqual(self.ready.decision(record, _CYCLE), _SAFE)

    def test_wrong_attempt_counts_are_fatal_even_with_good_response(self):
        for key, correct in _COUNTS.items():
            if key == "sa_statements":
                continue
            for value in (0, 1, 2, 64):
                if value == correct:
                    continue
                record = _candidate(self.ready)
                record[key] = value
                with self.subTest(key=key, value=value):
                    self.assert_rejected(record, health="PASS")

    def test_sql_statement_budget_has_both_lower_and_upper_bounds(self):
        for value in (0, 1, 2, 32, 33, 64):
            record = _candidate(self.ready)
            record["sa_statements"] = value
            with self.subTest(count=value):
                self.assertIs(self.ready.decision(record, _CYCLE)["accepted"], value in (2, 32))

    def test_complete_stage_is_required_even_after_response_and_cleanup(self):
        for stage in ("ENV", "RUNTIME", "BIND", "SETTINGS", "IMPORT", "STARTUP", "REQUEST", "SHUTDOWN"):
            record = _candidate(self.ready)
            record["stage"] = stage
            with self.subTest(stage=stage):
                self.assert_rejected(record, health="PASS", lifecycle=True)

    def test_request_timeout_without_response_is_unknown_not_pass(self):
        record = _candidate(self.ready)
        for key in _RESPONSE_FLAGS:
            record[key] = False
        record["request_timed_out"] = True
        self.assert_rejected(record, health="UNKNOWN", lifecycle=True)
        record["request_timed_out"] = False
        self.assert_rejected(record, health="NOT_ATTEMPTED", lifecycle=True)


class TestRequestAndConnectionGates(_PureReadyCase):
    def test_nonce_method_path_query_and_duplicate_headers_are_rejected(self):
        nonce = _CYCLE.encode("ascii")
        cases = (
            ("POST", "/ready", b"", [nonce]),
            ("HEAD", "/ready", b"", [nonce]),
            ("get", "/ready", b"", [nonce]),
            ("GET", "/health", b"", [nonce]),
            ("GET", "/ready/", b"", [nonce]),
            ("GET", "/ready?x=1", b"", [nonce]),
            ("GET", "/ready", b"x=1", [nonce]),
            ("GET", "/ready", b"", []),
            ("GET", "/ready", b"", [_OTHER_CYCLE.encode("ascii")]),
            ("GET", "/ready", b"", [nonce.upper()]),
            ("GET", "/ready", b"", [nonce + b"\n"]),
            ("GET", "/ready", b"", [_CYCLE]),
            ("GET", "/ready", b"", [nonce, nonce]),
            ("GET", "/ready", b"", [nonce, _OTHER_CYCLE.encode("ascii")]),
        )
        for arguments in cases:
            record = self.ready.new_record(_CYCLE)
            db = self.ready.ConnectionGate(record)
            gate = self.ready.RequestGate(_CYCLE, record, db)
            with self.subTest(arguments=arguments):
                self.assertIs(gate.admit(*arguments), False)
                self.assertFalse(db.active)
                self.assertEqual(record["accepted_ready_calls"], 0)
                self.assertEqual(record["http_scopes_seen"], 1)
                self.assertEqual(record["rejected_scopes"], 1)
                self.assertEqual(record["connect_attempts"], 0)
                self.assertTrue(record["failure"])

    def test_second_request_after_finished_is_denied_and_counts_saturate(self):
        record = self.ready.new_record(_CYCLE)
        db = self.ready.ConnectionGate(record)
        gate = self.ready.RequestGate(_CYCLE, record, db)
        args = ("GET", "/ready", b"", [_CYCLE.encode("ascii")])
        self.assertTrue(gate.admit(*args))
        self.assertTrue(db.active)
        gate.finished()
        self.assertFalse(db.active)
        for _ in range(3):
            self.assertFalse(gate.admit(*args))
            self.assertFalse(db.active)
        self.assertEqual(record["accepted_ready_calls"], 1)
        self.assertEqual(record["http_scopes_seen"], 2)
        self.assertEqual(record["rejected_scopes"], 2)
        self.assertTrue(record["failure"])

    def test_second_request_while_first_is_active_does_not_create_another_admission(self):
        record = self.ready.new_record(_CYCLE)
        db = self.ready.ConnectionGate(record)
        gate = self.ready.RequestGate(_CYCLE, record, db)
        args = ("GET", "/ready", b"", [_CYCLE.encode("ascii")])
        self.assertTrue(gate.admit(*args))
        self.assertFalse(gate.admit(*args))
        self.assertTrue(db.active)  # First request still owns the active interval.
        self.assertEqual(record["accepted_ready_calls"], 1)
        gate.finished()
        self.assertFalse(db.active)

    def test_open_before_request_is_denied_before_connector_and_cannot_reset_budget(self):
        record = self.ready.new_record(_CYCLE)
        gate = self.ready.ConnectionGate(record)
        calls = []

        def connector():
            calls.append("connector")
            return _FakeConnection()

        with self.assertRaisesRegex(RuntimeError, "CONNECTION_CONTRACT"):
            gate.open(connector)
        self.assertEqual(calls, [])
        self.assertEqual(record["physical_connections"], 0)
        self.assertIsNone(gate.raw)
        self.assertFalse(gate.open_busy)
        gate.active = True
        with self.assertRaisesRegex(RuntimeError, "CONNECTION_CONTRACT"):
            gate.open(connector)
        self.assertEqual(calls, [])
        self.assertEqual(record["connect_attempts"], 2)
        self.assertTrue(record["failure"])

    def test_second_physical_open_is_denied_before_either_connector_can_reopen(self):
        record = self.ready.new_record(_CYCLE)
        gate = self.ready.ConnectionGate(record)
        gate.active = True
        conn = _FakeConnection()
        calls = []

        def connector():
            calls.append(conn)
            return conn

        self.assertIs(gate.open(connector), conn)
        with self.assertRaisesRegex(RuntimeError, "CONNECTION_CONTRACT"):
            gate.open(connector)
        self.assertEqual(calls, [conn])
        self.assertIs(gate.raw, conn)
        self.assertEqual(record["physical_connections"], 1)
        self.assertEqual(record["connect_attempts"], 2)
        self.assertTrue(record["failure"])

    def test_failed_connector_releases_busy_state_but_not_the_single_open_budget(self):
        record = self.ready.new_record(_CYCLE)
        gate = self.ready.ConnectionGate(record)
        gate.active = True
        calls = []

        def connector():
            calls.append("failed")
            self.assertTrue(gate.open_busy)
            raise RuntimeError("FAKE_CONNECT_FAILED")

        with self.assertRaisesRegex(RuntimeError, "FAKE_CONNECT_FAILED"):
            gate.open(connector)
        self.assertFalse(gate.open_busy)
        self.assertIsNone(gate.raw)
        self.assertEqual(record["physical_connections"], 0)
        with self.assertRaisesRegex(RuntimeError, "CONNECTION_CONTRACT"):
            gate.open(connector)
        self.assertEqual(calls, ["failed"])

    def test_synchronous_open_cannot_be_disposed_after_active_flag_drops(self):
        record = self.ready.new_record(_CYCLE)
        gate = self.ready.ConnectionGate(record)
        gate.active = True
        conn = _FakeConnection()

        def connector():
            gate.active = False  # Simulate cancellation while sync open owns work.
            self.assertTrue(gate.open_busy)
            self.assertFalse(gate.can_dispose())
            self.assertIsNone(gate.raw)
            return conn

        self.assertIs(gate.open(connector), conn)
        gate.managed = True
        self.assertFalse(gate.open_busy)
        self.assertFalse(gate.can_dispose())
        record["connection_checked_in"] = True
        self.assertTrue(gate.can_dispose())

    def test_active_cursor_blocks_disposal_even_after_close_checkin_and_finished(self):
        record = self.ready.new_record(_CYCLE)
        gate = self.ready.ConnectionGate(record)
        request = self.ready.RequestGate(_CYCLE, record, gate)
        self.assertTrue(request.admit("GET", "/ready", b"", [_CYCLE.encode("ascii")]))
        gate.raw = _FakeConnection()
        gate.managed = True
        gate.raw.close()
        record["connection_checked_in"] = True
        self.assertFalse(gate.can_dispose())  # Request itself is still active.
        gate.cursor_busy = True  # Owned synchronous cursor has not returned.
        request.finished()
        self.assertFalse(gate.can_dispose())
        gate.cursor_busy = False
        self.assertTrue(gate.can_dispose())


class TestConnectionProof(_PureReadyCase):
    def test_wrong_address_port_or_password_proof_never_reaches_identity_query(self):
        cases = (
            {"hostaddr": "localhost"}, {"hostaddr": "127.0.0.2"},
            {"port": 5433}, {"port": 5432}, {"port": "5434"},
            {"used_password": False}, {"used_password": None},
            {"used_password": 1}, {"used_password": "true"},
        )
        for overrides in cases:
            record = self.ready.new_record(_CYCLE)
            conn = _FakeConnection(**overrides)
            with self.subTest(overrides=overrides):
                with self.assertRaisesRegex(RuntimeError, "AUTH_OBSERVATION_REJECTED"):
                    self.ready.verify_connection(conn, record)
                self.assertEqual(conn.cursor_calls, [])
                self.assertEqual(conn.queries, [])
                self.assertEqual(record["identity_queries"], 0)
                self.assertTrue(all(record[key] is False for key in _DB_PROOFS))

    def test_missing_password_observation_cannot_be_replaced_by_late_200(self):
        record = _candidate(self.ready)
        for key in _DB_PROOFS:
            record[key] = False
        record["identity_queries"] = 0
        conn = _FakeConnection(used_password=_MISSING)
        # Current API raises AttributeError for absent pgconn observation.
        # Either rejection exception is safe; no accepted evidence may result.
        with self.assertRaises((AttributeError, RuntimeError)):
            self.ready.verify_connection(conn, record)
        self.assertEqual(conn.queries, [])
        self.assertFalse(record["password_used"])
        _observe(self.ready, record)
        self.assert_rejected(record, health="PASS")

    def test_wrong_database_user_server_port_readonly_timeouts_or_head_are_rejected(self):
        replacements = (
            (0, "postgres"), (1, "postgres"), (2, 5434),
            (3, False), (4, False), (5, False), (6, False),
            (7, []), (7, ["old_head"]), (7, [_HEAD, "extra_head"]),
            (7, (_HEAD,)), (7, None),
        )
        for index, value in replacements:
            row = list(_GOOD_ROW)
            row[index] = value
            record = self.ready.new_record(_CYCLE)
            conn = _FakeConnection(row=tuple(row))
            with self.subTest(column=index, value=value):
                with self.assertRaisesRegex(RuntimeError, "IDENTITY_OR_HEAD_REJECTED"):
                    self.ready.verify_connection(conn, record)
                self.assertTrue(record["password_used"])
                for key in ("identity_confirmed", "readonly_confirmed", "head_confirmed"):
                    self.assertFalse(record[key])
                self.assertEqual(record["identity_queries"], 1)
                self.assertEqual(conn.queries, [(conn, _IDENTITY_QUERY)])
                self.assertEqual(conn.exited, [(conn, None)])

    def test_identity_proof_requires_exact_bool_and_integer_types(self):
        # Deliberate counterexamples: tuple equality alone treats 1 as True
        # and 5432.0 as 5432. The parent owns fixing any resulting failure.
        for index, value in ((2, 5432.0), (3, 1), (4, 1), (5, 1), (6, 1)):
            row = list(_GOOD_ROW)
            row[index] = value
            record = self.ready.new_record(_CYCLE)
            conn = _FakeConnection(row=tuple(row))
            with self.subTest(column=index, substitute=value):
                with self.assertRaisesRegex(RuntimeError, "IDENTITY_OR_HEAD_REJECTED"):
                    self.ready.verify_connection(conn, record)
                self.assertFalse(record["identity_confirmed"])
                self.assertFalse(record["readonly_confirmed"])
                self.assertFalse(record["head_confirmed"])

    def test_missing_or_malformed_identity_row_cannot_establish_proof(self):
        for row in (None, (), _GOOD_ROW[:-1], (*_GOOD_ROW, "extra"), list(_GOOD_ROW)):
            record = self.ready.new_record(_CYCLE)
            conn = _FakeConnection(row=row)
            with self.subTest(row=row):
                with self.assertRaisesRegex(RuntimeError, "IDENTITY_OR_HEAD_REJECTED"):
                    self.ready.verify_connection(conn, record)
                self.assertEqual(record["identity_queries"], 1)
                self.assertFalse(record["identity_confirmed"])
                self.assertFalse(record["readonly_confirmed"])
                self.assertFalse(record["head_confirmed"])

    def test_cursor_failure_exits_same_cursor_without_creating_identity_proof(self):
        record = self.ready.new_record(_CYCLE)
        conn = _FakeConnection(execute_error=RuntimeError("FAKE_QUERY_FAILED"))
        with self.assertRaisesRegex(RuntimeError, "FAKE_QUERY_FAILED"):
            self.ready.verify_connection(conn, record)
        self.assertEqual(conn.cursor_calls, [conn])
        self.assertEqual(conn.queries, [(conn, _IDENTITY_QUERY)])
        self.assertEqual(conn.exited, [(conn, RuntimeError)])
        self.assertEqual(conn.fetched, [])
        self.assertTrue(record["password_used"])
        self.assertEqual(record["identity_queries"], 1)
        self.assertFalse(record["identity_confirmed"])
        self.assertFalse(record["readonly_confirmed"])
        self.assertFalse(record["head_confirmed"])


class TestResponseProof(_PureReadyCase):
    def test_good_response_and_json_content_type_parameters(self):
        for content_type in (b"application/json", b"application/json; charset=utf-8"):
            with self.subTest(content_type=content_type):
                self.assertEqual(
                    self.ready.parse_response(*_response(content_type=content_type)),
                    (True, True, True),
                )

    def test_503_wrong_body_or_request_id_are_failed_observations(self):
        cases = (
            ({"status": b"HTTP/1.1 503 Service Unavailable"}, (False, True, True)),
            ({"status": b"HTTP/1.0 200 OK"}, (False, True, True)),
            ({"body": b'{"status":"down"}'}, (True, False, True)),
            ({"body": b'{"status":"ready","extra":true}'}, (True, False, True)),
            ({"body": b'["ready"]'}, (True, False, True)),
            ({"body": b"null"}, (True, False, True)),
            ({"content_type": b"text/plain"}, (True, False, True)),
            ({"request_id": None}, (True, True, False)),
            ({"request_id": b"not-a-uuid"}, (True, True, False)),
            ({"request_id": _REQUEST_ID.upper()}, (True, True, False)),
            ({"request_id": b"12345678-1234-1123-8123-123456789abc"}, (True, True, False)),
            ({"request_id": b"12345678-1234-4123-7123-123456789abc"}, (True, True, False)),
        )
        for response, expected in cases:
            record = _candidate(self.ready)
            with self.subTest(response=response):
                self.assertEqual(_observe(self.ready, record, **response), expected)
                self.assert_rejected(record, health="FAIL", lifecycle=True)

    def test_framing_size_length_duplicates_and_transfer_encoding_are_rejected(self):
        cases = (
            _response(body=b""),
            _response(body=b"x" * 257),
            _response(content_length=b"0"),
            _response(content_length=b"017"),
            _response(extra=(b"content-length: 18",)),
            _response(extra=(b"x-request-id: " + _REQUEST_ID,)),
            _response(extra=(b"Transfer-Encoding: chunked",)),
            _response(extra=(b"Transfer-Encoding: identity",)),
            _response(extra=(b"MissingColon",)),
            _response(extra=(b"X-Padding: " + b"a" * 4096,)),
        )
        for header, body in cases:
            with self.subTest(header_length=len(header), body_length=len(body)):
                with self.assertRaises(ValueError):
                    self.ready.parse_response(header, body)

    def test_invalid_utf8_json_and_duplicate_json_keys_are_rejected(self):
        for body in (
            b"\xff", b'{"status":', b'{"status":"ready","status":"ready"}',
            b'{"status":"ready","extra":{"x":1,"x":2}}',
        ):
            with self.subTest(body=body):
                with self.assertRaises(ValueError):
                    self.ready.parse_response(*_response(body=body))
