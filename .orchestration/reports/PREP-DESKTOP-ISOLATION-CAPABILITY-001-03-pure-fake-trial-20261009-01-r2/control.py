"""Pure supplied-data control model (r1 section 5 plus effective r2).

No clock, reader, timer, writer, transport or host is created here. Construct
Controller with the origin sampled *before* modeled bootstrap; event times
include startup and queue time. Parent validation owns source/ref qualification
and mandatory-fact usability. A supplied owned_ref/qualified ACK is a modeled
assertion only, never evidence of real trust or a real cancellation facility.
Snapshots are detached in-memory data, not published/charged observations.
"""

from copy import deepcopy
import re

from shared import DOMAINS, REASONS, contract_error, require

_MS_MAX = 9007199254740991
_EVENTS = frozenset((
    'ADMISSION_OK', 'ADMISSION_REJECTED', 'REQUEST_ENTRY', 'RESULT_RETURN',
    'REQUEST_CUTOFF', 'CANCEL_TARGET', 'CANCEL_ATTEMPT', 'CANCEL_SENT',
    'CANCEL_ERROR', 'OWNED_ACK', 'CONTROL_ERROR', 'BINDING_ERROR',
    'CLOCK_ERROR', 'PAYLOAD_ERROR', 'EVIDENCE_REJECTED', 'WRITER_ERROR', 'SEAL',
))
_FATAL = {
    'CONTROL_ERROR': 'CONTROL_ERROR', 'BINDING_ERROR': 'BINDING_ERROR',
    'CLOCK_ERROR': 'CLOCK_ERROR', 'PAYLOAD_ERROR': 'CONTROL_ERROR',
    'EVIDENCE_REJECTED': 'EVIDENCE_INCOMPLETE', 'WRITER_ERROR': 'WRITER_ERROR',
}


def _ms(value):
    return type(value) is int and 0 <= value <= _MS_MAX


def _ref(value, prefix):
    try:
        return (type(value) is str and len(value.encode('utf-8')) <= 128
                and re.fullmatch(prefix + r':[A-Za-z0-9._-]+', value) is not None)
    except UnicodeError:
        return False


def _error_shape(error):
    """Structural guard only; parent must validate retained provenance first."""
    keys = {'domain', 'operationId', 'codeKind', 'codeOrNull',
            'categoryOrNull', 'messagePrefix', 'messageComplete', 'sourceRef'}
    if type(error) is not dict or set(error) != keys:
        return False
    try:
        if error['domain'] not in DOMAINS:
            return False
        if error['operationId'] is not None and not _ref(error['operationId'], 'o'):
            return False
        kind, code = error['codeKind'], error['codeOrNull']
        if kind not in ('WIN32', 'HRESULT', 'ERROR_RECORD', 'CONTRACT'):
            return False
        if code is None:
            if kind == 'CONTRACT' or error['messageComplete'] is not False:
                return False
        elif kind == 'WIN32':
            if type(code) is not int or not 0 <= code <= 4294967295:
                return False
        elif kind == 'HRESULT':
            if type(code) is not int or not -2147483648 <= code <= 2147483647:
                return False
        elif kind == 'ERROR_RECORD':
            if type(code) is not str or not 0 < len(code.encode('utf-8')) <= 128:
                return False
        elif code not in REASONS:
            return False
        category = error['categoryOrNull']
        if category is None:
            if error['messageComplete'] is not False:
                return False
        elif type(category) is not str or not 0 < len(category.encode('utf-8')) <= 128:
            return False
        if (type(error['messagePrefix']) is not str
                or len(error['messagePrefix'].encode('utf-8')) > 1024
                or type(error['messageComplete']) is not bool):
            return False
        source = error['sourceRef']
        return ((source is None and error['domain'] == 'CONTROLLER' and kind == 'CONTRACT')
                or _ref(source, 's'))
    except (UnicodeError, TypeError):
        return False


