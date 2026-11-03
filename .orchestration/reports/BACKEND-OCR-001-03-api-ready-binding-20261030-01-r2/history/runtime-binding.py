"""Definitions-only callback/lifecycle bridge. No real executable or automatic driver/app import."""
import importlib.util
import json
from pathlib import Path
import threading

ROOT = Path('C:/Dev/qa-visual-automation')
R1 = ROOT / 'backend/dev/isolated-db/api-ready-observation-20261025-01/ready.py'
R2 = ROOT / 'backend/dev/isolated-db/api-ready-observation-20261025-r2/ready.py'
LEGACY = ROOT / 'backend/dev/isolated-db/api-ready-20261023-01/ready.py'
STORAGE = str(ROOT / 'storage/prototype-api-ready-20261023-01').replace('\\','/')
UNKNOWN = dict(child=None, accepted=False, health_observation='UNKNOWN', lifecycle_complete=False)

def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(path.read_text(encoding='utf8'), str(path), 'exec'), module.__dict__)
    return module

def load_dependencies():
    # Explicit immutable source dependencies; no old run()/validation entry is called.
    return _load(R1, '_binding_gate'), _load(R2, '_binding_decisions'), _load(LEGACY, '_binding_legacy')

class BindingRejected(RuntimeError):
    pass

class _Token:
    def __init__(self, binding, generation, phase, raw=None, connection=None,
                 record=None, lease=None, context=None, cursor=None):
        self.binding, self.generation, self.phase = binding, generation, phase
        self.raw, self.connection, self.record, self.lease = raw, connection, record, lease
        self.context, self.cursor, self.success = context, cursor, False

