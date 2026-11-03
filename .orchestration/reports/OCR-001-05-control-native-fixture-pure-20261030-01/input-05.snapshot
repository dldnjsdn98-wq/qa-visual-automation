"""New provider-only fake ABI/kernel suite, plus one small reader composition.

No ctypes import, DLL/native API, old suite import or live control/payload read.
The fake implements narrow APIs and independent C structure alignment arithmetic.
Source module import effects and unexpected FFI/kernel attributes are tripwired.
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
REVIEWS = [P + "/.orchestration/reports/provider-fixture-a.md", P + "/.orchestration/reports/provider-fixture-b.md"]
PATHS = [PACKET] + SOURCES + REVIEWS
CAPS = [32768] + [262144] * 5 + [131072] * 2
APIS = ["CreateFileW", "GetFileInformationByHandle", "GetFileInformationByHandleEx",
        "GetFinalPathNameByHandleW", "GetFileSizeEx", "ReadFile", "CloseHandle"]


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def encode(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("ascii")


class LoadedModules(list):
    pass


@pytest.fixture
def modules():
    denied = []

    def forbidden(*args, **kwargs):
        denied.append(args)
        raise AssertionError("Host/default/native/old-open effect forbidden")

    def imports(name, globals=None, locals=None, fromlist=(), level=0):
        if name == "json" and not fromlist and level == 0:
            return json
        return forbidden(name)

    modules = LoadedModules()
    modules.environments = []
    for name, size, sha in (
        ("preparation_native_entry", 48646, "f6b842381ade66e2140560f6e7358fc69ee24ad1fe5e333d5e899f4a23ef986e"),
        ("preparation_windows_binding", 27063, "9338f17a131131448faa6971c980d3dc6195fdc891dd4a0d9c6b05a91b7ba3be"),
        ("preparation_control_reader", 9228, "4f73f7b92e76e91be82d9f89a3a58d6c31ca5e66f273f0e63f51be90a459c3d3"),
        ("preparation_control_os_provider", None, None)):
        raw = (ROOT / "worker" / "ocr" / (name + ".py")).read_bytes()
        if sha:
            assert len(raw) == size and digest(raw) == sha
        safe = dict(vars(builtins))
        safe["__import__"] = imports
        for key in ("open", "input", "exec", "eval", "compile", "breakpoint"):
            safe[key] = forbidden
        module = ModuleType("isolated_" + name)
        module.__dict__["__builtins__"] = safe
        exec(compile(raw, name + ".py", "exec"), module.__dict__)
        modules.append(module)
    modules[1]._CtypesWin32Ops.open = forbidden  # Reuse inspect/layout, never old open.
    for module in modules[:2]:
        for name in ("_native_services_from_reviewed_packet", "native_services_from_reviewed_packet", "_require_live_packet"):
            if hasattr(module, name):
                setattr(module, name, forbidden)
    yield modules
    assert denied == []
    for ffi, kernel in modules.environments:
        assert ffi.violations == [] and kernel.violations == []


class ScalarMeta(type):
    def __mul__(kind, count):
        class Array:
            width = kind.width * count
            alignment = kind.alignment

            def __init__(self):
                self.items = [0] * count

            def __setitem__(self, index, value):
                self.items[index] = value

            def __bytes__(self):
                return bytes(self.items)
        return Array


class Scalar(metaclass=ScalarMeta):
    def __init__(self, value=0):
        self.value = value


class Structure:
    def __init__(self):
        for name, kind in self._fields_:
            setattr(self, name, kind() if hasattr(kind, "_fields_") or hasattr(kind, "alignment") and not issubclass(kind, Scalar) else 0)


class Ref:
    def __init__(self, target):
        self.target = target


class Buffer:
    def __init__(self, size):
        self.raw = b"\0" * size


class UnicodeBuffer:
    def __init__(self, size):
        self.capacity = size
        self.value = ""


class FakeFFI:
    Structure = Structure

    def __init__(self):
        self.error = 0
        self.trace = []
        self.violations = []
        self.size_override = {}
        for name, width in (("c_void_p", 8), ("c_wchar_p", 8), ("c_uint32", 4), ("c_int32", 4),
                            ("c_uint64", 8), ("c_int64", 8), ("c_ubyte", 1), ("c_wchar", 2)):
            setattr(self, name, ScalarMeta(name, (Scalar,), {"width": width, "alignment": width}))

    def __getattr__(self, name):
        self.violations.append(name)
        raise AssertionError("Unexpected FFI access: " + name)

    @staticmethod
    def POINTER(kind):
        return ("POINTER", kind)

    @staticmethod
    def byref(value):
        return Ref(value)

    def layout(self, kind):
        if hasattr(kind, "width"):
            return kind.width, kind.alignment
        cursor, alignment = 0, 1
        for _, field in kind._fields_:
            width, field_alignment = self.layout(field)
            alignment = max(alignment, field_alignment)
            cursor = (cursor + field_alignment - 1) // field_alignment * field_alignment + width
        return (cursor + alignment - 1) // alignment * alignment, alignment

    def sizeof(self, value):
        kind = value if isinstance(value, type) else type(value)
        return self.size_override.get(kind.__name__, self.layout(kind)[0])

    @staticmethod
    def create_string_buffer(size):
        assert type(size) is int and 0 < size <= 65536
        return Buffer(size)

    @staticmethod
    def create_unicode_buffer(size):
        assert size == 513
        return UnicodeBuffer(size)

    def get_last_error(self):
        self.trace.append("get_last_error")
        return self.error


class Function:
    def __init__(self, function):
        self.function = function

    def __call__(self, *args):
        return self.function(*args)


class FakeKernel:
    def __init__(self, ffi, files):
        self.ffi, self.files = ffi, dict(files)
        self.calls, self.violations = [], []
        self.handles = {}
        self.next_handle = 100
        self.open_value = "normal"
        self.fail = self.raise_at = None
        self.after_open_raise = False
        self.metadata = self.read_hook = None
        self.final_count = None
        for name, method in zip(APIS, (self.create, self.information, self.identity, self.final_path,
                                       self.size, self.read, self.close)):
            def invoke(*args, name=name, method=method):
                self.calls.append((name, args))
                self.ffi.trace.append(name)
                try:
                    if self.raise_at == name:
                        self.ffi.error = 87
                        raise OSError("injected API exception")
                    if self.fail == name and name != "ReadFile":
                        self.ffi.error = 5
                        return None if name == "CreateFileW" else 0
                    return method(*args)
                except AssertionError:
                    self.violations.append(name)
                    raise
            setattr(self, name, Function(invoke))

    def __getattr__(self, name):
        self.violations.append(name)
        raise AssertionError("Unexpected kernel API: " + name)

    def create(self, path, access, share, security, disposition, flags, template):
        path = path.replace("\\", "/")
        assert path in self.files
        assert (access, share, security, disposition, flags, template) == (0x80000080, 1, None, 3, 0x00200000, None)
        if self.open_value != "normal":
            return self.open_value
        handle = self.next_handle
        self.next_handle += 1
        self.handles[handle] = {"path": path, "position": 0, "id": PATHS.index(path) + 1,
                                "volume": 7, "attributes": 0, "links": 1,
                                "size": len(self.files[path]), "final": path}
        if self.after_open_raise:
            self.ffi.error = 87
            raise OSError("injected exception after hidden allocation")
        return handle

    def record(self, handle):
        record = self.handles[handle]
        if self.metadata:
            self.metadata(record)
        return record

    def information(self, handle, ref):
        assert isinstance(ref, Ref) and self.ffi.sizeof(ref.target) == 52
        record = self.record(handle)
        ref.target.attributes, ref.target.links = record["attributes"], record["links"]
        return 1

    def identity(self, handle, number, ref, size):
        assert number == 18 and size == 24 and isinstance(ref, Ref) and self.ffi.sizeof(ref.target) == 24
        record = self.record(handle)
        ref.target.volume = record["volume"]
        for index, value in enumerate(record["id"].to_bytes(16, "little")):
            ref.target.identifier[index] = value
        return 1

    def final_path(self, handle, buffer, capacity, flags):
        assert isinstance(buffer, UnicodeBuffer) and capacity == buffer.capacity == 513 and flags == 0
        buffer.value = "\\\\?\\" + self.record(handle)["final"].replace("/", "\\")
        return len(buffer.value) if self.final_count is None else self.final_count

    def size(self, handle, ref):
        assert isinstance(ref, Ref) and type(ref.target) is self.ffi.c_int64
        ref.target.value = self.record(handle)["size"]
        return 1

    def read(self, handle, buffer, count, ref, overlapped):
        assert isinstance(buffer, Buffer) and len(buffer.raw) == count and overlapped is None
        assert isinstance(ref, Ref) and type(ref.target) is self.ffi.c_uint32
        record = self.handles[handle]
        raw = self.files[record["path"]][record["position"]:record["position"] + count]
        buffer.raw, ref.target.value = raw + b"\0" * (count - len(raw)), len(raw)
        record["position"] += len(raw)
        if self.read_hook:
            self.read_hook(record, buffer, count, ref.target)
        if self.fail == "ReadFile":
            self.ffi.error = 123
            return 0
        return 1

    def close(self, handle):
        assert handle in self.handles, "Never double-close or close foreign numeric handle"
        del self.handles[handle]
        return 1


def environment(modules, files=None, mutate_scope=None, mutate_ffi=None):
    entry, binding, reader, provider = modules
    ffi = FakeFFI()
    scope = [{"path": path, "cap": cap} for path, cap in zip(PATHS, CAPS)]
    if mutate_scope:
        mutate_scope(scope)
    if mutate_ffi:
        mutate_ffi(ffi)
    kernel = FakeKernel(ffi, files or {path: b"control-bytes-12345" for path in PATHS})
    modules.environments.append((ffi, kernel))
    owner = object()
    session = provider.ControlOSSession(entry, binding, ffi, kernel, scope, owner)
    return session, kernel, ffi, owner


def acquire(case, path=PACKET):
    session, kernel, ffi, owner = case
    returned = session.open(path, owner)
    assert returned["owner"] is owner
    return returned["handle"]


def test_mapping_flags_layout_pointers_and_owned_same_handle(modules):
    case = environment(modules)
    session, kernel, ffi, owner = case
    assert kernel.calls == [] and ffi.trace == []
    assert session.native_status == "NOT_READY" and session.provenance == "INJECTED_UNQUALIFIED_CONTROL_OS"
    assert ffi.sizeof(session.base.Information) == 52 and ffi.sizeof(session.base.Identity) == 24
    assert kernel.CreateFileW.argtypes == [ffi.c_wchar_p, ffi.c_uint32, ffi.c_uint32, ffi.c_void_p,
                                           ffi.c_uint32, ffi.c_uint32, ffi.c_void_p]
    assert kernel.CreateFileW.restype is ffi.c_void_p
    assert kernel.GetFileSizeEx.argtypes == [ffi.c_void_p, ffi.POINTER(ffi.c_int64)]
    assert kernel.ReadFile.argtypes == [ffi.c_void_p, ffi.c_void_p, ffi.c_uint32, ffi.POINTER(ffi.c_uint32), ffi.c_void_p]
    assert kernel.ReadFile.restype is ffi.c_int32
    lease = acquire(case)
    before = session.inspect(lease)
    assert before == {"path": PACKET, "identity": b"win32-fileid:0000000000000007:01000000000000000000000000000000",
                       "size": 19, "regular": True, "reparse": False}
    assert session.read(lease, 19) == b"control-bytes-12345"
    assert session.read(lease, 1) == b""
    assert session.inspect(lease) == before
    assert session.close(lease) is True
    assert [c[0] for c in kernel.calls] == ["CreateFileW"] + APIS[1:5] + ["ReadFile", "ReadFile"] + APIS[1:5] + ["CloseHandle"]
    assert {c[1][0] for c in kernel.calls[1:]} == {100}
    assert session.leases == [lease] and not session.unresolved_leases and lease.closed
    assert not ffi.violations and not kernel.violations


@pytest.mark.parametrize("kind", ["payload", "unc", "device", "traversal", "foreign-review", "duplicate", "case-alias", "bad-cap", "bool-cap", "source-order", "extra-record"])
def test_scope_rejects_without_api_or_host_access(modules, kind):
    def change(scope):
        if kind == "payload": scope[1]["path"] = P + "/.venv/Scripts/python.exe"
        elif kind == "unc": scope[6]["path"] = "//server/share/a.md"
        elif kind == "device": scope[6]["path"] = P + "/.orchestration/NUL.md"
        elif kind == "traversal": scope[6]["path"] = P + "/.orchestration/../a.md"
        elif kind == "foreign-review": scope[6]["path"] = "C:/foreign/a.md"
        elif kind == "duplicate": scope[7] = dict(scope[6])
        elif kind == "case-alias": scope[7]["path"] = scope[6]["path"].upper()
        elif kind == "bad-cap": scope[0]["cap"] = 32769
        elif kind == "bool-cap": scope[0]["cap"] = True
        elif kind == "source-order": scope[1], scope[2] = scope[2], scope[1]
        else: scope.append(dict(scope[0]))
    with pytest.raises(ValueError):
        environment(modules, mutate_scope=change)


@pytest.mark.parametrize("name,size", [("c_void_p", 4), ("c_uint32", 8), ("c_wchar", 4), ("FileInformation", 56), ("FileIdInformation", 20)])
def test_bad_abi_layout_fails_before_kernel_calls(modules, name, size):
    with pytest.raises(ValueError):
        environment(modules, mutate_ffi=lambda ffi: ffi.size_override.update({name: size}))


@pytest.mark.parametrize("field,value", [("final", "C:/foreign/file.md"), ("final", "//server/file.md"),
                                        ("attributes", 0x10), ("attributes", 0x400), ("links", 2),
                                        ("size", -1), ("size", 0), ("size", True), ("size", 32769)])
def test_metadata_finalpath_file_reparse_link_size_rejection(modules, field, value):
    case = environment(modules)
    session, kernel, _, _ = case
    lease = acquire(case)
    kernel.handles[100][field] = value
    with pytest.raises(modules[3].ProviderError): session.inspect(lease)
    assert session.stopped and session.close(lease) is True
    assert len([c for c in kernel.calls if c[0] == "CreateFileW"]) == 1


@pytest.mark.parametrize("count", [0, 513, 999, 1, True])
def test_finalpath_count_and_buffer_length_checked(modules, count):
    case = environment(modules)
    lease = acquire(case)
    case[1].final_count = count
    with pytest.raises(modules[3].ProviderError): case[0].inspect(lease)
    assert case[0].close(lease) is True


@pytest.mark.parametrize("field", ["id", "volume", "size"])
def test_same_handle_identity_or_size_change_stops(modules, field):
    case = environment(modules)
    lease = acquire(case)
    case[0].inspect(lease)
    case[1].handles[100][field] += 1
    with pytest.raises(modules[3].ProviderError, match="CONTROL_IDENTITY_OR_SIZE_CHANGED"):
        case[0].inspect(lease)
    assert case[0].close(lease)


@pytest.mark.parametrize("operation", APIS[1:5])
def test_metadata_api_false_captures_error_immediately_then_closes(modules, operation):
    case = environment(modules)
    lease = acquire(case)
    case[1].fail = operation
    with pytest.raises(modules[3].ProviderError): case[0].inspect(lease)
    assert case[2].trace[-2:] == [operation, "get_last_error"]
    assert case[0].errors[-1]["winerror"] == 5
    assert case[0].close(lease)


@pytest.mark.parametrize("count", [0, -1, True, 65537, 18])
def test_read_schedule_rejected_before_readfile(modules, count):
    case = environment(modules)
    lease = acquire(case)
    case[0].inspect(lease)
    with pytest.raises(modules[3].ProviderError): case[0].read(lease, count)
    assert case[0].counts["ReadFile"] == 0 and case[0].close(lease)


def test_read_before_metadata_and_api_exception_have_no_fallback(modules):
    case = environment(modules)
    lease = acquire(case)
    with pytest.raises(modules[3].ProviderError, match="READ_INPUT_INVALID"):
        case[0].read(lease, 19)
    assert case[0].counts["ReadFile"] == 0 and case[0].close(lease)
    case = environment(modules)
    lease = acquire(case)
    case[0].inspect(lease)
    case[1].raise_at = "ReadFile"
    with pytest.raises(modules[3].ProviderError): case[0].read(lease, 19)
    assert case[2].trace[-2:] == ["ReadFile", "get_last_error"]
    assert case[0].errors[-1]["exception_type"] == "OSError"
    assert not lease.reads[-1]["confirmed"] and case[0].close(lease)


@pytest.mark.parametrize("kind", ["short", "oversize", "bool-count", "buffer-size", "false-partial", "extra-eof"])
def test_readfile_partial_invalid_failure_and_eof_evidence(modules, kind):
    case = environment(modules)
    session, kernel, ffi, _ = case
    lease = acquire(case)
    session.inspect(lease)

    def hook(record, buffer, count, received):
        if kind in ("short", "false-partial"): received.value = 4
        elif kind == "oversize": received.value = count + 1
        elif kind == "bool-count": received.value = True
        elif kind == "buffer-size": buffer.raw = b"bad"
        elif kind == "extra-eof" and count == 1:
            buffer.raw, received.value = b"x", 1

    kernel.read_hook = hook
    if kind == "false-partial": kernel.fail = "ReadFile"
    if kind in ("oversize", "bool-count", "buffer-size", "false-partial"):
        with pytest.raises(modules[3].ProviderError): session.read(lease, 19)
    else:
        raw = session.read(lease, 19)
        if kind == "short": assert raw == b"cont"
        else: assert session.read(lease, 1) == b"x"
    assert session.stopped
    if kind == "false-partial":
        assert lease.reads[-1]["raw"] == b"cont" and not lease.reads[-1]["confirmed"]
        assert session.errors[-1]["winerror"] == 123
        assert ffi.trace[-2:] == ["ReadFile", "get_last_error"]
    count_before = session.counts["ReadFile"]
    with pytest.raises(modules[3].ProviderError): session.read(lease, 1)
    assert session.counts["ReadFile"] == count_before and session.close(lease)


@pytest.mark.parametrize("kind", ["false", "exception"])
def test_close_uncertain_never_erases_or_retries(modules, kind):
    case = environment(modules)
    session, kernel, ffi, _ = case
    lease = acquire(case)
    if kind == "false": kernel.fail = "CloseHandle"
    else: kernel.raise_at = "CloseHandle"
    assert session.close(lease) is False
    assert lease.close_attempted and not lease.closed and session.unresolved_leases == (lease,)
    assert session.base._subjects[100] == PACKET
    assert ffi.trace[-2:] == ["CloseHandle", "get_last_error"]
    with pytest.raises(modules[3].ProviderError): session.close(lease)
    assert session.counts["CloseHandle"] == 1


@pytest.mark.parametrize("handle", [None, 0, -1, 2**32 - 1, 2**64 - 1, 2**64, True])
def test_invalid_numeric_handle_retains_return_without_adoption(modules, handle):
    case = environment(modules)
    case[1].open_value = handle
    with pytest.raises(modules[3].ProviderError): acquire(case)
    session = case[0]
    assert session.stopped and session.counts["CloseHandle"] == 0
    assert session.unresolved_leases[0].handle is handle
    assert session.unresolved_leases[0].acquisition == "UNCERTAIN"


def test_partial_acquisition_exception_retains_unknown_without_guess_or_retry(modules):
    case = environment(modules)
    case[1].after_open_raise = True
    with pytest.raises(modules[3].ProviderError): acquire(case)
    assert 100 in case[1].handles  # Fake hidden allocation is not adopted by provider.
    assert case[0].unresolved_leases[0].handle is None
    assert case[0].errors[-1]["exception_type"] == "OSError"
    with pytest.raises(modules[3].ProviderError): acquire(case)
    assert case[0].counts["CreateFileW"] == 1 and case[0].counts["CloseHandle"] == 0


@pytest.mark.parametrize("kind", ["owner", "foreign-path", "numeric", "foreign-session", "forged-lease"])
def test_foreign_inputs_blocked_before_api(modules, kind):
    case = environment(modules)
    session, kernel, _, owner = case
    if kind in ("owner", "foreign-path"):
        with pytest.raises(modules[3].ProviderError):
            session.open(PACKET if kind == "owner" else P + "/.venv/Scripts/python.exe", object() if kind == "owner" else owner)
        assert kernel.calls == []
    else:
        lease = acquire(case)
        if kind == "numeric": foreign = 100
        elif kind == "foreign-session": foreign = acquire(environment(modules))
        else: foreign = modules[3]._Lease(session, PACKET, 32768)
        before = len(kernel.calls)
        with pytest.raises(modules[3].ProviderError): session.inspect(foreign)
        assert len(kernel.calls) == before
        assert session.close(lease)


def test_recycled_numeric_handle_has_new_lease_and_old_lease_is_inert(modules):
    case = environment(modules)
    session, kernel, _, _ = case
    old = acquire(case)
    assert session.close(old)
    kernel.next_handle = 100
    new = acquire(case, SOURCES[0])
    assert old is not new and old.handle == new.handle == 100
    assert session.inspect(new)["path"] == SOURCES[0]
    before = len(kernel.calls)
    with pytest.raises(modules[3].ProviderError): session.close(old)
    assert len(kernel.calls) == before and not new.close_attempted
    assert session.close(new)


def test_live_handle_alias_keeps_uncertain_acquisition_and_original_owner(modules):
    case = environment(modules)
    session, kernel, _, _ = case
    first = acquire(case)
    kernel.open_value = 100
    with pytest.raises(modules[3].ProviderError, match="LIVE_NUMERIC_HANDLE_ALIAS"):
        acquire(case, SOURCES[0])
    assert session.base._subjects[100] == PACKET
    assert session.unresolved_leases[-1].acquisition == "UNCERTAIN"
    assert session.close(first)
    assert session.counts["CloseHandle"] == 1 and len(session.unresolved_leases) == 1


def test_metadata_alias_and_reopen_inspect_limits_stop_before_extra_api(modules):
    case = environment(modules)
    first = acquire(case)
    case[0].inspect(first)
    second = acquire(case, SOURCES[0])
    case[1].handles[101]["id"] = 1
    with pytest.raises(modules[3].ProviderError, match="CONTROL_FILE_ALIAS"):
        case[0].inspect(second)
    assert case[0].close(first) and case[0].close(second)
    case = environment(modules)
    lease = acquire(case)
    case[0].inspect(lease)
    case[0].inspect(lease)
    before = len(case[1].calls)
    with pytest.raises(modules[3].ProviderError, match="INSPECT_BUDGET"):
        case[0].inspect(lease)
    assert len(case[1].calls) == before and case[0].close(lease)
    before = len(case[1].calls)
    with pytest.raises(modules[3].ProviderError): acquire(case)
    assert len(case[1].calls) == before


def test_exact_maximum_provider_api_and_buffer_budgets(modules, record_testsuite_property):
    files = {path: bytes([65 + index]) * cap for index, (path, cap) in enumerate(zip(PATHS, CAPS))}
    case = environment(modules, files)
    session, kernel, ffi, _ = case
    for path, size in zip(PATHS, CAPS):
        lease = acquire(case, path)
        assert session.inspect(lease)["size"] == size
        remaining = size
        while remaining:
            count = min(65536, remaining)
            assert session.read(lease, count) == files[path][size - remaining:size - remaining + count]
            remaining -= count
        assert session.read(lease, 1) == b""
        assert session.inspect(lease)["size"] == size
        assert session.close(lease)
    assert session.counts == {"CreateFileW": 8, "GetFileInformationByHandle": 16,
                              "GetFileInformationByHandleEx": 16, "GetFinalPathNameByHandleW": 16,
                              "GetFileSizeEx": 16, "ReadFile": 33, "CloseHandle": 8}
    assert len(kernel.calls) == 113 and session.returned_bytes == 1605632 and session.requested_bytes == 1605640
    assert not session.unresolved_leases and not kernel.handles and not ffi.violations and not kernel.violations
    record_testsuite_property("maximum_provider_virtual_input", encode({
        "files": [{"path": path, "bytes": len(raw), "sha256": digest(raw)} for path, raw in files.items()],
        "api_counts": session.counts, "requested_bytes": session.requested_bytes,
        "returned_bytes": session.returned_bytes, "provenance": "FAKE_FFI_KERNEL_ONLY"}).decode("ascii"))


def test_one_minimal_reader_composition_stays_unqualified(modules, record_testsuite_property):
    entry, binding, reader, provider = modules
    files = {path: b"virtual-control-" + str(index).encode("ascii") for index, path in enumerate(SOURCES + REVIEWS)}
    pins = lambda paths: [{"path": path, "bytes": len(files[path]), "sha256": digest(files[path])} for path in paths]
    command, environment_bytes = entry.launch_buffers("C:\\FixtureWindows")
    packet = {"issuer": "PM", "task": "OCR-001", "owner": "05", "scope": "PRE_CREATE_READ_ONLY",
              "cycle_id": "provider-fixture", "attempt_id": "provider-test", "nonce": "virtual-nonce",
              "sources": pins(SOURCES), "reviews": pins(REVIEWS), "operation_set": None,
              "contents": [{"path": entry.L, "bytes": 1, "sha256": "a" * 64},
                           {"path": entry.CFG, "bytes": 1, "sha256": "b" * 64},
                           {"path": entry.LOCK, "bytes": 7299, "sha256": entry.LOCK_SHA},
                           {"path": entry.MANIFEST, "bytes": 1, "sha256": entry.MANIFEST_SHA}],
              "request": entry.runtime_request("provider-fixture"), "code_sha256": digest(entry.CODE8.encode("ascii")),
              "system_root": "C:\\FixtureWindows", "command_pin": {"bytes": len(command), "sha256": digest(command)},
              "environment_pin": {"bytes": len(environment_bytes), "sha256": digest(environment_bytes)},
              "claim_path": P + "/.orchestration/reports/provider-fixture-claim.json",
              "result_path": P + "/.orchestration/reports/provider-fixture-result.json", "cancel_authorized": False,
              "counts": dict(entry.COUNTS)}
    files[PACKET] = encode(packet)
    activation = {key: packet[key] for key in ("sources", "reviews", "cycle_id", "attempt_id", "nonce", "operation_set")}
    activation["packet_sha256"] = digest(files[PACKET])
    session, kernel, ffi, owner = environment(modules, files)
    result = reader.ControlReader(entry, entry.StrictCodec(json), digest, session, owner).collect(encode(activation))
    assert result.consistent and result.native_status == session.native_status == "NOT_READY"
    assert result.provenance == "INJECTED_IO_UNAUTHENTICATED"
    assert session.counts == {"CreateFileW": 8, "GetFileInformationByHandle": 16,
                              "GetFileInformationByHandleEx": 16, "GetFinalPathNameByHandleW": 16,
                              "GetFileSizeEx": 16, "ReadFile": 16, "CloseHandle": 8}
    assert not session.errors and not session.unresolved_leases and not kernel.handles
    assert not ffi.violations and not kernel.violations
    record_testsuite_property("one_minimal_composition_virtual_input", encode({
        "activation_sha256": digest(encode(activation)), "api_counts": session.counts,
        "files": [{"path": path, "bytes": len(raw), "sha256": digest(raw)} for path, raw in files.items()],
        "provenance": "FAKE_FFI_KERNEL_ONLY"}).decode("ascii"))
