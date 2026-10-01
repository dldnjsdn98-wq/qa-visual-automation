"""Preparation-only exact packet renderer. Never launches a process or imports tests.

NOT an execution wrapper. Lifecycle/fixture enforcement and separate PM activation
are required in a successor reviewed packet. No flag can remove this boundary.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

IMAGE = 'sha256:932ae646c7e8873083724512859bfa89ce0e3c3c7ee1093c6260788d76d66d51'
NODE = 'tests/backend/test_ocr_runtime_integration.py::test_real_runner_atomically_commits_ocr_and_verification_results'
PROFILE = 'paddleocr-unified-medium-linux-x86_64-debian13-glibc2.41-cpython312-v1'
DIGEST = '89d587ee744e52a53593eae177366efe9b72079d6c0eacecad91c0ec916221ed'
PINS13 = '3600a69758a30cd2829c74d5e785538562ddf10d6e06ff5fe23fb923da0e5f40'
INVENTORY16 = '13410499bea87b77f6a21afdbe4377519641a49dd7e2a143f9f103eac840dc6d'
KEYS = {'schema_version', 'nonce', 'approved_model_source', 'model_manifest_sha256',
        'approved_network', 'approved_db_host', 'approved_db_port',
        'approved_db_role', 'db_server_attestation_sha256', 'evidence_root',
        'lifecycle_review_sha256', 'architect_disposition_sha256',
        'pm_execution_authorization_sha256'}
SHA_FIELDS = {'model_manifest_sha256', 'db_server_attestation_sha256',
              'lifecycle_review_sha256', 'architect_disposition_sha256',
              'pm_execution_authorization_sha256'}
FIXED_ENV = {
    'QA_OCR_REAL_RUNTIME_TEST': '1', 'QA_OCR_MODEL_ROOT': '/models/ocr',
    'STORAGE_ROOT': '/tmp/qualification/storage', 'POSTGRES_DB': 'postgres',
    'PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK': 'True', 'OMP_NUM_THREADS': '1',
    'MKL_NUM_THREADS': '1', 'OPENBLAS_NUM_THREADS': '1',
    'PYTHONDONTWRITEBYTECODE': '1', 'PYTEST_DISABLE_PLUGIN_AUTOLOAD': '1',
    'PADDLE_HOME': '/var/cache/paddle', 'PADDLE_PDX_CACHE_HOME': '/var/cache/paddle',
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def no_duplicates(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'duplicate JSON key')
        result[key] = value
    return result


def load_json(path):
    return json.loads(path.read_text(encoding='utf-8'), object_pairs_hook=no_duplicates)


def validate_inputs(value):
    require(type(value) is dict and set(value) == KEYS, 'input key set mismatch')
    require(type(value['schema_version']) is int and value['schema_version'] == 1,
            'unsupported schema')
    for key, item in value.items():
        if key == 'schema_version' or item is None:
            continue
        if key == 'approved_db_port':
            require(type(item) is int and 1 <= item <= 65535, 'invalid DB port')
            continue
        require(type(item) is str and 0 < len(item) <= 1024,
                'invalid input field: ' + key)
        require(not any(ord(c) < 32 for c in item), 'control character in input')
        if key in SHA_FIELDS or key == 'nonce':
            length = 32 if key == 'nonce' else 64
            require(re.fullmatch('[0-9a-f]{' + str(length) + '}', item) is not None,
                    'invalid digest or nonce: ' + key)
        elif key in {'approved_network', 'approved_db_host', 'approved_db_role'}:
            require(re.fullmatch('[A-Za-z0-9_][A-Za-z0-9_.-]{0,126}', item) is not None,
                    'invalid resource identifier: ' + key)
        elif key in {'approved_model_source', 'evidence_root'}:
            require(Path(item).is_absolute() and ',' not in item,
                    'absolute comma-free path required: ' + key)
    return value


def source_check(root):
    """Only historical allowlisted source paths; never model/credential paths."""
    pins_path = root / '.orchestration/reports/BACKEND-OCR-001-observer-build-inputs-13/source-pins.json'
    raw = pins_path.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == PINS13, 'pins13 identity mismatch')
    pins = json.loads(raw, object_pairs_hook=no_duplicates)['files']
    require(len(pins) == 115, 'source115 count mismatch')
    for name, expected in pins.items():
        path = root / name
        require(path.resolve().is_relative_to(root), 'source path escape')
        content = path.read_bytes()
        require(hashlib.sha256(content).hexdigest() == expected['sha256'],
                'raw source mismatch: ' + name)
        require(hashlib.sha256(content.replace(b'\r\n', b'\n')).hexdigest() == expected['lf_sha256'],
                'LF source mismatch: ' + name)
    inventory_raw = (root / '.orchestration/reports/BACKEND-OCR-001-realrunner-inventory-16.json').read_bytes()
    require(hashlib.sha256(inventory_raw).hexdigest() == INVENTORY16, 'inventory16 identity mismatch')
    entries = json.loads(inventory_raw, object_pairs_hook=no_duplicates)['files']
    names = {item['path'] for item in entries}
    require(len(entries) == len(names) == 117 and set(pins).issubset(names), 'inventory closure mismatch')
    require(names - set(pins) == {'alembic.ini', 'tests/backend/test_ocr_runtime_integration.py'},
            'unexpected closure extras')
    for item in entries:
        path = root / item['path']
        require(path.resolve().is_relative_to(root), 'inventory path escape')
        content = path.read_bytes()
        require(len(content) == item['bytes'] and hashlib.sha256(content).hexdigest() == item['sha256'],
                'inventory source mismatch: ' + item['path'])
    return {'count': 117, 'pins13_sha256': PINS13, 'inventory16_sha256': INVENTORY16,
            'status': 'STATIC_SOURCE_MATCH_ONLY'}


def render(inputs, source_result):
    def field(key):
        return inputs[key] if inputs[key] is not None else '<UNRESOLVED:' + key + '>'
    nonce = field('nonce')
    name = 'qa-realrunner16-' + nonce
    inner = ['python', '-B', '-m', 'pytest', '-p', 'no:cacheprovider',
             '-o', 'addopts=', '-o', 'junit_family=legacy', '--tb=no',
             NODE, '--basetemp=/tmp/qualification/pytest',
             '--junitxml=/evidence/result.xml']
    env = dict(FIXED_ENV)
    env.update(DATABASE_HOST=field('approved_db_host'),
               DATABASE_PORT=str(field('approved_db_port')),
               POSTGRES_USER=field('approved_db_role'))
    create = ['docker', 'create', '--pull=never', '--name', name,
              '--label', 'qa.qualification.nonce=' + nonce,
              '--label', 'qa.qualification.packet=realrunner16',
              '--platform=linux/amd64', '--memory=2147483648',
              '--memory-swap=2147483648', '--network', field('approved_network'),
              '--mount', 'type=bind,src=' + field('approved_model_source') + ',dst=/models/ocr,readonly',
              '--mount', 'type=bind,src=' + field('evidence_root') + ',dst=/evidence']
    for key, val in sorted(env.items()):
        create += ['--env', key + '=' + val]
    # Future caller supplies this one secret in process environment; never read it
    # here, put its value in argv, or expose Config.Env through container inspect.
    create += ['--env', 'POSTGRES_PASSWORD', IMAGE] + inner
    blockers = ['PREPARATION_ONLY_NO_EXECUTION_BRANCH',
                'FULLCONFTEST_DB_PUBLICATION_AND_DROP_GUARD_NOT_IMPLEMENTED',
                'BOUNDED_LIFECYCLE_AND_RECOVERY_EXECUTOR_NOT_IMPLEMENTED',
                'INNER_SOURCE_AND_RUNTIME_ATTESTATION_NOT_IMPLEMENTED',
                'APPROVED_DB_ONLY_NETWORK_AND_EVIDENCE_SINK_POLICY_UNRESOLVED',
                'SEPARATE_INDEPENDENT_REVIEW_AND_PM_EXECUTION_GATE_REQUIRED']
    blockers += ['MISSING_' + key.upper() for key, val in inputs.items() if val is None]
    return {
        'status': 'BLOCKED_NOT_EXECUTABLE', 'execution_performed': False,
        'image': IMAGE, 'node': NODE, 'expected_cases': 1, 'expected_skips': 0,
        'profile_id': PROFILE, 'profile_digest': DIGEST,
        'admission': {'worker_target': 'isolated-qualification', 'release_id': 'test-only',
                      'production_authority': False},
        'source_check': source_result,
        'identities_to_publish_before_dispatch': {
            'nonce': nonce, 'container_name': name,
            'proposed_database_name': 'qa_backend_test_' + nonce,
            'database_name_enforced_by_current_fixture': False,
            'storage': 'owned-container:/tmp/qualification',
            'evidence_root': field('evidence_root')},
        'future_command_templates_only': {
            'create_once': create,
            'start_once_after_identity_attestation': ['docker', 'start', '<ATTESTED_CONTAINER_ID>'],
            'wait_bounded': ['docker', 'wait', '<ATTESTED_CONTAINER_ID>'],
            'logs_after_terminal_restricted_raw_evidence': ['docker', 'logs', '<ATTESTED_CONTAINER_ID>'],
            'stop_only_after_deadline_and_ownership_attestation': ['docker', 'stop', '--time=10', '<ATTESTED_CONTAINER_ID>'],
            'remove_only_after_terminal_and_evidence_attestation': ['docker', 'rm', '<ATTESTED_CONTAINER_ID>']},
        'deadlines_seconds_proposed_not_enforced': {
            'setup': 120, 'productive_runner': 300, 'teardown': 60,
            'terminal_evidence': 30, 'recovery': 90, 'outer_absolute': 600,
            'individual_control_command_max': 15},
        'secret_policy': 'POSTGRES_PASSWORD inherited by name only; never echoed; no env-file or full inspect',
        'blockers': blockers,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--inputs', required=True)
    args = parser.parse_args()
    # Fixed directory rooted in this versioned preparation file, not cwd.
    root = Path(__file__).resolve().parents[2]
    reports = root / '.orchestration/reports'
    path = Path(args.inputs).resolve()
    require(path.parent == reports.resolve() and path.name.startswith('BACKEND-OCR-001-realrunner-inputs-16'),
            'only own16 input JSON is accepted')
    inputs = validate_inputs(load_json(path))
    packet = render(inputs, source_check(root))
    print(json.dumps(packet, indent=2))
    return 2  # A valid preparation is still blocked; never a runtime PASS.


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, TypeError):
        # No traceback/input values: may otherwise disclose sensitive path data.
        print('{"status":"PREPARATION_INPUT_OR_PIN_ERROR","execution_performed":false}', file=sys.stderr)
        sys.exit(2)
