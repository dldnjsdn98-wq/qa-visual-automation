"""SOURCE+FAKE_PREPARATION; NOT_RUN until PM fixes source/command/effect gates.

Only this NEW module is proposed for the later focused invocation. It directly
loads four named source files; no worker package, old suite or payload runs.
All FFI, kernel, file bytes, claim operations, clocks and process results below
are in-memory models. Fixed lock/manifest digests are explicit fake hash-port
fixtures, not preimages or current content evidence. Real SHA-256 is used for
the packet, command, environment and all other fixture bytes. No native proof
or ABI qualification follows from these models.
"""

import builtins
import hashlib
import json
from pathlib import Path
from types import ModuleType, SimpleNamespace

import pytest


ROOT = Path(__file__).parents[2]
P = "C:/Dev/qa-visual-automation"
B = P + "/.pytest_cache/phase3-ocr-05"
L = P + "/.venv/Scripts/python.exe"
CFG = P + "/.venv/pyvenv.cfg"
LOCK = P + "/worker/ocr/requirements-windows.lock"
MANIFEST = B + "/windows-wheel-manifest.json"
TARGET = B + "/prototype-native-runtime-candidate-cpython31210"
V = "C:\\FixtureWindows"
DIRS = ["C:/", "C:/Dev", P, P + "/.pytest_cache", B, P + "/.venv", P + "/.venv/Scripts",
        B + "/windows-wheelhouse", P + "/worker", P + "/worker/ocr"]
NODES = DIRS + [L, LOCK, MANIFEST]
LOCK_HASH = "b51a4c325caf2bcfb6be89efa20168b77ae60d36ec9db11a2bee383ca67d4da6"
MANIFEST_HASH = "c3f263a6155e635379d118ea3d5b4c622d092f727967060d909a4f4c26f50c61"
PAYLOAD8 = (
    "import json,sys,struct,platform;"
    "sys.stdout.write(json.dumps({'executable':sys.executable.replace(chr(92),'/'),"
    "'implementation':'CPython' if sys.implementation.name=='cpython' else sys.implementation.name,"
    "'version':'.'.join(str(n) for n in sys.version_info[:3]),"
    "'system':'Windows' if sys.platform=='win32' else sys.platform,"
    "'machine':platform.machine(),'pointer_bits':struct.calcsize('P')*8,"
    "'prefix':sys.prefix.replace(chr(92),'/'),"
    "'base_prefix':sys.base_prefix.replace(chr(92),'/')},ensure_ascii=True))"
)


