"""Single actor for CLOSED private registration and conservative owned teardown."""
from __future__ import annotations

import time
import uuid
from dataclasses import dataclass

from . import launch_plan
from .startup_channel import (StartupRejected, canonical_digest, encode_frame,
                              make_context, verify_ack)


@dataclass(frozen=True)
class StartupResult:
    status: str
    subreason: str
    registered: tuple[str, ...] = ()


# Strong references are intentional. UNKNOWN never lets Python GC release a root.
_RECOVERY_SESSIONS: list[object] = []


class Coordinator:
    def __init__(self, *, verifier, owner, channels, clock=time.monotonic):
        self.verifier, self.owner, self.channels, self.clock = verifier, owner, channels, clock
        self.lease = None
        self.endpoints = []
        self.children = []
        self.registered = []
        self.inactive = True
        self.terminal = False
        self.epoch_started = False

    def run(self, evidence) -> StartupResult:
        if self.terminal or self.lease is not None:
            raise StartupRejected("COORDINATOR_REUSE")
        try:
            verified = self.verifier.verify_installed_current(evidence)
            self.lease = self.owner.open_existing_root(verified)
            verified = self.verifier.revalidate_locked_current(self.lease)
            plans = launch_plan.fixed_A_M(verified)
            epoch = self.lease.commit_epoch()
            self.epoch_started = True
            launch_id = str(uuid.uuid4())
            self.lease.persist_launch_intent(launch_id)
            # Prepare both endpoints and both suspended, job-owned children first.
            for plan in plans:
                endpoint = self.channels.create(plan.role)
                self.endpoints.append(endpoint)
                child = self.lease.create_suspended(plan, endpoint.name)
                self.children.append(child)
                self.lease.register_child(child)
            handshake_deadline = self.clock() + 5.0
            for child in self.children:
                self.lease.resume(child)
            for endpoint, child in zip(self.endpoints, self.children, strict=True):
                endpoint.authenticate_child(child, handshake_deadline)
                registration = canonical_digest({
                    "root_id": verified.root_id, "launch_id": launch_id, "epoch_u63": str(epoch),
                    "role": child.role, "pid": child.pid, "creation_id": child.creation_id,
                    "image_digest": child.image_digest, "component_digest": verified.component_digest,
                    "root_set_digest": self.lease.root_set_digest,
                })
                context = make_context(verified, root_id=verified.root_id, launch_id=launch_id,
                                       epoch=epoch, child=child,
                                       root_set_digest=self.lease.root_set_digest,
                                       registration_digest=registration)
                endpoint.write_frame(encode_frame(context), handshake_deadline)
                verify_ack(context, endpoint.read_frame(handshake_deadline, ack=True))
                self.registered.append(child.role)
            if self.clock() >= handshake_deadline:
                raise StartupRejected("HANDSHAKE_DEADLINE")
            for endpoint in self.endpoints:
                endpoint.assert_no_extra()
            return self._close("REGISTERED")
        except BaseException as exc:
            # No payload/locator/path is included in the public result.
            reason = str(exc) if isinstance(exc, StartupRejected) else type(exc).__name__
            reason = reason if reason.isascii() and len(reason) <= 64 and all(c.isalnum() or c == "_" for c in reason) else "STARTUP_REJECTED"
            if self.lease is None:
                self.terminal = True
                return StartupResult("STARTUP_REJECTED", reason)
            if not self.epoch_started:
                # A failed current-commit barrier (or uncertain epoch write)
                # must retain ownership without entering a child/session close
                # path. No epoch or child work is inferred from file presence.
                return self._unknown(reason)
            return self._close(reason)

    def _unknown(self, reason):
        self.terminal = True
        _RECOVERY_SESSIONS.append(self)
        try:
            self.lease.retain_recovery(reason)
        except BaseException:
            # The actor itself remains retained even if native keeper transfer
            # is uncertain. Do not enter a second cleanup cycle.
            pass
        return StartupResult("RECOVERY_REQUIRED", reason, tuple(self.registered))

    def _close(self, reason):
        self.inactive = True
        deadline = self.clock() + 10.0
        try:
            # These operations revoke publications, never artifact protection.
            self.lease.revoke()
            for endpoint in self.endpoints:
                endpoint.revoke()
            io_drained = True
            workers_quiesced = True
            for endpoint in self.endpoints:
                drain = endpoint.close_and_drain(deadline)
                io_drained = drain.io_drained and io_drained
                workers_quiesced = drain.workers_quiesced and workers_quiesced
            completion = self.lease.observe_completion(deadline)
            if not (io_drained and workers_quiesced and completion.owned_exit
                    and completion.descendants_exit and completion.io_drained
                    and completion.workers_quiesced):
                return self._unknown("OWNED_COMPLETION_UNKNOWN")
            if not completion.finalizers_quiesced:
                # Copy the closed record and raw retained handles to native
                # storage. Only the host, after Py_FinalizeEx, can finish this
                # branch. No Python callback or early root release is allowed.
                outcome = 0 if reason == "REGISTERED" and set(self.registered) == {"A", "M"} else 75
                self.lease.prepare_native_tail(outcome_exit_code=outcome)
                self.terminal = True
                return StartupResult("NATIVE_FINALIZATION_PENDING", reason, tuple(self.registered))
            # CLOSED is a session record. It is not a claim that B has exited.
            self.lease.mark_closed()
            self.lease.release_child_only()
            self.lease.release_root_last()
            self.terminal = True
            if reason == "REGISTERED" and set(self.registered) == {"A", "M"}:
                return StartupResult("CLOSED_STARTUP_REGISTERED_AND_EXITED", "CLOSED", tuple(self.registered))
            return StartupResult("STARTUP_REJECTED", reason, tuple(self.registered))
        except BaseException:
            return self._unknown("CLEANUP_OR_DURABILITY_UNKNOWN")
