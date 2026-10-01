"""Static artifact verification only; no proposal is imported or executed."""
import ast
import difflib
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parents[2]
reports = root / '.orchestration/reports'
prefix = 'BACKEND-OCR-001-publication-'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(name, value):
    (reports / (prefix + name + '-18.json')).write_text(
        json.dumps(value, indent=2, ensure_ascii=True) + '\n', encoding='utf-8', newline='\n')


checks = []
old_manifest = reports / 'BACKEND-OCR-001-realrunner-manifest-17.json'
assert sha(old_manifest) == 'e172d7a8b17d56fbef3f0fe6ca318d5e8a19c4266ce602510c9995893ccdd92a'
old_packet = json.loads(old_manifest.read_text())
assert old_packet['files_count'] == len(old_packet['files']) == 25
for entry in old_packet['files']:
    p = root / entry['path']
    assert p.stat().st_size == entry['bytes'] and sha(p) == entry['sha256'], entry['path']
for kind in ['policy', 'io', 'session', 'wrapper', 'runtime', 'fake-tests']:
    p = reports / (prefix + kind + '-18.py')
    tree = ast.parse(p.read_text(encoding='utf-8'), filename=p.name)
    imports = sorted({n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)} |
                     {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names})
    checks.append({'path': str(p.relative_to(root)).replace('\\', '/'),
                   'sha256': sha(p), 'ast': 'PASS', 'imports': imports,
                   'test_methods_authored': sum(isinstance(n, ast.FunctionDef) and n.name.startswith('test_')
                                                for n in ast.walk(tree)),
                   'execution': 'NOT_RUN'})
assert set(checks[0]['imports']) <= {'dataclasses', 'enum', 'base64', 'hashlib', 'json', 'math', 're'}
for kind in ['wrapper', 'runtime']:
    value = (reports / (prefix + kind + '-18.py')).read_text(encoding='utf-8')
    assert 'def sync_directory' not in value
    assert '.glob(' not in value
    assert '.mkdir(' not in value

old_map = json.loads((reports / 'BACKEND-OCR-001-realrunner-application-map-17.json').read_text())
claims = []
for claim in old_map['claims']:
    entry = dict(claim)
    for kind in ['wrapper', 'runtime']:
        if entry['target'] == 'backend/tools/ocr_qualification_' + kind + '.py':
            entry['prospective_path'] = '.orchestration/reports/' + prefix + kind + '-18.py'
    p = root / entry['prospective_path']
    entry.update(bytes=p.stat().st_size, sha256=sha(p), applied=False)
    claims.append(entry)
for kind in ['policy', 'io', 'session']:
    p = reports / (prefix + kind + '-18.py')
    claims.append(dict(target='backend/tools/ocr_publication_' + kind + '.py',
                       expected_before_sha256=None, expected_before_state='ABSENT',
                       prospective_path=str(p.relative_to(root)).replace('\\', '/'),
                       bytes=p.stat().st_size, sha256=sha(p), applied=False))

for c in claims:
    p = root / c['target']
    if c['expected_before_state'] == 'ABSENT':
        assert not p.exists(), c['target']
    else:
        assert sha(p) == c['expected_before_sha256'], c['target']
sources = json.loads((reports / 'BACKEND-OCR-001-realrunner-source-contract-17.json').read_text())
sources = {e['path']: e['sha256'] for e in sources}
assert len(sources) == 120
for c in claims:
    sources[c['target']] = c['sha256']
assert len(sources) == 123
save('source-contract', [{'path': k, 'sha256': v} for k, v in sorted(sources.items())])
adapter_entries = [{'path': c['target'], 'sha256': c['sha256']} for c in claims
                   if '/ocr_publication_' in c['target']]
adapter_raw = json.dumps(sorted(adapter_entries, key=lambda e: e['path']),
                         sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode('ascii')
save('application-map', {'status': 'PROSPECTIVE_UNAPPLIED', 'claims': claims,
                         'source_count': 123, 'new_image_id': None,
                         'prospective_adapter_sha256': hashlib.sha256(adapter_raw).hexdigest(),
                         'runtime_status': 'HOLD_MISSING_QUALIFIED_LIVE_PORT_BOOTSTRAP_AND_EXTERNAL_INPUTS'})
diff = []
for kind in ['wrapper', 'runtime']:
    old = (reports / ('BACKEND-OCR-001-realrunner-' + kind + '-17.py')).read_text().splitlines(True)
    new = (reports / (prefix + kind + '-18.py')).read_text().splitlines(True)
    diff.extend(difflib.unified_diff(old, new, fromfile='frozen17/' + kind + '.py', tofile='proposal18/' + kind + '.py'))
for kind in ['policy', 'io', 'session']:
    new = (reports / (prefix + kind + '-18.py')).read_text().splitlines(True)
    diff.extend(difflib.unified_diff([], new, fromfile='/dev/null', tofile='proposal18/' + kind + '.py'))
(reports / (prefix + 'successor-18.patch')).write_text(''.join(diff), encoding='utf-8', newline='\n')
save('static-results', {'scope': 'AST_TEXT_JSON_HASH_ONLY', 'checks': checks,
                        'frozen17_manifest_and_25_artifacts': 'PASS_UNCHANGED',
                        'current_claim_baselines': 'PASS', 'prospective_source_count': 123,
                        'fake_tests': 'NOT_RUN', 'native_runtime': 'NOT_RUN',
                        'source_application': 'NOT_APPLIED', 'branch': None, 'commit': None})
print('PASS static AST/text/hash and claim-baseline checks; prospective closure123. Tests NOT_RUN.')
