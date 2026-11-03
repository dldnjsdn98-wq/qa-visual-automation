"""Strict, supplied-data-only r1+r2 validation. No reader or operational transport.

MISSING_INPUT also represents structurally valid but unusable supplied prerequisites;
its Gap codes preserve the detailed qualification failure (never MISSING_INPUT).
Only OK retains input:0 for dispatch. No function fills or repairs input data.
"""
import copy
import json
import re

from shared import (TASK, REVISION, INPUT_SCHEMA, REJECTION_SCHEMA, DOMAINS,
                    REASONS, CATALOGUE, FACT_STATUSES, gap, utc_order, diagnostic_field)

MODES = ('SYNTHETIC_FIXTURE', 'REAL_REQUEST')
STATUSES = ('QUALIFIED', 'UNVERIFIED', 'STALE', 'SUBJECT_MISMATCH', 'OUT_OF_SCOPE')
EVENTS = ('ADMISSION_OK', 'ADMISSION_REJECTED', 'REQUEST_ENTRY', 'RESULT_RETURN',
          'REQUEST_CUTOFF', 'CANCEL_TARGET', 'CANCEL_ATTEMPT', 'CANCEL_SENT',
          'CANCEL_ERROR', 'OWNED_ACK', 'CONTROL_ERROR', 'BINDING_ERROR',
          'CLOCK_ERROR', 'PAYLOAD_ERROR', 'EVIDENCE_REJECTED', 'WRITER_ERROR', 'SEAL')
TARGET_KINDS = ('OBSERVER', 'HOST', 'IMAGE', 'ARTIFACT', 'LICENSE_SCOPE',
                'RUNTIME_CLOSURE', 'GUEST', 'MANAGEMENT_DOMAIN')
SUBJECT_KINDS = ('ROOT', 'PATH_COMPONENT', 'EVIDENCE_LEAF', 'WRITER', 'ENDPOINT',
                 'OWNED_INTERACTION', 'DISPATCH_GATE')
ROLES = {
    'HOST_IDENTITY': ('HOST', ('assetIdentity',)),
    'GUEST_CONFIGURATION': ('GUEST', ('effectiveConfiguration', 'channelCoverage', 'lifecycleCoverage')),
    'ENDPOINT': ('ENDPOINT', ('endpointIdentity', 'rights', 'sideEffects')),
    'RUNTIME_CLOSURE': ('RUNTIME_CLOSURE', ('artifactPins', 'runtimeClosure', 'loadRights', 'sideEffects')),
    'DISPATCH_GATE': ('DISPATCH_GATE', ('entryGateBinding',)),
    'OWNED_INTERACTION': ('OWNED_INTERACTION', ('interactionIdentity', 'cancelBinding')),
}
BINDING_FIELDS = {'PIN': ('pinSha256',), 'ANCESTRY': ('rootRef', 'leafParentRef', 'nodes'),
                  'WRITER_CREATE': ('rootRef', 'writerRef', 'soleWriter', 'createMode', 'leafExists'),
                  'QUALIFICATION': ('role',)}
ENUMS = {
    'ARCH': ('X86', 'X64', 'ARM64'), 'WOW64': ('NOT_WOW64', 'WOW64', 'UNKNOWN'),
    'SCOPE': ('CURRENT_FULL_BYTES', 'PROVENANCE', 'ROOT_IDENTITY'), 'VALIDITY': STATUSES,
    'ENTITLEMENT': ('AFFIRMED', 'UNKNOWN'), 'BINDING_STATUS': ('QUALIFIED', 'UNVERIFIED', 'UNSUPPORTED'),
    'DOMAIN': DOMAINS, 'METRIC': ('HANDLE_COUNT', 'COMMIT_BYTES'),
    'ATTRIBUTION': ('ATTRIBUTED', 'SHARED_UNATTRIBUTABLE', 'UNKNOWN'),
    'COVERAGE': ('SAMPLED_ONLY', 'UNKNOWN'),
}
SOURCE_KEYS = ('id', 'mode', 'sourceKind', 'issuer', 'documentRef', 'sha256', 'subjectRef',
               'coverageKeys', 'versionRef', 'observedAt', 'validUntil', 'validity', 'fixtureId')
EXPECTED_KEYS = ('key', 'type', 'value', 'sourceRef', 'requirement')
ERROR_KEYS = ('domain', 'operationId', 'codeKind', 'codeOrNull', 'categoryOrNull',
              'messagePrefix', 'messageComplete', 'sourceRef')
GUEST_EXPECTED = {
    'guestCount': 1, 'vCpu': 2, 'fixedMemoryBytes': 4294967296,
    'systemDiskBytes': 34359738368, 'evidenceDiskBytes': 4294967296,
    **dict.fromkeys(('network', 'clipboard', 'sharedFolders', 'driveRedirect', 'deviceRedirect',
                    'socketBroker', 'hostProjectMap', 'hostStoreMap', 'hostUserdataMap'), False),
    'stoppedEvidenceRetained': True, 'originalsPreserved': True,
}


class _Invalid(ValueError):
    def __init__(self, field, reason):
        self.field, self.reason = diagnostic_field(field), reason
        super().__init__(reason)


def _need(ok, field, reason):
    if not ok:
        raise _Invalid(field, reason)


def _obj(value, keys, field):
    _need(type(value) is dict, field, 'Expected an exact object.')
    for key in keys:
        _need(key in value, field + '.' + key, 'A mandatory key is missing.')
    _need(set(value) == set(keys), field, 'Unknown object key.')


def _array(value, field, unique=False):
    _need(type(value) is list and len(value) <= 64, field, 'Expected an array of at most 64 items.')
    if unique:
        _need(all(type(x) is str for x in value) and len(set(value)) == len(value), field,
              'Duplicate or invalid array label.')


def _text(value, field, limit=1024, nonempty=False):
    _need(type(value) is str, field, 'Expected a Unicode string.')
    try:
        size = len(value.encode('utf-8', 'strict'))
    except UnicodeError:
        raise _Invalid(field, 'Invalid Unicode string.') from None
    _need(size <= limit and (bool(value) or not nonempty), field, 'String bound exceeded or empty identifier.')


def _int(value, field, maximum, minimum=0):
    _need(type(value) is int and minimum <= value <= maximum, field, 'Expected an exact bounded integer.')


def _enum(value, values, field):
    _need(type(value) is str and value in values, field, 'Unknown enum value.')


def _ref(value, namespace, field):
    _text(value, field, 128, True)
    _need(re.fullmatch(namespace + r':[A-Za-z0-9._-]+', value) is not None, field,
          'Invalid indexed reference namespace or syntax.')


def _path(value, field):
    _text(value, field)
    _need(len(value.encode('utf-16-le')) // 2 <= 240 and re.match(r'^[A-Za-z]:\\', value) is not None,
          field, 'Expected a bounded literal absolute local Windows path.')
    _need(not any(c in value[2:] for c in '/:*?"<>|%$\x00'), field, 'Ambiguous or executable path syntax.')
    tail = value[3:]
    if tail:
        for part in tail.split('\\'):
            _need(bool(part) and part not in ('.', '..') and part[-1] not in ' .', field,
                  'Empty, traversal or ambiguous path component.')
            _need(not any(ord(c) < 32 for c in part), field, 'Control character in path.')
            _need(re.fullmatch(r'(?i:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\..*)?', part) is None,
                  field, 'Device path component.')


def _stamp(value, field):
    _text(value, field, 48, True)
    _need(value.isascii() and re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|\+00:00)', value),
          field, 'Expected a UTC RFC3339 timestamp.')
    try:
        utc_order(value)
    except ValueError:
        raise _Invalid(field, 'Invalid calendar timestamp.') from None


def _time(value):
    return utc_order(value)


def _typed(value, kind, field, nullable=False):
    if value is None and nullable:
        return
    if kind in ('U16', 'U32', 'U64', 'MS'):
        _int(value, field, {'U16': 65535, 'U32': 4294967295,
                          'U64': 18446744073709551615, 'MS': 9007199254740991}[kind])
    elif kind in ('ID', 'TEXT'):
        _text(value, field, 128 if kind == 'ID' else 1024, kind == 'ID')
    elif kind == 'SHA':
        _need(type(value) is str and re.fullmatch('[0-9a-f]{64}', value), field, 'Expected lowercase SHA256.')
    elif kind == 'BOOL':
        _need(type(value) is bool, field, 'Expected boolean.')
    elif kind == 'PATH':
        _path(value, field)
    elif kind == 'STAMP':
        _stamp(value, field)
    elif kind == 'ID_LIST':
        _array(value, field, True)
        for i, item in enumerate(value):
            _typed(item, 'ID', field + '.' + str(i))
    elif kind in ENUMS:
        _enum(value, ENUMS[kind], field)
    else:
        raise _Invalid(field, 'Unknown cell type.')


def _labels(value, field):
    _typed(value, 'ID_LIST', field)


