"""UNAPPLIED bounded, independently owned qualification supervisor proposal.

Future target backend/tools/ocr_qualification_wrapper.py. Not imported or run in
fake checks. Execution needs applied reviewed code, new image and real approvals.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import threading
import time
from backend.tools.ocr_qualification_core import Deadline, GateError, require, parse_inputs, DIGEST, PROFILE

from backend.tools.ocr_publication_session import require_live_session, canonical

_publication = None


def publication():
    return require_live_session(_publication)


def logical(path):
    # Only a logical leaf is passed to the qualified catalog; never a disk scan.
    return Path(path).name


def verify_publication(c, blobs, session):
    raw = blobs['publication.json']
    p = strict_json(raw)
    keys = {'schema_version', 'capability', 'run', 'controller', 'adapter_sha256',
            'bridge_identity', 'ipc_identity', 'qualification_sha256',
            'bootstrap_sha256', 'executor_sha256', 'endpoints', 'anchor'}
    require(type(p) is dict and set(p) == keys and type(p['schema_version']) is int
            and p['schema_version'] == 18 and p['capability'] == 'PROCESS_INTERRUPTION', 'PUBLICATION_CONFIG')
    require(p['run'] == c['nonce'] and type(p['controller']) is str
            and re.fullmatch('[a-zA-Z0-9_-]{1,96}', p['controller']), 'PUBLICATION_IDENTITY')
    for key in ['adapter_sha256', 'qualification_sha256', 'bootstrap_sha256', 'executor_sha256']:
        require(type(p[key]) is str and re.fullmatch('[0-9a-f]{64}', p[key]), 'PUBLICATION_UNKNOWN')
    require(all(type(p[k]) is str and 0 < len(p[k]) <= 512 for k in ['bridge_identity', 'ipc_identity']), 'PUBLICATION_UNKNOWN')
    require(type(p['endpoints']) is list and len(p['endpoints']) == 2, 'PUBLICATION_ENDPOINTS')
    for e in p['endpoints']:
        require(type(e) is dict and set(e) == {'name', 'backend', 'store_identity', 'volume_identity', 'rights_identity'}
                and all(type(v) is str and 0 < len(v) <= 512 for v in e.values()), 'PUBLICATION_ENDPOINTS')
    require({e['backend'] for e in p['endpoints']} == {'windows', 'linux'}
            and len({e['name'] for e in p['endpoints']}) == 2, 'PUBLICATION_ENDPOINTS')
    require(type(p['anchor']) is dict and set(p['anchor']) == {'name', 'sha256'}
            and type(p['anchor']['name']) is str and re.fullmatch('[a-zA-Z0-9_-]{1,96}', p['anchor']['name'])
            and type(p['anchor']['sha256']) is str and re.fullmatch('[0-9a-f]{64}', p['anchor']['sha256']), 'PUBLICATION_ANCHOR')
    paths = {'backend/tools/ocr_publication_' + name + '.py' for name in ['policy', 'io', 'session']}
    entries = [e for e in strict_json(blobs['source-manifest.json']) if e['path'] in paths]
    require(len(entries) == 3 and {e['path'] for e in entries} == paths, 'PUBLICATION_SOURCES')
    require(hashlib.sha256(canonical(sorted(entries, key=lambda e: e['path']))).hexdigest() == p['adapter_sha256'], 'PUBLICATION_ADAPTER')
    binding = {k: p[k] for k in ['run', 'controller', 'adapter_sha256', 'bridge_identity',
                               'ipc_identity', 'qualification_sha256', 'capability']}
    binding['approval_sha256'] = c['approval_sha256']
    require(session.binding == binding, 'PUBLICATION_BINDING')
    require(session.config == p, 'PUBLICATION_CONFIG_BINDING')
    require_live_session(session)  # Launcher bound/qualified config exactly once.
    return p


SAFE_CODES = {'INPUT_FILE_SIZE', 'RECORD_SIZE', 'DUPLICATE_DOCUMENT_KEY', 'DOCUMENT_DIGEST',
    'APPROVAL_SCOPE', 'ARCHITECT_SCOPE', 'SECRET_MISSING', 'DOCKER_BINARY', 'MODEL_MOUNT',
    'FRESH_EVIDENCE', 'MOUNT_OVERLAP', 'CONTROL_TIMEOUT_UNCERTAIN', 'CONTROL_OUTPUT_UNCERTAIN',
    'CONTAINER_INSPECT', 'INSPECT_FIELDS', 'INSPECT_TYPES', 'CONTAINER_IDENTITY',
    'CONTAINER_REPLACED', 'CONTAINER_ID', 'WATCHDOG_UNPUBLISHED', 'WATCHDOG_IDENTITY',
    'IMAGE_IDENTITY', 'CONTAINER_PREEXISTING_OR_UNKNOWN', 'CREATE_REPLY_UNCERTAIN',
    'START_UNCERTAIN', 'TEST_OR_CLEANUP_UNRESOLVED', 'REMOVE_UNCERTAIN', 'STOP_UNCONFIRMED',
    'PHASE_REENTRY', 'PHASE_ORDER', 'ABSOLUTE_EXPIRED', 'SETUP_EXPIRED', 'DEADLINE_EXPIRED',
    'RESOURCE_ATTESTATION', 'MOUNT_ATTESTATION', 'NOT_NEVER_STARTED', 'IMAGE_PLATFORM',
    'DIRECTORY_DURABILITY_UNSUPPORTED', 'CREATE_ID_FORMAT', 'PHASE_PUBLICATION'}


def error_code(exc):
    if isinstance(exc, GateError):
        return str(exc) if str(exc) in SAFE_CODES else 'GATE_REJECTED'
    if isinstance(exc, (KeyboardInterrupt, SystemExit)):
        return 'INTERRUPTED'
    if isinstance(exc, OSError):
        return 'OS_ERROR'
    if isinstance(exc, (ValueError, TypeError)):
        return 'DOCUMENT_OR_TYPE_INVALID'
    return 'UNEXPECTED_ERROR'


def read_bytes(path, limit):
    with Path(path).open('rb') as stream:
        raw = stream.read(limit + 1)
    require(len(raw) <= limit, 'INPUT_FILE_SIZE')
    return raw


def record(path, data):
    return publication().publish(logical(path), data)


def strict_json(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            require(key not in result, 'DUPLICATE_DOCUMENT_KEY')
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=pairs)


def read_published(path, limit):
    return publication().consume(logical(path), limit)


def verify_bundle(args):
    raw = read_bytes(args.inputs, 16384)
    c = parse_inputs(raw)
    blobs = {'inputs.json': raw}
    for arg, key, limit, filename in [
        ('approval', 'approval_sha256', 16384, 'approval.json'),
        ('architect', 'architect_sha256', 16384, 'architect.json'),
        ('sources', 'source_manifest_sha256', 262144, 'source-manifest.json'),
        ('models', 'model_manifest_sha256', 16384, 'model-manifest.json')]:
        blob = read_bytes(getattr(args, arg), limit)
        require(hashlib.sha256(blob).hexdigest() == c[key], 'DOCUMENT_DIGEST')
        blobs[filename] = blob
    blobs['publication.json'] = read_bytes(args.publication, 16384)
    approval = strict_json(blobs['approval.json'])
    # The hash is supplied only by a separate PM gate; fields cannot self-approve.
    expected = {'schema_version': 1, 'authorized': True, 'nonce': c['nonce'],
                'new_image_id': c['new_image_id'], 'source_manifest_sha256': c['source_manifest_sha256'],
                'model_manifest_sha256': c['model_manifest_sha256'], 'db_server_id': c['db_server_id'],
                'db_role': c['db_role'], 'db_host': c['db_host'], 'db_port': c['db_port'],
                'network': c['network'], 'model_source': c['model_source'],
                'evidence_dir': c['evidence_dir'], 'dedicated_server_exclusive': True,
                'db_only_egress_attested': True, 'raw_output_policy': 'DISCARD',
                'disposable_database_force_drop_authorized': True}
    expected['publication_config_sha256'] = hashlib.sha256(blobs['publication.json']).hexdigest()
    binding = {k: v for k, v in c.items() if k != 'approval_sha256'}
    expected['input_binding_sha256'] = hashlib.sha256(json.dumps(binding, sort_keys=True).encode()).hexdigest()
    require(json.dumps(approval, sort_keys=True) == json.dumps(expected, sort_keys=True), 'APPROVAL_SCOPE')
    architect = strict_json(blobs['architect.json'])
    expected_architect = {'schema_version': 1, 'allow_isolated_evidence_only': True,
                         'profile_id': PROFILE, 'profile_digest': DIGEST,
                         'production_authority': False}
    require(json.dumps(architect, sort_keys=True) == json.dumps(expected_architect, sort_keys=True), 'ARCHITECT_SCOPE')
    verify_publication(c, blobs, publication())
    publication().prepare_store(blobs)
    require(bool(os.environ.get('POSTGRES_PASSWORD')), 'SECRET_MISSING')
    require(Path(c['docker_executable']).is_file(), 'DOCKER_BINARY')
    model = Path(c['model_source'])
    root = Path(c['evidence_dir'])
    require(model.is_dir() and not model.is_symlink(), 'MODEL_MOUNT')
    require(root.is_dir(), 'PREPARED_EVIDENCE')  # Positive preparation proof was checked above.
    require(not root.is_symlink() and not root.resolve().is_relative_to(model.resolve())
            and not model.resolve().is_relative_to(root.resolve()), 'MOUNT_OVERLAP')
    return c, blobs


class Docker:
    def __init__(self, c, deadline):
        endpoint = 'npipe:////./pipe/docker_engine' if os.name == 'nt' else 'unix:///var/run/docker.sock'
        self.base = [c['docker_executable'], '--host', endpoint]
        self.deadline = deadline
        self.last_operation = None
        self.last_exit = None
        self.env = {k: os.environ[k] for k in ['SystemRoot', 'WINDIR', 'PATH'] if k in os.environ}
        self.env['POSTGRES_PASSWORD'] = os.environ['POSTGRES_PASSWORD']

    def call(self, argv):
        session = publication()
        try:
            result = self._call(argv)
            if argv[0] in {'create', 'start', 'stop', 'rm'}:
                require(result[0] == 0, 'CONTROL_OUTCOME_UNCERTAIN')
            return result
        except BaseException:
            session.revoke('DOCKER_OUTCOME_UNCERTAIN')
            raise

    def _call(self, argv):
        self.last_operation = argv[0] if argv[0] in {'create', 'start', 'inspect', 'ps', 'image', 'stop', 'rm'} else 'UNKNOWN'
        self.last_exit = None
        timeout = self.deadline.control_timeout()
        until = time.monotonic() + timeout
        # Bounded in-memory stdout; stderr is discarded, never retained verbatim.
        command = self.base + argv
        def spawn():
            return subprocess.Popen(command, stdout=subprocess.PIPE,
                                    stderr=subprocess.DEVNULL, env=self.env)
        if argv[0] in {'create', 'start', 'stop', 'rm'}:
            # Executor admission is at Popen, after argv/deadline preparation.
            # Exact argv contains the secret VARIABLE name only, never its value.
            child = publication().dispatch('docker_' + argv[0], {'argv': argv}, spawn)
        else:
            child = spawn()
        buf, overflow = bytearray(), threading.Event()
        def read():
            while True:
                part = child.stdout.read(4096)
                if not part:
                    break
                if len(buf) + len(part) > 65536:
                    overflow.set()
                    child.kill()  # CLI only; resource outcome remains uncertain.
                    break
                buf.extend(part)
        reader = threading.Thread(target=read, daemon=True)
        reader.start()
        try:
            code = child.wait(timeout=max(0.001, until - time.monotonic() - 1))
            self.last_exit = code
        except subprocess.TimeoutExpired:
            child.kill()
            try:
                child.wait(timeout=max(0.001, min(1, until - time.monotonic())))
            except subprocess.TimeoutExpired:
                pass
            raise GateError('CONTROL_TIMEOUT_UNCERTAIN') from None
        reader.join(timeout=max(0, min(1.0, until - time.monotonic())))
        require(not reader.is_alive() and not overflow.is_set(), 'CONTROL_OUTPUT_UNCERTAIN')
        self.deadline.remaining()
        return code, bytes(buf)

    def inspect(self, identity):
        fmt = '{"id":{{json .Id}},"name":{{json .Name}},"image":{{json .Image}},"nonce":{{json (index .Config.Labels "qa.qualification.nonce")}},"running":{{json .State.Running}},"exit":{{json .State.ExitCode}},"oom":{{json .State.OOMKilled}},"status":{{json .State.Status}},"started_at":{{json .State.StartedAt}},"finished_at":{{json .State.FinishedAt}},"memory":{{json .HostConfig.Memory}},"memory_swap":{{json .HostConfig.MemorySwap}},"network":{{json .HostConfig.NetworkMode}},"mounts":{{json .Mounts}}}'
        rc, raw = self.call(['inspect', '--type=container', '--format', fmt, identity])
        require(rc == 0, 'CONTAINER_INSPECT')
        value = strict_json(raw)
        require(set(value) == {'id', 'name', 'image', 'nonce', 'running', 'exit', 'oom', 'status',
                              'started_at', 'finished_at', 'memory', 'memory_swap', 'network', 'mounts'}, 'INSPECT_FIELDS')
        require(type(value['running']) is bool and type(value['oom']) is bool and type(value['exit']) is int,
                'INSPECT_TYPES')
        require(type(value['mounts']) is list and len(value['mounts']) == 3, 'MOUNT_ATTESTATION')
        value['mounts'] = [{'type': m['Type'], 'source': m['Source'], 'destination': m['Destination'], 'rw': m['RW']}
                           for m in value['mounts']]
        return value


def create_args(c, control, evidence, name):
    env = {'DATABASE_HOST': c['db_host'], 'DATABASE_PORT': str(c['db_port']),
           'POSTGRES_USER': c['db_role'], 'POSTGRES_DB': 'postgres',
           'STORAGE_ROOT': '/tmp/qualification/storage', 'QA_OCR_MODEL_ROOT': '/models/ocr',
           'QA_OCR_REAL_RUNTIME_TEST': '1', 'QA_OCR_QUALIFICATION_INPUT': '/control/inputs.json',
           'PYTEST_DISABLE_PLUGIN_AUTOLOAD': '1', 'PYTHONDONTWRITEBYTECODE': '1',
           'OMP_NUM_THREADS': '1', 'MKL_NUM_THREADS': '1', 'OPENBLAS_NUM_THREADS': '1',
           'PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK': 'True',
           'PADDLE_HOME': '/var/cache/paddle', 'PADDLE_PDX_CACHE_HOME': '/var/cache/paddle'}
    argv = ['create', '--pull=never', '--name', name, '--platform=linux/amd64',
            '--label', 'qa.qualification.nonce=' + c['nonce'],
            '--memory=2147483648', '--memory-swap=2147483648', '--network', c['network'],
            '--mount', 'type=bind,src=' + c['model_source'] + ',dst=/models/ocr,readonly',
            '--mount', 'type=bind,src=' + str(control) + ',dst=/control,readonly',
            '--mount', 'type=bind,src=' + str(evidence) + ',dst=/evidence']
    for key, value in sorted(env.items()):
        argv.extend(['--env', key + '=' + value])
    return argv + ['--env', 'POSTGRES_PASSWORD', c['new_image_id'],
                   'python', '-B', '-m', 'backend.tools.ocr_qualification_runtime']


def watchdog(c):
    root = Path(c['evidence_dir'])
    evidence, control = root / 'evidence', root / 'control'
    deadline = Deadline(time.monotonic)
    deadline.enter('setup')
    docker = Docker(c, deadline)
    name = 'qa-realrunner18-' + c['nonce']
    container_id = None
    terminal = None
    create_dispatched = False
    def attest(value):
        require(value['name'] == '/' + name and value['image'] == c['new_image_id']
                and value['nonce'] == c['nonce'], 'CONTAINER_IDENTITY')
        if container_id is not None:
            require(value['id'] == container_id, 'CONTAINER_REPLACED')
        require(type(value['id']) is str and len(value['id']) == 64
                and all(x in '0123456789abcdef' for x in value['id']), 'CONTAINER_ID')
        require(type(value['memory']) is int and type(value['memory_swap']) is int
                and value['memory'] == value['memory_swap'] == 2147483648
                and value['network'] == c['network'], 'RESOURCE_ATTESTATION')
        expected_mounts = [{'type': 'bind', 'source': str(Path(c['model_source']).resolve()), 'destination': '/models/ocr', 'rw': False},
                           {'type': 'bind', 'source': str(control.resolve()), 'destination': '/control', 'rw': False},
                           {'type': 'bind', 'source': str(evidence.resolve()), 'destination': '/evidence', 'rw': True}]
        require(all(type(m['rw']) is bool for m in value['mounts']) and
                sorted(value['mounts'], key=lambda x: x['destination']) == sorted(expected_mounts, key=lambda x: x['destination']),
                'MOUNT_ATTESTATION')
        require(value['status'] in {'created', 'running', 'paused', 'restarting', 'removing', 'exited', 'dead'}, 'INSPECT_TYPES')
        for key in ['started_at', 'finished_at']:
            require(type(value[key]) is str and re.fullmatch(r'[0-9T:.Z+\-]{20,40}', value[key]) is not None, 'INSPECT_TYPES')
        return value
    try:
        require(publication().owner == (os.getpid(), c['nonce']), 'WATCHDOG_IDENTITY')
        rc, raw = docker.call(['image', 'inspect', c['new_image_id'], '--format', '{"id":{{json .Id}},"os":{{json .Os}},"arch":{{json .Architecture}}}'])
        image_facts = strict_json(raw)
        require(rc == 0 and image_facts == {'id': c['new_image_id'], 'os': 'linux', 'arch': 'amd64'}, 'IMAGE_PLATFORM')
        record(evidence / 'image-attestation.json', image_facts)
        # Exact-name collision check, never prefix ownership discovery.
        rc, raw = docker.call(['ps', '-a', '--filter', 'name=^/' + name + '$', '--format', '{{.ID}}'])
        require(rc == 0 and not raw.strip(), 'CONTAINER_PREEXISTING_OR_UNKNOWN')
        record(evidence / 'container-create-intent.json', {'name': name, 'nonce': c['nonce'], 'image': c['new_image_id']})
        create_dispatched = True
        create_error = None
        try:
            rc, raw = docker.call(create_args(c, control, evidence, name))
        except Exception as exc:
            create_error, rc, raw = error_code(exc), docker.last_exit, b''
        # Outside the adapter try: publication failure must abort, never become
        # a reconciliation retry or permit a subsequent start.
        record(evidence / 'create-reply.json', {'operation': 'create', 'exit_code': rc,
               'error_code': create_error, 'outcome': 'ACKNOWLEDGED' if create_error is None and rc == 0 else 'UNKNOWN'})
        if create_error is not None or rc != 0:
            value = attest(docker.inspect(name))
        else:
            try:
                candidate = raw.decode('ascii').strip()
                require(re.fullmatch('[0-9a-f]{64}', candidate) is not None, 'CREATE_ID_FORMAT')
                value = attest(docker.inspect(candidate))
            except Exception as inspect_error:
                record(evidence / 'create-inspect-uncertain.json', {'operation': docker.last_operation,
                       'exit_code': docker.last_exit, 'error_code': error_code(inspect_error), 'outcome': 'UNKNOWN'})
                value = attest(docker.inspect(name))
        require(value['status'] == 'created' and value['running'] is False
                and re.fullmatch(r'0001-01-01T00:00:00(?:\.0+)?Z', value['started_at']) is not None
                and re.fullmatch(r'0001-01-01T00:00:00(?:\.0+)?Z', value['finished_at']) is not None, 'NOT_NEVER_STARTED')
        container_id = value['id']
        record(evidence / 'container-confirmed.json', value)
        record(evidence / 'start-intent.json', {'id': container_id})
        start_error = None
        try:
            rc, unused = docker.call(['start', container_id])
            start_exit = rc
        except Exception as exc:
            start_error, start_exit, rc = error_code(exc), docker.last_exit, None
        record(evidence / 'start-reply.json', {'operation': 'start', 'exit_code': start_exit,
               'error_code': start_error, 'outcome': 'ACKNOWLEDGED' if rc == 0 else 'UNKNOWN'})
        # A missing start reply is reconciled with exact terminal/running state.
        value = attest(docker.inspect(container_id))
        require(rc == 0 or value['running'], 'START_UNCERTAIN')
        while True:
            deadline.remaining()  # A late phase marker cannot reset an expired cap.
            for phase in ['productive', 'teardown']:
                if ('phase-' + phase + '.json') in publication().names(prefix='phase-', suffix='.json') and phase not in deadline.visited:
                    require(read_published(evidence / ('phase-' + phase + '.json'), 1024) == {'phase': phase},
                            'PHASE_PUBLICATION')
                    deadline.enter(phase)
            value = attest(docker.inspect(container_id))
            if not value['running']:
                terminal = value
                break
            time.sleep(min(0.1, deadline.remaining()))
        deadline.enter('evidence')
        record(evidence / 'terminal.json', terminal)
        result = read_published(evidence / 'result.json', 16384)
        expected = {'tests': 1, 'failures': 0, 'errors': 0, 'skipped': 0,
                    'profile_digest': DIGEST, 'status': 'PASS_SCOPED_REALRUNNER', 'pytest_exit': 0, 'launcher_exit': 0}
        require(set(result) == set(expected) | {'facts'} and
                json.dumps({k: result[k] for k in expected}, sort_keys=True) == json.dumps(expected, sort_keys=True)
                and terminal['exit'] == 0, 'TEST_OR_CLEANUP_UNRESOLVED')
        require(set(result['facts']) == {'database_identity', 'child_pid', 'child_exit', 'child_alive',
                'receiver_alive', 'runner_quarantined', 'timings', 'ocr_worker_sha256', 'ocr_source_sha256',
                'durable', 'pytest_phases'} and result['facts']['database_identity']['nonce'] == c['nonce'],
                'TEST_OR_CLEANUP_UNRESOLVED')
        record(evidence / 'remove-intent.json', {'id': container_id})
        rc, unused = docker.call(['rm', container_id])
        require(rc == 0, 'REMOVE_UNCERTAIN')
        record(evidence / 'complete.json', {'status': 'PASS_SCOPED_REALRUNNER', 'removed_id': container_id})
        return 0
    except BaseException as original:
        publication_session = _publication
        publication_session.revoke('WATCHDOG_QUARANTINED')
        # Do not persist exception text or raw process output. No automatic DB SQL.
        failure = {'error_code': error_code(original), 'phase': deadline.phase,
                   'operation': docker.last_operation, 'exit_code': docker.last_exit,
                   'outcome': 'UNCERTAIN', 'db_cleanup': 'NOT_ATTEMPTED_EXTERNALLY'}
        try:
            if deadline.phase != 'recovery':
                deadline.enter('recovery')
            record(evidence / 'recovery-intent.json', {'known_id': container_id, 'create_dispatched': create_dispatched,
                                                       'original_failure': failure})
            if container_id is not None:
                value = attest(docker.inspect(container_id))
                if value['running']:
                    docker.call(['stop', '--time=10', container_id])
                    value = attest(docker.inspect(container_id))
                require(not value['running'], 'STOP_UNCONFIRMED')
                record(evidence / 'recovery-terminal.json', value)
            record(evidence / 'quarantined.json', {'status': 'UNRESOLVED_NO_AUTOMATIC_DB_OR_CONTAINER_REMOVAL',
                                                 'known_id': container_id, 'intended_name': name,
                                                 'original_failure': failure})
        except BaseException as recovery_error:
            # Missing recovery evidence is itself unresolved; no fallback deletion.
            try:
                record(evidence / 'recovery-unresolved.json', {'original_failure': failure,
                       'recovery_error': error_code(recovery_error), 'known_id': container_id,
                       'last_operation': docker.last_operation, 'last_exit': docker.last_exit,
                       'cleanup': 'UNCONFIRMED'})
            except BaseException:
                pass
        return 2


def main(live_session=None):
    global _publication
    # Only the separately qualified detached supervisor launcher may inject this
    # owner session. CLI/JSON cannot create it. No disk-resume or fallback launch.
    _publication = require_live_session(live_session)
    parser = argparse.ArgumentParser()
    for name in ['inputs', 'approval', 'architect', 'sources', 'models', 'publication']:
        parser.add_argument('--' + name, required=True)
    args = parser.parse_args()
    c, blobs = verify_bundle(args)
    # Prior store/immutable-control preparation and detached owner attestation
    # replace17's mkdir/write/PID-receipt bootstrap; they remain explicit gates.
    return watchdog(c)


if __name__ == '__main__':
    try:
        exit_code = main()
    except BaseException:
        exit_code = 2
    sys.exit(exit_code)
