"""Confined pure-port control-reader tests; no live packet/payload/native IO.

Only the two named Python sources are loaded. Virtual control bytes use real
SHA-256. Payload pins remain expected data; their preimages are neither needed
nor read. Passing these tests does not qualify native enforcement or authority.
"""

import builtins
import hashlib
import json
from pathlib import Path
from types import ModuleType

import pytest


ROOT = Path(__file__).parents[2]
P = "C:/Dev/qa-visual-automation"
PACKET = P + "/.orchestration/handoffs/PM-ocr-precreate-exact-read-20261030-01.json"
SOURCES = [P + "/" + name for name in (
    "worker/ocr/preparation_native_entry.py", "tests/ocr/test_preparation_native_entry.py",
    "worker/ocr/preparation_guard.py", "worker/ocr/preparation_windows_binding.py",
    "worker/ocr/preparation_probe_supervisor.py")]
REVIEWS = [P + "/.orchestration/reports/control-reader-fixture-review-a.md",
           P + "/.orchestration/reports/control-reader-fixture-review-b.md"]


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def encode(value):
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":")).encode("ascii")


@pytest.fixture
def modules():
    denied = []

    def forbidden(*args, **kwargs):
        denied.append(args)
        raise AssertionError("Import/default host effect forbidden")

    loaded = []
    for name in ("preparation_native_entry", "preparation_control_reader"):
        raw = (ROOT / "worker" / "ocr" / (name + ".py")).read_bytes()
        if name == "preparation_native_entry":
            assert len(raw) == 48646
            assert digest(raw) == "f6b842381ade66e2140560f6e7358fc69ee24ad1fe5e333d5e899f4a23ef986e"
        safe = dict(vars(builtins))
        for key in ("__import__", "open", "input", "exec", "eval", "compile", "breakpoint"):
            safe[key] = forbidden
        module = ModuleType("isolated_" + name)
        module.__dict__["__builtins__"] = safe
        exec(compile(raw, name + ".py", "exec"), module.__dict__)
        loaded.append(module)
    yield tuple(loaded)
    assert denied == []


class VirtualIO:
    """Cooperative caller-owned session, with explicit injected faults."""

    def __init__(self, files):
        self.files = dict(files)
        self.calls = []
        self.handles = {}
        self.closed = []
        self.raise_at = None
        self.open_return = None
        self.close_return = True
        self.metadata_change = None
        self.read_change = None
        self.owner_seen = None

    def _call(self, name, *args):
        self.calls.append((name,) + args)
        if name == self.raise_at:
            raise OSError("injected fault")

    def open(self, path, owner):
        self._call("open", path, owner)
        self.owner_seen = owner
        if self.open_return is not None:
            return self.open_return
        assert path in self.files  # Never fall back to real file IO.
        handle = object()
        self.handles[handle] = {"path": path, "offset": 0, "inspects": 0}
        return {"handle": handle, "owner": owner}

    def inspect(self, handle):
        self._call("inspect", handle)
        info = self.handles[handle]
        info["inspects"] += 1
        value = {"path": info["path"], "identity": info["path"].encode("ascii")[-128:],
                 "size": len(self.files[info["path"]]), "regular": True, "reparse": False}
        if self.metadata_change:
            self.metadata_change(info, value)
        return value

    def read(self, handle, size):
        self._call("read", handle, size)
        info = self.handles[handle]
        raw = self.files[info["path"]][info["offset"]:info["offset"] + size]
        info["offset"] += len(raw)
        return self.read_change(info, size, raw) if self.read_change else raw

    def close(self, handle):
        self._call("close", handle)
        assert handle not in self.closed
        self.closed.append(handle)
        return self.close_return


