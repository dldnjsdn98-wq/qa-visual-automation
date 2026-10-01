"""UNAPPLIED pure facade; no transport factory or I/O-helper imports.

ONE host-watchdog Controller. All ports are qualified, injected, bounded calls.
Runtime/pytest proxies must be installed explicitly; standalone entry fails closed.
"""
import base64
import hashlib
import json
import math
import re


class PublicationUnavailable(RuntimeError):
    pass


def require(ok, code):
    if not ok:
        raise PublicationUnavailable(code)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def sha(value):
    return type(value) is str and re.fullmatch(r'[0-9a-f]{64}', value) is not None


def token(value):
    return type(value) is str and re.fullmatch(r'[a-zA-Z0-9_-]{1,96}', value) is not None


def finite(value):
    return type(value) in (int, float) and math.isfinite(value) and value >= 0


def canonical(value, limit=16000):
    raw = json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=True,
                     allow_nan=False).encode('ascii')
    require(len(raw) <= limit, 'PUBLICATION_PAYLOAD_LIMIT')
    return raw


def decode(raw, limit=32768):
    require(type(raw) is bytes and len(raw) <= limit, 'INVALID_BYTES')
    def pairs(items):
        result = {}
        for key, value in items:
            require(key not in result, 'DUPLICATE_KEY')
            result[key] = value
        return result
    value = json.loads(raw, object_pairs_hook=pairs)
    require(canonical(value, limit) == raw, 'NONCANONICAL_BYTES')
    return value


def validate_binding(config, core_config=None):
    """Shape only: parent verifies approval config hash/adapter hash/run.

    core_config is not interpreted; core17 KEYS remain unchanged.
    """
    keys = {'schema_version', 'capability', 'run', 'controller', 'adapter_sha256',
            'bridge_identity', 'ipc_identity', 'qualification_sha256',
            'bootstrap_sha256', 'executor_sha256', 'endpoints', 'anchor'}
    require(type(config) is dict and set(config) == keys, 'CONFIG_KEYS')
    require(type(config['schema_version']) is int and config['schema_version'] == 18, 'CONFIG_VERSION')
    require(config['capability'] == 'PROCESS_INTERRUPTION', 'STRONGER_CAPABILITY_UNSUPPORTED')
    require(token(config['run']) and token(config['controller']), 'CONFIG_RUN_UNKNOWN')
    require(all(sha(config[k]) for k in ('adapter_sha256', 'qualification_sha256',
                                        'bootstrap_sha256', 'executor_sha256')), 'CONFIG_QUALIFICATION_UNKNOWN')
    require(all(type(config[k]) is str and 0 < len(config[k]) <= 512
                for k in ('bridge_identity', 'ipc_identity')), 'CONFIG_TRANSPORT_UNKNOWN')
    endpoints = config['endpoints']
    require(type(endpoints) is list and len(endpoints) == 2, 'CONFIG_ENDPOINTS')
    for e in endpoints:
        require(type(e) is dict and set(e) == {'name', 'backend', 'store_identity',
                'volume_identity', 'rights_identity'}, 'CONFIG_ENDPOINT_KEYS')
        require(token(e['name']) and e['backend'] in ('windows', 'linux'), 'CONFIG_ENDPOINT_UNKNOWN')
        require(all(type(e[k]) is str and 0 < len(e[k]) <= 512
                    for k in ('store_identity', 'volume_identity', 'rights_identity')), 'CONFIG_STORE_UNKNOWN')
    require(len({e['name'] for e in endpoints}) == 2 and
            {e['backend'] for e in endpoints} == {'windows', 'linux'}, 'CONFIG_BOTH_ENDPOINTS')
    anchor = config['anchor']
    require(type(anchor) is dict and set(anchor) == {'name', 'sha256'}
            and token(anchor['name']) and sha(anchor['sha256']), 'CONFIG_ANCHOR_UNKNOWN')
    return config


