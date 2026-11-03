"""Source wiring only. No test is allowed to start B/A/M or touch a live root.

The crypto fixture uses public RFC8032 test-vector material, never release trust.
Missing TUF/crypto dependencies are hard failures if this suite is executed;
they must be reported NOT_RUN by the runner, never skipped as a successful run.
"""
from __future__ import annotations

import copy
import ctypes
import base64
import hashlib
import json
import socket
import struct
import subprocess
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from types import SimpleNamespace

import pytest

from backend.desktop import api_supervisor, bootstrap, coordinator, launch_plan, provision_control
from backend.desktop.startup_channel import (
    CONTEXT_KEYS, DrainResult, StartupRejected, ack_for, decode_frame, encode_frame,
    epoch_value, verify_ack, WindowsPipe,
)

ROOT_ID = "01020304-0506-0708-090a-0b0c0d0e0f10"
IDENTITY = {"pid": 42, "creation_id": "win32-filetime:0011223344556677"}
DIGEST = "a" * 64
SOCKET_CLASS_ALIAS = socket.socket
NATIVE_SOCKET_CLASS_ALIAS = socket.SocketType


@pytest.fixture(autouse=True)
def no_live_effects(monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError("REAL_PROCESS_NETWORK_OR_WIN32_EFFECT")
    active = True

    def deny_socket_effect(event, args):
        # Native aliases also emit these events before creating/connecting sockets.
        if active and event.startswith("socket."):
            forbidden()

    sys.addaudithook(deny_socket_effect)
    monkeypatch.setattr(subprocess, "Popen", forbidden)
    monkeypatch.setattr(subprocess, "run", forbidden)
    # Keep the class/aliases intact so a cold ssl import can define SSLSocket.
    monkeypatch.setattr(socket.socket, "__new__", staticmethod(forbidden))
    monkeypatch.setattr(ctypes, "WinDLL", forbidden, raising=False)
    try:
        yield
    finally:
        # Audit hooks cannot be removed; completed fixtures leave inert callbacks.
        active = False


def context():
    return dict(v=1, type="STARTUP_CONTEXT", profile="closed-startup/1",
                context_id="b" * 32, recipient="A", root_id=ROOT_ID, launch_id=ROOT_ID,
                epoch_u63="9223372036854775807", release_digest=DIGEST,
                component_digest=DIGEST, process_identity=dict(IDENTITY),
                registration_digest=DIGEST, root_set_digest=DIGEST,
                active_slot_digest=DIGEST, ipc_version=1, pending_schema=1,
                service_state="NOT_STARTED", renderer_state="UNAVAILABLE")


def raw_frame(body):
    return struct.pack("<I", len(body)) + body


def installation():
    specs = (("B_HOST", "bootstrap/b_host.exe"), ("M_RUNTIME", "electron.exe"),
             ("M_MAIN", "dist/main/index.cjs"), ("M_ADDON", "dist/native/qa_b_startup_peer.node"),
             ("RESOURCE", "dist/main/control-request-boundary.js"))
    return SimpleNamespace(installation_dir="C:/fixed-install", root_path="C:/fixed-control",
                           root_id=ROOT_ID, release_digest=DIGEST, component_digest=DIGEST,
                           active_slot_digest=DIGEST,
                           artifacts=tuple(SimpleNamespace(role=role, relative_path=path,
                                                           digest=DIGEST, length=1, lifetime="shared") for role, path in specs))


@dataclass
class Completion:
    owned_exit: bool = True
    descendants_exit: bool = True
    io_drained: bool = True
    workers_quiesced: bool = True
    finalizers_quiesced: bool = True


class Lease:
    root_set_digest = DIGEST

    def __init__(self, events, *, completion=None, flush_unknown=False, barrier_error=False,
                 cancel_at=None, cancel_type=KeyboardInterrupt):
        self.events = events
        self.verified = installation()
        self.completion = completion or Completion()
        self.flush_unknown = flush_unknown
        self.child_retained = self.self_retained = self.root_retained = True
        self.children = []
        self.current_commit = None
        self.barrier_error = barrier_error
        self.cancel_at, self.cancel_type = cancel_at, cancel_type

    def establish_current_commit(self, verified):
        assert verified is self.verified and self.root_retained
        self.events.append("qualified-native-current-barrier")
        if self.barrier_error:
            raise StartupRejected("CURRENT_NAMESPACE_BARRIER_UNKNOWN")
        self.current_commit = object()  # Explicit fake OS capability, not native qualification.

    def commit_epoch(self):
        if self.current_commit is None:
            raise StartupRejected("CURRENT_COMMIT_EVIDENCE_REQUIRED")
        self.current_commit = None
        self.events.append("consume-current-commit")
        if self.cancel_at == "epoch":
            self.events.append("epoch-write-submitted")
            raise self.cancel_type()
        self.events.append("epoch-flushed-readback")
        return (1 << 63) - 1

    def persist_launch_intent(self, launch_id):
        self.events.append("intent-flushed")

    def create_suspended(self, plan, pipe_name):
        child = SimpleNamespace(role=plan.role, pid=42 + len(self.children),
                                creation_id=IDENTITY["creation_id"], image_digest=plan.image_digest)
        self.children.append(child)
        self.events.append("suspend-job-" + plan.role)
        return child

    def register_child(self, child):
        self.events.append("register-flushed-" + child.role)

    def resume(self, child):
        assert "register-flushed-A" in self.events and "register-flushed-M" in self.events
        self.events.append("resume-" + child.role)

    def revoke(self):
        assert self.child_retained and self.self_retained and self.root_retained
        self.events.append("inactive-first")

    def observe_completion(self, deadline):
        assert self.child_retained and self.self_retained and self.root_retained
        for child in self.children:
            assert "drain-" + child.role in self.events
        self.events.append("owned-descendant-exit-and-quiescence")
        return self.completion

    def mark_closed(self):
        assert self.child_retained and self.self_retained and self.root_retained
        self.events.append("closed-flush")
        if self.flush_unknown:
            raise RuntimeError("FLUSH_UNKNOWN")

    def release_child_only(self):
        assert self.events[-1] == "closed-flush"
        self.child_retained = False
        self.events.append("release-child")

    def release_root_last(self):
        assert not self.child_retained and self.self_retained
        self.root_retained = False
        self.events.append("release-root-last")

    def retain_recovery(self, reason):
        assert self.root_retained and self.child_retained and self.self_retained
        self.events.append("recovery-retained")
        if self.cancel_at == "retain":
            raise self.cancel_type()

    def prepare_native_tail(self, *, outcome_exit_code):
        assert self.child_retained and self.self_retained and self.root_retained
        assert outcome_exit_code in (0, 75)
        self.events.append("copy-native-tail-before-finalization")


class Endpoint:
    def __init__(self, role, events, lease, *, wrong_peer=False, bad_ack=False, drain=True):
        self.role, self.events, self.lease = role, events, lease
        self.wrong_peer, self.bad_ack, self.drain = wrong_peer, bad_ack, drain
        self.name = "test-only-locator-" + role
        self.sent = None

    def authenticate_child(self, child, deadline):
        self.events.append("peer-" + self.role)
        if self.wrong_peer:
            raise StartupRejected("PIPE_PEER")

    def write_frame(self, frame, deadline):
        self.sent = decode_frame(frame)
        assert self.sent.keys() == CONTEXT_KEYS
        assert self.sent["service_state"] == "NOT_STARTED"
        self.events.append("context-" + self.role)

    def read_frame(self, deadline, *, ack=False):
        assert ack
        assert self.lease.child_retained and self.lease.self_retained and self.lease.root_retained
        reply = ack_for(self.sent)
        if self.bad_ack:
            reply["epoch_u63"] = "1"
        self.events.append("ack-" + self.role)
        return encode_frame(reply, ack=True)

    def assert_no_extra(self):
        pass

    def revoke(self):
        assert self.lease.child_retained and self.lease.root_retained
        self.events.append("revoke-" + self.role)

    def close_and_drain(self, deadline):
        assert self.lease.child_retained and self.lease.root_retained
        self.events.append("drain-" + self.role)
        return DrainResult(self.drain, True)


def session(*, completion=None, flush_unknown=False, wrong_peer=False, bad_ack=False, drain=True,
            barrier_error=False, cancel_at=None, cancel_type=KeyboardInterrupt):
    events = []
    lease = Lease(events, completion=completion, flush_unknown=flush_unknown, barrier_error=barrier_error,
                  cancel_at=cancel_at, cancel_type=cancel_type)
    class Verifier:
        def verify_installed_current(self, evidence):
            events.append("preflight")
            return lease.verified
        def revalidate_locked_current(self, held):
            assert held is lease
            events.append("locked-revalidate")
            if cancel_at == "locked-v":
                raise cancel_type()
            held.establish_current_commit(held.verified)
            return held.verified
    class Owner:
        def open_existing_root(self, verified):
            events.append("root-lock-and-protection")
            return lease
    class Channels:
        def create(self, role):
            return Endpoint(role, events, lease, wrong_peer=wrong_peer, bad_ack=bad_ack, drain=drain)
    actor = coordinator.Coordinator(verifier=Verifier(), owner=Owner(), channels=Channels(), clock=lambda: 100.0)
    return actor, lease, events


def test_production_entry_registration_and_lifetime_order():
    actor, lease, events = session()
    result = bootstrap.run_entry(lambda: {"role": "B"}, lambda _: actor)
    assert result.status == "CLOSED_STARTUP_REGISTERED_AND_EXITED"
    assert result.registered == ("A", "M")
    assert events[:6] == ["preflight", "root-lock-and-protection", "locked-revalidate",
                          "qualified-native-current-barrier", "consume-current-commit", "epoch-flushed-readback"]
    assert events.index("intent-flushed") < events.index("resume-A")
    assert events.index("ack-M") < events.index("inactive-first")
    assert events[-4:] == ["owned-descendant-exit-and-quiescence", "closed-flush", "release-child", "release-root-last"]
    assert lease.self_retained and not lease.child_retained and not lease.root_retained
    with pytest.raises(StartupRejected, match="COORDINATOR_REUSE"):
        actor.run({"role": "B"})
    assert "backend.app.main" not in sys.modules and "backend.app.db" not in sys.modules


@pytest.mark.parametrize("field", ["owned_exit", "descendants_exit", "io_drained", "workers_quiesced"])
def test_unknown_completion_retains_every_protection_and_no_relaunch(field):
    completion = Completion()
    setattr(completion, field, False)
    actor, lease, events = session(completion=completion)
    result = bootstrap.run_entry(lambda: {"role": "B"}, lambda _: actor)
    assert result.status == "RECOVERY_REQUIRED"
    assert lease.child_retained and lease.self_retained and lease.root_retained
    assert "closed-flush" not in events and "release-child" not in events
    with pytest.raises(StartupRejected):
        actor.run({"role": "B"})


def test_finalizer_not_started_defers_closed_flush_and_root_release_to_native():
    actor, lease, events = session(completion=Completion(finalizers_quiesced=False))
    result = bootstrap.run_entry(lambda: {"role": "B"}, lambda _: actor)
    assert result.status == "NATIVE_FINALIZATION_PENDING"
    assert events[-1] == "copy-native-tail-before-finalization"
    assert "closed-flush" not in events and "release-root-last" not in events
    assert lease.child_retained and lease.root_retained and lease.self_retained
    with pytest.raises(StartupRejected):
        actor.run({"role": "B"})


@pytest.mark.parametrize("options", [{"flush_unknown": True}, {"drain": False}])
def test_unknown_flush_or_pending_io_never_releases(options):
    actor, lease, events = session(**options)
    assert actor.run({"role": "B"}).status == "RECOVERY_REQUIRED"
    assert lease.root_retained and lease.child_retained and lease.self_retained
    assert "release-child" not in events and "release-root-last" not in events


@pytest.mark.parametrize("options", [{"wrong_peer": True}, {"bad_ack": True}])
def test_wrong_peer_and_bad_ack_cannot_register_both(options):
    actor, _, events = session(**options)
    result = actor.run({"role": "B"})
    assert result.status == "STARTUP_REJECTED"
    assert len(result.registered) < 2
    if options.get("wrong_peer"):
        assert not any(item.startswith("context-") for item in events)


@pytest.mark.parametrize("value", [0, 1, True, "0", "01", "+1", "1e1", " 1", "9223372036854775808"])
def test_epoch_wire_is_exact(value):
    with pytest.raises(StartupRejected):
        epoch_value(value)


@pytest.mark.parametrize("mutate", [
    lambda obj: obj.update(origin="https://forbidden"),
    lambda obj: obj.update(v=True),
    lambda obj: obj.update(renderer_state="READY"),
    lambda obj: obj.update(epoch_u63=1),
    lambda obj: obj.update(process_identity={"pid": True, "creation_id": IDENTITY["creation_id"]}),
])
def test_closed_context_rejects_extension_or_precision_loss(mutate):
    obj = context()
    mutate(obj)
    with pytest.raises(StartupRejected):
        decode_frame(raw_frame(json.dumps(obj).encode()))


def test_raw_framing_duplicate_bom_trailing_invalid_utf8():
    good = encode_frame(context())
    assert decode_frame(good)["epoch_u63"] == "9223372036854775807"
    for frame in (good + b"x", good[:-1], raw_frame(b' {"v":1,"v":1}'), raw_frame(b"\xef\xbb\xbf{}"), raw_frame(b"\xff")):
        with pytest.raises(StartupRejected):
            decode_frame(frame)
    verify_ack(context(), encode_frame(ack_for(context()), ack=True))


def test_direct_m_role_and_production_anchor_cli_have_no_entry():
    with pytest.raises(RuntimeError, match="HOST_ROLE"):
        bootstrap.run_entry(lambda: {"role": "M"}, lambda _: pytest.fail("M cannot launch B"))
    # main deliberately has zero CLI, anchor or dependency-injection parameters.
    import inspect
    assert not inspect.signature(bootstrap.main).parameters


def test_production_PROVISION_role_routes_to_fresh_actor_not_current_B_services(monkeypatch):
    observed = []
    def fresh_entry(evidence):
        observed.append(evidence["role"])
        return provision_control.ProvisionResult(status="PROVISION_HOLD", subreason="TEST_SOURCE_ONLY")
    monkeypatch.setattr(provision_control, "provision", fresh_entry)
    result = bootstrap.run_entry(lambda: {"role": "PROVISION"}, lambda _: pytest.fail("NO_CURRENT_B_ENTRY"))
    assert result.status == "PROVISION_HOLD" and observed == ["PROVISION"]


def test_A_real_registry_callsite_ack_then_revoke(monkeypatch):
    monkeypatch.setattr(api_supervisor, "_registry", None)
    log = []
    class AEndpoint:
        def authenticate_server(self, evidence):
            log.append("native-peer")
            return {"server": {"image_sha256": DIGEST}, "self": dict(IDENTITY)}
        def read_frame(self, deadline):
            return encode_frame(context())
        def write_frame(self, frame, deadline, *, ack=False):
            assert api_supervisor.current_registry().active and ack
            verify_ack(context(), frame)
            log.append("ack")
        def wait_for_revoke(self):
            assert api_supervisor.current_registry().active
            log.append("loss")
        def revoke(self):
            assert api_supervisor.current_registry() is None
            log.append("inactive-before-close")
        def close_and_drain(self, deadline):
            return DrainResult(True, True)
    result = api_supervisor.run_receiver({"role": "A", "host_sha256": DIGEST}, lambda _: AEndpoint(), clock=lambda: 1)
    assert result.status == "A_CLOSED" and result.registered == ("A",)
    assert log == ["native-peer", "ack", "loss", "inactive-before-close"]


@pytest.mark.parametrize("failure", ["revoke", "drain"])
def test_A_cleanup_exception_keeps_endpoint_and_requests_recovery(monkeypatch, failure):
    monkeypatch.setattr(api_supervisor, "_registry", None)
    recovery = []
    monkeypatch.setattr(api_supervisor, "_recovery", recovery)
    class AEndpoint:
        def authenticate_server(self, evidence):
            raise StartupRejected("PIPE_PEER")
        def revoke(self):
            if failure == "revoke":
                raise RuntimeError("REVOKE_OBSERVATION_UNKNOWN")
        def close_and_drain(self, deadline):
            raise RuntimeError("DRAIN_OBSERVATION_UNKNOWN")
    endpoint = AEndpoint()
    result = api_supervisor.run_receiver({"role": "A", "host_sha256": DIGEST}, lambda _: endpoint, clock=lambda: 1)
    assert result.status == "RECOVERY_REQUIRED"
    assert recovery[0][0] is endpoint


def test_pipe_observation_error_is_not_cancel_completion(monkeypatch):
    # Exercise the actual WindowsPipe drain body with no real Win32 call.
    endpoint = object.__new__(WindowsPipe)
    endpoint.handle, endpoint.active = 100, True
    overlapped = ctypes.c_int(0)
    endpoint.pending = (overlapped, b"retained-buffer", 101)
    endpoint.w = SimpleNamespace(DWORD=ctypes.c_uint32)
    closed = []
    endpoint.k = SimpleNamespace(CancelIoEx=lambda *args: True,
                                 WaitForSingleObject=lambda *args: 0,
                                 GetOverlappedResult=lambda *args: False,
                                 CloseHandle=lambda handle: closed.append(handle) or True)
    monkeypatch.setattr(ctypes, "get_last_error", lambda: 6, raising=False)  # INVALID_HANDLE, not terminal I/O
    result = endpoint.close_and_drain(1000)
    assert not result.io_drained and endpoint.pending is not None
    assert endpoint.handle == 100 and not closed


def test_real_tuf_crypto_dependencies_required_not_skip():
    # This assertion is not a substitute for the real signed-chain success test.
    # The runner must preflight dependency metadata and record NOT_RUN if absent.
    import tuf.api.metadata
    import securesystemslib.signer
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    assert callable(Ed25519PrivateKey.from_private_bytes)


def signed_fixture():
    """A real Ed25519 TUF chain using RFC8032 section7.1 test1 seed.

    The seed is published test material. No release key is generated, stored or
    accepted by the sealed host. Fixture publisher facts exercise comparisons
    only; WinVerifyTrust remains NOT_RUN.
    """
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
    from backend.desktop import installed_verifier as verifier
    key = Ed25519PrivateKey.from_private_bytes(bytes.fromhex(
        "9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60"))
    public = key.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw).hex()
    def canonical(value):
        return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    def digest(data):
        return hashlib.sha256(data).hexdigest()
    key_obj = {"keytype": "ed25519", "scheme": "ed25519", "keyval": {"public": public}}
    keyid = digest(canonical(key_obj))
    expires = "2035-01-01T00:00:00Z"
    def envelope(role, **fields):
        body = dict(_type=role, spec_version="1.0.0", version=1, expires=expires, **fields)
        signature = key.sign(canonical(body)).hex()
        return canonical({"signed": body, "signatures": [{"keyid": keyid, "sig": signature}]})
    def binding(data):
        return {"version": 1, "length": len(data), "hashes": {"sha256": digest(data)}}
    publisher = "c" * 64
    paths = (("bootstrap/b_host.exe", "B_HOST", "self"),
             ("electron.exe", "M_RUNTIME", "child"),
             ("dist/main/index.cjs", "M_MAIN", "child"),
             ("dist/native/qa_b_startup_peer.node", "M_ADDON", "child"),
             ("dist/main/control-request-boundary.js", "RESOURCE", "child"))
    payloads = {path: ("test-only-bytes:" + role).encode() for path, role, _ in paths}
    artifacts = [{"relative_path": path, "digest": digest(payloads[path]),
                  "length": len(payloads[path]), "role": role, "lifetime": lifetime,
                  "publisher_sha256": None if role in ("M_MAIN", "RESOURCE") else publisher}
                 for path, role, lifetime in paths]
    slot = digest(canonical(artifacts))
    identity = dict(profile="closed-startup/1", product="test-only", channel="fixture",
                    version="1.0.0", release_sequence=1, release_digest=DIGEST,
                    component_id="test-component")
    catalog = canonical(dict(schema_version=1, **identity, active_slot_digest=slot, artifacts=artifacts))
    component = digest(catalog)
    target_name = "components/fixture.json"
    target = dict(length=len(catalog), hashes={"sha256": component},
                  custom=dict(**identity, os="windows", architecture="x64", minimum_bootstrap=1))
    root = envelope("root", consistent_snapshot=False, keys={keyid: key_obj},
                    roles={r: {"keyids": [keyid], "threshold": 1} for r in ("root", "timestamp", "snapshot", "targets")})
    targets = envelope("targets", targets={target_name: target})
    snapshot = envelope("snapshot", meta={"targets.json": binding(targets)})
    timestamp = envelope("timestamp", meta={"snapshot.json": binding(snapshot)})
    metadata = {"root": root, "timestamp": timestamp, "snapshot": snapshot, "targets": targets}
    versions = {r: 1 for r in metadata}
    current = dict(profile="closed-startup/1", state="ACCEPTED_CURRENT", root_id=ROOT_ID,
                   component_target=target_name, component_digest=component, release_digest=DIGEST,
                   active_slot_digest=slot, release_sequence=1, metadata_versions=versions,
                   accepted_at="2026-10-30T00:00:00Z")
    high = dict(root_id=ROOT_ID, metadata_versions=versions,
                metadata_sha256={r: digest(data) for r, data in metadata.items()},
                release_sequence=1, accepted_component_digest=component,
                accepted_release_digest=DIGEST, accepted_slot_digest=slot,
                last_trusted_time="2026-10-30T00:00:00Z")
    files = {
        ("root", "control/installed-current.json"): canonical(current),
        ("root", "control/active-current.json"): canonical({k: current[k] for k in ("root_id", "component_digest", "active_slot_digest")}),
        ("root", "trust/high-water.json"): canonical(high),
        ("root", "trust/metadata/1.root.json"): root,
        ("root", "trust/metadata/timestamp.json"): timestamp,
        ("root", "trust/metadata/snapshot.json"): snapshot,
        ("root", "trust/metadata/targets.json"): targets,
        ("installation", f"catalogs/{component}.json"): catalog,
    }
    policy = dict(schema_version=1, profile="closed-startup/1", status="CONFIGURED",
                  production_build_and_launch_authorized=True, custodian="RFC8032_TEST_ONLY",
                  root_location_policy={"test_only": True}, product="test-only", channel="fixture",
                  publisher_constraints={"certificate_sha256": [publisher]},
                  tuf_root_anchor={"metadata_base64": base64.b64encode(root).decode("ascii"),
                                   "sha256": digest(root), "version": 1})
    facts = dict(installation_dir="C:/test-only-install", root_path="C:/test-only-root",
                 root_id=ROOT_ID, bootstrap_version=1, bootstrap_relative_path="bootstrap/b_host.exe")
    def read(area, path, bound):
        value = files[(area, path)]
        assert len(value) <= bound
        return value
    def observe(artifact):
        value = payloads[artifact.relative_path]
        return verifier._Observation(digest(value), len(value), artifact.publisher_sha256)
    return verifier, policy, facts, files, read, observe


