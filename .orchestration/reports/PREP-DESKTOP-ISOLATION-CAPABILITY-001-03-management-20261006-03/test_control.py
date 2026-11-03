"""Same-code supplied-data cases; NOT_RUN until parent invokes run_tests(check).

No standalone entry point, interpreter launch, sleeps or host fixture. Checks
exercise control.py and the sibling ledger, not a second policy implementation.
Case IDs T01..T06 cover r1 cases; suffixed IDs record distinct closure risks.
Correction support B: high; requested gpt-6.1-sol/high; actual unverified.
All authored behavioral oracles remain actual=null / NOT_RUN. Source authoring
does not establish finding closure, integration acceptance or runtime safety.
"""

from control import Controller, FakeTransport, UnavailableRealTransport
from ledger import Ledger, N

_OWNED = 'b:owned'


def _source(ref, kind, coverage):
    return {
        'id': ref, 'mode': 'SYNTHETIC_FIXTURE', 'sourceKind': kind,
        'issuer': 'fixture-issuer', 'documentRef': 'doc:control',
        'sha256': 'a' * 64, 'subjectRef': 't:observer',
        'coverageKeys': coverage, 'versionRef': 'ver:control',
        'observedAt': ('2026-10-05T00:00:00Z' if kind == 'DECLARATION'
                       else '2026-10-05T00:00:01Z'),
        'validUntil': '2026-10-06T00:00:00Z', 'validity': 'QUALIFIED',
        'fixtureId': 'control',
    }


def _result(operation_id='o:read'):
    return {
        'operationId': operation_id, 'kind': 'OBSERVER_ARCH_RESULT',
        'targetRef': 't:observer', 'mode': 'SYNTHETIC_FIXTURE',
        'execution': 'ENTRY_OBSERVED',
        'expected': [{'key': 'nativeMachine', 'type': 'U16', 'value': 34404,
                      'sourceRef': 's:expected', 'requirement': 'REQUIRED_FACT'}],
        'facts': [
            {'key': key, 'type': cell_type, 'status': 'OBSERVED',
             'valueOrNull': value, 'sourceRef': 's:observed'}
            for key, cell_type, value in (
                ('processMachine', 'U16', 0), ('nativeMachine', 'U16', 34404),
                ('wow64Interpretation', 'WOW64', 'NOT_WOW64'))
        ],
        'comparisons': [{'key': 'nativeMachine', 'outcome': 'MATCH'}],
        'provenance': [
            _source('s:expected', 'DECLARATION', ['nativeMachine']),
            _source('s:observed', 'API_OBSERVATION',
                    ['processMachine', 'nativeMachine', 'wow64Interpretation',
                     'codeOrNull', 'categoryOrNull']),
        ],
        'primaryError': None, 'secondaryErrors': [], 'reasonCodes': [],
    }


def _request(operation_id='o:read', dependencies=None):
    r = _result(operation_id)
    return {
        'id': operation_id, 'kind': r['kind'], 'targetRef': r['targetRef'],
        'expected': r['expected'],
        'requiredKeys': ['processMachine', 'nativeMachine', 'wow64Interpretation'],
        'sourceRef': 's:observed', 'dependencyIds': dependencies or [],
    }


def _outstanding(now=1, ledger=None):
    c = Controller(owned_ref=_OWNED, ledger=ledger)
    f = FakeTransport(c, {'o:read': _result()})
    result = f.dispatch(_request(), now)
    return c, f, result


def _cancel_targets(c):
    return [a['interactionRef'] for a in c.actions if a['action'] == 'CANCEL_ATTEMPT']


def _cutoff_race():
    c = Controller(owned_ref=_OWNED)
    f = FakeTransport(c, {'o:read': _result()})
    c.event('ADMISSION_OK', 24999)  # Intent/queue time never establishes entry.
    rejected = f.dispatch(_request(), 25000)
    c.event('ADMISSION_OK', 25001)
    again = c.entry('o:hidden', 25002, hidden=True)
    issued, _, _ = _outstanding(24999)
    issued.returned('o:read', 25001)
    issued.seal(25002)
    return {
        'queuedResult': rejected, 'entries': c.entered, 'hiddenAccepted': again,
        'gateOpen': c.gate_open, 'cutoff': 'REQUEST_CUTOFF' in c.snapshot()['reasonCodes'],
        'issuedCompleted': issued.snapshot()['stop']['ownedStatus'],
        'issuedPending': issued.snapshot()['pendingOperations'],
        'issuedDispatches': issued.snapshot()['counts']['modeledDispatch'],
    }


