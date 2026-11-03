"""PM-only explicit artifact integrity and orchestration checks; no owner imports."""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path('C:/Dev/qa-visual-automation').resolve()
PKG = ROOT / '.orchestration/reports/PREP-DESKTOP-ISOLATION-MANIFEST-001-04'
pins = {
 '.orchestration/reports/PREP-DESKTOP-ISOLATION-MANIFEST-001-04.md': '6eb7944c97957ac73b965bb9b20e6914947e0806c50ee904325b8eb75a0db24f',
 '.orchestration/handoffs/PREP-DESKTOP-ISOLATION-MANIFEST-001-04.md': 'a5d248c95ac38c48b024bfb6b0f34c94ca69aa9a216ae17ee116e7d8c3decea8',
 '.orchestration/reports/PREP-DESKTOP-ISOLATION-MANIFEST-001-04/package-index.json': '42b97a5ebb72ce936b8123af3d73a07cc5845783b034583ad61ad730985d34c2',
 '.orchestration/reports/PREP-DESKTOP-ISOLATION-MANIFEST-001-04/manifest.json': '305f08e125cdc5c34b7867ed9f3309713bb37c4cc1f75ff0b1c184cbebbd5f33',
 '.orchestration/reports/PREP-DESKTOP-ISOLATION-MANIFEST-001-04/schema.json': 'f67115a434563a15325fcab757ccc0f933658df7ded5c89c84a288e52810ac76',
 '.orchestration/reports/PREP-DESKTOP-ISOLATION-MANIFEST-001-04/validation.json': '25199e4a5d19b372a5c11d17994d53557e02cdc9401539076354b487df4b88df',
 '.orchestration/reports/PREP-DESKTOP-ISOLATION-MANIFEST-001-04/constraints.json': 'cd8f292b7f110d8eb31fcb9405294c758d5d22d058e85dabf0a10886aebd4eac',
 '.orchestration/reports/PREP-DESKTOP-ISOLATION-MANIFEST-001-04/ui-inputs.json': '18ff4baaa14deba25f11c102bab9ab1b6464bb9b95fe20d13ce0cfdd464a230d',
 '.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03.md': '02101fce1ac2ac92e32048c27e800c375d8fef8dc65a71fb58384d88d6e469dd',
 '.orchestration/handoffs/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03.md': '6cde04a5070e2f76dbc9166e1b04277cb5352b49bd150ff27c89f818ae30b31a',
 '.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03/output-manifest.json': '646cc21cd0d14f6bdfbc1e6cca5c788a6494d86e3cd1cc27b87749cbf0f64e03',
 '.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03/readonly_handle_probe.py': 'de5f7e23ccafcd81343eb409e5881b867126f718400f1ce530c1d56304362e7f',
}

def check(path, digest, size=None, base=ROOT):
    p = Path(path).resolve(strict=True)
    assert p.is_relative_to(base.resolve()), ('scope', str(p))
    if size is not None:
        assert p.stat().st_size == size, ('size', str(p))
    assert p.stat().st_size <= 64 * 1024 * 1024, ('read_cap', str(p))
    h = hashlib.sha256()
    with p.open('rb') as f:
        while chunk := f.read(1024 * 1024):
            h.update(chunk)
    assert h.hexdigest() == digest.lower(), ('hash', str(p), h.hexdigest())

for name, digest in pins.items():
    check(ROOT / name, digest)
index = json.loads((PKG / 'package-index.json').read_text(encoding='utf-8-sig'))
assert index['executionGo'] is False and index['status'] == 'NOT_MATERIALIZED'
assert Path(index['packageRoot']).resolve() == PKG.resolve()
assert len(index['entries']) == 26
assert len({e['file'].casefold() for e in index['entries']}) == 26
for e in index['entries']:
    assert Path(e['file']).name == e['file'], ('nonleaf', e['file'])
    check(PKG / e['file'], e['sha256'], e['size'], PKG)
input_keys = [k for k, v in index.items() if isinstance(v, list) and v and isinstance(v[0], dict) and 'path' in v[0]]
assert len(input_keys) == 1, input_keys
inputs = index[input_keys[0]]
assert len(inputs) == 25
assert len({str(Path(e['path']).resolve()).casefold() for e in inputs}) == 25
for e in inputs:
    check(e['path'], e['sha256'], e.get('size'))
