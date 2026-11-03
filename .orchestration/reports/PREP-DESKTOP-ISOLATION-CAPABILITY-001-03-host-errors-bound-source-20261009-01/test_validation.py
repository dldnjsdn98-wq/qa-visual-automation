"""Meaningful same-code tests; caller owns running/recording these checks.

No interpreter execution, file read, clock or transport occurs on import. Each
check ID is unique; all fixtures below are supplied in-memory synthetic symbols.
"""
from copy import deepcopy
import json

from shared import TASK, REVISION, INPUT_SCHEMA, REASONS, CATALOGUE, bounded_json, contract_error, utc_order
from validation import (validate_input, decode_input, rejection, evaluate_binding,
                        validate_error, validate_error_state, validate_operation_result,
                        GUEST_EXPECTED)


def _bytes(value):
    # Encoding, not str(value), feeds duplicate/raw tests to the real decoder.
    return bounded_json(value, 65536)


def _empty(mode='SYNTHETIC_FIXTURE', fixture='unit'):
    return dict(schema=INPUT_SCHEMA, taskId=TASK, revision=REVISION, mode=mode,
                authority=dict(preparationActivationSha256='a'*64, baseSpecSha256='b'*64,
                               amendmentSha256='c'*64, reviewSha256=None, executionGrantSha256=None),
                host=None, environment=None, guest=None, image=None, roots=None, binding=None,
                sources=[], targets=[], operations=[], bindingSubjects=[], bindingRecords=[], gaps=[],
                scenario=dict(fixtureId=fixture, events=[], results=[]) if mode == 'SYNTHETIC_FIXTURE' else None)


def _source(sid, subject, coverage, fixture='unit', expected=False):
    return dict(id=sid, mode='SYNTHETIC_FIXTURE', sourceKind='DECLARATION' if expected else 'API_OBSERVATION',
                issuer='fixture-expectation' if expected else 'fixture-observation', documentRef='doc:fixture',
                sha256=('b' if expected else 'a')*64, subjectRef=subject, coverageKeys=list(coverage),
                versionRef='ver:fixture', observedAt='2026-10-05T00:00:00Z' if expected else '2026-10-05T00:00:01Z',
                validUntil='2026-10-06T00:00:00Z', validity='QUALIFIED', fixtureId=fixture)


def _arch():
    e = _empty()
    expected = _source('s:expected', 't:observer', ['nativeMachine'], expected=True)
    observed = _source('s:observed', 't:observer', ['processMachine', 'nativeMachine', 'wow64Interpretation', 'error.code', 'error.category'])
    op = dict(id='o:arch', kind='OBSERVER_ARCH_RESULT', targetRef='t:observer',
              expected=[dict(key='nativeMachine', type='U16', value=34404, sourceRef='s:expected', requirement='REQUIRED_FACT')],
              requiredKeys=['processMachine', 'nativeMachine', 'wow64Interpretation'], sourceRef='s:observed', dependencyIds=[])
    result = dict(operationId='o:arch', kind=op['kind'], targetRef=op['targetRef'], mode=e['mode'],
                  execution='ENTRY_OBSERVED', expected=deepcopy(op['expected']),
                  facts=[dict(key=k, type=CATALOGUE[op['kind']][k], status='OBSERVED', valueOrNull=v, sourceRef='s:observed')
                         for k, v in (('processMachine', 0), ('nativeMachine', 34404), ('wow64Interpretation', 'NOT_WOW64'))],
                  comparisons=[dict(key='nativeMachine', outcome='MATCH')], provenance=deepcopy([expected, observed]),
                  primaryError=None, secondaryErrors=[], reasonCodes=[])
    e['sources'] = [expected, observed]
    e['targets'] = [dict(id='t:observer', mode=e['mode'], kind='OBSERVER', identity='fixture-observer', expectedSourceRef='s:expected')]
    e['operations'] = [op]
    e['scenario']['results'] = [result]
    e['scenario']['events'] = [dict(sequence=0, timeMs=1, event='RESULT_RETURN', operationId='o:arch', interactionRef=None, resultRef='o:arch')]
    return e