def test_same_real_verifier_accepts_valid_signed_fixture_and_rejects_tamper():
    verifier, policy, facts, files, read, observe = signed_fixture()
    now = datetime(2026, 10, 31, tzinfo=timezone.utc)
    kwargs = dict(policy=policy, native_facts=facts, now=now, read_file=read, observe_artifact=observe)
    result = verifier._verify_fixture_current(**kwargs)
    assert result.root_id == ROOT_ID and len(result.artifacts) == 5
    assert result.current_record["state"] == "ACCEPTED_CURRENT"
    # A valid JSON change with the original signature/hash cannot be accepted.
    item = ("root", "trust/metadata/targets.json")
    files[item] = files[item].replace(b'"fixture"', b'"tampered"')
    with pytest.raises(verifier.VerificationError):
        verifier._verify_fixture_current(**kwargs)

    import ssl  # TUF above must already have succeeded with cold SSL loading.
    assert socket.socket is SOCKET_CLASS_ALIAS and ssl.socket is SOCKET_CLASS_ALIAS
    assert issubclass(ssl.SSLSocket, SOCKET_CLASS_ALIAS)
    for constructor in (SOCKET_CLASS_ALIAS, NATIVE_SOCKET_CLASS_ALIAS, ssl.SSLSocket):
        with pytest.raises(AssertionError, match="REAL_PROCESS_NETWORK_OR_WIN32_EFFECT"):
            constructor()
    with pytest.raises(AssertionError, match="REAL_PROCESS_NETWORK_OR_WIN32_EFFECT"):
        sys.audit("socket.connect", None, ("127.0.0.1", 1))