def fixture(modules, maximum=False):
    entry, reader_module = modules
    files = {}
    source_pins, review_pins = [], []
    for paths, pins, cap in ((SOURCES, source_pins, 262144), (REVIEWS, review_pins, 131072)):
        for index, path in enumerate(paths):
            raw = bytes([65 + index]) * (cap if maximum else 19 + index)
            files[path] = raw
            pins.append({"path": path, "bytes": len(raw), "sha256": digest(raw)})
    command, environment = entry.launch_buffers("C:\\FixtureWindows")
    packet = {
        "issuer": "PM", "task": "OCR-001", "owner": "05", "scope": "PRE_CREATE_READ_ONLY",
        "cycle_id": "control-reader-fixture", "attempt_id": "fixture-attempt", "nonce": "fixture-nonce",
        "sources": source_pins, "reviews": review_pins,
        "contents": [
            {"path": entry.L, "bytes": 1, "sha256": "a" * 64},
            {"path": entry.CFG, "bytes": 1, "sha256": "b" * 64},
            {"path": entry.LOCK, "bytes": 7299, "sha256": entry.LOCK_SHA},
            {"path": entry.MANIFEST, "bytes": 1, "sha256": entry.MANIFEST_SHA}],
        "request": entry.runtime_request("control-reader-fixture"),
        "code_sha256": digest(entry.CODE8.encode("ascii")), "system_root": "C:\\FixtureWindows",
        "command_pin": {"bytes": len(command), "sha256": digest(command)},
        "environment_pin": {"bytes": len(environment), "sha256": digest(environment)},
        "claim_path": P + "/.orchestration/reports/fixture-claim.json",
        "result_path": P + "/.orchestration/reports/fixture-result.json",
        "cancel_authorized": False,
        "counts": {"children": 1, "timeout_ms": 5000, "output_bytes": 4096, "polls": 512,
                   "metadata": 28, "content_identity": 16, "read_file": 46, "data_bytes": 2251014,
                   "eof_request_bytes": 8, "cancel": 1, "release": 1},
        "operation_set": None}
    activation = {key: packet[key] for key in (
        "sources", "reviews", "cycle_id", "attempt_id", "nonce", "operation_set")}
    raw = encode(packet)
    if maximum:
        raw += b" " * (32768 - len(raw))
    files[PACKET] = raw
    activation["packet_sha256"] = digest(raw)
    io = VirtualIO(files)
    owner = object()
    reader = reader_module.ControlReader(entry, entry.StrictCodec(json), digest, io, owner)
    return reader, io, activation, packet


def run(case):
    reader, io, activation, packet = case
    return reader.collect(encode(activation))


def repacket(case):
    reader, io, activation, packet = case
    raw = encode(packet)
    io.files[PACKET] = raw
    activation["packet_sha256"] = digest(raw)


def test_import_and_construction_have_no_port_effects(modules):
    reader, io, _, _ = fixture(modules)
    assert io.calls == []
    assert reader.last_result is None


@pytest.mark.parametrize("maximum", [False, True])
def test_valid_fixed_reads_and_exact_bounds_without_native_promotion(modules, maximum, record_testsuite_property):
    case = fixture(modules, maximum)
    reader, io, activation, _ = case
    result = run(case)
    assert result.consistent is True
    assert result.reason == "OBSERVED_CONSISTENT_UNAUTHENTICATED"
    assert result.native_status == "NOT_READY"
    assert result.provenance == "INJECTED_IO_UNAUTHENTICATED"
    assert result.packet_sha256 == activation["packet_sha256"]
    assert result.expected_activation_sha256 == digest(encode(activation))
    record_testsuite_property("virtual_control_fixture_maximum_" + str(maximum), encode({
        "provenance": "IN_MEMORY_FIXTURE_REAL_SHA256", "activation_sha256": digest(encode(activation)),
        "files": [{"path": path, "bytes": len(raw), "sha256": digest(raw)}
                  for path, raw in io.files.items()], "counts": result.counts}).decode("ascii"))
    assert [call[1] for call in io.calls if call[0] == "open"] == [PACKET] + SOURCES + REVIEWS
    assert result.counts == {"open": 8, "inspect": 16, "read": 33 if maximum else 16,
                             "close": 8, "data_bytes": sum(map(len, io.files.values())),
                             "eof_request_bytes": 8}
    if maximum:
        assert result.counts["data_bytes"] == 1605632
    assert len(io.closed) == 8 and not result.unresolved_leases and not result.unconfirmed_open
    assert all(call[2] <= 65536 for call in io.calls if call[0] == "read")
    assert all(o["consistent"] and o["raw"] == io.files[o["path"]] for o in result.observations)
    assert all(lease["owned"] and lease["close_attempted"] for lease in result.leases)
    with pytest.raises(ValueError, match="single-use"):
        reader.collect(encode(activation))
    assert result is reader.last_result
    assert result.counts["open"] == 8


