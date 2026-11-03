"""Approved inert fakes only; no backend conftest/app/driver/process activity."""
import builtins
import importlib.util
import io
import json
import os
from pathlib import Path
import socket
import subprocess
import threading
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'backend/dev/isolated-db/api-ready-observation-20261025-01'
CYCLE = '64d70621207a4af1a926f312dbb24656'

@pytest.fixture
def inert(monkeypatch):
    effects = []
    def deny(*args, **kwargs):
        effects.append('DENIED_EFFECT')
        raise AssertionError('DENIED_EFFECT')
    original_import = builtins.__import__
    def restricted(name, *args, **kwargs):
        if name.split('.')[0] in ('backend','psycopg','psycopg_binary','sqlalchemy','fastapi','uvicorn','worker'):
            return deny()
        return original_import(name, *args, **kwargs)
    original_open = builtins.open
    def read_only(path, mode='r', *args, **kwargs):
        if any(c in mode for c in 'wax+') or str(path).lower().endswith('.dpapi'):
            return deny()
        return original_open(path, mode, *args, **kwargs)
    monkeypatch.setattr(builtins, '__import__', restricted)
    monkeypatch.setattr(builtins, 'open', read_only)
    original_io_open = io.open
    def io_read_only(path, mode='r', *args, **kwargs):
        if any(c in mode for c in 'wax+') or str(path).lower().endswith('.dpapi'):
            return deny()
        return original_io_open(path, mode, *args, **kwargs)
    monkeypatch.setattr(io, 'open', io_read_only)
    for name in ('remove','unlink','rmdir','mkdir','rename','replace','system'):
        monkeypatch.setattr(os, name, deny)
    monkeypatch.setattr(os, 'open', deny)
    for name in ('write_text','write_bytes','unlink','mkdir','rename','replace','rmdir'):
        monkeypatch.setattr(Path, name, deny)
    monkeypatch.setattr(subprocess, 'Popen', deny)
    monkeypatch.setattr(socket, 'socket', deny)
    monkeypatch.setattr(threading.Thread, 'start', deny)
    spec = importlib.util.spec_from_file_location('inert_diag_observation', SOURCE / 'ready.py')
    module = importlib.util.module_from_spec(spec)
    # Compile directly: even an attempted cache write is unnecessary.
    exec(compile((SOURCE / 'ready.py').read_text(encoding='utf8'), str(SOURCE / 'ready.py'), 'exec'), module.__dict__)
    yield module
    assert effects == []

class FakeLock:
    def __init__(self):
        self.held = False
        self.available = True
    def acquire(self, blocking=True):
        if self.held or not self.available:
            if blocking:
                raise AssertionError('UNEXPECTED_BLOCK')
            return False
        self.held = True
        return True
    def release(self):
        assert self.held
        self.held = False
    def __enter__(self):
        self.acquire()
        return self
    def __exit__(self, *args):
        self.release()

class PrivateError(Exception):
    def __str__(self):
        raise AssertionError('PRIVATE_ERROR_FORMATTED')
    def __repr__(self):
        raise AssertionError('PRIVATE_ERROR_FORMATTED')

class FakeRaw:
    def __init__(self, module, lock, fault=None, callback=None):
        self.module, self.lock, self.fault, self.callback = module, lock, fault, callback
        self.info = SimpleNamespace(hostaddr='127.0.0.1', port=5434)
        self.pgconn = SimpleNamespace(used_password=True)
        self.close_calls = 0
        self._closed = False
        self.autocommit = True
        self.row = ('qa_visual_proto_isolated','qa_visual',5432,True,True,True,True,[module.HEAD])
    def cursor(self):
        assert not self.lock.held
        if self.fault == 'cursor':
            raise PrivateError('SECRET')
        raw = self
        class Cursor:
            def __enter__(self):
                assert not raw.lock.held
                return self
            def execute(self, query):
                assert not raw.lock.held
                assert query == raw.module.IDENTITY_QUERY
                if raw.fault == 'execute':
                    raise PrivateError('SECRET')
            def fetchone(self):
                if raw.fault == 'fetch':
                    raise PrivateError('SECRET')
                return raw.row
            def __exit__(self, *args):
                if raw.fault == 'cursor_exit':
                    raise PrivateError('SECRET')
        return Cursor()
    def close(self):
        assert not self.lock.held
        self.close_calls += 1
        if self.callback:
            self.callback()
        if self.fault == 'close':
            raise PrivateError('SECRET')
        self._closed = self.fault != 'open'
    @property
    def closed(self):
        assert not self.lock.held
        if self.fault == 'closed':
            raise PrivateError('SECRET')
        return self._closed

