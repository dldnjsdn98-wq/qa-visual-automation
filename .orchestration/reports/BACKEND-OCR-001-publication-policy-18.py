"""UNAPPLIED process-interruption publication protocol. Pure; no I/O imports.

Requests are values, not calls. Parent supplies separately qualified, nonblocking
ports and authenticates completions by retained helper/channel ownership.
No value returned here substitutes for DB/container identity, lease or fencing.
"""
from dataclasses import dataclass
from enum import Enum
import base64
import hashlib
import json
import math
import re

MAX_RECORD = 32768
HELPER_CAPABILITIES = frozenset({"evidence_io"})


class Capability(str, Enum):
    PROCESS_INTERRUPTION = "PROCESS_INTERRUPTION"
    HOST_CRASH = "HOST_CRASH"


class Status(str, Enum):
    PUBLISHED = "PUBLISHED_PROCESS_SCOPE"
    VALIDATED = "VALIDATED_PROCESS_SCOPE"
    COLLISION = "COLLISION"
    UNSUPPORTED = "UNSUPPORTED"
    UNCERTAIN = "UNCERTAIN"


class Unavailable(ValueError):
    pass


class ProtocolError(RuntimeError):
    pass


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def token(value):
    return isinstance(value, str) and re.fullmatch(r"[a-zA-Z0-9_-]{1,96}", value) is not None