class BoundObservations:
    def __init__(self, cycle, dependencies=None, lock=None, control=None):
        gate_module, self.decisions, self.legacy = dependencies or load_dependencies()
        self.gate = gate_module.ConnectionGate(cycle, lock)
        self.cycle = cycle
        self.control = threading.Lock() if control is None else control
        self._state, self._terminal_json, self._terminal_reason = 'OPEN', None, None
        self._generation = 0
        self._operation = self._lease = None
        self._request_transition = None
        self._contexts = []  # Strong refs; retired contexts are never recycled.
        self._uncertain = False
        self._violations = self._cleanup_decisions = self._dispose_entries = self._listener_attempts = 0
        self._dispose_result = self._cleanup_result = 'NOT_ENTERED'
        self._socket = self._storage_probe = None
        self._prepared = self._observe_entered = self._observe_done = False
        self._prepare_claimed = False

    def _enter(self):
        self.control.acquire()
        if not self.gate.lock.acquire(False):
            self._uncertain = True
            self.control.release()
            return False
        return True

    def _leave(self):
        self.gate.lock.release()
        self.control.release()

    def _bad(self):
        # Caller owns control->gate. Late diagnostics never change a published record.
        self._violations += 1
        self._uncertain = True
        if self._state != 'TERMINAL':
            self.gate._r['failure'] = True

    def unknown_event(self):
        if self._enter():
            try:
                self._bad()
            finally:
                self._leave()

    def _new_token(self, phase, **kwargs):
        self._generation += 1
        return _Token(self, self._generation, phase, **kwargs)

    def _context(self, context):
        return next((entry for entry in self._contexts if entry['context'] is context), None)

    def _raw_connection(self, connection):
        proxy = connection.connection
        return proxy.driver_connection, proxy._connection_record

    def connect(self, dialect, record, args, params, target):
        if not self._enter():
            raise BindingRejected('BIND_NO_SNAPSHOT')
        try:
            if self._state != 'OPEN' or self._operation is not None:
                self._bad()
                raise BindingRejected('BIND_ADMISSION')
            token = self._new_token('CONNECT_VERIFY_HANDOFF', record=record)
            self._operation = token
        finally:
            self._leave()
        try:
            fixed = dict(host='127.0.0.1', port=5434, dbname='qa_visual_proto_isolated', user='qa_visual')
            valid = (type(target) is dict and set(target) == set(fixed) | {'password'}
                     and type(target['password']) is str and bool(target['password'])
                     and all(type(target[k]) is type(v) and target[k] == v for k,v in fixed.items())
                     and not args and dialect.name == 'postgresql' and dialect.driver == 'psycopg'
                     and type(params) is dict and all(type(params.get(k)) is type(v) and params[k] == v for k,v in target.items()))
            if not valid:
                self.gate.reject_target()
            options = dict(target, hostaddr='127.0.0.1', connect_timeout=5, client_encoding='utf8',
                           options=self.legacy.OPTIONS, sslmode='disable', gssencmode='disable',
                           channel_binding='disable', passfile=self.legacy.os.devnull, autocommit=True)
            return self.gate.connect(lambda: dialect.connect(**options))
        except BaseException:
            self.unknown_event()
            raise BindingRejected('BIND_CONNECT_FAILED') from None
        finally:
            if self._enter():
                try:
                    if self._operation is token and not self.gate._busy:
                        token.phase = 'RETIRED'
                        self._operation = None
                    else:
                        self._bad()  # Never clear the base busy flag on an unexpected path.
                finally:
                    self._leave()

    def checkout(self, raw, record, proxy):
        if not self._enter():
            raise BindingRejected('BIND_NO_SNAPSHOT')
        try:
            if (self._state != 'OPEN' or self._operation is not None or self._lease is not None
                or raw is not self.gate._raw or raw is None or not self.gate._managed or self.gate._busy):
                self._bad()
                raise BindingRejected('BIND_CHECKOUT')
            token = self._new_token('CHECKOUT', raw=raw, record=record)
            self._operation = token
            self._lease = dict(raw=raw, record=record, generation=token.generation, connection=None, checked=False)
            self.gate._r['connection_checked_in'] = False
            token.phase = 'RETIRED'
            self._operation = None
        finally:
            self._leave()

    def checkin(self, raw, record):
        if not self._enter():
            return False
        try:
            lease = self._lease
            if (self._state != 'OPEN' or self._operation is not None or self.gate._busy or lease is None
                or lease['checked'] or raw is not lease['raw'] or record is not lease['record']):
                self._bad()
                return False
            token = self._new_token('CHECKIN', raw=raw, record=record, lease=lease['generation'])
            self._operation = token
        finally:
            self._leave()
        try:
            success = self.gate.checked_in(raw)
        except BaseException:
            self.unknown_event()
            return False
        if not self._enter():
            return False
        try:
            if self._operation is not token or success is not True or self._lease is not lease:
                self._bad()
                return False
            lease['checked'] = True
            token.phase = 'RETIRED'
            self._operation = None
            return True
        finally:
            self._leave()

    def before(self, connection, cursor, statement, parameters, context, many):
        # Track reuse before any property lookup. A current attachment is not provenance.
        if not self._enter():
            raise BindingRejected('BIND_NO_SNAPSHOT')
        try:
            if self._state != 'OPEN':
                self._bad()
                raise BindingRejected('BIND_SQL_ADMISSION')
            entry = self._context(context)
            if entry is not None:
                entry['ambiguous'] = True
                self._bad()
                raise BindingRejected('BIND_REUSED_CONTEXT')
            if context is None or len(self._contexts) >= 64:
                self._bad()
                raise BindingRejected('BIND_CONTEXT')
            entry = dict(context=context, token=None, ambiguous=False, retired=True)
            self._contexts.append(entry)
        finally:
            self._leave()
        try:
            raw, record = self._raw_connection(connection)
        except BaseException:
            self.unknown_event()
            raise BindingRejected('BIND_CONNECTION') from None
        if not self._enter():
            raise BindingRejected('BIND_NO_SNAPSHOT')
        try:
            lease = self._lease
            if (self._state != 'OPEN' or self._operation is not None or lease is None or lease['checked']
                or raw is not lease['raw'] or record is not lease['record']
                or (lease['connection'] is not None and connection is not lease['connection'])
                or type(many) is not bool or type(statement) is not str):
                self._bad()
                raise BindingRejected('BIND_SQL_ADMISSION')
            lease['connection'] = connection
            token = self._new_token('SQL_BEGIN', raw=raw, connection=connection, record=record,
                                    lease=lease['generation'], context=context, cursor=cursor)
            self._operation = token
        finally:
            self._leave()
        try:
            self.gate.sql(raw, many=many, allowed=statement.lstrip().upper().startswith(('SELECT ','SHOW ')))
        except BaseException:
            if self._enter():
                try:
                    if self._operation is token and not self.gate._busy:
                        token.phase = 'RETIRED'
                        self._operation = None
                    else:
                        self._bad()
                finally:
                    self._leave()
            raise
        # No foreign setattr while a shared lock is held.
        try:
            setattr(context, '_qa_ready_binding_token', token)
        except BaseException:
            self.unknown_event()
            raise BindingRejected('BIND_ATTACHMENT') from None
        if not self._enter():
            raise BindingRejected('BIND_NO_SNAPSHOT')
        try:
            if self._operation is not token or entry['ambiguous'] or not self.gate._busy:
                self._bad()
                raise BindingRejected('BIND_BEGIN_UNKNOWN')
            token.success, token.phase = True, 'SQL_ACTIVE'
            entry.update(token=token, retired=False)
        finally:
            self._leave()

    def _complete(self, connection, cursor, context, failed):
        # Do not read foreign connection properties for an event with no owned successful begin.
        if not self._enter():
            return False
        try:
            entry = self._context(context)
            candidate = None if entry is None else entry['token']
            if (entry is None or entry['ambiguous'] or entry['retired'] or candidate is None
                or not candidate.success or candidate.phase != 'SQL_ACTIVE' or self._operation is not candidate
                or connection is not candidate.connection or cursor is not candidate.cursor):
                self._bad()
                return False
        finally:
            self._leave()
        try:
            raw, record = self._raw_connection(connection)
            attached = getattr(context, '_qa_ready_binding_token', None)
        except BaseException:
            self.unknown_event()
            return False
        if not self._enter():
            return False
        try:
            entry, lease = self._context(context), self._lease
            token = None if entry is None else entry['token']
            if (entry is None or entry['ambiguous'] or entry['retired'] or token is None
                or attached is not token or not token.success or token.binding is not self
                or token.phase != 'SQL_ACTIVE' or self._operation is not token
                or lease is None or token.lease != lease['generation'] or lease['checked']
                or raw is not token.raw or record is not token.record
                or connection is not token.connection or cursor is not token.cursor or context is not token.context):
                self._bad()
                return False
            token.phase = 'SQL_COMPLETING'
        finally:
            self._leave()
        try:
            self.gate.sql_finished(failed=failed)
        except BaseException:
            self.unknown_event()
            return False
        if not self._enter():
            return False
        try:
            if self._operation is not token or token.phase != 'SQL_COMPLETING' or self.gate._busy:
                self._bad()
                return False
            token.phase = 'RETIRED'
            entry['retired'] = True
            self._operation = None
            return True
        finally:
            self._leave()

    def after(self, connection, cursor, statement, parameters, context, many):
        return self._complete(connection, cursor, context, False)

    def error(self, error_context):
        try:
            context, connection = error_context.execution_context, error_context.connection
            cursor = context.cursor
        except BaseException:
            self.unknown_event()
            return None
        self._complete(connection, cursor, context, True)
        return None

    def _set(self, key, value):
        bools = {'config_confirmed','engine_target_confirmed','repository_head_confirmed','socket_bound',
                 'storage_absent_before','storage_absent_after','lifespan_started','lifespan_stopped',
                 'startup_confirmed','response_received','status_ok','body_ok','request_id_ok','client_closed',
                 'server_returned','transports_closed','loop_idle','startup_timed_out','request_timed_out',
                 'shutdown_timed_out','forced_cancel','cleanup_failed','failure'}
        counts = {'http_scopes_seen','accepted_ready_calls','rejected_scopes','request_attempts'}
        valid = ((key in bools and type(value) is bool) or
                 (key in counts and type(value) is int and 0 <= value <= 2) or
                 (key == 'stage' and value in ('ENV','RUNTIME','SETTINGS','IMPORT','BIND','STARTUP','REQUEST','SHUTDOWN')))
        if not valid or not self._enter():
            raise BindingRejected('BIND_OBSERVATION')
        try:
            if self._state == 'TERMINAL':
                self._violations += 1
                return
            if key in ('failure','cleanup_failed'):
                self.gate._r[key] = self.gate._r[key] or value
            else:
                self.gate._r[key] = value
        finally:
            self._leave()

    def _get(self, key):
        if not self._enter():
            raise BindingRejected('BIND_OBSERVATION')
        try:
            return self.gate._r[key]
        finally:
            self._leave()

    def request_active(self, value):
        if type(value) is not bool or not self._enter():
            raise BindingRejected('BIND_REQUEST_STATE')
        try:
            if (value and self._state != 'OPEN') or self._request_transition is not None:
                self._bad()
                raise BindingRejected('BIND_REQUEST_ADMISSION')
            if self.gate._active is value:
                return
            token = self._new_token('REQUEST_TRANSITION')
            self._request_transition = token
        finally:
            self._leave()
        try:
            self.gate.active(value)  # Legacy property assignment forwards to the method, outside locks.
        except BaseException:
            self.unknown_event()
            raise BindingRejected('BIND_REQUEST_UNKNOWN') from None
        if not self._enter():
            raise BindingRejected('BIND_REQUEST_UNKNOWN')
        try:
            if self._request_transition is not token or self.gate._active is not value:
                self._bad()
                raise BindingRejected('BIND_REQUEST_UNKNOWN')
            token.phase = 'RETIRED'
            self._request_transition = None
        finally:
            self._leave()

    def prepare(self, setup, storage_probe, bind_socket):
        if not self._enter():
            return False
        try:
            if self._state != 'OPEN' or self._prepare_claimed or self._operation is not None or self.gate._busy:
                self._bad()
                return False
            self._prepare_claimed = True
            token = self._new_token('SETUP')
            self._operation = token
        finally:
            self._leave()
        sock = None
        try:
            self._storage_probe = storage_probe
            self._set('storage_absent_before', self._storage_absent(storage_probe))
            if not self._get('storage_absent_before'):
                raise BindingRejected('BIND_STORAGE')
            self._set('stage','SETTINGS')
            observed = setup()
            fields = ('config_confirmed','engine_target_confirmed','repository_head_confirmed')
            if type(observed) is not dict or set(observed) != set(fields):
                raise BindingRejected('BIND_SETUP')
            for key in fields:
                self._set(key, observed[key])
            if not all(observed[key] is True for key in fields):
                raise BindingRejected('BIND_SETUP')
            self._set('stage','BIND')
            sock = bind_socket()
            endpoint = sock.getsockname()
            if type(endpoint) is not tuple or endpoint != ('127.0.0.1',8003) or type(endpoint[1]) is not int:
                raise BindingRejected('BIND_ENDPOINT')
            if not self._enter():
                return False
            try:
                if self._operation is not token or self._state != 'OPEN':
                    self._bad()
                    return False
                self._socket = sock
                self._prepared = True
                self.gate._r['socket_bound'] = True
            finally:
                self._leave()
            return True
        except BaseException:
            self._set('failure', True)
            return False
        finally:
            if self._enter():
                try:
                    if self._operation is token:
                        token.phase = 'RETIRED'
                        self._operation = None
                    else:
                        self._bad()
                finally:
                    self._leave()

    def _storage_absent(self, probe):
        try:
            value = probe()
            return (type(value) is dict and set(value) == {'root','path','plain','absent'}
                    and type(value['root']) is str and type(value['path']) is str
                    and value['root'] == str(ROOT).replace('\\','/') and value['path'] == STORAGE
                    and value['plain'] is True and value['absent'] is True)
        except BaseException:
            return False

    async def observe(self, app, uvicorn):
        if not self._enter():
            return
        try:
            if (self._state != 'OPEN' or not self._prepared or self._observe_entered
                or self._operation is not None or self._uncertain or self.gate._active or self.gate._busy):
                self._bad()
                return
            self._observe_entered = True
            sock = self._socket
        finally:
            self._leave()
        try:
            await self.legacy.observe(app, sock, self.cycle, _LifecycleRecord(self), uvicorn, _RequestState(self))
        except BaseException:
            self.unknown_event()
        finally:
            if self._enter():
                try:
                    self._observe_done = True
                finally:
                    self._leave()

    def _stopped(self):
        r = self.gate._r
        return (not self._observe_entered or (self._observe_done and all(r[key] for key in
                ('server_returned','transports_closed','lifespan_stopped','loop_idle','client_closed'))))

    def _terminal(self, reason, outcome):
        with self.control:
            if self._state != 'TERMINAL':
                self._terminal_json = json.dumps(outcome, separators=(',',':'), ensure_ascii=True)
                self._terminal_reason = reason
                self._state = 'TERMINAL'
            return json.loads(self._terminal_json)

    def finish_observation(self, dispose):
        with self.control:
            if self._state == 'TERMINAL':
                return json.loads(self._terminal_json)
            if self._state == 'CLAIMED':
                return UNKNOWN.copy()
            self._state = 'CLAIMED'  # Irreversible, before trying the gate.
        if not self._enter():
            return self._terminal('NO_VALID_SNAPSHOT', UNKNOWN)
        try:
            ready = (not self._uncertain and self._operation is None and not self.gate._active
                     and self._request_transition is None and not self.gate._busy
                     and (self._lease is None or self._lease['checked']) and self._stopped())
            if ready:
                token = self._new_token('FINALIZING')
                self._operation = token
                self._cleanup_decisions += 1
                self._dispose_result = 'RESERVED'
                self.gate._r['stage'] = 'SHUTDOWN'
        finally:
            self._leave()
        if not ready:
            return self._terminal('DEFERRED_UNKNOWN', UNKNOWN)
        def guarded_dispose():
            if not self._enter():
                raise BindingRejected('BIND_DISPOSE_UNKNOWN')
            try:
                if self._operation is not token or token.phase != 'FINALIZING' or self._dispose_entries or self._uncertain:
                    self._bad()
                    raise BindingRejected('BIND_DISPOSE_ONCE')
                self._dispose_entries += 1
                self._dispose_result = 'IN_PROGRESS'
            finally:
                self._leave()
            try:
                result = dispose()
            except BaseException:
                if self._enter():
                    try:
                        self._dispose_result = 'RAISED'
                    finally:
                        self._leave()
                raise
            if self._enter():
                try:
                    self._dispose_result = 'RETURNED'
                finally:
                    self._leave()
            return result
        try:
            cleanup_result = self.gate.outer_cleanup(guarded_dispose)
        except BaseException:
            cleanup_result = 'UNKNOWN'
            self.unknown_event()
        if not self._enter():
            return self._terminal('NO_VALID_SNAPSHOT', UNKNOWN)
        try:
            self._cleanup_result = cleanup_result if type(cleanup_result) is str else 'UNKNOWN'
            if not self._dispose_entries and self._dispose_result == 'RESERVED':
                self._dispose_result = 'DECLINED'
            safe = (self._operation is token and token.phase == 'FINALIZING' and not self._uncertain
                    and self._request_transition is None and not self.gate._active and not self.gate._busy and self._stopped()
                    and type(cleanup_result) is str
                    and cleanup_result not in ('DEFERRED_BUSY','NO_VALID_SNAPSHOT','UNKNOWN'))
            sock = self._socket if safe and not self._listener_attempts else None
            if sock is not None:
                self._listener_attempts += 1
        finally:
            self._leave()
        if not safe:
            return self._terminal('OWNERSHIP_UNKNOWN', UNKNOWN)
        if sock is not None:
            closed = False
            try:
                sock.close()
                fd = sock.fileno()
                closed = type(fd) is int and fd == -1
            except BaseException:
                pass
            if not self._enter():
                return self._terminal('NO_VALID_SNAPSHOT', UNKNOWN)
            try:
                self.gate._r['listener_closed'] = closed
                if not closed:
                    self.gate._r['failure'] = True
            finally:
                self._leave()
        absent = self._storage_absent(self._storage_probe) if self._storage_probe is not None else False
        try:
            self._set('storage_absent_after', absent)
            if not absent:
                self._set('failure', True)
        except BindingRejected:
            # The finish claim and consumed cleanup stay owned by control, even
            # when the observation cannot be recorded under the gate lock.
            return self._terminal('STORAGE_OBSERVATION_UNKNOWN', UNKNOWN)
        snapshot = self.gate.snapshot()  # The accepted lock-taking method, outside both locks.
        if snapshot is None:
            return self._terminal('NO_VALID_SNAPSHOT', UNKNOWN)
        candidate = dict(snapshot, stage='COMPLETE')
        complete = self.decisions.resolve_record(candidate, self.cycle)
        outcome = complete if complete['accepted'] else self.decisions.resolve_record(snapshot, self.cycle)
        if not self._enter():
            return self._terminal('NO_VALID_SNAPSHOT', UNKNOWN)
        try:
            if self._operation is not token or token.phase != 'FINALIZING' or self._uncertain or self.gate._r != snapshot:
                outcome = UNKNOWN.copy()
            elif complete['accepted']:
                self.gate._r['stage'] = 'COMPLETE'
            token.phase = 'RETIRED'
            self._operation = None
            self._terminal_json = json.dumps(outcome, separators=(',',':'), ensure_ascii=True)
            self._terminal_reason, self._state = 'PUBLISHED', 'TERMINAL'
            return json.loads(self._terminal_json)
        finally:
            self._leave()

    def diagnostics(self):
        with self.control:
            return dict(finish_state=self._state, reason=self._terminal_reason, cleanup_decisions=self._cleanup_decisions,
                        dispose_entries=self._dispose_entries, listener_attempts=self._listener_attempts,
                        dispose_result=self._dispose_result, cleanup_result=self._cleanup_result,
                        violations=self._violations, uncertain=self._uncertain)

