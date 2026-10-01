"""PURE_SUBSET_CHECKPOINT / UNAPPLIED; no runtime qualification claimed.

Reusable scope: closed primitive validation, canonical/digest helpers and the
raw PartialFrame buffer. The preserved r2+r3 message/receipt schemas below are
unfinished topology-bound drafts, NOT an adopted desktop protocol.

No clock, callback, I/O, socket, process or product imports. Callers must supply
retained identities and already-sampled monotonic nanoseconds. Wire validity
does not grant dispatch authority: the independent policy owns lifecycle gates.
"""
import base64
import hashlib
import json
import math
import re

NS = 1_000_000_000
U63_MAX = (1 << 63) - 1
ERRORS = ('BAD_FRAME', 'AUTH', 'REPLAY', 'ROLE', 'STATE', 'LIMIT', 'EXPIRED',
          'OWNER_LOST', 'IO_UNCERTAIN', 'DB_UNCERTAIN', 'CHILD_UNCERTAIN', 'REVOKED')
PHASES = ('HOST_PREPARE', 'CONTAINER_STARTED', 'ENROLLED', 'SETUP',
          'PRODUCTIVE', 'TEARDOWN', 'EVIDENCE', 'CLOSED', 'QUARANTINED')


class WireError(ValueError):
    def __init__(self, code='BAD_FRAME'):
        self.code = code
        super().__init__(code)


def require(ok, code='BAD_FRAME'):
    if not ok:
        raise WireError(code)


def enum(*values):
    return ('enum', values)


def integer(low=0, high=U63_MAX):
    return ('int', low, high)


def literal(value):
    return ('literal', value)


def nullable(schema):
    return ('nullable', schema)


def b64(limit):
    return ('base64', limit)


