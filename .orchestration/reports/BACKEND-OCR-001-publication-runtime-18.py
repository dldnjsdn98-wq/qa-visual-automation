"""UNAPPLIED real adapters. NEVER import in fake tests.

Prospective target backend/tools/ocr_qualification_runtime.py. All raw process
output is discarded; only closed-schema identities/counts become evidence.
"""
import hashlib
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import threading
import time
import xml.etree.ElementTree as ET
from backend.tools.ocr_qualification_core import Deadline, OwnedDatabase, GateError, require, parse_inputs, safe_result, NODE, DIGEST, PROFILE

from backend.tools.ocr_publication_session import require_live_session

_publication = None


def install_publication(session):
    global _publication
    require(_publication is None, 'PUBLICATION_REENTRY')
    _publication = require_live_session(session)


def publication():
    # The launcher AND pytest process need their own authenticated proxy to the
    # same host controller; no independently minted Linux mutation authority.
    return require_live_session(_publication)


_context = None
_inner_state = {'stage': 'NOT_STARTED', 'pytest_exit': None}

SAFE_CODES = {'FILE_TOO_LARGE', 'JOURNAL_SIZE', 'JOURNAL_EVENT', 'JOURNAL_KEYS',
    'DB_OPERATION_UNCERTAIN', 'DB_CALL_EXPIRED', 'CREATE_NAME', 'LEASE_LOST', 'FENCE_IDENTITY',
    'DROP_IDENTITY', 'ACTIVE_WRITERS', 'ENVIRONMENT', 'SECRET_MISSING', 'AMBIENT_ENV_FILE',
    'SOURCE_MANIFEST', 'SOURCE_CLOSURE', 'SOURCE_ENTRY', 'SOURCE_TYPES', 'SOURCE_PATH',
    'SOURCE_BYTES', 'MISSING_LIFECYCLE_SOURCE', 'MODEL_MANIFEST', 'MODEL_COUNT', 'MODEL_ENTRY',
    'MODEL_TYPES', 'MODEL_PATH', 'MODEL_SIZE', 'MODEL_BYTES', 'CONFIGURE_REENTRY',
    'NOT_CONFIGURED', 'PHASE_EXPIRED', 'FIXTURE_TEARDOWN_UNCERTAIN', 'LEASE_RELEASE_UNRESOLVED',
    'RESULT_CASE_COUNT', 'RESULT_NODE', 'RESULT_COUNTS', 'RESULT_PROFILE', 'RESULT_CLEANUP_TYPE',
    'MISSING_INPUT', 'INPUT_JSON', 'INPUT_KEYS', 'DEADLINE_EXPIRED',
    'DIRECTORY_DURABILITY_UNSUPPORTED', 'OUTCOME_SCHEMA', 'OUTCOME_DUPLICATE',
    'DURABLE_RESULT_COUNT', 'DURABLE_RESULT_ID', 'DURABLE_RESULT_LINKS', 'DURABLE_RESULT_STATUS',
    'DURABLE_RESULT_PROFILE', 'DURABLE_RESULT_REGIONS', 'RESULT_PROPERTIES',
    'RESULT_PROPERTY_DUPLICATE', 'RESULT_CLEANUP_FACTS', 'RESULT_OWNERSHIP', 'RESULT_PHASE_OUTCOMES'}


def error_code(exc):
    if isinstance(exc, GateError):
        return str(exc) if str(exc) in SAFE_CODES else 'GATE_REJECTED'
    if isinstance(exc, subprocess.TimeoutExpired):
        return 'INNER_PROCESS_TIMEOUT'
    if isinstance(exc, (KeyboardInterrupt, SystemExit)):
        return 'INTERRUPTED'
    if isinstance(exc, OSError):
        return 'OS_ERROR'
    if isinstance(exc, (ValueError, TypeError, ET.ParseError)):
        return 'DOCUMENT_OR_RESULT_INVALID'
    return 'UNEXPECTED_ERROR'


def strict_json(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            require(key not in result, 'DUPLICATE_DOCUMENT_KEY')
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=pairs)


def bounded_read(path, limit):
    with Path(path).open('rb') as stream:
        raw = stream.read(limit + 1)
    require(len(raw) <= limit, 'FILE_TOO_LARGE')
    return raw


