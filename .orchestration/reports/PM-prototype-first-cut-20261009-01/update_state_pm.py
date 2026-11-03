# PM-reviewed correction before first execution: preserve draft, use one authoritative master record, and avoid known Windows cross-API ctime mismatch. No target runtime.
"""PM saved-data updater DRAFT: NOT_RUN; review before any execution.

Support design: medium / requested gpt-6.1-sol medium / actual unverified.
Only PM, holding exclusive ownership of all four shared files, may invoke after
review with --pm-reviewed-single-writer. This acknowledgement cannot establish
writer identity or provide a cross-file transaction. No runtime, role dispatch,
acceptance promotion, deletion, retry loop, commit or push is implemented.

PM supplies the existing OLD_DIR authoritative record.json: the complete original Q0 record plus
prototype_first_cut_20261009.tasks. Original record.tasks retains its exact four
IDs. Prototype tasks has exactly the three existing IDs and metadata containing
owner, revision, status, goal, scope, dependency; other metadata is carried only
in the identical embedded record, never copied onto historical task rows.

Protected before files are pinned to draft inputs. sync-before is a separate,
exclusive first-write snapshot, never a replacement baseline. An interrupted
multi-file replace can leave partial publication: STOP, preserve evidence and
require PM disposition; do not rerun or roll back automatically. Unused temporary
files remain on failure. os.replace consumes only this invocation's named files
inside the approved project, solely for the authorized shared-state update.
"""
import copy
import hashlib
import json
import os
import pathlib
import re
import stat
import sys

ROOT = pathlib.Path('C:/Dev/qa-visual-automation')
OLD_DIR = ROOT / '.orchestration/reports/PM-q0-management-preparation-20261005-01'
DIR = ROOT / '.orchestration/reports/PM-prototype-first-cut-20261009-01'
BASE_DIR = OLD_DIR / 'before'
SNAP_DIR = DIR / 'sync-before'
RECORD = OLD_DIR / 'record.json'
KEY = 'q0_management_preparation_20261005'
PROTOTYPE = 'prototype_first_cut_20261009'
NAMES = ('PROJECT_STATE.yaml', 'TASKS.yaml', 'ACCEPTANCE.yaml', 'DECISIONS.md')
OLD_IDS = frozenset((
    'ARCH-DESKTOP-Q0-SPEC-001', 'REVIEW-DESKTOP-Q0-SPEC-001',
    'PREP-DESKTOP-ISOLATION-CAPABILITY-001',
    'REVIEW-DESKTOP-ISOLATION-PREPARATION-001',
))
NEW_IDS = frozenset(('BACKEND-OCR-001', 'FRONTEND-OCR-001', 'OCR-001'))
STATUSES = frozenset(('READY', 'IN_PROGRESS', 'READY_FOR_REVIEW', 'DONE', 'BLOCKED'))
LIMIT = 1048576
BASE_HASHES = {
    'PROJECT_STATE.yaml': '1e6e1b75b3c06e2ea534b564582fd73f0d6ed1944302b0cf33b376ba0357d24b',
    'TASKS.yaml': '3e2905a1fed5265c976ba771b25dbd8bf5e5df5a7e77d5dbe50fab0a4212f23f',
    'ACCEPTANCE.yaml': 'fc04b5ac7c9de3a4e9ed9f409f2f1408a47e1ad1500e40752dab034517466e23',
    'DECISIONS.md': 'b3dda5218154ebf45377ca3d60dadc7eb169abaf0cef5938d47f75075693434d',
}
LEGACY_NOTE = b'\n2026-10-05 PM direct human Q0 management-admission preparation choice confirmed. Existing66IDs reused for genuinely new revision;old accepted evidence retained;only02 amendment active,dependent review/preparation blocked;no actualquery/security/VM/copy/build.\n'
NOTE = b'\n2026-10-05 PM direct human Q0 management-admission preparation choice confirmed. Existing66IDs reused for genuinely new revision;old accepted evidence retained;current stage/dependencies follow this exact record;no actualquery/security/VM/copy/build.\n'