def failing(call):
    try:
        call()
    except BaseException:
        return
    raise AssertionError('EXPECTED_FAILURE')

@pytest.mark.parametrize('scenario', ('hidden1','earlier_auth','no_prior','close_in_progress'))
def test_no_record_on_unavailable_snapshot(inert, scenario):
    lock = FakeLock()
    gate = inert.ConnectionGate(CYCLE, lock)
    if scenario != 'no_prior':
        assert gate.snapshot()['dbapi_calls'] == 0  # Observer's old copy is not reused.
    gate._r.update(dbapi_calls=1, connect_attempts=1)
    if scenario == 'earlier_auth':
        gate._r.update(db_failure='AUTH_REJECTED', failure=True)
    if scenario == 'close_in_progress':
        gate._r.update(close_attempts=1, db_close='IN_PROGRESS')
    before = gate._r.copy()
    lock.available = False
    assert gate.snapshot() is None
    assert gate.wire() == ''
    assert gate.outer_cleanup(lambda: pytest.fail('UNSAFE_DISPOSE')) == 'NO_VALID_SNAPSHOT'
    assert gate._r == before
    parsed = inert.parse_reply(gate.wire(), CYCLE)
    assert parsed == dict(child=None, accepted=False, lifecycle_complete=False, health_observation='UNKNOWN')
    assert not inert.predecessor_safe(dict(wrapper_exit=2, process=dict(parent_exit_confirmed=True, streams_drained=True), child=parsed['child']))

def test_inactive_and_duplicate_do_not_call_connector(inert):
    gate = inert.ConnectionGate(CYCLE, FakeLock())
    calls = []
    failing(lambda: gate.connect(lambda: calls.append('BAD')))
    assert calls == []
    assert gate.snapshot()['db_failure'] == 'GATE_INACTIVE'
    gate.active(True)
    failing(lambda: gate.connect(lambda: calls.append('BAD')))
    assert calls == []
    assert gate.snapshot()['db_failure'] == 'GATE_INACTIVE'
    assert gate.snapshot()['connect_attempts'] == 2

def test_target_rejection_precedes_gate_and_callback(inert):
    gate = inert.ConnectionGate(CYCLE, FakeLock())
    failing(gate.reject_target)
    r = gate.snapshot()
    assert r['db_failure'] == 'TARGET_REJECTED'
    assert r['dbapi_calls'] == r['connect_attempts'] == r['physical_connections'] == 0
    assert inert.valid_record(r, CYCLE)

def test_callback_raise_records_boundary_and_never_infers_closure(inert):
    lock = FakeLock()
    gate = inert.ConnectionGate(CYCLE, lock)
    gate.active(True)
    def connector():
        assert not lock.held
        r = gate.snapshot()
        assert r['dbapi_calls'] == 1 and r['physical_connections'] == 0
        assert r['db_completion'] == 'UNKNOWN'
        assert gate.outer_cleanup(lambda: pytest.fail('UNSAFE_DISPOSE')) == 'DEFERRED_BUSY'
        raise PrivateError('SECRET')
    failing(lambda: gate.connect(connector))
    gate.active(False)
    r = gate.snapshot()
    assert r['db_failure'] == 'DBAPI_RAISED'
    assert r['db_close'] == 'NO_HANDLE_UNKNOWN' and r['close_attempts'] == 0
    assert inert.valid_record(r, CYCLE)
    assert gate.outer_cleanup(lambda: pytest.fail('UNSAFE_DISPOSE')) == 'NO_HANDLE_UNKNOWN'
    assert not r['connection_closed'] and r['db_completion'] == 'UNKNOWN'