class Controller:
    """Deterministic serial controller; public methods never perform I/O.

    entry is the final actual modeled gate, including hidden query subcalls.
    Queue/admission events grant no permission. Fatal events can make an early
    owned cancel eligible. CANCEL_TARGET at/after 30000 makes one attempt; the
    caller separately supplies SENT/ERROR/qualified ACK. Cancellation never
    depends on ledger admission. One controller models one owned interaction.
    """

    def __init__(self, t0=0, owned_ref=None, ledger=None):
        self.t0 = t0
        self.owned_ref = owned_ref
        self.ledger = ledger
        self.model_state = 'ACTIVE'
        self.gate_open = True
        self.primary_error = None
        self.secondary_errors = []
        self.entered = []
        self.cancel_attempts = 0
        self.actions = []
        self._reasons = []
        self._last = t0 if _ms(t0) else None
        self._clock_valid = _ms(t0)
        self._sealed = False
        self._pending = set()
        self._completed = set()
        self._usable = set()
        self._ack = False
        self._cancel_status = 'NOT_ATTEMPTED'
        self._cancel_elapsed = None
        self._coordinator_pending = False
        self._incomplete = False
        self._actions_truncated = False
        self._ledger_failures = set()
        if not self._clock_valid:
            self._fail('CLOCK_ERROR', 'Origin must be an injected exact Ms before bootstrap.')
        if owned_ref is not None and not _ref(owned_ref, 'b'):
            self._fail('BINDING_ERROR', 'Owned interaction must be a supplied b: reference.')
            self.owned_ref = None

    def _reason(self, reason):
        if reason not in self._reasons:
            self._reasons.append(reason)

    def _action(self, name, now, **values):
        if len(self.actions) < 64:
            self.actions.append(dict(action=name, timeMs=now, **deepcopy(values)))
        elif not self._actions_truncated:
            self._actions_truncated = True
            self._fail('EVIDENCE_INCOMPLETE', 'Modeled action retention limit reached.')

    def _record_error(self, error):
        if not _error_shape(error):
            error = contract_error('CONTROL_ERROR', 'Invalid supplied error; no provider identity trusted.')
            self._reason('CONTROL_ERROR')
        if self.primary_error is None:
            self.primary_error = deepcopy(error)
        elif len(self.secondary_errors) < 64:
            self.secondary_errors.append(deepcopy(error))
        else:
            self._incomplete = True
            self._reason('EVIDENCE_INCOMPLETE')

    def _fail(self, reason, message, error=None, operation_id=None):
        self.gate_open = False
        if not self._sealed and self.model_state != 'STOP_REQUESTED':
            self.model_state = 'QUIESCED'
        self._reason(reason)
        self._record_error(error if error is not None else contract_error(reason, message, operation_id))
        if reason in ('WRITER_ERROR', 'EVIDENCE_INCOMPLETE'):
            self._incomplete = True
            if self.ledger is not None:
                self.ledger.mark_incomplete()

    def _sample(self, now):
        if not _ms(now) or self._last is None or now < self._last:
            self._clock_valid = False
            self._fail('CLOCK_ERROR', 'Clock sample missing, invalid or regressing.')
            return False
        self._last = now
        if now - self.t0 >= 25000:
            self.gate_open = False
            self._reason('REQUEST_CUTOFF')
            if self.model_state == 'ACTIVE':
                self.model_state = 'QUIESCED'
        return True

    def _ledger_gate(self):
        if self.ledger is None:
            return True
        if not self.ledger.writer_available:
            if 'WRITER_ERROR' not in self._ledger_failures:
                self._ledger_failures.add('WRITER_ERROR')
                self._fail('WRITER_ERROR', 'Supplied writer is unavailable.')
            return False
        if not self.ledger.admission_open:
            if 'EVIDENCE_INCOMPLETE' not in self._ledger_failures:
                self._ledger_failures.add('EVIDENCE_INCOMPLETE')
                self._fail('EVIDENCE_INCOMPLETE', 'Evidence ledger has closed ordinary admission.')
            return False
        return True

    def entry(self, operation_id, now, dependencies_ok=True, binding_ok=True, hidden=False):
        if self._sealed:
            return False
        if not self._sample(now):
            return False
        if not _ref(operation_id, 'o') or type(hidden) is not bool:
            self._fail('CONTROL_ERROR', 'Invalid modeled operation entry.')
            return False
        if binding_ok is not True:
            self._fail('BINDING_ERROR', 'Entry binding is not qualified.', operation_id=operation_id)
        if dependencies_ok is not True:
            self._fail('CONTROL_ERROR', 'Required dependencies are not usable.', operation_id=operation_id)
        if operation_id in self.entered or len(self.entered) >= 64:
            self._fail('CONTROL_ERROR', 'Duplicate entry or fixed operation limit reached.', operation_id=operation_id)
        if self._pending and not hidden:
            self._fail('CONTROL_ERROR', 'An outstanding interaction forbids a parallel successor.', operation_id=operation_id)
        self._ledger_gate()
        if not self.gate_open:
            if self.primary_error is not None:
                self._attempt_cancel(now)
            self._action('ENTRY_REJECTED', now, operationId=operation_id, hidden=hidden)
            return False
        self.entered.append(operation_id)
        self._pending.add(operation_id)
        self._coordinator_pending = True
        self._action('REQUEST_ENTRY', now, operationId=operation_id, hidden=hidden)
        return True

    def returned(self, operation_id, now, error=None) -> bool:
        # Already-issued data may be finalized after cutoff, but not fetched
        # after seal. True accepts one return, not its aggregate/usability.
        # Parent must consume this signal before retaining returned data.
        if self._sealed:
            return False
        if not self._sample(now):
            return False
        if not _ref(operation_id, 'o') or operation_id not in self._pending:
            self._fail('CONTROL_ERROR', 'Return without a unique outstanding entry.')
            return False
        if error is not None and (not _error_shape(error) or error['operationId'] != operation_id):
            self._fail('CONTROL_ERROR', 'Return error does not match its operation.')
            return False
        # Observe the missed OWNED target while the return is still pending.
        # Completion at the target itself is not an overdue interaction.
        # Record evidence only: do not manufacture or dispatch a late cancel.
        missed_cancel = (self.owned_ref is not None and not self.cancel_attempts
                         and now - self.t0 > 30000)
        if missed_cancel:
            self._fail('CANCEL_TIMING_ERROR', 'Owned cancellation target passed while the return was pending.')
        self._pending.remove(operation_id)
        self._completed.add(operation_id)
        if error is not None:
            self.gate_open = False
            self.model_state = 'QUIESCED'
            self._record_error(error)
            code = error['codeOrNull']
            if error['codeKind'] == 'CONTRACT':
                self._reason(code)
            elif error['categoryOrNull'] == 'PermissionDenied':
                self._reason('ACCESS_DENIED')
        else:
            self._usable.add(operation_id)
        self._coordinator_pending = bool(self._pending) and not self._ack
        self._action('RESULT_RETURN', now, operationId=operation_id)
        self._ledger_gate()
        if self.primary_error is not None and not missed_cancel:
            self._attempt_cancel(now)
        return True

    def _attempt_cancel(self, now):
        if (self._sealed or self.cancel_attempts or not self._pending or self._ack
                or self.owned_ref is None or not _ms(now) or self._last is None):
            return False
        elapsed = now - self.t0
        if elapsed < 30000 and self.primary_error is None:
            return False
        self.gate_open = False
        self.model_state = 'STOP_REQUESTED'
        self.cancel_attempts = 1
        self._cancel_elapsed = elapsed
        self._cancel_status = 'ATTEMPTED'
        self._action('CANCEL_ATTEMPT', now, interactionRef=self.owned_ref)
        if elapsed > 30000:
            self._fail('CANCEL_TIMING_ERROR', 'Owned cancellation was dispatched after its target.')
        return True

    def event(self, name, now, interaction_ref=None, error=None, ack_qualified=False):
        if self._sealed:
            return
        if name == 'SEAL':
            self.seal(now)
            return
        if not self._sample(now):
            return
        if name not in _EVENTS:
            self._fail('CONTROL_ERROR', 'Unknown modeled control event.')
            self._attempt_cancel(now)
            return
        if name in ('REQUEST_ENTRY', 'RESULT_RETURN'):
            self._fail('CONTROL_ERROR', 'Operation events must use entry/returned with an operation ID.')
        elif name == 'ADMISSION_REJECTED':
            self.gate_open = False
            self.model_state = 'BLOCKED'
        elif name == 'ADMISSION_OK':
            pass  # Cannot reopen a previously closed gate or reset the origin.
        elif name == 'REQUEST_CUTOFF':
            self.gate_open = False
            self._reason('REQUEST_CUTOFF')
            if self.model_state == 'ACTIVE':
                self.model_state = 'QUIESCED'
        elif name in _FATAL:
            self._fail(_FATAL[name], 'Supplied fatal modeled event: ' + name, error=error)
            if name == 'CLOCK_ERROR':
                self._clock_valid = False
            self._attempt_cancel(now)
        elif name in ('CANCEL_TARGET', 'CANCEL_ATTEMPT'):
            if interaction_ref is not None and interaction_ref != self.owned_ref:
                self._fail('BINDING_ERROR', 'Cancel target differs from retained owned interaction.')
            self._attempt_cancel(now)  # Always the original target, never replacement.
        elif name in ('CANCEL_SENT', 'CANCEL_ERROR', 'OWNED_ACK'):
            if interaction_ref != self.owned_ref or self.owned_ref is None:
                self._fail('BINDING_ERROR', 'Stop evidence does not match the owned interaction.')
                self._attempt_cancel(now)
            elif not self.cancel_attempts:
                self._fail('CONTROL_ERROR', 'Stop evidence has no prior owned cancellation attempt.')
            elif name == 'CANCEL_SENT':
                if self._cancel_status == 'ATTEMPTED':
                    self._cancel_status = 'SENT'
            elif name == 'CANCEL_ERROR':
                self._cancel_status = 'ERROR'
                self._fail('CONTROL_ERROR', 'Supplied cancellation failure.', error=error)
            elif ack_qualified is True:
                self._ack = True
                self._coordinator_pending = False
                self.gate_open = False
                # ACK does not clear pending provider work or prove full stop.
        if name == 'CANCEL_ATTEMPT':
            # Incoming intent is not a second actual modeled cancel action.
            self._action('EVENT_RECEIVED', now, event=name, interactionRef=interaction_ref)
        else:
            self._action(name, now, interactionRef=interaction_ref)

    def seal(self, now):
        if self._sealed:
            return
        sampled = self._sample(now)
        self._ledger_gate()
        if self._pending and not self._ack:
            if not self.cancel_attempts:
                self._reason('CANCEL_TIMING_ERROR')
                self._record_error(contract_error('CANCEL_TIMING_ERROR', 'No owned cancellation dispatch observed before seal.'))
            self._reason('STOP_UNCONFIRMED')
        self.gate_open = False
        self.model_state = 'SEALED'
        self._sealed = True
        self._coordinator_pending = False
        stamp = now if sampled else None
        self._action('TIMER_DISARM', stamp)
        self._action('COORDINATOR_SETTLED', stamp)
        self._action('SEAL', stamp)

    def snapshot(self):
        # Reflect externally closed ledger admission immediately; no clock or
        # cancellation is sampled here. Eligible cancellation stays callable.
        if not self._sealed:
            self._ledger_gate()
        unresolved = bool(self._pending) and not self._ack
        if unresolved and (self._sealed or self.cancel_attempts):
            result = 'STOP_UNCONFIRMED'
        elif self.primary_error is not None or self._incomplete:
            result = 'NOT_ESTABLISHED' if self.entered else 'NO_GO'
        elif self.model_state == 'BLOCKED':
            result = 'NO_GO'
        elif unresolved:
            result = 'NOT_ESTABLISHED'
        else:
            result = 'INFORMATION_ONLY'
        owned = ('ACK_OBSERVED' if self._ack else
                 'UNKNOWN' if self._pending else
                 'COMPLETION_OBSERVED' if self.entered else 'NOT_ISSUED')
        return deepcopy({
            'modelState': self.model_state, 'gateOpen': self.gate_open,
            'primaryError': self.primary_error, 'secondaryErrors': self.secondary_errors,
            'entered': self.entered, 'cancelAttempts': self.cancel_attempts,
            'actions': self.actions, 'reasonCodes': self._reasons,
            'pendingOperations': sorted(self._pending),
            'coordinatorPending': self._coordinator_pending,
            'actionsTruncated': self._actions_truncated,
            'counts': {'modeledDispatch': len(self.entered), 'realDispatch': 0,
                       'cancelAttempts': self.cancel_attempts, 'realCancelAttempts': 0,
                       'confirmationPolls': 0},
            'timing': {'originRef': None, 'requestCutoffMs': 25000, 'cancelTargetMs': 30000,
                       'lastElapsedMs': self._last - self.t0 if self._last is not None else None,
                       'cancelElapsedMs': self._cancel_elapsed,
                       'overshootMs': max(0, self._cancel_elapsed - 30000) if self._cancel_elapsed is not None else None,
                       'coverage': 'MODELED' if self._clock_valid else 'UNKNOWN'},
            'stop': {'requestStatus': self._cancel_status, 'ownedStatus': owned,
                     'providerStatus': 'UNKNOWN', 'scope': 'OWNED_INTERACTION_ONLY',
                     'ackSourceRef': None},
            'realState': 'NOT_RUN', 'result': result, 'executionGo': False,
        })