check(index['authority']['path'], index['authority']['sha256'])
print(json.dumps({'result': 'PASS_ARTIFACT_INTEGRITY_ONLY', 'primary_pins': len(pins), 'leaf_artifacts': 26, 'artifact_bytes': sum(e['size'] for e in index['entries']), 'input_pins': len(inputs), 'input_field': input_keys[0], 'authority_pin': 'MATCH', 'owner_scripts': 'NOT_RUN', 'runtime_or_acceptance': 'NOT_RUN'}))

if '--state' in sys.argv:
    sys.path.insert(0, str(ROOT / '.venv/Lib/site-packages'))
    import yaml
    class UniqueLoader(yaml.SafeLoader):
        pass
    def mapping(loader, node, deep=False):
        output = {}
        for k, v in node.value:
            key = loader.construct_object(k, deep=deep)
            assert key not in output, ('duplicate_key', key)
            output[key] = loader.construct_object(v, deep=deep)
        return output
    UniqueLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, mapping)
    state, tasksdoc, ac = [yaml.load((ROOT / '.orchestration' / n).read_text(encoding='utf-8-sig'), Loader=UniqueLoader) for n in ['PROJECT_STATE.yaml', 'TASKS.yaml', 'ACCEPTANCE.yaml']]
    task_list = tasksdoc if isinstance(tasksdoc, list) else tasksdoc['tasks']
    tasks = {t['id']: t for t in task_list}
    assert len(tasks) == len(task_list)
    for tid in ['PREP-DESKTOP-ISOLATION-CAPABILITY-001', 'PREP-DESKTOP-ISOLATION-MANIFEST-001']:
        assert tasks[tid]['status'] == 'READY_FOR_REVIEW'
        assert all(tasks[d]['status'] == 'DONE' for d in tasks[tid]['depends_on'])
    review = tasks['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']
    assert review['status'] in ['READY', 'IN_PROGRESS']
    assert all(tasks[d]['status'] == 'READY_FOR_REVIEW' for d in review['depends_on'])
    assert tasks['PROOF-DESKTOP-EXPORT-001']['status'] == 'BLOCKED'
    assert state['current_phase'] == 3
    phases = ac['phases']
    for phase, status in [(1, 'ACCEPTED'), (2, 'ACCEPTED'), (3, 'IN_PROGRESS')]:
        assert next(p for p in phases if p['phase'] == phase)['status'] == status
    def walk(x):
        if isinstance(x, dict):
            yield x
            for value in x.values():
                yield from walk(value)
        elif isinstance(x, list):
            for value in x:
                yield from walk(value)
    criteria = [x for x in walk(ac) if str(x.get('id', '')).startswith(('AC-DESKTOP-', 'AC-P3-'))]
    assert len(criteria) == 12 and all(x['status'] == 'NOT_RUN' for x in criteria)
    assert set(map(str, state['active_roles'])) == {'01', '08'}
    print(json.dumps({'state': 'PASS', 'unique_yaml_files': 3, 'unique_task_ids': len(tasks), 'desktop_p3_not_run': 12, 'phases': '1/2 ACCEPTED;3 IN_PROGRESS', 'proof': 'BLOCKED', 'review': review['status']}))

