"""Pure single-logical-writer r2 ledger and bounded JSON-line encoder.

reserve/settle are indivisible modeled transitions, with no callbacks inside
them. Callers serialize all transitions through the one logical writer; this
module does not claim thread safety or real channel/confinement qualification.
All output, including a subsequent settled report, needs another reservation.
"""
import json

from shared import DOMAINS, OBSERVATION_SCHEMA, REASONS, REVISION, TASK

N = 1032192
R = 16384
B = 1048576
_EVIDENCE_KEYS = frozenset((
    'completeness', 'ordinaryAllocatedBytes', 'terminalAllocatedBytes',
    'ordinaryReservedBytes', 'terminalReservedBytes', 'totalChargedBytes',
    'confirmedPublishedBytes', 'totalPublishedBytes', 'rawSourceBytes',
    'omittedBytes', 'truncated', 'writerState'))
_TERMINAL_KEYS = frozenset((
    'schema', 'taskId', 'revision', 'mode', 'pins', 'admission', 'execution',
    'counts', 'timing', 'stop', 'result', 'primaryError', 'evidence',
    'executionGo'))


def _need(condition, message):
    if not condition:
        raise ValueError(message)


def _integer(value, low=0, high=18446744073709551615):
    return type(value) is int and low <= value <= high


def _keys(value, names):
    _need(type(value) is dict and len(value) == len(names) and set(value) == set(names),
          'exact semantic keys')


def _text(value, maximum=1024, nonempty=False):
    _need(type(value) is str, 'string required')
    # Reject early without encoding an arbitrarily large supplied string.
    _need(len(value) <= maximum, 'string bound')
    try:
        size = len(value.encode('utf-8'))
    except UnicodeError as exc:
        raise ValueError('invalid Unicode') from exc
    _need(size <= maximum and (not nonempty or size > 0), 'UTF8 string bound')


def _id_or_null(value):
    if value is not None:
        _text(value, 128, True)


def _tokens(value, depth=1):
    """Generate bounded-size tokens; never stage a whole supplied long string."""
    _need(depth <= 8, 'record depth')
    if value is None:
        yield b'null'
    elif type(value) is bool:
        yield b'true' if value else b'false'
    elif type(value) is int:
        _need(_integer(value, -2147483648), 'integer primitive bound')
        yield str(value).encode('ascii')
    elif type(value) is str:
        yield b'"'
        for index in range(0, len(value), 256):
            try:
                # Each temporary escaped fragment is at most 1536 characters.
                fragment = json.dumps(value[index:index + 256], ensure_ascii=False)
                yield fragment[1:-1].encode('utf-8')
            except UnicodeError as exc:
                raise ValueError('invalid Unicode') from exc
        yield b'"'
    elif type(value) is list:
        _need(len(value) <= 64, 'array bound')
        yield b'['
        for index, item in enumerate(value):
            if index:
                yield b','
            yield from _tokens(item, depth + 1)
        yield b']'
    elif type(value) is dict:
        _need(len(value) <= 64, 'object member bound')
        yield b'{'
        for index, (key, item) in enumerate(value.items()):
            _need(type(key) is str, 'string key required')
            if index:
                yield b','
            yield from _tokens(key, depth)
            yield b':'
            yield from _tokens(item, depth + 1)
        yield b'}'
    else:
        raise ValueError('unsupported record primitive')


def serialize_record(value, limit=B):
    """UTF8 JSON plus one LF; the LF, escaping and delimiters consume quota."""
    _need(_integer(limit, 1, B), 'serialization limit')
    staged = bytearray()
    for fragment in _tokens(value):
        _need(len(staged) + len(fragment) + 1 <= limit, 'serialized quota')
        staged.extend(fragment)
    staged.extend(b'\n')
    return bytes(staged)


