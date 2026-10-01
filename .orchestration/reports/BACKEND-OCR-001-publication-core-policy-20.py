"""UNAPPLIED r2+r3 deterministic model. No execution/transport/clock imports.

Every Effect is inert data. ADMIT models a qualified owner-local linearization;
it neither executes a native call nor proves a physical lock was held. Inputs
are trusted-owner observations AFTER wire authentication/schema validation.
Synthetic qualification is explicitly labeled, never deployment availability.
"""
from dataclasses import dataclass, asdict, is_dataclass
from enum import Enum
import base64
import hashlib
import json
import re

SECOND = 1_000_000_000
U63 = (1 << 63) - 1
REQUIRED_QUALIFICATIONS = frozenset({
    'owner_guardian', 'native_admission', 'transport', 'prepared_stores',
    'both_bridge_directions', 'helper_isolation', 'migration_no_spawn',
    'gateway_no_spawn', 'credential_locality', 'server_visibility',
    'relay_pid1', 'no_restart_no_autoremove', 'windows_terminal_store',
    'daemon_exact_absence', 'source_profile',
})


class PolicyError(RuntimeError):
    def __init__(self, code):
        self.code = code
        super().__init__(code)


class Role(str, Enum):
    H = 'H'
    W = 'W'
    R = 'R'
    P = 'P'
    M = 'M'
    G = 'G'
    F = 'F'
    GUARDIAN = 'GUARDIAN'


class Phase(str, Enum):
    HOST_PREPARE = 'HOST_PREPARE'
    CONTAINER_STARTED = 'CONTAINER_STARTED'
    ENROLLED = 'ENROLLED'
    SETUP = 'SETUP'
    PRODUCTIVE = 'PRODUCTIVE'
    TEARDOWN = 'TEARDOWN'
    EVIDENCE = 'EVIDENCE'
    CLOSED = 'CLOSED'
    QUARANTINED = 'QUARANTINED'


class DBState(str, Enum):
    NEW = 'NEW'
    ATTESTED = 'ATTESTED'
    ABSENT = 'ABSENT'
    CREATED_UNTAGGED = 'CREATED_UNTAGGED'
    OWNED = 'OWNED'
    MIGRATING = 'MIGRATING'
    MIGRATED = 'MIGRATED'
    FENCED = 'FENCED'
    DROPPED = 'DROPPED'
    RELEASED = 'RELEASED'


class MigrationState(str, Enum):
    NONE = 'NONE'
    BINDING = 'BINDING'
    REGISTERED = 'REGISTERED'
    CONSUMED = 'CONSUMED'
    CHILD_READY = 'CHILD_READY'
    RUNNING = 'RUNNING'
    RESULT_OBSERVED = 'RESULT_OBSERVED'
    CHILD_REAPED = 'CHILD_REAPED'
    GATEWAY_EXITED = 'GATEWAY_EXITED'
    VERIFIED = 'VERIFIED'
    UNCERTAIN = 'UNCERTAIN'


class RetirementState(str, Enum):
    NONE = 'NONE'
    PREPARING = 'PREPARING'
    OFFERED = 'OFFERED'
    COMMIT_SENT = 'COMMIT_SENT'
    EXPECT_EXIT = 'EXPECT_EXIT'
    HOST_TERMINAL = 'HOST_TERMINAL'
    FINALIZING = 'FINALIZING'
    CLOSED = 'CLOSED'
    UNCERTAIN = 'UNCERTAIN'


