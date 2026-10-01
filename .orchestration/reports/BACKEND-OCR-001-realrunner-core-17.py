"""Prospective pure lifecycle policy. No I/O, imports of runtime adapters or clocks."""
import json
import re

OLD_IMAGE = 'sha256:932ae646c7e8873083724512859bfa89ce0e3c3c7ee1093c6260788d76d66d51'
NODE = 'tests/backend/test_ocr_runtime_integration.py::test_real_runner_atomically_commits_ocr_and_verification_results'
PROFILE = 'paddleocr-unified-medium-linux-x86_64-debian13-glibc2.41-cpython312-v1'
DIGEST = '89d587ee744e52a53593eae177366efe9b72079d6c0eacecad91c0ec916221ed'
PHASES = {'setup': 120, 'productive': 300, 'teardown': 60, 'evidence': 30, 'recovery': 90}
KEYS = {'schema_version', 'nonce', 'new_image_id', 'source_manifest_sha256',
        'model_source', 'model_manifest_sha256', 'network', 'db_host', 'db_port',
        'db_role', 'db_server_id', 'approval_sha256', 'architect_sha256',
        'evidence_dir', 'docker_executable', 'credential_env_name'}


class GateError(Exception):
    pass


class Quarantined(GateError):
    pass


def require(ok, code):
    if not ok:
        raise GateError(code)


def parse_inputs(raw):
    require(type(raw) is bytes and len(raw) <= 16384, 'INPUT_SIZE_TYPE')
    def pairs(items):
        result = {}
        for key, value in items:
            require(key not in result, 'DUPLICATE_KEY')
            result[key] = value
        return result
    try:
        data = json.loads(raw, object_pairs_hook=pairs)
    except (ValueError, UnicodeError):
        raise GateError('INPUT_JSON') from None
    require(type(data) is dict and set(data) == KEYS, 'INPUT_KEYS')
    require(type(data['schema_version']) is int and data['schema_version'] == 1, 'VERSION')
    require(all(v is not None for v in data.values()), 'MISSING_INPUT')
    require(type(data['db_port']) is int and 1 <= data['db_port'] <= 65535, 'PORT')
    for key, value in data.items():
        if key in {'schema_version', 'db_port'}:
            continue
        require(type(value) is str and 0 < len(value) <= 1024, 'STRING_TYPE_LENGTH')
        require(not any(ord(c) < 32 for c in value), 'CONTROL_CHARACTER')
        if key.endswith('_sha256'):
            require(re.fullmatch('[0-9a-f]{64}', value) is not None, 'DIGEST')
    require(re.fullmatch('[0-9a-f]{32}', data['nonce']) is not None, 'NONCE')
    require(re.fullmatch('sha256:[0-9a-f]{64}', data['new_image_id']) is not None
            and data['new_image_id'] != OLD_IMAGE, 'NEW_IMAGE_REQUIRED')
    for key in ['network', 'db_host', 'db_role']:
        require(re.fullmatch('[A-Za-z0-9_][A-Za-z0-9_.-]{0,126}', data[key]) is not None, 'IDENTIFIER')
    require(re.fullmatch('[0-9]{1,24}', data['db_server_id']) is not None, 'SERVER_ID')
    require(data['credential_env_name'] == 'POSTGRES_PASSWORD', 'SECRET_CHANNEL')
    for key in ['model_source', 'evidence_dir', 'docker_executable']:
        value = data[key]
        require(',' not in value and ('..' not in value.replace('\\', '/').split('/')),
                'UNSAFE_PATH')
        require(value.startswith('/') or re.match('^[A-Za-z]:[\\\\/]', value) is not None,
                'ABSOLUTE_PATH')
    require(data['model_source'].casefold() != data['evidence_dir'].casefold(), 'MOUNT_ALIAS')
    return data


class Deadline:
    def __init__(self, clock):
        self.clock = clock
        self.started = clock()
        self.absolute = self.started + 600
        self.phase_end = self.started
        self.phase = None
        self.visited = []

    def enter(self, phase):
        require(phase in PHASES and phase not in self.visited, 'PHASE_REENTRY')
        order = list(PHASES)
        require(not self.visited or order.index(phase) > order.index(self.visited[-1]), 'PHASE_ORDER')
        require(self.clock() < self.absolute, 'ABSOLUTE_EXPIRED')
        if phase == 'productive':
            require(self.phase == 'setup' and self.clock() < self.phase_end, 'SETUP_EXPIRED')
        self.phase = phase
        self.visited.append(phase)
        self.phase_end = min(self.absolute, self.clock() + PHASES[phase])

    def remaining(self):
        value = min(self.phase_end, self.absolute) - self.clock()
        require(self.phase is not None and value > 0, 'DEADLINE_EXPIRED')
        return value

    def control_timeout(self):
        return min(15.0, self.remaining())


