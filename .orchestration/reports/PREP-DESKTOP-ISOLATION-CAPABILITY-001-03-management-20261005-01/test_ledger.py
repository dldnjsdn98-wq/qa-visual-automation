"""Same-code E01--E04/r2 pure checks; no execution at import time.

Parent invokes run_tests(check). The public reserve/settle pair seeds specified
pre-existing confirmations; these are ledger-unit premises, never native bytes.
"""
import copy
import json

from ledger import B, N, R, Ledger, preflight_terminal, serialize_record, serialize_to_sink
from shared import OBSERVATION_SCHEMA, REVISION, TASK, capture_error


class FakeSink:
    """Supplied channel transcript in memory, with no alternate output stream."""

    def __init__(self, outcome='COMPLETE', confirmed=None, throws=False):
        self.calls = []
        self.outcome = outcome
        self.confirmed = confirmed
        self.throws = throws

    def __call__(self, encoded):
        self.calls.append(encoded)
        if self.throws:
            raise ValueError('supplied channel died after unknown publication')
        return self.outcome, len(encoded) if self.confirmed is None else self.confirmed


def _seed(ordinary=0, terminal=0):
    ledger = Ledger()
    if ordinary:
        attempt = ledger.reserve('ORDINARY', ordinary)
        ledger.settle(attempt, 'COMPLETE', ordinary)
    if terminal:
        attempt = ledger.reserve('TERMINAL', terminal, terminal_eligible=True)
        ledger.settle(attempt, 'COMPLETE', terminal)
    return ledger


def _tuple(ledger):
    snapshot = ledger.snapshot()
    return tuple(snapshot[key] for key in ('ordinaryReservedBytes', 'terminalReservedBytes',
        'totalChargedBytes', 'confirmedPublishedBytes', 'totalPublishedBytes'))


def _terminal(ledger=None):
    if ledger is None:
        ledger = Ledger()
    return dict(schema=OBSERVATION_SCHEMA, taskId=TASK, revision=REVISION,
        mode='SYNTHETIC_FIXTURE',
        pins=dict.fromkeys(('preparationActivationSha256', 'baseSpecSha256',
            'amendmentSha256', 'reviewSha256', 'executionGrantSha256',
            'inputEnvelopeSha256', 'implementationSha256'), None),
        admission=dict(preparationStatus='MODEL_ADMITTED', realStatus='NO_GO_CURRENT_ADMISSION', reasons=[]),
        execution=dict(modelState='SEALED', realState='NOT_RUN'),
        counts=dict(modeledDispatch=1, realDispatch=0, cancelAttempts=0,
                    realCancelAttempts=0, confirmationPolls=0),
        timing=dict(originRef='b:clock', requestCutoffMs=25000, cancelTargetMs=30000,
                    lastElapsedMs=1, cancelElapsedMs=None, overshootMs=None, coverage='MODELED'),
        stop=dict(requestStatus='NOT_ATTEMPTED', ownedStatus='COMPLETION_OBSERVED',
                  providerStatus='UNKNOWN', scope='OWNED_INTERACTION_ONLY', ackSourceRef=None),
        primaryError=None, evidence=ledger.snapshot(), result='INFORMATION_ONLY', executionGo=False)


def _error(prefix='denied'):
    return dict(domain='PROVIDER', operationId='o:arch', codeKind='HRESULT',
        codeOrNull=-2147024891, categoryOrNull='PermissionDenied',
        messagePrefix=prefix, messageComplete=True, sourceRef='s:original-error')


def _e01():
    ledger = _seed(N - 1)
    attempt = ledger.reserve('ORDINARY', 1)
    pending = _tuple(ledger)
    ledger.settle(attempt, 'COMPLETE', 1)
    full = _tuple(ledger)
    rejected = ledger.reserve('ORDINARY', 1)
    after_reject = _tuple(ledger)
    terminal = ledger.reserve('TERMINAL', R, terminal_eligible=True)
    pending_terminal = _tuple(ledger)
    ledger.settle(terminal, 'COMPLETE', R)
    return (pending, full, rejected, after_reject, pending_terminal,
            _tuple(ledger), ledger.admission_open, ledger.snapshot()['completeness'])


