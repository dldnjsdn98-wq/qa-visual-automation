"""Only the two new boundaries; no closed gate/caller suites or real effects."""
import builtins
import importlib.util
import io
import json
import os
from pathlib import Path
import socket
import subprocess
import threading

import pytest

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'backend/dev/isolated-db/api-ready-observation-20261025-r2'
CYCLE = '64d70621207a4af1a926f312dbb24656'
BUNDLE = json.loads((SOURCE / 'cases.json').read_text(encoding='utf8'))

@pytest.fixture
def inert(monkeypatch):
    effects = []
    def deny(*args, **kwargs):
        effects.append('FORBIDDEN_EFFECT')
        raise AssertionError('FORBIDDEN_EFFECT')
    old_import, old_open, old_io_open = builtins.__import__, builtins.open, io.open
    def restricted(name, *args, **kwargs):
        if name.split('.')[0] in ('backend','psycopg','psycopg_binary','sqlalchemy','fastapi','uvicorn','worker'):
            return deny()
        return old_import(name, *args, **kwargs)
    def guard_open(original):
        def guarded(path, mode='r', *args, **kwargs):
            if any(c in mode for c in 'wax+') or str(path).lower().endswith('.dpapi'):
                return deny()
            return original(path, mode, *args, **kwargs)
        return guarded
    monkeypatch.setattr(builtins, '__import__', restricted)
    monkeypatch.setattr(builtins, 'open', guard_open(old_open))
    monkeypatch.setattr(io, 'open', guard_open(old_io_open))
    for name in ('remove','unlink','rmdir','mkdir','rename','replace','system','open'):
        monkeypatch.setattr(os, name, deny)
    for name in ('write_text','write_bytes','unlink','mkdir','rename','replace','rmdir'):
        monkeypatch.setattr(Path, name, deny)
    monkeypatch.setattr(subprocess, 'Popen', deny)
    monkeypatch.setattr(socket, 'socket', deny)
    monkeypatch.setattr(threading.Thread, 'start', deny)
    spec = importlib.util.spec_from_file_location('inert_diag_r2', SOURCE / 'ready.py')
    module = importlib.util.module_from_spec(spec)
    exec(compile((SOURCE / 'ready.py').read_text(encoding='utf8'), str(SOURCE / 'ready.py'), 'exec'), module.__dict__)
    yield module
    assert effects == []

class Int64(int):
    """Typed transport descriptor: not the original .NET Int32 analogue."""

def transport(case):
    record = case['record']
    if record is not None:
        constructors = {'int': int, 'long': Int64, 'double': float, 'string': str, 'bool': bool, 'null': lambda _: None}
        record = {k: constructors[d['kind']](d['value']) for k, d in record.items()}
    return dict(record=record, stdout=case['text'], stderr=case['stderr'])

def exact(result, expected):
    # All four public outcomes, including the COMPLETE child; JSON preserves bool/int distinctions.
    assert set(result) == {'child','accepted','health_observation','lifecycle_complete'}
    assert json.dumps(result, sort_keys=True, ensure_ascii=True) == json.dumps(expected, sort_keys=True, ensure_ascii=True)

def test_wire_complete_outcomes(inert):
    assert len(BUNDLE['wire_cases']) == 49
    for case in BUNDLE['wire_cases']:
        exact(inert.parse_reply(case['text'], CYCLE), case['expected'])

def test_transport_complete_outcomes_and_original_guard(inert):
    assert len(BUNDLE['transport_cases']) == 71
    for case in BUNDLE['transport_cases']:
        reply = transport(case)
        assert inert.valid_transport(reply) is case['guard'], case['id']
        exact(inert.resolve_transport(reply, CYCLE), case['expected'])

@pytest.mark.parametrize('field', ('rejected_scopes','close_attempts'))
def test_negative_zero_is_rejected_as_token(inert, field):
    text = BUNDLE['wire_cases'][0]['text']
    assert text.count('"'+field+'":0') == 1
    malformed = text.replace('"'+field+'":0', '"'+field+'":-0')
    assert inert.parse_reply(malformed, CYCLE)['child'] is None

def test_integer_callback_never_rewrites_strings(inert, monkeypatch):
    calls = []
    real = inert._canonical_integer
    def observe(token):
        calls.append(token)
        return real(token)
    monkeypatch.setattr(inert, '_canonical_integer', observe)
    assert inert._decode('"quoted -0 0e0 01"') == 'quoted -0 0e0 01'
    assert inert._decode('{"-0":"123 -0"}') == {'-0':'123 -0'}
    assert calls == []
    assert inert._decode('0') == 0 and calls == ['0']
    with pytest.raises(ValueError):
        inert._decode('-0')

def test_utf16_character_semantics(inert):
    assert inert.utf16_length('🚀') == 2
    assert inert.utf16_length('\ud800') == 1
    assert inert.utf16_length('a' * 4096) == 4096
    assert inert.utf16_length('🚀' * 2048) == 4096

def test_existing_failed_or_null_predecessor_still_rejected(inert):
    previous = dict(wrapper_exit=2, process=dict(parent_exit_confirmed=True, streams_drained=True),
                    child=dict(connect_attempts=1, connection_closed=False, physical_connections=0))
    assert not inert.predecessor_safe(previous)
    previous['child'] = None
    assert not inert.predecessor_safe(previous)

def test_nonnull_partial_busy_and_null_expectations_are_distinct(inert):
    by_id = {case['id']: case for case in BUNDLE['wire_cases']}
    for key in ('wire_full','wire_partial','wire_busy','wire_no_response','wire_request_timeout','wire_null_snapshot'):
        exact(inert.parse_reply(by_id[key]['text'], CYCLE), by_id[key]['expected'])
    assert by_id['wire_partial']['expected']['health_observation'] == 'FAIL'
    assert by_id['wire_busy']['expected']['health_observation'] == 'PASS'
    assert by_id['wire_busy']['expected']['lifecycle_complete'] is False
    assert by_id['wire_null_snapshot']['expected']['child'] is None
