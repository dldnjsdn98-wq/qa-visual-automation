"""Unbound concrete Win32 control-file ports; injected FFI/kernel only.

No imports, default DLL load, host lookup, process, native composition or grant.
The accepted entry/binding modules are explicit dependencies. Scope is expected
data: packet + five sources + two reviews, never payload paths or authority.
All output is INJECTED_UNQUALIFIED, even with consistent OS-shaped responses.
This does not guarantee ancestor/name continuity, writable-map exclusion,
trusted activation, hard wall latency or protection from hostile Python.
"""

PROVENANCE = "INJECTED_UNQUALIFIED_CONTROL_OS"
API_LIMITS = {"CreateFileW": 8, "GetFileInformationByHandle": 16,
              "GetFileInformationByHandleEx": 16, "GetFinalPathNameByHandleW": 16,
              "GetFileSizeEx": 16, "ReadFile": 33, "CloseHandle": 8}


class ProviderError(RuntimeError):
    pass


class _Lease:
    def __init__(self, session, path, cap):
        self._session, self.path, self.cap = session, path, cap
        self.handle = None
        self.acquisition = "OPENING"
        self.closed = self.close_attempted = False
        self.metadata = None
        self.inspections = self.position = self.read_calls = 0
        self.eof_requested = False
        self.reads = []


class _Function:
    def __init__(self, session, name, function):
        self.session, self.name, self.function = session, name, function

    @property
    def argtypes(self):
        return self.function.argtypes

    @argtypes.setter
    def argtypes(self, value):
        self.function.argtypes = value

    @property
    def restype(self):
        return self.function.restype

    @restype.setter
    def restype(self, value):
        self.function.restype = value

    def __call__(self, *args):
        return self.session._invoke(self.name, self.function, args)


class _Kernel:
    def __init__(self, session, kernel):
        for name in API_LIMITS:
            setattr(self, name, _Function(session, name, getattr(kernel, name)))


