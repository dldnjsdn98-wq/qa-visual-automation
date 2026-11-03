"""Inert diagnostic seams. No application, driver, credential or runtime entry point."""
import json
import threading

HEAD = '0004_phase3_ocr_verification'
DB_RUN = 'c85d2ff4075a401a99823b6cd657459e'
BOOLS = ('config_confirmed','engine_target_confirmed','repository_head_confirmed','socket_bound',
 'lifespan_started','startup_confirmed','identity_confirmed','readonly_confirmed','password_used','head_confirmed',
 'response_received','status_ok','body_ok','request_id_ok','client_closed','lifespan_stopped','server_returned',
 'transports_closed','listener_closed','loop_idle','connection_checked_in','connection_closed','engine_disposed',
 'storage_absent_before','storage_absent_after','startup_timed_out','request_timed_out','shutdown_timed_out',
 'forced_cancel','cleanup_failed','failure')
COUNTS = ('request_attempts','accepted_ready_calls','http_scopes_seen','rejected_scopes','connect_attempts',
 'physical_connections','identity_queries','sa_statements')
STRINGS = ('cycle','db_run','mode','stage','target','endpoint','expected_head')
ENUMS = {
 'db_phase': ('NOT_ENTERED','GATE','DBAPI_CALL','HANDLE','AUTH','IDENTITY','HANDOFF','MANAGED','SQL'),
 'db_failure': ('NONE','TARGET_REJECTED','GATE_INACTIVE','GATE_DUPLICATE','DBAPI_RAISED','AUTH_REJECTED',
  'AUTH_RAISED','IDENTITY_REJECTED','IDENTITY_RAISED','HANDOFF_RAISED','SQL_RAISED','CLOSE_RAISED','OBSERVATION_UNKNOWN'),
 'db_close': ('NOT_ATTEMPTED','NO_HANDLE_UNKNOWN','DEFERRED_BUSY','IN_PROGRESS','CLOSED_OBSERVED',
  'RETURNED_OPEN','RAISED','OBSERVATION_ERROR'),
 'db_completion': ('NO_CALLBACK_ENTERED','UNKNOWN','OWNED_HANDLE_CLOSED')}
KEYS = {'protocol_version', *STRINGS, *BOOLS, *COUNTS, *ENUMS, 'dbapi_calls','close_attempts'}
STAGES = ('ENV','RUNTIME','BIND','SETTINGS','IMPORT','STARTUP','REQUEST','SHUTDOWN','COMPLETE')
IDENTITY_QUERY = ("SELECT current_database(), current_user, inet_server_port(), "
 "current_setting('transaction_read_only') = 'on', "
 "current_setting('default_transaction_read_only') = 'on', "
 "current_setting('statement_timeout') = '2s', current_setting('lock_timeout') = '1s', "
 "(SELECT array_agg(version_num ORDER BY version_num) FROM public.alembic_version)")

def is_cycle(value):
    return type(value) is str and len(value) == 32 and all(c in '0123456789abcdef' for c in value)

def new_record(cycle):
    if not is_cycle(cycle):
        raise ValueError('DIAG_RECORD')
    r = dict(protocol_version=2, cycle=cycle, db_run=DB_RUN, mode='REAL', stage='ENV',
             target='ISOLATED_5434', endpoint='LOOPBACK_READY_8003', expected_head=HEAD)
    r.update({k: False for k in BOOLS})
    r.update({k: 0 for k in COUNTS})
    r.update(db_phase='NOT_ENTERED', db_failure='NONE', dbapi_calls=0, close_attempts=0,
             db_close='NOT_ATTEMPTED', db_completion='NO_CALLBACK_ENTERED')
    return r