class Ledger:
    """Counters plus <=64 live attempts, not an unbounded attempt history.

    Known partial and uncertain outcomes permanently disable this writer;
    remaining terminal capacity is not permission to retry/replace it. Quota
    rejection leaves the approved writer usable for finite terminal finalization.
    """

    def __init__(self):
        self._ordinary = 0
        self._terminal = 0
        self._confirmed = 0
        self._pending = {}
        self._next_id = 1
        self._uncertain = False
        self._incomplete = False
        self._admission = True
        self._writer = True
        self._writer_state = 'NOT_STARTED'
        self._raw_source = None
        self._omitted = None
        self._truncated = False

    @property
    def admission_open(self):
        return self._admission and self._writer

    @property
    def writer_available(self):
        return self._writer

    def mark_incomplete(self):
        self._incomplete = True
        self._admission = False

    def reserve(self, kind, n, channel_available=True, terminal_eligible=False):
        _need(type(channel_available) is bool and type(terminal_eligible) is bool,
              'boolean channel/eligibility required')
        if type(kind) is not str or kind not in ('ORDINARY', 'TERMINAL') or not _integer(n, 1, B):
            self.mark_incomplete()
            raise ValueError('reservation kind/size')
        if not channel_available:
            self.mark_incomplete()
            self._writer = False
            self._writer_state = 'FAILED'
            return None
        charge = self._ordinary + self._terminal
        permitted = self._writer and len(self._pending) < 64 and charge + n <= B
        if kind == 'ORDINARY':
            permitted = permitted and self.admission_open and self._ordinary + n <= N
        else:
            permitted = permitted and terminal_eligible and self._terminal + n <= R
        if not permitted:
            self.mark_incomplete()
            return None
        # One logical transition: no sink/user callback between check and charge.
        attempt_id = self._next_id
        self._next_id += 1
        self._pending[attempt_id] = dict(kind=kind, reservedBytes=n,
                                        confirmedBytes=0, outcome='PENDING')
        if kind == 'ORDINARY':
            self._ordinary += n
        else:
            self._terminal += n
        self._writer_state = 'OPEN'
        return attempt_id

    def settle(self, attempt_id, outcome, confirmed_bytes):
        _need(type(attempt_id) is int and attempt_id in self._pending,
              'unknown/already settled attempt')
        attempt = self._pending[attempt_id]
        n = attempt['reservedBytes']
        valid = (type(outcome) is str and _integer(confirmed_bytes, 0, n)
                 and outcome in ('COMPLETE', 'PARTIAL_KNOWN', 'UNCERTAIN')
                 and (outcome != 'COMPLETE' or confirmed_bytes == n)
                 and (outcome != 'PARTIAL_KNOWN' or confirmed_bytes < n))
        if not valid:
            # An invalid report cannot confirm bytes or recover a reservation.
            self.mark_incomplete()
            self._uncertain = True
            self._writer = False
            self._writer_state = 'PARTIAL'
            raise ValueError('invalid supplied writer outcome')
        self._confirmed += confirmed_bytes
        del self._pending[attempt_id]
        if outcome != 'COMPLETE':
            self.mark_incomplete()
            self._uncertain = self._uncertain or outcome == 'UNCERTAIN'
            self._writer = False
            self._writer_state = 'FAILED' if outcome == 'PARTIAL_KNOWN' and confirmed_bytes == 0 else 'PARTIAL'
        elif self._writer:
            if attempt['kind'] == 'TERMINAL' and not self._pending:
                self._writer_state = 'SEALED'
                self._admission = False
            else:
                self._writer_state = 'OPEN'

    def snapshot(self):
        return dict(
            completeness='EVIDENCE_INCOMPLETE' if self._incomplete else 'RETURNED_RECORDS_COMPLETE',
            ordinaryAllocatedBytes=N, terminalAllocatedBytes=R,
            ordinaryReservedBytes=self._ordinary, terminalReservedBytes=self._terminal,
            totalChargedBytes=self._ordinary + self._terminal,
            confirmedPublishedBytes=self._confirmed,
            totalPublishedBytes=None if self._pending or self._uncertain else self._confirmed,
            rawSourceBytes=self._raw_source, omittedBytes=self._omitted,
            truncated=self._truncated, writerState=self._writer_state)