class FakeTransport:
    """Fixed copied results, keyed by o: ID or supplied OperationResult list.

    dispatch returns the copied result after entry, leaving the interaction
    outstanding. Parent delivers its separately ordered RESULT_RETURN through
    Controller.returned. None means no dispatch. No callback, scheduling,
    await, retrieval or clock exists.
    Parent computes required-fact dependency usability before calling entry;
    transport additionally rejects missing/failed dependency completions.
    """

    def __init__(self, controller, results):
        self.controller = controller
        if type(results) is list:
            require(len(results) <= 64, 'fixed result bound')
            indexed = {}
            for result in results:
                require(type(result) is dict and _ref(result.get('operationId'), 'o'), 'result operation ID')
                require(result['operationId'] not in indexed, 'duplicate supplied result')
                indexed[result['operationId']] = deepcopy(result)
            self.results = indexed
        else:
            require(type(results) is dict and len(results) <= 64, 'fixed results map')
            require(all(_ref(key, 'o') for key in results), 'result operation IDs')
            self.results = deepcopy(results)

    def dispatch(self, request, entry_time):
        c = self.controller
        if c._sealed:
            return None
        if (type(request) is not dict or not _ref(request.get('id'), 'o')
                or request['id'] not in self.results):
            c.event('BINDING_ERROR', entry_time)
            return None
        operation_id = request['id']
        result = self.results[operation_id]
        if type(result) is not dict or result.get('operationId') != operation_id:
            c.event('BINDING_ERROR', entry_time)
            return None
        if any(key in request and request[key] != result.get(key)
               for key in ('kind', 'targetRef')):
            c.event('BINDING_ERROR', entry_time)
            return None
        dependencies = request.get('dependencyIds', [])
        dependencies_ok = (type(dependencies) is list and len(dependencies) <= 64
                           and all(_ref(dep, 'o') and dep in c._usable for dep in dependencies))
        if not c.entry(operation_id, entry_time, dependencies_ok=dependencies_ok,
                       binding_ok=request.get('bindingOk', True), hidden=request.get('hidden', False)):
            return None
        return deepcopy(result)

    def cancel(self, interaction_ref, now, ack_qualified=False):
        c = self.controller
        before = c.cancel_attempts
        c.event('CANCEL_ATTEMPT', now, interaction_ref=interaction_ref)
        attempted = c.cancel_attempts > before
        if attempted and interaction_ref == c.owned_ref:
            c.event('CANCEL_SENT', now, interaction_ref=interaction_ref)
            if ack_qualified is True:
                c.event('OWNED_ACK', now, interaction_ref=interaction_ref, ack_qualified=True)
            return True
        return False


class UnavailableRealTransport:
    """Constant closed boundary; request contents cannot activate a reader."""

    def admit(self, request):
        return {
            'admission': {'preparationStatus': 'RECORDS_VALIDATED',
                          'realStatus': 'NO_GO_CURRENT_ADMISSION',
                          'reasons': ['REAL_TRANSPORT_UNAVAILABLE']},
            'execution': {'modelState': 'BLOCKED', 'realState': 'NOT_RUN'},
            'counts': {'modeledDispatch': 0, 'realDispatch': 0, 'cancelAttempts': 0,
                       'realCancelAttempts': 0, 'confirmationPolls': 0},
            'primaryError': None, 'secondaryErrors': [], 'result': 'NO_GO',
            'executionGo': False,
        }