def sha(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def instant(value):
    return type(value) in (int, float) and math.isfinite(value) and value >= 0


@dataclass(frozen=True)
class Endpoint:
    name: str
    backend: str                 # windows or linux; not inferred from path
    store_identity: str          # exact qualified root identity, not a drive letter
    volume_identity: str
    rights_identity: str


@dataclass(frozen=True)
class Qualification:
    capability: Capability
    approval_sha256: str
    adapter_sha256: str
    bridge_identity: str
    ipc_identity: str
    qualification_sha256: str
    endpoints: tuple
    anchor_name: str
    anchor_bytes: bytes
    anchor_sha256: str

    def validate(self):
        if self.capability != Capability.PROCESS_INTERRUPTION:
            raise Unavailable("stronger durability unsupported")
        if not all(sha(x) for x in (self.approval_sha256, self.adapter_sha256,
                                   self.qualification_sha256, self.anchor_sha256)):
            raise Unavailable("missing exact qualification identities")
        if not all(isinstance(x, str) and 0 < len(x) <= 512
                   for x in (self.bridge_identity, self.ipc_identity)):
            raise Unavailable("unknown bridge or live IPC")
        if type(self.endpoints) is not tuple or len(self.endpoints) != 2:
            raise Unavailable("both endpoints required")
        if not all(isinstance(e, Endpoint) for e in self.endpoints):
            raise Unavailable("invalid endpoint")
        if {e.backend for e in self.endpoints} != {"windows", "linux"}:
            raise Unavailable("both backend qualifications required")
        if len({e.name for e in self.endpoints}) != 2:
            raise Unavailable("endpoint identities overlap")
        for e in self.endpoints:
            if not token(e.name) or not all(isinstance(x, str) and 0 < len(x) <= 512
                    for x in (e.store_identity, e.volume_identity, e.rights_identity)):
                raise Unavailable("unknown store/volume/rights")
        if not token(self.anchor_name) or type(self.anchor_bytes) is not bytes:
            raise Unavailable("missing preprovisioned anchor")
        if not 0 < len(self.anchor_bytes) <= MAX_RECORD or digest(self.anchor_bytes) != self.anchor_sha256:
            raise Unavailable("anchor identity mismatch")


@dataclass(frozen=True)
class Record:
    run: str
    operation: str
    sequence: int
    kind: str
    approval_sha256: str
    payload: bytes

    def encode(self):
        if not all(token(x) for x in (self.run, self.operation, self.kind)):
            raise ProtocolError("invalid record identity")
        if type(self.sequence) is not int or not 1 <= self.sequence <= 1000000:
            raise ProtocolError("invalid sequence")
        if not sha(self.approval_sha256) or type(self.payload) is not bytes or len(self.payload) > 16000:
            raise ProtocolError("invalid payload/approval")
        raw = json.dumps(dict(version=18, capability=Capability.PROCESS_INTERRUPTION.value,
            run=self.run, operation=self.operation, sequence=self.sequence, kind=self.kind,
            approval_sha256=self.approval_sha256, payload_length=len(self.payload),
            payload_sha256=digest(self.payload),
            payload_base64=base64.b64encode(self.payload).decode("ascii")),
            sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("ascii")
        if len(raw) > MAX_RECORD:
            raise ProtocolError("oversized record")
        return raw


@dataclass(frozen=True)
class Request:
    controller: str
    run: str
    ticket: int
    action: str                  # PREPARE, PUBLISH, CONSUME only
    endpoint: str
    name: str
    raw: bytes
    sha256: str
    deadline: float              # controller clock only; helper cannot renew it
    capabilities: frozenset = HELPER_CAPABILITIES


@dataclass(frozen=True)
class Completion:
    request: Request
    status: Status
    raw: bytes = b""
    file_identity: str | None = None
    error_type: str | None = None


@dataclass(frozen=True)
class Grant:
    controller: str
    run: str
    operation: str
    sequence: int
    record_sha256: str
    deadline: float


class DispatchGate:
    """Not transferable authority. Executor invokes at its actual call boundary.

    Qualified parent port must serialize consume_once plus call admission with
    revocation. A queued callback/receipt alone never permits an external call.
    """
    def __init__(self, owner, record):
        self.owner, self.record = owner, record
        self.used = False

    def consume_once(self, now):
        owner = self.owner
        owner._check(now)
        if self.used or owner.state != "ARMED" or owner.record is not self.record:
            owner.revoke("REUSED_OR_STALE_DISPATCH")
            raise ProtocolError("dispatch unavailable")
        self.used = True
        owner.state = "ISSUED"
        r = self.record
        return Grant(owner.controller, owner.run, r.operation, r.sequence,
                     digest(r.encode()), owner.deadline)

    def uncertain(self):
        self.owner.revoke("MUTATION_OUTCOME_UNKNOWN")


class Controller:
    """Single owner/event loop. Never waits, polls, imports I/O or dispatches work.

    Parent must feed controller-clock times and call revoke on channel/helper loss.
    Bootstrap anchor is provisioned under prior approval, not by this controller.
    """
    def __init__(self, qualification, run, controller, phase_deadline, absolute_deadline):
        qualification.validate()
        if not token(run) or not token(controller) or not all(
                instant(x) for x in (phase_deadline, absolute_deadline)):
            raise Unavailable("invalid run/controller/deadline")
        self.qualification = qualification
        self.run, self.controller = run, controller
        self.limit = min(phase_deadline, absolute_deadline)
        self.state = "NEW"
        self.reason = None
        self.deadline = self.limit
        self.last_now = 0
        self.sequence = 0
        self.ticket = 0
        self.pending = {}
        self.issued_tickets = set()
        self.exited_tickets = set()
        self.record = None
        self.consumer = None
        self.prepared = set()

    @property
    def cleanup_status(self):
        return "CONFIRMED" if self.issued_tickets <= self.exited_tickets else "UNCONFIRMED"

    def note_helper_exit(self, ticket):
        # Parent supplies positive retained-process exit/reap proof, not an IPC claim.
        if ticket not in self.issued_tickets:
            raise ProtocolError("unknown helper ownership")
        self.exited_tickets.add(ticket)

    def revoke(self, reason):
        self.state = "REVOKED"
        self.reason = reason if token(reason) else "UNSPECIFIED"
        self.pending.clear()

    def _check(self, now):
        if self.state == "REVOKED":
            raise ProtocolError("controller revoked")
        if not instant(now) or now < self.last_now:
            self.revoke("INVALID_CLOCK")
            raise ProtocolError("invalid controller clock")
        self.last_now = now
        if now >= min(self.deadline, self.limit):
            self.revoke("TIMEOUT")
            raise ProtocolError("deadline expired")

    def tick(self, now):
        self._check(now)

    def _request(self, action, endpoint, name, raw):
        self.ticket += 1
        request = Request(self.controller, self.run, self.ticket, action, endpoint,
                          name, raw, digest(raw), self.deadline)
        self.pending[request.ticket] = request
        self.issued_tickets.add(request.ticket)
        return request

    def bootstrap(self, now, endpoints=None):
        self._check(now)
        if self.state not in {"NEW", "IDLE"}:
            self.revoke("REPEATED_BOOTSTRAP")
            raise ProtocolError("bootstrap cannot replay")
        q = self.qualification
        if endpoints is None:
            endpoints = tuple(e.name for e in q.endpoints if e.backend == "windows")
        if (type(endpoints) is not tuple or not endpoints or not all(token(x) for x in endpoints)
                or len(set(endpoints)) != len(endpoints)
                or not set(endpoints) <= {e.name for e in q.endpoints}
                or set(endpoints) & self.prepared):
            self.revoke("INVALID_ENROLLMENT")
            raise ProtocolError("endpoint must enroll exactly once")
        self.deadline = min(now + 15, self.limit)
        self.state = "PREPARING"
        return tuple(self._request("PREPARE", name, q.anchor_name, q.anchor_bytes)
                     for name in endpoints)

    def begin(self, record, producer, consumer, now):
        self._check(now)
        try:
            if self.state != "IDLE" or producer not in self.prepared or consumer not in self.prepared:
                raise ProtocolError("invalid state/direction")
            if record.run != self.run or record.approval_sha256 != self.qualification.approval_sha256:
                raise ProtocolError("foreign run/approval")
            if record.sequence != self.sequence + 1:
                raise ProtocolError("replayed or skipped sequence")
            raw = record.encode()
        except Exception:
            self.revoke("INVALID_RECORD")
            raise
        self.sequence = record.sequence
        self.record, self.consumer = record, consumer
        self.deadline = min(now + 15, self.limit)
        self.state = "PUBLISHING"
        name = "r-" + digest(raw)  # full envelope binds run/op/seq; no caller path
        return self._request("PUBLISH", producer, name, raw)

    def accept(self, completion, now):
        if self.state == "REVOKED":
            return None          # late publication cannot resurrect authority
        self._check(now)
        if (type(completion) is not Completion or type(completion.request) is not Request
                or not isinstance(completion.status, Status)):
            self.revoke("INVALID_COMPLETION")
            raise ProtocolError("invalid completion")
        received = completion.request
        if (type(received.ticket) is not int or received.ticket < 1
                or not all(token(x) for x in (received.controller, received.run,
                    received.action, received.endpoint, received.name))
                or type(received.raw) is not bytes or not 0 < len(received.raw) <= MAX_RECORD
                or not sha(received.sha256) or not instant(received.deadline)
                or received.capabilities != HELPER_CAPABILITIES
                or type(completion.raw) is not bytes or len(completion.raw) > MAX_RECORD):
            self.revoke("INVALID_COMPLETION")
            raise ProtocolError("invalid completion fields")
        request = self.pending.get(completion.request.ticket)
        expected = Status.PUBLISHED if self.state == "PUBLISHING" else Status.VALIDATED
        if request != completion.request or completion.status != expected or completion.error_type is not None or (
                completion.raw != request.raw if request is not None else True) or (
                not isinstance(completion.file_identity, str) or not 0 < len(completion.file_identity) <= 512):
            self.revoke("UNCONFIRMED_PUBLICATION")
            return None
        del self.pending[request.ticket]
        if self.state == "PREPARING":
            self.prepared.add(request.endpoint)
            if not self.pending:
                self.state, self.deadline = "IDLE", self.limit
        elif self.state == "PUBLISHING":
            self.state = "CONSUMING"
            return self._request("CONSUME", self.consumer, request.name, request.raw)
        elif self.state == "CONSUMING":
            self.state = "READY"
        else:
            self.revoke("UNEXPECTED_COMPLETION")
        return None

    def dispatch(self, now):
        self._check(now)
        if self.state != "READY":
            self.revoke("AUTHORITY_NOT_READY")
            raise ProtocolError("publication authority unavailable")
        self.state = "ARMED"
        return DispatchGate(self, self.record)

    def take_authority(self, now):
        # Only for same-boundary synchronous dispatch, never queue this result.
        return self.dispatch(now).consume_once(now)

    def settle(self, acknowledged, now):
        self._check(now)
        if self.state != "ISSUED" or acknowledged is not True:
            self.revoke("MUTATION_OUTCOME_UNKNOWN")
            return
        self.state, self.deadline = "IDLE", self.limit