def test_production_verifier_rejects_test_policy_dictionary_without_native_evidence():
    from backend.desktop import installed_verifier as verifier
    with pytest.raises(verifier.VerificationError, match="NATIVE_EVIDENCE"):
        verifier.verify_installed_current({"policy": {"status": "CONFIGURED"}, "test_only": True})


def provision_session(*, fail=None, cancel_at=None, cancel_type=KeyboardInterrupt):
    """Fake native effects around the actual provision actor, never crypto proof."""
    events, stored = [], {}
    metadata = {"metadata/1.root.json": b'{"fixture":"root"}',
                "metadata/timestamp.json": b'{"fixture":"timestamp"}',
                "metadata/snapshot.json": b'{"fixture":"snapshot"}',
                "metadata/targets.json": b'{"fixture":"targets"}'}
    seed = SimpleNamespace(
        seed=dict(component_target="components/fixture.json", component_digest=DIGEST,
                  release_digest=DIGEST, active_slot_digest=DIGEST, release_sequence=1),
        metadata=metadata, metadata_versions={role: 1 for role in ("root", "timestamp", "snapshot", "targets")},
        metadata_sha256={role: hashlib.sha256(metadata[f"metadata/{'1.root' if role == 'root' else role}.json"]).hexdigest()
                         for role in ("root", "timestamp", "snapshot", "targets")},
        seed_bytes=b'{"fixture":"seed-only-no-production-trust"}',
        verified_at=datetime(2026, 10, 31, tzinfo=timezone.utc))
    class Verifier:
        def __init__(self):
            self.consumed = False
            self.revalidations = 0
        def verify_installed_for_provision(self, evidence):
            assert evidence["role"] == "PROVISION"
            events.append("real-verifier-callsite-faked")
            return seed
        def consume_provision_seed(self, value):
            assert value is seed and not self.consumed
            self.consumed = True
            events.append("consume-one-shot-seed")
        def revalidate_provision_seed(self, value):
            assert value is seed and self.consumed
            self.revalidations += 1
            events.append("freshness-operator-parent-" + str(self.revalidations))
            if fail == ("before-create" if self.revalidations == 1 else "before-publish"):
                raise RuntimeError("PROVISION_FINAL_MEANING_FAILED")
        def verify_installed_current(self, evidence):
            pytest.fail("FRESH_ENTRY_MUST_NOT_READ_OLD_CURRENT")
    class Owner:
        def __init__(self, evidence, verified):
            assert verified is seed
            self.retained = False
            self.committed = False
            self.closed = False
            self.created = False
        def require_supported(self):
            events.append("require-qualified-native-support")
            if fail == "unsupported":
                raise RuntimeError("NAMESPACE_DURABILITY_UNQUALIFIED")
        def create_absent(self):
            events.append("atomic-exclusive-create")
            self.created = True
            if cancel_at == "create":
                raise cancel_type()
            return {"root_id": ROOT_ID, "identities": {
                name: {"volume_serial": 1, "file_id": f"{index:032x}"}
                for index, name in enumerate(("root", "control", "trust", "installation"), 1)}}
        def write_record(self, relative, data):
            assert self.created and relative != "control/root-registration.json" and relative not in stored
            assert not any(word in relative for word in ("postgres", "spool", "originals", "models", "confirmed", "done"))
            stored[relative] = data
            events.append("write:" + relative)
        def prepare_records(self):
            events.append("prepared-set-native-barrier")
            if fail == "prepare":
                raise RuntimeError("PREPARED_SET_IO_UNKNOWN")
        def revalidate_before_publish(self):
            events.append("last-native-meaning-check")
            if fail == "lease-before-publish":
                raise RuntimeError("PROVISION_PARENT_CHANGED")
        def commit(self, registration):
            assert "control/root-registration.json" not in stored
            events.append("exclusive-registration-publication")
            stored["control/root-registration.json"] = registration
            parsed = json.loads(registration)
            assert set(parsed) == {"v", "root_id", "identities"} and parsed["root_id"] == ROOT_ID
            events.append("same-bytes-qualified-native-barrier")
            if cancel_at == "commit":
                raise cancel_type()
            if fail == "commit":
                raise RuntimeError("NAMESPACE_COMMIT_UNKNOWN")
            self.committed = True
            return object()  # Fake native capsule for ordering only.
        def close_committed(self):
            assert self.committed
            events.append("owned-io-close-root-last")
            if cancel_at == "cleanup":
                raise cancel_type()
            if fail == "cleanup":
                raise RuntimeError("COMMITTED_OWNED_IO_UNKNOWN")
            self.closed = True
        def close_unstarted(self):
            assert not self.created and not stored
            events.append("close-unstarted-no-mutation")
            self.closed = True
        def retain_recovery(self, reason):
            events.append("retain-provision-unknown")
            self.retained = True
    verifier = Verifier()
    holder = {}
    def factory(evidence, verified):
        holder["owner"] = Owner(evidence, verified)
        return holder["owner"]
    actor = provision_control.ProvisionCoordinator(verifier=verifier, owner_factory=factory)
    return actor, events, stored, holder