def _p01():
    e = _empty(fixture='P01')
    e['bindingSubjects'] = [dict(id=i, kind=k, identity=v) for i, k, v in (
        ('t:volume', 'PATH_COMPONENT', 'C:\\'), ('t:root', 'ROOT', 'C:\\q0'),
        ('t:otherRoot', 'ROOT', 'C:\\other'), ('t:leaf', 'EVIDENCE_LEAF', 'C:\\q0\\out.json'),
        ('t:writer', 'WRITER', 'fixture-writer'))]
    e['sources'] = [_source('s:expected', 't:leaf', ['rootRef', 'writerRef', 'pinSha256'], 'P01', True),
                    _source('s:binding', 't:leaf', ['pinSha256', 'rootRef', 'leafParentRef', 'nodes', 'writerRef', 'soleWriter', 'createMode', 'leafExists'], 'P01')]
    e['sources'][1]['sourceKind'] = 'CERTIFICATE'
    common = dict(mode='SYNTHETIC_FIXTURE', subjectRef='t:leaf', sourceRef='s:binding', status='QUALIFIED')
    e['bindingRecords'] = [
        dict(common, id='b:pin', kind='PIN', coverageKeys=['pinSha256'], pinSha256='a'*64),
        dict(common, id='b:path', kind='ANCESTRY', coverageKeys=['rootRef', 'leafParentRef', 'nodes'],
             rootRef='t:root', leafParentRef='t:root', nodes=[
                 dict(targetRef='t:volume', parentRef=None, sealedIdentity='volume-1', currentIdentity='volume-1', reparseTag=0, hardlinkCount=1, status='QUALIFIED'),
                 dict(targetRef='t:root', parentRef='t:volume', sealedIdentity='directory-1', currentIdentity='directory-1', reparseTag=0, hardlinkCount=1, status='QUALIFIED')]),
        dict(common, id='b:writer', kind='WRITER_CREATE', coverageKeys=['rootRef', 'writerRef', 'soleWriter', 'createMode', 'leafExists'],
             rootRef='t:root', writerRef='t:writer', soleWriter=True, createMode='CREATE_NEW', leafExists=False)]
    req = dict(subjectRef='t:leaf', rootRef='t:root', writerRef='t:writer', expectedSourceRef='s:expected',
               requiredPinSha256='a'*64, pinRef='b:pin', ancestryRef='b:path', writerOwnershipRef='b:writer')
    return e, req


def _changed(value, path, replacement):
    result = deepcopy(value)
    leaf = result
    for key in path[:-1]:
        leaf = leaf[key]
    leaf[path[-1]] = replacement
    return result


def _sync_sources(e):
    for result in e['scenario']['results']:
        result['provenance'] = deepcopy(e['sources'])
    return e


def _raises(fn):
    try:
        fn()
    except ValueError:
        return True
    return False


def _codes(raw):
    return [x['code'] for x in validate_input(raw)['gaps']]


