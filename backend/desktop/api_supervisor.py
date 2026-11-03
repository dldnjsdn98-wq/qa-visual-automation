"""A's private startup registry. This profile never imports or starts the HTTP app."""
from __future__ import annotations

import time
from dataclasses import dataclass
from types import MappingProxyType

from .coordinator import StartupResult
from .startup_channel import (StartupRejected, WindowsPipe, ack_for, decode_frame,
                              encode_frame)


@dataclass
class PrivateRegistry:
    context: object
    active: bool = True

    def revoke(self):
        self.active = False


_registry: PrivateRegistry | None = None
_recovery = []


def current_registry() -> PrivateRegistry | None:
    """Later service composition must check active on every use; no grant here."""
    return _registry if _registry is not None and _registry.active else None


def _connect(evidence):
    return WindowsPipe(evidence["pipe_name"], server=False,
                       b_handle=int(evidence["inherited_b_handle"]))


def run_receiver(evidence, connect, *, clock=time.monotonic) -> StartupResult:
    """Production receiver callsite with an in-process transport seam for tests."""
    global _registry
    if evidence["role"] != "A" or _registry is not None:
        raise StartupRejected("A_ENTRY_OR_REGISTRY_REUSE")
    endpoint = None
    registered = False
    status = "STARTUP_REJECTED"
    try:
        deadline = clock() + 5.0
        endpoint = connect(evidence)
        facts = endpoint.authenticate_server(evidence)
        context = decode_frame(endpoint.read_frame(deadline))
        if context["recipient"] != "A" or context["process_identity"] != facts["self"]:
            raise StartupRejected("A_RECIPIENT_BINDING")
        if facts["server"]["image_sha256"] != evidence["host_sha256"]:
            raise StartupRejected("B_IMAGE_BINDING")
        if clock() >= deadline:
            raise StartupRejected("HANDSHAKE_DEADLINE")
        # Values are closed scalars except the detached immutable process record.
        context["process_identity"] = MappingProxyType(dict(context["process_identity"]))
        _registry = PrivateRegistry(MappingProxyType(dict(context)))
        endpoint.write_frame(encode_frame(ack_for(context), ack=True), deadline, ack=True)
        registered = True
        endpoint.wait_for_revoke()
        status = "A_CLOSED"
    except Exception:
        status = "STARTUP_REJECTED"
    finally:
        if _registry is not None:
            _registry.revoke()
        if endpoint is not None:
            try:
                endpoint.revoke()
                drain = endpoint.close_and_drain(clock() + 10.0)
                complete = drain.io_drained and drain.workers_quiesced
            except Exception:
                complete = False
            if not complete:
                _recovery.append((endpoint, _registry))
                status = "RECOVERY_REQUIRED"
    return StartupResult(status, "CLOSED" if status == "A_CLOSED" else "A_STARTUP_OR_DRAIN", ("A",) if registered else ())


def main(evidence) -> StartupResult:
    return run_receiver(evidence, _connect)
