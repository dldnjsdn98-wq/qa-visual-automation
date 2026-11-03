"""Prepared focused binding fakes. NOT_RUN until PM binds this exact candidate."""
import asyncio  # Inert stdlib initialization before socket.socket is replaced.
import builtins
import importlib.util
import io
import os
from pathlib import Path
import socket
import ssl  # SSLSocket must inherit the original socket class, not the tripwire.
import subprocess
import threading
from types import SimpleNamespace as NS

import pytest

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'backend/dev/isolated-db/api-ready-observation-20261025-r2/runtime-binding.py'
CYCLE = '64d70621207a4af1a926f312dbb24656'

class Lock:
    def __init__(self):
        self.held, self.available, self.attempts = False, True, 0
    def acquire(self, blocking=True):
        self.attempts += 1
        if self.held or not self.available:
            if blocking:
                raise AssertionError('NONREENTRANT_LOCK')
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
        raise AssertionError('PRIVATE_FORMATTING')
    def __repr__(self):
        raise AssertionError('PRIVATE_FORMATTING')

@pytest.fixture
def world(monkeypatch):
    effects = []
    def deny(*args, **kwargs):
        effects.append('FORBIDDEN_EFFECT')
        raise AssertionError('FORBIDDEN_EFFECT')
    old_import, old_open, old_io = builtins.__import__, builtins.open, io.open
    def restricted(name, *args, **kwargs):
        if name.split('.')[0] in ('backend','psycopg','psycopg_binary','sqlalchemy','fastapi','uvicorn','worker'):
            return deny()
        return old_import(name, *args, **kwargs)
    def guard(original):
        def wrapped(path, mode='r', *args, **kwargs):
            if any(c in mode for c in 'wax+') or str(path).lower().endswith('.dpapi'):
                return deny()
            return original(path, mode, *args, **kwargs)
        return wrapped
    monkeypatch.setattr(builtins, '__import__', restricted)
    monkeypatch.setattr(builtins, 'open', guard(old_open))
    monkeypatch.setattr(io, 'open', guard(old_io))
    for name in ('open','remove','unlink','rename','replace','mkdir','rmdir','system'):
        monkeypatch.setattr(os, name, deny)
    for name in ('write_text','write_bytes','unlink','rename','replace','mkdir','rmdir'):
        monkeypatch.setattr(Path, name, deny)
    monkeypatch.setattr(socket, 'socket', deny)
    monkeypatch.setattr(subprocess, 'Popen', deny)
    monkeypatch.setattr(threading.Thread, 'start', deny)
    spec = importlib.util.spec_from_file_location('prepared_binding', SOURCE)
    module = importlib.util.module_from_spec(spec)
    exec(compile(SOURCE.read_text(encoding='utf8'), str(SOURCE), 'exec'), module.__dict__)
    deps = module.load_dependencies()
    binding = module.BoundObservations(CYCLE, dependencies=deps, lock=Lock(), control=Lock())
    w = World(module, binding, deps)
    monkeypatch.setattr(binding.legacy, 'asyncio', w.aio)
    yield w
    for task in w.aio.tasks:
        if not task.done():
            task.cancel()
    assert effects == []

class Raw:
    def __init__(self, w):
        self.w = w
        self.info = NS(hostaddr='127.0.0.1', port=5434)
        self.pgconn = NS(used_password=True)
        self.autocommit = True
        self._closed = False
        self.explicit_closes = 0
    @property
    def closed(self):
        self.w.foreign()
        return self._closed
    def close(self):
        self.w.foreign()
        self.explicit_closes += 1
        self._closed = True
    def cursor(self):
        w = self.w
        w.foreign()
        class Cursor:
            def __enter__(self):
                w.foreign()
                return self
            def execute(self, query):
                w.foreign()
                assert query == w.deps[0].IDENTITY_QUERY
            def fetchone(self):
                w.foreign()
                return ('qa_visual_proto_isolated','qa_visual',5432,True,True,True,True,[w.deps[0].HEAD])
            def __exit__(self, *args):
                return False
        return Cursor()

class Registry:
    def __init__(self):
        self.callbacks = {}
    def listen(self, engine, name, callback):
        self.callbacks[name] = callback