@pytest.mark.parametrize('fault,expected', [('auth','AUTH_REJECTED'),('auth_raise','AUTH_RAISED'),('cursor','IDENTITY_RAISED'),('execute','IDENTITY_RAISED'),('fetch','IDENTITY_RAISED'),('cursor_exit','IDENTITY_RAISED'),('row','IDENTITY_REJECTED'),('handoff','HANDOFF_RAISED')])
def test_proof_failures_owner_once_close_and_first_latch(inert, fault, expected):
    lock = FakeLock()
    gate = inert.ConnectionGate(CYCLE, lock)
    gate.active(True)
    raw = FakeRaw(inert, lock, fault)
    if fault == 'auth':
        raw.pgconn.used_password = False
    if fault == 'auth_raise':
        class BadInfo:
            @property
            def hostaddr(self):
                raise PrivateError('SECRET')
        raw.info = BadInfo()
    if fault == 'row':
        raw.row = raw.row[:2] + (5432.0,) + raw.row[3:]
    def while_close():
        assert gate.outer_cleanup(lambda: pytest.fail('UNSAFE_DISPOSE')) == 'DEFERRED_BUSY'
        snap = gate.snapshot()
        assert snap['db_close'] == 'IN_PROGRESS' and snap['close_attempts'] == 1
        assert snap['db_failure'] == expected
        assert not gate._owner_close(gate._owner)
    raw.callback = while_close
    def handoff(handle):
        assert not lock.held
        assert gate.outer_cleanup(lambda: pytest.fail('UNSAFE_DISPOSE')) == 'DEFERRED_BUSY'
        if fault == 'handoff':
            raise PrivateError('SECRET')
    failing(lambda: gate.connect(lambda: raw, handoff))
    assert raw.close_calls == 1
    gate.active(False)
    r = gate.snapshot()
    assert r['db_failure'] == expected and r['close_attempts'] == 1
    assert r['db_close'] == 'CLOSED_OBSERVED' and r['connection_closed']
    assert gate.outer_cleanup(lambda: pytest.fail('SECOND_DISPOSE')) == 'CLOSED_OBSERVED'
    assert inert.valid_record(r, CYCLE)
    assert not inert.resolve_record(r, CYCLE)['accepted']

@pytest.mark.parametrize('fault,state', [('close','RAISED'),('closed','OBSERVATION_ERROR'),('open','RETURNED_OPEN')])
def test_unconfirmed_close_never_retried(inert, fault, state):
    lock = FakeLock()
    gate = inert.ConnectionGate(CYCLE, lock)
    gate.active(True)
    raw = FakeRaw(inert, lock, fault)
    raw.pgconn.used_password = False
    failing(lambda: gate.connect(lambda: raw))
    gate.active(False)
    r = gate.snapshot()
    assert r['db_failure'] == 'AUTH_REJECTED' and r['cleanup_failed']
    assert r['db_close'] == state and r['close_attempts'] == 1
    assert not r['connection_closed'] and r['db_completion'] == 'UNKNOWN'
    assert raw.close_calls == 1
    assert gate.outer_cleanup(lambda: pytest.fail('SECOND_CLOSE')) == state
    assert inert.valid_record(r, CYCLE)