def durable_json(path, value):
    # Closed-schema nonsecret values; no filesystem visibility as authority.
    return publication().publish(Path(path).name, value)


def read_published(path, limit):
    return publication().consume(Path(path).name, limit)


class Journal:
    def __init__(self, directory):
        self.directory = Path(directory)
        self.sequence = 0

    def publish(self, event, payload):
        allowed = {'PREPUBLISH', 'CREATE_INTENT', 'CREATE_CONFIRMED', 'FENCE_WRITERS_INTENT',
                   'DROP_INTENT', 'DROPPED', 'QUARANTINED'}
        require(event in allowed, 'JOURNAL_EVENT')
        if event == 'QUARANTINED':
            publication().revoke('DATABASE_QUARANTINED')  # Latch before best-effort record.
        require(set(payload).issubset({'name', 'nonce', 'server', 'role', 'oid', 'owner', 'reason'}), 'JOURNAL_KEYS')
        self.sequence += 1
        durable_json(self.directory / ('db-%03d-%s.json' % (self.sequence, event)),
                     {'event': event, 'identity': payload})


class PostgresAdapter:
    """Single dedicated approved server, one held advisory lease, no discovery.

    A timed-out operation poisons the connection permanently. In-flight outcomes
    remain uncertain; no later drop or close races the writer. The independent
    supervisor observes the owned container; after revocation a fresh stop is
    forbidden and cleanup remains UNCONFIRMED without separate exact authority.
    """
    def __init__(self, config):
        self.config = config
        self.connection = None
        self.poisoned = False
        self.lease = False
        self.until = 0

    def call(self, action, timeout):
        require(not self.poisoned and 0 < timeout <= 15, 'ADAPTER_DISABLED')
        self.until = time.monotonic() + timeout
        done, result = threading.Event(), []
        def run():
            try:
                result.append((True, action()))
            except BaseException as exc:
                state = getattr(exc, 'sqlstate', None)
                state = state if type(state) is str and re.fullmatch('[A-Z0-9]{5}', state) else None
                kind = type(exc).__name__
                kind = kind if kind in {'OperationalError', 'ProgrammingError', 'IntegrityError', 'QueryCanceled', 'LockNotAvailable'} else 'DB_ERROR'
                result.append((False, {'kind': kind, 'sqlstate': state}))
            finally:
                done.set()
        thread = threading.Thread(target=run, daemon=True)
        thread.start()
        if not done.wait(timeout) or not result or not result[0][0]:
            self.poisoned = True
            publication().revoke('DB_OPERATION_UNCERTAIN')
            detail = result[0][1] if done.is_set() and result and not result[0][0] else {'kind': 'CALL_TIMEOUT', 'sqlstate': None}
            try:
                durable_json('/evidence/db-adapter-error.json', {'status': 'DB_OPERATION_UNCERTAIN', 'detail': detail})
            except BaseException:
                pass
            raise GateError('DB_OPERATION_UNCERTAIN')
        return result[0][1]

    def sql(self, statement, params=None, fetch=False, mutation=None):
        remain = self.until - time.monotonic()
        require(not self.poisoned and remain > 0, 'DB_CALL_EXPIRED')
        publication()
        ms = max(1, int(remain * 1000))
        with self.connection.cursor() as cursor:
            cursor.execute('SELECT set_config(\'statement_timeout\', %s, false), set_config(\'lock_timeout\', %s, false)', (str(ms), str(min(ms, 5000))))
            require(time.monotonic() < self.until, 'DB_CALL_EXPIRED')
            def execute():
                require(not self.poisoned and time.monotonic() < self.until, 'DB_CALL_EXPIRED')
                cursor.execute(statement, params)
            if mutation is None:
                execute()  # Only fixed read/control SELECTs reach this branch.
            else:
                operation, identity = mutation
                publication().dispatch(operation, identity, execute)
            return cursor.fetchone() if fetch else None

    def attest(self, identity, timeout):
        def action():
            import psycopg  # Actual adapter only, absent from fake imports.
            c = self.config
            self.connection = psycopg.connect(host=c['db_host'], port=c['db_port'], dbname='postgres',
                user=c['db_role'], password=os.environ['POSTGRES_PASSWORD'],
                connect_timeout=max(1, min(5, int(timeout))), autocommit=True)
            row = self.sql('SELECT system_identifier::text FROM pg_control_system()', fetch=True)
            role = self.sql('SELECT current_user', fetch=True)
            lock = self.sql('SELECT pg_try_advisory_lock(89453716004401)', fetch=True)
            self.lease = bool(lock and lock[0])
            return row == (identity['server'],) and role == (identity['role'],) and self.lease
        return self.call(action, timeout)

    def exists(self, name, timeout):
        return self.call(lambda: self.sql('SELECT 1 FROM pg_database WHERE datname=%s', (name,), True) is not None, timeout)

    def lookup(self, name):
        row = self.sql('SELECT d.oid, pg_get_userbyid(d.datdba), shobj_description(d.oid, \'pg_database\') FROM pg_database d WHERE d.datname=%s', (name,), True)
        if row is None:
            return None
        return {'name': name, 'oid': int(row[0]), 'owner': row[1], 'nonce': row[2], 'server': self.config['db_server_id']}

    def create(self, name, timeout):
        def action():
            require(self.lease and name == 'qa_backend_test_' + self.config['nonce'], 'CREATE_NAME')
            identity = {'name': name, 'nonce': self.config['nonce'], 'server': self.config['db_server_id'], 'role': self.config['db_role']}
            self.sql('CREATE DATABASE "' + name + '" ENCODING \'UTF8\' TEMPLATE template0', mutation=('db_create', identity))
            self.sql('COMMENT ON DATABASE "' + name + '" IS \'' + self.config['nonce'] + "'", mutation=('db_comment', identity))
            return self.lookup(name)
        return self.call(action, timeout)

    def verify(self, owned, timeout):
        def action():
            require(self.lease, 'LEASE_LOST')
            server = self.sql('SELECT system_identifier::text FROM pg_control_system()', fetch=True)
            return server == (self.config['db_server_id'],) and self.lookup(owned['name']) == owned
        return self.call(action, timeout)

    def fence_writers(self, owned, timeout):
        def action():
            require(self.lease and self.lookup(owned['name']) == owned, 'FENCE_IDENTITY')
            self.sql('ALTER DATABASE "' + owned['name'] + '" ALLOW_CONNECTIONS false', mutation=('db_fence', owned))
            row = self.sql('SELECT count(*) FROM pg_stat_activity WHERE datid=%s', (owned['oid'],), True)
            return row == (0,)
        return self.call(action, timeout)

    def drop(self, owned, timeout):
        def action():
            require(self.lease and self.lookup(owned['name']) == owned, 'DROP_IDENTITY')
            row = self.sql('SELECT count(*) FROM pg_stat_activity WHERE datid=%s', (owned['oid'],), True)
            require(row == (0,), 'ACTIVE_WRITERS')
            self.sql('DROP DATABASE "' + owned['name'] + '" WITH (FORCE)', mutation=('db_drop', owned))
        return self.call(action, timeout)

    def absent(self, name, timeout):
        return not self.exists(name, timeout)

    def release(self):
        if self.connection is not None and not self.poisoned:
            # Closing a healthy connection releases the session advisory lock.
            self.call(lambda: self.connection.close(), 5)