class ControlOSSession:
    """Caller-owned, finite synchronous read session, compatible with ControlReader.

    allowed: list of exactly eight {path, cap} records in packet/source/review
    order; caps positive and no greater than 32768/262144/131072 respectively.
    Construction sets ABI declarations only. Operations require explicit calls.
    Each path can be opened once. Failures stop further acquisition/observation;
    already-owned leases can still get their single explicit close attempt.
    History survives closure and uncertainty; no destructor, reset or retry.

    Successful reader maximum: 113 API calls (8 create, 64 metadata, 33 read,
    8 close), distinct from 8/16/33/8 reader-port counts. Read request budget
    1,605,640 bytes includes eight EOF requests. get_last_error is an injected
    diagnostic accessor, called immediately once per failed API response.
    """

    def __init__(self, entry, binding, ffi, kernel, allowed, owner):
        if owner is None or type(allowed) is not list or len(allowed) != 8:
            raise ValueError("Exact control scope and opaque owner required")
        scope = {}
        for index, record in enumerate(allowed):
            if type(record) is not dict or set(record) != {"path", "cap"}:
                raise ValueError("Invalid control scope record")
            path, cap = record["path"], record["cap"]
            limit = 32768 if index == 0 else 262144 if index < 6 else 131072
            if (not entry._path(path) or type(cap) is not int or not 0 < cap <= limit
                    or path.lower() in {p.lower() for p in scope}):
                raise ValueError("Invalid control scope path/cap")
            if index < 6:
                expected = entry.PACKET_PATH if index == 0 else entry.SOURCE_PATHS[index - 1]
                if path != expected:
                    raise ValueError("Fixed packet/source scope required")
            elif not path.startswith(entry.P + "/.orchestration/") or not path.endswith(".md"):
                raise ValueError("Review scope must be canonical project orchestration MD")
            scope[path] = cap
        # No DLL creation/call: these are properties of the explicitly supplied FFI.
        for name, size in (("c_void_p", 8), ("c_wchar_p", 8), ("c_uint32", 4),
                           ("c_int32", 4), ("c_uint64", 8), ("c_int64", 8),
                           ("c_ubyte", 1), ("c_wchar", 2)):
            if ffi.sizeof(getattr(ffi, name)) != size:
                raise ValueError("Unexpected control read ABI scalar layout")
        self.provenance, self.native_status = PROVENANCE, "NOT_READY"
        self._owner, self._scope, self.ffi = owner, scope, ffi
        self.leases, self.errors = [], []
        self.counts = {name: 0 for name in API_LIMITS}
        self.requested_bytes = self.returned_bytes = self.diagnostic_calls = 0
        self.stopped = False
        self.kernel = _Kernel(self, kernel)
        # Reuse ABI layouts and same-handle inspection; never use base.open().
        self.base = binding._CtypesWin32Ops(ffi, self.kernel)
        self.kernel.GetFileSizeEx.argtypes = [ffi.c_void_p, ffi.POINTER(ffi.c_int64)]
        self.kernel.GetFileSizeEx.restype = ffi.c_int32
        self.kernel.ReadFile.argtypes = [ffi.c_void_p, ffi.c_void_p, ffi.c_uint32,
                                        ffi.POINTER(ffi.c_uint32), ffi.c_void_p]
        self.kernel.ReadFile.restype = ffi.c_int32

    def _fail(self, reason, operation=None, exception=None, diagnostic=False):
        error = {"reason": reason, "operation": operation, "winerror": None,
                 "exception_type": None if exception is None else type(exception).__name__}
        self.stopped = True
        if diagnostic:
            self.diagnostic_calls += 1
            try:
                code = self.ffi.get_last_error()
                error["winerror"] = code if type(code) is int else None
            except Exception as failure:
                error["diagnostic_exception_type"] = type(failure).__name__
        self.errors.append(error)
        raise ProviderError(reason)

    def _invoke(self, name, function, args):
        if self.counts[name] >= API_LIMITS[name]:
            self._fail("API_BUDGET", name)
        self.counts[name] += 1  # Count attempted calls, including exceptions.
        try:
            value = function(*args)
        except Exception as error:
            self._fail("API_EXCEPTION", name, error, diagnostic=True)
        if name == "CreateFileW":
            # Preserve even malformed returns for caller acquisition reconciliation.
            self.leases[-1].handle = value
            if type(value) is not int or not 0 < value < 2**64 or value in (2**32 - 1, 2**64 - 1):
                self._fail("INVALID_HANDLE", name, diagnostic=True)
        elif name == "GetFinalPathNameByHandleW":
            if type(value) is not int or not 0 < value < 513:
                self._fail("FINAL_PATH_COUNT", name, diagnostic=True)
            if type(args[1].value) is not str or len(args[1].value) != value:
                self._fail("FINAL_PATH_LENGTH", name)
        elif type(value) is not int or value == 0:
            self._fail("API_FAILED", name, diagnostic=True)
        return value

    @property
    def unresolved_leases(self):
        return tuple(lease for lease in self.leases
                     if not lease.closed and lease.acquisition != "FAILED")

    def _held(self, lease, closing=False):
        if (type(lease) is not _Lease or lease._session is not self
                or not any(held is lease for held in self.leases)
                or lease.acquisition != "OWNED" or lease.closed or lease.close_attempted
                or self.base._subjects.get(lease.handle) != lease.path):
            self._fail("LEASE_UNCONFIRMED")
        if self.stopped and not closing:
            self._fail("SESSION_STOPPED")

    def open(self, path, owner):
        if (self.stopped or owner is not self._owner or type(path) is not str
                or path not in self._scope or any(lease.path == path for lease in self.leases)):
            self._fail("OPEN_SCOPE_OR_LIFETIME")
        lease = _Lease(self, path, self._scope[path])
        self.leases.append(lease)  # Preserve partial acquisition before the API.
        try:
            handle = self.kernel.CreateFileW(path.replace("/", "\\"), 0x80000080, 1,
                                             None, 3, 0x00200000, None)
        except ProviderError:
            lease.acquisition = "UNCERTAIN"
            raise
        lease.handle = handle
        if handle in self.base._subjects:
            lease.acquisition = "UNCERTAIN"
            self._fail("LIVE_NUMERIC_HANDLE_ALIAS", "CreateFileW")
        self.base._subjects[handle] = path
        lease.acquisition = "OWNED"
        return {"handle": lease, "owner": self._owner}

    def inspect(self, lease):
        self._held(lease)
        if lease.inspections >= 2:
            self._fail("INSPECT_BUDGET")
        lease.inspections += 1
        try:
            node = self.base.inspect(lease.handle)
            label = node["object_id"]
            if (node["path"] != lease.path or node["resolved_path"] != lease.path
                    or node["kind"] != "FILE" or node["reparse"] is not False
                    or node["hardlink_count"] != 1
                    or type(label) is not str or len(label) != 62
                    or not label.startswith("win32-fileid:") or label[29] != ":"
                    or any(c not in "0123456789abcdef" for c in label[13:29] + label[30:])):
                self._fail("CONTROL_METADATA_MISMATCH")
            size = self.ffi.c_int64()
            self.kernel.GetFileSizeEx(lease.handle, self.ffi.byref(size))
            if type(size.value) is not int or not 0 < size.value <= lease.cap:
                self._fail("CONTROL_SIZE_INVALID")
            metadata = {"path": lease.path, "identity": label.encode("ascii"),
                        "size": size.value, "regular": True, "reparse": False}
            if lease.metadata is not None and lease.metadata != metadata:
                self._fail("CONTROL_IDENTITY_OR_SIZE_CHANGED")
            if any(other is not lease and other.metadata is not None
                   and other.metadata["identity"] == metadata["identity"] for other in self.leases):
                self._fail("CONTROL_FILE_ALIAS")
            lease.metadata = dict(metadata)
            return metadata
        except ProviderError:
            raise
        except Exception as error:
            self._fail("INSPECT_EXCEPTION", exception=error)

    def read(self, lease, count):
        self._held(lease)
        if lease.metadata is None or type(count) is not int or not 0 < count <= 65536:
            self._fail("READ_INPUT_INVALID")
        remaining = lease.metadata["size"] - lease.position
        expected = min(65536, remaining) if remaining else 1
        if lease.eof_requested or count != expected or self.requested_bytes + count > 1605640:
            self._fail("READ_SCHEDULE_OR_BUDGET")
        eof = remaining == 0
        lease.eof_requested = eof
        lease.read_calls += 1
        self.requested_bytes += count
        evidence = {"requested": count, "eof": eof, "received": None, "raw": b"", "confirmed": False}
        lease.reads.append(evidence)
        try:
            buffer, received = self.ffi.create_string_buffer(count), self.ffi.c_uint32()
            try:
                self.kernel.ReadFile(lease.handle, buffer, count, self.ffi.byref(received), None)
            finally:
                # Even failed ReadFile may have returned partial data; retain it,
                # explicitly unconfirmed, without trusting an invalid count.
                evidence["received"] = received.value
                if (type(received.value) is int and 0 <= received.value <= count
                        and type(buffer.raw) is bytes and len(buffer.raw) == count):
                    evidence["raw"] = buffer.raw[:received.value]
            if (type(received.value) is not int or not 0 <= received.value <= count
                    or type(buffer.raw) is not bytes or len(buffer.raw) != count):
                self._fail("READ_OUTPUT_INVALID")
            raw = evidence["raw"]
            evidence["confirmed"] = True
            self.returned_bytes += len(raw)
            lease.position += len(raw)
            if (not eof and len(raw) != count) or (eof and raw):
                # Return observed bytes for ControlReader's partial-read evidence,
                # but permanently prevent subsequent acquisition/observation.
                self.stopped = True
                self.errors.append({"reason": "NON_EOF" if eof else "SHORT_READ", "operation": "ReadFile"})
            return raw
        except ProviderError:
            raise
        except Exception as error:
            self._fail("READ_EXCEPTION", exception=error)

    def close(self, lease):
        self._held(lease, closing=True)
        lease.close_attempted = True
        try:
            confirmed = self.base.close(lease.handle) is True
        except ProviderError:
            return False
        except Exception as error:
            self.errors.append({"reason": "CLOSE_EXCEPTION", "exception_type": type(error).__name__})
            self.stopped = True
            return False
        lease.closed = confirmed
        if not confirmed:
            self.stopped = True
        return confirmed