def run_tests(check):
    e = _arch()
    good = _bytes(e)
    check('I01-A-valid-full-scenario', {'status': 'OK', 'inputRef': 'input:0', 'gaps': []}, lambda: validate_input(good))
    padded = good + b' ' * (65536-len(good))
    check('I01-A-size-equality', 'OK', lambda: validate_input(padded)['status'])
    invalid_raw = (
        ('size-over', padded+b' '), ('utf8', b'\xff'), ('duplicate', b'{"schema":1,"schema":2}'),
        ('depth-nine', b'['*9+b'0'+b']'*9), ('nan', b'{"schema":NaN}'),
        ('infinity', b'{"schema":Infinity}'), ('bom', b'\xef\xbb\xbf'+good),
    )
    for name, raw in invalid_raw:
        check('I01-A-'+name, ('SCHEMA_INVALID', '$raw', None),
              lambda raw=raw: (lambda v, env: (v['status'], v['gaps'][0]['field'], env))(*decode_input(raw)))
    check('I01-A-exact-malformed', {'status': 'SCHEMA_INVALID', 'inputRef': None, 'gaps': [
        dict(code='SCHEMA_INVALID', field='$raw', owner='03', reason='JSON ended before the schema value was supplied.')]},
        lambda: validate_input(b'{"schema":'))
    for name, path, value in (
        ('bool-integer', ('operations', 0, 'expected', 0, 'value'), True),
        ('float-integer', ('operations', 0, 'expected', 0, 'value'), 34404.0),
        ('numeric-string', ('operations', 0, 'expected', 0, 'value'), '34404'),
        ('u16-overflow', ('operations', 0, 'expected', 0, 'value'), 65536),
        ('surrogate', ('targets', 0, 'identity'), '\ud800'),
        ('unknown-kind', ('operations', 0, 'kind'), 'EXECUTE'),
        ('list-key', ('operations', 0, 'expected', 0, 'key'), []),
        ('missing-required-key-set', ('operations', 0, 'requiredKeys'), ['nativeMachine']),
        ('ref-namespace', ('operations', 0, 'targetRef'), 's:expected'),
        ('ref-dangling', ('operations', 0, 'targetRef'), 't:absent'),
        ('cycle', ('operations', 0, 'dependencyIds'), ['o:arch']),
        ('scenario-operation-missing', ('scenario', 'events', 0, 'operationId'), None),
        ('scenario-result-missing', ('scenario', 'events', 0, 'resultRef'), 'o:absent'),
        ('changed-expected', ('scenario', 'results', 0, 'expected', 0, 'value'), 332),
        ('null-result-operation', ('scenario', 'results', 0, 'operationId'), None),
        ('null-result-target', ('scenario', 'results', 0, 'targetRef'), None),
        ('fact-type', ('scenario', 'results', 0, 'facts', 0, 'type'), 'U64'),
        ('fact-bool', ('scenario', 'results', 0, 'facts', 0, 'valueOrNull'), False),
        ('fact-null-observed', ('scenario', 'results', 0, 'facts', 0, 'valueOrNull'), None),
        ('fact-dangling', ('scenario', 'results', 0, 'facts', 0, 'sourceRef'), 's:absent'),
        ('missing-provenance', ('scenario', 'results', 0, 'provenance'), []),
    ):
        candidate = _changed(e, path, value)
        raw = json.dumps(candidate, ensure_ascii=True, separators=(',', ':')).encode('utf-8')
        check('I01-A-'+name, 'SCHEMA_INVALID', lambda raw=raw: validate_input(raw)['status'])
    for name, mutate in (
        ('unknown-key', lambda x: x.update(extra=True)),
        ('missing-key', lambda x: x.pop('bindingSubjects')),
        ('duplicate-id', lambda x: x['targets'].append(deepcopy(x['targets'][0]))),
        ('array65', lambda x: x['scenario'].update(events=[x['scenario']['events'][0]]*65)),
    ):
        x = deepcopy(e)
        mutate(x)
        check('I01-A-'+name, 'SCHEMA_INVALID', lambda x=x: validate_input(json.dumps(x).encode('utf-8'))['status'])
    reject = rejection(validate_input(b'{"schema":'))
    check('I01-A-rejection-zero-error', (None, None, [], False, [0]*5),
          lambda: (reject['mode'], reject['primaryError'], reject['secondaryErrors'], reject['executionGo'], list(reject['counts'].values())))
    check('I01-A-rejection-valid-encoding', reject, lambda: json.loads(bounded_json(reject)))
    check('I01-A-rejection-cannot-accept-ok', True, lambda: _raises(lambda: rejection(validate_input(good))))

    real = _empty('REAL_REQUEST')
    expected_missing = [
        ('MISSING_EXPECTED_SOURCE', 'authority.reviewSha256', '08'),
        ('MISSING_EXECUTION_GRANT', 'authority.executionGrantSha256', 'PM'),
        ('MISSING_TARGET', 'host', 'ENVIRONMENT'), ('MISSING_VERSION_BINDING', 'environment', 'ENVIRONMENT'),
        ('MISSING_TARGET', 'guest', 'ENVIRONMENT'), ('MISSING_TARGET', 'image', 'ENVIRONMENT'),
        ('MISSING_ROOT', 'roots', 'PM'), ('MISSING_RUNTIME_CLOSURE', 'binding', '03')]
    check('I02-A-exact-group-order', expected_missing,
          lambda: [(g['code'], g['field'], g['owner']) for g in validate_input(_bytes(real))['gaps']])
    check('I02-A-missing-envelope-mode-retained', ('MISSING_INPUT', None, 'REAL_REQUEST'),
          lambda: (lambda v, env: (v['status'], v['inputRef'], env['mode']))(*decode_input(_bytes(real))))
    supplied_gap = _changed(real, ('gaps',), [dict(code='MISSING_LICENSE', field='image', owner='IMAGE_LICENSE', reason='Supplied context')])
    check('I02-A-input-gaps-no-suppression', expected_missing,
          lambda: [(g['code'], g['field'], g['owner']) for g in validate_input(_bytes(supplied_gap))['gaps']])
    image = dict(subjectRef='t:image', path='C:\\fixture\\image.vhdx', sizeBytes=1, sha256='a'*64, provenanceRef=None, licenseRef=None)
    partial = _changed(real, ('image',), image)
    # Structurally declared referent/source, real mode and no fixture identity.
    s = _source('s:image', 't:image', ['sizeBytes'], expected=True)
    s.update(mode='REAL_REQUEST', fixtureId=None)
    partial['sources'] = [s]
    partial['targets'] = [dict(id='t:image', kind='IMAGE', mode='REAL_REQUEST', identity='fixture-image', expectedSourceRef='s:image')]
    check('I02-A-license-member-owner', True,
          lambda: ('MISSING_LICENSE', 'image.licenseRef', 'IMAGE_LICENSE') in
          [(g['code'], g['field'], g['owner']) for g in validate_input(_bytes(partial))['gaps']])
    check('I02-A-present-host-first-null', 'host.bindingRef',
          lambda: next(g['field'] for g in validate_input(_bytes(_changed(real, ('host',), dict(assetId='fixture-host', bindingRef=None))))['gaps'] if g['code']=='MISSING_TARGET'))
    check('I02-A-null-binding-no-extra-endpoint', 1,
          lambda: sum(g['field']=='binding' for g in validate_input(_bytes(real))['gaps']))
    check('I02-A-missing-rejection-reasons', ['MISSING_EXPECTED_SOURCE', 'MISSING_EXECUTION_GRANT', 'MISSING_TARGET', 'MISSING_VERSION_BINDING', 'MISSING_ROOT', 'MISSING_RUNTIME_CLOSURE'],
          lambda: rejection(validate_input(_bytes(real)), mode='REAL_REQUEST')['admission']['reasons'])

    reused = _changed(e, ('operations', 0, 'expected', 0, 'sourceRef'), 's:observed')
    reused['scenario']['results'][0]['expected'] = deepcopy(reused['operations'][0]['expected'])
    check('I03-A-source-reuse', True, lambda: 'EXPECTED_OBSERVED_SOURCE_REUSE' in _codes(_bytes(reused)))
    wrong = deepcopy(e)
    wrong['bindingSubjects'] = [dict(id='t:other', kind='WRITER', identity='other-subject')]
    wrong['sources'][1]['subjectRef'] = 't:other'
    _sync_sources(wrong)
    check('I03-A-wrong-subject', True, lambda: 'TARGET_MISMATCH' in _codes(_bytes(wrong)))
    stale = _sync_sources(_changed(e, ('sources', 0, 'validity'), 'STALE'))
    check('I03-A-stale', True, lambda: 'STALE_EVIDENCE' in _codes(_bytes(stale)))
    coverage = _sync_sources(_changed(e, ('sources', 1, 'coverageKeys'), ['nativeMachine']))
    check('I03-A-coverage', True, lambda: 'COVERAGE_GAP' in _codes(_bytes(coverage)))
    late = _sync_sources(_changed(e, ('sources', 0, 'observedAt'), '2026-10-05T00:00:02Z'))
    check('I03-A-after-observation-expectation', True, lambda: 'EXPECTED_OBSERVED_SOURCE_REUSE' in _codes(_bytes(late)))
    precise = deepcopy(e)
    precise['sources'][0]['observedAt'] = '2026-10-05T00:00:00.000000001Z'
    precise['sources'][1]['observedAt'] = '2026-10-05T00:00:00.000000002Z'
    _sync_sources(precise)
    check('I03-A-full-timestamp-precision', 'OK', lambda: validate_input(_bytes(precise))['status'])
    mixed = _changed(e, ('sources', 0, 'mode'), 'REAL_REQUEST')
    check('I03-A-mode-mix', 'SCHEMA_INVALID', lambda: validate_input(_bytes(mixed))['status'])
    unqualified = _sync_sources(_changed(e, ('sources', 1, 'validity'), 'UNVERIFIED'))
    check('I03-A-unqualified', True, lambda: 'PROVENANCE_UNVERIFIED' in _codes(_bytes(unqualified)))
    check('I03-A-doc-label-not-a-reference', 'SCHEMA_INVALID',
          lambda: validate_input(_bytes(_changed(e, ('operations', 0, 'expected', 0, 'sourceRef'), 'doc:minimum')))['status'])

    binding_env, request = _p01()
    check('P01-A-complete-declaration-bytes', 'OK', lambda: validate_input(_bytes(binding_env))['status'])
    qualified = dict(status='QUALIFIED', realStatus='NO_GO_CURRENT_ADMISSION', gaps=[])
    check('P01-A-qualified', qualified, lambda: evaluate_binding(binding_env, request))
    variants = (
        ('subject', ('bindingRecords', 0, 'subjectRef'), 't:root', 'TARGET_MISMATCH', 'bindings.PIN.subjectRef', 'Pin binding subject differs from the required subject.'),
        ('pin', ('bindingRecords', 0, 'pinSha256'), 'c'*64, 'PROVENANCE_UNVERIFIED', 'bindings.PIN.pinSha256', 'Supplied pin differs from the independent required pin.'),
        ('root', ('bindingRecords', 2, 'rootRef'), 't:otherRoot', 'TARGET_MISMATCH', 'bindings.WRITER_CREATE.rootRef', 'Supplied root differs from the approved root.'),
        ('ancestry', ('bindingRecords', 1, 'nodes', 1, 'reparseTag'), 256, 'BINDING_ERROR', 'bindings.ANCESTRY.nodes.reparseTag', 'A supplied ancestor has a nonzero reparse tag.'),
        ('hardlink', ('bindingRecords', 1, 'nodes', 1, 'hardlinkCount'), 2, 'BINDING_ERROR', 'bindings.ANCESTRY.nodes.hardlinkCount', 'A supplied node has a hardlink count other than one.'),
        ('identity', ('bindingRecords', 1, 'nodes', 1, 'currentIdentity'), 'directory-changed', 'BINDING_ERROR', 'bindings.ANCESTRY.nodes.currentIdentity', 'Supplied current identity differs from the sealed identity.'),
        ('writer', ('bindingRecords', 2, 'soleWriter'), False, 'BINDING_ERROR', 'bindings.WRITER_CREATE.soleWriter', 'Exclusive writer ownership is not affirmed.'),
        ('existing-leaf', ('bindingRecords', 2, 'leafExists'), True, 'WRITER_ERROR', 'bindings.WRITER_CREATE.leafExists', 'CREATE_NEW cannot admit an existing leaf.'),
    )
    for name, path, value, code, field, reason in variants:
        candidate = _changed(binding_env, path, value)
        expected = dict(status='REJECTED', realStatus='NO_GO_CURRENT_ADMISSION', gaps=[dict(code=code, field=field, owner='03', reason=reason)])
        check('P01-A-'+name, expected, lambda candidate=candidate: evaluate_binding(candidate, request))
    bad_input_binding = _changed(binding_env, ('bindingRecords', 1, 'nodes', 1, 'hardlinkCount'), 2)
    check('P01-A-input-rejects-supplied-hardlink', True,
          lambda: 'BINDING_ERROR' in _codes(_bytes(bad_input_binding)))
    for name, path, value in (
        ('wrong-create-mode', ('bindingRecords', 2, 'createMode'), 'OVERWRITE'),
        ('node-boolean-count', ('bindingRecords', 1, 'nodes', 1, 'hardlinkCount'), True),
        ('node-u32-overflow', ('bindingRecords', 1, 'nodes', 1, 'reparseTag'), 4294967296),
        ('node-zero-count', ('bindingRecords', 1, 'nodes', 1, 'hardlinkCount'), 0),
        ('wrong-root-kind', ('bindingRecords', 2, 'rootRef'), 't:writer'),
        ('parent-cycle', ('bindingRecords', 1, 'nodes', 0, 'parentRef'), 't:root'),
        ('null-qualified-pin', ('bindingRecords', 0, 'pinSha256'), None),
    ):
        candidate = _changed(binding_env, path, value)
        check('P01-A-'+name, 'SCHEMA_INVALID', lambda candidate=candidate: evaluate_binding(candidate, request)['gaps'][0]['code'])
    unknown = _changed(binding_env, ('bindingRecords', 0, 'pinSha256'), None)
    unknown['bindingRecords'][0]['status'] = 'UNVERIFIED'
    check('P01-A-unknown-pin-detailed', True, lambda: 'REQUIRED_UNKNOWN' in [g['code'] for g in evaluate_binding(unknown, request)['gaps']])
    for name, path in (
        ('unc', '\\\\server\\share\\leaf'), ('ads', 'C:\\q0\\out.json:stream'), ('traversal', 'C:\\q0\\..\\leaf'),
        ('wildcard', 'C:\\q0\\*.json'), ('device', 'C:\\q0\\NUL'), ('env', 'C:\\%TEMP%\\leaf'),
        ('trailing-dot', 'C:\\q0.\\leaf'), ('duplicate-separator', 'C:\\q0\\\\leaf'),
    ):
        candidate = _changed(binding_env, ('bindingSubjects', 3, 'identity'), path)
        check('P01-A-path-'+name, 'SCHEMA_INVALID', lambda candidate=candidate: evaluate_binding(candidate, request)['gaps'][0]['code'])
    drift = _changed(binding_env, ('bindingSubjects', 3, 'identity'), 'C:\\q0\\extra\\out.json')
    check('P01-A-direct-parent-no-normalization', True, lambda: 'BINDING_ERROR' in [g['code'] for g in evaluate_binding(drift, request)['gaps']])
    snapshot = deepcopy(binding_env)
    evaluate_binding(binding_env, request)
    check('P01-A-input-immutable', snapshot, lambda: binding_env)
    _aggregation_test(check)

    check('O01-A-no-error', None, lambda: validate_error_state(None, [], e, 'o:arch'))
    check('O01-A-scoped-complete-output', None, lambda: validate_operation_result(e['scenario']['results'][0], e, 'o:arch'))
    primary = dict(domain='PROVIDER', operationId='o:arch', codeKind='HRESULT', codeOrNull=-2147024891,
                   categoryOrNull='PermissionDenied', messagePrefix='Access denied.', messageComplete=True, sourceRef='s:observed')
    check('O05-A-signed-preserved', (None, -2147024891), lambda: (validate_error(primary, e, 'o:arch'), primary['codeOrNull']))
    secondary = contract_error('WRITER_ERROR', 'Bounded writer failed after payload denial.')
    before = deepcopy(primary)
    check('O05-A-secondary-retains-first', (None, before), lambda: (validate_error_state(primary, [secondary], e), primary))
    check('O05-A-global-writer-event', None, lambda: validate_error(secondary, e))
    check('O05-A-scoped-writer-operation', None,
          lambda: validate_error(dict(secondary, operationId='o:arch'), e, 'o:arch'))
    check('O05-A-global-writer-not-containing-operation', True,
          lambda: _raises(lambda: validate_error(secondary, e, 'o:arch')))
    check('O05-A-null-provider-operation-forbidden', True,
          lambda: _raises(lambda: validate_error(dict(primary, operationId=None), e)))
    check('O05-A-domain-immutable', True,
          lambda: _raises(lambda: validate_error(dict(primary, domain='WRITER'), e, 'o:arch')))
    declaration_error = deepcopy(e)
    declaration_error['sources'][1]['sourceKind'] = 'DECLARATION'
    check('O05-A-provider-declaration-rejected', True,
          lambda: _raises(lambda: validate_error(primary, declaration_error, 'o:arch')))
    check('O05-A-no-primary-with-secondary', True, lambda: _raises(lambda: validate_error_state(None, [secondary], e)))
    for name, code in (('unsigned', 2147942405), ('numeric-string', '-2147024891'), ('float', -2147024891.0), ('boolean', True), ('below-signed', -2147483649)):
        err = _changed(primary, ('codeOrNull',), code)
        check('O05-A-'+name, True, lambda err=err: _raises(lambda: validate_error(err, e, 'o:arch')))
    for name, kind, code in (('win32-upper', 'WIN32', 4294967295), ('hresult-min', 'HRESULT', -2147483648),
                             ('hresult-max', 'HRESULT', 2147483647), ('record-id', 'ERROR_RECORD', 'original-error-id')):
        err = dict(primary, codeKind=kind, codeOrNull=code)
        check('O05-A-'+name, None, lambda err=err: validate_error(err, e, 'o:arch'))
    check('O05-A-provider-null-source', True,
          lambda: _raises(lambda: validate_error(dict(primary, sourceRef=None), e, 'o:arch')))
    check('O05-A-other-operation', True,
          lambda: _raises(lambda: validate_error(dict(primary, operationId='o:other'), e, 'o:arch')))
    check('O05-A-unknown-code-explanation', True,
          lambda: _raises(lambda: validate_error(dict(primary, codeOrNull=None), e, 'o:arch')))
    explained = deepcopy(e)
    explained['gaps'] = [dict(code='EVIDENCE_INCOMPLETE', field='error', owner='03', reason='Original extraction unavailable.')]
    unknown_error = dict(primary, codeOrNull=None, categoryOrNull=None, messageComplete=False,
                         messagePrefix='Original error code/category extraction unavailable.')
    check('O05-A-explained-null-original', None, lambda: validate_error(unknown_error, explained, 'o:arch'))
    denied = deepcopy(e)
    result = denied['scenario']['results'][0]
    for fact in result['facts']:
        fact.update(status='ACCESS_DENIED', valueOrNull=None)
    result.update(primaryError=deepcopy(primary), reasonCodes=['ACCESS_DENIED'], comparisons=[dict(key='nativeMachine', outcome='UNESTABLISHED')])
    check('O05-A-full-denied-scenario-bytes', 'OK', lambda: validate_input(_bytes(denied))['status'])
    _guest_and_management_tests(check)
    _correction_tests(check)
    _residual003_tests(check)