def preflight():
    session = publication()
    raw = bounded_read('/control/inputs.json', 16384)
    config = parse_inputs(raw)
    blobs = {'inputs.json': raw}
    for name, key, limit in [('approval', 'approval_sha256', 16384),
                             ('source-manifest', 'source_manifest_sha256', 262144)]:
        blob = bounded_read('/control/' + name + '.json', limit)
        require(hashlib.sha256(blob).hexdigest() == config[key], 'PUBLICATION_DOCUMENT')
        blobs[name + '.json'] = blob
    blobs['publication.json'] = bounded_read('/control/publication.json', 16384)
    approval = strict_json(blobs['approval.json'])
    require(approval.get('publication_config_sha256') == hashlib.sha256(blobs['publication.json']).hexdigest(), 'PUBLICATION_APPROVAL')
    from backend.tools.ocr_qualification_wrapper import verify_publication
    verify_publication(config, blobs, session)
    # Binding also verifies Linux endpoint enrollment through the existing host
    # controller after container start. This never bootstraps a second owner.

    env = {'DATABASE_HOST': config['db_host'], 'DATABASE_PORT': str(config['db_port']),
           'POSTGRES_USER': config['db_role'], 'POSTGRES_DB': 'postgres',
           'STORAGE_ROOT': '/tmp/qualification/storage', 'QA_OCR_MODEL_ROOT': '/models/ocr',
           'QA_OCR_REAL_RUNTIME_TEST': '1', 'PYTEST_DISABLE_PLUGIN_AUTOLOAD': '1',
           'QA_OCR_QUALIFICATION_INPUT': '/control/inputs.json'}
    require(all(os.environ.get(k) == v for k, v in env.items()), 'ENVIRONMENT')
    require(bool(os.environ.get('POSTGRES_PASSWORD')), 'SECRET_MISSING')
    require(not Path('/app/backend/.env').exists(), 'AMBIENT_ENV_FILE')
    manifest_raw = bounded_read('/control/source-manifest.json', 262144)
    require(hashlib.sha256(manifest_raw).hexdigest() == config['source_manifest_sha256'], 'SOURCE_MANIFEST')
    manifest = strict_json(manifest_raw)
    require(type(manifest) is list and len(manifest) == 123, 'SOURCE_CLOSURE')
    seen = set()
    for item in manifest:
        require(type(item) is dict and set(item) == {'path', 'sha256'}, 'SOURCE_ENTRY')
        require(type(item['path']) is str and re.fullmatch('[0-9a-f]{64}', item['sha256']) is not None, 'SOURCE_TYPES')
        p = Path('/app') / item['path']
        require(p.resolve().is_relative_to(Path('/app')) and item['path'] not in seen, 'SOURCE_PATH')
        seen.add(item['path'])
        require(hashlib.sha256(p.read_bytes()).hexdigest() == item['sha256'], 'SOURCE_BYTES')
    for required in ['tests/backend/conftest.py', 'tests/backend/test_ocr_runtime_integration.py',
                     'backend/tools/ocr_qualification_core.py', 'backend/tools/ocr_qualification_runtime.py',
                     'backend/tools/ocr_qualification_wrapper.py', 'backend/tools/ocr_publication_policy.py',
                     'backend/tools/ocr_publication_io.py', 'backend/tools/ocr_publication_session.py']:
        require(required in seen, 'MISSING_LIFECYCLE_SOURCE')
    models_raw = bounded_read('/control/model-manifest.json', 16384)
    require(hashlib.sha256(models_raw).hexdigest() == config['model_manifest_sha256'], 'MODEL_MANIFEST')
    models = strict_json(models_raw)
    require(type(models) is list and len(models) == 6, 'MODEL_COUNT')
    model_seen = set()
    for item in models:
        require(type(item) is dict and set(item) == {'path', 'sha256', 'bytes'}, 'MODEL_ENTRY')
        require(type(item['path']) is str and type(item['bytes']) is int and item['bytes'] > 0
                and re.fullmatch('[0-9a-f]{64}', item['sha256']) is not None, 'MODEL_TYPES')
        p = Path('/models/ocr') / item['path']
        require(p.resolve().is_relative_to(Path('/models/ocr')) and item['path'] not in model_seen, 'MODEL_PATH')
        model_seen.add(item['path'])
        require(p.stat().st_size == item['bytes'], 'MODEL_SIZE')
        digest = hashlib.sha256()
        with p.open('rb') as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b''):
                digest.update(chunk)
        require(digest.hexdigest() == item['sha256'], 'MODEL_BYTES')
    return config