def test_provision_actual_actor_authorizes_before_publish_and_commits_before_reporting():
    actor, events, stored, holder = provision_session()
    result = actor.run({"role": "PROVISION"})
    assert result.status == "PROVISIONED" and result.commit_state == "COMMITTED"
    assert holder["owner"].closed and not holder["owner"].retained
    assert events.index("freshness-operator-parent-2") < events.index("exclusive-registration-publication")
    assert events.index("last-native-meaning-check") < events.index("exclusive-registration-publication")
    barrier = events.index("same-bytes-qualified-native-barrier")
    assert events[barrier + 1:] == ["owned-io-close-root-last"]
    assert len(stored["control/epoch.journal"]) == 8192
    assert json.loads(stored["control/installed-current.json"])["root_id"] == ROOT_ID
    assert not any("confirmed" in key or "done" in key for key in stored)
    with pytest.raises(RuntimeError, match="PROVISION_ACTOR_REUSE"):
        actor.run({"role": "PROVISION"})


@pytest.mark.parametrize("failure", ["before-publish", "lease-before-publish", "prepare"])
def test_final_prepublication_failure_never_publishes_registration(failure):
    actor, events, stored, holder = provision_session(fail=failure)
    result = actor.run({"role": "PROVISION"})
    assert result.status == "RECOVERY_REQUIRED" and result.commit_state == "NOT_ATTEMPTED"
    assert "control/root-registration.json" not in stored
    assert "exclusive-registration-publication" not in events
    assert stored and holder["owner"].retained and not holder["owner"].closed