def require(condition, reason):
    if not condition:
        raise RuntimeError('STOP: ' + reason)


def checked_path(path):
    path = pathlib.Path(os.path.abspath(path))
    require(path == ROOT or ROOT in path.parents, 'path outside project')
    for ancestor in (path, *path.parents):
        info = ancestor.lstat()
        require(not stat.S_ISLNK(info.st_mode) and
                not (getattr(info, 'st_file_attributes', 0) & 0x400),
                'symlink/reparse path')
    return path


def signature(info):
    return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns,
            info.st_ctime_ns)


def read(path):
    path = checked_path(path)
    initial = path.stat()
    require(stat.S_ISREG(initial.st_mode) and initial.st_size <= LIMIT,
            'not a regular bounded file')
    with path.open('rb') as stream:
        opened = os.fstat(stream.fileno())
        data = stream.read(LIMIT + 1)
        stream.seek(0)
        repeated = stream.read(LIMIT + 1)
        final = os.fstat(stream.fileno())
    checked_path(path)
    # Windows lstat/stat and fstat can disagree on ctime; retain full stability
    # within each API and compare matching cross-API identity/size/mtime only.
    cross = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns,
                       getattr(s, 'st_file_attributes', 0))
    require(signature(initial) == signature(path.stat()) and
            signature(opened) == signature(final) and
            cross(initial) == cross(opened) and data == repeated and len(data) <= LIMIT,
            'unstable file read')
    return data


def exists(path):
    checked_path(path.parent)
    try:
        path.lstat()
    except FileNotFoundError:
        return False
    checked_path(path)
    return True


def create_exclusive(path, data):
    require(len(data) <= LIMIT, 'output exceeds 1 MiB')
    checked_path(path.parent)
    require(not exists(path), 'exclusive destination already exists')
    with path.open('xb') as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())
    require(read(path) == data, 'exclusive output readback mismatch')


def json_pairs(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'duplicate JSON key')
        result[key] = value
    return result


def parse_record(data):
    raw = data.rstrip(b'\r\n')
    require(raw and b'\n' not in raw and b'\r' not in raw,
            'record must be single-line JSON, optional trailing newline')
    result = json.loads(raw, object_pairs_hook=json_pairs)
    require(isinstance(result, dict), 'record must be a mapping')
    return result, raw


def validate_record(record, original_tasks, prototype_required=False):
    require(isinstance(record.get('tasks'), dict) and
            set(record['tasks']) == OLD_IDS, 'original four record task IDs changed')
    require(isinstance(record.get('revision'), str) and record['revision'],
            'original record revision missing')
    for tid in OLD_IDS:
        metadata = record['tasks'][tid]
        require(isinstance(metadata, dict) and metadata.get('status') in STATUSES,
                'original task metadata/status invalid')
        require(isinstance(metadata.get('revision', record['revision']), str) and
                metadata.get('revision', record['revision']), 'original revision invalid')
        if record.get('row_review_result_updates') and 'review_result' in original_tasks[tid]:
            require(metadata.get('review_result') in (None, 'ACCEPTED', 'CHANGES_REQUESTED'),
                    'original review_result invalid')
    updates = record.get('project_state_updates', {})
    require(isinstance(updates, dict) and set(updates) in (
        {'current_milestone', 'blocked_tasks'},
        {'current_milestone', 'blocked_tasks', 'active_roles', 'waiting_roles'}),
        'only existing project_state_updates key sets allowed')
    if prototype_required:
        require(PROTOTYPE in record, 'prototype record missing')
        require(isinstance(updates['blocked_tasks'], list) and
                {'PROOF-DESKTOP-EXPORT-001', 'REVIEW-OCR-001'} <= set(updates['blocked_tasks']),
                'PROOF and final OCR review must remain project blockers')
    if PROTOTYPE not in record:
        return
    prototype = record[PROTOTYPE]
    require(isinstance(prototype, dict) and isinstance(prototype.get('tasks'), dict) and
            set(prototype['tasks']) == NEW_IDS, 'prototype tasks must have exact three IDs')
    for tid in NEW_IDS:
        metadata = prototype['tasks'][tid]
        require(isinstance(metadata, dict) and
                {'owner', 'revision', 'status', 'goal', 'scope', 'dependency'} <= set(metadata),
                'prototype metadata requires owner/revision/status/goal/scope/dependency')
        require(metadata['owner'] == original_tasks[tid]['owner'], 'prototype owner changed')
        require(metadata['status'] in STATUSES, 'prototype status invalid')
        for key in ('revision', 'goal', 'scope'):
            require(isinstance(metadata[key], str) and metadata[key],
                    'prototype revision/goal/scope must be nonempty strings')
        # dependency's shape is PM-supplied; no new dependency schema is invented.