if '--rework' in sys.argv:
    assert '--state' not in sys.argv, 'Choose --state or --rework; their review gates differ'
    sys.path.insert(0, str(ROOT / '.venv/Lib/site-packages'))
    import yaml

    class ReworkUniqueLoader(yaml.SafeLoader):
        pass

    def rework_mapping(loader, node, deep=False):
        output = {}
        for k, v in node.value:
            key = loader.construct_object(k, deep=deep)
            assert key not in output, ('duplicate_key', key)
            output[key] = loader.construct_object(v, deep=deep)
        return output

    ReworkUniqueLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, rework_mapping)
    state, tasksdoc, ac = [yaml.load((ROOT / '.orchestration' / n).read_text(encoding='utf-8-sig'), Loader=ReworkUniqueLoader)
                           for n in ['PROJECT_STATE.yaml', 'TASKS.yaml', 'ACCEPTANCE.yaml']]
    task_list = tasksdoc if isinstance(tasksdoc, list) else tasksdoc['tasks']
    tasks = {t['id']: t for t in task_list}
    assert len(tasks) == len(task_list) == 55, ('unique_task_ids', len(tasks), len(task_list))
    capability_id = 'PREP-DESKTOP-ISOLATION-CAPABILITY-001'
    manifest_id = 'PREP-DESKTOP-ISOLATION-MANIFEST-001'
    review_id = 'REVIEW-DESKTOP-ISOLATION-PREPARATION-001'
    # Only these concrete new-scope dependencies are task references. Historical
    # tasks may retain phase predicates such as "PHASE 1 ACCEPTED" unchanged.
    for tid in (capability_id, manifest_id, review_id, 'PROOF-DESKTOP-EXPORT-001'):
        deps = tasks[tid]['depends_on']
        assert len(deps) == len(set(deps)), ('duplicate_dependency', tid)
        assert all(d in tasks for d in deps), ('unknown_dependency', tid, deps)
    design_deps = {'ARCH-DESKTOP-PROOF-ISOLATION-001', 'REVIEW-DESKTOP-PROOF-ISOLATION-001'}
    assert design_deps <= set(tasks[capability_id]['depends_on'])
    assert design_deps | {'PLAN-DESKTOP-DEPENDENCY-COPY-001'} <= set(tasks[manifest_id]['depends_on'])
    for tid in (capability_id, manifest_id):
        assert all(tasks[d]['status'] == 'DONE' for d in tasks[tid]['depends_on']), ('prep_dependency', tid)
    review = tasks[review_id]
    assert set(review['depends_on']) == {capability_id, manifest_id}
    proof = tasks['PROOF-DESKTOP-EXPORT-001']
    assert {'ARCH-DESKTOP-CONTRACT-001', 'REVIEW-DESKTOP-CONTRACT-001', 'FEAS-DESKTOP-SHELL-001', review_id} <= set(proof['depends_on'])
    assert proof['status'] == 'BLOCKED'
    assert review['status'] == 'BLOCKED' and review['review_result'] == 'CHANGES_REQUESTED'

    # Pins are PM-supplied constants; read only these two new review artifacts.
    final = review['final_submission_20261001']
    review_pins = (
        ('report', '.orchestration/reports/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08.md',
         '44ce670ef9db5f61221d1f7704d3e2a3746b01dd4d677ab81a4eb841cabb7478', 25546),
        ('handoff', '.orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08.md',
         '2bf273ec616bed1b70da16737a6022902a693f93e3c49b121d7bd2415ad29db2', 7893),
    )
    for field, name, digest, size in review_pins:
        assert final[field] == name, ('review_path', field)
        assert final[field + '_sha256'] == digest, ('review_pin', field)
        check(ROOT / name, digest, size)
    assert final['result'] == 'CHANGES_REQUESTED'
    assert isinstance(final['pm_check'], str) and final['pm_check'].strip()
    finding_ids = final['required_findings']
    assert isinstance(finding_ids, list) and len(finding_ids) == 3
    assert all(isinstance(fid, str) and fid.strip() for fid in finding_ids)
    assert len(set(finding_ids)) == 3
    required = set(finding_ids)

    # Retain the exact original submission records, independently of r2 work.
    def rework_walk(value):
        if isinstance(value, dict):
            yield value
            for child in value.values():
                yield from rework_walk(child)
        elif isinstance(value, list):
            for child in value:
                yield from rework_walk(child)

    assigned_findings = set()
    for tid, owner in ((capability_id, '03'), (manifest_id, '04')):
        task = tasks[tid]
        assert task['status'] in ('READY', 'IN_PROGRESS'), ('rework_status', tid, task['status'])
        assert task['review_result'] == 'CHANGES_REQUESTED'
        assert str(task['owner']) == owner
        assert task['requested_model'] == 'gpt-6.1-sol' and task['requested_reasoning_effort'] == 'high', ('original_model', tid)
        initial = task['exact_submission_20261001']
        prefix = '.orchestration/'
        for field, folder in (('report', 'reports'), ('handoff', 'handoffs')):
            name = prefix + folder + '/' + tid + '-' + owner + '.md'
            assert initial[field] == name, ('initial_path', tid, field)
            assert initial[field + '_sha256'] == pins[name], ('initial_pin', tid, field)
        initial_digests = {v for record in rework_walk(initial) for k, v in record.items()
                           if k.endswith('_sha256') and isinstance(v, str)}
        preserved_leaves = ('output-manifest.json', 'readonly_handle_probe.py') if owner == '03' else ('package-index.json', 'manifest.json')
        expected_names = [prefix + 'reports/' + tid + '-' + owner + '/' + leaf for leaf in preserved_leaves]
        assert {pins[name] for name in expected_names} <= initial_digests, ('initial_package_pins', tid)
        rework = task['rework_r2_20261001']
        owned = rework['findings']
        assert isinstance(owned, list) and owned and len(owned) == len(set(owned))
        assert set(owned) <= required, ('rework_findings', tid, owned)
        assigned_findings.update(owned)
        assert rework['requested_model'] == 'gpt-6.1-sol'
        assert rework['requested_reasoning_effort'] in ('low', 'medium', 'high', 'xhigh')
        assert rework['actual_model'] == 'unverified'
        for field in ('activation_handoff', 'delivery', 'execution'):
            assert isinstance(rework[field], str) and rework[field].strip(), ('rework_field', tid, field)
    assert assigned_findings == required, ('unassigned_required_findings', required - assigned_findings)

    # OPEN requires explicit current evidence, not merely a historical verdict.
    open_findings = set()
    for document in (state, review, ac):
        for record in rework_walk(document):
            fid = record.get('id', record.get('finding_id'))
            if isinstance(fid, str) and fid in required:
                status = record.get('status')
                if status == 'OPEN':
                    open_findings.add(fid)
                assert not (isinstance(status, str) and status.startswith(('CLOSED', 'ACCEPTED', 'RESOLVED'))), ('finding_not_open', fid, status)
            for key, value in record.items():
                if key in required:
                    status = value.get('status') if isinstance(value, dict) else value
                    if status == 'OPEN':
                        open_findings.add(key)
                    assert not (isinstance(status, str) and status.startswith(('CLOSED', 'ACCEPTED', 'RESOLVED'))), ('finding_not_open', key, status)
                if key == 'open_findings' and isinstance(value, list):
                    open_findings.update(fid for fid in value if isinstance(fid, str) and fid in required)
                if key in ('closed_findings', 'closed_document_findings', 'resolved_findings') and isinstance(value, list):
                    assert not required.intersection(fid for fid in value if isinstance(fid, str)), ('finding_closed', key)
    assert open_findings == required, ('required_findings_open', sorted(open_findings), finding_ids)

    # The original review activation (dc5d938...) and baseline input pins remain
    # historical inputs; r2 activation_handoff fields do not replace them.
    assert state['current_phase'] == 3
    for phase, status in ((1, 'ACCEPTED'), (2, 'ACCEPTED'), (3, 'IN_PROGRESS')):
        matches = [p for p in ac['phases'] if p['phase'] == phase]
        assert len(matches) == 1 and matches[0]['status'] == status, ('phase', phase)
    criteria = [x for x in rework_walk(ac) if str(x.get('id', '')).startswith(('AC-DESKTOP-', 'AC-P3-'))]
    expected_ac = {'AC-DESKTOP-' + str(n).zfill(2) for n in range(1, 9)} | {'AC-P3-' + str(n).zfill(2) for n in range(1, 5)}
    assert len(criteria) == 12 and {x['id'] for x in criteria} == expected_ac
    assert all(x['status'] == 'NOT_RUN' for x in criteria)
    assert set(map(str, state['active_roles'])) == {'01', '03', '04'}
    assert set(map(str, state['conditional_roles'])) == {'08'}
    print(json.dumps({'rework': 'PASS', 'unique_yaml_files': 3, 'unique_task_ids': 55,
                      'review_artifact_pins': 2, 'required_findings_open': finding_ids,
                      'initial_submissions': 'PRESERVED', 'desktop_p3_not_run': 12,
                      'phases': '1/2 ACCEPTED;3 IN_PROGRESS', 'proof': 'BLOCKED',
                      'review': 'BLOCKED/CHANGES_REQUESTED', 'owner_scripts': 'NOT_RUN',
                      'runtime_or_acceptance': 'NOT_RUN'}))