def valid_record(r, cycle):
    if type(r) is not dict or set(r) != KEYS or not is_cycle(cycle):
        return False
    if type(r['protocol_version']) is not int or r['protocol_version'] != 2:
        return False
    if any(type(r[k]) is not str for k in STRINGS):
        return False
    if (r['cycle'] != cycle or r['db_run'] != DB_RUN or r['mode'] != 'REAL'
        or r['stage'] not in STAGES or r['target'] != 'ISOLATED_5434'
        or r['endpoint'] != 'LOOPBACK_READY_8003' or r['expected_head'] != HEAD):
        return False
    if any(type(r[k]) is not bool for k in BOOLS):
        return False
    if any(type(r[k]) is not int or not 0 <= r[k] <= 64 for k in COUNTS):
        return False
    if any(type(r[k]) is not str or r[k] not in values for k, values in ENUMS.items()):
        return False
    if any(type(r[k]) is not int or r[k] not in (0, 1) for k in ('dbapi_calls','close_attempts')):
        return False
    calls, physical, closes = r['dbapi_calls'], r['physical_connections'], r['close_attempts']
    if physical > calls or calls > r['connect_attempts'] or r['connect_attempts'] > 2:
        return False
    if r['db_phase'] in ('NOT_ENTERED','GATE') and calls:
        return False
    if r['db_phase'] == 'DBAPI_CALL' and calls != 1:
        return False
    if r['db_phase'] in ('HANDLE','AUTH','IDENTITY','HANDOFF','MANAGED','SQL') and physical != 1:
        return False
    if (r['identity_queries'] > 1 or (r['identity_queries'] and (physical != 1 or not r['password_used']))
        or (r['sa_statements'] and (not r['identity_confirmed'] or physical != 1))):
        return False
    if closes and physical != 1:
        return False
    if r['db_close'] in ('IN_PROGRESS','RETURNED_OPEN','RAISED','OBSERVATION_ERROR') and closes != 1:
        return False
    if r['db_close'] == 'CLOSED_OBSERVED':
        if physical != 1 or not r['connection_closed'] or r['db_completion'] != 'OWNED_HANDLE_CLOSED':
            return False
    elif r['connection_closed']:
        return False
    if r['db_completion'] == 'OWNED_HANDLE_CLOSED' and r['db_close'] != 'CLOSED_OBSERVED':
        return False
    if r['db_completion'] == 'NO_CALLBACK_ENTERED' and (calls or physical):
        return False
    if r['db_close'] == 'NO_HANDLE_UNKNOWN' and (calls != 1 or physical):
        return False
    if r['db_failure'] != 'NONE' and not r['failure']:
        return False
    return True

def resolve_record(r, cycle):
    unknown = dict(accepted=False, lifecycle_complete=False, health_observation='UNKNOWN', child=None)
    if not valid_record(r, cycle):
        return unknown
    response = all(r[k] for k in ('response_received','status_ok','body_ok','request_id_ok'))
    health = 'PASS' if response else ('UNKNOWN' if r['request_timed_out'] else ('FAIL' if r['response_received'] else 'NOT_ATTEMPTED'))
    lifecycle = (all(r[k] for k in BOOLS[14:23]) and
                 not any(r[k] for k in ('shutdown_timed_out','forced_cancel','cleanup_failed')) and
                 r['db_completion'] == 'OWNED_HANDLE_CLOSED')
    ok = (r['stage'] == 'COMPLETE' and all(r[k] for k in BOOLS[:25]) and not any(r[k] for k in BOOLS[25:])
          and tuple(r[k] for k in COUNTS[:7]) == (1,1,1,0,1,1,1) and 2 <= r['sa_statements'] <= 32
          and r['dbapi_calls'] == 1 and r['db_failure'] == 'NONE'
          and r['db_close'] == 'CLOSED_OBSERVED' and r['db_completion'] == 'OWNED_HANDLE_CLOSED')
    return dict(accepted=ok, lifecycle_complete=lifecycle, health_observation=health, child=r.copy())

def parse_reply(text, cycle):
    def unique(pairs):
        out = {}
        for key, value in pairs:
            if key in out:
                raise ValueError('DIAG_PROTOCOL')
            out[key] = value
        return out
    try:
        if type(text) is not str or len(text.encode('utf8')) > 4096:
            return resolve_record(None, cycle)
        r = json.loads(text, object_pairs_hook=unique)
        return resolve_record(r, cycle)
    except BaseException:
        return resolve_record(None, cycle)

def predecessor_safe(previous):
    """The existing check49 close conjunct and prerequisite semantics, no new diagnostic escape."""
    try:
        return (previous['wrapper_exit'] != 0 and previous['process']['parent_exit_confirmed'] is True
                and previous['process']['streams_drained'] is True and previous['child'] is not None
                and not (previous['child']['connect_attempts'] > 0
                         and previous['child']['connection_closed'] is not True))
    except BaseException:
        return False

def resolve_transport(reply, cycle):
    unknown = resolve_record(None, cycle)
    try:
        p = reply['record']
        if (type(p['attempted']) is not int or p['attempted'] != 1 or p['started'] is not True
            or p['parent_exit_confirmed'] is not True or p['streams_drained'] is not True
            or any(p[k] is not False for k in ('failed','timed_out','output_limit','cleanup_failed'))
            or type(p['native_exit']) is not int or p['native_exit'] not in (0,2)
            or reply['stderr'] != '' or type(reply['stderr']) is not str):
            return unknown
        result = parse_reply(reply['stdout'], cycle)
        if result['child'] is None or p['native_exit'] != (0 if result['accepted'] else 2):
            return unknown
        return result
    except BaseException:
        return unknown