def _walk(value, field='$', depth=1):
    """Containers alone contribute nesting; the root object has depth one."""
    if type(value) in (dict, list):
        _need(depth <= 8, field, 'JSON nesting depth exceeds eight.')
        if type(value) is list:
            _array(value, field)
            for i, item in enumerate(value):
                _walk(item, field + '.' + str(i), depth + 1)
        else:
            for i, (key, item) in enumerate(value.items()):
                _text(key, field, 128, True)
                # Before the schema admits any key, use bounded ordinal locations.
                # Raw attacker keys/values never enter diagnostics.
                _walk(item, field + '.members.' + str(i), depth + 1)
    elif type(value) is str:
        _text(value, field)
    else:
        _need(value is None or type(value) in (bool, int), field, 'Nonfinite, fractional or unsupported JSON primitive.')


def _source(source, field, mode=None, fixture_id=None):
    _obj(source, SOURCE_KEYS, field)
    _ref(source['id'], 's', field + '.id')
    _enum(source['mode'], MODES, field + '.mode')
    _need(mode is None or source['mode'] == mode, field + '.mode', 'Mixed synthetic and real source modes.')
    _enum(source['sourceKind'], ('DECLARATION', 'CERTIFICATE', 'API_OBSERVATION'), field + '.sourceKind')
    for k in ('issuer', 'documentRef', 'versionRef'):
        _typed(source[k], 'ID', field + '.' + k, True)
    for k, prefix in (('documentRef', 'doc:'), ('versionRef', 'ver:')):
        _need(source[k] is None or source[k].startswith(prefix) and len(source[k]) > len(prefix),
              field + '.' + k, 'Invalid opaque document/version label.')
    _typed(source['sha256'], 'SHA', field + '.sha256')
    if source['subjectRef'] is not None:
        _ref(source['subjectRef'], 't', field + '.subjectRef')
    _labels(source['coverageKeys'], field + '.coverageKeys')
    for k in ('observedAt', 'validUntil'):
        _typed(source[k], 'STAMP', field + '.' + k, True)
    _enum(source['validity'], STATUSES, field + '.validity')
    if source['mode'] == 'SYNTHETIC_FIXTURE':
        _typed(source['fixtureId'], 'ID', field + '.fixtureId')
        _need(fixture_id is None or source['fixtureId'] == fixture_id, field + '.fixtureId', 'Fixture identity mismatch.')
    else:
        _need(source['fixtureId'] is None, field + '.fixtureId', 'Real source cannot carry fixture identity.')


def _expected(cells, catalogue, field):
    _array(cells, field)
    seen = set()
    for i, cell in enumerate(cells):
        p = field + '.' + str(i)
        _obj(cell, EXPECTED_KEYS, p)
        _need(type(cell['key']) is str and cell['key'] in catalogue and cell['key'] not in seen, p + '.key', 'Unknown or duplicate expected field.')
        seen.add(cell['key'])
        _need(cell['type'] == catalogue[cell['key']], p + '.type', 'Cell type differs from catalogue.')
        _typed(cell['value'], cell['type'], p + '.value')
        _ref(cell['sourceRef'], 's', p + '.sourceRef')
        _enum(cell['requirement'], ('REQUIRED_FACT', 'REQUIRED_GUEST_EFFECTIVE', 'MANAGEMENT_INFORMATIONAL'), p + '.requirement')


def _gaps(gaps, field):
    _array(gaps, field)
    for i, item in enumerate(gaps):
        p = field + '.' + str(i)
        _obj(item, ('code', 'field', 'owner', 'reason'), p)
        _enum(item['code'], REASONS, p + '.code')
        _enum(item['owner'], ('PM', 'ENVIRONMENT', 'IMAGE_LICENSE', '03', '08'), p + '.owner')
        _typed(item['field'], 'ID', p + '.field')
        _typed(item['reason'], 'TEXT', p + '.reason')


def _index(envelope):
    return {x['id']: x for name in ('targets', 'bindingSubjects', 'sources', 'bindingRecords', 'operations')
            for x in envelope[name]}


def _resolve(index, ref, namespace, field, kinds=None, role=None):
    if ref is None:
        return None
    _ref(ref, namespace, field)
    _need(ref in index, field, 'Dangling supplied reference.')
    record = index[ref]
    _need(kinds is None or record.get('kind') in kinds, field, 'Wrong reference subject kind.')
    _need(role is None or record.get('role') == role, field, 'Wrong qualification role.')
    return record


def _value_ref(value, key, kind, index, field):
    if value is None:
        return
    spec = {
        ('RUNTIME_SUPPORT_RESULT', 'driverRef'): ('ARTIFACT',),
        ('RUNTIME_SUPPORT_RESULT', 'runtimeRef'): ('ARTIFACT',),
        ('RUNTIME_SUPPORT_RESULT', 'closureRef'): ('RUNTIME_CLOSURE',),
        ('LICENSE_ATTESTATION_RESULT', 'imageRef'): ('IMAGE',),
        ('ARTIFACT_ATTESTATION_RESULT', 'subjectRef'): ('ARTIFACT', 'ROOT'),
    }.get((kind, key))
    if spec:
        _resolve(index, value, 't', field, spec)


