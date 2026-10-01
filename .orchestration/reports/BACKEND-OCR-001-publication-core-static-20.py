"""Static AST/hash inspector. Never imports or executes prospective code/tests."""
import ast
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
REPORTS = ROOT / '.orchestration/reports'
PREFIX = 'BACKEND-OCR-001-publication-core-'
PURE_STDLIB = {'base64', 'binascii', 'collections', 'copy', 'dataclasses', 'enum',
               'hashlib', 'hmac', 'json', 'math', 're', 'struct', 'typing', 'types'}
TEST_STDLIB = PURE_STDLIB | {'ast', 'importlib', 'pathlib', 'sys', 'unittest'}
PROHIBITED_CALLS = {'eval', 'exec', 'compile', 'open', '__import__', 'input'}


def raw_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    claims = json.loads((REPORTS / (PREFIX + 'claims-20.json')).read_text(encoding='utf-8'))
    results, errors, application = [], [], []
    for claim in claims['claims']:
        candidate = ROOT / claim['proposal']
        raw = candidate.read_bytes()
        tree = ast.parse(raw.decode('utf-8'), filename=claim['proposal'])
        imported = sorted({alias.name for node in ast.walk(tree) if isinstance(node, ast.Import)
                           for alias in node.names} |
                          {node.module or '' for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)})
        testing = claim['target'].startswith('tests/')
        allowed = TEST_STDLIB if testing else PURE_STDLIB
        bad_imports = [name for name in imported if name.split('.')[0] not in allowed]
        if bad_imports:
            errors.append({'path': claim['proposal'], 'unexpected_imports': bad_imports})
        bad_calls = sorted({n.func.id for n in ast.walk(tree)
                            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
                            and n.func.id in PROHIBITED_CALLS})
        if bad_calls:
            errors.append({'path': claim['proposal'], 'prohibited_calls': bad_calls})
        if (ROOT / claim['target']).exists():
            errors.append({'path': claim['target'], 'baseline': 'EXPECTED_ABSENT'})
        pin = hashlib.sha256(raw).hexdigest()
        results.append({'path': claim['proposal'], 'bytes': len(raw), 'sha256': pin,
                        'ast': 'PASS', 'imports': imported,
                        'classes': [n.name for n in tree.body if isinstance(n, ast.ClassDef)],
                        'functions': [n.name for n in tree.body if isinstance(n, ast.FunctionDef)],
                        'authored_test_methods': sum(isinstance(n, ast.FunctionDef)
                                                   and n.name.startswith('test_') for n in ast.walk(tree)),
                        'execution': 'NOT_RUN', 'import_execution': 'NOT_RUN'})
        application.append({'target': claim['target'], 'expected_before_state': 'ABSENT',
                            'expected_before_sha256': None, 'prospective_path': claim['proposal'],
                            'bytes': len(raw), 'sha256': pin, 'applied': False})
    dependency_results = []
    for entry in claims['normative_dependencies']:
        actual = raw_hash(ROOT / entry['path'])
        match = actual == entry['sha256']
        dependency_results.append({'path': entry['path'], 'sha256': actual, 'match': match})
        if not match:
            errors.append({'path': entry['path'], 'dependency': 'HASH_MISMATCH'})
    # No17/18/19 manifest iteration. Reuse the PM's single authorized inventory.
    print(json.dumps({'schema_version': 20, 'scope': 'AST_IMPORT_TEXT_HASH_ONLY',
                      'status': 'PASS' if not errors else 'FAIL', 'sources': results,
                      'packet_completeness': 'INCOMPLETE_TOPOLOGY_HOLD',
                      'authored_test_scope': 'WIRE_PRIMITIVES_ONLY',
                      'policy_limitation': 'step calls missing _step; transitions unimplemented',
                      'application_readiness': 'NOT_READY_FOR_APPLICATION',
                      'errors': errors, 'dependencies': dependency_results,
                      'application_claims': application,
                      'historical_preservation': 'PM_PASS_REUSED_NOT_REPEATED',
                      'tests': 'NOT_RUN', 'runtime': 'HOLD', 'branch': None, 'commit': None},
                     indent=2))


if __name__ == '__main__':
    main()