class Sock:
    def __init__(self, w):
        self.w, self.close_calls, self.endpoint = w, 0, None
        self.closed, self.fault = False, None
    def bind(self, endpoint):
        self.w.foreign()
        self.endpoint = endpoint
    def getsockname(self):
        self.w.foreign()
        return self.endpoint
    def close(self):
        self.w.foreign()
        self.close_calls += 1
        if self.fault == 'close':
            raise PrivateError()
        self.closed = True
    def fileno(self):
        self.w.foreign()
        if self.fault == 'fileno':
            raise PrivateError()
        return -1 if self.closed else 5

class Pause:
    def __await__(self):
        yield 'FAKE_PAUSE'
        return None

class Task:
    def __init__(self, coroutine):
        self.coroutine, self.ended, self.error, self.cancelled_flag = coroutine, False, None, False
        self.step()
    def step(self):
        if self.ended:
            return
        try:
            self.coroutine.send(None)
        except StopIteration:
            self.ended = True
        except BaseException as error:
            self.error, self.ended = error, True
    def done(self):
        return self.ended
    def cancelled(self):
        return self.cancelled_flag
    def exception(self):
        return self.error
    def cancel(self):
        self.coroutine.close()
        self.cancelled_flag = self.ended = True
    def __await__(self):
        self.step()
        if self.error is not None:
            raise self.error
        assert self.ended
        if False:
            yield
        return None

class Timeout:
    async def __aenter__(self):
        return self
    async def __aexit__(self, *args):
        return False

class Aio:
    def __init__(self, w):
        self.w, self.tasks, self.missing_idle = w, [], False
    def create_task(self, coroutine):
        task = Task(coroutine)
        self.tasks.append(task)
        return task
    def get_running_loop(self):
        return NS(time=lambda: 0)
    async def sleep(self, value):
        for task in self.tasks:
            task.step()
    def timeout(self, value):
        return Timeout()
    def shield(self, task):
        return task
    async def wait_for(self, awaitable, value):
        return await awaitable
    async def wait(self, tasks, timeout):
        return None
    def current_task(self):
        return None
    def all_tasks(self):
        return self.tasks + ([NS(done=lambda: False)] if self.missing_idle else [])
    async def open_connection(self, host, port, limit):
        self.w.foreign()
        assert (host, port, limit) == ('127.0.0.1',8003,4096)
        return Reader(self.w), Writer(self.w)

class Reader:
    def __init__(self, w):
        self.w = w
    async def readuntil(self, delimiter):
        status = b'200 OK' if self.w.http_ok else b'503 Service Unavailable'
        body = b'{"status":"ready"}' if self.w.http_ok else b'{"status":"unavailable"}'
        self.w.body = body
        return b'HTTP/1.1 '+status+b'\r\nContent-Type: application/json\r\nContent-Length: '+str(len(body)).encode()+b'\r\nX-Request-ID: 00000000-0000-4000-8000-000000000000\r\n\r\n'
    async def readexactly(self, count):
        assert count == len(self.w.body)
        return self.w.body
    async def read(self, count):
        return b''

class Writer:
    def __init__(self, w):
        self.w, self.request, self.closed = w, None, False
    def write(self, value):
        self.request = value
    async def drain(self):
        assert self.request.startswith(b'GET /ready HTTP/1.1')
        async def receive():
            return {'type':'http.request','body':b''}
        async def send(message):
            return None
        await self.w.server.config.app(dict(type='http',method='GET',path='/ready',query_string=b'',
            headers=[(b'x-qa-ready-cycle',CYCLE.encode())]), receive, send)
    def close(self):
        self.closed = True
    async def wait_closed(self):
        assert self.closed