SCHEMAS = {
    'empty': {},
    'container': dict(id='hash', image='digest', nonce='nonce'),
    'identity': dict(name='name', nonce='nonce', server='text', role='text'),
    'owned': dict(name='name', oid='pos', owner='text', nonce='nonce', server='text'),
    'ref': dict(lane=enum('work', 'control', 'event'), seq='pos', digest='hash'),
    'peer': dict(pid='pos', start_ticks='u63', pid_namespace='text', container_id='hash'),
    'binding': dict(run='id', controller='id', approval='hash', config='hash',
                    source='hash', qualification='hash'),
    'child': dict(id='id', parent='id', role=enum('pytest', 'migration'),
                  nonce='secret', peer='peer'),
    'challenge': dict(v=literal(2), kind=literal('CHALLENGE'), run='id',
                      controller='id', challenge='secret', approval='hash',
                      config='hash', digest='hash'),
    'hello': dict(v=literal(2), kind=literal('HELLO'), run='id', controller='id',
                  challenge='secret', role=literal('runtime'), runtime_nonce='secret',
                  container='container', source='hash', approval='hash', config='hash', digest='hash'),
    'welcome': dict(v=literal(2), kind=literal('WELCOME'), challenge='secret',
                    binding='binding', client='id', channel='secret',
                    role=literal('runtime'), deadline_ns='u63', digest='hash'),
    'pytest_bind': dict(v=literal(2), kind=literal('PYTEST_BIND'), binding='binding',
                       parent='id', child='id', nonce='secret', container='container', source='hash'),
    'pytest_ready': dict(v=literal(2), kind=literal('PYTEST_READY'), child='id',
                        nonce='secret', source='hash'),
    'migration_binding': dict(registration='id', run='id', controller='id',
                             container='container', image='digest', source='hash',
                             runtime='id', requester='id', database='owned', nonce='nonce',
                             migration_code='hash', intent='hash', deadline_ns='u63'),
    'migration_gateway_input': dict(v=literal(1), binding='migration_binding', token='secret'),
    'migration_gateway_finish': dict(v=literal(1), registration='id', status=literal('EXIT'), result_hash='hash'),
    'migration_gateway_terminal': dict(v=literal(1), registration='id', result_hash='hash', status=literal('FORWARDED')),
    'migration_child_bind': dict(v=literal(1), binding='migration_binding', child_nonce='secret'),
    'migration_child_ready': dict(v=literal(1), registration='id', child_nonce='secret', profile='hash', status=literal('READY')),
    'migration_child_input': dict(v=literal(1), registration='id', child_nonce='secret',
                                 db=dict(host='text', port=integer(1, 65535), name='name',
                                         user='text', password_base64=b64(4096)),
                                 statement_timeout_ms=integer(1, 15000), lock_timeout_ms=integer(1, 5000)),
    'migration_input_accepted': dict(v=literal(1), registration='id', status=literal('INPUT_ACCEPTED')),
    'migration_child_result': dict(v=literal(1), registration='id', code='hash',
                                  status=enum('SUCCESS', 'FAILED'), connections_closed='bool',
                                  engine_disposed='bool', error=nullable(enum(*ERRORS))),
    'migration_proof': dict(registration='id', binding_hash='hash', result_hash='hash',
                           child='peer', child_exit=literal(0), gateway='peer',
                           gateway_exited=literal(True), cli_reaped=literal(True),
                           cli_exit=literal(0), exec_id=literal(None), profile='hash',
                           sessions=literal(0), prepared=literal(0), owned='owned'),
    'retire_prepare': dict(container='container', linux_bundle='hash', db_terminal='hash',
                          children_terminal='hash', helpers_terminal='hash'),
    'retire_offer': dict(retirement='nonce', container='container', relay='peer', linux_bundle='hash',
                        db_terminal='hash', children_terminal='hash', helpers_terminal='hash',
                        barrier='hash', retire_deadline_ns='u63', windows_endpoint='id', mode=literal('NATURAL_ONLY')),
    'retire_accept': dict(retirement='nonce', offer='ref', offer_hash='hash'),
    'retire_plan': dict(retirement='nonce', binding='binding', container='container', relay='peer',
                       offer_hash='hash', linux_bundle='hash', retire_deadline_ns='u63',
                       evidence_deadline_ns='u63', windows_endpoint='id', mode=literal('NATURAL_ONLY')),
    'retire_commit_ack': dict(retirement='nonce', commit='ref', plan_hash='hash'),
    'terminal_record': dict(retirement='nonce', plan_hash='hash', container='container',
                           exit_code=literal(0), oom_killed=literal(False), restarts=literal(0), linux_bundle='hash'),
    'remove_intent': dict(retirement='nonce', plan_hash='hash', container='container', terminal_record='hash'),
    'complete_record': dict(retirement='nonce', plan_hash='hash', removed_container_id='hash',
                           remove_acknowledged=literal(True), absence_confirmed=literal(True),
                           terminal_actions=literal('VERIFIED'), linux_bundle='hash'),
    'completion': dict(controller='id', run='id', ticket='pos', endpoint='id',
                       action=enum('PUBLISH', 'CONSUME'), name='name', sha256='hash',
                       deadline='finite', file_identity='text',
                       status=enum('PUBLISHED_PROCESS_SCOPE', 'VALIDATED_PROCESS_SCOPE')),
    'receipt': dict(origin_request=b64(32768), envelope=b64(32768), record_sha256='hash',
                    producer='completion', consumer='completion', catalogued='bool'),
    'binding18': dict(run='id', controller='id', approval_sha256='hash', adapter_sha256='hash',
                      bridge_identity='text', ipc_identity='text', qualification_sha256='hash',
                      capability=literal('PROCESS_INTERRUPTION')),
    'origin18': dict(binding='binding18', client='id', sequence='pos', method=enum('publish', 'authorize'),
                     target='text', payload_sha256='hash', deadline='finite'),
    'record18': dict(version=literal(18), capability=literal('PROCESS_INTERRUPTION'), run='id',
                     operation='id', sequence=integer(1, 1000000), kind=enum('PUBLICATION', 'DISPATCH_INTENT'),
                     approval_sha256='hash', payload_length=integer(0, 16000), payload_sha256='hash', payload_base64=b64(16000)),
}