def _validate_evidence(evidence):
    _keys(evidence, _EVIDENCE_KEYS)
    _need(evidence['completeness'] in ('RETURNED_RECORDS_COMPLETE', 'EVIDENCE_INCOMPLETE'),
          'evidence completeness')
    _need(evidence['ordinaryAllocatedBytes'] == N and type(evidence['ordinaryAllocatedBytes']) is int
          and evidence['terminalAllocatedBytes'] == R and type(evidence['terminalAllocatedBytes']) is int,
          'fixed allocations')
    o, t, q, c, p = (evidence[key] for key in ('ordinaryReservedBytes',
        'terminalReservedBytes', 'totalChargedBytes', 'confirmedPublishedBytes', 'totalPublishedBytes'))
    _need(_integer(o, 0, N) and _integer(t, 0, R) and _integer(q, 0, B)
          and _integer(c, 0, q) and q == o + t and (p is None or _integer(p, c, c)),
          'evidence counters')
    for key in ('rawSourceBytes', 'omittedBytes'):
        _need(evidence[key] is None or _integer(evidence[key]), 'source counter')
    _need(type(evidence['truncated']) is bool, 'truncated boolean')
    _need(evidence['writerState'] in ('NOT_STARTED', 'OPEN', 'SEALED', 'FAILED', 'PARTIAL'),
          'writer state')