def _startup():
    c = Controller(t0=1000, owned_ref=_OWNED)
    c.event('ADMISSION_OK', 25999)
    allowed = c.entry('o:read', 26000)
    s = c.snapshot()
    return allowed, c.entered, s['timing']['lastElapsedMs'], s['gateOpen']


def _bad_sample(now):
    c = Controller(t0=100)
    c.event('ADMISSION_OK', 200)
    rejected = c.entry('o:read', now)
    # Later valid time/admission must not repair the irreversible gate.
    c.event('ADMISSION_OK', 201)
    reopened = c.entry('o:next', 202)
    s = c.snapshot()
    return rejected, reopened, c.entered, s['timing']['coverage'], s['primaryError']['codeOrNull']


def _one_cancel():
    c, f, _ = _outstanding()
    first = f.cancel(_OWNED, 30000)
    second = f.cancel(_OWNED, 30000, ack_qualified=True)
    c.event('OWNED_ACK', 30000, interaction_ref=_OWNED, ack_qualified=False)
    c.seal(30000)
    sealed = c.snapshot()
    c.event('OWNED_ACK', 30001, interaction_ref=_OWNED, ack_qualified=True)
    c.returned('o:read', 30002)
    successor = f.dispatch(_request(), 30003)
    s = c.snapshot()
    return {
        'cancelReturns': [first, second], 'targets': _cancel_targets(c),
        'cancelAttempts': s['cancelAttempts'], 'stop': s['stop'],
        'result': s['result'], 'modelState': s['modelState'],
        'polls': s['counts']['confirmationPolls'], 'successor': successor,
        'lateUnchanged': s == sealed, 'coordinatorPending': s['coordinatorPending'],
    }


def _ack():
    c, f, _ = _outstanding()
    sent = f.cancel(_OWNED, 30000, ack_qualified=True)
    c.seal(30000)
    sealed = c.snapshot()
    c.event('OWNED_ACK', 30001, interaction_ref=_OWNED, ack_qualified=True)
    c.event('ADMISSION_OK', 30002)
    blocked = c.entry('o:next', 30003)
    s = c.snapshot()
    return sent, s['stop'], s['result'], blocked, s == sealed, s['executionGo']


def _wrong_target():
    c, f, _ = _outstanding()
    claimed = f.cancel('b:other', 30000, ack_qualified=True)
    c.seal(30000)
    s = c.snapshot()
    return claimed, _cancel_targets(c), s['stop']['ownedStatus'], s['result'], s['primaryError']['codeOrNull']


def _late_cancel():
    c, f, _ = _outstanding()
    f.cancel(_OWNED, 30123)
    c.seal(30123)
    s = c.snapshot()
    return s['cancelAttempts'], s['timing']['cancelElapsedMs'], s['timing']['overshootMs'], s['primaryError']['codeOrNull'], s['result']


def _payload_error():
    return {
        'domain': 'PROVIDER', 'operationId': 'o:read', 'codeKind': 'HRESULT',
        'codeOrNull': -2147024891, 'categoryOrNull': 'PermissionDenied',
        'messagePrefix': 'Access denied.', 'messageComplete': True,
        'sourceRef': 's:observed',
    }


def _precedence():
    ledger = Ledger()
    c, _, _ = _outstanding(10, ledger)
    c.entry('o:hidden', 11, hidden=True)
    original = _payload_error()
    c.returned('o:read', 12, error=original)
    ledger.reserve('ORDINARY', N + 1)
    c.event('EVIDENCE_REJECTED', 30000)
    c.event('CANCEL_SENT', 30000, interaction_ref=_OWNED)
    c.seal(30000)
    s = c.snapshot()
    return {
        'primaryRetained': s['primaryError'] == original,
        'code': s['primaryError']['codeOrNull'],
        'secondaryCodes': [e['codeOrNull'] for e in s['secondaryErrors']],
        'cancelAttempts': s['cancelAttempts'], 'targets': _cancel_targets(c),
        'result': s['result'], 'coordinatorPending': s['coordinatorPending'],
        'settled': any(a['action'] == 'COORDINATOR_SETTLED' for a in s['actions']),
        'gateOpen': s['gateOpen'],
    }