def task_index(document):
    rows = document['tasks']
    require(isinstance(rows, list) and len(rows) == 66, 'baseline task count must be 66')
    ids = [row['id'] for row in rows]
    require(len(set(ids)) == 66, 'duplicate task IDs')
    return {row['id']: row for row in rows}


def projected(name, original, record, original_tasks):
    expected = copy.deepcopy(original)
    if record is None:
        return expected
    if name == 'PROJECT_STATE.yaml':
        expected.update(record.get('project_state_updates', {}))
    if name == 'TASKS.yaml':
        for row in expected['tasks']:
            tid = row['id']
            if tid in OLD_IDS:
                if record.get('row_review_result_updates') and 'review_result' in row:
                    row['prior_review_result_20261005'] = row['review_result']
                    row['review_result'] = record['tasks'][tid].get('review_result')
                row.update(status=record['tasks'][tid]['status'],
                           prior_status_20261005='DONE',
                           current_revision_20261005=record['tasks'][tid].get('revision', record['revision']))
            if PROTOTYPE in record and tid in NEW_IDS:
                row.update(status=record[PROTOTYPE]['tasks'][tid]['status'],
                           prior_status_20261009=original_tasks[tid]['status'],
                           current_revision_20261009=record[PROTOTYPE]['tasks'][tid]['revision'])
        indexed = task_index(expected)
        require(list(indexed) == list(original_tasks), 'baseline task IDs/order changed')
        for tid in ('PROOF-DESKTOP-EXPORT-001', 'REVIEW-OCR-001'):
            require(indexed[tid]['status'] == 'BLOCKED', 'protected task unblocked')
    return expected