def _schema(envelope):
    keys = ('schema', 'taskId', 'revision', 'mode', 'authority', 'host', 'environment', 'guest', 'image',
            'roots', 'binding', 'sources', 'targets', 'operations', 'gaps', 'scenario', 'bindingSubjects', 'bindingRecords')
    _obj(envelope, keys, '$')
    for k, literal in (('schema', INPUT_SCHEMA), ('taskId', TASK), ('revision', REVISION)):
        _need(envelope[k] == literal, k, 'Unsupported fixed schema/task/revision.')
    mode = envelope['mode']
    _enum(mode, MODES, 'mode')
    _obj(envelope['authority'], ('preparationActivationSha256', 'baseSpecSha256', 'amendmentSha256',
                                  'reviewSha256', 'executionGrantSha256'), 'authority')
    for k in envelope['authority']:
        _typed(envelope['authority'][k], 'SHA', 'authority.' + k, k in ('reviewSha256', 'executionGrantSha256'))
    top = {
        'host': {'assetId': 'ID', 'bindingRef': 'b'},
        'guest': {'mode': 'GUEST_MODE', 'subjectRef': 't', 'configurationRef': 'b'},
        'image': {'subjectRef': 't!', 'path': 'PATH', 'sizeBytes': 'U64', 'sha256': 'SHA',
                  'provenanceRef': 's', 'licenseRef': 's'},
        'roots': {'infrastructurePath': 'PATH', 'evidencePath': 'PATH', 'ancestryBindingRef': 'b',
                  'writerOwnershipRef': 'b', 'createMode': 'CREATE'},
        'binding': {'artifactRefs': 'ARTIFACT_REFS', 'endpointRef': 'b', 'closureRef': 'b',
                    'supportRef': 's', 'dispatchGateRef': 'b', 'cancelRef': 'b', 'writerRef': 'b'},
    }
    for group, spec in top.items():
        record = envelope[group]
        if record is None:
            continue
        _obj(record, spec, group)
        for k, typ in spec.items():
            p = group + '.' + k
            v = record[k]
            if typ in ('s', 't', 'b', 't!'):
                if v is not None or typ.endswith('!'):
                    _ref(v, typ[0], p)
            elif typ == 'CREATE':
                _need(v == 'CREATE_NEW', p, 'Only CREATE_NEW is permitted.')
            elif typ == 'GUEST_MODE':
                _enum(v, ('PLANNED_GUEST', 'EXISTING_STOPPED_GUEST'), p)
            elif typ == 'ARTIFACT_REFS':
                _array(v, p, True)
                for i, ref in enumerate(v):
                    _ref(ref, 't', p + '.' + str(i))
            else:
                _typed(v, typ, p)
    environment = envelope['environment']
    if environment is not None:
        _obj(environment, ('osExpected', 'hypervisorExpected'), 'environment')
        for name, spec in (
            ('osExpected', {'product': 'ID', 'edition': 'ID', 'version': 'ID', 'build': 'ID', 'architecture': 'ARCH', 'sourceRef': 's'}),
            ('hypervisorExpected', {'family': 'FAMILY', 'version': 'ID', 'managementApi': 'ID', 'sourceRef': 's'})):
            rec = environment[name]
            if rec is None:
                continue
            p = 'environment.' + name
            _obj(rec, spec, p)
            for k, typ in spec.items():
                if typ == 's':
                    _ref(rec[k], 's', p + '.' + k)
                elif typ == 'FAMILY':
                    _need(rec[k] == 'HYPER_V', p + '.' + k, 'Unknown hypervisor family.')
                else:
                    _typed(rec[k], typ, p + '.' + k)
    _gaps(envelope['gaps'], 'gaps')
    scenario = envelope['scenario']
    fixture = None
    if scenario is not None:
        _need(mode == 'SYNTHETIC_FIXTURE', 'scenario', 'REAL_REQUEST cannot carry a synthetic scenario.')
        _obj(scenario, ('fixtureId', 'events', 'results'), 'scenario')
        _typed(scenario['fixtureId'], 'ID', 'scenario.fixtureId')
        fixture = scenario['fixtureId']
    for name in ('sources', 'targets', 'operations', 'bindingSubjects', 'bindingRecords'):
        _array(envelope[name], name)
    _need(sum(len(envelope[k]) for k in ('sources', 'targets', 'operations', 'bindingSubjects', 'bindingRecords')) <= 64,
          'bindingSubjects', 'Combined indexed records exceed 64.')
    ids = set()
    for name, namespace in (('sources', 's'), ('targets', 't'), ('operations', 'o'), ('bindingSubjects', 't'), ('bindingRecords', 'b')):
        for i, rec in enumerate(envelope[name]):
            p = name + '.' + str(i)
            _need(type(rec) is dict and 'id' in rec, p, 'Missing indexed record id.')
            _ref(rec['id'], namespace, p + '.id')
            _need(rec['id'] not in ids, p + '.id', 'Duplicate or aliased indexed id.')
            ids.add(rec['id'])
    for i, source in enumerate(envelope['sources']):
        _source(source, 'sources.' + str(i), mode, fixture)
    for i, target in enumerate(envelope['targets']):
        p = 'targets.' + str(i)
        _obj(target, ('id', 'mode', 'kind', 'identity', 'expectedSourceRef'), p)
        _need(target['mode'] == mode, p + '.mode', 'Mixed target modes.')
        _enum(target['kind'], TARGET_KINDS, p + '.kind')
        _typed(target['identity'], 'PATH' if type(target['identity']) is str and re.match(r'^[A-Za-z]:\\', target['identity']) else 'ID', p + '.identity')
        if mode == 'REAL_REQUEST' and target['kind'] == 'GUEST':
            _need(re.fullmatch(r'[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}', target['identity']),
                  p + '.identity', 'Real guest identity must be an exact GUID.')
        _ref(target['expectedSourceRef'], 's', p + '.expectedSourceRef')
    for i, subject in enumerate(envelope['bindingSubjects']):
        p = 'bindingSubjects.' + str(i)
        _obj(subject, ('id', 'kind', 'identity'), p)
        _enum(subject['kind'], SUBJECT_KINDS, p + '.kind')
        _typed(subject['identity'], 'PATH' if subject['kind'] in SUBJECT_KINDS[:3] else 'ID', p + '.identity')
    nodes_total = 0
    for i, binding in enumerate(envelope['bindingRecords']):
        p = 'bindingRecords.' + str(i)
        _enum(binding.get('kind'), BINDING_FIELDS, p + '.kind')
        _obj(binding, ('id', 'mode', 'kind', 'subjectRef', 'sourceRef', 'status', 'coverageKeys') + BINDING_FIELDS[binding['kind']], p)
        _need(binding['mode'] == mode, p + '.mode', 'Mixed binding modes.')
        _ref(binding['subjectRef'], 't', p + '.subjectRef')
        _ref(binding['sourceRef'], 's', p + '.sourceRef')
        _enum(binding['status'], STATUSES, p + '.status')
        _labels(binding['coverageKeys'], p + '.coverageKeys')
        for k in BINDING_FIELDS[binding['kind']]:
            v, q = binding[k], p + '.' + k
            if k == 'role':
                _enum(v, ROLES, q)
            elif k == 'createMode':
                _need(v == 'CREATE_NEW', q, 'Only CREATE_NEW is permitted.')
            elif k == 'nodes':
                _array(v, q)
                nodes_total += len(v)
                for j, node in enumerate(v):
                    r = q + '.' + str(j)
                    _obj(node, ('targetRef', 'parentRef', 'sealedIdentity', 'currentIdentity', 'reparseTag', 'hardlinkCount', 'status'), r)
                    _ref(node['targetRef'], 't', r + '.targetRef')
                    if node['parentRef'] is not None:
                        _ref(node['parentRef'], 't', r + '.parentRef')
                    for key, typ in (('sealedIdentity', 'ID'), ('currentIdentity', 'ID'), ('reparseTag', 'U32'), ('hardlinkCount', 'U64')):
                        _typed(node[key], typ, r + '.' + key, True)
                    _need(node['hardlinkCount'] is None or node['hardlinkCount'] > 0, r + '.hardlinkCount', 'Hardlink count must be positive.')
                    _enum(node['status'], STATUSES, r + '.status')
                    _need(not any(node[k] is None for k in ('sealedIdentity', 'currentIdentity', 'reparseTag', 'hardlinkCount')) or node['status'] == 'UNVERIFIED', r, 'Null node facts require UNVERIFIED status.')
            elif k.endswith('Ref'):
                if v is not None:
                    _ref(v, 't', q)
            else:
                _typed(v, 'SHA' if k == 'pinSha256' else 'BOOL', q, True)
            _need(v is not None or binding['status'] == 'UNVERIFIED', q, 'Null binding facts require UNVERIFIED status.')
        coverage = ROLES[binding['role']][1] if binding['kind'] == 'QUALIFICATION' else BINDING_FIELDS[binding['kind']]
        _need(set(binding['coverageKeys']) == set(coverage), p + '.coverageKeys', 'Binding coverage differs from its exact declared set.')
    _need(nodes_total <= 64, 'bindingRecords', 'Aggregate ancestry nodes exceed 64.')
    expected_count = 0
    instances = set()
    for i, operation in enumerate(envelope['operations']):
        p = 'operations.' + str(i)
        _obj(operation, ('id', 'kind', 'targetRef', 'expected', 'requiredKeys', 'sourceRef', 'dependencyIds'), p)
        _enum(operation['kind'], CATALOGUE, p + '.kind')
        _ref(operation['targetRef'], 't', p + '.targetRef')
        _expected(operation['expected'], CATALOGUE[operation['kind']], p + '.expected')
        if operation['kind'] == 'GUEST_EFFECTIVE_RESULT':
            cells = {x['key']: x for x in operation['expected']}
            _need(set(cells) == set(GUEST_EXPECTED), p + '.expected', 'Selected guest requires all fixed D1-D5 expectations.')
            for key, value in GUEST_EXPECTED.items():
                _need(type(cells[key]['value']) is type(value) and cells[key]['value'] == value
                      and cells[key]['requirement'] == 'REQUIRED_GUEST_EFFECTIVE', p + '.expected',
                      'Guest resource, channel and preservation expectations are immutable.')
        expected_count += len(operation['expected'])
        _labels(operation['requiredKeys'], p + '.requiredKeys')
        _need(set(operation['requiredKeys']) == set(CATALOGUE[operation['kind']]), p + '.requiredKeys', 'Mandatory catalogue keys cannot be hidden.')
        _ref(operation['sourceRef'], 's', p + '.sourceRef')
        _array(operation['dependencyIds'], p + '.dependencyIds', True)
        for j, dep in enumerate(operation['dependencyIds']):
            _ref(dep, 'o', p + '.dependencyIds.' + str(j))
        instance = (operation['kind'], operation['targetRef'])
        _need(instance not in instances, p, 'Duplicate kind and subject operation.')
        instances.add(instance)
    _need(expected_count <= 64, 'operations', 'Aggregate expected cells exceed 64.')
    _references(envelope)
    if scenario is not None:
        _scenario(scenario, envelope)