class World:
    def __init__(self, module, binding, deps):
        self.module, self.b, self.deps = module, binding, deps
        self.raw, self.record = Raw(self), object()
        self.connection = NS(connection=NS(driver_connection=self.raw, _connection_record=self.record))
        self.registry = Registry()
        self.target = dict(host='127.0.0.1',port=5434,dbname='qa_visual_proto_isolated',user='qa_visual',password='FAKE_ONLY')
        self.dispose_calls = self.setup_calls = self.storage_calls = self.bind_calls = 0
        self.dispose_mode, self.dispose_hook, self.connect_hook = 'closed', None, None
        self.setup_ok = self.storage_after = self.http_ok = True
        self.sock, self.aio = Sock(self), Aio(self)
        self.engine = NS(dispose=self.dispose)
        self.cb = module.bind_engine_events(self.engine, self.registry, binding, self.target)
        w = self
        class Dialect:
            name, driver = 'postgresql', 'psycopg'
            def connect(self, **params):
                w.foreign()
                assert params['hostaddr'] == '127.0.0.1' and params['port'] == 5434
                assert 'default_transaction_read_only=on' in params['options']
                if w.connect_hook:
                    w.connect_hook()
                return w.raw
        self.dialect = Dialect()
        class Config:
            def __init__(self, app, **kwargs):
                self.app = app
        class Server:
            def __init__(self, config):
                w.server = self
                self.config, self.started, self.should_exit = config, False, False
                self.force_exit = False
                self.server_state = NS(connections=[],tasks=[])
                self.servers = [NS(is_serving=lambda: not self.should_exit)]
            async def serve(self, sockets):
                assert sockets == [w.sock]
                self.started = True
                calls = [0]
                async def receive():
                    calls[0] += 1
                    if calls[0] == 1:
                        return {'type':'lifespan.startup'}
                    await Pause()
                    return {'type':'lifespan.shutdown'}
                async def send(message):
                    return None
                await self.config.app({'type':'lifespan'}, receive, send)
        self.uvicorn = NS(Config=Config, Server=Server)
    def foreign(self):
        assert not self.b.gate.lock.held and not self.b.control.held
    def setup(self):
        self.foreign()
        self.setup_calls += 1
        return dict(config_confirmed=self.setup_ok,engine_target_confirmed=self.setup_ok,repository_head_confirmed=self.setup_ok)
    def storage(self):
        self.foreign()
        self.storage_calls += 1
        if self.storage_calls > 1 and not self.storage_after:
            return None
        return dict(root=str(ROOT).replace('\\','/'),path=self.module.STORAGE,plain=True,absent=True)
    def bind(self):
        self.foreign()
        self.bind_calls += 1
        self.sock.bind(('127.0.0.1',8003))
        return self.sock
    def dispose(self):
        self.foreign()
        self.dispose_calls += 1
        if self.dispose_hook:
            self.dispose_hook()
        if self.dispose_mode == 'raise':
            raise PrivateError()
        if self.dispose_mode == 'closed':
            self.raw._closed = True
    def connected(self):
        self.module._RequestState(self.b).active = True
        assert self.cb['do_connect'](self.dialect,self.record,[],self.target.copy()) is self.raw
        self.cb['checkout'](self.raw,self.record,None)
    def context(self):
        return NS(cursor=object())
    def before(self, context, many=False, statement='SELECT 1'):
        self.cb['before_cursor_execute'](self.connection,context.cursor,statement,(),context,many)
    def after(self, context):
        return self.cb['after_cursor_execute'](self.connection,context.cursor,'SELECT 1',(),context,False)
    def error(self, context):
        self.cb['handle_error'](NS(execution_context=context,connection=self.connection))
    async def app(self, scope, receive, send):
        if scope['type'] == 'lifespan':
            await receive();await send({'type':'lifespan.startup.complete'})
            await receive();await send({'type':'lifespan.shutdown.complete'})
            return
        self.connected()
        for _ in range(2):
            ctx = self.context();self.before(ctx);assert self.after(ctx)
        assert self.cb['checkin'](self.raw,self.record)
        await send({'type':'http.response.start','status':200,'headers':[]})
        await send({'type':'http.response.body','body':b''})
    def lifecycle(self):
        assert self.b.prepare(self.setup,self.storage,self.bind)
        coroutine = self.module.bind_lifecycle(self.app,self.sock,CYCLE,self.uvicorn,self.b)
        try:
            coroutine.send(None)
        except StopIteration:
            return
        raise AssertionError('UNEXPECTED_REAL_ASYNC_WAIT')

def finished_spy(w):
    calls, original = [], w.b.gate.sql_finished
    def observed(failed=False):
        w.foreign();calls.append(failed);return original(failed=failed)
    w.b.gate.sql_finished = observed
    return calls

