# PM r2 finite metadata-comparison correction after 812adc/exit1; original retained. Diagnostic3b9e4d confirms Windows cross-API ctime difference only, both same-API signatures stable. No original helper re-invocation, no candidate/runtime retry.
"""WRITE-ONLY preparation; future execution by PM's bookkeeping interpreter only.

One argument: a named relative expected-review-final*.json inside ROOT, newly
prepared by PM after reading the review tool final. Required fields:
revision, reviewer_execution {id, status: completed, error: null},
reviewer_final_message_id, report/handoff {path, bytes, sha256}, verdict,
whole_pair_read_receipt {report: same pin, handoff: same pin,
                         whole_text_read: true, pair_bytes: sum}, findings.
Additional tool metadata is retained; duplicate JSON keys/nonfinite numbers fail.
These supplied seals are PM assertions from an external tool final, not a tool
signature or independently authenticated execution evidence. No tool is queried.
Only saved JSON, strict UTF8, whole text, byte counts and SHA256 are checked.
No candidate imports, parsing, semantic/diff/guard review or behavior execution.
Failure stops once; no retry, alternate runtime, cleanup, deletion or state patch.
"""
import hashlib
import json
import os
import pathlib
import stat
import sys

ROOT = pathlib.Path('C:/Dev/qa-visual-automation')
PM = '.orchestration/reports/PM-first-execution-route-20261009-01/'
REVISION = 'host-errors-bound-source-20261009-01'
OWNER = 'PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-' + REVISION
PACKAGE = '.orchestration/reports/' + OWNER
REVIEW = 'REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-' + REVISION
REPORT = '.orchestration/reports/' + REVIEW + '.md'
HANDOFF = '.orchestration/handoffs/' + REVIEW + '.md'
ACCEPTED = 'ACCEPTED_INERT_BOUND_SOURCE_PREPARATION_ONLY_WITH_BEHAVIOR_NOT_RUN'
OUT = PM + 'host-errors-bound-source-review-intake-r2-receipt.json'
MIB = 1048576
PRIOR_PIN = dict(path=PM + 'host-errors-bound-source-intake-receipt.json',
                 bytes=2777,
                 sha256='b8d44eb2b0359b6f89029e095097b420c5ecfba6eaab65c95def0acf431c0d71')
INTEGRITY_PIN = dict(path=PACKAGE + '/publication-integrity.json', bytes=51629,
                     sha256='a51619f0210a667b923800f36b7e7a87a9cc8680e7b346ac6f28d86633ad0bab')
MANIFEST_PIN = dict(path=PACKAGE + '/wrapper-inputs.json', bytes=18695,
                    sha256='8cdda3ecd0021332af4b0fd5990bdf94d0263a676bff7070ab8aa2784f4b97ab')
OWNER_PATHS = {'.orchestration/reports/' + OWNER + '.md',
               '.orchestration/handoffs/' + OWNER + '.md'}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def relative_path(value):
    require(isinstance(value, str) and 0 < len(value) <= 512,
            'invalid relative path string')
    p = pathlib.PurePosixPath(value)
    require('\\' not in value and ':' not in value and '\x00' not in value
            and not p.is_absolute() and p.as_posix() == value
            and all(part not in ('', '.', '..') and not part.endswith((' ', '.'))
                    for part in value.split('/')), 'noncanonical/root-escaping path')
    return ROOT.joinpath(*p.parts)


def ancestry(p, regular=True):
    require(p == ROOT or ROOT in p.parents, 'outside root')
    chain = [p, *p.parents]
    for node in chain:
        s = node.lstat()
        require(not stat.S_ISLNK(s.st_mode)
                and not (getattr(s, 'st_file_attributes', 0) & 0x400),
                'symlink/reparse ancestry: ' + str(node))
        if node == p and regular:
            require(stat.S_ISREG(s.st_mode), 'not a regular file')
        else:
            require(stat.S_ISDIR(s.st_mode), 'not a directory ancestor')
    return p.lstat()


def signature(s):
    return (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns,
            s.st_ctime_ns, getattr(s, 'st_file_attributes', 0))