class Kind(str, Enum):
    TICK = 'TICK'
    REVOKE = 'REVOKE'
    EFFECTIVE_REVOKE = 'EFFECTIVE_REVOKE'
    OWNER_LOST = 'OWNER_LOST'
    BIND = 'BIND'
    PREPARE = 'PREPARE'
    ENROLL_RUNTIME = 'ENROLL_RUNTIME'
    PHASE = 'PHASE'
    OPEN_CHILD = 'OPEN_CHILD'
    CHILD_BOUND = 'CHILD_BOUND'
    PUBLISH = 'PUBLISH'
    CONSUME = 'CONSUME'
    NAMES = 'NAMES'
    REQUEST = 'REQUEST'
    PUBLICATION = 'PUBLICATION'
    ADMIT = 'ADMIT'
    COMPLETE = 'COMPLETE'
    ENGINE_OPEN = 'ENGINE_OPEN'
    ENGINE_DISPOSED = 'ENGINE_DISPOSED'
    MIGRATION_BIND = 'MIGRATION_BIND'
    MIGRATION_REGISTERED = 'MIGRATION_REGISTERED'
    GATEWAY_CONSUMED = 'GATEWAY_CONSUMED'
    MIGRATION_CHILD = 'MIGRATION_CHILD'
    CHILD_READY = 'CHILD_READY'
    INPUT_ACCEPTED = 'INPUT_ACCEPTED'
    CHILD_RESULT = 'CHILD_RESULT'
    CHILD_REAPED = 'CHILD_REAPED'
    GATEWAY_EXITED = 'GATEWAY_EXITED'
    CLI_REAPED = 'CLI_REAPED'
    SERVER_QUIESCENT = 'SERVER_QUIESCENT'
    MIGRATION_FINISH = 'MIGRATION_FINISH'
    RESULT_SET = 'RESULT_SET'
    CHILD_EXIT = 'CHILD_EXIT'
    RETIRE_PREPARE = 'RETIRE_PREPARE'
    OFFER_SENT = 'OFFER_SENT'
    RETIRE_ACCEPT = 'RETIRE_ACCEPT'
    COMMIT_SENT = 'COMMIT_SENT'
    RETIRE_COMMIT_ACK = 'RETIRE_COMMIT_ACK'
    TLS_CLOSE_NOTIFY = 'TLS_CLOSE_NOTIFY'
    TLS_SHUTDOWN = 'TLS_SHUTDOWN'
    TLS_EOF = 'TLS_EOF'
    NATURAL_STOP = 'NATURAL_STOP'
    TERMINAL_RECORD = 'TERMINAL_RECORD'
    ABSENCE = 'ABSENCE'
    CLOSE = 'CLOSE'
    UNEXPECTED_FRAME = 'UNEXPECTED_FRAME'


class EffectKind(str, Enum):
    PUBLISH = 'PUBLISH'
    DISPATCH = 'DISPATCH'
    REGISTER = 'REGISTER'
    INPUT = 'INPUT'
    ACK = 'ACK'
    RESULT = 'RESULT'
    OFFER = 'OFFER'
    COMMIT = 'COMMIT'
    OBSERVE = 'OBSERVE'
    CLOSED = 'CLOSED'


def _plain(value):
    if isinstance(value, Enum):
        return value.value
    if is_dataclass(value):
        return {k: _plain(v) for k, v in asdict(value).items()}
    if type(value) is dict:
        return {k: _plain(v) for k, v in value.items()}
    if type(value) in (list, tuple):
        return [_plain(v) for v in value]
    if value is None or type(value) in (str, int, bool):
        return value
    raise PolicyError('BAD_FRAME')


def canonical(value):
    return json.dumps(_plain(value), sort_keys=True, separators=(',', ':'),
                      ensure_ascii=True, allow_nan=False).encode('ascii')