def test_registered_callbacks_full_observed_lifecycle_and_finish_once(world):
    w = world;w.lifecycle()
    pending = []
    w.dispose_hook = lambda: pending.append(w.b.finish_observation(w.dispose))
    result = w.b.finish_observation(w.dispose)
    assert result['accepted'] and result['lifecycle_complete'] and len(result['child']) == 53
    assert result['child']['stage'] == 'COMPLETE' and pending == [w.module.UNKNOWN]
    assert w.dispose_calls == w.sock.close_calls == 1 and w.raw.explicit_closes == 0
    assert w.b.diagnostics()['cleanup_decisions'] == 1
    again = w.b.finish_observation(lambda: pytest.fail('SECOND_DISPOSE'))
    assert again == result and again is not result and again['child'] is not result['child']
    result['child']['status_ok'] = False
    assert w.b.finish_observation(w.dispose) == again

def test_A_pending_B_rejected_error_late_and_premature_checkin(world):
    w = world;w.connected();calls=finished_spy(w);a=w.context();b=w.context();w.before(a)
    with pytest.raises(w.module.BindingRejected):w.before(b)
    w.error(b)
    assert calls == [] and w.b.gate._busy
    assert not w.cb['checkin'](w.raw,w.record)
    assert w.after(a) and calls == [False]
    assert not w.after(a) and calls == [False]
    assert w.b.finish_observation(w.dispose)['child'] is None and w.dispose_calls == 0

def test_reused_context_attachment_cannot_release_A(world):
    w=world;w.connected();calls=finished_spy(w);a=w.context();w.before(a)
    attached=a._qa_ready_binding_token
    with pytest.raises(w.module.BindingRejected):w.before(a)
    assert a._qa_ready_binding_token is attached
    w.error(a)
    assert not w.after(a) and calls == [] and w.b.gate._busy
    assert w.b.finish_observation(w.dispose) == w.module.UNKNOWN and w.dispose_calls == 0

@pytest.mark.parametrize('mismatch', ('raw','cursor','generation','connection'))
def test_uncorrelated_completions_do_not_clear_busy(world,mismatch):
    w=world;w.connected();calls=finished_spy(w);a=w.context();w.before(a)
    if mismatch=='cursor':a.cursor=object()
    if mismatch=='raw':w.connection.connection.driver_connection=object()
    if mismatch=='connection':w.connection=NS(connection=w.connection.connection)
    if mismatch=='generation':
        assert w.b._enter()
        try:w.b._lease['generation']+=1
        finally:w.b._leave()
    w.error(a)
    assert calls == [] and w.b.gate._busy

def test_matched_error_completes_only_once(world):
    w=world;w.connected();calls=finished_spy(w);a=w.context();w.before(a);w.error(a);w.error(a)
    assert calls == [True] and not w.b.gate._busy
    assert w.b.gate.snapshot()['db_failure']=='SQL_RAISED'

@pytest.mark.parametrize('many,statement,base_calls', [(True,'SELECT 1',1),(False,'DELETE FROM forbidden',1),(1,'SELECT 1',0),(False,None,0)])
def test_actual_many_and_eligibility(world,many,statement,base_calls):
    w=world;w.connected();seen=[];original=w.b.gate.sql;calls=finished_spy(w)
    def sql(raw,**kwargs):seen.append(kwargs);return original(raw,**kwargs)
    w.b.gate.sql=sql;a=w.context()
    with pytest.raises(BaseException):w.before(a,many,statement)
    w.error(a)
    assert len(seen)==base_calls and calls==[] and not w.b.gate._busy
    if seen:assert seen[0]==dict(many=many,allowed=statement.lstrip().upper().startswith(('SELECT ','SHOW ')))

def test_connect_phase_error_cannot_release_connect(world):
    w=world;calls=finished_spy(w)
    def during_connect():
        w.cb['handle_error'](NS(execution_context=None,connection=w.connection))
        assert w.b.gate._busy and calls==[]
    w.connect_hook=during_connect;w.connected()
    assert calls==[] and w.b.finish_observation(w.dispose)['child'] is None

