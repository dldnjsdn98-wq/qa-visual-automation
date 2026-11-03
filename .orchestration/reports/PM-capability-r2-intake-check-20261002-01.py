"""Read explicit submitted03-r2 artifacts only; never import or run owner code."""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path('C:/Dev/qa-visual-automation').resolve()
PKG = ROOT / '.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-r2'
pins = {
 '.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-r2.md': ('48448eb750004aa58f964db891e4d4510fcd9097f478d563f36c52a6f5086f11', 12368),
 '.orchestration/handoffs/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-r2.md': ('7773f33daf36bf6e91f51e558b310874465768ac03dbfc5d8519df1965594a45', 6347),
 '.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-r2/output-manifest.json': ('c2e7b0a95b27949276f1c9a1e1678a35209f12e3a29e1bedd07b4eb70e40d416', None),
 '.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-r2/readonly_handle_probe.py': ('d3764daf6f70e850ec2633dbf896a189b7326861e05f4d1e45b008ef3c9d8006', 11672),
 '.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-r2/cleanup_policy.py': ('f3ea71cd812a0e342ec807f8f84936891c477e30ac3d0d6114b45ec914bfffe7', 5125),
 '.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-r2/test_cleanup_policy.py': ('1c366c6bd9faf7f0c54a1b64f5ec104c5fd9e99c16c402275caec85245063977', 16099),
}
def check(name, digest, size=None, allowed=None):
    p = (ROOT / name).resolve(strict=True)
    assert p.is_relative_to(ROOT), ('outside_root', name)
    if allowed is not None:
        assert p in allowed, ('ownership', name)
    if size is not None:
        assert p.stat().st_size == size, ('size', name)
    assert p.stat().st_size <= 64 * 1024 * 1024, ('read_cap', name)
    h = hashlib.sha256()
    with p.open('rb') as f:
        while chunk := f.read(1024 * 1024):
            h.update(chunk)
    assert h.hexdigest() == digest, ('hash', name)

for name, (digest, size) in pins.items():
    check(name, digest, size)
manifest = json.loads((PKG / 'output-manifest.json').read_text(encoding='utf-8-sig'))
assert manifest['path_base'] == 'C:/Dev/qa-visual-automation'
assert manifest['candidate_import'] == manifest['native_execution'] == 'NOT_RUN'
assert manifest['status'] == 'READY_FOR_REVIEW' and manifest['self_excluded'] is True
entries = manifest['files']
assert len(entries) == len({e['path'].casefold() for e in entries}) == 15
outer = {ROOT / n for n in list(pins)[:2]}
for e in entries:
    p = (ROOT / e['path']).resolve()
    assert p.is_relative_to(PKG.resolve()) or p in outer, ('output_scope', e['path'])
    assert p != (PKG / 'output-manifest.json').resolve()
    check(e['path'], e['sha256'], e['bytes'])
inputs = json.loads((PKG / 'input-pins.json').read_text(encoding='utf-8-sig'))
assert len(inputs['old_package_files']) == 9
assert len(inputs['authority_and_instruction_files']) == 6
records = inputs['old_package_files'] + inputs['authority_and_instruction_files'] + [inputs['runtime']]
assert len(records) == len({e['path'].casefold() for e in records}) == 16
for e in records:
    check(e['path'], e['sha256'], e['bytes'])
for name in ['static-result.json', 'cleanup-result.json']:
    result = json.loads((PKG / name).read_text(encoding='utf-8-sig'))
    assert result['exit_code'] == 0 and result['status'] == 'PASS'
    assert result['candidate_import'] == result['native_execution'] == 'NOT_RUN'
    raw = [json.loads(s) for s in (PKG / result['raw_output']).read_text(encoding='utf-8-sig').splitlines() if s.strip()]
    assert raw[-1] == result['summary'], ('raw_summary', name)
    if name == 'cleanup-result.json':
        assert result['scope'] == 'FAKE_CALLBACK_POLICY_ONLY'
        assert result['summary']['total'] == result['summary']['passed'] == 21
        assert result['summary']['failed'] == 0
        assert len(raw) == 22, ('raw_cases', len(raw))
    else:
        assert result['summary']['native_cases_not_run'] == 14