@pytest.mark.parametrize("failure", ["unsupported", "before-create"])
def test_no_supported_barrier_or_fresh_semantics_means_no_creation(failure):
    actor, events, stored, holder = provision_session(fail=failure)
    result = actor.run({"role": "PROVISION"})
    assert result.status == "PROVISION_HOLD" and not stored
    assert "atomic-exclusive-create" not in events
    assert holder["owner"].closed


def test_complete_looking_commit_unknown_cannot_launch_before_current_barrier():
    actor, events, stored, holder = provision_session(fail="commit")
    historical = actor.run({"role": "PROVISION"})
    assert historical.commit_state == "COMMIT_UNKNOWN" and historical.status == "RECOVERY_REQUIRED"
    assert "control/root-registration.json" in stored and len(stored["control/epoch.journal"]) == 8192
    before = dict(stored)
    current, lease, current_events = session(barrier_error=True)
    result = current.run({"role": "B"})
    assert result.status == "RECOVERY_REQUIRED"
    assert result.subreason == "CURRENT_NAMESPACE_BARRIER_UNKNOWN"
    assert not lease.children and "epoch-flushed-readback" not in current_events
    assert "owned-descendant-exit-and-quiescence" not in current_events
    assert current_events[-1] == "recovery-retained"
    assert stored == before and holder["owner"].retained
    # A later positive observation never rewrites this historical receipt.
    assert historical.commit_state == "COMMIT_UNKNOWN"