def test_registered_connect_raise_before_handle_preserves_unknown_without_close(world):
    w=world;calls=finished_spy(w);events=[]
    def connector_raise():
        w.error(w.context())
        assert w.b.gate._busy and calls==[]
        events.append('connector')
        raise PrivateError()
    w.connect_hook=connector_raise
    w.module._RequestState(w.b).active=True
    with pytest.raises(w.module.BindingRejected):
        w.cb['do_connect'](w.dialect,w.record,[],w.target.copy())
    first=w.b.gate.snapshot()
    assert events==['connector'] and not w.b.gate._busy and calls==[]
    assert first['dbapi_calls']==1 and first['connect_attempts']==1
    assert first['physical_connections']==first['identity_queries']==first['close_attempts']==0
    assert first['db_failure']=='DBAPI_RAISED' and first['db_phase']=='DBAPI_CALL'
    assert first['db_close']=='NO_HANDLE_UNKNOWN' and first['db_completion']=='UNKNOWN'
    assert not first['connection_closed'] and not first['engine_disposed']
    w.error(w.context())
    assert w.b.gate.snapshot()==first and calls==[]
    w.module._RequestState(w.b).active=False
    outcome=w.b.finish_observation(w.dispose)
    assert outcome==w.module.UNKNOWN and w.b.finish_observation(w.dispose)==outcome
    assert w.raw.explicit_closes==w.dispose_calls==w.sock.close_calls==0

@pytest.mark.parametrize('failure,close_result', [('proof','closed'),('proof','raise'),('handoff','closed'),('handoff','raise')])
def test_registered_connect_returned_handle_preserves_first_failure_and_owner_close(world,failure,close_result):
    w=world;calls=finished_spy(w);events=[]
    def phase_error(phase):
        w.foreign();w.error(w.context())
        assert w.b.gate._busy and calls==[]
        events.append(phase)
    class FailedRaw(Raw):
        @property
        def autocommit(self):
            w.foreign()
            return self._autocommit
        @autocommit.setter
        def autocommit(self,value):
            if value is False and failure=='handoff':
                phase_error('handoff')
                raise PrivateError()
            self._autocommit=value
        def cursor(self):
            cursor=super().cursor()
            if failure=='proof':
                def reject_identity():
                    phase_error('proof')
                    return None
                cursor.fetchone=reject_identity
            return cursor
        def close(self):
            w.foreign();self.explicit_closes+=1
            assert w.b.gate.snapshot()['db_failure']==('IDENTITY_REJECTED' if failure=='proof' else 'HANDOFF_RAISED')
            phase_error('owner_close')
            if close_result=='raise':
                raise PrivateError()
            self._closed=True
    w.raw=FailedRaw(w)
    w.connection.connection.driver_connection=w.raw
    w.module._RequestState(w.b).active=True
    with pytest.raises(w.module.BindingRejected):
        w.cb['do_connect'](w.dialect,w.record,[],w.target.copy())
    first=w.b.gate.snapshot()
    assert events==[failure,'owner_close'] and calls==[] and not w.b.gate._busy
    assert first['connect_attempts']==first['dbapi_calls']==first['physical_connections']==first['identity_queries']==1
    assert first['db_failure']==('IDENTITY_REJECTED' if failure=='proof' else 'HANDOFF_RAISED')
    assert first['db_phase']==('IDENTITY' if failure=='proof' else 'HANDOFF')
    assert first['close_attempts']==w.raw.explicit_closes==1 and not first['engine_disposed']
    # Public snapshots defer closed completion while the request is active.
    assert first['db_close']==('DEFERRED_BUSY' if close_result=='closed' else 'RAISED')
    assert first['db_completion']=='UNKNOWN' and not first['connection_closed']
    assert first['cleanup_failed'] is (close_result=='raise')
    w.error(w.context())
    assert w.b.gate.snapshot()==first and calls==[]
    w.module._RequestState(w.b).active=False
    settled=w.b.gate.snapshot()
    assert settled==dict(first,
        db_close='CLOSED_OBSERVED' if close_result=='closed' else 'RAISED',
        db_completion='OWNED_HANDLE_CLOSED' if close_result=='closed' else 'UNKNOWN',
        connection_closed=close_result=='closed')
    assert settled['close_attempts']==w.raw.explicit_closes==1 and calls==[]
    w.error(w.context())
    assert w.b.gate.snapshot()==settled and calls==[]
    outcome=w.b.finish_observation(w.dispose)
    assert outcome==w.module.UNKNOWN and w.b.finish_observation(w.dispose)==outcome
    assert w.raw.explicit_closes==1 and w.dispose_calls==w.sock.close_calls==0