def _e02(outcome, confirmed):
    ledger = _seed(N - 8)
    # Both producers see the same capacity, then contend at atomic reserve.
    a_view = ledger.snapshot()['ordinaryReservedBytes']
    b_view = ledger.snapshot()['ordinaryReservedBytes']
    winner = ledger.reserve('ORDINARY', 8)
    loser = ledger.reserve('ORDINARY', 8)
    pending = _tuple(ledger)
    ledger.settle(winner, outcome, confirmed)
    before_retry = _tuple(ledger)
    retry = ledger.reserve('ORDINARY', 1)
    return (a_view == b_view, winner is not None, loser, pending, before_retry,
            retry, _tuple(ledger), ledger.snapshot()['completeness'])


def _e03():
    ledger = _seed(N)
    original = _terminal(ledger)
    source_copy = copy.deepcopy(original)
    preflight = preflight_terminal(original)
    sink = FakeSink()
    emitted = serialize_to_sink(ledger, original, sink, kind='TERMINAL')
    saved = json.loads(sink.calls[0])
    charged = len(sink.calls[0])
    # Stored evidence includes its reservation but confirms only prior writes.
    return (len(preflight) <= R, emitted, len(sink.calls),
            saved['evidence']['totalChargedBytes'] == N + charged,
            saved['evidence']['terminalReservedBytes'] == charged,
            saved['evidence']['confirmedPublishedBytes'],
            saved['evidence']['totalPublishedBytes'],
            _tuple(ledger) == (N, charged, N + charged, N + charged, N + charged),
            original == source_copy)


def _e04():
    ledger = Ledger()
    excerpt = dict(prefix='returned fitting prefix', evidence=ledger.snapshot())
    excerpt['evidence']['completeness'] = 'EVIDENCE_INCOMPLETE'
    excerpt['evidence']['truncated'] = True
    sink = FakeSink()
    delivered = serialize_to_sink(ledger, excerpt, sink)
    after = ledger.snapshot()
    terminal = _terminal(ledger)
    terminal['result'] = 'NOT_ESTABLISHED'
    terminal['admission']['reasons'] = ['EVIDENCE_INCOMPLETE']
    finalized = serialize_to_sink(ledger, terminal, sink, kind='TERMINAL')
    final = ledger.snapshot()
    return (delivered, finalized, len(sink.calls), after['completeness'],
            final['completeness'], final['rawSourceBytes'], final['omittedBytes'],
            final['truncated'], ledger.admission_open,
            final['totalChargedBytes'] == sum(len(call) for call in sink.calls))


def _boundary(serialized_value, remaining):
    ledger = _seed(N - remaining)
    sink = FakeSink()
    accepted = serialize_to_sink(ledger, serialized_value, sink)
    return (len(serialize_record(serialized_value)), accepted, len(sink.calls), _tuple(ledger))


def _rejected_terminal(n):
    ledger = _seed(N)
    before = _tuple(ledger)
    attempt = ledger.reserve('TERMINAL', n, terminal_eligible=True)
    return (attempt, _tuple(ledger) == before, ledger.admission_open,
            ledger.snapshot()['completeness'])


def _dead_channel():
    ledger = _seed(N)
    before = _tuple(ledger)
    attempt = ledger.reserve('TERMINAL', 128, channel_available=False, terminal_eligible=True)
    sink = FakeSink()
    emitted = serialize_to_sink(ledger, _terminal(ledger), sink, kind='TERMINAL')
    return (attempt, emitted, len(sink.calls), _tuple(ledger) == before,
            ledger.writer_available, ledger.snapshot()['writerState'],
            ledger.snapshot()['completeness'])


def _partial_terminal(outcome):
    ledger = _seed(N)
    attempt = ledger.reserve('TERMINAL', 128, terminal_eligible=True)
    pending = _tuple(ledger)
    ledger.settle(attempt, outcome, 32)
    settled = _tuple(ledger)
    sink = FakeSink()
    retry = serialize_to_sink(ledger, _terminal(ledger), sink, kind='TERMINAL')
    return (pending, settled, retry, len(sink.calls), _tuple(ledger), ledger.writer_available)