def test_normal_fake_connection_sql_and_disposal(inert):
    lock = FakeLock()
    gate = inert.ConnectionGate(CYCLE, lock)
    gate.active(True)
    raw = FakeRaw(inert, lock)
    assert gate.connect(lambda: raw) is raw
    for _ in range(2):
        gate.sql(raw)
        assert gate.outer_cleanup(lambda: pytest.fail('BUSY_DISPOSE')) == 'DEFERRED_BUSY'
        gate.sql_finished()
    assert gate.checked_in(raw)
    gate.active(False)
    def dispose():
        assert not lock.held
        assert gate.outer_cleanup(lambda: pytest.fail('DOUBLE_DISPOSE')) == 'DEFERRED_BUSY'
        raw._closed = True
    assert gate.outer_cleanup(dispose) == 'CLOSED_OBSERVED'
    gate.mark(**{k: True for k in inert.BOOLS[:25] if k not in ('identity_confirmed','readonly_confirmed','password_used','head_confirmed','connection_checked_in','connection_closed','engine_disposed')})
    gate.mark(stage='COMPLETE', request_attempts=1, accepted_ready_calls=1, http_scopes_seen=1)
    r = gate.snapshot()
    assert len(r) == 53 and inert.resolve_record(r, CYCLE)['accepted']
    assert r['close_attempts'] == 0 and raw.close_calls == 0  # Pool disposal is not an explicit owner close.
    assert len(gate.wire().encode('utf8')) <= 4096

def test_predecessor_does_not_use_new_fields_to_override_old_guard(inert):
    previous = dict(wrapper_exit=2, process=dict(parent_exit_confirmed=True, streams_drained=True),
                    child=dict(connect_attempts=1, connection_closed=False, physical_connections=0, db_completion='NO_CALLBACK_ENTERED'))
    assert not inert.predecessor_safe(previous)
    previous['child'] = None
    assert not inert.predecessor_safe(previous)

def test_duplicate_after_handle_keeps_first_handle_and_no_second_callback(inert):
    lock = FakeLock()
    gate = inert.ConnectionGate(CYCLE, lock)
    gate.active(True)
    raw = FakeRaw(inert, lock)
    assert gate.connect(lambda: raw) is raw
    failing(lambda: gate.connect(lambda: pytest.fail('SECOND_CALLBACK')))
    assert gate._raw is raw and raw.close_calls == 0
    r = gate.snapshot()
    assert r['dbapi_calls'] == 1 and r['connect_attempts'] == 2
    assert r['db_failure'] == 'GATE_DUPLICATE' and inert.valid_record(r, CYCLE)

def test_fabricated_transport_requires_exit_and_drain(inert):
    bundle = json.loads((SOURCE / 'parser-cases.json').read_text(encoding='utf8'))
    text = bundle['cases'][0]['text']
    p = dict(attempted=1, started=True, parent_exit_confirmed=True, streams_drained=True,
             failed=False, timed_out=False, output_limit=False, cleanup_failed=False, native_exit=0)
    reply = dict(record=p, stdout=text, stderr='')
    assert inert.resolve_transport(reply, CYCLE)['accepted']
    for key in ('parent_exit_confirmed','streams_drained'):
        bad = dict(reply, record=dict(p, **{key: False}))
        assert inert.resolve_transport(bad, CYCLE)['child'] is None
    for code in (1,2,True,None):
        assert inert.resolve_transport(dict(reply, record=dict(p, native_exit=code)), CYCLE)['child'] is None
    assert inert.resolve_transport(dict(reply, stdout=''), CYCLE)['child'] is None

def test_shared_wire_cases(inert):
    bundle = json.loads((SOURCE / 'parser-cases.json').read_text(encoding='utf8'))
    assert len(bundle['cases']) >= 150
    for case in bundle['cases']:
        result = inert.parse_reply(case['text'], bundle['cycle'])
        assert (result['child'] is not None) is case['child'], case['id']
        assert result['accepted'] is case['accepted'], case['id']
        if not case['child']:
            assert result['health_observation'] == 'UNKNOWN' and not result['lifecycle_complete']

def test_exception_privacy_and_bound(inert):
    r = inert.new_record(CYCLE)
    for key in inert.COUNTS:
        r[key] = 64
    for key, values in inert.ENUMS.items():
        r[key] = max(values, key=len)
    # Worst fixed enum/counter serialization, even if contradictory and rejected by the parser.
    assert len(json.dumps(r, separators=(',',':')).encode('utf8')) < 4096
    assert inert.parse_reply('SECRET' * 1000, CYCLE)['child'] is None