def hashed(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def _hash(value):
    return type(value) is str and re.fullmatch('[0-9a-f]{64}', value) is not None


def _id(value):
    return type(value) is str and re.fullmatch('[A-Za-z0-9_-]{1,96}', value) is not None


def _nonce(value):
    return type(value) is str and re.fullmatch('[0-9a-f]{32}', value) is not None


def _name(value):
    return type(value) is str and value not in ('.', '..') and re.fullmatch('[A-Za-z0-9_.-]{1,96}', value) is not None


def _uint(value):
    return type(value) is int and 0 <= value <= U63


@dataclass(frozen=True)
class Qualification:
    certificate: str
    predicates: frozenset
    synthetic: bool


@dataclass(frozen=True)
class Binding:
    run: str
    controller: str
    approval: str
    config: str
    source: str
    qualification: str


@dataclass(frozen=True)
class Container:
    id: str
    image: str
    nonce: str


@dataclass(frozen=True)
class Identity:
    name: str
    nonce: str
    server: str
    role: str


@dataclass(frozen=True)
class Owned:
    name: str
    oid: int
    owner: str
    nonce: str
    server: str


@dataclass(frozen=True)
class Peer:
    pid: int
    start_ticks: int
    pid_namespace: str
    container_id: str


@dataclass(frozen=True)
class Ref:
    lane: str
    seq: int
    digest: str


@dataclass(frozen=True)
class Approval:
    binding: Binding
    container: Container
    database: Identity
    command_plan: str
    migration_code: str
    migration_profile: str
    gateway_profile: str
    runtime_id: str
    pytest_id: str
    host_channel: str
    runtime_channel: str
    pytest_channel: str
    runtime_peer: Peer
    start_generation: str
    windows_endpoint: str
    linux_endpoint: str
    required_linux_names: tuple
    expected_node: str
    retirement_nonce: str


@dataclass(frozen=True)
class Authority:
    lock_acquired: bool
    host_alive: bool
    guardian_alive: bool
    lease_held: bool
    owned: Owned | None


@dataclass(frozen=True)
class Quiescence:
    owned: Owned
    sampled_ns: int
    fresh_snapshot: bool
    full_visibility: bool
    sessions: int
    prepared: int
    lease_held: bool
    datallowconn: bool


@dataclass(frozen=True)
class PublicationProof:
    ticket: int
    record_sha256: str
    producer_endpoint: str
    consumer_endpoint: str
    producer_completed: bool
    consumer_validated: bool
    producer_reaped: bool
    consumer_reaped: bool
    separate_processes: bool
    sequential: bool


@dataclass(frozen=True)
class ProcessProof:
    peer: Peer
    parent: str
    retained: bool
    direct_child: bool
    profile: str
    nonce_hash: str


@dataclass(frozen=True)
class Activity:
    work: int
    registrations: int
    alive_children: int
    alive_helpers: int
    partial_frames: int
    queued_publications: int
    unmatched_results: int
    unacked_events: int


@dataclass(frozen=True)
class Event:
    kind: Kind
    actor: Role
    channel: str
    data: dict


@dataclass(frozen=True)
class Effect:
    kind: EffectKind
    operation: str
    ticket: int
    deadline_ns: int
    payload: bytes               # inert canonical data, never executable code


class Model:
    def __init__(self, qualification, approval, now_ns=0):
        if (type(qualification) is not Qualification or not _hash(qualification.certificate)
                or type(qualification.predicates) is not frozenset
                or qualification.predicates != REQUIRED_QUALIFICATIONS
                or type(qualification.synthetic) is not bool):
            raise PolicyError('AUTH')
        if type(approval) is not Approval or not _uint(now_ns) or now_ns + 600 * SECOND > U63:
            raise PolicyError('BAD_FRAME')
        b, c, d = approval.binding, approval.container, approval.database
        if (type(b) is not Binding or not _id(b.run) or not _id(b.controller)
                or not all(_hash(x) for x in (b.approval, b.config, b.source, b.qualification,
                    approval.command_plan, approval.migration_code, approval.migration_profile,
                    approval.gateway_profile)) or b.qualification != qualification.certificate
                or type(c) is not Container or not _hash(c.id) or not _nonce(c.nonce)
                or type(c.image) is not str or not c.image.startswith('sha256:') or not _hash(c.image[7:])
                or type(d) is not Identity or not _name(d.name) or not _nonce(d.nonce)
                or not all(type(s) is str and 0 < len(s) <= 512 and s.isascii() and '\x00' not in s
                    for s in (d.server, d.role, approval.start_generation, approval.expected_node))
                or not all(_id(s) for s in (approval.runtime_id, approval.pytest_id, approval.host_channel,
                    approval.runtime_channel, approval.pytest_channel, approval.windows_endpoint, approval.linux_endpoint))
                or approval.windows_endpoint == approval.linux_endpoint
                or not _nonce(approval.retirement_nonce)
                or type(approval.required_linux_names) is not tuple
                or not 1 <= len(approval.required_linux_names) <= 128
                or not all(_name(n) for n in approval.required_linux_names)
                or len(set(approval.required_linux_names)) != len(approval.required_linux_names)):
            raise PolicyError('AUTH')
        self.approval, self.qualification = approval, qualification
        self.now_ns, self.absolute_end = now_ns, now_ns + 600 * SECOND
        self.phase_end = min(now_ns + 120 * SECOND, self.absolute_end)
        self.phase, self.db = Phase.HOST_PREPARE, DBState.NEW
        self.migration, self.retirement = MigrationState.NONE, RetirementState.NONE
        self.revoke_requested = self.effectively_revoked = False
        self.requested_at = self.effective_at = None
        self.reason = None
        self.bound, self.prepared = set(), set()
        self.runtime_enrolled = self.child_open = self.child_bound = self.child_reaped = False
        self.child_peer = None
        self.container_created = self.container_started = False
        self.lease = False
        self.owned = None
        self.engine_open = self.engine_disposed = self.writers_stopped = False
        self.absent = False
        self.pending = None
        self.ticket = 0
        self.references = set()
        self.catalog, self.helper_history, self.db_history = {}, [], []
        self.m = None
        self.result_verified = False
        self.retire_end = self.stage_end = self.shutdown_end = None
        self.retire_fulfilled = False
        self.offer = self.offer_ref = self.plan = self.plan_hash = self.commit_ref = self.accept_ref = None
        self.tls_order = 0
        self.natural_stop = False
        self.terminal_record = self.remove_record = self.complete_record = None
        self.rm_issued = self.rm_ack = self.absence_confirmed = False

    def snapshot(self):
        return dict(phase=self.phase.value, db=self.db.value, migration=self.migration.value,
            retirement=self.retirement.value, revoke_requested=self.revoke_requested,
            effectively_revoked=self.effectively_revoked, requested_at=self.requested_at,
            effective_at=self.effective_at, reason=self.reason, phase_end=self.phase_end,
            absolute_end=self.absolute_end, pending=None if self.pending is None else self.pending['op'],
            rm_issued=self.rm_issued, synthetic=self.qualification.synthetic, physical_proof=False)

    def _fail(self, code):
        if self.phase != Phase.CLOSED:
            if not self.revoke_requested:
                self.requested_at = self.now_ns
            self.revoke_requested, self.reason = True, code
            if self.migration not in (MigrationState.NONE, MigrationState.VERIFIED):
                self.migration = MigrationState.UNCERTAIN
            if self.retirement not in (RetirementState.NONE, RetirementState.CLOSED):
                self.retirement = RetirementState.UNCERTAIN
        raise PolicyError(code)

    def _require(self, value, code='STATE'):
        if not value:
            self._fail(code)

    def _fields(self, data, *names):
        self._require(type(data) is dict and set(data) == set(names), 'BAD_FRAME')

    def _effect(self, kind, operation, payload, deadline=None):
        return Effect(kind, operation, self.ticket, self.phase_end if deadline is None else deadline, canonical(payload))

    def _peer(self, peer):
        self._require(type(peer) is Peer and _uint(peer.pid) and peer.pid > 0
            and _uint(peer.start_ticks) and type(peer.pid_namespace) is str
            and peer.pid_namespace == self.approval.runtime_peer.pid_namespace
            and peer.container_id == self.approval.container.id, 'AUTH')

    def _ref(self, ref):
        self._require(type(ref) is Ref and ref.lane in ('work', 'control', 'event')
                      and _uint(ref.seq) and ref.seq > 0 and _hash(ref.digest), 'BAD_FRAME')

    def _authority(self, proof, db=False):
        self._require(type(proof) is Authority and proof.lock_acquired is True
            and proof.host_alive is True and proof.guardian_alive is True
            and not self.revoke_requested and not self.effectively_revoked, 'OWNER_LOST')
        if db and self.owned is not None:
            self._require(proof.lease_held is True and self.lease and proof.owned == self.owned, 'DB_UNCERTAIN')

    def _quiescent(self, proof, since, fenced=False):
        self._require(type(proof) is Quiescence and proof.owned == self.owned
            and _uint(proof.sampled_ns) and since <= proof.sampled_ns <= self.now_ns
            and proof.fresh_snapshot is True and proof.full_visibility is True
            and type(proof.sessions) is int and proof.sessions == 0
            and type(proof.prepared) is int and proof.prepared == 0
            and proof.lease_held is True and self.lease
            and type(proof.datallowconn) is bool
            and (not fenced or proof.datallowconn is False), 'DB_UNCERTAIN')

    def _live_scope(self, actor):
        self._require(actor in self.bound, 'AUTH')
        allowed = {Role.W: {Phase.HOST_PREPARE, Phase.EVIDENCE},
                   Role.R: {Phase.SETUP, Phase.PRODUCTIVE, Phase.TEARDOWN},
                   Role.P: {Phase.SETUP, Phase.PRODUCTIVE, Phase.TEARDOWN}}
        self._require(self.phase in allowed.get(actor, set()), 'ROLE')
        self._require(self.retirement == RetirementState.NONE, 'STATE')

    def _start(self, op, args, requester, deadline=None, intent=True):
        self._require(self.pending is None, 'LIMIT')
        self.ticket += 1
        end = min(self.now_ns + 15 * SECOND, self.phase_end, self.absolute_end)
        if deadline is not None:
            end = min(end, deadline)
        self.pending = dict(ticket=self.ticket, op=op, args=args, requester=requester,
                            started=self.now_ns, deadline=end, stage='INTENT', record=None)
        if not intent:
            self.pending['stage'] = 'BINDING'
            return (self._effect(EffectKind.REGISTER, 'ALLOCATE_MIGRATION', {}, end),)
        return self._intent(args)

    def _intent(self, payload):
        raw = canonical(payload)
        self._require(len(raw) <= 16000, 'LIMIT')
        p = self.pending
        envelope = dict(version=18, capability='PROCESS_INTERRUPTION', run=self.approval.binding.run,
            operation='op-' + str(p['ticket']), sequence=p['ticket'], kind='INTENT',
            approval_sha256=self.approval.binding.approval, payload_length=len(raw),
            payload_sha256=hashlib.sha256(raw).hexdigest(), payload_base64=base64.b64encode(raw).decode('ascii'))
        self._require(len(canonical(envelope)) <= 32768, 'LIMIT')
        p['record'], p['stage'] = hashed(envelope), 'INTENT'
        return (self._effect(EffectKind.PUBLISH, p['op'], envelope, p['deadline']),)

    def step(self, event, now_ns):
        if not _uint(now_ns) or now_ns < self.now_ns:
            self._fail('EXPIRED')
        self.now_ns = now_ns
        self._require(type(event) is Event and type(event.kind) is Kind and type(event.actor) is Role, 'BAD_FRAME')
        if self.phase == Phase.CLOSED:
            raise PolicyError('STATE')
        expected_channel = (self.approval.runtime_channel if event.actor in (Role.R, Role.G, Role.M)
                            else self.approval.pytest_channel if event.actor == Role.P else self.approval.host_channel)
        self._require(event.channel == expected_channel, 'AUTH')
        k, actor, d = event.kind, event.actor, event.data
        if k in (Kind.REVOKE, Kind.OWNER_LOST):
            self._require(actor in (Role.H, Role.W, Role.R, Role.P, Role.GUARDIAN), 'ROLE')
            self._fields(d, 'reason')
            self._require(d['reason'] in ('OWNER_LOST', 'EXPIRED', 'IO_UNCERTAIN', 'DB_UNCERTAIN',
                'CHILD_UNCERTAIN', 'REVOKED', 'BAD_FRAME', 'AUTH', 'REPLAY', 'ROLE', 'STATE', 'LIMIT'), 'BAD_FRAME')
            if not self.revoke_requested:
                self.requested_at = now_ns
            self.revoke_requested, self.reason = True, d['reason']
            return ()
        if k == Kind.EFFECTIVE_REVOKE:
            self._require(actor == Role.H, 'ROLE')
            self._fields(d, 'lock_acquired')
            self._require(self.revoke_requested and d['lock_acquired'] is True, 'STATE')
            self.effectively_revoked, self.effective_at, self.phase = True, now_ns, Phase.QUARANTINED
            return ()
        if self.revoke_requested or self.effectively_revoked:
            raise PolicyError('REVOKED')
        deadlines = [self.phase_end, self.absolute_end]
        if self.pending is not None:
            deadlines.append(self.pending['deadline'])
        if self.retire_end is not None and not self.retire_fulfilled:
            deadlines.append(self.retire_end)
        if self.stage_end is not None:
            deadlines.append(self.stage_end)
        if self.shutdown_end is not None and not self.retire_fulfilled:
            deadlines.append(self.shutdown_end)
        self._require(now_ns < min(deadlines), 'EXPIRED')
        if self.retirement in (RetirementState.EXPECT_EXIT, RetirementState.HOST_TERMINAL, RetirementState.FINALIZING):
            self._require(actor not in (Role.R, Role.P), 'STATE')
        return self._step(k, actor, d)