def test_error_during_SQL_BEGIN_never_takes_completion_route(world):
    w=world;w.connected();calls=finished_spy(w);a=w.context();original=w.b.gate.sql
    def begin(raw,**kwargs):
        w.error(a)
        assert calls==[]
        return original(raw,**kwargs)
    w.b.gate.sql=begin;w.before(a)
    assert w.b.gate._busy and calls==[]
    assert w.after(a) and calls==[False]

def test_failed_begin_with_unexpected_busy_is_quarantined(world):
    w=world;w.connected();calls=finished_spy(w);a=w.context()
    def begin(raw,**kwargs):
        with w.b.gate.lock:w.b.gate._busy=True
        raise PrivateError()
    w.b.gate.sql=begin
    with pytest.raises(PrivateError):w.before(a)
    w.error(a)
    assert w.b.gate._busy and calls==[]
    assert w.b.finish_observation(w.dispose)==w.module.UNKNOWN and w.dispose_calls==0

def test_mismatched_and_duplicate_checkin_never_call_base(world):
    w=world;w.connected();calls=[];original=w.b.gate.checked_in
    def check(raw):calls.append(raw);return original(raw)
    w.b.gate.checked_in=check
    assert not w.cb['checkin'](w.raw,object()) and calls==[]
    assert w.cb['checkin'](w.raw,w.record) and calls==[w.raw]
    assert not w.cb['checkin'](w.raw,w.record) and calls==[w.raw]

def test_rejected_target_never_calls_connector(world):
    w=world;w.module._RequestState(w.b).active=True
    with pytest.raises(w.module.BindingRejected):w.cb['do_connect'](w.dialect,w.record,[],dict(w.target,port=5433))
    assert w.b.gate.snapshot()['dbapi_calls']==0 and w.b.gate.snapshot()['db_failure']=='TARGET_REJECTED'

@pytest.mark.parametrize('mode', ('raise','open'))
def test_finish_failure_is_immutable_and_no_second_dispose(world,mode):
    w=world;w.lifecycle();w.dispose_mode=mode
    first=w.b.finish_observation(w.dispose)
    assert not first['accepted'] and not first['lifecycle_complete']
    assert w.dispose_calls==w.sock.close_calls==1 and w.raw.explicit_closes==0
    w.dispose_mode='closed'
    assert w.b.finish_observation(w.dispose)==first and w.dispose_calls==1

def test_finish_lock_failure_never_retries_or_fabricates_record(world):
    w=world;w.lifecycle();before=w.b.gate._r.copy();w.b.gate.lock.available=False
    first=w.b.finish_observation(w.dispose);attempts=w.b.gate.lock.attempts
    assert first==w.module.UNKNOWN and w.b.gate._r==before
    w.b.gate.lock.available=True
    assert w.b.finish_observation(w.dispose)==first and w.b.gate.lock.attempts==attempts
    assert w.dispose_calls==w.sock.close_calls==0

def test_publication_lock_failure_does_not_commit_or_retry(world):
    w=world;w.lifecycle();original=w.b.decisions.resolve_record
    def decide(record,cycle):
        result=original(record,cycle)
        w.b.gate.lock.available=False
        return result
    w.b.decisions.resolve_record=decide
    first=w.b.finish_observation(w.dispose)
    assert first==w.module.UNKNOWN and w.b.gate._r['stage']=='SHUTDOWN'
    w.b.gate.lock.available=True
    assert w.b.finish_observation(w.dispose)==first and w.dispose_calls==w.sock.close_calls==1

def test_base_deferred_decision_is_once_and_does_not_close_listener(world):
    w=world;w.lifecycle();decisions=[]
    def decline(dispose):decisions.append(1);return 'DEFERRED_BUSY'
    w.b.gate.outer_cleanup=decline
    first=w.b.finish_observation(w.dispose)
    assert first==w.module.UNKNOWN and decisions==[1]
    assert w.b.finish_observation(w.dispose)==first and decisions==[1]
    assert w.dispose_calls==w.sock.close_calls==0