def _references(e):
    ix = _index(e)
    for i, source in enumerate(e['sources']):
        _resolve(ix, source['subjectRef'], 't', 'sources.' + str(i) + '.subjectRef')
        for k in ('issuer', 'documentRef', 'versionRef', 'subjectRef', 'observedAt', 'validUntil'):
            if source[k] is None:
                _need(any(g['field'] == 'sources.' + str(i) + '.' + k for g in e['gaps']),
                      'sources.' + str(i) + '.' + k, 'Nullable source member lacks its explicit gap.')
    for i, target in enumerate(e['targets']):
        _resolve(ix, target['expectedSourceRef'], 's', 'targets.' + str(i) + '.expectedSourceRef')
    for i, b in enumerate(e['bindingRecords']):
        p = 'bindingRecords.' + str(i)
        kind = (ROLES[b['role']][0],) if b['kind'] == 'QUALIFICATION' else None
        _resolve(ix, b['subjectRef'], 't', p + '.subjectRef', kind)
        _resolve(ix, b['sourceRef'], 's', p + '.sourceRef')
        if b['kind'] in ('ANCESTRY', 'WRITER_CREATE'):
            _resolve(ix, b['rootRef'], 't', p + '.rootRef', ('ROOT',))
        if b['kind'] == 'WRITER_CREATE':
            _resolve(ix, b['writerRef'], 't', p + '.writerRef', ('WRITER',))
            _resolve(ix, b['subjectRef'], 't', p + '.subjectRef', ('EVIDENCE_LEAF',))
        if b['kind'] == 'ANCESTRY':
            _resolve(ix, b['subjectRef'], 't', p + '.subjectRef', ('EVIDENCE_LEAF',))
            _resolve(ix, b['leafParentRef'], 't', p + '.leafParentRef', ('ROOT', 'PATH_COMPONENT'))
            parents = {}
            for j, node in enumerate(b['nodes']):
                q = p + '.nodes.' + str(j)
                _resolve(ix, node['targetRef'], 't', q + '.targetRef', ('ROOT', 'PATH_COMPONENT'))
                _resolve(ix, node['parentRef'], 't', q + '.parentRef', ('ROOT', 'PATH_COMPONENT'))
                _need(node['targetRef'] not in parents, q + '.targetRef', 'Duplicate ancestry node.')
                parents[node['targetRef']] = node['parentRef']
            _acyclic({k: [v] if v in parents else [] for k, v in parents.items()}, p + '.nodes')
    subject_kinds = {'OBSERVER_ARCH_RESULT': ('OBSERVER',), 'HOST_VERSION_RESULT': ('HOST',),
                     'IMAGE_METADATA_RESULT': ('IMAGE',), 'ARTIFACT_ATTESTATION_RESULT': ('ARTIFACT', 'ROOT'),
                     'LICENSE_ATTESTATION_RESULT': ('IMAGE', 'LICENSE_SCOPE'), 'RUNTIME_SUPPORT_RESULT': ('RUNTIME_CLOSURE',),
                     'GUEST_EFFECTIVE_RESULT': ('GUEST',), 'MANAGEMENT_DOMAIN_RESULT': ('MANAGEMENT_DOMAIN',)}
    for i, op in enumerate(e['operations']):
        p = 'operations.' + str(i)
        _resolve(ix, op['targetRef'], 't', p + '.targetRef', subject_kinds[op['kind']])
        _resolve(ix, op['sourceRef'], 's', p + '.sourceRef')
        for j, cell in enumerate(op['expected']):
            _resolve(ix, cell['sourceRef'], 's', p + '.expected.' + str(j) + '.sourceRef')
            _value_ref(cell['value'], cell['key'], op['kind'], ix, p + '.expected.' + str(j) + '.value')
        for j, dep in enumerate(op['dependencyIds']):
            _resolve(ix, dep, 'o', p + '.dependencyIds.' + str(j))
    _acyclic({x['id']: x['dependencyIds'] for x in e['operations']}, 'operations.dependencyIds')
    fields = {
        ('host', 'bindingRef'): ('b', ('QUALIFICATION',), 'HOST_IDENTITY'),
        ('guest', 'subjectRef'): ('t', ('GUEST',), None),
        ('guest', 'configurationRef'): ('b', ('QUALIFICATION',), 'GUEST_CONFIGURATION'),
        ('image', 'subjectRef'): ('t', ('IMAGE',), None),
        ('image', 'provenanceRef'): ('s', None, None), ('image', 'licenseRef'): ('s', None, None),
        ('roots', 'ancestryBindingRef'): ('b', ('ANCESTRY',), None),
        ('roots', 'writerOwnershipRef'): ('b', ('WRITER_CREATE',), None),
        ('binding', 'supportRef'): ('s', None, None), ('binding', 'writerRef'): ('b', ('WRITER_CREATE',), None),
    }
    for key, role in (('endpointRef', 'ENDPOINT'), ('closureRef', 'RUNTIME_CLOSURE'),
                      ('dispatchGateRef', 'DISPATCH_GATE'), ('cancelRef', 'OWNED_INTERACTION')):
        fields['binding', key] = ('b', ('QUALIFICATION',), role)
    for (group, key), (ns, kinds, role) in fields.items():
        if e[group] is not None:
            _resolve(ix, e[group][key], ns, group + '.' + key, kinds, role)
    if e['environment']:
        for k, v in e['environment'].items():
            if v:
                _resolve(ix, v['sourceRef'], 's', 'environment.' + k + '.sourceRef')
    if e['binding']:
        for i, ref in enumerate(e['binding']['artifactRefs']):
            _resolve(ix, ref, 't', 'binding.artifactRefs.' + str(i), ('ARTIFACT',))
            _need(sum(b['kind'] == 'PIN' and b['subjectRef'] == ref for b in e['bindingRecords']) == 1,
                  'binding.artifactRefs.' + str(i), 'Each artifact requires exactly one supplied PIN.')


def _acyclic(edges, field):
    active, done = set(), set()
    def visit(node):
        _need(node not in active, field, 'Cyclic supplied relation.')
        if node in done:
            return
        active.add(node)
        for dep in edges[node]:
            visit(dep)
        active.remove(node)
        done.add(node)
    for node in edges:
        visit(node)


def validate_error(error, envelope=None, operation_id=None):
    _obj(error, ERROR_KEYS, 'error')
    _enum(error['domain'], DOMAINS, 'error.domain')
    _enum(error['codeKind'], ('WIN32', 'HRESULT', 'ERROR_RECORD', 'CONTRACT'), 'error.codeKind')
    code = error['codeOrNull']
    if error['codeKind'] == 'CONTRACT':
        _enum(code, REASONS, 'error.codeOrNull')
    elif code is not None:
        if error['codeKind'] == 'WIN32':
            _int(code, 'error.codeOrNull', 4294967295)
        elif error['codeKind'] == 'HRESULT':
            _int(code, 'error.codeOrNull', 2147483647, -2147483648)
        else:
            _typed(code, 'ID', 'error.codeOrNull')
    _typed(error['categoryOrNull'], 'ID', 'error.categoryOrNull', True)
    _typed(error['messagePrefix'], 'TEXT', 'error.messagePrefix')
    _typed(error['messageComplete'], 'BOOL', 'error.messageComplete')
    if code is None or error['categoryOrNull'] is None:
        _need(not error['messageComplete'] and bool(error['messagePrefix']), 'error', 'Unknown original extraction requires explained incomplete message.')
        if envelope is not None:
            _need(any(g['code'] == 'EVIDENCE_INCOMPLETE' for g in envelope.get('gaps', [])),
                  'error', 'Unknown extraction requires EVIDENCE_INCOMPLETE gap.')
    opref = error['operationId']
    if opref is not None:
        _ref(opref, 'o', 'error.operationId')
        _need(operation_id is None or opref == operation_id, 'error.operationId', 'Error belongs to another operation.')
    else:
        _need(operation_id is None and error['domain'] == 'CONTROLLER',
              'error.operationId', 'Null operation only allowed for controller/stop/writer events.')
    source = error['sourceRef']
    if source is None:
        _need(error['domain'] == 'CONTROLLER' and error['codeKind'] == 'CONTRACT', 'error.sourceRef', 'Original provider error requires trusted provenance.')
    else:
        _ref(source, 's', 'error.sourceRef')
    if envelope is not None:
        ix = _index(envelope)
        op = _resolve(ix, opref, 'o', 'error.operationId')
        s = _resolve(ix, source, 's', 'error.sourceRef')
        if s:
            _need(s['sourceKind'] != 'DECLARATION', 'error.sourceRef', 'Declaration cannot establish original provider error provenance.')
            _need(s['validity'] == 'QUALIFIED' and all(s[k] is not None for k in ('issuer', 'documentRef', 'versionRef', 'observedAt', 'validUntil')),
                  'error.sourceRef', 'Unqualified original error provenance.')
            _need(_time(s['validUntil']) > _time(s['observedAt']), 'error.sourceRef', 'Original error provenance is stale.')
            _need(s['mode'] == envelope['mode'], 'error.sourceRef', 'Original error provenance mode mismatch.')
            _need({'error.code', 'error.category'} <= set(s['coverageKeys']), 'error.sourceRef', 'Error source coverage missing.')
            _need(op is None or s['subjectRef'] == op['targetRef'], 'error.sourceRef', 'Error source subject mismatch.')


def validate_error_state(primary, secondary, envelope=None, operation_id=None):
    _array(secondary, 'secondaryErrors')
    _need(primary is not None or not secondary, 'secondaryErrors', 'Secondary errors require first primary.')
    if primary is not None:
        validate_error(primary, envelope, operation_id)
    for error in secondary:
        validate_error(error, envelope, operation_id)