def _validate_terminal(value):
    """Finite summary shape; referent/provenance validation belongs to core/A."""
    _need(type(value) is dict and len(value) in (len(_TERMINAL_KEYS), len(_TERMINAL_KEYS) + 1)
          and set(value) in (_TERMINAL_KEYS, _TERMINAL_KEYS | {'gaps'}),
          'exact finite terminal keys')
    _need(value['schema'] == OBSERVATION_SCHEMA and value['taskId'] == TASK
          and value['revision'] == REVISION and value['executionGo'] is False,
          'fixed terminal identity')
    _need(value['mode'] in ('SYNTHETIC_FIXTURE', 'REAL_REQUEST'), 'terminal mode')
    _keys(value['pins'], ('preparationActivationSha256', 'baseSpecSha256',
        'amendmentSha256', 'reviewSha256', 'executionGrantSha256',
        'inputEnvelopeSha256', 'implementationSha256'))
    for pin in value['pins'].values():
        _need(pin is None or (type(pin) is str and len(pin) == 64
              and all(ch in '0123456789abcdef' for ch in pin)), 'SHA pin')
    _keys(value['admission'], ('preparationStatus', 'realStatus', 'reasons'))
    _need(value['admission']['preparationStatus'] in ('INVALID_INPUT', 'MODEL_ADMITTED', 'RECORDS_VALIDATED')
          and value['admission']['realStatus'] in ('NO_GO_CURRENT_ADMISSION', 'NOT_EVALUATED'),
          'admission enums')
    reasons = value['admission']['reasons']
    _need(type(reasons) is list and len(reasons) <= 64 and all(reason in REASONS for reason in reasons),
          'finite reasons')
    _keys(value['execution'], ('modelState', 'realState'))
    _need(value['execution']['modelState'] in ('BLOCKED', 'ACTIVE', 'QUIESCED', 'STOP_REQUESTED', 'SEALED')
          and value['execution']['realState'] == 'NOT_RUN', 'execution states')
    _keys(value['counts'], ('modeledDispatch', 'realDispatch', 'cancelAttempts',
                            'realCancelAttempts', 'confirmationPolls'))
    for key, high in (('modeledDispatch', 64), ('cancelAttempts', 1),
                      ('realDispatch', 0), ('realCancelAttempts', 0), ('confirmationPolls', 0)):
        _need(_integer(value['counts'][key], 0, high), 'count bound')
    _keys(value['timing'], ('originRef', 'requestCutoffMs', 'cancelTargetMs',
        'lastElapsedMs', 'cancelElapsedMs', 'overshootMs', 'coverage'))
    _id_or_null(value['timing']['originRef'])
    _need(_integer(value['timing']['requestCutoffMs'], 25000, 25000)
          and _integer(value['timing']['cancelTargetMs'], 30000, 30000), 'fixed timing')
    for key in ('lastElapsedMs', 'cancelElapsedMs', 'overshootMs'):
        _need(value['timing'][key] is None or _integer(value['timing'][key], 0, 9007199254740991),
              'timing primitive')
    _need(value['timing']['coverage'] in ('MODELED', 'OBSERVED', 'UNKNOWN'), 'timing coverage')
    _keys(value['stop'], ('requestStatus', 'ownedStatus', 'providerStatus', 'scope', 'ackSourceRef'))
    _need(value['stop']['requestStatus'] in ('NOT_ATTEMPTED', 'ATTEMPTED', 'SENT', 'ERROR')
          and value['stop']['ownedStatus'] in ('NOT_ISSUED', 'COMPLETION_OBSERVED', 'ACK_OBSERVED', 'UNKNOWN')
          and value['stop']['providerStatus'] == 'UNKNOWN'
          and value['stop']['scope'] == 'OWNED_INTERACTION_ONLY', 'stop enums')
    _id_or_null(value['stop']['ackSourceRef'])
    _need(value['result'] in ('NO_GO', 'INFORMATION_ONLY', 'FAIL_EXPECTATION',
                            'NOT_ESTABLISHED', 'STOP_UNCONFIRMED'), 'result enum')
    error = value['primaryError']
    if error is not None:
        _keys(error, ('domain', 'operationId', 'codeKind', 'codeOrNull', 'categoryOrNull',
                      'messagePrefix', 'messageComplete', 'sourceRef'))
        _need(error['domain'] in DOMAINS and type(error['messageComplete']) is bool, 'error fields')
        _id_or_null(error['operationId'])
        _id_or_null(error['sourceRef'])
        _id_or_null(error['categoryOrNull'])
        _text(error['messagePrefix'])
        code, kind = error['codeOrNull'], error['codeKind']
        _need(kind in ('WIN32', 'HRESULT', 'ERROR_RECORD', 'CONTRACT'), 'code kind')
        if code is None:
            _need(kind != 'CONTRACT' and error['messageComplete'] is False, 'unknown original error')
        elif kind == 'WIN32':
            _need(_integer(code, 0, 4294967295), 'WIN32 encoding')
        elif kind == 'HRESULT':
            _need(_integer(code, -2147483648, 2147483647), 'HRESULT encoding')
        elif kind == 'ERROR_RECORD':
            _text(code, 128, True)
        else:
            _need(code in REASONS, 'contract reason')
    _validate_evidence(value['evidence'])
    gaps = value.get('gaps', [])
    _need(type(gaps) is list and len(gaps) <= 64, 'gap bound')
    for item in gaps:
        _keys(item, ('code', 'field', 'owner', 'reason'))
        _need(item['code'] in REASONS and item['owner'] in ('PM', 'ENVIRONMENT', 'IMAGE_LICENSE', '03', '08'),
              'gap enum')
        _text(item['field'], 128, True)
        _text(item['reason'])