def _ledger_cancel(dead=False):
    ledger = Ledger()
    c, _, _ = _outstanding(10, ledger)
    if dead:
        ledger.reserve('ORDINARY', 1, channel_available=False)
    else:
        ledger.reserve('ORDINARY', N + 1)
    first = c.snapshot()
    second = c.snapshot()
    c.event('CANCEL_TARGET', 30000, interaction_ref=_OWNED)
    c.seal(30000)
    s = c.snapshot()
    return first['gateOpen'], first == second, s['cancelAttempts'], _cancel_targets(c), s['result']


def _dependencies():
    c = Controller()
    f = FakeTransport(c, {'o:read': _result(), 'o:next': _result('o:next')})
    rejected = f.dispatch(_request('o:next', ['o:read']), 1)
    return rejected, c.entered, c.snapshot()['primaryError']['codeOrNull']


def _dependency_completion():
    c = Controller()
    f = FakeTransport(c, {'o:read': _result(), 'o:next': _result('o:next')})
    first = f.dispatch(_request(), 1)
    pending_before = c.snapshot()['pendingOperations']
    c.returned('o:read', 2)
    second = f.dispatch(_request('o:next', ['o:read']), 3)
    c.returned('o:next', 4)
    c.seal(5)
    return first['operationId'], pending_before, second['operationId'], c.entered, c.snapshot()['result']


def _detached():
    result = _result()
    c = Controller(owned_ref=_OWNED)
    f = FakeTransport(c, {'o:read': result})
    result['facts'][0]['valueOrNull'] = 999
    returned = f.dispatch(_request(), 1)
    returned['facts'][0]['valueOrNull'] = 888
    snapshot = c.snapshot()
    snapshot['entered'].append('o:tampered')
    snapshot['actions'][0]['operationId'] = 'o:tampered'
    return f.results['o:read']['facts'][0]['valueOrNull'], c.entered, c.actions[0]['operationId']


def _simultaneous_failure():
    c, _, _ = _outstanding(1)
    c.event('CONTROL_ERROR', 2)
    c.returned('o:read', 2)
    c.seal(2)
    s = c.snapshot()
    return s['primaryError']['codeOrNull'], s['result'], s['coordinatorPending'], s['cancelAttempts']


def _missing_cancel():
    c, _, _ = _outstanding()
    c.seal(30000)
    s = c.snapshot()
    return s['cancelAttempts'], s['timing']['cancelElapsedMs'], s['result'], s['primaryError']['codeOrNull'], s['coordinatorPending']


def _no_owned():
    c = Controller()
    c.entry('o:read', 1)
    c.event('CANCEL_TARGET', 30000, interaction_ref='b:guessed')
    c.seal(30000)
    s = c.snapshot()
    return s['cancelAttempts'], _cancel_targets(c), s['result']


def _completion_only():
    c, f, _ = _outstanding()
    c.returned('o:read', 25001)
    attempted = f.cancel(_OWNED, 30000, ack_qualified=True)
    c.seal(30000)
    s = c.snapshot()
    return attempted, s['stop']['ownedStatus'], s['stop']['providerStatus'], s['cancelAttempts'], s['result']


def _malformed_provider_error():
    c, _, _ = _outstanding()
    invalid = _payload_error()
    invalid['codeOrNull'] = 2147942405
    c.returned('o:read', 2, error=invalid)
    c.seal(3)
    return c.snapshot()['primaryError']['codeKind'], c.snapshot()['primaryError']['codeOrNull']


def _unavailable():
    real = UnavailableRealTransport()
    denied = real.admit({'mode': 'REAL_REQUEST', 'allInputsSupplied': True})
    ignored = real.admit(None)
    return denied, denied == ignored


def _hidden_entries():
    c, _, _ = _outstanding(24998)
    accepted = c.entry('o:hidden', 24999, hidden=True)
    late = c.entry('o:late-hidden', 25000, hidden=True)
    c.event('CANCEL_TARGET', 30000, interaction_ref=_OWNED)
    c.seal(30000)
    s = c.snapshot()
    return accepted, late, c.entered, s['cancelAttempts'], s['result']


def _duplicate_entry():
    c, f, _ = _outstanding()
    c.returned('o:read', 2)
    duplicate = f.dispatch(_request(), 3)
    return duplicate, c.entered, c.snapshot()['primaryError']['codeOrNull']


def _early_cancel():
    c, f, _ = _outstanding()
    attempted = f.cancel(_OWNED, 10)
    return attempted, c.cancel_attempts, _cancel_targets(c), c.gate_open


