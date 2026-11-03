"""Bounded, single-use control-input acquisition through explicit injected ports.

No imports, default OS adapter, native composition or capability issuance.
The caller supplies the accepted preparation_native_entry module, its StrictCodec,
a pure sha256(bytes)->hex port, an IO session and an opaque ownership token.
Expected activation is separately supplied ASCII JSON bytes, never a host lookup.

IO contract: open(path, owner) returns exactly {handle, owner}, at offset zero,
with a fresh caller-owned handle. inspect(handle) returns exactly
{path, identity: bytes[1..128], size: int, regular: bool, reparse: bool}.
read(handle, n) returns exact bytes, up to n; short reads fail without retry.
close(handle) returns True only on confirmed closure. Each owned fresh handle
gets at most one close attempt. Failed/foreign opens and failed closes remain
unresolved in the result for the caller; no finalizer or automatic retry exists.

Every observation, including ownership/identity/close claims, is INJECTED and
UNAUTHENTICATED. This assumes cooperative ports and ordinary Python values;
it does not protect against hostile in-process Python or uncontrolled mappings.
Before/after handle metadata and byte hashes establish only observed consistency,
not name continuity, trusted activation, native enforcement or future validity.
"""

CHUNK_BYTES = 65536
MAX_DATA_BYTES = 1605632
MAX_READ_CALLS = 33
PROVENANCE = "INJECTED_IO_UNAUTHENTICATED"


class _Failure(Exception):
    pass


class ReadResult:
    """Evidence, including unresolved lifetime; never a native admission token."""

    def __init__(self):
        self.provenance = PROVENANCE
        self.consistent = False
        self.native_status = "NOT_READY"
        self.reason = "NOT_STARTED"
        self.exception_type = None
        self.unconfirmed_open = False
        self.expected_activation_sha256 = None
        self.packet_sha256 = None
        self.observations = []
        self.leases = []
        self.counts = {"open": 0, "inspect": 0, "read": 0, "close": 0,
                       "data_bytes": 0, "eof_request_bytes": 0}

    @property
    def unresolved_leases(self):
        return tuple(lease for lease in self.leases if not lease["close_confirmed"])