@pytest.mark.parametrize("activation", [b"", b"x" * 16385, b"[]", b'{"a":1,"a":2}', b'{"a":1.5}', "wrong-type"])
def test_bad_activation_has_no_io(modules, activation):
    reader, io, _, _ = fixture(modules)
    result = reader.collect(activation)
    assert not result.consistent and io.calls == []


def test_missing_owner_has_no_io(modules):
    case = fixture(modules)
    case[0].owner = None
    assert run(case).reason == "OWNER_REQUIRED"
    assert case[1].calls == []


@pytest.mark.parametrize("kind", ["foreign-source", "foreign-review", "duplicate-review", "bad-packet-hash", "wrong-nonce", "wrong-size-type"])
def test_validator_rejects_before_any_pin_open(modules, kind):
    case = fixture(modules)
    _, io, activation, packet = case
    if kind == "foreign-source":
        packet["sources"][0]["path"] = P + "/outside.py"
    elif kind == "foreign-review":
        packet["reviews"][0]["path"] = "C:/foreign/review.md"
    elif kind == "duplicate-review":
        packet["reviews"][1]["path"] = packet["reviews"][0]["path"]
    elif kind == "wrong-size-type":
        packet["sources"][0]["bytes"] = True
    repacket(case)
    if kind == "bad-packet-hash":
        activation["packet_sha256"] = "0" * 64
    if kind == "wrong-nonce":
        activation["nonce"] = "other-expected-nonce"
    result = run(case)
    assert not result.consistent and result.reason == "PACKET_REJECTED"
    assert [c[1] for c in io.calls if c[0] == "open"] == [PACKET]
    assert len(io.closed) == 1 and not result.unresolved_leases


@pytest.mark.parametrize("field,value", [("size", 32769), ("size", 0), ("size", True),
                                         ("path", "C:/foreign/packet.json"), ("identity", b""),
                                         ("identity", b"x" * 129), ("regular", False), ("reparse", True)])
def test_rejected_metadata_closes_without_data_read(modules, field, value):
    case = fixture(modules)
    case[1].metadata_change = lambda info, metadata: metadata.update({field: value})
    result = run(case)
    assert result.reason == "METADATA_REJECTED" and not result.consistent
    assert result.counts["read"] == 0 and result.counts["close"] == 1


def test_source_size_mismatch_stops_before_its_data_read(modules):
    case = fixture(modules)
    case[1].files[SOURCES[0]] += b"extra"
    result = run(case)
    assert result.reason == "SIZE_MISMATCH"
    assert result.counts == {"open": 2, "inspect": 3, "read": 2, "close": 2,
                             "data_bytes": len(case[1].files[PACKET]), "eof_request_bytes": 1}


@pytest.mark.parametrize("kind,reason", [("short", "SHORT_READ"), ("oversize", "READ_RETURN_INVALID"),
                                       ("wrong-type", "READ_RETURN_INVALID"), ("extra-eof", "EOF_UNCONFIRMED")])
def test_partial_and_invalid_read_results_stop_without_retry(modules, kind, reason):
    case = fixture(modules)

    def change(info, size, raw):
        if kind == "short" and raw:
            return raw[:-1]
        if kind == "oversize":
            return b"x" * (size + 1)
        if kind == "wrong-type":
            return bytearray(raw)
        return b"x" if not raw else raw

    case[1].read_change = change
    result = run(case)
    assert result.reason == reason and not result.consistent
    assert result.counts["open"] == result.counts["close"] == 1
    assert result.counts["read"] == (2 if kind == "extra-eof" else 1)
    if kind == "short":
        assert result.observations[0]["raw"] == case[1].files[PACKET][:-1]


def test_identity_change_rejected_after_same_handle_inspection(modules):
    case = fixture(modules)

    def change(info, metadata):
        if info["inspects"] == 2:
            metadata["identity"] = b"replacement"

    case[1].metadata_change = change
    result = run(case)
    assert result.reason == "IDENTITY_CHANGED" and result.counts["open"] == 1
    inspections = [c[1] for c in case[1].calls if c[0] == "inspect"]
    assert len(inspections) == 2 and inspections[0] is inspections[1]
    assert not result.unresolved_leases