matrix = json.loads((PKG / 'case-matrix.json').read_text(encoding='utf-8-sig'))
assert len(matrix['cases']) == 14 and all(c['status'] == 'NOT_RUN' for c in matrix['cases'])
print(json.dumps({'result': 'PASS_ARTIFACT_INTEGRITY_AND_SAVED_RECORDS_ONLY', 'primary_pins': 6, 'new_owned_outputs': 15, 'named_input_pins': 16, 'old_owned_files_preserved': 9, 'owner_fake_cases_recorded': '21 PASS/0 FAIL', 'native_cases': '14 NOT_RUN', 'owner_scripts': 'NOT_RERUN', 'candidate': 'NOT_IMPORTED/NOT_RUN', 'independent_finding_closure': 'PENDING'}))

if '--state' in sys.argv:
    sys.path.insert(0, str(ROOT / '.venv/Lib/site-packages'))
    import yaml
    class UniqueLoader(yaml.SafeLoader):
        pass
    def mapping(loader, node, deep=False):
        out = {}
        for k, v in node.value:
            key = loader.construct_object(k, deep=deep)
            assert key not in out, ('duplicate_key', key)
            out[key] = loader.construct_object(v, deep=deep)
        return out
    UniqueLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, mapping)
    state, taskdoc, ac = [yaml.load((ROOT / '.orchestration' / n).read_text(encoding='utf-8-sig'), Loader=UniqueLoader) for n in ['PROJECT_STATE.yaml', 'TASKS.yaml', 'ACCEPTANCE.yaml']]
    tasks = {t['id']: t for t in taskdoc['tasks']}
    assert len(tasks) == len(taskdoc['tasks']) == 55
    cap = tasks['PREP-DESKTOP-ISOLATION-CAPABILITY-001']
    assert cap['status'] == 'READY_FOR_REVIEW'
    assert tasks['PREP-DESKTOP-ISOLATION-MANIFEST-001']['status'] == 'IN_PROGRESS'
    review = tasks['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']
    assert review['status'] == review['r2_review_gate']['status'] == 'BLOCKED'
    assert review['review_result'] == 'CHANGES_REQUESTED'
    assert len(review['required_findings']) == 3 and all(f['status'] == 'OPEN' for f in review['required_findings'])
    for tid in ['PREP-DESKTOP-ISOLATION-CAPABILITY-001', 'PREP-DESKTOP-ISOLATION-MANIFEST-001', 'REVIEW-DESKTOP-ISOLATION-PREPARATION-001', 'PROOF-DESKTOP-EXPORT-001']:
        assert all(d in tasks for d in tasks[tid]['depends_on'])
    assert tasks['PROOF-DESKTOP-EXPORT-001']['status'] == 'BLOCKED'
    assert state['current_phase'] == 3
    assert set(map(str, state['active_roles'])) == {'01', '04'}
    assert set(map(str, state['conditional_roles'])) == {'08'}
    assert '03' in set(map(str, state['waiting_roles']))
    for phase, status in [(1, 'ACCEPTED'), (2, 'ACCEPTED'), (3, 'IN_PROGRESS')]:
        assert next(p for p in ac['phases'] if p['phase'] == phase)['status'] == status
    def walk(x):
        if isinstance(x, dict):
            yield x
            for v in x.values():
                yield from walk(v)
        elif isinstance(x, list):
            for v in x:
                yield from walk(v)
    criteria = [x for x in walk(ac) if str(x.get('id', '')).startswith(('AC-DESKTOP-', 'AC-P3-'))]
    assert len(criteria) == 12 and all(x['status'] == 'NOT_RUN' for x in criteria)
    print(json.dumps({'state': 'PASS', 'unique_yaml_files': 3, 'unique_task_ids': 55, 'owner03': 'READY_FOR_REVIEW', 'owner04': 'IN_PROGRESS', 'r2_review': 'BLOCKED', 'required_findings': '3 OPEN', 'phase1_2': 'ACCEPTED', 'phase3': 'IN_PROGRESS', 'desktop_p3': '12 NOT_RUN', 'proof': 'BLOCKED'}))