def configure():
    global _context
    require(_context is None, 'CONFIGURE_REENTRY')
    config = preflight()
    deadline = Deadline(time.monotonic)
    deadline.enter('setup')
    _context = {'config': config, 'deadline': deadline, 'journal': Journal('/evidence'), 'db': None, 'outcomes': {}}
    durable_json('/evidence/phase-setup.json', {'phase': 'setup'})


def phase(name):
    require(_context is not None, 'NOT_CONFIGURED')
    if _context['deadline'].phase == name:
        _context['deadline'].remaining()
        return  # Hook/finalizer overlap never extends a phase budget.
    try:
        _context['deadline'].remaining()
    except GateError:
        publication().revoke('PHASE_EXPIRED')
        durable_json('/evidence/phase-expired.json', {'status': 'PHASE_EXPIRED'})
        require(name == 'teardown', 'PHASE_EXPIRED')
    _context['deadline'].enter(name)
    durable_json('/evidence/phase-' + name + '.json', {'phase': name})


def report_outcome(when, outcome, duration):
    require(when in {'setup', 'call', 'teardown'} and outcome in {'passed', 'failed', 'skipped'}
            and type(duration) in {int, float} and math.isfinite(duration) and 0 <= duration <= 600, 'OUTCOME_SCHEMA')
    require(when not in _context['outcomes'], 'OUTCOME_DUPLICATE')
    _context['outcomes'][when] = outcome
    durable_json('/evidence/pytest-' + when + '.json', {'phase': when, 'outcome': outcome,
                                                     'duration_seconds': duration})