class Rejected(RuntimeError):
    pass

class ConnectionGate:
    def __init__(self, cycle, lock=None):
        self.lock = threading.Lock() if lock is None else lock
        self._r = new_record(cycle)
        self._active = self._busy = self._managed = False
        self._raw = self._owner = None

    def _fail(self, code):
        if self._r['db_failure'] == 'NONE':
            self._r['db_failure'] = code
        self._r['failure'] = True

    def mark(self, **values):
        # For the enclosing harness's non-DB observations; never accept DB counter/latch mutations.
        allowed = set(BOOLS) - {'identity_confirmed','readonly_confirmed','password_used','head_confirmed',
                               'connection_checked_in','connection_closed','engine_disposed','failure'}
        allowed |= {'stage','request_attempts','accepted_ready_calls','http_scopes_seen','rejected_scopes'}
        if not set(values) <= allowed:
            raise ValueError('DIAG_MARK')
        with self.lock:
            self._r.update(values)

    def active(self, value):
        if type(value) is not bool:
            raise ValueError('DIAG_ACTIVE')
        with self.lock:
            self._active = value

    def reject_target(self):
        with self.lock:
            self._fail('TARGET_REJECTED')
        raise Rejected('DIAG_REJECTED')

    def snapshot(self):
        if not self.lock.acquire(False):
            return None  # No stale/default authoritative counters or unlocked latch writes.
        try:
            r = self._r.copy()
            if self._active or self._busy:
                r['db_completion'] = 'UNKNOWN'
                # A prior closed observation remains shared history, not current settled completion.
                if r['db_close'] == 'CLOSED_OBSERVED':
                    r['connection_closed'] = False
                    r['db_close'] = 'DEFERRED_BUSY'
            return r
        finally:
            self.lock.release()

    def wire(self):
        r = self.snapshot()
        if r is None:
            return ''  # Parent maps no valid record to childnull/UNKNOWN.
        text = json.dumps(r, separators=(',',':'), ensure_ascii=True)
        return text if len(text.encode('utf8')) <= 4096 else ''

    def _open(self, connector, owner):
        with self.lock:
            self._r['connect_attempts'] = min(2, self._r['connect_attempts'] + 1)
            if not self._r['dbapi_calls']:
                self._r['db_phase'] = 'GATE'
            if not self._active:
                self._fail('GATE_INACTIVE')
                raise Rejected('DIAG_REJECTED')
            if self._r['connect_attempts'] != 1:
                self._fail('GATE_DUPLICATE')
                raise Rejected('DIAG_REJECTED')
            self._owner = owner
            self._busy = True
            self._r.update(dbapi_calls=1, db_phase='DBAPI_CALL', db_completion='UNKNOWN')
        try:
            raw = connector()
        except BaseException:
            with self.lock:
                self._fail('DBAPI_RAISED')
                self._r['db_close'] = 'NO_HANDLE_UNKNOWN'
                self._busy = False
            raise
        with self.lock:
            if raw is None:
                self._fail('OBSERVATION_UNKNOWN')
                self._busy = False
                self._r['db_close'] = 'NO_HANDLE_UNKNOWN'
                raise Rejected('DIAG_REJECTED')
            self._raw = raw
            self._r.update(physical_connections=1, db_phase='HANDLE')
        return raw

    def _verify(self, raw):
        with self.lock:
            self._r['db_phase'] = 'AUTH'
        try:
            ok = (type(raw.info.hostaddr) is str and raw.info.hostaddr == '127.0.0.1'
                  and type(raw.info.port) is int and raw.info.port == 5434 and raw.pgconn.used_password is True)
        except BaseException:
            with self.lock:
                self._fail('AUTH_RAISED')
            raise
        if not ok:
            with self.lock:
                self._fail('AUTH_REJECTED')
            raise Rejected('DIAG_REJECTED')
        with self.lock:
            self._r.update(password_used=True, db_phase='IDENTITY')
        try:
            with raw.cursor() as cursor:
                with self.lock:
                    self._r['identity_queries'] += 1
                cursor.execute(IDENTITY_QUERY)
                row = cursor.fetchone()
        except BaseException:
            with self.lock:
                self._fail('IDENTITY_RAISED')
            raise
        if (type(row) is not tuple or len(row) != 8 or type(row[0]) is not str or type(row[1]) is not str
            or type(row[2]) is not int or any(type(v) is not bool for v in row[3:7])
            or type(row[7]) is not list or any(type(v) is not str for v in row[7])
            or row != ('qa_visual_proto_isolated','qa_visual',5432,True,True,True,True,[HEAD])):
            with self.lock:
                self._fail('IDENTITY_REJECTED')
            raise Rejected('DIAG_REJECTED')
        with self.lock:
            self._r.update(identity_confirmed=True, readonly_confirmed=True, head_confirmed=True)

    def _owner_close(self, owner):
        with self.lock:
            if self._owner is not owner or self._raw is None or self._managed or self._r['close_attempts']:
                return False
            raw = self._raw
            self._busy = True
            self._r.update(close_attempts=1, db_close='IN_PROGRESS', db_completion='UNKNOWN')
        outcome = 'RAISED'
        try:
            raw.close()
            outcome = 'OBSERVATION_ERROR'
            closed = raw.closed is True
            outcome = 'CLOSED_OBSERVED' if closed else 'RETURNED_OPEN'
        except BaseException:
            pass
        with self.lock:
            self._r['db_close'] = outcome
            if outcome == 'CLOSED_OBSERVED':
                self._r.update(connection_closed=True, db_completion='OWNED_HANDLE_CLOSED')
            else:
                self._r['cleanup_failed'] = True
                self._fail('CLOSE_RAISED')
            self._busy = False
        return outcome == 'CLOSED_OBSERVED'

    def connect(self, connector, handoff=None):
        owner = object()
        try:
            raw = self._open(connector, owner)
            self._verify(raw)
            with self.lock:
                self._r['db_phase'] = 'HANDOFF'
            try:
                if handoff is None:
                    raw.autocommit = False
                else:
                    handoff(raw)
            except BaseException:
                with self.lock:
                    self._fail('HANDOFF_RAISED')
                raise
            with self.lock:
                self._managed = True
                self._busy = False
                self._r['db_phase'] = 'MANAGED'
            return raw
        except BaseException:
            self._owner_close(owner)
            raise

    def checked_in(self, raw):
        with self.lock:
            if raw is not self._raw or not self._managed or self._busy:
                self._fail('OBSERVATION_UNKNOWN')
                return False
            self._r['connection_checked_in'] = True
            return True

    def sql(self, raw, many=False, allowed=True):
        with self.lock:
            self._r['sa_statements'] = min(33, self._r['sa_statements'] + 1)
            self._r['db_phase'] = 'SQL'
            if raw is not self._raw or not self._active or self._busy or many or not allowed or self._r['sa_statements'] > 32:
                self._fail('SQL_RAISED')
                raise Rejected('DIAG_REJECTED')
            self._busy = True

    def sql_finished(self, failed=False):
        with self.lock:
            if failed:
                self._fail('SQL_RAISED')
            self._busy = False

    def outer_cleanup(self, dispose):
        if not self.lock.acquire(False):
            return 'NO_VALID_SNAPSHOT'
        try:
            if self._active or self._busy:
                return 'DEFERRED_BUSY'
            if self._raw is None:
                return 'NO_HANDLE_UNKNOWN' if self._r['dbapi_calls'] else 'NO_CALLBACK_ENTERED'
            if self._r['close_attempts']:
                return self._r['db_close']  # No speculative second close/dispose.
            if not self._managed or not self._r['connection_checked_in']:
                return 'DEFERRED_BUSY'
            raw = self._raw
            self._busy = True
        finally:
            self.lock.release()
        disposed = closed = False
        try:
            dispose()
            disposed = True
            closed = raw.closed is True
        except BaseException:
            pass
        with self.lock:
            self._r['engine_disposed'] = disposed
            self._r['connection_closed'] = closed
            self._r['db_close'] = 'CLOSED_OBSERVED' if closed else 'OBSERVATION_ERROR'
            self._r['db_completion'] = 'OWNED_HANDLE_CLOSED' if closed else 'UNKNOWN'
            if not closed:
                # No explicit close was invoked; keep its outcome separate from disposal failure.
                self._r['db_close'] = 'NOT_ATTEMPTED'
                self._r['cleanup_failed'] = True
                self._fail('CLOSE_RAISED')
            self._busy = False
            outcome = self._r['db_close']
        return outcome