def _operation_result(result, envelope, field):
    _obj(result, ('operationId', 'kind', 'targetRef', 'mode', 'execution', 'expected', 'facts', 'comparisons',
                  'provenance', 'primaryError', 'secondaryErrors', 'reasonCodes'), field)
    ix = _index(envelope)
    _ref(result['operationId'], 'o', field + '.operationId')
    _ref(result['targetRef'], 't', field + '.targetRef')
    op = _resolve(ix, result['operationId'], 'o', field + '.operationId')
    for key in ('kind', 'targetRef'):
        _need(result[key] == op[key], field + '.' + key, 'Scoped result does not match declared operation.')
    _need(result['mode'] == envelope['mode'], field + '.mode', 'Result mode mismatch.')
    _enum(result['execution'], ('NOT_RUN', 'ENTRY_OBSERVED', 'UNKNOWN'), field + '.execution')
    _expected(result['expected'], CATALOGUE[op['kind']], field + '.expected')
    _need(result['expected'] == op['expected'], field + '.expected', 'Expected values changed in result.')
    _array(result['provenance'], field + '.provenance')
    retained = set()
    for i, source in enumerate(result['provenance']):
        p = field + '.provenance.' + str(i)
        _source(source, p, envelope['mode'], envelope['scenario']['fixtureId'] if envelope['scenario'] else None)
        _need(source['id'] not in retained and ix.get(source['id']) == source, p, 'Duplicate, changed or unretained source record.')
        retained.add(source['id'])
    needed = {op['sourceRef']} | {x['sourceRef'] for x in result['expected']}
    _array(result['facts'], field + '.facts')
    seen = set()
    for i, fact in enumerate(result['facts']):
        p = field + '.facts.' + str(i)
        _obj(fact, ('key', 'type', 'status', 'valueOrNull', 'sourceRef'), p)
        _need(type(fact['key']) is str and fact['key'] in CATALOGUE[op['kind']] and fact['key'] not in seen, p + '.key', 'Unknown or duplicate fact key.')
        seen.add(fact['key'])
        _need(fact['type'] == CATALOGUE[op['kind']][fact['key']], p + '.type', 'Wrong fact type.')
        _enum(fact['status'], FACT_STATUSES, p + '.status')
        null = fact['valueOrNull'] is None
        _need(not null or fact['status'] not in ('OBSERVED', 'DECLARED_ONLY'), p + '.valueOrNull', 'Value-bearing status requires a value.')
        _need(null or fact['status'] in ('OBSERVED', 'DECLARED_ONLY', 'OBSERVED_ABSENT', 'OBSERVED_STOPPED'),
              p + '.valueOrNull', 'Nonvalue status cannot carry a fabricated value.')
        _typed(fact['valueOrNull'], fact['type'], p + '.valueOrNull', null)
        _value_ref(fact['valueOrNull'], fact['key'], op['kind'], ix, p + '.valueOrNull')
        if op['kind'] == 'ARTIFACT_ATTESTATION_RESULT' and fact['key'] == 'subjectRef' and not null:
            _need(fact['valueOrNull'] == op['targetRef'], p + '.valueOrNull', 'Attestation subject differs from operation target.')
        if fact['sourceRef'] is None:
            _need(null and fact['status'] not in ('OBSERVED_ABSENT', 'OBSERVED_STOPPED'), p + '.sourceRef', 'Observed fact requires provenance.')
        else:
            _resolve(ix, fact['sourceRef'], 's', p + '.sourceRef')
            needed.add(fact['sourceRef'])
        informational_unknown = op['kind'] == 'MANAGEMENT_DOMAIN_RESULT' and fact['status'] == 'UNKNOWN'
        _need(not null or bool(result['reasonCodes']) or informational_unknown, p, 'Null required fact requires a reason code.')
    _need(seen == set(op['requiredKeys']), field + '.facts', 'Required facts missing.')
    _array(result['comparisons'], field + '.comparisons')
    compared = set()
    for i, comparison in enumerate(result['comparisons']):
        p = field + '.comparisons.' + str(i)
        _obj(comparison, ('key', 'outcome'), p)
        _need(type(comparison['key']) is str and comparison['key'] in {x['key'] for x in op['expected']} and comparison['key'] not in compared,
              p + '.key', 'Unknown or duplicate comparison key.')
        compared.add(comparison['key'])
        _enum(comparison['outcome'], ('MATCH', 'MISMATCH', 'UNESTABLISHED', 'NOT_APPLICABLE'), p + '.outcome')
    # An input may have no computed comparisons yet; parent evaluates every
    # expected cell. Supplied outcomes are typed but never accepted as proof.
    try:
        validate_error_state(result['primaryError'], result['secondaryErrors'], envelope, op['id'])
    except _Invalid as exc:
        # Retain a bounded logical location in the actual supplied result.
        raise _Invalid(field + '.' + exc.field, exc.reason) from None
    for err in ([result['primaryError']] if result['primaryError'] else []) + result['secondaryErrors']:
        if err['sourceRef']:
            needed.add(err['sourceRef'])
    _need(needed <= retained, field + '.provenance', 'Referenced source missing from scoped provenance.')
    _array(result['reasonCodes'], field + '.reasonCodes', True)
    for reason in result['reasonCodes']:
        _enum(reason, REASONS, field + '.reasonCodes')


def validate_operation_result(result, envelope, operation_id=None):
    """Optional parent hook: same structural checks as inline scenario results."""
    _walk(result)
    _operation_result(result, envelope, 'operationResult')
    _need(operation_id is None or result['operationId'] == operation_id,
          'operationResult.operationId', 'Scoped result operation mismatch.')


def _scenario(scenario, envelope):
    ix = _index(envelope)
    _array(scenario['results'], 'scenario.results')
    result_ids = set()
    for i, result in enumerate(scenario['results']):
        p = 'scenario.results.' + str(i)
        _operation_result(result, envelope, p)
        _need(result['operationId'] not in result_ids, p + '.operationId', 'Duplicate scenario result.')
        result_ids.add(result['operationId'])
    _need(sum(len(x['facts']) for x in scenario['results']) <= 64, 'scenario.results', 'Aggregate fact cells exceed 64.')
    _need(sum(len(x['expected']) for x in scenario['results']) <= 64, 'scenario.results', 'Aggregate result expectations exceed 64.')
    _array(scenario['events'], 'scenario.events')
    previous = -1
    for i, event in enumerate(scenario['events']):
        p = 'scenario.events.' + str(i)
        _obj(event, ('sequence', 'timeMs', 'event', 'operationId', 'interactionRef', 'resultRef'), p)
        _typed(event['sequence'], 'MS', p + '.sequence')
        _need(event['sequence'] > previous, p + '.sequence', 'Event sequence must be strictly ordered.')
        previous = event['sequence']
        _typed(event['timeMs'], 'MS', p + '.timeMs')
        _enum(event['event'], EVENTS, p + '.event')
        _resolve(ix, event['operationId'], 'o', p + '.operationId')
        _resolve(ix, event['interactionRef'], 'b', p + '.interactionRef', ('QUALIFICATION',), 'OWNED_INTERACTION')
        if event['resultRef'] is not None:
            _ref(event['resultRef'], 'o', p + '.resultRef')
            _need(event['resultRef'] in result_ids and event['resultRef'] == event['operationId'], p + '.resultRef', 'Result event does not identify its unique scoped result.')
        if event['event'] in ('REQUEST_ENTRY', 'RESULT_RETURN', 'PAYLOAD_ERROR'):
            _need(event['operationId'] is not None, p + '.operationId', 'Operation event requires operation reference.')
        if event['event'] == 'RESULT_RETURN':
            _need(event['resultRef'] is not None, p + '.resultRef', 'Return event requires result reference.')
        if event['event'] in ('CANCEL_ATTEMPT', 'CANCEL_SENT', 'CANCEL_ERROR', 'OWNED_ACK'):
            _need(event['interactionRef'] is not None, p + '.interactionRef', 'Interaction event requires owned qualification reference.')


class _Diagnostics:
    """Aggregate by predicate, retaining all affected bounded array coordinates.

    Numeric coordinates, never attacker-controlled IDs, fit within Text even for
    all 64 nodes. Grouping preserves first diagnostic order and distinct codes.
    """
    def __init__(self):
        self.items = {}

    def add(self, code, field, reason, owner='03', coordinate=None):
        normalized = re.sub(r'\.\d+(?=\.|$)', '.*', field)
        key = (code, normalized, owner, reason)
        if key not in self.items:
            self.items[key] = [field, []]
        coords = self.items[key][1]
        if coordinate is None:
            coordinate = '.'.join(re.findall(r'(?<=\.)\d+(?=\.|$)', field))
        if coordinate and coordinate not in coords:
            coords.append(coordinate)

    def finish(self):
        output = []
        for (code, normalized, owner, reason), (field, coords) in self.items.items():
            if len(coords) > 1:
                field = normalized
                reason += ' Affected indices: ' + ','.join(coords) + '.'
            output.append(gap(code, field, owner, reason))
        # Predicate families are finite; this is an invariant, never truncation.
        _need(len(output) <= 64, 'gaps', 'Diagnostic predicate bound exceeded.')
        return output


def _source_diagnostics(source, subject, coverage, field, diag, expected=None, suppress_subject=False):
    if not suppress_subject and source['subjectRef'] != subject:
        diag.add('TARGET_MISMATCH', field + '.subjectRef', 'Source subject differs from the selected subject.')
    if source['validity'] == 'STALE':
        diag.add('STALE_EVIDENCE', field + '.validity', 'Supplied source is stale.')
    elif source['validity'] != 'QUALIFIED' or any(source[k] is None for k in ('issuer', 'documentRef', 'versionRef', 'observedAt', 'validUntil')):
        diag.add('PROVENANCE_UNVERIFIED', field + '.validity', 'Supplied source is not independently qualified.')
    if not set(coverage) <= set(source['coverageKeys']):
        diag.add('COVERAGE_GAP', field + '.coverageKeys', 'Supplied source lacks required coverage.')
    if source['observedAt'] and source['validUntil'] and _time(source['validUntil']) <= _time(source['observedAt']):
        diag.add('STALE_EVIDENCE', field + '.validUntil', 'Source validity ends before its observation.')
    if expected is not None:
        if source['id'] == expected['id']:
            diag.add('EXPECTED_OBSERVED_SOURCE_REUSE', field, 'Expected and observed source must be independent.')
        elif expected['observedAt'] is None or source['observedAt'] is None or _time(expected['observedAt']) >= _time(source['observedAt']):
            diag.add('EXPECTED_OBSERVED_SOURCE_REUSE', field, 'Expected authority must predate observed provenance.')
        if expected['validUntil'] and source['observedAt'] and _time(expected['validUntil']) <= _time(source['observedAt']):
            diag.add('STALE_EVIDENCE', field, 'Expected authority is stale at the supplied observation.')