def test_deferred_finish_does_not_upgrade_when_owner_later_settles(world):
    w=world;w.connected();a=w.context();w.before(a)
    first=w.b.finish_observation(w.dispose)
    assert first==w.module.UNKNOWN
    assert w.after(a)
    w.module._RequestState(w.b).active=False
    assert w.b.finish_observation(w.dispose)==first and w.dispose_calls==0

@pytest.mark.parametrize('fault', ('close','fileno'))
def test_listener_observation_failure_never_claims_COMPLETE(world,fault):
    w=world;w.lifecycle();w.sock.fault=fault
    result=w.b.finish_observation(w.dispose)
    assert result['child'] is not None and not result['accepted']
    assert not result['child']['listener_closed'] and result['child']['stage']=='SHUTDOWN'
    assert w.b.finish_observation(w.dispose)==result and w.sock.close_calls==1

def test_unknown_storage_after_stays_partial(world):
    w=world;w.lifecycle();w.storage_after=False
    result=w.b.finish_observation(w.dispose)
    assert not result['accepted'] and not result['child']['storage_absent_after']
    assert result['child']['stage']=='SHUTDOWN' and w.storage_calls==2

def test_storage_after_record_lock_failure_terminalizes_without_retry(world):
    w=world;w.lifecycle();observed={}
    def storage_after():
        value=w.storage()
        observed['attempts']=w.b.gate.lock.attempts
        observed['record']=w.b.gate._r.copy()
        w.b.gate.lock.available=False
        return value
    w.b._storage_probe=storage_after
    first=w.b.finish_observation(w.dispose)
    attempts=w.b.gate.lock.attempts
    assert first==w.module.UNKNOWN and attempts==observed['attempts']+1
    assert w.b.gate._r==observed['record'] and w.storage_calls==2
    assert w.dispose_calls==w.sock.close_calls==1 and w.raw.explicit_closes==0
    diagnostics=w.b.diagnostics()
    assert diagnostics['finish_state']=='TERMINAL' and diagnostics['reason']=='STORAGE_OBSERVATION_UNKNOWN'
    assert diagnostics['cleanup_decisions']==diagnostics['dispose_entries']==diagnostics['listener_attempts']==1
    assert w.b.finish_observation(w.dispose)==first and w.b.gate.lock.attempts==attempts
    w.b.gate.lock.available=True
    first['child']={'mutated':True};first['accepted']=True
    assert w.b.finish_observation(w.dispose)==w.module.UNKNOWN
    assert w.b.diagnostics()==diagnostics and w.b.gate.lock.attempts==attempts
    assert w.dispose_calls==w.sock.close_calls==1 and w.raw.explicit_closes==0

def test_setup_failure_is_not_prefilled_success(world):
    w=world;w.setup_ok=False
    assert not w.b.prepare(w.setup,w.storage,w.bind)
    result=w.b.finish_observation(w.dispose)
    assert not result['accepted'] and not result['child']['config_confirmed']
    assert w.bind_calls==0 and w.dispose_calls==0 and w.sock.close_calls==0

def test_unconfirmed_idle_defers_all_cleanup(world):
    w=world;w.aio.missing_idle=True;w.lifecycle()
    assert w.b.finish_observation(w.dispose)==w.module.UNKNOWN
    assert w.dispose_calls==w.sock.close_calls==0

def test_real_observe_partial_HTTP_preserved(world):
    w=world;w.http_ok=False;w.lifecycle();result=w.b.finish_observation(w.dispose)
    assert not result['accepted'] and result['health_observation']=='FAIL' and result['lifecycle_complete']
    assert result['child']['stage']=='SHUTDOWN' and len(result['child'])==53

def test_late_event_after_terminal_cannot_mutate_published_history(world):
    w=world;w.lifecycle();result=w.b.finish_observation(w.dispose);before=w.b.gate.snapshot()
    w.error(w.context())
    assert w.b.gate.snapshot()==before and w.b.finish_observation(w.dispose)==result

def test_error_during_dispose_is_uncorrelated_not_sql_completion(world):
    w=world;w.lifecycle();calls=finished_spy(w)
    w.dispose_hook=lambda:w.cb['handle_error'](NS(execution_context=None,connection=w.connection))
    result=w.b.finish_observation(w.dispose)
    assert result==w.module.UNKNOWN and calls==[] and w.dispose_calls==1
    assert w.b.finish_observation(w.dispose)==result and w.dispose_calls==1