def capture_durable_results(engine, owned):
    require(_context['db'].adapter.verify(owned, _context['deadline'].control_timeout()), 'RESULT_OWNERSHIP')
    query = """SELECT r.id::text, o.id::text, v.id::text,
        r.status, r.stage, j.state, j.stage,
        r.ocr_result_id::text, r.verification_result_id::text, v.ocr_result_id::text,
        o.profile_digest, o.region_count,
        (SELECT count(*) FROM ocr_regions rg WHERE rg.result_id=o.id),
        v.verification_status, v.evaluation_reason,
        o.runtime_manifest->>'profile_id', jsonb_array_length(o.runtime_manifest->'native_packages')
        FROM verification_runs r LEFT JOIN verification_jobs j ON j.run_id=r.id
        LEFT JOIN ocr_results o ON o.run_id=r.id
        LEFT JOIN verification_results v ON v.run_id=r.id LIMIT 2"""
    with engine.connect() as connection:
        limit_ms = max(1, int(_context['deadline'].control_timeout() * 1000))
        connection.exec_driver_sql('SET LOCAL statement_timeout = ' + str(limit_ms))
        rows = connection.exec_driver_sql(query).fetchall()
    require(len(rows) == 1, 'DURABLE_RESULT_COUNT')
    r = rows[0]
    for value in [r[0], r[1], r[2]]:
        require(type(value) is str and re.fullmatch('[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}', value), 'DURABLE_RESULT_ID')
    require((r[7], r[8], r[9]) == (r[1], r[2], r[1]), 'DURABLE_RESULT_LINKS')
    require(tuple(r[3:7]) == ('SUCCEEDED', 'COMPLETE', 'SUCCEEDED', 'COMPLETE')
            and tuple(r[13:15]) == ('UNVERIFIED', 'NO_EXPECTATIONS'), 'DURABLE_RESULT_STATUS')
    require(r[10] == DIGEST and r[15] == PROFILE and r[16] == 3, 'DURABLE_RESULT_PROFILE')
    require(type(r[11]) is int and type(r[12]) is int and 0 < r[11] == r[12] <= 1000, 'DURABLE_RESULT_REGIONS')
    _context['deadline'].remaining()
    durable_json('/evidence/durable-results.json', {'database_identity': owned,
                 'run_id': r[0], 'ocr_result_id': r[1], 'verification_result_id': r[2],
                 'links_match': True, 'run_status': 'SUCCEEDED', 'job_status': 'SUCCEEDED',
                 'stage': 'COMPLETE', 'verification_status': 'UNVERIFIED', 'evaluation_reason': 'NO_EXPECTATIONS',
                 'region_count': r[11], 'native_package_count': 3, 'profile_id': PROFILE, 'profile_digest': DIGEST})