def _semantic(e):
    ix, d = _index(e), _Diagnostics()
    for i, target in enumerate(e['targets']):
        _source_diagnostics(ix[target['expectedSourceRef']], target['id'], (), 'targets.' + str(i) + '.expectedSourceRef', d)
    for i, op in enumerate(e['operations']):
        p, observed = 'operations.' + str(i), ix[op['sourceRef']]
        _source_diagnostics(observed, op['targetRef'], op['requiredKeys'], p + '.sourceRef', d)
        for j, cell in enumerate(op['expected']):
            expected = ix[cell['sourceRef']]
            q = p + '.expected.' + str(j) + '.sourceRef'
            _source_diagnostics(expected, op['targetRef'], (cell['key'],), q, d)
            _source_diagnostics(observed, op['targetRef'], (), q, d, expected)
        for key in ('subjectRef', 'imageRef'):
            for cell in op['expected']:
                if cell['key'] == key and op['kind'] in ('ARTIFACT_ATTESTATION_RESULT', 'LICENSE_ATTESTATION_RESULT') and cell['value'] != op['targetRef']:
                    d.add('TARGET_MISMATCH', p + '.expected', 'Reference-valued expectation names another subject.')
    if e['scenario']:
        requests = {op['id']: op for op in e['operations']}
        for i, result in enumerate(e['scenario']['results']):
            request = requests[result['operationId']]
            expectations = {cell['key']: cell for cell in request['expected']}
            for j, fact in enumerate(result['facts']):
                if fact['sourceRef']:
                    cell = expectations.get(fact['key'])
                    _source_diagnostics(ix[fact['sourceRef']], result['targetRef'], (fact['key'],),
                                        'scenario.results.' + str(i) + '.facts.' + str(j) + '.sourceRef', d,
                                        ix[cell['sourceRef']] if cell is not None else None)
    for i, b in enumerate(e['bindingRecords']):
        p = 'bindingRecords.' + str(i)
        _source_diagnostics(ix[b['sourceRef']], b['subjectRef'], b['coverageKeys'], p + '.sourceRef', d)
        if b['status'] != 'QUALIFIED':
            d.add('STALE_EVIDENCE' if b['status'] == 'STALE' else 'PROVENANCE_UNVERIFIED', p + '.status', 'Supplied binding is unqualified.')
        for k in BINDING_FIELDS[b['kind']]:
            if b[k] is None:
                d.add('REQUIRED_UNKNOWN', p + '.' + k, 'Required supplied binding value is unknown.')
        if b['kind'] == 'WRITER_CREATE':
            if b['soleWriter'] is False:
                d.add('BINDING_ERROR', p + '.soleWriter', 'Exclusive writer ownership is not affirmed.')
            if b['leafExists'] is True:
                d.add('WRITER_ERROR', p + '.leafExists', 'CREATE_NEW cannot admit an existing leaf.')
        if b['kind'] == 'ANCESTRY':
            _ancestry_diagnostics(b, ix, p, d)
    _top_correlations(e, ix, d)
    return d.finish()


def _ancestry_diagnostics(b, ix, p, d):
    """Input-level path facts, independent of any separately supplied request."""
    nodes = b['nodes']
    if not nodes:
        d.add('BINDING_ERROR', p + '.nodes', 'The complete supplied ancestor chain is missing.')
    refs = [n['targetRef'] for n in nodes]
    if b['rootRef'] is not None and b['rootRef'] not in refs:
        d.add('BINDING_ERROR', p + '.rootRef', 'Approved root is absent from the supplied chain.')
    if b['leafParentRef'] is not None and (not refs or b['leafParentRef'] != refs[-1]):
        d.add('TARGET_MISMATCH', p + '.leafParentRef', 'Supplied leaf parent differs from the chain endpoint.')
    leaf_path = ix[b['subjectRef']]['identity']
    direct_parent = leaf_path.rsplit('\\', 1)[0]
    if len(direct_parent) == 2:
        direct_parent += '\\'
    if b['leafParentRef'] and ix[b['leafParentRef']]['identity'] != direct_parent:
        d.add('BINDING_ERROR', p + '.leafParentRef', 'Leaf path does not have the exact supplied direct parent.')
    if b['rootRef'] and not leaf_path.startswith(ix[b['rootRef']]['identity'].rstrip('\\') + '\\'):
        d.add('BINDING_ERROR', p + '.rootRef', 'Leaf is not within the exact supplied infrastructure root.')
    for j, node in enumerate(nodes):
        q = p + '.nodes.' + str(j)
        if node['parentRef'] != (nodes[j-1]['targetRef'] if j else None):
            d.add('BINDING_ERROR', q + '.parentRef', 'Supplied chain is not ordered from its volume anchor.')
        path = ix[node['targetRef']]['identity']
        if j == 0:
            valid_path = re.fullmatch(r'[A-Za-z]:\\', path) is not None
        else:
            actual_parent = path.rsplit('\\', 1)[0]
            if len(actual_parent) == 2:
                actual_parent += '\\'
            valid_path = actual_parent == ix[nodes[j-1]['targetRef']]['identity']
        if not valid_path:
            d.add('BINDING_ERROR', q + '.targetRef', 'Supplied paths do not form exact direct-parent segments.')
        if node['status'] != 'QUALIFIED':
            d.add('STALE_EVIDENCE' if node['status'] == 'STALE' else 'PROVENANCE_UNVERIFIED', q + '.status', 'Supplied ancestor status is unqualified.')
        for key in ('sealedIdentity', 'currentIdentity', 'reparseTag', 'hardlinkCount'):
            if node[key] is None:
                d.add('REQUIRED_UNKNOWN', q + '.' + key, 'Required supplied node value is unknown.')
        if node['sealedIdentity'] is not None and node['currentIdentity'] is not None and node['sealedIdentity'] != node['currentIdentity']:
            d.add('BINDING_ERROR', q + '.currentIdentity', 'Supplied current identity differs from the sealed identity.')
        if node['reparseTag'] is not None and node['reparseTag'] != 0:
            d.add('BINDING_ERROR', q + '.reparseTag', 'A supplied ancestor has a nonzero reparse tag.')
        if node['hardlinkCount'] is not None and node['hardlinkCount'] != 1:
            d.add('BINDING_ERROR', q + '.hardlinkCount', 'A supplied node has a hardlink count other than one.')


def _top_correlations(e, ix, d):
    def mismatch(condition, field):
        if not condition:
            d.add('TARGET_MISMATCH', field, 'Supplied reference does not match its declared subject or root.')
    host = e['host']
    host_subject = None
    if host and host['bindingRef']:
        b = ix[host['bindingRef']]
        host_subject = b['subjectRef']
        mismatch(ix[host_subject]['identity'] == host['assetId'], 'host.bindingRef')
    if e['environment']:
        for key, rec in e['environment'].items():
            if rec:
                source = ix[rec['sourceRef']]
                _source_diagnostics(source, host_subject if host_subject else source['subjectRef'],
                                    [k for k in rec if k != 'sourceRef'], 'environment.' + key + '.sourceRef', d)
                _need(source['subjectRef'] is not None and ix[source['subjectRef']]['kind'] == 'HOST',
                      'environment.' + key + '.sourceRef', 'Environment expectation requires selected HOST source.')
                if key == 'osExpected':
                    ops = [o for o in e['operations'] if o['kind'] == 'HOST_VERSION_RESULT' and o['targetRef'] == source['subjectRef']]
                    for op in ops:
                        cells = {x['key']: x for x in op['expected']}
                        mismatch(all(k in cells and cells[k]['value'] == rec[k] and cells[k]['sourceRef'] == rec['sourceRef']
                                     for k in rec if k != 'sourceRef'), 'environment.osExpected')
    guest = e['guest']
    if guest and guest['subjectRef'] and guest['configurationRef']:
        mismatch(ix[guest['configurationRef']]['subjectRef'] == guest['subjectRef'], 'guest.configurationRef')
    image = e['image']
    if image:
        for k, coverage in (('provenanceRef', ('artifactDigest', 'scope', 'validity')), ('licenseRef', ('imageRef', 'useScope', 'entitlement', 'validity'))):
            if image[k]:
                _source_diagnostics(ix[image[k]], image['subjectRef'], coverage, 'image.' + k, d)
    roots = e['roots']
    if roots:
        for key in ('ancestryBindingRef', 'writerOwnershipRef'):
            if roots[key]:
                b = ix[roots[key]]
                mismatch(ix[b['subjectRef']]['identity'] == roots['evidencePath'], 'roots.' + key)
                if b['rootRef']:
                    mismatch(ix[b['rootRef']]['identity'] == roots['infrastructurePath'], 'roots.' + key + '.rootRef')
    binding = e['binding']
    if binding:
        if roots and roots['writerOwnershipRef'] and binding['writerRef']:
            mismatch(roots['writerOwnershipRef'] == binding['writerRef'], 'binding.writerRef')
        if binding['supportRef'] and binding['closureRef']:
            closure = ix[binding['closureRef']]
            _source_diagnostics(ix[binding['supportRef']], closure['subjectRef'], ('supportCoverageKeys',), 'binding.supportRef', d)
        for i, ref in enumerate(binding['artifactRefs']):
            pin = next(b for b in e['bindingRecords'] if b['kind'] == 'PIN' and b['subjectRef'] == ref)
            expected = [c for o in e['operations'] if o['kind'] == 'ARTIFACT_ATTESTATION_RESULT' and o['targetRef'] == ref
                        for c in o['expected'] if c['key'] == 'artifactDigest']
            if not expected:
                d.add('MISSING_EXPECTED_SOURCE', 'binding.artifactRefs.' + str(i), 'Artifact pin lacks an independent expected attestation digest.')
            elif pin['pinSha256'] != expected[0]['value']:
                d.add('PROVENANCE_UNVERIFIED', 'binding.artifactRefs.' + str(i), 'Artifact pin differs from independent attestation digest.')