def _aggregation_test(check):
    e, request = _p01()
    e['bindingSubjects'] = [s for s in e['bindingSubjects'] if s['id'] != 't:otherRoot']
    nodes = e['bindingRecords'][1]['nodes']
    parent, parent_path = 't:root', 'C:\\q0'
    for i in range(30):
        target, path = 't:n'+str(i), parent_path+'\\n'+str(i)
        e['bindingSubjects'].append(dict(id=target, kind='PATH_COMPONENT', identity=path))
        nodes.append(dict(targetRef=target, parentRef=parent, sealedIdentity='old', currentIdentity='new',
                          reparseTag=256, hardlinkCount=2, status='QUALIFIED'))
        parent, parent_path = target, path
    e['bindingSubjects'][2]['identity'] = parent_path+'\\out.json'
    e['bindingRecords'][1]['leafParentRef'] = parent
    # Three failed predicates/node exceed64 if emitted separately; aggregate all
    # affected indices while preserving distinct failure reasons and order.
    outcome = evaluate_binding(e, request)
    check('P01-A-aggregate-reasons', ['BINDING_ERROR']*3, lambda: [g['code'] for g in outcome['gaps']])
    check('P01-A-aggregate-indices', True, lambda: all('2,3,4' in g['reason'] and '30,31' in g['reason'] for g in outcome['gaps']))
    check('P01-A-aggregate-bounds', True, lambda: len(outcome['gaps']) <= 64 and all(len(g['reason'].encode('utf-8')) <= 1024 for g in outcome['gaps']))