def cross_api_signature(s):
    # Windows path lstat and descriptor fstat may expose distinct ctime values.
    # Preserve full within-API stability checks; cross-API comparison uses the
    # matching file identity/type/size/mtime/attributes, excluding only ctime.
    return (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns,
            getattr(s, 'st_file_attributes', 0))


def read_saved(path, cap):
    """Two sequential bounded full reads, descriptor/path checks, no scans.

    These checks detect ordinary drift; they are not an atomicity/containment
    proof against an adversarial concurrent filesystem replacement.
    """
    require(type(cap) is int and 0 < cap <= MIB, 'invalid read cap')
    p = relative_path(path)
    before = ancestry(p)
    require(before.st_size <= cap, 'file exceeds cap: ' + path)
    passes = []
    for _ in range(2):
        pre = ancestry(p)
        require(signature(pre) == signature(before), 'file drift before read')
        with p.open('rb') as stream:
            opened = os.fstat(stream.fileno())
            require(cross_api_signature(opened) == cross_api_signature(before), 'descriptor identity drift')
            data = stream.read(cap + 1)
            after_fd = os.fstat(stream.fileno())
        after = ancestry(p)
        require(len(data) <= cap and len(data) == before.st_size,
                'oversized/incomplete read')
        require(signature(after_fd) == signature(opened)
                and signature(after) == signature(before), 'file drift after read')
        data.decode('utf-8', errors='strict')
        passes.append(data)
    require(passes[0] == passes[1], 'sequential reads differ')
    return passes[0]


def seal(path, data):
    return dict(path=path, bytes=len(data), sha256=hashlib.sha256(data).hexdigest())


def validate_pin(pin):
    require(isinstance(pin, dict) and set(pin) == {'path', 'bytes', 'sha256'},
            'pin must have exactly path/bytes/sha256')
    relative_path(pin['path'])
    require(type(pin['bytes']) is int and 0 <= pin['bytes'] <= MIB,
            'invalid pin byte count')
    h = pin['sha256']
    require(isinstance(h, str) and len(h) == 64
            and all(c in '0123456789abcdef' for c in h), 'invalid SHA256')
    return pin


def checked(pin, cap=MIB):
    validate_pin(pin)
    data = read_saved(pin['path'], cap)
    require(seal(pin['path'], data) == pin, 'external seal mismatch: ' + pin['path'])
    return data


def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'duplicate JSON key: ' + key)
        result[key] = value
    return result


def reject_constant(value):
    raise ValueError('nonfinite JSON number: ' + value)


def load_json(data):
    return json.loads(data.decode('utf-8', errors='strict'),
                      object_pairs_hook=unique_pairs, parse_constant=reject_constant)


def nonempty_string(value):
    return isinstance(value, str) and 0 < len(value.strip()) <= 4096


def pin_list(items, count):
    require(isinstance(items, list) and len(items) == count, 'wrong pin count')
    result = {}
    for item in items:
        validate_pin(item)
        require(item['path'] not in result, 'duplicate pin path')
        result[item['path']] = item
    return result