def test_positive_commit_cleanup_unknown_preserves_committed_state_and_lock():
    actor, events, stored, holder = provision_session(fail="cleanup")
    result = actor.run({"role": "PROVISION"})
    assert result.status == "RECOVERY_REQUIRED" and result.commit_state == "COMMITTED"
    assert result.subreason == "COMMITTED_CLEANUP_UNKNOWN" and holder["owner"].retained
    assert "control/root-registration.json" in stored
    assert events.count("exclusive-registration-publication") == 1


@pytest.mark.parametrize("cancel_type", [KeyboardInterrupt, SystemExit])
@pytest.mark.parametrize("phase,state", [("create", "NOT_ATTEMPTED"), ("commit", "COMMIT_UNKNOWN"), ("cleanup", "COMMITTED")])
def test_provision_cancellation_keeps_creation_or_commit_ownership(cancel_type, phase, state):
    actor, events, stored, holder = provision_session(cancel_at=phase, cancel_type=cancel_type)
    result = actor.run({"role": "PROVISION"})
    assert result.status == "RECOVERY_REQUIRED" and result.commit_state == state
    assert holder["owner"].retained and not holder["owner"].closed
    assert events[-1] == "retain-provision-unknown"


@pytest.mark.parametrize("cancel_type", [KeyboardInterrupt, SystemExit])
@pytest.mark.parametrize("phase", ["locked-v", "epoch", "retain"])
def test_pre_epoch_cancellation_keeps_current_owner_and_no_child_launch(cancel_type, phase):
    actor, lease, events = session(cancel_at=phase, cancel_type=cancel_type, barrier_error=phase == "retain")
    result = bootstrap.run_entry(lambda: {"role": "B"}, lambda _: actor)
    assert result.status == "RECOVERY_REQUIRED"
    assert actor in coordinator._RECOVERY_SESSIONS
    assert lease.root_retained and not lease.children and actor.terminal
    assert "epoch-flushed-readback" not in events
    assert events[-1] == "recovery-retained"