_MISSING = (
    ('authority.reviewSha256', (), 'MISSING_EXPECTED_SOURCE', '08', 'REAL_REQUEST requires applicable independent review.'),
    ('authority.executionGrantSha256', (), 'MISSING_EXECUTION_GRANT', 'PM', 'REAL_REQUEST requires a separate unconsumed execution grant.'),
    ('host', ('assetId', 'bindingRef'), 'MISSING_TARGET', 'ENVIRONMENT', 'REAL_REQUEST requires an independently supplied host identity and binding.'),
    ('environment', ('osExpected',), 'MISSING_VERSION_BINDING', 'ENVIRONMENT', 'REAL_REQUEST requires exact independently supplied OS and hypervisor expectations.'),
    ('environment.hypervisorExpected', (), 'MISSING_VERSION_BINDING', 'ENVIRONMENT', 'REAL_REQUEST requires exact independently supplied hypervisor expectations.'),
    ('guest', ('subjectRef', 'configurationRef'), 'MISSING_TARGET', 'ENVIRONMENT', 'REAL_REQUEST requires an independently supplied guest subject and configuration binding.'),
    ('image', ('subjectRef', 'path', 'sizeBytes', 'sha256'), 'MISSING_TARGET', 'ENVIRONMENT', 'REAL_REQUEST requires an independently supplied image subject, integrity, provenance and entitlement inputs.'),
    ('image.provenanceRef', (), 'MISSING_EXPECTED_SOURCE', 'ENVIRONMENT', 'REAL_REQUEST requires independently supplied image provenance.'),
    ('image.licenseRef', (), 'MISSING_LICENSE', 'IMAGE_LICENSE', 'REAL_REQUEST requires independently supplied image entitlement.'),
    ('roots', ('infrastructurePath', 'evidencePath', 'ancestryBindingRef', 'writerOwnershipRef'), 'MISSING_ROOT', 'PM', 'REAL_REQUEST requires the approved roots and supplied ancestry/writer bindings.'),
    ('binding', ('artifactRefs', 'closureRef', 'supportRef'), 'MISSING_RUNTIME_CLOSURE', '03', 'REAL_REQUEST requires the reviewed artifact/runtime/support and endpoint/gate/cancel/writer bindings.'),
    ('binding', ('endpointRef', 'dispatchGateRef', 'cancelRef', 'writerRef'), 'UNSUPPORTED_BINDING', '03', 'REAL_REQUEST requires reviewed endpoint, entry gate, cancellation and writer bindings.'),
)


def _missing(e):
    if e['mode'] == 'SYNTHETIC_FIXTURE':
        output = [] if e['scenario'] is not None else [gap('MISSING_EXPECTED_SOURCE', 'scenario', '03', 'SYNTHETIC_FIXTURE requires supplied scenario records.')]
        for operation in e['operations']:
            if operation['kind'] == 'GUEST_EFFECTIVE_RESULT':
                for item in selected_guest_gaps(e, operation):
                    if item not in output:
                        output.append(item)
        return output
    output = []
    for field, members, code, owner, reason in _MISSING:
        parts = field.split('.')
        if len(parts) == 2 and e[parts[0]] is None:
            continue
        value = e[parts[0]] if len(parts) == 1 else e[parts[0]][parts[1]]
        if field == 'binding' and code == 'UNSUPPORTED_BINDING' and value is None:
            continue
        path = field if value is None else None
        if value is not None:
            for member in members:
                if value[member] is None or member == 'artifactRefs' and not value[member]:
                    path = field + '.' + member
                    break
        if path is not None:
            output.append(gap(code, path, owner, reason))
    return output


def selected_guest_gaps(e, operation):
    """Selected supplied synthetic guest qualification only; no real discovery."""
    if e['mode'] != 'SYNTHETIC_FIXTURE' or operation['kind'] != 'GUEST_EFFECTIVE_RESULT':
        return []
    guest = e['guest']
    if guest is None or guest['subjectRef'] is None or guest['configurationRef'] is None:
        return [gap('MISSING_TARGET', 'guest', 'ENVIRONMENT', 'Selected synthetic guest requires its supplied subject and GUEST_CONFIGURATION binding.')]
    if guest['subjectRef'] != operation['targetRef']:
        return [gap('TARGET_MISMATCH', 'guest.subjectRef', 'ENVIRONMENT', 'Selected synthetic guest configuration names another subject.')]
    ix = _index(e)
    binding = ix.get(guest['configurationRef'])
    if binding is None or binding.get('kind') != 'QUALIFICATION' or binding.get('role') != 'GUEST_CONFIGURATION' or binding.get('subjectRef') != operation['targetRef']:
        return [gap('TARGET_MISMATCH', 'guest.configurationRef', 'ENVIRONMENT', 'Selected guest requires a matching GUEST_CONFIGURATION qualification.')]
    required = set(ROLES['GUEST_CONFIGURATION'][1])
    source = ix.get(binding['sourceRef'])
    if source is not None and source['sourceKind'] == 'DECLARATION':
        return [gap('DECLARATION_ONLY', 'guest.configurationRef', 'ENVIRONMENT', 'Selected guest effective configuration, channel and lifecycle qualification cannot be established by declaration-only provenance.')]
    if binding['status'] != 'QUALIFIED' or not required <= set(binding['coverageKeys']) or source is None or source['validity'] != 'QUALIFIED' or source['subjectRef'] != operation['targetRef'] or not required <= set(source['coverageKeys']) or any(source[k] is None for k in ('issuer', 'documentRef', 'versionRef', 'observedAt', 'validUntil')):
        return [gap('PROVENANCE_UNVERIFIED', 'guest.configurationRef', 'ENVIRONMENT', 'Selected guest effective configuration, channel and lifecycle coverage must be qualified.')]
    if utc_order(source['validUntil']) <= utc_order(source['observedAt']):
        return [gap('STALE_EVIDENCE', 'guest.configurationRef', 'ENVIRONMENT', 'Selected guest qualification validity ends before its observation.')]
    return []


def _raw(raw):
    _need(type(raw) is bytes and len(raw) <= 65536, '$raw', 'Input must be at most 65536 raw bytes.')
    try:
        text = raw.decode('utf-8', 'strict')
    except UnicodeError:
        raise _Invalid('$raw', 'Input is not strict UTF8.') from None
    # Bound decoder recursion before constructing containers, respecting strings.
    nesting, quoted, escape = 0, False, False
    for c in text:
        if quoted:
            if escape:
                escape = False
            elif c == '\\':
                escape = True
            elif c == '"':
                quoted = False
        elif c == '"':
            quoted = True
        elif c in '[{':
            nesting += 1
            _need(nesting <= 8, '$raw', 'JSON nesting depth exceeds eight.')
        elif c in ']}':
            nesting -= 1
    def pairs(items):
        obj = {}
        for k, v in items:
            _need(k not in obj, '$raw', 'Duplicate JSON key.')
            obj[k] = v
        return obj
    def constant(_):
        raise _Invalid('$raw', 'Nonfinite JSON number.')
    try:
        return json.loads(text, object_pairs_hook=pairs, parse_constant=constant)
    except (json.JSONDecodeError, RecursionError, ValueError) as exc:
        if isinstance(exc, _Invalid):
            raise
        reason = ('JSON ended before the schema value was supplied.' if raw == b'{"schema":'
                  else 'Malformed JSON input.')
        raise _Invalid('$raw', reason) from None


def decode_input(raw):
    try:
        e = _raw(raw)
        _walk(e)
        _schema(e)
        diagnostics = _semantic(e)
        missing = _missing(e)
        combined = missing + diagnostics
        _need(len(combined) <= 64, 'gaps', 'Diagnostic bound exceeded.')
    except _Invalid as exc:
        field = exc.field.removeprefix('$.')
        return {'status': 'SCHEMA_INVALID', 'inputRef': None,
                'gaps': [gap('SCHEMA_INVALID', field, '03', exc.reason)]}, None
    if combined:
        return {'status': 'MISSING_INPUT', 'inputRef': None, 'gaps': combined}, e
    return {'status': 'OK', 'inputRef': 'input:0', 'gaps': []}, e


def validate_input(raw):
    return decode_input(raw)[0]