def main():
    require(pathlib.Path.cwd() == ROOT and len(sys.argv) == 2,
            'run from exact root with one saved-final JSON argument')
    input_path = sys.argv[1]
    input_file = relative_path(input_path)
    require(input_file.name.startswith('expected-review-final')
            and input_file.suffix == '.json', 'expected-review-final JSON required')
    require(input_path not in {OUT, PRIOR_PIN['path'], INTEGRITY_PIN['path'],
                              MANIFEST_PIN['path']}, 'input/output collision')
    raw_input = read_saved(input_path, 32768)
    expected = load_json(raw_input)
    require(isinstance(expected, dict), 'expected-final must be an object')
    for field in ('revision', 'reviewer_execution', 'reviewer_final_message_id',
                  'report', 'handoff', 'verdict', 'whole_pair_read_receipt', 'findings'):
        require(field in expected, 'missing expected-final field: ' + field)
    require(expected['revision'] == REVISION, 'wrong review revision')
    execution = expected['reviewer_execution']
    require(isinstance(execution, dict) and nonempty_string(execution.get('id'))
            and execution.get('status') == 'completed' and 'error' in execution
            and execution['error'] is None, 'review execution not completed/error-null')
    require(nonempty_string(expected['reviewer_final_message_id']), 'missing final id')
    verdict = expected['verdict']
    require(verdict in (ACCEPTED, 'CHANGES_REQUESTED'), 'unsupported source verdict')
    findings = expected['findings']
    require(isinstance(findings, list) and len(findings) <= 128, 'unbounded findings')
    require(findings == [] if verdict == ACCEPTED else len(findings) > 0,
            'accepted needs empty findings; changes requested needs nonempty findings')
    if verdict == 'CHANGES_REQUESTED':
        require(all((isinstance(f, dict) and bool(f)) or nonempty_string(f)
                    for f in findings), 'findings must be nonempty objects or strings')
    report = validate_pin(expected['report'])
    handoff = validate_pin(expected['handoff'])
    require(report['path'] == REPORT and handoff['path'] == HANDOFF,
            'review pair paths must match fixed independent08 pair')
    pair_bytes = report['bytes'] + handoff['bytes']
    require(0 < pair_bytes <= 32768, 'review pair exceeds 32768 bytes')
    whole_receipt = expected['whole_pair_read_receipt']
    require(isinstance(whole_receipt, dict)
            and whole_receipt.get('report') == report
            and whole_receipt.get('handoff') == handoff
            and whole_receipt.get('whole_text_read') is True
            and type(whole_receipt.get('pair_bytes')) is int
            and whole_receipt['pair_bytes'] == pair_bytes,
            'PM external whole-pair receipt must bind both exact seals')
    for pin in (report, handoff):
        text = checked(pin, 32768).decode('utf-8', errors='strict')
        require(REVISION in text and verdict in text,
                'revision/verdict absent from whole review text')

    prior = load_json(checked(PRIOR_PIN, 4096))
    i = load_json(checked(INTEGRITY_PIN, 65536))
    require(prior['status'] == 'PASS_PM_EXACT_BOUND_SOURCE_SAVED_DATA_INTAKE_ONLY'
            and prior['integrity'] == INTEGRITY_PIN
            and prior['manifest'] == MANIFEST_PIN, 'prior intake identity mismatch')
    m = load_json(checked(MANIFEST_PIN, 27000))
    require(i['revision'] == m['revision'] == REVISION
            and i['package'] == m['package'] == PACKAGE
            and i['root'] == ROOT.as_posix(), 'current JSON identity mismatch')
    require(i['status'] == m['executionStatus'] == 'SOURCE_PREPARATION_ONLY_NOT_RUN'
            and i['owner_source_status'] == m['owner_source_status'] == 'READY_FOR_REVIEW',
            'current source status changed')
    require(i['commandStatus'] == 'NO_EXECUTION_COMMAND' and 'exactCommand' not in i
            and 'trialAdmission' not in m
            and i['PMFinalActivation'] == 'NOT_CREATED_NOT_AUTHORIZED',
            'current execution authority is forbidden')
    for obj in (m, i):
        for key in ('user_run_authorized', 'new_grant_authorized', 'newIntentCreated',
                    'newReservationCreated', 'newEvidenceCreated', 'newExternalFinalCreated'):
            require(obj['sourcePreparation'][key] is False, 'source flag changed: ' + key)
        for key in ('userCommandActivated', 'arbitraryCommandAllowed', 'retryAllowed'):
            require(obj['fixedLaunch'][key] is False, 'launch flag changed: ' + key)
    require(m['actual'] is None and m['completeness']['caseIds'] == [], 'actual/case drift')
    source = m['artifacts']
    require(isinstance(source, list) and len(source) == 22
            and i['sourceBindings'] == source
            and i['consumerSourceBindings'] == m['sourceBindings'], 'source binding drift')
    source_pins = {}
    for item in source:
        require(isinstance(item, dict) and set(item) == {'name', 'bytes', 'sha256'}
                and isinstance(item['name'], str) and '/' not in item['name']
                and '\\' not in item['name'], 'invalid artifact')
        p = dict(path=PACKAGE + '/' + item['name'], bytes=item['bytes'], sha256=item['sha256'])
        validate_pin(p)
        require(p['path'] not in source_pins, 'duplicate source name')
        source_pins[p['path']] = p
    outputs = pin_list(i['outputs'], 25)
    require(set(outputs) == set(source_pins) | {MANIFEST_PIN['path']} | OWNER_PATHS
            and outputs[MANIFEST_PIN['path']] == MANIFEST_PIN, 'declared output domain drift')
    for path, pin in source_pins.items():
        require(outputs[path] == pin, 'artifact/output seal disagreement')
    for pin in outputs.values():
        checked(pin)
    require({p['path']: p for p in prior['owner_pair']}
            == {p: outputs[p] for p in OWNER_PATHS}, 'owner pair changed')
    for key in ('wrapper', 'preflight'):
        require(prior[key] == outputs[prior[key]['path']], 'prior consumer seal changed')
    require(prior['both_entry_veto_prefixes_match'] is True
            and prior['accepted_wrapper_inverse_text_exact'] is True,
            'prior entry-guard evidence unavailable')

    core = pin_list(m['inputs'], 31)
    authority = pin_list(m['currentAuthority'], 5)
    union = dict(core)
    for path, pin in authority.items():
        require(path not in union or union[path] == pin, 'overlap seal conflict')
        union[path] = pin
    require(len(union) == 35, 'current union size changed')
    for pin in union.values():
        checked(pin)
    cb = sum(p['bytes'] for p in core.values())
    ab = sum(p['bytes'] for p in authority.values())
    ub = sum(p['bytes'] for p in union.values())
    mb = MANIFEST_PIN['bytes']
    domains = i['currentInputDomains']
    require(domains['manifest'] == MANIFEST_PIN
            and domains['core']['pins'] == 'sealed manifest inputs'
            and domains['sourceAuthority']['pins'] == 'sealed manifest currentAuthority'
            and domains['globalInput1MiBClaim'] is False, 'domain reference changed')
    require(cb == m['inputBytes'] == prior['current_core_bytes'] == 905548
            and ab == m['authorityBytes'] == prior['current_source_authority_bytes'] == 30515
            and ub == prior['unique_current_external_bytes'] == 924992,
            'current byte totals changed')
    for key, count, size in (('core', 31, cb), ('sourceAuthority', 5, ab), ('context', 35, ub)):
        require(domains[key]['paths'] == count and domains[key]['bytes'] == size,
                'integrity domain totals differ')
    require(domains['sourceAuthority']['status'] == 'INERT_SOURCE_PREPARATION_ONLY'
            and domains['context']['cap'] == MIB, 'domain authority/cap changed')
    nonself = sum(p['bytes'] for p in outputs.values())
    owner_bytes = sum(outputs[p]['bytes'] for p in OWNER_PATHS)
    source_bytes = sum(p['bytes'] for p in source_pins.values())
    whole = nonself + INTEGRITY_PIN['bytes']
    b = i['budgets']
    for key, value in (('currentCore', cb), ('currentSourceAuthority', ab), ('manifest', mb),
                       ('source22', source_bytes), ('ownPair', owner_bytes),
                       ('nonself25Bytes', nonself), ('corePacket', cb + mb),
                       ('authorityPacket', ab + mb), ('sourceContextPaths', 35),
                       ('sourceContextBytes', ub), ('manifestLimit', 27000),
                       ('effectiveManifestLimit', 27000), ('corePacketLimit', MIB),
                       ('authorityPacketLimit', 65536), ('integrityLimit', 65536),
                       ('ownPairLimit', 32768), ('wholePackagePairLimit', MIB),
                       ('inventoryLimit', 131072), ('sourceContextLimit', MIB)):
        require(b[key] == value, 'budget mismatch: ' + key)
    inventory = outputs[PACKAGE + '/expected-case-inventory.json']['bytes']
    require(inventory == b['inventoryBytes'] == 111470 and inventory <= 131072,
            'inventory bytes/cap changed')
    require(nonself == prior['nonself_bytes'] == 752844
            and owner_bytes == prior['pair_bytes'] == 16734
            and whole == prior['package_pair_bytes'] == 804473
            and cb + mb == prior['core_packet_bytes'] == 924243
            and ab + mb == prior['authority_packet_bytes'] == 49210,
            'prior intake totals changed')
    require(cb + mb <= MIB and ab + mb <= 65536 and ub <= MIB
            and mb <= min(27000, MIB - cb, 65536 - ab)
            and owner_bytes <= 32768 and whole <= MIB, 'current caps exceeded')
    require(prior['outputs_checked'] == 26 and prior['declared_package_leaves'] == 24
            and prior['current_core_paths'] == 31
            and prior['current_source_authority_paths'] == 5
            and prior['unique_current_external_paths'] == 35, 'prior domain count drift')

    receipt = dict(
        schema='pm-host-errors-bound-source-review-intake/1', revision=REVISION,
        status='PASS_PM_SAVED_SOURCE_REVIEW_INTAKE_ONLY', verdict=verdict,
        expected_review_final=seal(input_path, raw_input),
        reviewer_execution=execution,
        reviewer_final_message_id=expected['reviewer_final_message_id'],
        report=report, handoff=handoff, whole_pair_read_receipt=whole_receipt,
        review_pair_bytes=pair_bytes, findings=findings,
        prior_intake=PRIOR_PIN, integrity=INTEGRITY_PIN, manifest=MANIFEST_PIN,
        outputs_checked=26, declared_package_leaves=24, owner_pair=prior['owner_pair'],
        current_core_paths=31, current_core_bytes=cb,
        current_source_authority_paths=5, current_source_authority_bytes=ab,
        unique_current_external_paths=35, unique_current_external_bytes=ub,
        package_pair_bytes=whole, core_packet_bytes=cb + mb, authority_packet_bytes=ab + mb,
        entry_guard_basis=dict(prior_intake=PRIOR_PIN, independent08_report=report,
                              current_guard_semantic_recheck=False),
        candidate_semantic_diff_review='DELEGATED_TO_INDEPENDENT08_NOT_REPEATED',
        historical_raw_audit_reexecuted=False, source_verdict_only=True,
        actual_behavior='NOT_RUN', behavior_tests=0, candidate_syntax='NOT_RUN',
        candidate_runtime=False, new_grant_authorized=False, newgrant=False,
        user_run_authorized=False, actual_q0_authorized=False,
        fullQ0='NO_GO', Phase3_acceptance=False,
        model=dict(difficulty='중', requested='gpt-6.1-sol', reasoning='medium', actual='unverified'),
        limitation='Saved-data/source-verdict only; supplied PM tool-final seals are assertions. '
                   'No candidate parser/import/compile/AST/runtime/host/behavior/atomicity proof, '
                   'no 167/60/49 historical raw re-audit, no runtime or Phase3 acceptance.',
        new_authority_or_activation=False, commit_push_deploy_security_vm_copy_build=False,
        db_userdata_delete=False)
    payload = (json.dumps(receipt, ensure_ascii=False, separators=(',', ':'),
                          allow_nan=False) + '\n').encode('utf-8')
    require(len(payload) <= 65536, 'receipt exceeds cap')
    destination = relative_path(OUT)
    ancestry(destination.parent, regular=False)
    # Exclusive creation: an existing file, link or receipt is never reused.
    # Failure after creation leaves evidence in place; no deletion or retry.
    with destination.open('xb') as stream:
        require(stream.write(payload) == len(payload), 'incomplete receipt write')
        stream.flush()
    saved = read_saved(OUT, 65536)
    require(saved == payload, 'receipt readback mismatch; preserve and report')
    print(json.dumps(dict(receipt=seal(OUT, saved), intake=receipt),
                     ensure_ascii=False, allow_nan=False))


if __name__ == '__main__':
    try:
        main()
    except Exception as error:
        print('STOP_PM_SAVED_DATA_INTAKE_FAILURE_NO_RETRY: ' + str(error), file=sys.stderr)
        sys.exit(1)