def database_scope(migrate, create_engine, get_settings):
    require(_context is not None, 'NOT_CONFIGURED')
    c = _context['config']
    adapter = PostgresAdapter(c)
    db = OwnedDatabase(adapter, _context['journal'], _context['deadline'],
         {'name': 'qa_backend_test_' + c['nonce'], 'nonce': c['nonce'], 'server': c['db_server_id'], 'role': c['db_role']})
    _context['db'] = db
    engine = None
    original_error = False
    try:
        owned = db.begin()
        url = get_settings().database_url.set(database=owned['name'])
        engine = create_engine(url, isolation_level='REPEATABLE READ',
                 connect_args={'client_encoding': 'utf8', 'connect_timeout': 5,
                               'options': '-c statement_timeout=15000 -c lock_timeout=5000'})
        publication().dispatch('db_migrate', owned, lambda: migrate(engine))
        _context['deadline'].remaining()
        yield engine
    except BaseException as exc:
        original_error = True
        try:
            durable_json('/evidence/fixture-error.json', {'error_code': error_code(exc),
                         'phase': _context['deadline'].phase, 'ownership_state': db.state})
        except BaseException:
            pass
        raise
    finally:
        # Protected CREATE and setup. Never drop merely because a name exists.
        try:
            if _context['deadline'].phase != 'teardown':
                phase('teardown')
            if engine is not None:
                if _context['outcomes'].get('call') == 'passed' and db.state == 'OWNED':
                    capture_durable_results(engine, db.owned)
                engine.dispose()
            if db.state == 'OWNED':
                db.finish()
        except BaseException:
            try:
                db.quarantine('FIXTURE_TEARDOWN_UNCERTAIN')
            except GateError:
                pass
            if not original_error:
                raise GateError('FIXTURE_TEARDOWN_UNCERTAIN') from None
        finally:
            try:
                db.release()
            except BaseException:
                try:
                    durable_json('/evidence/lease-release-unresolved.json', {'status': 'LEASE_RELEASE_UNRESOLVED'})
                except BaseException:
                    pass
                if not original_error:
                    raise GateError('LEASE_RELEASE_UNRESOLVED') from None