def _reduce_prefix():
    value = _terminal()
    value['result'] = 'STOP_UNCONFIRMED'
    value['stop']['requestStatus'] = 'SENT'
    value['stop']['ownedStatus'] = 'UNKNOWN'
    value['primaryError'] = _error('\x00' * 1024)
    value['gaps'] = [dict(code='EVIDENCE_INCOMPLETE', field='field' + str(index),
                          owner='03', reason='a' * 1024) for index in range(11)]
    original = copy.deepcopy(value)
    encoded = preflight_terminal(value)
    reduced = json.loads(encoded)
    reduced_error = reduced['primaryError']
    identity = tuple(reduced_error[key] for key in ('domain', 'operationId', 'codeKind',
                      'codeOrNull', 'categoryOrNull', 'sourceRef'))
    return (len(serialize_record(value)) > R, len(encoded) <= R,
            identity, reduced_error['messagePrefix'], reduced_error['messageComplete'],
            reduced['result'], reduced['evidence']['completeness'],
            reduced['admission']['reasons'], len(reduced['gaps']), value == original)


def _mandatory_overflow():
    value = _terminal()
    value['gaps'] = [dict(code='EVIDENCE_INCOMPLETE', field='field' + str(index),
                          owner='03', reason='\x00' * 1024) for index in range(3)]
    ledger = Ledger()
    sink = FakeSink()
    preflight_error = capture_error(lambda: preflight_terminal(value))
    emitted = serialize_to_sink(ledger, value, sink, kind='TERMINAL')
    return (preflight_error, emitted, len(sink.calls), _tuple(ledger),
            ledger.snapshot()['writerState'], ledger.snapshot()['completeness'])


def _exception_sink():
    ledger = Ledger()
    sink = FakeSink(throws=True)
    delivered = serialize_to_sink(ledger, 'x', sink)
    n = len(sink.calls[0])
    terminal_sink = FakeSink()
    final = serialize_to_sink(ledger, _terminal(ledger), terminal_sink, kind='TERMINAL')
    return (delivered, n, _tuple(ledger), final, len(sink.calls), len(terminal_sink.calls),
            ledger.snapshot()['writerState'], ledger.admission_open)


def _settled_report():
    ledger = Ledger()
    sink = FakeSink()
    first = serialize_to_sink(ledger, _terminal(ledger), sink, kind='TERMINAL')
    before = ledger.snapshot()
    # This supplied report carries an earlier settlement, not its own success.
    report = _terminal(ledger)
    second = serialize_to_sink(ledger, report, sink, kind='TERMINAL')
    emitted = json.loads(sink.calls[1])
    after = ledger.snapshot()
    return (first, second, len(sink.calls), before['totalPublishedBytes'] == len(sink.calls[0]),
            emitted['evidence']['confirmedPublishedBytes'] == before['confirmedPublishedBytes'],
            emitted['evidence']['totalPublishedBytes'],
            after['totalChargedBytes'] == sum(len(call) for call in sink.calls),
            after['confirmedPublishedBytes'] == after['totalChargedBytes'])


def _mixed_pending():
    ledger = Ledger()
    a = ledger.reserve('ORDINARY', 8)
    b = ledger.reserve('ORDINARY', 4)
    ledger.settle(a, 'COMPLETE', 8)
    first = _tuple(ledger)
    ledger.settle(b, 'PARTIAL_KNOWN', 2)
    return first, _tuple(ledger)


def _bounded_pending():
    ledger = Ledger()
    ids = [ledger.reserve('ORDINARY', 1) for _ in range(64)]
    denied = ledger.reserve('ORDINARY', 1)
    pending = _tuple(ledger)
    for attempt in reversed(ids):
        ledger.settle(attempt, 'COMPLETE', 1)
    return (len(set(ids)), denied, pending, _tuple(ledger))


def _invalid_sink(outcome, confirmed):
    ledger = Ledger()
    sink = FakeSink(outcome, confirmed)
    accepted = serialize_to_sink(ledger, 'x', sink)
    return accepted, len(sink.calls), _tuple(ledger), ledger.admission_open