def _binding_entry():
    c = Controller(owned_ref=_OWNED)
    entered = c.entry('o:read', 1, binding_ok=False, hidden=True)
    return entered, c.entered, c.cancel_attempts, c.snapshot()['primaryError']['codeOrNull']


def _clock_origin():
    c = Controller(t0=None)
    entered = c.entry('o:read', 0)
    s = c.snapshot()
    return entered, c.entered, s['timing']['lastElapsedMs'], s['timing']['coverage'], s['primaryError']['codeOrNull']


def _missing_gate():
    c = Controller()
    c.event('REQUEST_ENTRY', 1)
    return c.entered, c.gate_open, c.snapshot()['primaryError']['codeOrNull']


def _wrong_result_subject():
    c = Controller()
    supplied = _result()
    supplied['targetRef'] = 't:other'
    f = FakeTransport(c, {'o:read': supplied})
    returned = f.dispatch(_request(), 1)
    return returned, c.entered, c.snapshot()['primaryError']['codeOrNull']


def _return_deadline(elapsed, origin=0, cancel_first=False, owned=True):
    c = Controller(t0=origin, owned_ref=_OWNED if owned else None)
    f = FakeTransport(c, {'o:read': _result()})
    f.dispatch(_request(), origin)
    initial_cancel = f.cancel(_OWNED, origin + 30000) if cancel_first else None
    accepted = c.returned('o:read', origin + elapsed)
    # Attempts supplied after completion must neither create nor repeat cancel.
    cancel_target = _OWNED if owned else None
    later_cancel = [f.cancel(cancel_target, origin + elapsed),
                    f.cancel(cancel_target, origin + elapsed, ack_qualified=True)]
    c.seal(origin + elapsed)
    s = c.snapshot()
    return {
        'accepted': accepted, 'initialCancel': initial_cancel,
        'laterCancelReturns': later_cancel, 'targets': _cancel_targets(c),
        'counts': s['counts'], 'stop': s['stop'], 'timing': s['timing'],
        'primaryCode': s['primaryError']['codeOrNull'] if s['primaryError'] else None,
        'secondaryCodes': [e['codeOrNull'] for e in s['secondaryErrors']],
        'reasonCodes': s['reasonCodes'], 'pending': s['pendingOperations'],
        'gateOpen': s['gateOpen'], 'coordinatorPending': s['coordinatorPending'],
        'returnActions': sum(a['action'] == 'RESULT_RETURN' for a in s['actions']),
        'result': s['result'], 'realState': s['realState'],
    }


def _missed_cancel_primary():
    ledger = Ledger()
    c, f, _ = _outstanding(0, ledger)
    ledger.reserve('ORDINARY', N + 1)
    original = c.snapshot()['primaryError']  # Earlier fatal, no cancel dispatch.
    accepted = c.returned('o:read', 35000)
    canceled = f.cancel(_OWNED, 35000)
    c.seal(35000)
    s = c.snapshot()
    return {
        'accepted': accepted, 'primaryRetained': s['primaryError'] == original,
        'primaryCode': s['primaryError']['codeOrNull'],
        'secondaryErrors': s['secondaryErrors'], 'reasonCodes': s['reasonCodes'],
        'cancelReturn': canceled, 'cancelAttempts': s['cancelAttempts'],
        'targets': _cancel_targets(c), 'pending': s['pendingOperations'],
        'result': s['result'], 'coordinatorPending': s['coordinatorPending'],
    }


def _return_acceptance(case):
    c = Controller()
    accepted = []
    sealed = None
    if case != 'no-entry':
        c.entry('o:read', 10)
    if case in ('duplicate', 'after-seal'):
        accepted.append(c.returned('o:read', 11))
    if case == 'after-seal':
        c.seal(12)
        sealed = c.snapshot()
    error = None
    if case in ('provider-error', 'invalid-error', 'error-operation-mismatch'):
        error = _payload_error()
        if case == 'invalid-error':
            error['codeOrNull'] = 2147942405
        elif case == 'error-operation-mismatch':
            error['operationId'] = 'o:other'
    accepted.append(c.returned('o:read', 9 if case == 'regression' else 13,
                               error=error))
    s = c.snapshot()
    return {
        'accepted': accepted, 'entered': s['entered'], 'pending': s['pendingOperations'],
        'usable': sorted(c._usable), 'completed': sorted(c._completed),
        'returnActions': sum(a['action'] == 'RESULT_RETURN' for a in s['actions']),
        'dispatches': s['counts']['modeledDispatch'], 'cancelAttempts': s['cancelAttempts'],
        'primaryCode': s['primaryError']['codeOrNull'] if s['primaryError'] else None,
        'errorIdentity': ({key: s['primaryError'][key]
                           for key in ('domain', 'operationId', 'sourceRef')}
                          if s['primaryError'] else None),
        'suppliedErrorRetained': s['primaryError'] == error if error is not None else None,
        'secondaryErrors': s['secondaryErrors'], 'reasonCodes': s['reasonCodes'],
        'result': s['result'], 'afterSealUnchanged': s == sealed if sealed else None,
    }