def test_later_chunk_truncation_preserves_prior_bytes_and_stops(modules):
    case = fixture(modules, maximum=True)

    def change(info, size, raw):
        if info["path"] == SOURCES[0] and info["offset"] > 65536:
            return b""
        return raw

    case[1].read_change = change
    result = run(case)
    assert result.reason == "SHORT_READ" and not result.consistent
    assert result.observations[-1]["raw"] == b"A" * 65536
    assert result.counts == {"open": 2, "inspect": 3, "read": 4, "close": 2,
                             "data_bytes": 32768 + 65536, "eof_request_bytes": 1}


def test_same_size_content_substitution_fails_real_sha256(modules):
    case = fixture(modules)
    case[1].files[SOURCES[0]] = b"z" * 19
    result = run(case)
    assert result.reason == "CONTENT_MISMATCH"
    assert len(case[1].closed) == 2 and result.counts["open"] == 2
    assert result.observations[-1]["sha256"] == digest(b"z" * 19)


@pytest.mark.parametrize("operation", ["open", "inspect", "read", "close"])
def test_port_exceptions_keep_lifetime_evidence_without_retry(modules, operation):
    case = fixture(modules)
    case[1].raise_at = operation
    result = run(case)
    assert not result.consistent and result.exception_type == "OSError"
    assert result.counts["open"] == 1
    assert sum(c[0] == operation for c in case[1].calls) == 1
    if operation == "open":
        assert result.reason == "OPEN_EXCEPTION" and result.unconfirmed_open
        assert not result.leases and result.counts["close"] == 0
    elif operation == "close":
        assert result.reason == "CLOSE_UNCONFIRMED"
        assert len(result.unresolved_leases) == 1
        assert result.unresolved_leases[0]["close_attempted"]
    else:
        assert result.reason == operation.upper() + "_EXCEPTION"
        assert result.counts["close"] == 1 and not result.unresolved_leases


@pytest.mark.parametrize("close_return", [False, None, 1])
def test_close_requires_exact_confirmation_and_retains_handle(modules, close_return):
    case = fixture(modules)
    case[1].close_return = close_return
    result = run(case)
    assert not result.consistent and result.reason == "CLOSE_UNCONFIRMED"
    assert result.counts["open"] == result.counts["close"] == 1
    assert len(result.unresolved_leases) == 1
    assert result.unresolved_leases[0]["handle"] is next(iter(case[1].handles))


def test_partial_failure_and_close_uncertainty_both_preserved(modules):
    case = fixture(modules)
    case[1].read_change = lambda info, size, raw: raw[:-1]
    case[1].close_return = False
    result = run(case)
    assert result.reason == "SHORT_READ;CLOSE_UNCONFIRMED"
    assert result.observations[0]["raw"]
    assert len(result.unresolved_leases) == 1


@pytest.mark.parametrize("invalid", [False, True])
def test_foreign_or_invalid_lease_never_closed_or_adopted(modules, invalid):
    case = fixture(modules)
    returned = {"unexpected": object()} if invalid else {"handle": object(), "owner": object()}
    case[1].open_return = returned
    result = run(case)
    assert result.reason == ("OPEN_RETURN_INVALID" if invalid else "OWNERSHIP_UNCONFIRMED")
    assert result.unconfirmed_open and result.counts["close"] == result.counts["inspect"] == 0
    assert result.unresolved_leases[0]["returned"] is returned


def test_handle_reuse_never_receives_second_close(modules):
    case = fixture(modules)
    io = case[1]
    original = io.open

    def open_again(path, owner):
        if io.handles:
            io._call("open", path, owner)
            return {"handle": next(iter(io.handles)), "owner": owner}
        return original(path, owner)

    io.open = open_again
    result = run(case)
    assert result.reason == "HANDLE_REUSED"
    assert result.counts["open"] == 2 and result.counts["close"] == 1
    assert result.unconfirmed_open and len(result.unresolved_leases) == 1