def _guest_and_management_tests(check):
    e = _arch()
    op = e['operations'][0]
    op['kind'] = 'GUEST_EFFECTIVE_RESULT'
    op['requiredKeys'] = list(GUEST_EXPECTED)
    op['expected'] = [dict(key=k, type=CATALOGUE[op['kind']][k], value=v, sourceRef='s:expected', requirement='REQUIRED_GUEST_EFFECTIVE') for k, v in GUEST_EXPECTED.items()]
    e['targets'][0]['kind'] = 'GUEST'
    e['sources'][0]['coverageKeys'] = list(GUEST_EXPECTED)
    e['sources'][1]['coverageKeys'] = list(GUEST_EXPECTED)
    e['scenario']['results'] = []
    e['scenario']['events'] = []
    coverage = ['effectiveConfiguration', 'channelCoverage', 'lifecycleCoverage']
    e['guest'] = dict(mode='EXISTING_STOPPED_GUEST', subjectRef='t:observer', configurationRef='b:guest')
    e['sources'].append(_source('s:guest', 't:observer', coverage))
    e['bindingRecords'] = [dict(id='b:guest', mode=e['mode'], kind='QUALIFICATION',
                               subjectRef='t:observer', sourceRef='s:guest', status='QUALIFIED',
                               coverageKeys=coverage, role='GUEST_CONFIGURATION')]
    check('I03-A-guest-fixed-complete', 'OK', lambda: validate_input(_bytes(e))['status'])
    for key, bad in (('vCpu', 3), ('fixedMemoryBytes', 1), ('network', True), ('originalsPreserved', False)):
        candidate = deepcopy(e)
        next(x for x in candidate['operations'][0]['expected'] if x['key']==key)['value'] = bad
        check('I03-A-guest-expected-'+key, 'SCHEMA_INVALID', lambda candidate=candidate: validate_input(_bytes(candidate))['status'])
    candidate = deepcopy(e)
    candidate['operations'][0]['expected'].pop()
    check('I03-A-guest-expected-completeness', 'SCHEMA_INVALID', lambda: validate_input(_bytes(candidate))['status'])
    management = _arch()
    op = management['operations'][0]
    op.update(kind='MANAGEMENT_DOMAIN_RESULT', requiredKeys=list(CATALOGUE['MANAGEMENT_DOMAIN_RESULT']),
              expected=[dict(key='domain', type='DOMAIN', value='PROVIDER', sourceRef='s:expected', requirement='MANAGEMENT_INFORMATIONAL')])
    management['targets'][0]['kind'] = 'MANAGEMENT_DOMAIN'
    management['sources'][0]['coverageKeys'] = ['domain']
    management['sources'][1]['coverageKeys'] = list(CATALOGUE['MANAGEMENT_DOMAIN_RESULT'])
    values = dict(domain='PROVIDER', metric='HANDLE_COUNT', value=47, attribution='SHARED_UNATTRIBUTABLE', coverage='SAMPLED_ONLY', measuredAt=None, peak=None)
    result = dict(operationId=op['id'], kind=op['kind'], targetRef=op['targetRef'], mode=management['mode'],
                  execution='ENTRY_OBSERVED', expected=deepcopy(op['expected']), comparisons=[],
                  facts=[dict(key=k, type=typ, status='UNKNOWN' if values[k] is None else 'OBSERVED', valueOrNull=values[k], sourceRef='s:observed')
                         for k, typ in CATALOGUE[op['kind']].items()], provenance=deepcopy(management['sources']), primaryError=None, secondaryErrors=[], reasonCodes=[])
    management['scenario']['results'] = [result]
    check('I01-A-management-null-peak-and-stamp', 'OK', lambda: validate_input(_bytes(management))['status'])