def _encode(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("ascii")


def _copy(value):
    if type(value) is dict:
        return {k: _copy(v) for k, v in value.items()}
    if type(value) is list:
        return [_copy(v) for v in value]
    return value


def _exact(actual, expected):
    assert type(actual) is type(expected)
    if type(expected) is dict:
        assert set(actual) == set(expected)
        for key in expected:
            _exact(actual[key], expected[key])
    elif type(expected) in (list, tuple):
        assert len(actual) == len(expected)
        for a, e in zip(actual, expected):
            _exact(a, e)
    elif expected is None or type(expected) is bool:
        assert actual is expected
    else:
        assert actual == expected


def _hash(raw):
    # A declared fake digest fixture for the two unavailable current payloads.
    # No filesystem read, alternate archive or actual payload is used.
    if raw == b"K" * 7299:
        return LOCK_HASH
    if raw == b"manifest-fixture" or raw == b"M" * 65536:
        return MANIFEST_HASH
    return hashlib.sha256(raw).hexdigest()


class _Digest:
    def __init__(self):
        self.raw = bytearray()

    def update(self, raw):
        assert type(raw) is bytes
        self.raw.extend(raw)

    def hexdigest(self):
        return _hash(bytes(self.raw))


class _Forbidden:
    def __init__(self):
        self.calls = []

    def __call__(self, *args, **kwargs):
        self.calls.append((args, kwargs))
        raise AssertionError("Real effect/import/old factory/old orchestrator prohibited")


def _load(name, forbidden, pin=None):
    relative = "worker/ocr/" + name + ".py"
    raw = (ROOT / relative).read_bytes()
    if pin is not None:
        assert len(raw) == pin[0] and hashlib.sha256(raw).hexdigest() == pin[1]
    safe = dict(vars(builtins))

    def imports(name, globals=None, locals=None, fromlist=(), level=0):
        if name == "json" and level == 0 and not fromlist:
            return json
        return forbidden(name, fromlist, level)

    safe["__import__"] = imports
    for key in ("open", "input", "exec", "eval", "compile", "breakpoint"):
        safe[key] = forbidden
    module = ModuleType("isolated_" + name)
    module.__dict__["__builtins__"] = safe
    exec(compile(raw, relative, "exec"), module.__dict__)
    for key in ("native_services_from_reviewed_packet", "_native_services_from_reviewed_packet",
                "_require_live_packet", "ProbeSupervisor", "FakeSupervisorServices", "_PopenRuntimeOps",
                "WindowsPrecreateBinding", "Win32MetadataReader", "FakeWindowsServices"):
        if key in module.__dict__:
            module.__dict__[key] = forbidden
    return module


@pytest.fixture
def modules():
    forbidden = _Forbidden()
    native = _load("preparation_native_entry", forbidden)
    binding = _load("preparation_windows_binding", forbidden,
                    (27063, "9338f17a131131448faa6971c980d3dc6195fdc891dd4a0d9c6b05a91b7ba3be"))
    supervisor = _load("preparation_probe_supervisor", forbidden,
                       (31356, "06d742e281e59697950d337411053c3d5c872bd37ad5e53e864bf71b7b44b728"))
    guard = _load("preparation_guard", forbidden,
                  (20910, "18bd7a2496a9122dd04e516cdb30dbbe7c2c981262804253949a2931e781a294"))
    state = SimpleNamespace(n=native, b=binding, s=supervisor, g=guard, forbidden=forbidden, environments=[])
    yield state
    assert forbidden.calls == []
    assert all(env.k.violations == [] for env in state.environments)


class _ScalarType(type):
    def __mul__(cls, count):
        width = cls.width

        class Array:
            item_width = width
            length = count

            def __init__(self, *values):
                self.values = list(values) if values else [0] * count
                assert len(self.values) == count

            @classmethod
            def from_buffer_copy(klass, raw):
                assert len(raw) == count * width
                return klass(*(int.from_bytes(raw[i:i + width], "little") for i in range(0, len(raw), width)))

            def __bytes__(self):
                return b"".join(int(value).to_bytes(width, "little") for value in self.values)

            def __iter__(self):
                return iter(self.values)

            def __getitem__(self, index):
                return self.values[index]

            def __setitem__(self, index, value):
                self.values[index] = value

        return Array


class _Scalar(metaclass=_ScalarType):
    width = 8

    def __init__(self, value=0):
        self.value = value


class _Structure:
    def __init__(self, *values):
        for index, (name, kind) in enumerate(self._fields_):
            if index < len(values):
                value = values[index]
            elif issubclass(kind, _Structure):
                value = kind()
            elif hasattr(kind, "item_width"):
                value = kind()
            else:
                value = 0
            setattr(self, name, value)


class _Buffer:
    def __init__(self, length):
        self.raw = b"\x00" * length


class _UnicodeBuffer:
    def __init__(self, length):
        self.value = ""


class _FFI:
    Structure = _Structure

    def __init__(self):
        self.error = 0
        for name, width in (("c_void_p", 8), ("c_wchar_p", 8), ("c_size_t", 8),
            ("c_uint64", 8), ("c_int64", 8), ("c_uint32", 4), ("c_int32", 4),
            ("c_uint16", 2), ("c_ubyte", 1), ("c_wchar", 2)):
            setattr(self, name, _ScalarType(name, (_Scalar,), {"width": width}))

    @staticmethod
    def POINTER(kind):
        return kind

    @staticmethod
    def byref(value):
        return value

    @staticmethod
    def cast(value, kind):
        return value

    @staticmethod
    def sizeof(value):
        kind = value if isinstance(value, type) else type(value)
        if hasattr(kind, "width"):
            return kind.width
        if hasattr(kind, "item_width"):
            return kind.item_width * kind.length
        return {"Security": 24, "Startup": 104, "StartupEx": 112, "ProcessInfo": 24,
                "ExtendedLimits": 144, "Accounting": 48, "FileInformation": 52,
                "FileIdInformation": 24}[kind.__name__]

    @staticmethod
    def create_string_buffer(length):
        return _Buffer(length)

    @staticmethod
    def create_unicode_buffer(length):
        # Legacy inherited launch would pass a command string: reject it.
        assert type(length) is int
        return _UnicodeBuffer(length)

    def get_last_error(self):
        return self.error


class _Function:
    def __init__(self, function):
        self.function = function

    def __call__(self, *args):
        return self.function(*args)


class _Kernel:
    def __init__(self, ffi):
        self.ffi = ffi
        self.records = {path: {"path": path, "id": index + 1, "directory": path in DIRS,
                              "body": b"", "reparse": False, "links": 1, "dirty": False}
                        for index, path in enumerate(NODES + [CFG])}
        for path, body in ((L, b"launcher-image-fixture"),
            (CFG, b"include-system-site-packages = false\r\n"), (LOCK, b"K" * 7299),
            (MANIFEST, b"manifest-fixture")):
            self.records[path]["body"] = body
        self.handles = {}
        self.next_handle = 100
        self.calls, self.creates, self.content_reads = [], [], []
        self.violations = []
        self.deny, self.close_fail = {}, set()
        self.fail_assign = self.fail_resume = self.fail_parent_close = False
        self.partial_create = False
        self.root_exited, self.job_active = True, 0
        self.stdout = _encode({"executable": L, "implementation": "CPython", "version": "3.12.10",
            "system": "Windows", "machine": "AMD64", "pointer_bits": 64,
            "prefix": P + "/.venv", "base_prefix": "C:/FixtureBase"})
        self.pipe_position = 0
        self.read_hook = self.before_create = None
        functions = {
            "CreateFileW": self._file, "GetFileInformationByHandle": self._information,
            "GetFileInformationByHandleEx": self._identity, "GetFinalPathNameByHandleW": self._final_path,
            "GetFileSizeEx": self._size, "SetFilePointerEx": self._position, "ReadFile": self._read,
            "CloseHandle": self._close, "CreateJobObjectW": lambda *a: self._handle("job"),
            "SetInformationJobObject": lambda *a: 1, "CreatePipe": self._pipe,
            "SetHandleInformation": self._inheritance, "InitializeProcThreadAttributeList": self._initialize,
            "UpdateProcThreadAttribute": self._attributes, "DeleteProcThreadAttributeList": lambda *a: None,
            "CreateProcessW": self._create, "AssignProcessToJobObject": self._assign,
            "IsProcessInJob": self._membership, "ResumeThread": self._resume,
            "WaitForSingleObject": lambda *a: 0 if self.root_exited else 258,
            "GetExitCodeProcess": self._exit_code, "QueryInformationJobObject": self._accounting,
            "PeekNamedPipe": self._peek, "TerminateJobObject": self._cancel,
        }
        for name, function in functions.items():
            def recorded(*args, name=name, function=function):
                self.calls.append((name, args))
                try:
                    return function(*args)
                except AssertionError:
                    self.violations.append(name)
                    raise
            setattr(self, name, _Function(recorded))

    def _handle(self, kind, record=None, inherit=False):
        self.next_handle += 1
        self.handles[self.next_handle] = {"kind": kind, "record": record, "position": 0, "inherit": inherit}
        return self.next_handle

    def _file(self, windows_path, access, share, security, disposition, flags, template):
        path = windows_path.replace("\\", "/")
        assert disposition == 3 and template is None
        if path == "NUL":
            assert access == 0x80000000 and share == 3 and security.inherit == 1
            return self._handle("stdin", inherit=True)
        assert path in NODES + [CFG, TARGET], "No discovery/outside/denied model path"
        assert access == (0x80000080 if path in (L, CFG, LOCK, MANIFEST) else 0x80)
        assert share == 1 and security is None
        assert flags == 0x00200000 | (0x02000000 if path in DIRS or path == TARGET else 0)
        if path in self.deny:
            self.ffi.error = self.deny[path]
            return None
        if path not in self.records:
            self.ffi.error = 2
            return None
        handle = self._handle("lease", self.records[path])
        self.handles[handle]["share"] = share
        return handle

    def try_replace(self, path):
        record = self.records[path]
        if any(e["kind"] == "lease" and e["record"] is record and e["share"] & 4 == 0
               for e in self.handles.values()):
            return False
        self.records[path] = {**record, "id": record["id"] + 999}
        return True

    def _information(self, handle, info):
        record = self.handles[handle]["record"]
        info.attributes = (0x10 if record["directory"] else 0) | (0x400 if record["reparse"] else 0)
        info.links = record["links"]
        return 1

    def _identity(self, handle, number, identity, size):
        assert number == 18 and size == 24
        record = self.handles[handle]["record"]
        identity.volume = 7
        for index, value in enumerate(record["id"].to_bytes(16, "little")):
            identity.identifier[index] = value
        return 1

    def _final_path(self, handle, buffer, capacity, flags):
        path = self.handles[handle]["record"]["path"]
        buffer.value = "\\\\?\\" + path.replace("/", "\\")
        assert capacity == 513 and flags == 0
        return len(buffer.value)

    def _size(self, handle, size):
        size.value = len(self.handles[handle]["record"]["body"])
        return 1

    def _position(self, handle, offset, result, origin):
        assert offset.value == 0 and result is None and origin == 0
        self.handles[handle]["position"] = 0
        return 1

    def _read(self, handle, buffer, count, received, overlapped):
        entry = self.handles[handle]
        assert overlapped is None
        if entry["kind"] == "pipe-read":
            data = self.stdout[self.pipe_position:self.pipe_position + count]
            self.pipe_position += len(data)
        else:
            record = entry["record"]
            if self.read_hook is not None:
                self.read_hook(record, entry, count)
            position = entry["position"]
            data = record["body"][position:position + count]
            entry["position"] += len(data)
            self.content_reads.append((record["path"], count, len(data)))
        buffer.raw = data + b"\x00" * (count - len(data))
        received.value = len(data)
        return 1

    def _close(self, handle):
        if handle in self.close_fail or (self.fail_parent_close and self.handles[handle]["kind"] == "pipe-write"):
            self.ffi.error = 5
            return 0
        assert handle in self.handles, "No double-close"
        del self.handles[handle]
        return 1

    def _pipe(self, read, write, security, size):
        assert security.inherit == 1 and size == 4096
        read.value = self._handle("pipe-read", inherit=True)
        write.value = self._handle("pipe-write", inherit=True)
        return 1

    def _inheritance(self, handle, mask, value):
        assert mask == 1 and value == 0
        self.handles[handle]["inherit"] = False
        return 1

    def _initialize(self, attributes, count, flags, needed):
        assert count == 1 and flags == 0
        if attributes is None:
            needed.value = 128
            self.ffi.error = 122
            return 0
        return 1

    def _attributes(self, attributes, flags, key, handles, size, previous, returned):
        assert flags == 0 and key == 0x00020002 and size == 16 and previous is returned is None
        attributes.allowed = list(handles)
        return 1

    def _create(self, app, command, process_security, thread_security, inherit, flags, environment,
                cwd, startup, process):
        assert command is not None and environment is not None
        self.creates.append({"application": app, "command": bytes(command), "environment": bytes(environment),
            "process_security": process_security, "thread_security": thread_security, "inherit": inherit,
            "flags": flags, "cwd": cwd, "allowed": list(startup.attributes.allowed),
            "stdin": startup.startup.stdin, "stdout": startup.startup.stdout, "stderr": startup.startup.stderr,
            "lease_handles": [h for h, e in self.handles.items() if e["kind"] == "lease"]})
        if self.before_create is not None:
            self.before_create()
        process.process, process.thread = self._handle("root"), self._handle("thread")
        if self.partial_create:
            self.ffi.error = 5
            return 0
        return 1

    def _assign(self, job, root):
        if self.fail_assign:
            self.ffi.error = 5
            return 0
        return 1

    def _membership(self, root, job, member):
        member.value = 1
        return 1

    def _resume(self, thread):
        return 0 if self.fail_resume else 1

    def _exit_code(self, root, code):
        code.value = 0
        return 1

    def _accounting(self, job, kind, info, size, returned):
        assert kind == 1 and size == 48
        info.active_processes = self.job_active
        returned.value = 48
        return 1

    def _peek(self, handle, a, b, c, available, d):
        remaining = len(self.stdout) - self.pipe_position
        if remaining == 0:
            self.ffi.error = 109
            return 0
        available.value = remaining
        return 1

    @staticmethod
    def _cancel(job, code):
        assert code == 0xC000013A
        return 1  # intentionally does NOT prove any termination


class _ClaimOS:
    O_CREAT, O_EXCL, O_WRONLY, O_BINARY = 1, 2, 4, 8

    def __init__(self):
        self.files, self.calls = {}, []
        self.exists = self.fail_write = self.fail_flush = self.fail_close = False

    def open(self, path, flags, mode):
        self.calls.append(("open", path, flags, mode))
        assert flags == 15 and mode == 0o600
        if self.exists or path in self.files:
            raise FileExistsError("fake claim exists")
        self.files[path] = b""
        self.path = path
        return 501

    def write(self, fd, raw):
        self.calls.append(("write", fd))
        assert fd == 501
        self.files[self.path] = raw[:1] if self.fail_write else raw
        return 1 if self.fail_write else len(raw)

    def fsync(self, fd):
        self.calls.append(("flush", fd))
        if self.fail_flush:
            raise OSError("fake flush unknown")

    def close(self, fd):
        self.calls.append(("close", fd))
        if self.fail_close:
            raise OSError("fake close unknown")


class _Boundary:
    def __init__(self, kernel):
        self.kernel, self.weak, self.hook = kernel, False, None
        self.checks = 0

    def confirm_holds(self, handles, launcher, packet_sha, cycle):
        self.checks += 1
        if self.hook is not None:
            self.hook(self)
        bound = not self.weak
        for handle in handles:
            entry = self.kernel.handles.get(handle)
            if entry is None or entry["inherit"] or entry["kind"] != "lease":
                bound = False
                continue
            record = entry["record"]
            if self.kernel.records.get(record["path"]) is not record or record["dirty"]:
                bound = False
        assert launcher == L
        return {"provenance": "FAKE_ORDINARY_SHARING_MODEL_ONLY", "packet_sha256": packet_sha,
                "cycle_id": cycle, "held_handles": list(handles), "name_bound": bound, "content_frozen": bound}


class _Clock:
    def __init__(self):
        self.value = 0.0

    def monotonic(self):
        return self.value


def _packet(kernel):
    source_paths = [P + "/" + path for path in (
        "worker/ocr/preparation_native_entry.py", "tests/ocr/test_preparation_native_entry.py",
        "worker/ocr/preparation_guard.py", "worker/ocr/preparation_windows_binding.py",
        "worker/ocr/preparation_probe_supervisor.py")]
    contents = [{"path": path, "bytes": len(kernel.records[path]["body"]), "sha256": _hash(kernel.records[path]["body"])}
                for path in (L, CFG, LOCK, MANIFEST)]
    command = ('"' + L + '" -I -S -B -c "' + PAYLOAD8 + '"').encode("utf-16-le") + b"\x00\x00"
    environment = ("SystemRoot=" + V + "\x00\x00").encode("utf-16-le")
    return {"issuer": "PM", "task": "OCR-001", "owner": "05", "scope": "PRE_CREATE_READ_ONLY",
        "cycle_id": "f1", "attempt_id": "fixture-attempt1", "nonce": "fixture-nonce1",
        "sources": [{"path": path, "bytes": 100, "sha256": "a" * 64} for path in source_paths],
        "reviews": [{"path": P + "/.orchestration/" + name, "bytes": 100, "sha256": "b" * 64}
                    for name in ("reports/fake-independent-source-review.md", "handoffs/fake-independent-source-review.md")],
        "contents": contents,
        "request": {"request_id": "precreate-runtime9:f1", "executable": L,
            "argv": [L, "-I", "-S", "-B", "-c", PAYLOAD8], "cwd": P, "timeout_ms": 5000, "max_output_bytes": 4096},
        "code_sha256": _hash(PAYLOAD8.encode("ascii")), "system_root": V,
        "command_pin": {"bytes": len(command), "sha256": _hash(command)},
        "environment_pin": {"bytes": len(environment), "sha256": _hash(environment)},
        "claim_path": P + "/.orchestration/reports/fake-precreate-claim.json",
        "result_path": P + "/.orchestration/reports/fake-precreate-result.json",
        "cancel_authorized": False, "operation_set": ["fixture-predecessor"],
        "counts": {"children": 1, "timeout_ms": 5000, "output_bytes": 4096, "polls": 512,
            "metadata": 28, "content_identity": 16, "read_file": 46, "data_bytes": 2251014,
            "eof_request_bytes": 8, "cancel": 1, "release": 1}}


def _activation(packet, raw):
    return {"packet_sha256": _hash(raw), **{key: _copy(packet[key]) for key in
        ("sources", "reviews", "cycle_id", "attempt_id", "nonce", "operation_set")}}


def _env(modules):
    ffi = _FFI()
    kernel = _Kernel(ffi)
    metadata = modules.n._FinitePrecreateMetadataOps(modules.b, ffi, kernel)
    claim, boundary, clock = _ClaimOS(), _Boundary(kernel), _Clock()
    codec = modules.n.StrictCodec(json)
    packet = _packet(kernel)
    job_factory = lambda seal: modules.n._ExactPrecreateJobOps(modules.s, ffi, kernel, seal)
    services = modules.n.FakeReadServices(codec, _hash, _Digest, modules.n._ExclusiveClaimStore(claim),
        metadata, job_factory, boundary, clock, modules.g)
    env = SimpleNamespace(m=modules, ffi=ffi, k=kernel, metadata=metadata, claim=claim, boundary=boundary,
        clock=clock, codec=codec, packet=packet, services=services, reader=modules.n.OwnedPrecreateRead(services))
    modules.environments.append(env)
    return env


def _run(env):
    raw = _encode(env.packet)
    return env.reader.collect_fake(raw, _activation(env.packet, raw))


def _assert_outer(result):
    assert result["provenance"] == "SOURCE_FAKE_PREPARATION_ONLY"
    for flag in ("native_ready", "live_authority", "real_observations", "execute", "install_allowed",
                 "registered", "qualified", "available", "admission"):
        assert result[flag] is False
    _exact(result["current_runtime"], {"state": "UNKNOWN", "value": None, "source_ref": None})
    assert result["current_quiescence"] == result["current_child_termination"] == "UNKNOWN"
    assert result["cleanup"] == "NONE" and result["partial_candidate"] == "KEEP_IF_PRESENT"


def test_native_default_cannot_be_enabled_by_packet_bool_or_fake_services(modules):
    class Untouchable:
        def __getattribute__(self, key):
            raise AssertionError("Native default inspected a caller token")
    expected = modules.n.OwnedPrecreateRead().collect()
    for token in (True, {}, {"native_authorized": True}, Untouchable()):
        result = modules.n.OwnedPrecreateRead(Untouchable()).collect(token, token)
        _exact(result, expected)
        _assert_outer(result)
        assert result["status"] == "NOT_READY" and result["effects"]["create_process_calls"] == 0
        assert "ENVIRONMENT_UNBOUND" in result["native_blockers"]


@pytest.mark.parametrize("fault", ["hash", "review", "cycle", "bool_timeout", "missing_B", "payload",
    "extra_subject", "environment", "environment_pin", "extra_key", "source_pin", "counts", "duplicate", "operation_set"])
def test_bad_packet_is_rejected_before_claim_and_all_kernel_effects(modules, fault):
    env = _env(modules)
    if fault == "review":
        env.packet["reviews"][0]["sha256"] = "c" * 64
    elif fault == "cycle":
        env.packet["cycle_id"] = "BAD"
    elif fault == "bool_timeout":
        env.packet["request"]["timeout_ms"] = True
    elif fault == "missing_B":
        env.packet["request"]["argv"].remove("-B")
    elif fault == "payload":
        env.packet["request"]["argv"][5] = "print('different')"
    elif fault == "extra_subject":
        env.packet["contents"].append({"path": P + "/outside.txt", "bytes": 1, "sha256": "a" * 64})
    elif fault == "environment":
        env.packet["system_root"] = None
    elif fault == "environment_pin":
        env.packet["environment_pin"]["sha256"] = "d" * 64
    elif fault == "extra_key":
        env.packet["native_authorized"] = True
    elif fault == "source_pin":
        env.packet["sources"][0]["path"] = P + "/worker/ocr/different.py"
    elif fault == "counts":
        env.packet["counts"]["children"] = 2
    raw = _encode(env.packet)
    activation = _activation(env.packet, raw)
    if fault == "hash":
        activation["packet_sha256"] = "0" * 64
    elif fault == "review":
        activation["reviews"][0]["sha256"] = "b" * 64
    elif fault == "operation_set":
        activation["operation_set"] = ["different-operation"]
    elif fault == "duplicate":
        raw = raw.replace(b'"issuer":"PM"', b'"issuer":"PM","issuer":"PM"')
        activation["packet_sha256"] = _hash(raw)
    result = env.reader.collect_fake(raw, activation)
    _assert_outer(result)
    assert result["issue"] == "PACKET_REJECTED"
    assert env.k.calls == [] and env.claim.calls == []


def test_full_fake_drives_actual_override_arguments_and_separates_current_facts(modules):
    env = _env(modules)
    result = _run(env)
    _assert_outer(result)
    assert result["status"] == "COMPLETE_FAKE_ONLY" and result["issue"] is None
    _exact(result["effects"], {"claim_attempts": 1, "create_process_calls": 1, "cancel_calls": 0, "release_calls": 1})
    assert len(env.k.creates) == 1
    capture = env.k.creates[0]
    _exact(capture["application"], L.replace("/", "\\"))
    _exact(capture["cwd"], P.replace("/", "\\"))
    _exact(capture["command"], ('"' + L + '" -I -S -B -c "' + PAYLOAD8 + '"').encode("utf-16-le") + b"\0\0")
    _exact(capture["environment"], ("SystemRoot=" + V + "\0\0").encode("utf-16-le"))
    assert capture["environment"].endswith(b"\0\0\0\0") and not capture["environment"].startswith(b"\xff\xfe")
    _exact(capture["flags"], 0x08080404)
    assert capture["process_security"] is capture["thread_security"] is None
    _exact(capture["inherit"], 1)
    _exact(capture["allowed"], [capture["stdout"], capture["stdin"]])
    assert capture["stdout"] == capture["stderr"]
    assert not set(capture["allowed"]) & set(capture["lease_handles"])
    names = [name for name, args in env.k.calls]
    assert names.index("CreateProcessW") < names.index("AssignProcessToJobObject") < names.index("ResumeThread")
    assert "TerminateJobObject" not in names
    assert [record["subject"] for record in result["fake_facts"]["pre"]["nodes"]] == NODES
    assert CFG not in NODES and len(NODES) == 13
    diag = result["diagnostics"]
    _exact(diag["logical_reads"], 28)
    _exact(diag["content_identity_checks"], 16)
    _exact(diag["read_file_calls"], 16)
    _exact(diag["eof_request_bytes"], 8)
    assert diag["successful_data_bytes"] == 2 * sum(len(env.k.records[p]["body"]) for p in (L, CFG, LOCK, MANIFEST))
    assert result["retained_leases"] == 0
    assert result["fake_facts"]["pre"]["quiescence"]["state"] == "UNKNOWN"
    assert result["fake_facts"]["pre"]["wheel_pin"]["state"] == "UNKNOWN"
    _exact(result["fake_plan"]["reasons"], [{"code": "EVIDENCE_UNKNOWN", "subject": "pre.quiescence"},
                                           {"code": "EVIDENCE_UNKNOWN", "subject": "pre.wheel_pin"}])
    before = len(env.k.calls), len(env.claim.calls)
    assert _run(env)["issue"] == "ENTRY_CONSUMED"
    assert (len(env.k.calls), len(env.claim.calls)) == before
    assert env.reader.collect()["status"] == "NOT_READY"  # fake success is never live authority


@pytest.mark.parametrize("fault", ["exists", "fail_write", "fail_flush", "fail_close"])
def test_claim_uncertainty_never_retries_or_observes(modules, fault):
    env = _env(modules)
    setattr(env.claim, fault, True)
    result = _run(env)
    assert result["issue"] == "CLAIM_UNCONFIRMED" and env.k.calls == []
    _assert_outer(result)
    assert _run(env)["issue"] == "ENTRY_CONSUMED"
    assert sum(call[0] == "open" for call in env.claim.calls) == 1
    assert sum(call[0] == "close" for call in env.claim.calls) <= 1
    if fault != "exists":
        assert env.packet["claim_path"] in env.claim.files


@pytest.mark.parametrize("fault", ["parent_denied", "parent_missing", "reparse", "hardlink", "weak",
                                  "same_id_bytes", "short", "size", "cfg_duplicate", "cfg_true"])
def test_content_and_namespace_failure_cannot_launch_or_manufacture_absence(modules, fault):
    env = _env(modules)
    if fault == "parent_denied":
        env.k.deny["C:/Dev"] = 5
    elif fault == "parent_missing":
        env.k.deny["C:/Dev"] = 3
    elif fault == "reparse":
        env.k.records[P]["reparse"] = True
    elif fault == "hardlink":
        env.k.records[L]["links"] = 2
    elif fault == "weak":
        env.boundary.weak = True
    elif fault in ("cfg_duplicate", "cfg_true"):
        body = (b"include-system-site-packages=false\ninclude-system-site-packages=false\n"
                if fault == "cfg_duplicate" else b"include-system-site-packages=true\n")
        env.k.records[CFG]["body"] = body
        env.packet = _packet(env.k)
    else:
        visits = [0]
        def mutate(record, entry, count):
            if record["path"] != L or entry["position"] != 0:
                return
            visits[0] += 1
            if fault == "same_id_bytes" and visits[0] == 2:
                record["body"] = b"X" * len(record["body"])
            elif fault == "short" and visits[0] == 1:
                record["body"] = record["body"][:-1]
            elif fault == "size" and visits[0] == 2:
                record["body"] += b"X"
        env.k.read_hook = mutate
    result = _run(env)
    _assert_outer(result)
    if fault in ("cfg_duplicate", "cfg_true"):
        assert result["status"] == "COMPLETE_FAKE_ONLY"
        if fault == "cfg_duplicate":
            assert result["fake_facts"]["pre"]["launcher_runtime"]["state"] == "UNKNOWN"
        else:
            assert result["fake_facts"]["pre"]["launcher_runtime"]["value"]["system_site_packages"] is True
            assert {"code": "RUNTIME_MISMATCH", "subject": "pre.launcher_runtime"} in result["fake_plan"]["reasons"]
        assert result["fake_plan"]["verdict"] == "BLOCKED"
    else:
        assert result["status"] == "STOPPED_FAKE_ONLY"
        assert result["effects"]["create_process_calls"] == 0 and env.k.creates == []
        assert result["fake_facts"] is None
        assert result["diagnostics"]["logical_reads"] <= 28
        assert result["diagnostics"]["read_file_calls"] <= 46
        assert result["diagnostics"]["content_identity_checks"] <= 16


@pytest.mark.parametrize("fault", ["partial_create", "fail_assign", "fail_resume", "fail_parent_close", "late_replacement"])
def test_partial_child_effects_are_not_rewritten_as_zero_and_leases_remain_owned(modules, fault):
    env = _env(modules)
    if fault == "late_replacement":
        def replace():
            replacement = _copy(env.k.records[L])
            replacement["id"] = 999
            env.k.records[L] = replacement
        env.k.before_create = replace
    else:
        setattr(env.k, fault, True)
    result = _run(env)
    _assert_outer(result)
    assert result["status"] == "STOPPED_FAKE_ONLY" and result["fake_facts"] is None
    assert result["effects"]["create_process_calls"] == len(env.k.creates) == 1
    assert env.reader.pending_session.root is not None and env.reader.pending_session.thread is not None
    assert result["retained_leases"] == 14 and result["owned_termination"] == "UNKNOWN"
    names = [name for name, args in env.k.calls]
    if fault != "fail_resume":
        assert "ResumeThread" not in names
    before = len(env.k.calls)
    assert _run(env)["issue"] == "ENTRY_CONSUMED" and len(env.k.calls) == before


@pytest.mark.parametrize("after_child", [False, True])
def test_lease_close_failure_consumed_once_and_never_publishes_observed_runtime(modules, after_child):
    env = _env(modules)
    def hook(boundary):
        if not after_child:
            boundary.weak = True
        env.k.close_fail.update(h for h, item in env.k.handles.items()
                                if item["kind"] == "lease" and item["record"]["path"] == L)
    env.boundary.hook = hook
    result = _run(env)
    _assert_outer(result)
    assert result["status"] == "STOPPED_FAKE_ONLY" and result["fake_facts"] is None
    assert result["effects"]["create_process_calls"] == int(after_child)
    lease = env.metadata.leases[L]
    assert lease.close_attempted is True and lease.closed is False
    before = len(env.k.calls)
    assert modules.n.close_lease_once(env.metadata, lease) is False
    assert len(env.k.calls) == before


def test_startup_actual_prefix_mismatch_remains_a_guard_blocker(modules):
    env = _env(modules)
    value = json.loads(env.k.stdout)
    value["prefix"] = value["base_prefix"]
    env.k.stdout = _encode(value)
    result = _run(env)
    assert result["status"] == "COMPLETE_FAKE_ONLY"
    assert result["fake_facts"]["pre"]["launcher_runtime"]["value"]["prefix"] == "C:/FixtureBase"
    assert {"code": "RUNTIME_MISMATCH", "subject": "pre.launcher_runtime"} in result["fake_plan"]["reasons"]
    _assert_outer(result)


@pytest.mark.parametrize("fault", ["old6", "extra", "nonzero", "no_eof", "job_active", "release_unknown", "cfg_unknown"])
def test_runtime9_needs_direct_eight_fields_cfg_and_owned_completion(modules, fault):
    raw = {"executable": L, "implementation": "CPython", "version": "3.12.10", "system": "Windows",
           "machine": "AMD64", "pointer_bits": 64, "prefix": P + "/.venv", "base_prefix": "C:/FixtureBase"}
    owned = {"exit_code": 0, "root_exited": True, "active_processes": 0, "eof": True, "released": True}
    cfg = b"include-system-site-packages = false\n"
    if fault == "old6":
        del raw["prefix"], raw["base_prefix"]
    elif fault == "extra":
        raw["system_site_packages"] = False
    elif fault == "nonzero":
        owned["exit_code"] = 1
    elif fault == "no_eof":
        owned["eof"] = False
    elif fault == "job_active":
        owned["active_processes"] = 1
    elif fault == "release_unknown":
        owned["released"] = False
    else:
        cfg = b"unrelated = value\n"
    ref = "fake-precreate-native-entry:f1:runtime"
    fact = modules.n.observe_runtime9(_encode(raw), cfg, owned, modules.n.StrictCodec(json), ref)
    _exact(fact, {"state": "UNKNOWN", "value": None, "source_ref": ref})


def test_separate_fake_comparison_and_operation_coverage_can_only_make_a_nonexecuting_plan(modules):
    env = _env(modules)
    def independent(admission):
        receipt = {"operation_id": "fixture-predecessor", "cycle_id": "f1", "packet_sha256": admission.packet_sha,
            "source_ref": "fake-precreate-independent:f1:record", "root_exited": True, "job_active": 0,
            "ownership": "CONFIRMED"}
        wheel = {"cycle_id": "f1", "packet_sha256": admission.packet_sha,
            "source_ref": "fake-precreate-independent:f1:comparison",
            "comparison": {"manifest_sha256": MANIFEST_HASH, "artifact_count": 74,
                "aggregate_bytes": 220256232, "comparison_mismatches": []}}
        return modules.n._FakeIndependentEvidence(admission, ["fixture-predecessor"], [receipt], wheel)
    env.services.independent = independent
    result = _run(env)
    _assert_outer(result)
    assert result["fake_plan"]["verdict"] == "PLAN_CREATE"
    _exact(result["fake_plan"]["reasons"], [])
    assert result["fake_plan"]["next_step"] == "CREATE_REQUIRES_SEPARATE_PACKET"
    assert result["fake_plan"]["execute"] is result["fake_plan"]["admission"] is False


def test_foreign_session_and_one_use_seal_fail_without_second_process_attempt(modules):
    env = _env(modules)
    result = _run(env)
    assert result["status"] == "COMPLETE_FAKE_ONLY"
    job, session = env.reader.pending_job, env.reader.pending_session
    before = len(env.k.calls)
    with pytest.raises((ValueError, modules.n.NotReady)):
        job.new_session("f1", modules.n.runtime_request("f1"))
    with pytest.raises((ValueError, modules.n.NotReady)):
        job.create_suspended(session)
    with pytest.raises((ValueError, modules.n.NotReady)):
        job.create_suspended(object())
    assert len(env.k.calls) == before and job.create_process_calls == 1


def test_four_ceiling_files_use_exact_content_budget_and_separate_pipe_reads(modules):
    env = _env(modules)
    env.k.records[L]["body"] = b"Z" * 1048576
    prefix = b"include-system-site-packages = false\n"
    env.k.records[CFG]["body"] = prefix + b"#" * (4096 - len(prefix))
    env.k.records[MANIFEST]["body"] = b"M" * 65536
    env.packet = _packet(env.k)
    result = _run(env)
    assert result["status"] == "COMPLETE_FAKE_ONLY"
    _exact(result["diagnostics"]["successful_data_bytes"], 2251014)
    _exact(result["diagnostics"]["read_file_calls"], 46)
    _exact(result["diagnostics"]["eof_request_bytes"], 8)
    assert len(env.k.content_reads) == 46
    # Runtime stdout uses the separately budgeted owned pipe, not file proof.
    assert sum(name == "ReadFile" for name, args in env.k.calls) == 47
    _assert_outer(result)


@pytest.mark.parametrize("fault", ["content_denied", "identity_mismatch", "replaced_before_launch"])
def test_expected_pins_and_fake_name_replacement_do_not_replace_current_bytes_identity_or_holds(modules, fault):
    env = _env(modules)
    if fault == "content_denied":
        def denied(*args):
            env.ffi.error = 5
            return 0
        env.k.ReadFile.function = denied
    elif fault == "identity_mismatch":
        original = env.k.GetFileInformationByHandleEx.function
        def mismatch(handle, number, identity, size):
            ok = original(handle, number, identity, size)
            if env.metadata.identity_checks and env.k.handles[handle]["record"]["path"] == L:
                identity.identifier[0] = 99
            return ok
        env.k.GetFileInformationByHandleEx.function = mismatch
    else:
        def replace(boundary):
            if boundary.checks == 1:
                env.k.records[L] = {**env.k.records[L], "id": 999}
        env.boundary.hook = replace
    result = _run(env)
    _assert_outer(result)
    assert result["effects"]["create_process_calls"] == 0 and result["fake_facts"] is None
    assert result["status"] == "STOPPED_FAKE_ONLY"
    if fault == "content_denied":
        assert result["diagnostics"]["successful_data_bytes"] == 0
        assert {"operation": "ReadFile", "subject": L, "winerror": 5} in result["diagnostics"]["errors"]


@pytest.mark.parametrize("authorized", [False, True])
def test_poll_cap_and_packet_cancel_are_not_termination_or_new_attempt_authority(modules, authorized):
    env = _env(modules)
    env.k.root_exited, env.k.job_active = False, 1
    env.packet["cancel_authorized"] = authorized
    result = _run(env)
    assert result["issue"] == "POLL_LIMIT"
    _exact(result["diagnostics"]["owned"]["polls"], 512)
    assert result["owned_termination"] == "UNKNOWN" and result["effects"]["release_calls"] == 0
    assert env.reader.cancel_pending_fake_once() is authorized
    assert env.reader.cancel_pending_fake_once() is False
    _exact(env.reader.cancel_calls, int(authorized))
    assert sum(name == "TerminateJobObject" for name, args in env.k.calls) == int(authorized)
    assert result["current_child_termination"] == "UNKNOWN" and result["retained_leases"] == 14
    assert _run(env)["issue"] == "ENTRY_CONSUMED"


def test_exact_5000ms_after_observation_preserves_effects_and_blocks_final_observation(modules):
    env = _env(modules)
    original = env.k.QueryInformationJobObject.function
    def expires(*args):
        result = original(*args)
        env.clock.value = 5.0
        return result
    env.k.QueryInformationJobObject.function = expires
    result = _run(env)
    _assert_outer(result)
    assert result["issue"] == "TIME_LIMIT" and result["fake_facts"] is None
    assert result["effects"]["create_process_calls"] == 1 and result["retained_leases"] == 14


def test_claim_is_fully_flushed_and_closed_before_the_first_observation_effect(modules):
    env = _env(modules)
    original = env.k.CreateFileW.function
    def claimed_first(*args):
        assert [row[0] for row in env.claim.calls] == ["open", "write", "flush", "close"]
        return original(*args)
    env.k.CreateFileW.function = claimed_first
    assert _run(env)["status"] == "COMPLETE_FAKE_ONLY"


@pytest.mark.parametrize("fault", ["command", "environment"])
def test_actual_ffi_buffer_corruption_is_checked_before_createprocess(modules, fault):
    env = _env(modules)
    class CorruptType(_ScalarType):
        def __mul__(cls, count):
            array = super().__mul__(count)
            class CorruptArray(array):
                @classmethod
                def from_buffer_copy(klass, raw):
                    environment = raw.startswith("SystemRoot=".encode("utf-16-le"))
                    if (fault == "environment") == environment:
                        raw = b"!\x00" + raw[2:]
                    return super().from_buffer_copy(raw)
            return CorruptArray
    env.ffi.c_uint16 = CorruptType("c_uint16", (_Scalar,), {"width": 2})
    result = _run(env)
    assert result["issue"] == "ACTUAL_LAUNCH_PIN_MISMATCH"
    assert result["effects"]["create_process_calls"] == 0 and env.k.creates == []
    _assert_outer(result)


@pytest.mark.parametrize("path", [L, P + "/.venv"])
def test_ordinary_fake_sharing_model_denies_replacement_while_handles_are_held(modules, path):
    env = _env(modules)
    denied = []
    original = env.k.records[path]
    def attempt(boundary):
        held = [e for e in env.k.handles.values() if e["kind"] == "lease" and e["record"] is original]
        assert held
        # The fake shareREAD model rejects the prospective write/delete open.
        assert env.k.try_replace(path) is False
        denied.append(path)
        assert env.k.records[path] is original
    env.boundary.hook = attempt
    result = _run(env)
    assert denied and result["status"] == "COMPLETE_FAKE_ONLY"
    assert result["effects"]["create_process_calls"] == 1
    _assert_outer(result)


def test_native_looking_runtime_ref_and_actionable_guard_return_are_rejected(modules):
    env = _env(modules)
    owned = {"exit_code": 0, "root_exited": True, "active_processes": 0, "eof": True, "released": True}
    fact = modules.n.observe_runtime9(env.k.stdout, env.k.records[CFG]["body"], owned,
        env.codec, "win32-precreate:f1:runtime")
    _exact(fact, {"state": "UNKNOWN", "value": None, "source_ref": None})
    env.services.guard = SimpleNamespace(evaluate_preparation=lambda *args: {"execute": True})
    result = _run(env)
    _assert_outer(result)
    assert result["issue"] == "GUARD_RESULT_INVALID" and result["fake_facts"] is result["fake_plan"] is None
    assert result["effects"]["create_process_calls"] == result["effects"]["release_calls"] == 1