def test_lost_commit_report_does_not_republish_or_rewrite_current_records():
    actor, events, stored, holder = provision_session()
    committed = actor.run({"role": "PROVISION"})
    receipt_history = {"delivery": "UNKNOWN"}
    before = dict(stored)
    current, _, current_events = session()
    assert current.run({"role": "B"}).status == "CLOSED_STARTUP_REGISTERED_AND_EXITED"
    assert "consume-current-commit" in current_events
    assert committed.commit_state == "COMMITTED" and receipt_history == {"delivery": "UNKNOWN"}
    assert stored == before and events.count("exclusive-registration-publication") == 1


def signed_provision_fixture(*, seed_edit=None, raw_seed_edit=None):
    """Real signed seed/component snapshot; no existing-root files are exposed."""
    import rfc8785
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    verifier, policy, current_facts, old_files, _, observe = signed_fixture()
    policy = copy.deepcopy(policy)
    policy["provisioning_authorized"] = True
    policy["diagnostic_target"] = dict(os="windows", version="11", architecture="x64", filesystem="NTFS")
    policy["root_location_policy"] = {"known_folder_id": "f1b32785-6fba-4fcf-9d55-7b8e7f157091", "relative_root": ["FixtureOnly"]}
    current = json.loads(old_files[("root", "control/installed-current.json")])
    component_bytes = old_files[("installation", f"catalogs/{current['component_digest']}.json")]
    catalog = json.loads(component_bytes)
    seed_target = "provision/seed.json"
    seed = dict(schema_version=1, profile="closed-startup/1", product="test-only", channel="fixture",
                version=catalog["version"], component_id=catalog["component_id"],
                platform=dict(policy["diagnostic_target"]), component_target=current["component_target"],
                component_digest=current["component_digest"], release_digest=current["release_digest"],
                active_slot_digest=current["active_slot_digest"], release_sequence=1, minimum_bootstrap=1,
                root_location_policy_sha256=hashlib.sha256(rfc8785.dumps(policy["root_location_policy"])).hexdigest(),
                operator_identity_mode="CURRENT_OPERATOR", initial_epoch=0, initial_root_state="ABSENT_ONLY")
    if seed_edit:
        seed_edit(seed)
    def canonical(value):
        return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    seed_bytes = canonical(seed)
    if raw_seed_edit:
        seed_bytes = raw_seed_edit(seed_bytes)
    root_bytes = old_files[("root", "trust/metadata/1.root.json")]
    root = json.loads(root_bytes)
    keyid = root["signed"]["roles"]["root"]["keyids"][0]
    key = Ed25519PrivateKey.from_private_bytes(bytes.fromhex(
        "9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60"))
    def sign(body):
        return canonical({"signed": body, "signatures": [{"keyid": keyid, "sig": key.sign(canonical(body)).hex()}]})
    def binding(data):
        return {"version": 1, "length": len(data), "hashes": {"sha256": hashlib.sha256(data).hexdigest()}}
    targets_body = json.loads(old_files[("root", "trust/metadata/targets.json")])["signed"]
    targets_body["targets"][seed_target] = {
        "length": len(seed_bytes), "hashes": {"sha256": hashlib.sha256(seed_bytes).hexdigest()},
        "custom": {"profile": "closed-startup/1", "purpose": "FRESH_PROVISION_SEED"}}
    targets = sign(targets_body)
    snapshot_body = json.loads(old_files[("root", "trust/metadata/snapshot.json")])["signed"]
    snapshot_body["meta"]["targets.json"] = binding(targets)
    snapshot = sign(snapshot_body)
    timestamp_body = json.loads(old_files[("root", "trust/metadata/timestamp.json")])["signed"]
    timestamp_body["meta"]["snapshot.json"] = binding(snapshot)
    timestamp = sign(timestamp_body)
    files = {("bundle", "metadata/1.root.json"): root_bytes,
             ("bundle", "metadata/timestamp.json"): timestamp,
             ("bundle", "metadata/snapshot.json"): snapshot,
             ("bundle", "metadata/targets.json"): targets,
             ("bundle", "targets/" + seed_target): seed_bytes,
             ("installation", f"catalogs/{current['component_digest']}.json"): component_bytes}
    facts = dict(installation_dir=current_facts["installation_dir"], root_path=current_facts["root_path"],
                 bootstrap_version=1, bootstrap_relative_path="bootstrap/b_host.exe", seed_target=seed_target,
                 bundle_relative_path="provision", operator_sid="S-1-5-21-1-2-3-1001",
                 installation_identity={"volume_serial": 1, "file_id": "1" * 32},
                 parent_identity={"volume_serial": 1, "file_id": "2" * 32},
                 platform=dict(policy["diagnostic_target"]), operation=object(), parent_lease=object())
    def read(area, relative, bound):
        assert area != "root", "FRESH_VERIFIER_MUST_NOT_READ_CURRENT_ROOT"
        try:
            value = files[(area, relative)]
        except KeyError:
            raise FileNotFoundError from None
        assert len(value) <= bound
        return value
    return verifier, policy, facts, files, read, observe