def _correction_tests(check):
    from fixtures import envelope
    from observation import validate_output
    # 006: nested raw keys never become unbounded/error-bearing coordinates.
    for label, raw in (
        ('key128', json.dumps({'x'*128: {'a': 'v'*1025}}).encode()),
        ('key129', json.dumps({'x'*129: {'a': 'v'*1025}}).encode()),
        ('unicode', json.dumps({'비밀'*42: {'a': 'v'*1025}}).encode()),
        ('deep', json.dumps({'k': {'k': {'k': {'k': {'k': {'k': {'k': {'k': 'v'*1025}}}}}}}}).encode()),
    ):
        def rejected(raw=raw):
            validation, retained = decode_input(raw)
            output = rejection(validation)
            return (validation['status'], retained, validate_output(output),
                    output['counts']['modeledDispatch'],
                    all(len(g['field'].encode()) <= 128 and len(g['reason'].encode()) <= 1024
                        and 'x'*128 not in g['field'] and '비밀' not in g['field'] and 'v'*1025 not in g['reason']
                        for g in validation['gaps']))
        check('R006-schema-bounded-'+label, ('SCHEMA_INVALID', None, True, 0, True), rejected)
    ordinary = _empty()
    del ordinary['authority']['baseSpecSha256']
    check('R006-schema-useful-coordinate', 'authority.baseSpecSha256',
          lambda: validate_input(_bytes(ordinary))['gaps'][0]['field'])
    # 003: selected qualification is required without demanding real-only data.
    guest = envelope('GUEST_EFFECTIVE_RESULT', 'R003')
    check('R003-selected-complete', 'OK', lambda: validate_input(_bytes(guest))['status'])
    absent = deepcopy(guest); absent['guest'] = None
    check('R003-selected-missing', ('MISSING_INPUT', True),
          lambda: (lambda v: (v['status'], 'MISSING_TARGET' in [g['code'] for g in v['gaps']]))(validate_input(_bytes(absent))))
    wrong = deepcopy(guest)
    target = deepcopy(wrong['targets'][0]); target['id'] = 't:other'
    wrong['targets'].append(target); wrong['guest']['subjectRef'] = 't:other'
    check('R003-selected-wrong-subject', ('MISSING_INPUT', True),
          lambda: (lambda v: (v['status'], 'TARGET_MISMATCH' in [g['code'] for g in v['gaps']]))(validate_input(_bytes(wrong))))
    short = deepcopy(guest)
    binding = next(b for b in short['bindingRecords'] if b['role'] == 'GUEST_CONFIGURATION')
    binding['coverageKeys'].remove('lifecycleCoverage')
    check('R003-selected-incomplete-binding', 'SCHEMA_INVALID', lambda: validate_input(_bytes(short))['status'])
    unselected = _empty()
    check('R003-unselected-real-only-null-allowed', 'OK', lambda: validate_input(_bytes(unselected))['status'])
    # 004: actual fact source, not only the operation's source, has to be current.
    from test_core import temporal_fixture
    expired = temporal_fixture('2026-10-05T00:00:20Z', expiry='2026-10-05T00:00:10Z')
    check('R004-validator-fact-after-expiry', ('MISSING_INPUT', True),
          lambda: (lambda v: (v['status'], 'STALE_EVIDENCE' in [g['code'] for g in v['gaps']]))(validate_input(_bytes(expired))))
    valid = temporal_fixture('2026-10-05T00:00:02Z', expiry='2026-10-05T00:00:10Z')
    check('R004-validator-fact-in-window', 'OK', lambda: validate_input(_bytes(valid))['status'])
    for label, expected, actual, order in (
        ('fraction-after', '2026-10-05T00:00:00Z', '2026-10-05T00:00:00.1Z', -1),
        ('fraction-before', '2026-10-05T00:00:00.1Z', '2026-10-05T00:00:00Z', 1),
        ('alias-equal', '2026-10-05T00:00:00Z', '2026-10-05T00:00:00.000+00:00', 0),
        ('fine-after', '2026-10-05T00:00:00.0000001Z', '2026-10-05T00:00:00.0000002Z', -1),
        ('fine-before', '2026-10-05T00:00:00.0000002Z', '2026-10-05T00:00:00.0000001Z', 1),
    ):
        check('R005-UTC-'+label, order,
              lambda expected=expected, actual=actual: (utc_order(expected) > utc_order(actual)) - (utc_order(expected) < utc_order(actual)))