def inner_main():
    # Parent watchdog externally bounds setup/body/teardown. No raw logs exported.
    _inner_state['stage'] = 'PREFLIGHT'
    config = preflight()
    argv = [sys.executable, '-B', '-m', 'pytest', '-p', 'no:cacheprovider', '-o', 'addopts=',
            '-o', 'junit_family=legacy', '--tb=no', NODE,
            '--basetemp=/tmp/qualification/pytest', '--junitxml=/tmp/qualification-result.xml']
    _inner_state['stage'] = 'PYTEST'
    result = subprocess.run(argv, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=480)
    _inner_state['pytest_exit'] = int(result.returncode)
    _inner_state['stage'] = 'PARSE_XML'
    raw = bounded_read('/tmp/qualification-result.xml', 4 * 1024 * 1024)
    doc = ET.fromstring(raw)
    cases = list(doc.iter('testcase'))
    require(len(cases) == 1, 'RESULT_CASE_COUNT')
    case = cases[0]
    require(case.get('name') == NODE.split('::')[1], 'RESULT_NODE')
    _inner_state['stage'] = 'VALIDATE_FACTS'
    props = {}
    for p in case.iter('property'):
        name, value = p.get('name'), p.get('value')
        props.setdefault(name, []).append(value)
    required = {'isolated_database_name': 2, 'profile_digest': 2, 'qualification_profile_id': 1,
                'attempt_child_pid': 1, 'attempt_child_exitcode': 1, 'attempt_child_alive_after_cleanup': 1,
                'receiver_alive_after_cleanup': 1, 'runner_quarantined': 1,
                'observed_runner_elapsed_seconds': 1, 'containment_elapsed_seconds': 1,
                'ocr_worker_sha256': 1, 'ocr_source_sha256': 1}
    normalized = {}
    for key, multiplicity in required.items():
        values = props.get(key, [])
        # The pinned existing node emits DB/digest twice intentionally. Only
        # that exact multiplicity with equal values is accepted; no overwrite.
        require(len(values) == multiplicity and all(v == values[0] for v in values), 'RESULT_PROPERTY_DUPLICATE')
        normalized[key] = values[0]
    require(normalized['isolated_database_name'] == 'qa_backend_test_' + config['nonce']
            and normalized['profile_digest'] == DIGEST and normalized['qualification_profile_id'] == PROFILE, 'RESULT_PROPERTIES')
    for key in ['attempt_child_alive_after_cleanup', 'receiver_alive_after_cleanup', 'runner_quarantined']:
        require(normalized[key] == 'False', 'RESULT_CLEANUP_FACTS')
    pid, child_exit = normalized['attempt_child_pid'], normalized['attempt_child_exitcode']
    require(re.fullmatch('[0-9]{1,10}', pid) and 0 < int(pid) <= 2147483647
            and re.fullmatch('-?[0-9]{1,10}', child_exit) and -2147483648 <= int(child_exit) <= 2147483647, 'RESULT_CLEANUP_FACTS')
    timings = {}
    for key in ['observed_runner_elapsed_seconds', 'containment_elapsed_seconds']:
        value = normalized[key]
        require(type(value) is str and len(value) <= 32, 'RESULT_PROPERTIES')
        number = float(value)
        require(math.isfinite(number) and 0 <= number <= 600, 'RESULT_PROPERTIES')
        timings[key] = number
    source_pins = {x['path']: x['sha256'] for x in strict_json(bounded_read('/control/source-manifest.json', 262144))}
    for key, path in [('ocr_worker_sha256', 'backend/app/workers/ocr.py'), ('ocr_source_sha256', 'backend/app/workers/ocr_source.py')]:
        require(normalized[key] == source_pins[path], 'RESULT_PROPERTIES')
    confirmed_files = publication().names(prefix='db-', suffix='-CREATE_CONFIRMED.json')
    require(len(confirmed_files) == 1, 'RESULT_OWNERSHIP')
    owned = read_published(confirmed_files[0], 16384)['identity']
    require(owned['name'] == normalized['isolated_database_name'] and owned['nonce'] == config['nonce']
            and owned['server'] == config['db_server_id'] and owned['owner'] == config['db_role'], 'RESULT_OWNERSHIP')
    durable = read_published('/evidence/durable-results.json', 16384)
    require(set(durable) == {'database_identity', 'run_id', 'ocr_result_id', 'verification_result_id',
            'links_match', 'run_status', 'job_status', 'stage', 'verification_status', 'evaluation_reason',
            'region_count', 'native_package_count', 'profile_id', 'profile_digest'}, 'RESULT_PROPERTIES')
    require(durable['database_identity'] == owned and durable['profile_digest'] == DIGEST, 'RESULT_OWNERSHIP')
    outcomes = {}
    for when in ['setup', 'call', 'teardown']:
        event = read_published('/evidence/pytest-' + when + '.json', 1024)
        require(set(event) == {'phase', 'outcome', 'duration_seconds'} and event['phase'] == when
                and event['outcome'] == 'passed', 'RESULT_PHASE_OUTCOMES')
        outcomes[when] = event
    cleanup_files = publication().names(prefix='db-', suffix='-DROPPED.json')
    clean = (len(cleanup_files) == 1 and not publication().names(prefix='db-', suffix='-QUARANTINED.json')
             and 'lease-release-unresolved.json' not in publication().names()
             and 'phase-expired.json' not in publication().names())
    require(clean and read_published(cleanup_files[0], 16384)['identity'] == owned, 'RESULT_OWNERSHIP')
    safe = safe_result(1, len(case.findall('failure')), len(case.findall('error')),
                       len(case.findall('skipped')), normalized['profile_digest'], clean)
    safe['pytest_exit'] = int(result.returncode)
    safe['launcher_exit'] = 0 if result.returncode == 0 and safe['status'] == 'PASS_SCOPED_REALRUNNER' else 1
    safe['facts'] = {'database_identity': owned, 'child_pid': int(pid), 'child_exit': int(child_exit),
                     'child_alive': False, 'receiver_alive': False, 'runner_quarantined': False,
                     'timings': timings, 'ocr_worker_sha256': normalized['ocr_worker_sha256'],
                     'ocr_source_sha256': normalized['ocr_source_sha256'], 'durable': durable, 'pytest_phases': outcomes}
    _inner_state['stage'] = 'PUBLISH_RESULT'
    durable_json('/evidence/result.json', safe)
    return safe['launcher_exit']


if __name__ == '__main__':
    try:
        exit_code = inner_main()
    except BaseException as exc:
        # Includes subprocess timeouts; emit no raw message, SQL, XML or traceback.
        try:
            durable_json('/evidence/inner-unresolved.json', {'status': 'INNER_UNRESOLVED',
                         'error_code': error_code(exc), 'pytest_exit': _inner_state['pytest_exit'],
                         'launcher_exit': 2, 'processing_stage': _inner_state['stage'], 'cleanup': 'UNCONFIRMED'})
        except BaseException:
            pass
        exit_code = 2
    sys.exit(exit_code)