def rejection(validation, mode=None, input_digest=None):
    _obj(validation, ('status', 'inputRef', 'gaps'), 'validation')
    _enum(validation['status'], ('SCHEMA_INVALID', 'MISSING_INPUT'), 'validation.status')
    _need(validation['inputRef'] is None and bool(validation['gaps']), 'validation', 'Invalid failure arm.')
    _gaps(validation['gaps'], 'validation.gaps')
    _typed(input_digest, 'SHA', 'inputEnvelopeSha256', True)
    schema_invalid = validation['status'] == 'SCHEMA_INVALID'
    if schema_invalid:
        _need(all(x['code'] == 'SCHEMA_INVALID' for x in validation['gaps']), 'validation.gaps', 'Structural failure uses SCHEMA_INVALID diagnostics.')
        mode = None
    else:
        _enum(mode, MODES, 'mode')
    reasons = ['SCHEMA_INVALID'] if schema_invalid else list(dict.fromkeys(x['code'] for x in validation['gaps']))
    return dict(schema=REJECTION_SCHEMA, taskId=TASK, revision=REVISION, mode=mode,
                inputEnvelopeSha256=input_digest, validation=copy.deepcopy(validation),
                admission=dict(preparationStatus='INVALID_INPUT' if schema_invalid else 'RECORDS_VALIDATED',
                               realStatus='NO_GO_CURRENT_ADMISSION', reasons=reasons),
                execution=dict(modelState='BLOCKED', realState='NOT_RUN'),
                counts=dict(modeledDispatch=0, realDispatch=0, cancelAttempts=0, realCancelAttempts=0, confirmationPolls=0),
                primaryError=None, secondaryErrors=[], result='NO_GO', executionGo=False)


def evaluate_binding(envelope, request):
    """Evaluate declared supplied bindings, not Path/OS/authority reality.

    Structural misuse yields SCHEMA_INVALID outcome; qualified facts with failed
    predicates yield detailed gaps. Input/request are never mutated or coerced.
    """
    d = _Diagnostics()
    try:
        _walk(envelope)
        _schema(envelope)
        _obj(request, ('subjectRef', 'rootRef', 'writerRef', 'expectedSourceRef', 'requiredPinSha256',
                       'pinRef', 'ancestryRef', 'writerOwnershipRef'), 'request')
        ix = _index(envelope)
        records = {}
        for key, ns, kinds in (
            ('subjectRef', 't', ('EVIDENCE_LEAF',)), ('rootRef', 't', ('ROOT',)),
            ('writerRef', 't', ('WRITER',)), ('expectedSourceRef', 's', None),
            ('pinRef', 'b', ('PIN',)), ('ancestryRef', 'b', ('ANCESTRY',)),
            ('writerOwnershipRef', 'b', ('WRITER_CREATE',))):
            _need(request[key] is not None, 'request.' + key, 'Binding request references are nonnull.')
            records[key] = _resolve(ix, request[key], ns, 'request.' + key, kinds)
        _typed(request['requiredPinSha256'], 'SHA', 'request.requiredPinSha256')
    except _Invalid as exc:
        return dict(status='REJECTED', realStatus='NO_GO_CURRENT_ADMISSION',
                    gaps=[gap('SCHEMA_INVALID', exc.field.removeprefix('$.'), '03', exc.reason)])
    pin, ancestry, writer = (records[k] for k in ('pinRef', 'ancestryRef', 'writerOwnershipRef'))
    def test(value, expected, field, code, reason):
        if value is None:
            d.add('REQUIRED_UNKNOWN', field, 'Required supplied binding value is unknown.')
        elif value != expected:
            d.add(code, field, reason)
    test(pin['subjectRef'], request['subjectRef'], 'bindings.PIN.subjectRef', 'TARGET_MISMATCH', 'Pin binding subject differs from the required subject.')
    test(pin['pinSha256'], request['requiredPinSha256'], 'bindings.PIN.pinSha256', 'PROVENANCE_UNVERIFIED', 'Supplied pin differs from the independent required pin.')
    test(ancestry['subjectRef'], request['subjectRef'], 'bindings.ANCESTRY.subjectRef', 'TARGET_MISMATCH', 'Ancestry binding subject differs from the required subject.')
    test(ancestry['rootRef'], request['rootRef'], 'bindings.ANCESTRY.rootRef', 'TARGET_MISMATCH', 'Supplied root differs from the approved root.')
    nodes = ancestry['nodes']
    if not nodes:
        d.add('BINDING_ERROR', 'bindings.ANCESTRY.nodes', 'The complete supplied ancestor chain is missing.')
    refs = [n['targetRef'] for n in nodes]
    if request['rootRef'] not in refs:
        d.add('BINDING_ERROR', 'bindings.ANCESTRY.nodes', 'Approved root is absent from the supplied chain.')
    test(ancestry['leafParentRef'], refs[-1] if refs else request['rootRef'], 'bindings.ANCESTRY.leafParentRef', 'TARGET_MISMATCH', 'Supplied leaf parent differs from the chain endpoint.')
    leaf_path = records['subjectRef']['identity']
    parent_path = ix[ancestry['leafParentRef']]['identity'] if ancestry['leafParentRef'] else None
    direct_parent = leaf_path.rsplit('\\', 1)[0]
    if len(direct_parent) == 2:
        direct_parent += '\\'
    if parent_path is not None and direct_parent != parent_path:
        d.add('BINDING_ERROR', 'bindings.ANCESTRY.leafParentRef', 'Leaf path does not have the exact supplied direct parent.')
    root_path = records['rootRef']['identity']
    if not leaf_path.startswith(root_path.rstrip('\\') + '\\'):
        d.add('BINDING_ERROR', 'bindings.ANCESTRY.rootRef', 'Leaf is not within the exact supplied infrastructure root.')
    for i, node in enumerate(nodes):
        expected_parent = nodes[i - 1]['targetRef'] if i else None
        if node['parentRef'] != expected_parent:
            d.add('BINDING_ERROR', 'bindings.ANCESTRY.nodes.parentRef', 'Supplied chain is not ordered from its volume anchor.', coordinate=str(i))
        path = ix[node['targetRef']]['identity']
        if i == 0:
            valid_path = re.fullmatch(r'[A-Za-z]:\\', path) is not None
        else:
            parent = ix[nodes[i - 1]['targetRef']]['identity']
            actual_parent = path.rsplit('\\', 1)[0]
            if len(actual_parent) == 2:
                actual_parent += '\\'
            valid_path = actual_parent == parent
        if not valid_path:
            d.add('BINDING_ERROR', 'bindings.ANCESTRY.nodes.targetRef', 'Supplied paths do not form exact direct-parent segments.', coordinate=str(i))
        if node['status'] != 'QUALIFIED':
            d.add('STALE_EVIDENCE' if node['status'] == 'STALE' else 'PROVENANCE_UNVERIFIED',
                  'bindings.ANCESTRY.nodes.status', 'Supplied ancestor status is unqualified.', coordinate=str(i))
        for key in ('sealedIdentity', 'currentIdentity', 'reparseTag', 'hardlinkCount'):
            if node[key] is None:
                d.add('REQUIRED_UNKNOWN', 'bindings.ANCESTRY.nodes.' + key, 'Required supplied node value is unknown.', coordinate=str(i))
        if node['sealedIdentity'] is not None and node['currentIdentity'] is not None and node['sealedIdentity'] != node['currentIdentity']:
            d.add('BINDING_ERROR', 'bindings.ANCESTRY.nodes.currentIdentity', 'Supplied current identity differs from the sealed identity.', coordinate=str(i))
        if node['reparseTag'] is not None and node['reparseTag'] != 0:
            d.add('BINDING_ERROR', 'bindings.ANCESTRY.nodes.reparseTag', 'A supplied ancestor has a nonzero reparse tag.', coordinate=str(i))
        if node['hardlinkCount'] is not None and node['hardlinkCount'] != 1:
            d.add('BINDING_ERROR', 'bindings.ANCESTRY.nodes.hardlinkCount', 'A supplied node has a hardlink count other than one.', coordinate=str(i))
    test(writer['subjectRef'], request['subjectRef'], 'bindings.WRITER_CREATE.subjectRef', 'TARGET_MISMATCH', 'Writer binding subject differs from the required subject.')
    test(writer['rootRef'], request['rootRef'], 'bindings.WRITER_CREATE.rootRef', 'TARGET_MISMATCH', 'Supplied root differs from the approved root.')
    test(writer['writerRef'], request['writerRef'], 'bindings.WRITER_CREATE.writerRef', 'TARGET_MISMATCH', 'Supplied writer differs from the approved writer.')
    test(writer['soleWriter'], True, 'bindings.WRITER_CREATE.soleWriter', 'BINDING_ERROR', 'Exclusive writer ownership is not affirmed.')
    test(writer['leafExists'], False, 'bindings.WRITER_CREATE.leafExists', 'WRITER_ERROR', 'CREATE_NEW cannot admit an existing leaf.')
    expected = records['expectedSourceRef']
    _source_diagnostics(expected, request['subjectRef'], ('rootRef', 'writerRef', 'pinSha256'), 'request.expectedSourceRef', d)
    for b in (pin, ancestry, writer):
        p = 'bindings.' + b['kind']
        if b['status'] != 'QUALIFIED':
            d.add('STALE_EVIDENCE' if b['status'] == 'STALE' else 'PROVENANCE_UNVERIFIED', p + '.status', 'Supplied binding is unqualified.')
        _source_diagnostics(ix[b['sourceRef']], b['subjectRef'], b['coverageKeys'], p + '.sourceRef', d, expected,
                            suppress_subject=b['subjectRef'] != request['subjectRef'])
    gaps = d.finish()
    return dict(status='REJECTED' if gaps else 'QUALIFIED', realStatus='NO_GO_CURRENT_ADMISSION', gaps=gaps)
