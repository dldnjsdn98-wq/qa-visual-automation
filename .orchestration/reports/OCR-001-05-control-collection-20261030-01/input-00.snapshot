"""Preparation-only composition of accepted control reader and OS provider.

No imports/default DLL/host access/native wiring. Dependencies are explicitly
supplied accepted modules and cooperative codec/hash/FFI/kernel ports. Expected
JSON bytes are separate from observed file bytes and are never issuer authority.
No guarantee against hostile Python/uncontrolled mappings, name races, existing
writable maps or unbounded synchronous latency. All lifetime evidence remains
caller-retained; this facade never retries, reopens, finalizes or auto-closes.
"""

PROVENANCE = "INJECTED_UNQUALIFIED_CONTROL_PREPARATION"
EXTERNAL_GUARANTEES = (
    "NATIVE_DLL_ABI_QUALIFICATION", "TRUSTED_ISSUER_CURRENT_PACKET_AND_REVIEWED_SOURCE_BINDING",
    "CURRENT_ENVIRONMENT_CONTENT_IDENTITIES", "ANCESTOR_NAME_CONTINUITY",
    "UNCONTROLLED_WRITABLE_MAPPING_EXCLUSION", "SYNCHRONOUS_CALL_WALL_LATENCY")


class _Stop(ValueError):
    pass


class FrozenSummary:
    """Ordinary read-only detached value tree; as_dict yields a fresh JSON tree.

    Immutability is a convenience for cooperative callers, not a Python sandbox.
    Live reader/provider evidence is intentionally held separately in the result.
    """
    __slots__ = ("_items",)

    def __init__(self, value):
        object.__setattr__(self, "_items", tuple((key, self._freeze(item)) for key, item in value.items()))

    def __setattr__(self, name, value):
        raise AttributeError("Preparation summary is read-only")

    @classmethod
    def _freeze(cls, value):
        if type(value) is dict:
            return cls(value)
        if type(value) in (list, tuple):
            return tuple(cls._freeze(item) for item in value)
        if value is None or type(value) in (str, int, bool):
            return value
        raise TypeError("Summary requires JSON-shaped values")

    def __getitem__(self, key):
        for name, value in self._items:
            if name == key:
                return value
        raise KeyError(key)

    def __iter__(self):
        return (key for key, value in self._items)

    def __len__(self):
        return len(self._items)

    @classmethod
    def _thaw(cls, value):
        if type(value) is cls:
            return value.as_dict()
        if type(value) is tuple:
            return [cls._thaw(item) for item in value]
        return value

    def as_dict(self):
        return {key: self._thaw(value) for key, value in self._items}


class PreparationResult:
    def __init__(self):
        self.session = self.reader = self.reader_result = None
        self._summary = None

    @property
    def summary(self):
        return self._summary


def _expected(entry, codec, raw):
    """Validate only the expected activation/scope using accepted entry helpers.

    Full observed packet validation remains solely validate_read_packet inside
    the accepted reader. No synthetic packet, duplicated contents contract or
    authority flag is fabricated to pre-admit expected data.
    """
    if type(codec) is not entry.StrictCodec or type(raw) is not bytes or not 0 < len(raw) <= 16384:
        raise _Stop("EXPECTED_INPUT_REJECTED")
    try:
        activation = entry._copy(codec.loads(raw))
    except Exception:
        raise _Stop("EXPECTED_JSON_REJECTED") from None
    if (not entry._keys(activation, ("packet_sha256", "sources", "reviews", "cycle_id", "attempt_id", "nonce", "operation_set"))
            or not entry._sha(activation["packet_sha256"]) or not entry._cycle(activation["cycle_id"])
            or not entry._text(activation["attempt_id"]) or not entry._text(activation["nonce"])):
        raise _Stop("EXPECTED_ACTIVATION_REJECTED")
    operations = activation["operation_set"]
    if (operations is not None and (type(operations) is not list or not 0 < len(operations) <= 64
            or not all(entry._text(item) for item in operations) or len(set(operations)) != len(operations))):
        raise _Stop("EXPECTED_OPERATIONS_REJECTED")
    scope = [{"path": entry.PACKET_PATH, "cap": 32768}]
    for field, count, cap in (("sources", 5, 262144), ("reviews", 2, 131072)):
        records = activation[field]
        if type(records) is not list or len(records) != count:
            raise _Stop("EXPECTED_RECORDS_REJECTED")
        for index, pin in enumerate(records):
            if (not entry._keys(pin, ("path", "bytes", "sha256")) or not entry._path(pin["path"])
                    or type(pin["bytes"]) is not int or not 0 < pin["bytes"] <= cap or not entry._sha(pin["sha256"])):
                raise _Stop("EXPECTED_PIN_REJECTED")
            path = pin["path"]
            if (field == "sources" and path != entry.SOURCE_PATHS[index]
                    or field == "reviews" and not (path.startswith(entry.P + "/.orchestration/") and path.endswith(".md"))
                    or path.lower() in {record["path"].lower() for record in scope}):
                raise _Stop("EXPECTED_SCOPE_REJECTED")
            # Tighten acquisition caps to separately expected byte lengths.
            scope.append({"path": path, "cap": pin["bytes"]})
    return activation, scope