def _terminal_variant(value):
    _validate_terminal(value)
    try:
        return value, serialize_record(value, R)
    except ValueError:
        error = value['primaryError']
        if error is None or not error['messagePrefix']:
            raise
        # Omit only the optional prefix. Never alter original code/category/source.
        reduced = dict(value)
        reduced['primaryError'] = dict(error, messagePrefix='', messageComplete=False)
        reduced['evidence'] = dict(value['evidence'], completeness='EVIDENCE_INCOMPLETE')
        reduced['admission'] = dict(value['admission'])
        reduced['admission']['reasons'] = list(value['admission']['reasons'])
        if 'EVIDENCE_INCOMPLETE' not in reduced['admission']['reasons']:
            reduced['admission']['reasons'].append('EVIDENCE_INCOMPLETE')
        if value['result'] not in ('NO_GO', 'STOP_UNCONFIRMED'):
            reduced['result'] = 'NOT_ESTABLISHED'
        omission = dict(code='EVIDENCE_INCOMPLETE', field='primaryError.messagePrefix',
                        owner='03', reason='Optional error message prefix omitted for terminal quota.')
        if 'gaps' in value:
            reduced['gaps'] = list(value['gaps'])
            if omission not in reduced['gaps']:
                reduced['gaps'].append(omission)
        _validate_terminal(reduced)
        return reduced, serialize_record(reduced, R)


def preflight_terminal(value):
    """Return one finite admitted variant, or reject before modeled dispatch.

    This measures the supplied variant only. Core must preflight its worst-case
    admitted variants before entry; actual finalization checks size again.
    """
    return _terminal_variant(value)[1]


def _adopt_source(ledger, value):
    # Upstream loss is independent of successful delivery of a fitting excerpt.
    if type(value) is dict and type(value.get('evidence')) is dict:
        evidence = value['evidence']
        _validate_evidence(evidence)
        if evidence['completeness'] == 'EVIDENCE_INCOMPLETE' or evidence['truncated']:
            ledger.mark_incomplete()
        ledger._truncated = ledger._truncated or evidence['truncated']
        # Never infer unknown source totals from retained bytes or charged bytes.
        ledger._raw_source = evidence['rawSourceBytes']
        ledger._omitted = evidence['omittedBytes']


def _pending_terminal(ledger, value):
    """Fixed-point byte count of the pending (not self-confirmed) summary."""
    projected = dict(value)
    n = 0
    for _ in range(12):
        evidence = ledger.snapshot()
        evidence['terminalReservedBytes'] += n
        evidence['totalChargedBytes'] += n
        evidence['totalPublishedBytes'] = None
        evidence['writerState'] = 'OPEN'
        projected['evidence'] = evidence
        encoded = serialize_record(projected, R)
        measured = len(encoded)
        if measured == n:
            return projected, encoded
        n = measured
    raise ValueError('pending terminal size did not settle')


def serialize_to_sink(ledger, value, sink, kind='ORDINARY'):
    """Use a supplied callable(bytes)->(outcome, confirmed_bytes), exactly once.

    No file/stdout sink, fallback, retry or operational import. A sink exception
    or malformed report has unknown publication, so keeps charge and P=null.
    Terminal evidence is regenerated with the projected pending reservation.
    """
    try:
        _need(kind in ('ORDINARY', 'TERMINAL') and callable(sink), 'sink/kind')
        if kind == 'TERMINAL':
            variant, _ = _terminal_variant(value)
            _adopt_source(ledger, variant)
            _, encoded = _pending_terminal(ledger, variant)
        else:
            encoded = serialize_record(value)
            if type(value) is dict and type(value.get('evidence')) is dict:
                _validate_evidence(value['evidence'])
    except (ValueError, TypeError):
        ledger.mark_incomplete()
        return False
    attempt_id = ledger.reserve(kind, len(encoded), terminal_eligible=kind == 'TERMINAL')
    if attempt_id is None:
        return False
    if kind == 'ORDINARY':
        _adopt_source(ledger, value)
    try:
        supplied = sink(encoded)
        _need(type(supplied) is tuple and len(supplied) == 2, 'sink outcome pair')
        outcome, confirmed = supplied
        ledger.settle(attempt_id, outcome, confirmed)
    except Exception:
        # Invalid settle keeps the attempt pending; settle its known lower bound
        # as uncertain, without another sink call or a second charge.
        if attempt_id in ledger._pending:
            ledger.settle(attempt_id, 'UNCERTAIN', 0)
        return False
    return outcome == 'COMPLETE'