class PublicationSession:
    """Qualified injected port API, NOT an implementation:

    identity()->eight-key binding; open_client(request)->client unique at host;
    bind_configuration(request, config_bytes)->config_sha256,accepted=True;
    attest_owner(request,pid,nonce)->pid,nonce,retained_owner_verified=True;
    publish(request,payload)->receipt; consume(request)->payload,receipt;
    authorize(request,identity_bytes)->receipt,reservation (NOT a consumed Grant);
    admit_and_execute(request,reservation,action)->grant,admitted,acknowledged,result;
    prepared_store(request,expected)->control_blobs,prepared=True;
    confirmed_names(request,prefix,suffix)->names tuple (live catalog, no scan);
    tick(controller_now,deadline)->True; revoke(code) nonblocking/best effort.

    Every reply except identity/tick/revoke is a closed dict containing request:
    EXACT immutable request bytes, plus the listed outputs. Full receipt schema
    is validated below. No flag/string alone constructs a qualified live port.
    identity/open_client themselves require prequalified bounded retained IPC.

    ONLY the authority-owner LOCAL executor receives action, NEVER the I/O
    helper. admit_and_execute retains the actual DispatchGate and serializes
    consume_once(host_now), Grant/reservation comparison and actual syscall
    admission with revocation. It invokes once and settles known outcome; an
    uncertain/expired call revokes before any later dispatch. No commit-return-
    caller-action gap exists in this facade. Remote callback shipping is NOT
    implemented. Absent qualified local proxy/executor means unavailable.

    Evidence-only publish runs Controller.begin, PUBLISH/CONSUME, then consumes
    a gate ONLY to admit immutable host-catalog insertion, then settle(True).
    This acknowledges catalog insertion, never a DB/container outcome. Repeated
    journal records therefore return Controller to IDLE. authorize instead
    retains READY/ARMED gate for admit_and_execute. consume/names recheck host
    liveness/catalog, not historical files. Exact enrollment and fresh ownership
    checks remain mandatory in the port and mutation owner respectively.

    clock/remaining have qualified host-controller time semantics; never compare
    bare Linux and Windows monotonic origins. No timers, I/O or clock sampling
    implementation is provided here. Parent deadline/port binding is prerequisite.
    """
    def __init__(self, port, binding, clock, remaining):
        self.port, self.clock, self.remaining = port, clock, remaining
        self.revoked, self.reason = False, None
        self.binding, self.client, self.config, self.owner = {}, None, None, None
        self.sequence, self.last_now, self.used = 0, 0, set()
        try:
            require(port is not None, 'QUALIFIED_LIVE_PORT_MISSING')
            keys = {'run', 'controller', 'approval_sha256', 'adapter_sha256',
                    'bridge_identity', 'ipc_identity', 'qualification_sha256', 'capability'}
            require(type(binding) is dict and set(binding) == keys, 'BINDING_KEYS')
            require(binding['capability'] == 'PROCESS_INTERRUPTION', 'STRONGER_CAPABILITY_UNSUPPORTED')
            require(token(binding['run']) and token(binding['controller']), 'BINDING_RUN_UNKNOWN')
            require(all(sha(binding[k]) for k in ('approval_sha256', 'adapter_sha256',
                                                  'qualification_sha256')), 'BINDING_DIGEST_UNKNOWN')
            require(all(type(binding[k]) is str and 0 < len(binding[k]) <= 512
                        for k in ('bridge_identity', 'ipc_identity')), 'BINDING_TRANSPORT_UNKNOWN')
            self.binding = dict(binding)
            require(port.identity() == self.binding, 'LIVE_PORT_BINDING_MISMATCH')
            request, until = self._request('open_client', '', b'', gates=False)
            reply = self._response(port.open_client(request), request, {'client'}, until)
            require(token(reply['client']), 'CLIENT_UNKNOWN')
            self.client = reply['client']
        except BaseException:
            self._fail('SESSION_UNAVAILABLE')

    def revoke(self, code):
        self.revoked, self.reason = True, code if token(code) else 'UNSPECIFIED'
        try:
            self.port.revoke(self.reason)
        except BaseException:
            pass

    def _fail(self, code):
        self.revoke(code)
        raise PublicationUnavailable(code) from None

    def _now(self):
        now = self.clock()
        require(finite(now) and now >= self.last_now, 'INVALID_CONTROLLER_CLOCK')
        self.last_now = now
        return now

    def deadline(self):
        try:
            require(not self.revoked, 'PUBLICATION_REVOKED')
            seconds = self.remaining()
            require(finite(seconds) and seconds > 0, 'PUBLICATION_EXPIRED')
            until = self._now() + min(15.0, seconds)
            require(finite(until), 'INVALID_DEADLINE')
            return until
        except BaseException:
            self._fail('DEADLINE_UNAVAILABLE')

    def _live(self, until):
        require(not self.revoked and self._now() < until, 'LATE_OR_REVOKED')
        require(self.port.tick(self.last_now, until) is True, 'HOST_CONTROLLER_NOT_LIVE')
        require(not self.revoked and self._now() < until, 'LATE_OR_REVOKED')

    def _request(self, method, target, payload, gates=True):
        if gates:
            require(self.config is not None and self.owner is not None, 'CONFIG_OR_OWNER_UNATTESTED')
        require(type(target) is str and len(target) <= 512, 'REQUEST_TARGET')
        require(type(payload) is bytes and len(payload) <= 32768, 'REQUEST_PAYLOAD')
        until = self.deadline()
        self.sequence += 1
        raw = canonical(dict(binding=self.binding, client=self.client, sequence=self.sequence,
            method=method, target=target, payload_sha256=digest(payload), deadline=until), 32768)
        return raw, until

    def _response(self, response, request, outputs, until):
        require(type(response) is dict and set(response) == outputs | {'request'}, 'RESPONSE_SCHEMA')
        require(type(response['request']) is bytes and response['request'] == request, 'RESPONSE_REQUEST')
        self._live(until)
        return response

    def bind_configuration(self, publication_config):
        try:
            require(self.config is None, 'CONFIG_REBIND_FORBIDDEN')
            validate_binding(publication_config)
            require(all(publication_config[k] == self.binding[k] for k in
                ('run', 'controller', 'capability', 'adapter_sha256', 'bridge_identity',
                 'ipc_identity', 'qualification_sha256')), 'CONFIG_BINDING_MISMATCH')
            raw = canonical(publication_config, 32768)
            request, until = self._request('bind_configuration', '', raw, gates=False)
            reply = self._response(self.port.bind_configuration(request, raw), request,
                                   {'config_sha256', 'accepted'}, until)
            require(reply['config_sha256'] == digest(raw) and reply['accepted'] is True,
                    'CONFIG_NOT_QUALIFIED')
            self.config = decode(raw)
        except BaseException:
            self._fail('CONFIGURATION_UNAVAILABLE')

    def attest_owner(self, pid, nonce):
        try:
            require(self.config is not None and self.owner is None, 'OWNER_ATTESTATION_ORDER')
            require(type(pid) is int and pid > 0 and token(nonce), 'OWNER_IDENTITY_INVALID')
            raw = canonical(dict(pid=pid, nonce=nonce))
            request, until = self._request('attest_owner', '', raw, gates=False)
            reply = self._response(self.port.attest_owner(request, pid, nonce), request,
                                   {'pid', 'nonce', 'retained_owner_verified'}, until)
            require(type(reply['pid']) is int and reply['pid'] == pid and reply['nonce'] == nonce
                    and reply['retained_owner_verified'] is True, 'OWNER_NOT_RETAINED')
            self.owner = (pid, nonce)
        except BaseException:
            self._fail('OWNER_UNAVAILABLE')

    def _receipt(self, receipt, raw, request, until, consuming=False, intent=False):
        keys = {'origin_request', 'envelope', 'record_sha256', 'producer', 'consumer', 'catalogued'}
        require(type(receipt) is dict and set(receipt) == keys, 'RECEIPT_SCHEMA')
        require(type(raw) is bytes and len(raw) <= 16000, 'RECEIPT_PAYLOAD')
        current, origin_raw = decode(request), receipt['origin_request']
        origin = decode(origin_raw)
        require(type(origin) is dict and set(origin) == set(current)
                and origin['binding'] == self.binding and token(origin['client'])
                and type(origin['sequence']) is int and origin['sequence'] > 0
                and origin['target'] == current['target'] and origin['payload_sha256'] == digest(raw),
                'RECEIPT_ORIGIN')
        require(origin['method'] == 'publish' if consuming else origin_raw == request, 'RECEIPT_WRONG_REQUEST')
        require(receipt['catalogued'] is (not intent), 'RECEIPT_CATALOG_STATE')
        envelope_raw = receipt['envelope']
        envelope = decode(envelope_raw)
        keys = {'version', 'capability', 'run', 'operation', 'sequence', 'kind',
                'approval_sha256', 'payload_length', 'payload_sha256', 'payload_base64'}
        require(type(envelope) is dict and set(envelope) == keys, 'ENVELOPE_SCHEMA')
        require(type(envelope['version']) is int and envelope['version'] == 18
                and envelope['capability'] == 'PROCESS_INTERRUPTION' and envelope['run'] == self.binding['run']
                and envelope['approval_sha256'] == self.binding['approval_sha256']
                and envelope['operation'] == 's-' + digest(origin_raw)
                and envelope['kind'] == ('DISPATCH_INTENT' if intent else 'PUBLICATION')
                and type(envelope['sequence']) is int and 1 <= envelope['sequence'] <= 1000000,
                'ENVELOPE_IDENTITY')
        require(type(envelope['payload_length']) is int and envelope['payload_length'] == len(raw)
                and envelope['payload_sha256'] == digest(raw)
                and envelope['payload_base64'] == base64.b64encode(raw).decode('ascii')
                and receipt['record_sha256'] == digest(envelope_raw), 'ENVELOPE_BYTES')
        endpoints = {e['name'] for e in self.config['endpoints']}
        tickets = []
        for key, action, status in (('producer', 'PUBLISH', 'PUBLISHED_PROCESS_SCOPE'),
                                    ('consumer', 'CONSUME', 'VALIDATED_PROCESS_SCOPE')):
            item = receipt[key]
            fields = {'controller', 'run', 'ticket', 'endpoint', 'action', 'name',
                      'sha256', 'deadline', 'file_identity', 'status'}
            require(type(item) is dict and set(item) == fields, 'COMPLETION_SCHEMA')
            require(item['controller'] == self.binding['controller'] and item['run'] == self.binding['run']
                    and type(item['ticket']) is int and item['ticket'] > 0
                    and item['endpoint'] in endpoints and item['action'] == action and item['status'] == status
                    and item['name'] == 'r-' + digest(envelope_raw) and item['sha256'] == digest(envelope_raw)
                    and finite(item['deadline']) and finite(origin['deadline']) and item['deadline'] <= origin['deadline']
                    and type(item['file_identity']) is str and 0 < len(item['file_identity']) <= 512,
                    'COMPLETION_BINDING')
            tickets.append(item['ticket'])
        require(tickets[0] < tickets[1] and receipt['producer']['deadline'] == receipt['consumer']['deadline'],
                'COMPLETION_ORDER')
        if not consuming:
            require(self._now() < receipt['consumer']['deadline'], 'ENVELOPE_EXPIRED')
        self._live(until)
        return envelope

    def publish(self, logical_name, value):
        try:
            raw = canonical(value)
            request, until = self._request('publish', str(logical_name), raw)
            response = self._response(self.port.publish(request, raw), request, {'receipt'}, until)
            self._receipt(response['receipt'], raw, request, until)
            return response['receipt']
        except BaseException:
            self._fail('PUBLICATION_UNCERTAIN')

    def consume(self, logical_name, limit):
        try:
            require(type(limit) is int and limit >= 0, 'CONSUMER_LIMIT')
            request, until = self._request('consume', str(logical_name), b'')
            response = self._response(self.port.consume(request), request, {'payload', 'receipt'}, until)
            raw = response['payload']
            require(type(raw) is bytes and len(raw) <= min(limit, 16000), 'CONSUMER_SIZE')
            self._receipt(response['receipt'], raw, request, until, consuming=True)
            return decode(raw, 16000)
        except BaseException:
            self._fail('CONSUMER_UNCERTAIN')

    def dispatch(self, operation, identity, action):
        try:
            require(callable(action), 'ACTION_REQUIRED')
            raw = canonical(identity)
            request, until = self._request('dispatch', operation, raw)
            response = self._response(self.port.authorize(request, raw), request, {'receipt', 'reservation'}, until)
            envelope = self._receipt(response['receipt'], raw, request, until, intent=True)
            expected = dict(controller=self.binding['controller'], run=self.binding['run'],
                operation=envelope['operation'], sequence=envelope['sequence'],
                record_sha256=digest(response['receipt']['envelope']), deadline=response['receipt']['consumer']['deadline'])
            require(type(response['reservation']) is dict and canonical(response['reservation']) == canonical(expected),
                    'RESERVATION_ENVELOPE_MISMATCH')
            key = (expected['operation'], expected['sequence'], expected['record_sha256'])
            require(key not in self.used, 'RESERVATION_REPLAY')
            self.used.add(key)
            self._live(min(until, expected['deadline']))
            # Callback is admitted/executed ONLY inside the qualified owner-local
            # port. Session never invokes action after a separate commit reply.
            result = self._response(self.port.admit_and_execute(request, dict(expected), action), request,
                {'grant', 'admitted', 'acknowledged', 'result'}, until)
            require(type(result['grant']) is dict and canonical(result['grant']) == canonical(expected) and result['admitted'] is True
                    and result['acknowledged'] is True, 'DISPATCH_UNCONFIRMED')
            return result['result']
        except BaseException:
            self._fail('DISPATCH_OUTCOME_UNCERTAIN')

    def prepare_store(self, blobs):
        try:
            require(type(blobs) is dict and len(blobs) <= 128, 'CONTROL_BLOBS_SCHEMA')
            require(all(type(n) is str and len(n) <= 512 and type(v) is bytes for n, v in blobs.items()), 'CONTROL_BLOBS_TYPES')
            expected = {n: {'bytes': len(v), 'sha256': digest(v)} for n, v in blobs.items()}
            request, until = self._request('prepared_store', '', canonical(expected))
            proof = self._response(self.port.prepared_store(request, expected), request, {'control_blobs', 'prepared'}, until)
            require(proof['control_blobs'] == expected and proof['prepared'] is True, 'STORE_PREPARATION_UNCONFIRMED')
        except BaseException:
            self._fail('STORE_PREPARATION_UNCONFIRMED')

    def names(self, prefix='', suffix=''):
        try:
            require(type(prefix) is str and type(suffix) is str, 'CATALOG_FILTER')
            request, until = self._request('names', '', canonical(dict(prefix=prefix, suffix=suffix)))
            response = self._response(self.port.confirmed_names(request, prefix, suffix), request, {'names'}, until)
            names = response['names']
            require(type(names) is tuple and len(names) <= 128, 'CATALOG_SIZE')
            require(all(type(n) is str and len(n) <= 512 and n.startswith(prefix) and n.endswith(suffix) for n in names), 'CATALOG_SCOPE')
            require(len(set(names)) == len(names), 'CATALOG_DUPLICATE')
            return names
        except BaseException:
            self._fail('CATALOG_UNCONFIRMED')


def require_live_session(session):
    require(type(session) is PublicationSession, 'QUALIFIED_LIVE_PORT_MISSING')
    try:
        require(session.config is not None and session.owner is not None, 'CONFIG_OR_OWNER_UNATTESTED')
        session._live(session.deadline())
        return session
    except BaseException:
        session._fail('LIVE_SESSION_UNAVAILABLE')