OPS = {
    'docker_create': (dict(plan='hash'), 'container'),
    'docker_start': (dict(container='container'), dict(started=literal(True))),
    'docker_remove': (dict(container='container', retirement='nonce', plan_hash='hash'), dict(absent=literal(True))),
    'db_attest': (dict(identity='identity'), dict(attested=literal(True), lease_held=literal(True))),
    'db_exists': (dict(name='name'), dict(exists='bool')),
    'db_create': (dict(identity='identity'), dict(oid='pos')),
    'db_comment': (dict(identity='identity', oid='pos'), 'owned'),
    'db_verify': (dict(owned='owned'), dict(matches=literal(True))),
    'db_migrate': (dict(owned='owned'), 'migration_proof'),
    'db_fence': (dict(owned='owned'), dict(fenced=literal(True), sessions=literal(0), prepared=literal(0))),
    'db_drop': (dict(owned='owned'), dict(dropped=literal(True))),
    'db_release': ('empty', dict(released=literal(True))),
}
# kind: (lane, allowed originating registry roles, exact request, exact OK)
MESSAGES = {
    'BIND': ('control', ('W', 'R', 'P'), dict(config='hash', qualification='hash'), 'empty'),
    'PREPARE': ('work', ('W', 'R'), dict(endpoint=enum('windows', 'linux'), anchor='hash', controls='hash'), dict(proof='hash')),
    'OPEN_CHILD': ('control', ('R',), dict(role=literal('pytest'), source='hash'), dict(child='id', nonce='secret')),
    'CHILD_BOUND': ('control', ('R',), dict(child='id', peer='peer', nonce_hash='hash'), 'empty'),
    'PUBLISH': ('work', ('W', 'R', 'P'), dict(name='name', payload_base64=b64(16000)), dict(receipt='receipt')),
    'CONSUME': ('work', ('W', 'R', 'P'), dict(name='name'), dict(payload_base64=b64(16000), receipt='receipt')),
    'NAMES': ('work', ('W', 'R', 'P'), dict(prefix='name_empty', suffix='name_empty'), dict(names=('array', 'name', 128))),
    'EXECUTE': ('work', ('W', 'P'), None, None),
    'PHASE': ('control', ('R', 'P'), dict(phase=enum('setup', 'productive', 'teardown')), dict(deadline_ns='u63')),
    'TICK': ('control', ('W', 'R', 'P'), 'empty', dict(now_ns='u63', deadline_ns='u63', state=enum(*PHASES), revoke_requested='bool', effectively_revoked='bool')),
    'REVOKE': ('control', ('W', 'R', 'P'), dict(reason=enum(*ERRORS)), dict(revoke_requested=literal(True), effectively_revoked='bool')),
    'REGISTER_MIGRATION': ('control', ('H',), dict(binding='migration_binding', token_hash='hash'), dict(registration='id', state=literal('REGISTERED'))),
    'MIGRATION_EVENT': ('event', ('R',), 'migration_event', 'empty'),
    'CHILD_EXIT': ('event', ('R',), dict(child='id', peer='peer', exit_code=integer(-255, 255), reaped=literal(True)), 'empty'),
    'RETIRE_PREPARE': ('control', ('R',), 'retire_prepare', 'retire_offer'),
    'RETIRE_ACCEPT': ('control', ('R',), 'retire_accept', 'retire_plan'),
    'RETIRE_COMMIT_ACK': ('event', ('R',), 'retire_commit_ack', None),
}
EVENTS = {
    'STARTED': dict(event=literal('STARTED'), registration='id', gateway='peer', child='peer', profile='hash'),
    'RESULT_OBSERVED': dict(event=literal('RESULT_OBSERVED'), registration='id', result='migration_child_result'),
    'CHILD_REAPED': dict(event=literal('CHILD_REAPED'), registration='id', child='peer', exit_code=integer(-255, 255), profile='hash'),
    'GATEWAY_EXITED': dict(event=literal('GATEWAY_EXITED'), registration='id', gateway='peer', result_hash='hash'),
    'FAILED': dict(event=literal('FAILED'), registration='id', code=enum(*ERRORS)),
}