class ControlCollection:
    """Single explicit preparation flow. Construction only stores dependencies."""

    def __init__(self, entry, binding, reader, provider, codec, sha256, ffi, kernel):
        self.entry, self.binding, self.reader_module, self.provider_module = entry, binding, reader, provider
        self.codec, self.sha256, self.ffi, self.kernel = codec, sha256, ffi, kernel
        self.used = False
        self.last_result = None

    @staticmethod
    def _lifetime(result):
        session, read = result.session, result.reader_result
        if session is None:
            return "NO_SESSION"
        if (session.unresolved_leases or read is not None and (read.unconfirmed_open or read.unresolved_leases)):
            return "UNCONFIRMED"
        if not session.leases:
            return "NO_ACQUISITIONS"
        if not all(lease.acquisition == "OWNED" and lease.close_attempted and lease.closed for lease in session.leases):
            return "UNCONFIRMED"
        return "CLOSED_INJECTED"

    @staticmethod
    def _coherent(result, scope):
        session, read = result.session, result.reader_result
        if (session is None or read is None or session.stopped or session.errors
                or len(scope) != 8 or len(session.leases) != 8 or len(read.leases) != 8
                or len(read.observations) != 8):
            return False
        if not all(port["handle"] is lease and port["owned"] is True and port["close_confirmed"] is True
                   and port["close_attempted"] is True and lease.path == pin["path"]
                   and lease._session is session and observation["path"] == pin["path"]
                   and observation["consistent"] is True
                   for port, lease, pin, observation in zip(read.leases, session.leases, scope, read.observations)):
            return False
        logical, api = read.counts, session.counts
        return (logical["open"] == logical["close"] == api["CreateFileW"] == api["CloseHandle"] == 8
                and logical["inspect"] == api["GetFileInformationByHandle"] == api["GetFileInformationByHandleEx"]
                == api["GetFinalPathNameByHandleW"] == api["GetFileSizeEx"] == 16
                and logical["eof_request_bytes"] == 8 and logical["read"] == api["ReadFile"] <= 33
                and 0 < logical["data_bytes"] <= 1605632
                and session.returned_bytes == logical["data_bytes"]
                and session.requested_bytes == logical["data_bytes"] + 8 <= 1605640)

    def collect(self, expected_activation):
        if self.used:
            raise ValueError("ControlCollection is single-use; preserve last_result")
        self.used = True
        result = PreparationResult()
        self.last_result = result
        activation, scope, expected_sha = None, [], None
        stage, reason, exception_type = "EXPECTED_INPUT", "NOT_STARTED", None
        completed = False
        try:
            activation, scope = _expected(self.entry, self.codec, expected_activation)
            expected_sha = self.sha256(expected_activation)
            if not self.entry._sha(expected_sha):
                raise _Stop("EXPECTED_DIGEST_INVALID")
            stage = "PROVIDER_CONSTRUCTION"
            # The token is fresh, session-owned expected scope, never a caller grant.
            owner = object()
            result.session = self.provider_module.ControlOSSession(
                self.entry, self.binding, self.ffi, self.kernel, scope, owner)
            stage = "READER_CONSTRUCTION"
            result.reader = self.reader_module.ControlReader(self.entry, self.codec, self.sha256, result.session, owner)
            stage = "READER_COLLECTION"
            result.reader_result = result.reader.collect(expected_activation)
            if result.reader_result.consistent is not True:
                reason = result.reader_result.reason
            else:
                stage = "RECONCILIATION"
                if self._lifetime(result) != "CLOSED_INJECTED":
                    reason = "LIFETIME_UNCONFIRMED"
                elif not self._coherent(result, scope):
                    reason = "EVIDENCE_INCOHERENT"
                else:
                    stage, reason, completed = "COMPLETE", "PREPARATION_CONSISTENT_UNQUALIFIED", True
        except _Stop as error:
            reason = str(error)
        except Exception as error:
            reason, exception_type = "COLLECTION_EXCEPTION", type(error).__name__
            if result.reader is not None:
                result.reader_result = result.reader.last_result
        # Snapshot separately from retained live evidence. No reconciliation IO.
        read, session = result.reader_result, result.session
        result._summary = FrozenSummary({
            "provenance": PROVENANCE, "native_status": "NOT_READY", "execute": False, "authority": False,
            "preparation_complete": completed, "observed_consistent": read is not None and read.consistent is True,
            "stage": stage, "reason": reason, "exception_type": exception_type,
            "lifetime": self._lifetime(result), "external_guarantees": EXTERNAL_GUARANTEES,
            "budgets": {"logical": {"open": 8, "inspect": 16, "read": 33, "close": 8,
                                    "data_bytes": 1605632, "eof_request_bytes": 8},
                        "os_api": dict(self.provider_module.API_LIMITS), "requested_bytes": 1605640},
            "expected": {"activation_sha256": expected_sha,
                         "packet_sha256": None if activation is None else activation["packet_sha256"],
                         "scope": scope, "activation": activation},
            "reader": None if read is None else {
                "provenance": read.provenance, "reason": read.reason, "exception_type": read.exception_type,
                "counts": read.counts, "packet_sha256": read.packet_sha256,
                "unconfirmed_open": read.unconfirmed_open, "unresolved_leases": len(read.unresolved_leases),
                "observations": [{"path": item["path"], "bytes": len(item["raw"]), "sha256": item["sha256"],
                                  "consistent": item["consistent"]} for item in read.observations]},
            "provider": None if session is None else {
                "provenance": session.provenance, "stopped": session.stopped, "api_counts": session.counts,
                "requested_bytes": session.requested_bytes, "returned_bytes": session.returned_bytes,
                "diagnostic_calls": session.diagnostic_calls, "errors": session.errors,
                "unresolved_leases": len(session.unresolved_leases),
                "leases": [{"path": lease.path, "acquisition": lease.acquisition,
                            "known_numeric_handle": type(lease.handle) is int,
                            "close_attempted": lease.close_attempted, "closed": lease.closed,
                            "read_calls": lease.read_calls} for lease in session.leases]}})
        return result