class ControlReader:
    """One explicit collection, without default construction effects.

    Maximum: 8 opens, 16 inspections, 33 reads, 8 close attempts,
    1,605,632 retained data bytes plus eight one-byte EOF requests.
    Calls are synchronous; an injected port must itself provide bounded latency.
    No cancellation/timeout/native guarantees are supplied by this pure reader.
    """

    def __init__(self, entry, codec, sha256, io, owner):
        self.entry = entry
        self.codec = codec
        self.sha256 = sha256
        self.io = io
        self.owner = owner
        self.used = False
        self.last_result = None

    @staticmethod
    def _metadata(value, path, cap, expected_size):
        if (type(value) is not dict
                or set(value) != {"path", "identity", "size", "regular", "reparse"}
                or type(value["path"]) is not str or value["path"] != path
                or type(value["identity"]) is not bytes or not 0 < len(value["identity"]) <= 128
                or type(value["size"]) is not int or not 0 < value["size"] <= cap
                or value["regular"] is not True or value["reparse"] is not False):
            raise _Failure("METADATA_REJECTED")
        if expected_size is not None and value["size"] != expected_size:
            raise _Failure("SIZE_MISMATCH")
        # Detach from a cooperative port's subsequently mutated dictionary.
        return dict(value)

    def _call(self, result, operation, *args):
        result.counts[operation] += 1
        try:
            return getattr(self.io, operation)(*args)
        except Exception as error:
            result.exception_type = type(error).__name__
            raise _Failure(operation.upper() + "_EXCEPTION") from None

    def _read_file(self, result, path, cap, expected=None):
        observation = {"path": path, "provenance": PROVENANCE, "before": None,
                       "after": None, "raw": b"", "sha256": None, "consistent": False}
        result.observations.append(observation)
        # Exceptions/invalid returns may hide an acquisition: never guess or retry.
        result.unconfirmed_open = True
        opened = self._call(result, "open", path, self.owner)
        lease = {"returned": opened, "handle": None, "owned": False,
                 "close_attempted": False, "close_confirmed": False}
        result.leases.append(lease)
        if type(opened) is not dict or set(opened) != {"handle", "owner"} or opened["handle"] is None:
            raise _Failure("OPEN_RETURN_INVALID")
        handle = opened["handle"]
        lease["handle"] = handle
        if opened["owner"] is not self.owner:
            raise _Failure("OWNERSHIP_UNCONFIRMED")
        if any(prior["handle"] is handle for prior in result.leases[:-1]):
            raise _Failure("HANDLE_REUSED")
        lease["owned"] = True
        result.unconfirmed_open = False
        problem = None
        try:
            before = self._metadata(self._call(result, "inspect", handle), path, cap,
                                    None if expected is None else expected["bytes"])
            observation["before"] = before
            remaining = before["size"]
            while remaining:
                request = min(CHUNK_BYTES, remaining)
                raw = self._call(result, "read", handle, request)
                if type(raw) is not bytes or len(raw) > request:
                    raise _Failure("READ_RETURN_INVALID")
                observation["raw"] += raw
                result.counts["data_bytes"] += len(raw)
                if len(raw) != request:
                    raise _Failure("SHORT_READ")
                remaining -= len(raw)
            result.counts["eof_request_bytes"] += 1
            eof = self._call(result, "read", handle, 1)
            if type(eof) is not bytes or eof != b"":
                raise _Failure("EOF_UNCONFIRMED")
            after = self._metadata(self._call(result, "inspect", handle), path, cap,
                                   before["size"])
            observation["after"] = after
            if before != after:
                raise _Failure("IDENTITY_CHANGED")
            observation["sha256"] = self.sha256(observation["raw"])
            if expected is not None and observation["sha256"] != expected["sha256"]:
                raise _Failure("CONTENT_MISMATCH")
            observation["consistent"] = True
        except _Failure as error:
            problem = str(error)
        except Exception as error:
            result.exception_type = type(error).__name__
            problem = "OBSERVATION_EXCEPTION"
        finally:
            lease["close_attempted"] = True
            try:
                lease["close_confirmed"] = self._call(result, "close", handle) is True
            except _Failure:
                pass
        # Preserve both the read failure and lifetime uncertainty.
        if not lease["close_confirmed"]:
            raise _Failure((problem + ";" if problem else "") + "CLOSE_UNCONFIRMED")
        if problem:
            raise _Failure(problem)
        return observation["raw"]

    def collect(self, expected_activation):
        if self.used:
            raise ValueError("ControlReader is single-use; preserve last_result")
        self.used = True
        result = ReadResult()
        self.last_result = result
        try:
            if self.owner is None:
                raise _Failure("OWNER_REQUIRED")
            if (type(self.codec) is not self.entry.StrictCodec
                    or type(expected_activation) is not bytes
                    or not 0 < len(expected_activation) <= 16384):
                raise _Failure("ACTIVATION_REJECTED")
            activation = self.codec.loads(expected_activation)
            if type(activation) is not dict:
                raise _Failure("ACTIVATION_REJECTED")
            result.expected_activation_sha256 = self.sha256(expected_activation)
            packet_raw = self._read_file(result, self.entry.PACKET_PATH, 32768)
            admission = self.entry.validate_read_packet(packet_raw, activation, self.codec, self.sha256)
            if admission is None:
                raise _Failure("PACKET_REJECTED")
            packet = admission.packet
            result.packet_sha256 = admission.packet_sha
            # The accepted validator fixes the only seven subsequent paths/caps.
            # contents, claim/result paths, launcher and native adapters are unused.
            for field, cap in (("sources", 262144), ("reviews", 131072)):
                for pin in packet[field]:
                    self._read_file(result, pin["path"], cap, pin)
            result.consistent = True
            result.reason = "OBSERVED_CONSISTENT_UNAUTHENTICATED"
        except _Failure as error:
            result.reason = str(error)
        except Exception as error:
            result.reason = "INPUT_OR_VALIDATION_EXCEPTION"
            result.exception_type = type(error).__name__
        return result
