"""Sealed native host entry; generic Python cannot mint bootstrap evidence."""
from __future__ import annotations

import types

from .coordinator import Coordinator, StartupResult


def _native_evidence():
    # A built-in host module, never a filesystem module or CLI/environment input.
    import _qa_bootstrap
    if (_qa_bootstrap.__spec__ is None or _qa_bootstrap.__spec__.origin != "built-in"
            or not isinstance(_qa_bootstrap.get_evidence, types.BuiltinFunctionType)
            or not isinstance(_qa_bootstrap.consume_evidence, types.BuiltinFunctionType)):
        raise RuntimeError("NATIVE_EVIDENCE_ORIGIN")
    capsule = _qa_bootstrap.get_evidence()
    return _qa_bootstrap.consume_evidence(capsule)


def _production_services(evidence):
    from . import installed_verifier
    from .startup_channel import ChannelFactory
    from .windows_owner import WindowsOwner
    return Coordinator(verifier=installed_verifier, owner=WindowsOwner(evidence), channels=ChannelFactory())


def run_entry(resolve_evidence, services_factory) -> StartupResult:
    """The production callsite, injectable only by in-process source tests.

    No command-line/env selection or host input reaches these two callables.
    """
    evidence = resolve_evidence()
    role = evidence["role"]
    if role == "A":
        from .api_supervisor import main as api_entry
        return api_entry(evidence)
    if role == "PROVISION":
        from .provision_control import provision
        return provision(evidence)
    if role != "B":
        raise RuntimeError("HOST_ROLE")
    return services_factory(evidence).run(evidence)


def main() -> int:
    try:
        result = run_entry(_native_evidence, _production_services)
    except BaseException:
        return 70
    if result.status == "RECOVERY_REQUIRED":
        # No finalization/implicit handle release while owned completion is unknown.
        import _qa_bootstrap
        _qa_bootstrap.hold_recovery()
        return 75
    if result.status == "NATIVE_FINALIZATION_PENDING":
        # Private host sentinel. Native code finalizes Python, finishes the
        # staged journal/release plan, and only then chooses the process status.
        return 72
    return 0 if result.status in ("CLOSED_STARTUP_REGISTERED_AND_EXITED", "A_CLOSED", "PROVISIONED") else 75


if __name__ == "__main__":
    raise SystemExit(main())