class OwnedDatabase:
    """Only exact acknowledged identity permits mutation or teardown.

    The adapter contract holds an exclusive dedicated-server lease until release.
    Methods must honor timeout and may raise on ambiguous replies. This class
    deliberately has no retry, discovery, rollback-by-name or automatic finally.
    """
    def __init__(self, adapter, journal, deadline, identity):
        require(type(identity) is dict and set(identity) == {'name', 'nonce', 'server', 'role'}, 'IDENTITY')
        require(re.fullmatch('[0-9a-f]{32}', identity['nonce']) is not None, 'IDENTITY_NONCE')
        require(identity['name'] == 'qa_backend_test_' + identity['nonce'], 'IDENTITY_NAME')
        self.adapter, self.journal, self.deadline = adapter, journal, deadline
        self.identity = dict(identity)
        self.state = 'NEW'
        self.owned = None

    def publish(self, event, payload):
        self.journal.publish(event, payload)

    def quarantine(self, code):
        self.state = 'QUARANTINED'
        try:
            self.publish('QUARANTINED', {'reason': code})
        except Exception:
            pass
        raise Quarantined(code) from None

    def begin(self):
        require(self.state == 'NEW', 'BEGIN_REENTRY')
        try:
            self.deadline.remaining()
            self.publish('PREPUBLISH', self.identity)
            self.state = 'INTENT'
            if not self.adapter.attest(self.identity, self.deadline.control_timeout()):
                self.quarantine('ATTESTATION')
            if self.adapter.exists(self.identity['name'], self.deadline.control_timeout()):
                self.quarantine('PREEXISTING')
            self.publish('CREATE_INTENT', self.identity)
            value = self.adapter.create(self.identity['name'], self.deadline.control_timeout())
            require(type(value) is dict and set(value) == {'name', 'oid', 'owner', 'nonce', 'server'}, 'CREATE_REPLY')
            require(type(value['oid']) is int and value['oid'] > 0, 'OID')
            require(value['name'] == self.identity['name'] and value['owner'] == self.identity['role']
                    and value['nonce'] == self.identity['nonce'] and value['server'] == self.identity['server'],
                    'CREATE_IDENTITY')
            self.deadline.remaining()
            self.publish('CREATE_CONFIRMED', value)
            self.owned = dict(value)
            self.state = 'OWNED'
            return dict(value)
        except Quarantined:
            raise
        except Exception:
            self.quarantine('CREATE_OR_PUBLICATION_UNCERTAIN')

    def finish(self):
        require(self.state == 'OWNED' and self.owned is not None, 'NO_OWNERSHIP')
        try:
            self.deadline.remaining()
            if not self.adapter.verify(self.owned, self.deadline.control_timeout()):
                self.quarantine('IDENTITY_DRIFT')
            self.publish('FENCE_WRITERS_INTENT', self.owned)
            if not self.adapter.fence_writers(self.owned, self.deadline.control_timeout()):
                self.quarantine('WRITERS_NOT_STOPPED')
            if not self.adapter.verify(self.owned, self.deadline.control_timeout()):
                self.quarantine('IDENTITY_DRIFT_AFTER_FENCE')
            self.publish('DROP_INTENT', self.owned)
            self.adapter.drop(self.owned, self.deadline.control_timeout())
            if not self.adapter.absent(self.identity['name'], self.deadline.control_timeout()):
                self.quarantine('DROP_UNCERTAIN')
            self.deadline.remaining()
            self.publish('DROPPED', self.owned)
            self.state = 'DROPPED'
        except Quarantined:
            raise
        except Exception:
            self.quarantine('DROP_OR_PUBLICATION_UNCERTAIN')

    def release(self):
        # Lease release never authorizes another mutation or erases quarantine.
        self.adapter.release()


def safe_result(test_count, failures, errors, skipped, profile_digest, cleanup):
    require(all(type(x) is int and 0 <= x <= 1 for x in [test_count, failures, errors, skipped]), 'RESULT_COUNTS')
    require(type(cleanup) is bool, 'RESULT_CLEANUP_TYPE')
    require(profile_digest == DIGEST, 'RESULT_PROFILE')
    return {'tests': test_count, 'failures': failures, 'errors': errors, 'skipped': skipped,
            'profile_digest': profile_digest,
            'status': 'PASS_SCOPED_REALRUNNER' if (test_count, failures, errors, skipped, cleanup) == (1, 0, 0, 0, True)
            else 'FAILED_OR_UNRESOLVED'}
