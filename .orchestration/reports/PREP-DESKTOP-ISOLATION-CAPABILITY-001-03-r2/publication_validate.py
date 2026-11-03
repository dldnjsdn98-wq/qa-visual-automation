"""Author publication check of explicit own r2 outputs and named saved inputs."""
import hashlib
import json
from pathlib import Path

ROOT = Path.cwd()
OWN = ROOT / '.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-r2'
REPORT = '.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-r2.md'
HANDOFF = '.orchestration/handoffs/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-r2.md'


def check(entry):
    path = ROOT / entry['path']
    raw = path.read_bytes()
    assert len(raw) == entry['bytes'], entry['path']
    assert hashlib.sha256(raw).hexdigest() == entry['sha256'], entry['path']
    return raw


def main():
    manifest_path = OWN / 'output-manifest.json'
    manifest_raw = manifest_path.read_bytes()
    manifest = json.loads(manifest_raw)
    files = manifest['files']
    assert len({e['path'] for e in files}) == len(files)
    for entry in files:
        p = ROOT / entry['path']
        assert (p.parent == OWN or entry['path'] in (REPORT, HANDOFF)) and p != manifest_path
        check(entry)
    pins = json.loads((OWN / 'input-pins.json').read_bytes())
    inputs = pins['old_package_files'] + pins['authority_and_instruction_files'] + [pins['runtime']]
    for entry in inputs:
        check(entry)
    matrix = json.loads((OWN / 'case-matrix.json').read_bytes())
    assert len(matrix['cases']) == 14 and all(c['status'] == 'NOT_RUN' for c in matrix['cases'])
    for name in ('static-result.json', 'cleanup-result.json'):
        result = json.loads((OWN / name).read_bytes())
        assert result['exit_code'] == 0 and result['status'] == 'PASS'
    static_result = json.loads((OWN / 'static-result.json').read_bytes())
    for source in static_result['summary']['files']:
        pinned = next(e for e in files if e['path'] == str(OWN.relative_to(ROOT)).replace('\\', '/') + '/' + source['path'])
        assert (source['sha256'], source['bytes']) == (pinned['sha256'], pinned['bytes'])
    cleanup_lines = [json.loads(line) for line in (OWN / 'raw-cleanup-output.txt').read_text(encoding='utf-8').splitlines()]
    cases = [line for line in cleanup_lines if line['kind'] == 'case']
    assert len(cases) == 21 and all(c['test_status'] == 'PASS' and all(c['checks'].values()) for c in cases)
    assert cleanup_lines[-1]['native_candidate_imported'] is False
    report = (ROOT / REPORT).read_text(encoding='utf-8')
    handoff = (ROOT / HANDOFF).read_text(encoding='utf-8')
    report_entry = next(e for e in files if e['path'] == REPORT)
    assert report_entry['sha256'] in handoff
    assert 'NO_ADMISSIBLE_ROUTE' in report and 'NO_ADMISSIBLE_ROUTE' in handoff
    assert 'UNQUALIFIED' in report and 'NOT_RUN' in report
    print(json.dumps({'scope': 'R2_EXPLICIT_PUBLICATION_AND_PRESERVATION_ONLY', 'status': 'PASS',
                      'owned_outputs': len(files), 'input_pins': len(inputs), 'old_package_files_unchanged': 9,
                      'native_cases_not_run': 14, 'candidate_import': 'NOT_RUN', 'native_execution': 'NOT_RUN',
                      'manifest_sha256': hashlib.sha256(manifest_raw).hexdigest()}, sort_keys=True))


if __name__ == '__main__':
    main()