def _terminal_ineligible():
    ledger = _seed(N)
    reserved = ledger.reserve('TERMINAL', 1)
    return reserved, _tuple(ledger), ledger.snapshot()['completeness']


def _low_level_zero():
    ledger = Ledger()
    attempt = ledger.reserve('ORDINARY', 8)
    ledger.settle(attempt, 'PARTIAL_KNOWN', 0)
    duplicate = capture_error(lambda: ledger.settle(attempt, 'COMPLETE', 8))
    retry = ledger.reserve('TERMINAL', 1, terminal_eligible=True)
    return _tuple(ledger), duplicate, retry, ledger.snapshot()['writerState']


def _preflight_escape_worst():
    value = _terminal()
    value['primaryError'] = _error('\x00' * 1024)
    for key in value['pins']:
        value['pins'][key] = 'f' * 64
    for key in ('originRef',):
        value['timing'][key] = '\x00' * 128
    for key in ('lastElapsedMs', 'cancelElapsedMs', 'overshootMs'):
        value['timing'][key] = 9007199254740991
    value['primaryError']['operationId'] = 'o:' + '\x00' * 126
    value['primaryError']['sourceRef'] = 's:' + '\x00' * 126
    value['primaryError']['categoryOrNull'] = '\x00' * 128
    value['stop']['ackSourceRef'] = 's:' + '\x00' * 126
    value['admission']['reasons'] = ['EVIDENCE_INCOMPLETE'] * 64
    value['evidence'] = _seed(N, R).snapshot()
    value['evidence']['rawSourceBytes'] = 18446744073709551615
    value['evidence']['omittedBytes'] = 18446744073709551615
    encoded = preflight_terminal(value)
    decoded = json.loads(encoded)
    return (len(encoded) <= R, decoded['primaryError']['codeOrNull'],
            decoded['executionGo'], decoded['evidence']['totalPublishedBytes'],
            decoded['primaryError']['messageComplete'])


def _reject_semantic_extra():
    ledger = Ledger()
    value = _terminal()
    value['operations'] = [{'raw': 'provider transcript'}]
    sink = FakeSink()
    accepted = serialize_to_sink(ledger, value, sink, kind='TERMINAL')
    return accepted, len(sink.calls), _tuple(ledger)


def _bool_n():
    ledger = Ledger()
    error = capture_error(lambda: ledger.reserve('ORDINARY', True))
    return error, _tuple(ledger), ledger.admission_open


def _sticky_uncertainty():
    ledger = Ledger()
    a = ledger.reserve('ORDINARY', 8)
    b = ledger.reserve('ORDINARY', 4)
    ledger.settle(a, 'UNCERTAIN', 3)
    first = _tuple(ledger)
    ledger.settle(b, 'COMPLETE', 4)
    return first, _tuple(ledger), ledger.snapshot()['writerState']


def _sink_interleaving():
    ledger = _seed(N - 8)
    loser_sink = FakeSink()
    calls = []
    loser_results = []

    def winner_sink(encoded):
        calls.append(encoded)
        loser_results.append(serialize_to_sink(ledger, '12345', loser_sink))
        return 'COMPLETE', len(encoded)

    accepted = serialize_to_sink(ledger, '12345', winner_sink)
    return (accepted, loser_results, len(calls), len(loser_sink.calls),
            _tuple(ledger), ledger.snapshot()['completeness'])


def _terminal_exact(size):
    value = _terminal()
    value['gaps'] = [dict(code='EVIDENCE_INCOMPLETE', field='field' + str(index),
                         owner='03', reason='') for index in range(16)]
    remainder = size - len(serialize_record(value))
    for item in value['gaps']:
        amount = min(remainder, 1024)
        item['reason'] = 'a' * amount
        remainder -= amount
    if remainder != 0 or len(serialize_record(value)) != size:
        raise ValueError('test fixture cannot represent exact size')
    return value


def _preflight_boundary():
    exact = preflight_terminal(_terminal_exact(R))
    too_large = capture_error(lambda: preflight_terminal(_terminal_exact(R + 1)))
    return len(exact), too_large