class _LifecycleRecord:
    def __init__(self, binding):
        self.binding = binding
    def __getitem__(self, key):
        return self.binding._get(key)
    def __setitem__(self, key, value):
        self.binding._set(key, value)

class _RequestState:
    def __init__(self, binding):
        self.binding = binding
    @property
    def active(self):
        raise BindingRejected('BIND_WRITE_ONLY_ACTIVE')
    @active.setter
    def active(self, value):
        self.binding.request_active(value)

def bind_engine_events(engine, event_api, binding, target):
    def do_connect(dialect, record, args, params):
        return binding.connect(dialect, record, args, params, target)
    callbacks = dict(do_connect=do_connect, checkout=binding.checkout, checkin=binding.checkin,
                     before_cursor_execute=binding.before, after_cursor_execute=binding.after, handle_error=binding.error)
    for name, callback in callbacks.items():
        event_api.listen(engine, name, callback)
    return callbacks

async def bind_lifecycle(app, socket, cycle, uvicorn, binding):
    if not binding._enter():
        return
    try:
        if socket is not binding._socket or cycle != binding.cycle:
            binding._bad()
            return
    finally:
        binding._leave()
    await binding.observe(app, uvicorn)

def finish_observation(binding, dispose):
    return binding.finish_observation(dispose)