def _base64(value, cap):
    require(type(cap) is int and 0 <= cap <= 32768)
    require(type(value) is str and len(value) <= 4 * ((cap + 2) // 3), 'LIMIT')
    try:
        raw = base64.b64decode(value, validate=True)
    except (ValueError, TypeError):
        raise WireError() from None
    require(len(raw) <= cap, 'LIMIT')
    require(base64.b64encode(raw).decode('ascii') == value)
    return raw


def _check(spec, value):
    if type(spec) is dict:
        require(type(value) is dict and set(value) == set(spec))
        for key, rule in spec.items():
            _check(rule, value[key])
        return
    if type(spec) is tuple:
        require(len(spec) > 0 and type(spec[0]) is str)
        tag = spec[0]
        lengths = {'literal': 2, 'enum': 2, 'int': 3, 'nullable': 2, 'base64': 2, 'array': 3}
        require(tag in lengths and len(spec) == lengths[tag])
        if tag == 'literal':
            require(type(value) is type(spec[1]) and value == spec[1])
        elif tag == 'enum':
            require(type(spec[1]) is tuple and all(type(x) is str for x in spec[1]))
            require(type(value) is str and value in spec[1])
        elif tag == 'int':
            require(type(spec[1]) is int and type(spec[2]) is int and spec[1] <= spec[2])
            require(type(value) is int and spec[1] <= value <= spec[2])
        elif tag == 'nullable':
            if value is not None:
                _check(spec[1], value)
        elif tag == 'base64':
            _base64(value, spec[1])
        elif tag == 'array':
            require(type(spec[2]) is int and 0 <= spec[2] <= 2048)
            require(type(value) is list and len(value) <= spec[2], 'LIMIT')
            seen = set()
            for item in value:
                _check(spec[1], item)
                raw = canonical(item)
                require(raw not in seen)
                seen.add(raw)
        else:
            raise WireError()
        return
    require(type(spec) is str)
    if spec in SCHEMAS:
        _check(SCHEMAS[spec], value)
        if spec == 'migration_binding':
            require(value['nonce'] == value['database']['nonce'] and value['image'] == value['container']['image'], 'AUTH')
        elif spec == 'migration_child_result' and value['status'] == 'SUCCESS':
            require(value['error'] is None and value['connections_closed'] is True and value['engine_disposed'] is True)
        elif spec == 'receipt':
            _receipt(value)
        return
    patterns = {'hash': r'[0-9a-f]{64}', 'digest': r'sha256:[0-9a-f]{64}',
                'nonce': r'[0-9a-f]{32}', 'id': r'[A-Za-z0-9_-]{1,96}',
                'name': r'[A-Za-z0-9_.-]{1,96}'}
    if spec in patterns:
        require(type(value) is str and re.fullmatch(patterns[spec], value) is not None)
        if spec == 'name':
            require(value not in ('.', '..'))
    elif spec == 'name_empty':
        if value != '' or type(value) is not str:
            _check('name', value)
    elif spec == 'text':
        require(type(value) is str and 1 <= len(value) <= 512 and value.isascii() and '\x00' not in value)
    elif spec == 'secret':
        require(len(_base64(value, 32)) == 32)
    elif spec in ('u63', 'pos', 'count'):
        _check(integer(1 if spec == 'pos' else 0, 1000000 if spec == 'count' else U63_MAX), value)
    elif spec == 'bool':
        require(type(value) is bool)
    elif spec == 'finite':
        require(type(value) in (int, float) and value >= 0)
        try:
            require(math.isfinite(value))
        except OverflowError:
            raise WireError() from None
    elif spec == 'migration_event':
        require(type(value) is dict and type(value.get('event')) is str and value['event'] in EVENTS)
        _check(EVENTS[value['event']], value)
        if value['event'] == 'RESULT_OBSERVED':
            require(value['registration'] == value['result']['registration'], 'AUTH')
    else:
        raise WireError()


def _tree(value):
    count = 0
    # Length exemptions apply only to named bytes fields; closed schema validation
    # still assigns their exact decoded cap, including nested frozen18 records.
    long_keys = {'payload_base64', 'password_base64', 'origin_request', 'envelope', 'raw'}
    def visit(item, depth, key=''):
        nonlocal count
        count += 1
        require(count <= 2048 and depth <= 12, 'LIMIT')
        if type(item) is dict:
            for k, v in item.items():
                require(type(k) is str)
                visit(k, depth + 1)
                visit(v, depth + 1, k)
        elif type(item) is list:
            for v in item:
                visit(v, depth + 1)
        elif type(item) is str:
            require(item.isascii())
            require(len(item) <= (43692 if key in long_keys else 4096), 'LIMIT')
        elif type(item) in (int, bool) or item is None:
            pass
        elif type(item) is float:
            require(math.isfinite(item))
        else:
            raise WireError()
    visit(value, 0)


def canonical(value):
    _tree(value)
    try:
        return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=True, allow_nan=False).encode('ascii')
    except (TypeError, ValueError, OverflowError, RecursionError):
        raise WireError() from None


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def seal(value):
    require(type(value) is dict and 'digest' not in value)
    result = dict(value)
    result['digest'] = digest(value)
    return result


def _parse(raw, limit):
    require(type(raw) is bytes and 0 < len(raw) <= limit, 'LIMIT')
    def pairs(items):
        result = {}
        for key, value in items:
            require(key not in result)
            result[key] = value
        return result
    def constant(_):
        raise WireError()
    try:
        value = json.loads(raw, object_pairs_hook=pairs, parse_constant=constant)
        require(canonical(value) == raw)
        return value
    except (UnicodeError, ValueError, TypeError, RecursionError) as error:
        if isinstance(error, WireError):
            raise
        raise WireError() from None


def _receipt(value):
    origin_raw = _base64(value['origin_request'], 32768)
    envelope_raw = _base64(value['envelope'], 32768)
    origin, record = _parse(origin_raw, 32768), _parse(envelope_raw, 32768)
    _check('origin18', origin)
    _check('record18', record)
    payload = _base64(record['payload_base64'], 16000)
    h = hashlib.sha256(envelope_raw).hexdigest()
    binding = origin['binding']
    require(record['operation'] == 's-' + hashlib.sha256(origin_raw).hexdigest())
    require(record['run'] == binding['run'] and record['approval_sha256'] == binding['approval_sha256'], 'AUTH')
    require(record['payload_length'] == len(payload) and record['payload_sha256'] == hashlib.sha256(payload).hexdigest())
    require(record['payload_sha256'] == origin['payload_sha256'] and value['record_sha256'] == h)
    intent = record['kind'] == 'DISPATCH_INTENT'
    require(value['catalogued'] is (not intent) and origin['method'] == ('authorize' if intent else 'publish'))
    producer, consumer = value['producer'], value['consumer']
    for item, action, status in ((producer, 'PUBLISH', 'PUBLISHED_PROCESS_SCOPE'),
                                (consumer, 'CONSUME', 'VALIDATED_PROCESS_SCOPE')):
        require(item['controller'] == binding['controller'] and item['run'] == binding['run'], 'AUTH')
        require(item['name'] == 'r-' + h and item['sha256'] == h and item['action'] == action and item['status'] == status)
        require(item['deadline'] <= origin['deadline'])
    require(producer['ticket'] < consumer['ticket'] and producer['deadline'] == consumer['deadline'])


def _request_schema(value):
    kind = value['kind']
    require(kind in MESSAGES)
    body = value['body']
    if kind == 'EXECUTE':
        require(type(body) is dict and set(body) == {'op', 'args'})
        require(type(body['op']) is str and body['op'] in OPS, 'ROLE')
        _check(OPS[body['op']][0], body['args'])
    else:
        _check(MESSAGES[kind][2], body)
    require(value['lane'] == MESSAGES[kind][0], 'ROLE')


def _established(value, request):
    # Validate envelope first, body by the discriminant (never accept arbitrary dict).
    require(type(value) is dict and set(value) == {'v', 'binding', 'channel', 'sender',
            'recipient', 'direction', 'lane', 'seq', 'kind', 'reply_to', 'body', 'digest'})
    _check(dict(v=literal(2), binding='binding', channel='secret', sender='id', recipient='id',
                direction=enum('to_host', 'from_host'), lane=enum('work', 'control', 'event'),
                seq='pos', kind=enum(*MESSAGES, 'RESPONSE'), reply_to=nullable('ref'), digest='hash'),
           {key: item for key, item in value.items() if key != 'body'})
    if value['kind'] != 'RESPONSE':
        _request_schema(value)
        require((value['reply_to'] is not None) == (value['lane'] == 'event'))
        return
    require(type(request) is dict and request.get('kind') in MESSAGES, 'REPLAY')
    require(request['kind'] != 'RETIRE_COMMIT_ACK', 'ROLE')
    _request_schema(request)
    require(value['reply_to'] == reference(request) and value['lane'] == request['lane'], 'REPLAY')
    require(value['sender'] == request['recipient'] and value['recipient'] == request['sender']
            and value['direction'] != request['direction'] and value['binding'] == request['binding']
            and value['channel'] == request['channel'], 'AUTH')
    body = value['body']
    require(type(body) is dict and type(body.get('status')) is str)
    if body['status'] == 'OK':
        require(set(body) == {'status', 'value'})
        spec = OPS[request['body']['op']][1] if request['kind'] == 'EXECUTE' else MESSAGES[request['kind']][3]
        _check(spec, body['value'])
        if request['kind'] in ('PUBLISH', 'CONSUME'):
            receipt = body['value']['receipt']
            origin = _parse(_base64(receipt['origin_request'], 32768), 32768)
            record = _parse(_base64(receipt['envelope'], 32768), 32768)
            require(origin['target'] == request['body']['name'], 'AUTH')
            require(origin['binding']['run'] == request['binding']['run'] and
                    origin['binding']['controller'] == request['binding']['controller'] and
                    origin['binding']['approval_sha256'] == request['binding']['approval'] and
                    origin['binding']['qualification_sha256'] == request['binding']['qualification'], 'AUTH')
            payload = request['body']['payload_base64'] if request['kind'] == 'PUBLISH' else body['value']['payload_base64']
            require(payload == record['payload_base64'] and receipt['catalogued'] is True)
    else:
        _check(dict(status=enum('REJECTED', 'UNCERTAIN'), code=enum(*ERRORS)), body)


def validate_record(schema, value, *, request=None):
    require(type(schema) is str)
    _tree(value)
    if schema == 'established':
        _established(value, request)
    else:
        require(schema in SCHEMAS or schema == 'migration_event')
        _check(schema, value)
    if schema in ('established', 'challenge', 'hello', 'welcome'):
        require(value['digest'] == digest({k: v for k, v in value.items() if k != 'digest'}))


def reference(frame):
    return {key: frame[key] for key in ('lane', 'seq', 'digest')}


def frame_limit(schema):
    if schema in ('challenge', 'hello', 'welcome', 'pytest_bind', 'pytest_ready'):
        return 4096
    if schema.startswith('migration_'):
        return 8192
    return 131072


def _lane_limit(value, request):
    if value['lane'] == 'work':
        return 131072
    registration = value['kind'] == 'REGISTER_MIGRATION'
    return 8192 if registration else 4096


def encode_frame(value, *, schema='established', request=None):
    validate_record(schema, value, request=request)
    raw = canonical(value)
    cap = _lane_limit(value, request) if schema == 'established' else frame_limit(schema)
    require(0 < len(raw) <= cap, 'LIMIT')
    return len(raw).to_bytes(4, 'big') + raw


def decode_frame(payload, *, schema='established', request=None):
    value = _parse(payload, frame_limit(schema))
    validate_record(schema, value, request=request)
    if schema == 'established':
        require(len(payload) <= _lane_limit(value, request), 'LIMIT')
    return value


def validate_value(spec, value):
    """Validate explicit closed primitive/record specs without framing or I/O.

    This is shape validation, never authority. Schema descriptors are authored
    locally, not decoded from a peer. No callable descriptors are supported.
    """
    _tree(value)
    _check(spec, value)


class PartialFrame:
    """One raw length-prefixed frame; all time is caller-supplied nanoseconds.

    feed returns (payload_or_None, bytes_consumed). It consumes at most one
    frame; coalesced following bytes remain with the caller, never copied into
    an unbounded internal queue. Completion is terminal: create a separate
    reader for a subsequent frame using that frame's actual first-byte time.
    Scheduling, aggregate accounting and transport ownership are NOT modeled.
    First-byte time must be the observation time, not delayed parser admission.
    A failed reader is poisoned; progress, empty input and errors cannot reset
    its fixed min(first_byte+2s, deadline_ns) bound. No JSON/schema is inferred.
    """
    def __init__(self, *, deadline_ns, max_payload=131072):
        _check('u63', deadline_ns)
        _check(integer(1, 131072), max_payload)
        self.deadline_ns = deadline_ns
        self.max_payload = max_payload
        self.first_byte_ns = None
        self.expires_ns = deadline_ns
        self.last_now_ns = None
        self.failed = False
        self.complete = False
        self._header = bytearray()
        self._body = bytearray()
        self._length = None

    @property
    def buffered_bytes(self):
        return len(self._header) + len(self._body)

    def _fail(self, code):
        self.failed = True
        self._header.clear()
        self._body.clear()
        raise WireError(code)

    def tick(self, now_ns):
        if self.failed or self.complete:
            raise WireError('STATE')
        try:
            _check('u63', now_ns)
        except WireError:
            self._fail('BAD_FRAME')
        if self.last_now_ns is not None and now_ns < self.last_now_ns:
            self._fail('BAD_FRAME')
        self.last_now_ns = now_ns
        if now_ns >= self.expires_ns:
            self._fail('EXPIRED')

    def feed(self, data, now_ns):
        self.tick(now_ns)
        if type(data) is not bytes:
            self._fail('BAD_FRAME')
        if not data:
            return None, 0
        if self.first_byte_ns is None:
            self.first_byte_ns = now_ns
            self.expires_ns = min(self.deadline_ns, now_ns + 2 * NS)
        used = 0
        if len(self._header) < 4:
            used = min(4 - len(self._header), len(data))
            self._header.extend(data[:used])
            if len(self._header) < 4:
                return None, used
            self._length = int.from_bytes(self._header, 'big')
            # Reject the declared length before retaining any payload bytes.
            if not 1 <= self._length <= self.max_payload:
                self._fail('LIMIT')
        take = min(self._length - len(self._body), len(data) - used)
        self._body.extend(data[used:used + take])
        used += take
        if len(self._body) != self._length:
            return None, used
        payload = bytes(self._body)
        self._header.clear()
        self._body.clear()
        self.complete = True
        return payload, used

    def eof(self, now_ns):
        """EOF before a completed frame is never a complete/empty message."""
        self.tick(now_ns)
        self._fail('BAD_FRAME')