def _residual003_tests(check):
    # Residual003 qualification provenance, separate from fact declarations.
    # Medium/sol-medium requested, actual unverified; actual=null / NOT_RUN.
    from test_core import residual003_guest
    baseline,declared=residual003_guest('DECLARATION')
    def one_field():
        restored=deepcopy(declared)
        restored['sources'][2]['sourceKind']='API_OBSERVATION'
        return (restored==baseline,declared['sources'][2]['id'],
                declared['bindingRecords']==baseline['bindingRecords'],
                declared['scenario']==baseline['scenario'],
                declared['sources'][:2]==baseline['sources'][:2])
    check('R003-residual-validator-one-field',
          (True,'s:guestConfiguration',True,True,True),one_field)
    def predispatch():
        validation,retained=decode_input(_bytes(declared))
        return (validation['status'],retained==declared,
                [(g['code'],g['field'],g['owner']) for g in validation['gaps']])
    check('R003-residual-validator-declaration-gap',
          ('MISSING_INPUT',True,[('DECLARATION_ONLY','guest.configurationRef','ENVIRONMENT')]),predispatch)
    for source_kind in ('API_OBSERVATION','CERTIFICATE'):
        def positive(source_kind=source_kind):
            _,env=residual003_guest(source_kind)
            validation=validate_input(_bytes(env))
            return (validation['status'],validation['gaps'],env['sources'][0]['sourceKind'],
                    all(e['sourceRef']=='s:expected' for e in env['operations'][0]['expected']),
                    all(env[k] is None for k in ('host','environment','image','roots','binding')))
        check('R003-residual-validator-positive-'+source_kind,
              ('OK',[],'DECLARATION',True,True),positive)
    unselected=_arch()
    check('R003-residual-validator-unselected-null',('OK',True),
          lambda:(validate_input(_bytes(unselected))['status'],
                  all(unselected[k] is None for k in ('host','environment','guest','image','roots','binding'))))


def run_contract_tests(check, declarations):
    """Optional caller-supplied exact r2 JSON declarations; no file resolver."""
    for case in declarations['P01']['cases']:
        e = _empty(fixture='P01')
        e.update(bindingSubjects=deepcopy(declarations['P01']['subjects']), sources=deepcopy(declarations['P01']['sources']), bindingRecords=deepcopy(case['bindings']))
        check(case['caseId']+'-A-declared', case['expected'], lambda e=e, case=case: evaluate_binding(e, case['request']))
    # Parent may call this with the parsed OperationFixture directly; scoped
    # O01/O05 round trips are already exercised by run_tests above.