def main():
    require(pathlib.Path.cwd() == ROOT, 'cwd must be exact project root')
    require(sys.argv[1:] == ['--pm-reviewed-single-writer'],
            'PM review and exclusive shared-file ownership required; draft is NOT_RUN')
    # Saved-data YAML parsing only, never import the old updater or project runtime.
    sys.path.insert(0, str(ROOT / '.venv/Lib/site-packages'))
    import yaml

    class UniqueLoader(yaml.SafeLoader):
        pass

    def yaml_mapping(loader, node, deep=False):
        loader.flatten_mapping(node)
        mapping = {}
        for key_node, value_node in node.value:
            key = loader.construct_object(key_node, deep=deep)
            require(key not in mapping, 'duplicate YAML mapping key')
            mapping[key] = loader.construct_object(value_node, deep=deep)
        return mapping

    UniqueLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, yaml_mapping)

    def load_yaml(data):
        return yaml.load(data.decode('utf-8-sig'), Loader=UniqueLoader)

    baseline = {name: read(BASE_DIR / name) for name in NAMES}
    for name, data in baseline.items():
        require(hashlib.sha256(data).hexdigest() == BASE_HASHES[name],
                'protected baseline differs from draft input: ' + name)
    originals = {name: load_yaml(baseline[name]) for name in NAMES[:3]}
    require(all(KEY not in doc for doc in originals.values()), 'baseline already contains Q0 record')
    original_tasks = task_index(originals['TASKS.yaml'])
    require(OLD_IDS | NEW_IDS <= set(original_tasks), 'required baseline task missing')
    require(all(original_tasks[tid]['status'] == 'DONE' for tid in OLD_IDS),
            'original four baseline statuses changed')
    require({tid: original_tasks[tid]['status'] for tid in NEW_IDS} == {
        'BACKEND-OCR-001': 'BLOCKED', 'FRONTEND-OCR-001': 'READY_FOR_REVIEW',
        'OCR-001': 'READY_FOR_REVIEW'}, 'prototype historical statuses changed')
    require(all('prior_status_20261009' not in original_tasks[tid] and
                'current_revision_20261009' not in original_tasks[tid] for tid in NEW_IDS),
            'prototype fields already in protected baseline')
    record_bytes = read(RECORD)
    record, raw = parse_record(record_bytes)
    validate_record(record, original_tasks, prototype_required=True)
    line = KEY.encode() + b': ' + raw + b'\n'
    current = {name: read(ROOT / '.orchestration' / name) for name in NAMES}

    def validate_bundle(bundle):
        previous = []
        for name in NAMES:
            cur = bundle[name]
            if name.endswith('.yaml'):
                now = load_yaml(cur)
                require(isinstance(now, dict), 'shared YAML root must be a mapping')
                if KEY in now:
                    prior = now.pop(KEY)
                    validate_record(prior, original_tasks)
                    previous.append(prior)
                    require(now == projected(name, originals[name], prior, original_tasks),
                            'shared user diff or incompatible prior record: ' + name)
                else:
                    require(cur == baseline[name], 'shared file differs from baseline: ' + name)
            else:
                if cur == baseline[name]:
                    continue
                prefix = next((baseline[name] + note for note in (NOTE, LEGACY_NOTE)
                               if cur.startswith(baseline[name] + note)), None)
                require(prefix is not None, 'DECISIONS baseline or note changed')
                tail = cur[len(prefix):]
                require(tail.startswith(KEY.encode() + b': ') and len(tail.splitlines()) == 1,
                        'DECISIONS unexpected appended data')
                prior, unused = parse_record(tail[len(KEY) + 2:])
                validate_record(prior, original_tasks)
                previous.append(prior)
        require(not previous or len(previous) == 4 and
                all(value == previous[0] for value in previous),
                'four embedded prior records are not identical')

    validate_bundle(current)

    def replace_root(body, key, value):
        pattern = rb'^' + key.encode() + rb':[\s\S]*?(?=^[A-Za-z_][A-Za-z0-9_]*:|\Z)'
        matches = list(re.finditer(pattern, body, re.M))
        require(len(matches) == 1, 'root field is not uniquely anchored')
        match = matches[0]
        replacement = yaml.safe_dump({key: value}, sort_keys=False, allow_unicode=True).encode('utf-8')
        return body[:match.start()] + replacement + body[match.end():]

    def row_fields(fields):
        dumped = yaml.safe_dump(fields, sort_keys=False, allow_unicode=True).encode('utf-8')
        return b'\n'.join(b'  ' + fragment for fragment in dumped.splitlines())

    def replace_task(body, tid):
        pattern = (rb'^- id: ' + re.escape(tid.encode()) +
                   rb'\r?\n[\s\S]*?(?=^- id: |^[A-Za-z_][A-Za-z0-9_]*:|\Z)')
        matches = list(re.finditer(pattern, body, re.M))
        require(len(matches) == 1, 'task is not uniquely anchored: ' + tid)
        match = matches[0]
        block = match.group(0)
        old = original_tasks[tid]
        if tid in OLD_IDS:
            metadata = record['tasks'][tid]
            fields = {'status': metadata['status'], 'prior_status_20261005': 'DONE',
                      'current_revision_20261005': metadata.get('revision', record['revision'])}
        else:
            metadata = record[PROTOTYPE]['tasks'][tid]
            fields = {'status': metadata['status'], 'prior_status_20261009': old['status'],
                      'current_revision_20261009': metadata['revision']}
        statuses = list(re.finditer(rb'^  status: ' + re.escape(old['status'].encode()) + rb'\r?$', block, re.M))
        require(len(statuses) == 1, 'baseline row status is not unique: ' + tid)
        status_match = statuses[0]
        changed = block[:status_match.start()] + row_fields(fields) + block[status_match.end():]
        if tid in OLD_IDS and record.get('row_review_result_updates') and 'review_result' in old:
            reviews = list(re.finditer(rb'^  review_result:.*\r?$', changed, re.M))
            require(len(reviews) == 1, 'original review_result is not uniquely anchored')
            review_match = reviews[0]
            fields = {'review_result': metadata.get('review_result'),
                      'prior_review_result_20261005': old['review_result']}
            changed = changed[:review_match.start()] + row_fields(fields) + changed[review_match.end():]
        return body[:match.start()] + changed + body[match.end():]

    planned = {}
    for name in NAMES:
        body = baseline[name]
        if name == 'PROJECT_STATE.yaml':
            for key, value in record['project_state_updates'].items():
                body = replace_root(body, key, value)
        elif name == 'TASKS.yaml':
            for tid in sorted(OLD_IDS | NEW_IDS):
                body = replace_task(body, tid)
        if name.endswith('.yaml'):
            result = body + (b'' if body.endswith(b'\n') else b'\n') + line
            parsed = load_yaml(result)
            require(parsed.pop(KEY) == record, 'embedded output record mismatch')
            require(parsed == projected(name, originals[name], record, original_tasks),
                    'output differs from exact allowed projection')
        else:
            result = baseline[name] + NOTE + line
        require(len(result) <= LIMIT, 'planned output exceeds 1 MiB')
        planned[name] = result
    validate_bundle(planned)

    snapshots = None
    published = set()

    def guard():
        require(read(RECORD) == record_bytes, 'PM record changed after preparation')
        for name in NAMES:
            require(read(BASE_DIR / name) == baseline[name], 'protected baseline changed')
            expected = planned[name] if name in published else current[name]
            require(read(ROOT / '.orchestration' / name) == expected, 'shared file changed during update')
        if snapshots is not None:
            for name in NAMES:
                require(read(SNAP_DIR / name) == snapshots[name], 'sync-before snapshot changed')

    guard()
    if exists(SNAP_DIR):
        require(stat.S_ISDIR(SNAP_DIR.stat().st_mode), 'sync-before is not a directory')
        snapshots = {name: read(SNAP_DIR / name) for name in NAMES}
        validate_bundle(snapshots)
    else:
        checked_path(SNAP_DIR.parent)
        SNAP_DIR.mkdir()  # Exclusive directory reservation; no retry after failure.
        checked_path(SNAP_DIR)
        for name in NAMES:
            guard()
            create_exclusive(SNAP_DIR / name, current[name])
        snapshots = dict(current)
    guard()
    temporary = {}
    for name in NAMES:
        guard()
        target = ROOT / '.orchestration' / name
        temp = target.with_name(target.name + '.prototype-first-cut-pm.tmp')
        create_exclusive(temp, planned[name])
        temporary[name] = temp
    guard()
    for name in NAMES:
        guard()
        target = ROOT / '.orchestration' / name
        require(read(temporary[name]) == planned[name], 'temporary output changed')
        checked_path(target)
        os.replace(temporary[name], target)
        published.add(name)
        require(read(target) == planned[name], 'atomic replacement readback mismatch')
    guard()
    validate_bundle({name: read(ROOT / '.orchestration' / name) for name in NAMES})
    print(json.dumps({'status': 'PASS', 'scope': 'SAVED_DATA_NAMED_REVISION_ONLY',
                      'task_count': 66, 'old_accepted_evidence_preserved': True,
                      'records_equal': True,
                      'sha256': {name: hashlib.sha256(planned[name]).hexdigest() for name in NAMES}},
                     separators=(',', ':')))


if __name__ == '__main__':
    try:
        main()
    except Exception as error:
        print('STOP: ' + type(error).__name__ + ': ' + str(error), file=sys.stderr)
        sys.exit(1)