def run_tests(check):
    check('E01', ((N, 0, N, N - 1, None), (N, 0, N, N, N), None,
          (N, 0, N, N, N), (N, R, B, N, None), (N, R, B, B, B),
          False, 'EVIDENCE_INCOMPLETE'), _e01)
    check('E02', (True, True, None, (N, 0, N, N - 8, None),
          (N, 0, N, N - 5, N - 5), None, (N, 0, N, N - 5, N - 5),
          'EVIDENCE_INCOMPLETE'), lambda: _e02('PARTIAL_KNOWN', 3))
    check('E03', (True, True, 1, True, True, N, None, True, True), _e03)
    check('E04', (True, True, 2, 'EVIDENCE_INCOMPLETE', 'EVIDENCE_INCOMPLETE',
          None, None, True, False, True), _e04)
    check('E01-R2-UTF8-7', (7, True, 1, (N - 1, 0, N - 1, N - 1, N - 1)),
          lambda: _boundary('😀', 8))
    check('E01-R2-MULTIBYTE-9', (9, False, 0, (N - 8, 0, N - 8, N - 8, N - 8)),
          lambda: _boundary('😀é', 8))
    check('E01-R2-ESCAPE-9', (9, False, 0, (N - 8, 0, N - 8, N - 8, N - 8)),
          lambda: _boundary('\x00', 8))
    check('E01-R2-TERMINAL-OVERFLOW', (None, True, False, 'EVIDENCE_INCOMPLETE'),
          lambda: _rejected_terminal(R + 1))
    check('E01-R2-TERMINAL-ONE', (N, 1, N + 1, N + 1, N + 1),
          lambda: _terminal_one())
    check('E01-R2-EXHAUSTED', (None, (N, R, B, B, B)), lambda: _exhausted())
    check('E02-R2-COMPLETE-WINNER', (True, True, None, (N, 0, N, N - 8, None),
          (N, 0, N, N, N), None, (N, 0, N, N, N), 'EVIDENCE_INCOMPLETE'),
          lambda: _e02('COMPLETE', 8))
    check('E02-R2-UNCERTAIN-WINNER', (True, True, None, (N, 0, N, N - 8, None),
          (N, 0, N, N - 5, None), None, (N, 0, N, N - 5, None), 'EVIDENCE_INCOMPLETE'),
          lambda: _e02('UNCERTAIN', 3))
    check('E02-R2-MIXED-PENDING', ((12, 0, 12, 8, None), (12, 0, 12, 10, 10)), _mixed_pending)
    check('E02-R2-BOUNDED-PENDING', (64, None, (64, 0, 64, 0, None), (64, 0, 64, 64, 64)), _bounded_pending)
    check('E02-R2-ZERO-NO-REFUND', ((8, 0, 8, 0, 0), 'ValueError', None, 'FAILED'), _low_level_zero)
    check('E02-R2-STICKY-UNCERTAINTY', ((12, 0, 12, 3, None), (12, 0, 12, 7, None), 'PARTIAL'), _sticky_uncertainty)
    check('E02-R2-SINK-INTERLEAVING', (True, [False], 1, 0, (N, 0, N, N, N),
          'EVIDENCE_INCOMPLETE'), _sink_interleaving)
    check('E03-R2-REDUCED-PREFIX', (True, True,
          ('PROVIDER', 'o:arch', 'HRESULT', -2147024891, 'PermissionDenied', 's:original-error'),
          '', False, 'STOP_UNCONFIRMED', 'EVIDENCE_INCOMPLETE', ['EVIDENCE_INCOMPLETE'], 12, True), _reduce_prefix)
    check('E03-R2-MANDATORY-OVERSIZE', ('ValueError', False, 0, (0, 0, 0, 0, 0),
          'NOT_STARTED', 'EVIDENCE_INCOMPLETE'), _mandatory_overflow)
    check('E03-R2-ESCAPED-PREFLIGHT', (True, -2147024891, False, B, True), _preflight_escape_worst)
    check('E03-R2-EXACT-PREFLIGHT-BOUNDARY', (R, 'ValueError'), _preflight_boundary)
    check('E03-R2-DEAD-CHANNEL', (None, False, 0, True, False, 'FAILED', 'EVIDENCE_INCOMPLETE'), _dead_channel)
    check('E03-R2-TERMINAL-KNOWN-PARTIAL', ((N, 128, N + 128, N, None),
          (N, 128, N + 128, N + 32, N + 32), False, 0,
          (N, 128, N + 128, N + 32, N + 32), False), lambda: _partial_terminal('PARTIAL_KNOWN'))
    check('E03-R2-TERMINAL-UNCERTAIN', ((N, 128, N + 128, N, None),
          (N, 128, N + 128, N + 32, None), False, 0,
          (N, 128, N + 128, N + 32, None), False), lambda: _partial_terminal('UNCERTAIN'))
    check('E03-R2-EXCEPTION-UNCERTAIN', (False, 4, (4, 0, 4, 0, None), False,
          1, 0, 'PARTIAL', False), _exception_sink)
    check('E03-R2-SEPARATELY-CHARGED-REPORT', (True, True, 2, True, True, None, True, True), _settled_report)
    check('E03-R2-ORDINARY-NOT-TERMINAL', (False, 0, (0, 0, 0, 0, 0)), _reject_semantic_extra)
    check('E03-R2-TERMINAL-NOT-ELIGIBLE', (None, (N, 0, N, N, N), 'EVIDENCE_INCOMPLETE'), _terminal_ineligible)
    check('E01-R2-BOOLEAN-SIZE', ('ValueError', (0, 0, 0, 0, 0), False), _bool_n)
    for suffix, outcome, count in (('BOOLEAN', 'COMPLETE', True),
                                  ('OVERCONFIRM', 'COMPLETE', 5),
                                  ('SHORT-COMPLETE', 'COMPLETE', 3),
                                  ('PENDING-REPORT', 'PENDING', 0),
                                  ('PARTIAL-FULL', 'PARTIAL_KNOWN', 4)):
        check('E02-R2-INVALID-' + suffix, (False, 1, (4, 0, 4, 0, None), False),
              lambda outcome=outcome, count=count: _invalid_sink(outcome, count))
    for suffix, value in (('LONE-SURROGATE', '\ud800'), ('NONFINITE', float('nan')),
                          ('ARRAY65', [0] * 65), ('NONSTRING-KEY', {1: 0})):
        check('E01-R2-ENCODER-' + suffix, 'ValueError',
              lambda value=value: capture_error(lambda: serialize_record(value)))
    check('E01-R2-ENCODER-EXACT-SIZE', [34, 120, 34, 10], lambda: list(serialize_record('x', 4)))
    check('E01-R2-ENCODER-PLUS-ONE', 'ValueError',
          lambda: capture_error(lambda: serialize_record('x', 3)))
    check('E01-R2-ENCODER-LARGE-STRING', 'ValueError',
          lambda: capture_error(lambda: serialize_record('x' * 1048576)))
    check('E01-R2-ENCODER-DEPTH9', 'ValueError',
          lambda: capture_error(lambda: serialize_record([[[[[[[[0]]]]]]]])))
    check('E03-R2-ERROR-CODE-IDENTITY', (True, -2147024891), _code_identity)
    check('E04-R2-UNKNOWN-IS-NOT-LOSS', ('RETURNED_RECORDS_COMPLETE', None, None, False),
          lambda: _unknown_not_loss())


def _terminal_one():
    ledger = _seed(N)
    ledger.reserve('ORDINARY', 1)
    attempt = ledger.reserve('TERMINAL', 1, terminal_eligible=True)
    ledger.settle(attempt, 'COMPLETE', 1)
    return _tuple(ledger)


def _exhausted():
    ledger = _seed(N, R)
    attempt = ledger.reserve('TERMINAL', 1, terminal_eligible=True)
    return attempt, _tuple(ledger)


def _code_identity():
    value = _terminal()
    value['primaryError'] = _error()
    encoded = preflight_terminal(value)
    return len(encoded) <= R, json.loads(encoded)['primaryError']['codeOrNull']


def _unknown_not_loss():
    ledger = Ledger()
    sink = FakeSink()
    serialize_to_sink(ledger, dict(metric=None, coverage='UNKNOWN'), sink)
    evidence = ledger.snapshot()
    return evidence['completeness'], evidence['rawSourceBytes'], evidence['omittedBytes'], evidence['truncated']