def test_real_TUF_fresh_seed_body_verifies_without_current_or_uuid_and_issues_no_ticket():
    verifier, policy, facts, _, read, observe = signed_provision_fixture()
    result = verifier._verify_fixture_provision(policy=policy, native_facts=facts,
        now=datetime(2026, 10, 31, tzinfo=timezone.utc), read_file=read, observe_artifact=observe)
    assert result.seed["initial_epoch"] == 0 and len(result.artifacts) == 5
    assert not hasattr(result.facts, "root_id")
    assert result.seed_bytes and set(result.metadata_versions) == {"root", "timestamp", "snapshot", "targets"}
    with pytest.raises(verifier.VerificationError, match="V_ISSUED_PROVISION_SEED_REQUIRED"):
        verifier.consume_provision_seed(result)
    with pytest.raises(TypeError, match="V_ISSUED_PROVISION_SEED_REQUIRED"):
        verifier.VerifiedProvisionSeed(seed=result.seed)


@pytest.mark.parametrize("edit", [
    lambda seed: seed.update(initial_epoch=True),
    lambda seed: seed.update(initial_epoch=1),
    lambda seed: seed.update(unknown=True),
    lambda seed: seed.update(component_target="provision/seed.json"),
    lambda seed: seed.update(root_location_policy_sha256="0" * 64),
])
def test_validly_signed_seed_rejects_bad_closed_schema_or_binding(edit):
    verifier, policy, facts, _, read, observe = signed_provision_fixture(seed_edit=edit)
    with pytest.raises(verifier.VerificationError):
        verifier._verify_fixture_provision(policy=policy, native_facts=facts,
            now=datetime(2026, 10, 31, tzinfo=timezone.utc), read_file=read, observe_artifact=observe)


@pytest.mark.parametrize("edit", [
    lambda raw: raw.replace(b'"initial_epoch":0', b'"initial_epoch":-0'),
    lambda raw: raw.replace(b'"release_sequence":1', b'"release_sequence":1e0'),
    lambda raw: raw.replace(b'"schema_version":1', b'"schema_version":1,"\\u0073chema_version":1'),
    lambda raw: b"\xef\xbb\xbf" + raw,
    lambda raw: raw + b"{}",
])
def test_valid_target_hash_cannot_waive_seed_lexical_and_raw_encoding_limits(edit):
    verifier, policy, facts, _, read, observe = signed_provision_fixture(raw_seed_edit=edit)
    with pytest.raises(verifier.VerificationError):
        verifier._verify_fixture_provision(policy=policy, native_facts=facts,
            now=datetime(2026, 10, 31, tzinfo=timezone.utc), read_file=read, observe_artifact=observe)


def test_fresh_verified_bytes_form_current_records_and_current_rechecks_seed_target():
    verifier, policy, facts, files, read, observe = signed_provision_fixture()
    now = datetime(2026, 10, 31, tzinfo=timezone.utc)
    body = verifier._verify_fixture_provision(policy=policy, native_facts=facts,
        now=now, read_file=read, observe_artifact=observe)
    # Explicit fake exclusive-create projection for the pure record builder.
    # It does not issue a production seed ticket or CurrentCommitEvidence.
    created = {"root_id": ROOT_ID, "identities": {
        name: {"volume_serial": 1, "file_id": f"{index:032x}"}
        for index, name in enumerate(("root", "control", "trust", "installation"), 1)}}
    prepared = provision_control._initial_records(body, created)
    current_files = {("root", relative): data for relative, data in prepared.records.items()}
    current_files[("root", "control/root-registration.json")] = prepared.registration
    current_files.update({key: value for key, value in files.items() if key[0] == "installation"})
    current_facts = dict(installation_dir=facts["installation_dir"], root_path=facts["root_path"],
                         root_id=ROOT_ID, bootstrap_version=1, bootstrap_relative_path="bootstrap/b_host.exe",
                         seed_target=facts["seed_target"])
    def read_current(area, relative, bound):
        value = current_files[(area, relative)]
        assert len(value) <= bound
        return value
    result = verifier._verify_fixture_current(policy=policy, native_facts=current_facts,
        now=now, read_file=read_current, observe_artifact=observe)
    assert result.component_digest == body.seed["component_digest"]
    assert result.current_record["root_id"] == ROOT_ID
    # Keeping every other record consistent cannot waive raw seed target hash.
    current_files[("root", "trust/provision-seed.json")] = body.seed_bytes.replace(b'"initial_epoch":0', b'"initial_epoch":1')
    with pytest.raises(verifier.VerificationError):
        verifier._verify_fixture_current(policy=policy, native_facts=current_facts,
            now=now, read_file=read_current, observe_artifact=observe)