def run_tests(check):
    """Parent owns execution and actual results; these declarations are NOT_RUN."""
    check('T01', {
        'queuedResult': None, 'entries': [], 'hiddenAccepted': False,
        'gateOpen': False, 'cutoff': True, 'issuedCompleted': 'COMPLETION_OBSERVED',
        'issuedPending': [], 'issuedDispatches': 1,
    }, _cutoff_race)
    check('T02', (False, [], 25000, False), _startup)
    for label, now in (
        ('missing', None), ('boolean', True), ('float', 200.0),
        ('negative', -1), ('range', 9007199254740992), ('regression', 199),
    ):
        check('T02-' + label, (False, False, [], 'UNKNOWN', 'CLOCK_ERROR'),
              lambda now=now: _bad_sample(now))
    check('T03', {
        'cancelReturns': [True, False], 'targets': [_OWNED], 'cancelAttempts': 1,
        'stop': {'requestStatus': 'SENT', 'ownedStatus': 'UNKNOWN',
                 'providerStatus': 'UNKNOWN', 'scope': 'OWNED_INTERACTION_ONLY',
                 'ackSourceRef': None},
        'result': 'STOP_UNCONFIRMED', 'modelState': 'SEALED', 'polls': 0,
        'successor': None, 'lateUnchanged': True, 'coordinatorPending': False,
    }, _one_cancel)
    check('T04', (True, {
        'requestStatus': 'SENT', 'ownedStatus': 'ACK_OBSERVED',
        'providerStatus': 'UNKNOWN', 'scope': 'OWNED_INTERACTION_ONLY',
        'ackSourceRef': None,
    }, 'INFORMATION_ONLY', False, True, False), _ack)
    check('T05', (False, [_OWNED], 'UNKNOWN', 'STOP_UNCONFIRMED', 'BINDING_ERROR'), _wrong_target)
    check('T05-late', (1, 30123, 123, 'CANCEL_TIMING_ERROR', 'STOP_UNCONFIRMED'), _late_cancel)
    check('T05-missing', (0, None, 'STOP_UNCONFIRMED', 'CANCEL_TIMING_ERROR', False), _missing_cancel)
    check('T05-no-owned', (0, [], 'STOP_UNCONFIRMED'), _no_owned)
    deadline_expected = {
        'accepted': True, 'initialCancel': None, 'laterCancelReturns': [False, False],
        'targets': [],
        'counts': {'modeledDispatch': 1, 'realDispatch': 0, 'cancelAttempts': 0,
                   'realCancelAttempts': 0, 'confirmationPolls': 0},
        'stop': {'requestStatus': 'NOT_ATTEMPTED', 'ownedStatus': 'COMPLETION_OBSERVED',
                 'providerStatus': 'UNKNOWN', 'scope': 'OWNED_INTERACTION_ONLY',
                 'ackSourceRef': None},
        'timing': {'originRef': None, 'requestCutoffMs': 25000, 'cancelTargetMs': 30000,
                   'lastElapsedMs': 29999, 'cancelElapsedMs': None,
                   'overshootMs': None, 'coverage': 'MODELED'},
        'primaryCode': None, 'secondaryCodes': [], 'reasonCodes': ['REQUEST_CUTOFF'],
        'pending': [], 'gateOpen': False, 'coordinatorPending': False,
        'returnActions': 1, 'result': 'INFORMATION_ONLY', 'realState': 'NOT_RUN',
    }
    check('T05-return-29999', deadline_expected, lambda: _return_deadline(29999))
    check('T05-return-30000', dict(deadline_expected, timing={
        'originRef': None, 'requestCutoffMs': 25000, 'cancelTargetMs': 30000,
        'lastElapsedMs': 30000, 'cancelElapsedMs': None, 'overshootMs': None,
        'coverage': 'MODELED',
    }), lambda: _return_deadline(30000))
    missed_expected = dict(deadline_expected, primaryCode='CANCEL_TIMING_ERROR',
                           reasonCodes=['REQUEST_CUTOFF', 'CANCEL_TIMING_ERROR'],
                           result='NOT_ESTABLISHED', timing={
        'originRef': None, 'requestCutoffMs': 25000, 'cancelTargetMs': 30000,
        'lastElapsedMs': 30001, 'cancelElapsedMs': None, 'overshootMs': None,
        'coverage': 'MODELED',
    })
    check('T05-return-30001', missed_expected, lambda: _return_deadline(30001))
    check('T05-return-35000', dict(missed_expected, timing={
        'originRef': None, 'requestCutoffMs': 25000, 'cancelTargetMs': 30000,
        'lastElapsedMs': 35000, 'cancelElapsedMs': None, 'overshootMs': None,
        'coverage': 'MODELED',
    }), lambda: _return_deadline(35000))
    check('T05-return-origin-offset', missed_expected,
          lambda: _return_deadline(30001, origin=1000))
    check('T05-ontime-cancel-late-return-onecancel', dict(deadline_expected,
        initialCancel=True, targets=[_OWNED],
        counts={'modeledDispatch': 1, 'realDispatch': 0, 'cancelAttempts': 1,
                'realCancelAttempts': 0, 'confirmationPolls': 0},
        stop={'requestStatus': 'SENT', 'ownedStatus': 'COMPLETION_OBSERVED',
              'providerStatus': 'UNKNOWN', 'scope': 'OWNED_INTERACTION_ONLY',
              'ackSourceRef': None},
        timing={'originRef': None, 'requestCutoffMs': 25000, 'cancelTargetMs': 30000,
                'lastElapsedMs': 35000, 'cancelElapsedMs': 30000,
                'overshootMs': 0, 'coverage': 'MODELED'},
    ), lambda: _return_deadline(35000, cancel_first=True))
    check('T05-return-unowned-overdue', dict(deadline_expected, timing={
        'originRef': None, 'requestCutoffMs': 25000, 'cancelTargetMs': 30000,
        'lastElapsedMs': 35000, 'cancelElapsedMs': None, 'overshootMs': None,
        'coverage': 'MODELED',
    }), lambda: _return_deadline(35000, owned=False))
    check('T06-missed-cancel-primary-retained', {
        'accepted': True, 'primaryRetained': True, 'primaryCode': 'EVIDENCE_INCOMPLETE',
        'secondaryErrors': [{
            'domain': 'CONTROLLER', 'operationId': None, 'codeKind': 'CONTRACT',
            'codeOrNull': 'CANCEL_TIMING_ERROR', 'categoryOrNull': 'Contract',
            'messagePrefix': 'Owned cancellation target passed while the return was pending.',
            'messageComplete': True, 'sourceRef': None,
        }],
        'reasonCodes': ['EVIDENCE_INCOMPLETE', 'REQUEST_CUTOFF', 'CANCEL_TIMING_ERROR'],
        'cancelReturn': False, 'cancelAttempts': 0, 'targets': [], 'pending': [],
        'result': 'NOT_ESTABLISHED', 'coordinatorPending': False,
    }, _missed_cancel_primary)
    return_expected = {
        'accepted': [True, False], 'entered': ['o:read'], 'pending': [],
        'usable': ['o:read'], 'completed': ['o:read'], 'returnActions': 1,
        'dispatches': 1, 'cancelAttempts': 0, 'primaryCode': 'CONTROL_ERROR',
        'errorIdentity': {'domain': 'CONTROLLER', 'operationId': None, 'sourceRef': None},
        'suppliedErrorRetained': None,
        'secondaryErrors': [], 'reasonCodes': ['CONTROL_ERROR'],
        'result': 'NOT_ESTABLISHED', 'afterSealUnchanged': None,
    }
    check('T01-return-unique-duplicate', return_expected,
          lambda: _return_acceptance('duplicate'))
    check('T02-return-regression', dict(return_expected, accepted=[False],
        pending=['o:read'], usable=[], completed=[], returnActions=0,
        primaryCode='CLOCK_ERROR', reasonCodes=['CLOCK_ERROR'],
    ), lambda: _return_acceptance('regression'))
    check('T01-return-no-entry', dict(return_expected, accepted=[False],
        entered=[], usable=[], completed=[], returnActions=0, dispatches=0,
        result='NO_GO',
    ), lambda: _return_acceptance('no-entry'))
    check('T01-return-after-seal', dict(return_expected, primaryCode=None,
        errorIdentity=None, reasonCodes=[], result='INFORMATION_ONLY', afterSealUnchanged=True,
    ), lambda: _return_acceptance('after-seal'))
    check('T06-return-valid-provider-error', dict(return_expected, accepted=[True],
        usable=[], primaryCode=-2147024891, reasonCodes=['ACCESS_DENIED'],
        errorIdentity={'domain': 'PROVIDER', 'operationId': 'o:read', 'sourceRef': 's:observed'},
        suppliedErrorRetained=True,
    ), lambda: _return_acceptance('provider-error'))
    check('T06-return-invalid-error', dict(return_expected, accepted=[False],
        pending=['o:read'], usable=[], completed=[], returnActions=0, suppliedErrorRetained=False,
    ), lambda: _return_acceptance('invalid-error'))
    check('T06-return-error-operation-mismatch', dict(return_expected, accepted=[False],
        pending=['o:read'], usable=[], completed=[], returnActions=0, suppliedErrorRetained=False,
    ), lambda: _return_acceptance('error-operation-mismatch'))
    check('T06', {
        'primaryRetained': True, 'code': -2147024891,
        'secondaryCodes': ['EVIDENCE_INCOMPLETE', 'EVIDENCE_INCOMPLETE'],
        'cancelAttempts': 1, 'targets': [_OWNED], 'result': 'STOP_UNCONFIRMED',
        'coordinatorPending': False, 'settled': True, 'gateOpen': False,
    }, _precedence)
    check('T06-ledger-cancel', (False, True, 1, [_OWNED], 'STOP_UNCONFIRMED'), _ledger_cancel)
    check('T06-dead-writer-cancel', (False, True, 1, [_OWNED], 'STOP_UNCONFIRMED'), lambda: _ledger_cancel(True))
    check('T06-simultaneous', ('CONTROL_ERROR', 'NOT_ESTABLISHED', False, 1), _simultaneous_failure)
    check('T01-dependencies', (None, [], 'CONTROL_ERROR'), _dependencies)
    check('T01-hidden-actual-entry', (True, False, ['o:read', 'o:hidden'], 1, 'STOP_UNCONFIRMED'), _hidden_entries)
    check('T01-duplicate-entry', (None, ['o:read'], 'CONTROL_ERROR'), _duplicate_entry)
    check('T02-invalid-origin', (False, [], None, 'UNKNOWN', 'CLOCK_ERROR'), _clock_origin)
    check('T02-missing-entry-gate', ([], False, 'CONTROL_ERROR'), _missing_gate)
    check('T03-no-early-cancel', (False, 0, [], True), _early_cancel)
    check('T05-binding-entry', (False, [], 0, 'BINDING_ERROR'), _binding_entry)
    check('T05-result-subject', (None, [], 'BINDING_ERROR'), _wrong_result_subject)
    check('T01-dependency-completion', ('o:read', ['o:read'], 'o:next', ['o:read', 'o:next'], 'INFORMATION_ONLY'), _dependency_completion)
    check('T04-completion-not-ack', (False, 'COMPLETION_OBSERVED', 'UNKNOWN', 0, 'INFORMATION_ONLY'), _completion_only)
    check('T06-detached', (0, ['o:read'], 'o:read'), _detached)
    check('T06-invalid-hresult', ('CONTRACT', 'CONTROL_ERROR'), _malformed_provider_error)
    check('T02-real-unavailable', ({
        'admission': {'preparationStatus': 'RECORDS_VALIDATED',
                      'realStatus': 'NO_GO_CURRENT_ADMISSION',
                      'reasons': ['REAL_TRANSPORT_UNAVAILABLE']},
        'execution': {'modelState': 'BLOCKED', 'realState': 'NOT_RUN'},
        'counts': {'modeledDispatch': 0, 'realDispatch': 0, 'cancelAttempts': 0,
                   'realCancelAttempts': 0, 'confirmationPolls': 0},
        'primaryError': None, 'secondaryErrors': [], 'result': 'NO_GO',
        'executionGo': False,
    }, True), _unavailable)
