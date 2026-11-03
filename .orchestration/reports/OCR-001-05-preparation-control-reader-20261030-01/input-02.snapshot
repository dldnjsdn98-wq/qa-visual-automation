"""SOURCE+FAKE preparation of one finite PRE_CREATE read.

No imports, FFI construction, files, claims or processes at module load.
The public native entry is NOT_READY: external admission and enforceable
native content/name continuity have not been supplied or qualified. Explicit
test ports exercise the concrete adapters below; they are not capabilities.
Accepted factories and their fake orchestrators are never called or patched.
"""

ENTRY_ID = "ocr31210-precreate-native-entry-v1-20261030-01"
P = "C:/Dev/qa-visual-automation"
B = P + "/.pytest_cache/phase3-ocr-05"
TARGET = B + "/prototype-native-runtime-candidate-cpython31210"
L = P + "/.venv/Scripts/python.exe"
CFG = P + "/.venv/pyvenv.cfg"
LOCK = P + "/worker/ocr/requirements-windows.lock"
MANIFEST = B + "/windows-wheel-manifest.json"
PACKET_PATH = P + "/.orchestration/handoffs/PM-ocr-precreate-exact-read-20261030-01.json"
LOCK_SHA = "b51a4c325caf2bcfb6be89efa20168b77ae60d36ec9db11a2bee383ca67d4da6"
MANIFEST_SHA = "c3f263a6155e635379d118ea3d5b4c622d092f727967060d909a4f4c26f50c61"
CODE8 = (
    "import json,sys,struct,platform;"
    "sys.stdout.write(json.dumps({'executable':sys.executable.replace(chr(92),'/'),"
    "'implementation':'CPython' if sys.implementation.name=='cpython' else sys.implementation.name,"
    "'version':'.'.join(str(n) for n in sys.version_info[:3]),"
    "'system':'Windows' if sys.platform=='win32' else sys.platform,"
    "'machine':platform.machine(),'pointer_bits':struct.calcsize('P')*8,"
    "'prefix':sys.prefix.replace(chr(92),'/'),"
    "'base_prefix':sys.base_prefix.replace(chr(92),'/')},ensure_ascii=True))"
)
DIRECTORIES = ("C:/", "C:/Dev", P, P + "/.pytest_cache", B, P + "/.venv",
               P + "/.venv/Scripts", B + "/windows-wheelhouse", P + "/worker", P + "/worker/ocr")
NODES = DIRECTORIES + (L, LOCK, MANIFEST)
CONTENT = (L, CFG, LOCK, MANIFEST)
CAPS = (1048576, 4096, 7299, 65536)
SOURCE_PATHS = tuple(P + "/" + path for path in (
    "worker/ocr/preparation_native_entry.py", "tests/ocr/test_preparation_native_entry.py",
    "worker/ocr/preparation_guard.py", "worker/ocr/preparation_windows_binding.py",
    "worker/ocr/preparation_probe_supervisor.py"))
COUNTS = {"children": 1, "timeout_ms": 5000, "output_bytes": 4096, "polls": 512,
          "metadata": 28, "content_identity": 16, "read_file": 46,
          "data_bytes": 2251014, "eof_request_bytes": 8, "cancel": 1, "release": 1}
_RUNTIME8 = ("executable", "implementation", "version", "system", "machine",
             "pointer_bits", "prefix", "base_prefix")
_INVALID = object()


def _text(value, limit=160):
    return type(value) is str and 0 < len(value) <= limit and all(32 <= ord(c) <= 126 for c in value)


def _sha(value):
    return type(value) is str and len(value) == 64 and all(c in "0123456789abcdef" for c in value)


def _keys(value, keys):
    return type(value) is dict and all(type(k) is str for k in value) and set(value) == set(keys)


def _cycle(value):
    return (_text(value, 64) and value[0] in "abcdefghijklmnopqrstuvwxyz0123456789"
            and all(c in "abcdefghijklmnopqrstuvwxyz0123456789._-" for c in value))


def _copy(value, depth=0, budget=None):
    if budget is None:
        budget = [12000]
    budget[0] -= 1
    if depth > 18 or budget[0] < 0:
        return _INVALID
    kind = type(value)
    if value is None or kind is bool:
        return value
    if kind is int:
        return value if -(2**63) <= value < 2**64 else _INVALID
    if kind is str:
        return value if len(value) <= 4096 and all(32 <= ord(c) <= 126 for c in value) else _INVALID
    if kind is bytes:
        return value if len(value) <= 32768 else _INVALID
    if kind in (list, tuple):
        if len(value) > 512:
            return _INVALID
        result = [_copy(item, depth + 1, budget) for item in value]
        return _INVALID if any(item is _INVALID for item in result) else result
    if kind is dict:
        if len(value) > 64 or not all(_text(k) for k in value):
            return _INVALID
        result = {k: _copy(item, depth + 1, budget) for k, item in value.items()}
        return _INVALID if any(item is _INVALID for item in result.values()) else result
    return _INVALID


def _typed_equal(left, right):
    if type(left) is not type(right):
        return False
    if type(left) is dict:
        return set(left) == set(right) and all(_typed_equal(left[k], right[k]) for k in left)
    if type(left) is list:
        return len(left) == len(right) and all(_typed_equal(a, b) for a, b in zip(left, right))
    return left == right


def _path(value):
    if not _text(value, 512) or value[:3] != "C:/":
        return False
    if value == "C:/":
        return True
    for part in value[3:].split("/"):
        if (not part or part in (".", "..") or part[-1] in ". "
                or any(c in part for c in '\\:%<>"|?*=')):
            return False
        stem = part.split(".", 1)[0].upper()
        if stem in ("CON", "PRN", "AUX", "NUL") or (
            len(stem) == 4 and stem[:3] in ("COM", "LPT") and stem[3] in "123456789"):
            return False
    return True


def runtime_request(cycle):
    if not _cycle(cycle):
        return None
    return {"request_id": "precreate-runtime9:" + cycle, "executable": L,
            "argv": [L, "-I", "-S", "-B", "-c", CODE8], "cwd": P,
            "timeout_ms": 5000, "max_output_bytes": 4096}


def launch_buffers(system_root):
    # The value is external packet data. No environment/host/default lookup.
    if not _text(system_root, 512) or not _path(system_root.replace("\\", "/")):
        return None
    if "/" in system_root or system_root == "C:\\":
        return None
    command = '"' + L + '" -I -S -B -c "' + CODE8 + '"'
    return command.encode("utf-16-le") + b"\x00\x00", ("SystemRoot=" + system_root + "\x00\x00").encode("utf-16-le")


class NotReady(ValueError):
    pass


class StrictCodec:
    """An explicitly supplied stdlib JSON port; duplicate/noninteger rejection."""
    def __init__(self, json_port):
        self.json = json_port

    @staticmethod
    def _pairs(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("Duplicate JSON key")
            result[key] = value
        return result

    @staticmethod
    def _noninteger(value):
        raise ValueError("Noninteger JSON number")

    def loads(self, raw):
        return self.json.loads(raw.decode("ascii"), object_pairs_hook=self._pairs,
                               parse_constant=self._noninteger, parse_float=self._noninteger)

    def dumps(self, value):
        return self.json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("ascii")


def _freeze(value):
    if type(value) is dict:
        return tuple((k, _freeze(value[k])) for k in sorted(value))
    if type(value) is list:
        return tuple(_freeze(item) for item in value)
    return value


class _Admission:
    """Expected-data consistency only, never a native authorization token."""
    def __init__(self, packet, digest):
        self._packet = _copy(packet)
        self.packet_sha = digest
        self.cycle = packet["cycle_id"]
        self.claimed = False

    @property
    def packet(self):
        return _copy(self._packet)


def validate_read_packet(raw, activation, codec, sha256):
    """Pure validation against a separately supplied fixed activation.

    No reads are performed here. json decoding must reject duplicate keys and
    nonfinite numbers (the supplied codec contract is checked by fake tests).
    Even a consistent activation is EXPECTED data, not a native capability.
    """
    if type(codec) is not StrictCodec or type(raw) is not bytes or not 0 < len(raw) <= 32768 or type(activation) is not dict:
        return None
    if not _keys(activation, ("packet_sha256", "sources", "reviews", "cycle_id", "attempt_id", "nonce", "operation_set")):
        return None
    if not _sha(activation["packet_sha256"]) or sha256(raw) != activation["packet_sha256"]:
        return None
    try:
        data = _copy(codec.loads(raw))
    except Exception:
        return None
    fields = ("issuer", "task", "owner", "scope", "cycle_id", "attempt_id", "nonce", "sources",
              "reviews", "contents", "request", "code_sha256", "system_root", "command_pin",
              "environment_pin", "claim_path", "result_path", "cancel_authorized", "counts", "operation_set")
    if not _keys(data, fields) or any(data[k] != v for k, v in (
        ("issuer", "PM"), ("task", "OCR-001"), ("owner", "05"), ("scope", "PRE_CREATE_READ_ONLY"))):
        return None
    if (not _cycle(data["cycle_id"]) or not _text(data["attempt_id"]) or not _text(data["nonce"])
        or any(data[k] != activation[k] for k in ("cycle_id", "attempt_id", "nonce"))
        or not _typed_equal(data["request"], runtime_request(data["cycle_id"]))
        or data["code_sha256"] != sha256(CODE8.encode("ascii"))
        or type(data["cancel_authorized"]) is not bool or not _typed_equal(data["counts"], COUNTS)):
        return None
    operations = data["operation_set"]
    if (not _typed_equal(operations, activation["operation_set"])
        or (operations is not None and (type(operations) is not list or not 0 < len(operations) <= 64
            or not all(_text(item) for item in operations) or len(set(operations)) != len(operations)))):
        return None
    for field, count, cap in (("sources", 5, 262144), ("reviews", 2, 131072)):
        records = data[field]
        if type(records) is not list or len(records) != count or not _typed_equal(records, activation[field]):
            return None
        paths = []
        for pin in records:
            if (not _keys(pin, ("path", "bytes", "sha256")) or not _path(pin["path"])
                or type(pin["bytes"]) is not int or not 0 < pin["bytes"] <= cap or not _sha(pin["sha256"])):
                return None
            paths.append(pin["path"])
        if len(set(paths)) != count:
            return None
        if field == "sources" and paths != list(SOURCE_PATHS):
            return None
        if field == "reviews" and not all(path.startswith(P + "/.orchestration/") and path.endswith(".md") for path in paths):
            return None
    contents = data["contents"]
    if type(contents) is not list or len(contents) != 4:
        return None
    for pin, path, cap in zip(contents, CONTENT, CAPS):
        if (not _keys(pin, ("path", "bytes", "sha256")) or pin["path"] != path
            or type(pin["bytes"]) is not int or not 0 < pin["bytes"] <= cap or not _sha(pin["sha256"])):
            return None
    if contents[2]["bytes"] != 7299 or contents[2]["sha256"] != LOCK_SHA or contents[3]["sha256"] != MANIFEST_SHA:
        return None
    for field in ("claim_path", "result_path"):
        path = data[field]
        if not _path(path) or not path.startswith(P + "/.orchestration/reports/") or not path.endswith(".json"):
            return None
    if data["claim_path"] == data["result_path"]:
        return None
    buffers = launch_buffers(data["system_root"])
    if buffers is None:
        return None
    for field, value in zip(("command_pin", "environment_pin"), buffers):
        if not _typed_equal(data[field], {"bytes": len(value), "sha256": sha256(value)}):
            return None
    return _Admission(data, activation["packet_sha256"])


class _ExclusiveClaimStore:
    """Explicit OS port only; no default import or actual store is supplied."""
    def __init__(self, os_port):
        self.ops = os_port
        self.used = False
        self.pending_fd = None
        self.close_attempted = False

    def create_new_and_flush(self, path, raw):
        if self.used or type(raw) is not bytes or not 0 < len(raw) <= 4096:
            return False
        self.used = True
        o = self.ops
        fd = None
        try:
            fd = o.open(path, o.O_CREAT | o.O_EXCL | o.O_WRONLY | o.O_BINARY, 0o600)
            self.pending_fd = fd
            if o.write(fd, raw) != len(raw):
                raise NotReady("CLAIM_WRITE_UNCONFIRMED")
            o.fsync(fd)
        except Exception:
            return False  # uncertain claim is preserved, never retried/deleted
        finally:
            if fd is not None:
                self.close_attempted = True
                try:
                    o.close(fd)
                    if self.pending_fd == fd:
                        self.pending_fd = None
                except Exception:
                    pass
        return self.pending_fd is None


def claim_read_once(admission, store, codec):
    if type(admission) is not _Admission or admission.claimed or type(store) is not _ExclusiveClaimStore:
        return False
    admission.claimed = True  # before any potentially partial effect
    raw = codec.dumps({"packet_sha256": admission.packet_sha, "cycle_id": admission.cycle,
                       "attempt_id": admission.packet["attempt_id"], "nonce": admission.packet["nonce"],
                       "entry_sha256": admission.packet["sources"][0]["sha256"]})
    return store.create_new_and_flush(admission.packet["claim_path"], raw)


def _node_valid(node, path, kind):
    return (_keys(node, ("path", "kind", "resolved_path", "object_id", "reparse", "hardlink_count"))
        and node["path"] == path and type(node["resolved_path"]) is str
        and node["resolved_path"].lower() == path.lower() and node["kind"] == kind
        and _text(node["object_id"]) and node["reparse"] is False
        and (node["hardlink_count"] is None if kind == "DIRECTORY" else
             type(node["hardlink_count"]) is int and node["hardlink_count"] == 1))


class _Lease:
    def __init__(self, owner, handle, path, content):
        self.owner, self.handle, self.path, self.content = owner, handle, path, content
        self.closed = self.close_attempted = False
        self.passes = []
        self.node = None


class _FinitePrecreateMetadataOps:
    """New finite open/read adapter reusing accepted ABI/inspect/close source."""
    def __init__(self, binding_module, ffi, kernel):
        self.base = binding_module._CtypesWin32Ops(ffi, kernel)
        self.ffi, self.kernel = ffi, kernel
        self.leases = {}
        self.logical_reads = self.identity_checks = self.read_calls = self.data_bytes = self.eof_requests = 0
        self.eof_returned = 0
        self.close_calls = 0
        self.metadata = []
        self.errors = []
        kernel.GetFileSizeEx.argtypes = [ffi.c_void_p, ffi.POINTER(ffi.c_int64)]
        kernel.GetFileSizeEx.restype = ffi.c_int32
        kernel.SetFilePointerEx.argtypes = [ffi.c_void_p, ffi.c_int64, ffi.c_void_p, ffi.c_uint32]
        kernel.SetFilePointerEx.restype = ffi.c_int32
        kernel.ReadFile.argtypes = [ffi.c_void_p, ffi.c_void_p, ffi.c_uint32, ffi.POINTER(ffi.c_uint32), ffi.c_void_p]
        kernel.ReadFile.restype = ffi.c_int32

    def open(self, path, content=False):
        allowed = CONTENT if content else NODES + (TARGET, CFG)
        if type(path) is not str or path not in allowed:
            raise NotReady("SUBJECT_NOT_ALLOWED")
        if path in self.leases:
            lease = self.leases[path]
            if lease.closed or lease.close_attempted or lease.content != (path in CONTENT):
                raise NotReady("LEASE_GAP")
            return lease
        # None security = non-inheritable. Content opens READ+ATTRIBUTES;
        # every lease shares READ only, never WRITE/DELETE fallback.
        is_content = path in CONTENT
        access = 0x80000080 if is_content else 0x80
        flags = 0x00200000 | (0x02000000 if path in DIRECTORIES or path == TARGET else 0)
        handle = self.kernel.CreateFileW(path.replace("/", "\\"), access, 1, None, 3, flags, None)
        if type(handle) is not int or handle <= 0 or handle in (2**32 - 1, 2**64 - 1):
            raise self.base._error()
        if handle in self.base._subjects:
            raise NotReady("HANDLE_ALIAS")
        self.base._subjects[handle] = path
        lease = _Lease(self, handle, path, is_content)
        self.leases[path] = lease
        return lease

    def _held(self, lease):
        if (type(lease) is not _Lease or lease.owner is not self or self.leases.get(lease.path) is not lease
            or lease.closed or lease.close_attempted or self.base._subjects.get(lease.handle) != lease.path):
            raise NotReady("LEASE_UNCONFIRMED")

    def read(self, path):
        if type(path) is not str or path not in NODES + (TARGET,) or self.logical_reads >= 28:
            raise NotReady("METADATA_LIMIT")
        self.logical_reads += 1
        try:
            lease = self.open(path)
            self._held(lease)
            node = self.base.inspect(lease.handle)
        except OSError as error:
            code = getattr(error, "winerror", None)
            self.errors.append({"operation": "metadata", "subject": path, "winerror": code if type(code) is int else None})
            if path == TARGET and code == 2 and all(p in self.leases for p in ("C:/", "C:/Dev", P, P + "/.pytest_cache", B)):
                return {"state": "MISSING", "value": None, "source_ref": None}
            raise
        kind = "DIRECTORY" if path in DIRECTORIES else "FILE"
        if path != TARGET and not _node_valid(node, path, kind):
            raise NotReady("NODE_UNCONFIRMED")
        if lease.node is not None and not _typed_equal(lease.node, node):
            raise NotReady("IDENTITY_CHANGED")
        lease.node = _copy(node)
        return {"state": "OBSERVED", "value": node, "source_ref": None}

    def content_identity(self, lease):
        self._held(lease)
        if not lease.content or self.identity_checks >= 16:
            raise NotReady("CONTENT_IDENTITY_LIMIT")
        self.identity_checks += 1
        node = self.base.inspect(lease.handle)
        if not _node_valid(node, lease.path, "FILE"):
            raise NotReady("CONTENT_IDENTITY_INVALID")
        if lease.node is not None and not _typed_equal(node, lease.node):
            raise NotReady("METADATA_CONTENT_IDENTITY_MISMATCH")
        if any(other is not lease and other.node is not None
               and other.node["object_id"] == node["object_id"] for other in self.leases.values()):
            raise NotReady("CONTENT_ALIAS")
        lease.node = _copy(node)
        size = self.ffi.c_int64()
        if not self.kernel.GetFileSizeEx(lease.handle, self.ffi.byref(size)) or type(size.value) is not int or size.value < 0:
            raise NotReady("CONTENT_SIZE_UNKNOWN")
        return {"node": node, "bytes": size.value}

    def _read(self, lease, count, eof=False):
        self._held(lease)
        if self.read_calls >= 46 or type(count) is not int or not 1 <= count <= 65536:
            raise NotReady("CONTENT_READ_LIMIT")
        if eof and self.eof_requests >= 8:
            raise NotReady("EOF_LIMIT")
        self.read_calls += 1
        self.eof_requests += int(eof)
        f = self.ffi
        buffer, received = f.create_string_buffer(count), f.c_uint32()
        if not self.kernel.ReadFile(lease.handle, buffer, count, f.byref(received), None):
            code = f.get_last_error()
            self.errors.append({"operation": "ReadFile", "subject": lease.path, "winerror": code if type(code) is int else None})
            raise self.base._error()
        if type(received.value) is not int or not 0 <= received.value <= count:
            raise NotReady("CONTENT_READ_INVALID")
        raw = buffer.raw[:received.value]
        if eof:
            self.eof_returned += len(raw)
            if raw:
                raise NotReady("CONTENT_EXTRA_BYTE")
        else:
            self.data_bytes += len(raw)
            if len(raw) != count or self.data_bytes > 2251014:
                raise NotReady("CONTENT_SHORT_OR_LIMIT")
        return raw


def open_content_lease(metadata, path):
    return metadata.open(path, content=True)


def hash_content_pass(metadata, lease, pin, digest_factory):
    metadata._held(lease)
    if (len(lease.passes) >= 2 or not _keys(pin, ("path", "bytes", "sha256")) or pin["path"] != lease.path
        or lease.path not in CONTENT or type(pin["bytes"]) is not int
        or not 0 < pin["bytes"] <= CAPS[CONTENT.index(lease.path)] or not _sha(pin["sha256"])):
        raise NotReady("CONTENT_PASS_INVALID")
    # Consume the pass before any read so partial failure cannot restart it.
    lease.passes.append(None)
    before = metadata.content_identity(lease)
    if before["bytes"] != pin["bytes"]:
        raise NotReady("CONTENT_SIZE_MISMATCH")
    if not metadata.kernel.SetFilePointerEx(lease.handle, metadata.ffi.c_int64(0), None, 0):
        raise NotReady("CONTENT_POSITION_UNKNOWN")
    digest, left, cfg = digest_factory(), pin["bytes"], bytearray()
    while left:
        raw = metadata._read(lease, min(65536, left))
        digest.update(raw)
        if lease.path == CFG:
            cfg.extend(raw)
        left -= len(raw)
    metadata._read(lease, 1, eof=True)
    after = metadata.content_identity(lease)
    proof = {"identity": after, "sha256": digest.hexdigest(), "cfg": bytes(cfg)}
    if not _typed_equal(before, after) or proof["sha256"] != pin["sha256"]:
        raise NotReady("CONTENT_CHANGED_OR_HASH_MISMATCH")
    if len(lease.passes) == 2 and not _typed_equal(lease.passes[0], proof):
        raise NotReady("CONTENT_PASS_CHANGED")
    lease.passes[-1] = proof
    return proof


def close_lease_once(metadata, lease):
    if type(lease) is not _Lease or lease.owner is not metadata or lease.close_attempted:
        return False
    lease.close_attempted = True
    metadata.close_calls += 1
    if metadata.base.close(lease.handle) is True:
        lease.closed = True
        return True
    return False


def collect_finite_nodes(metadata, admission, pass_number, previous=None):
    if pass_number not in (1, 2) or type(pass_number) is not int:
        raise NotReady("METADATA_PASS_INVALID")
    facts, identities = [], set()
    for path in NODES + (TARGET,):
        fact = metadata.read(path)
        fact["source_ref"] = "fake-precreate-native-entry:" + admission.cycle + ":node:" + str(len(facts))
        facts.append({"subject": path, "fact": fact})
        metadata.metadata.append(_copy(facts[-1]))
        if path == TARGET:
            if fact["state"] != "MISSING":
                raise NotReady("TARGET_COLLISION")
        elif fact["state"] != "OBSERVED" or fact["value"]["object_id"] in identities:
            raise NotReady("NODE_OR_ALIAS_UNCONFIRMED")
        else:
            identities.add(fact["value"]["object_id"])
    if pass_number == 2 and not _typed_equal(previous, facts):
        raise NotReady("IDENTITY_CHANGED")
    return facts


class _LaunchSeal:
    def __init__(self, metadata, admission, boundary, sha256):
        self.metadata, self.admission, self.boundary, self.sha256 = metadata, admission, boundary, sha256
        self.objects = tuple(metadata.leases.values())
        self.handles = tuple(lease.handle for lease in self.objects)
        self.proofs = tuple(_freeze(lease.passes) for lease in self.objects)
        self.command, self.environment = launch_buffers(admission.packet["system_root"])
        self.used = False
        self.session = None

    def check(self):
        if tuple(self.metadata.leases.values()) != self.objects:
            raise NotReady("LEASE_SET_CHANGED")
        if tuple(lease.handle for lease in self.objects) != self.handles or tuple(_freeze(lease.passes) for lease in self.objects) != self.proofs:
            raise NotReady("SEALED_OBJECT_CHANGED")
        for lease in self.objects:
            self.metadata._held(lease)
            if lease.content and (len(lease.passes) != 2 or lease.passes[0] is None or lease.passes[1] is None):
                raise NotReady("CONTENT_PROOF_UNCONFIRMED")
            if lease.content:
                pin = self.admission.packet["contents"][CONTENT.index(lease.path)]
                if any(proof["sha256"] != pin["sha256"] or proof["identity"]["bytes"] != pin["bytes"] for proof in lease.passes):
                    raise NotReady("SEALED_CONTENT_PIN_MISMATCH")
        a = self.admission
        if (launch_buffers(a.packet["system_root"]) != (self.command, self.environment)
            or not _typed_equal(a.packet["request"], runtime_request(a.cycle))
            or not _typed_equal(a.packet["command_pin"], {"bytes": len(self.command), "sha256": self.sha256(self.command)})
            or not _typed_equal(a.packet["environment_pin"], {"bytes": len(self.environment), "sha256": self.sha256(self.environment)})):
            raise NotReady("LAUNCH_PIN_MISMATCH")
        # This is a FAKE-only receipt, not a caller boolean/native guarantee.
        proof = self.boundary.confirm_holds(tuple(lease.handle for lease in self.objects), L, a.packet_sha, a.cycle)
        if (not _keys(proof, ("provenance", "packet_sha256", "cycle_id", "held_handles", "name_bound", "content_frozen"))
            or proof["provenance"] != "FAKE_ORDINARY_SHARING_MODEL_ONLY"
            or proof["packet_sha256"] != a.packet_sha or proof["cycle_id"] != a.cycle
            or not _typed_equal(proof["held_handles"], [lease.handle for lease in self.objects])
            or proof["name_bound"] is not True or proof["content_frozen"] is not True):
            raise NotReady("ENFORCEMENT_UNKNOWN")

    def consume(self, session):
        if self.used:
            raise NotReady("LAUNCH_SEAL_CONSUMED")
        self.used, self.session = True, session
        self.check()


def seal_launch_inputs(metadata, admission, boundary, sha256):
    if (type(admission) is not _Admission or not admission.claimed or metadata.logical_reads != 28
        or any(path not in metadata.leases for path in NODES + (CFG,))):
        raise NotReady("LAUNCH_INPUTS_UNCONFIRMED")
    seal = _LaunchSeal(metadata, admission, boundary, sha256)
    seal.check()
    return seal


class _ExactPrecreateJobOps:
    """Override session AND launch; delegate the other accepted owned methods.

    Composition preserves the accepted base's private ownership registry and
    receipt semantics without changing its code, globals or native factory.
    This type is constructed only by explicit fake setup in this revision.
    """
    def __init__(self, supervisor_module, ffi, kernel, seal):
        self.base = supervisor_module._CtypesJobOps(ffi, kernel)
        self.module, self.ffi, self.kernel, self.seal = supervisor_module, ffi, kernel, seal
        self.create_process_calls = 0
        self.session = None

    def new_session(self, cycle, request):
        if self.session is not None or not _typed_equal(request, runtime_request(cycle)) or cycle != self.seal.admission.cycle:
            raise NotReady("EXACT_SESSION_INVALID")
        session = self.module._OwnedHandles(self.base, cycle, _copy(request))
        self.base._sessions.add(session)
        self.session = session
        return session

    def create_job(self, session):
        return self.base.create_job(session)

    def create_suspended(self, session):
        b, f, k = self.base, self.ffi, self.kernel
        b._enter(session, "create_suspended")
        if session is not self.session or "create_job" not in session.completed or f.sizeof(f.c_wchar) != 2:
            raise NotReady("EXACT_LAUNCH_UNCONFIRMED")
        self.seal.consume(session)
        security = b.Security(f.sizeof(b.Security), None, 1)
        read, write = f.c_void_p(), f.c_void_p()
        ok = k.CreatePipe(f.byref(read), f.byref(write), f.byref(security), 4096)
        session.read, session.write = read.value, write.value
        if not ok:
            raise b._error()
        b._handle(session.read)
        b._handle(session.write)
        if not k.SetHandleInformation(session.read, 1, 0):
            raise b._error()
        session.stdin = b._handle(k.CreateFileW("NUL", 0x80000000, 3, f.byref(security), 3, 0, None))
        needed = f.c_size_t()
        ok = k.InitializeProcThreadAttributeList(None, 1, 0, f.byref(needed))
        if ok or f.get_last_error() != 122 or not 0 < needed.value <= 65536:
            raise b._error()
        session.attribute_storage = f.create_string_buffer(needed.value)
        session.attributes = f.cast(session.attribute_storage, f.c_void_p)
        if not k.InitializeProcThreadAttributeList(session.attributes, 1, 0, f.byref(needed)):
            raise b._error()
        session.attributes_initialized = True
        session.handle_list = (f.c_void_p * 2)(session.write, session.stdin)
        if not k.UpdateProcThreadAttribute(session.attributes, 0, 0x00020002,
            f.cast(session.handle_list, f.c_void_p), f.sizeof(session.handle_list), None, None):
            raise b._error()
        startup, process = b.StartupEx(), b.ProcessInfo()
        startup.startup.cb, startup.startup.flags = f.sizeof(startup), 0x100
        startup.startup.stdin = session.stdin
        startup.startup.stdout = startup.startup.stderr = session.write
        startup.attributes = session.attributes
        # Explicit lengths: no convenience-buffer extra NUL on either block.
        command = (f.c_uint16 * (len(self.seal.command) // 2)).from_buffer_copy(self.seal.command)
        environment = (f.c_uint16 * (len(self.seal.environment) // 2)).from_buffer_copy(self.seal.environment)
        self.seal.check()  # actual boundary, after all pipe/startup preparation
        if (bytes(command) != self.seal.command or bytes(environment) != self.seal.environment
            or not _typed_equal(session.request, runtime_request(session.cycle))
            or any(lease.handle in (session.write, session.stdin) for lease in self.seal.objects)):
            raise NotReady("ACTUAL_LAUNCH_PIN_MISMATCH")
        self.create_process_calls += 1  # preserve the attempted API even on exception/failure
        try:
            ok = k.CreateProcessW(L.replace("/", "\\"), f.cast(command, f.c_void_p), None, None, 1,
                0x08080404, f.cast(environment, f.c_void_p), P.replace("/", "\\"),
                f.byref(startup), f.byref(process))
        finally:
            session.root, session.thread = process.process, process.thread
        if not ok:
            raise b._error()
        b._handle(session.root)
        b._handle(session.thread)
        self.seal.check()  # late contradiction retains attempted call and suspended handles
        for name in ("write", "stdin"):
            if not k.CloseHandle(getattr(session, name)):
                raise b._error()
            setattr(session, name, None)
        session.completed.add("create_suspended")
        return self.module._receipt(session, session.cycle, "create_suspended")

    def assign(self, session):
        return self.base.assign(session)

    def resume(self, session):
        return self.base.resume(session)

    def observe(self, session, allowance):
        return self.base.observe(session, allowance)

    def cancel(self, session):
        return self.base.cancel(session)

    def close(self, session):
        return self.base.close(session)


def _site_setting(raw):
    if type(raw) is not bytes or len(raw) > 4096:
        return None
    try:
        text = raw.decode("ascii")
    except UnicodeError:
        return None
    values = []
    for line in text.splitlines():
        key, separator, value = line.partition("=")
        if key.strip().lower() == "include-system-site-packages":
            if not separator or value.strip().lower() not in ("true", "false"):
                return None
            values.append(value.strip().lower() == "true")
    return values[0] if len(values) == 1 else None


def observe_runtime9(stdout, cfg_proof, owned, codec, source_ref):
    if not _text(source_ref) or not source_ref.startswith("fake-precreate-native-entry:"):
        return _unknown()
    fact = {"state": "UNKNOWN", "value": None, "source_ref": source_ref}
    if (type(stdout) is not bytes or not 0 < len(stdout) <= 4096
        or not _keys(owned, ("exit_code", "root_exited", "active_processes", "eof", "released"))
        or type(owned["exit_code"]) is not int or owned["exit_code"] != 0
        or owned["root_exited"] is not True or type(owned["active_processes"]) is not int
        or owned["active_processes"] != 0 or owned["eof"] is not True or owned["released"] is not True):
        return fact
    try:
        data = _copy(codec.loads(stdout))
    except Exception:
        return fact
    if not _keys(data, _RUNTIME8) or not all(_text(data[k], 512) for k in _RUNTIME8 if k != "pointer_bits") or type(data["pointer_bits"]) is not int:
        return fact
    setting = _site_setting(cfg_proof)
    if setting is None:
        return fact
    data["system_site_packages"] = setting
    return {"state": "OBSERVED", "value": data, "source_ref": source_ref}


def _unknown():
    return {"state": "UNKNOWN", "value": None, "source_ref": None}


def assemble_precreate(guard, admission, observations, runtime, lock_proved, independent=None):
    # Planning constants only; never read a registry/profile or fill Runtime.
    r = TARGET
    data = {"contract_id": "ocr31210-preparation-guard-v1-20261009-01",
        "candidate_id": "paddleocr-unified-medium-windows-amd64-cpython31210-candidate-v1",
        "cycle_id": admission.cycle, "paths": {
            "project": P, "candidate": r, "launcher": L, "candidate_python": r + "/Scripts/python.exe",
            "wheelhouse": B + "/windows-wheelhouse", "lock": LOCK, "wheel_manifest": MANIFEST,
            "model_root": B + "/model-cache/official_models", "paddlex_cache": r + "/cache/paddlex",
            "paddle_cache": r + "/cache/paddle", "scratch": r + "/scratch"},
        "baseline": {"profile_id": "paddleocr-unified-medium-windows-amd64-cpython312-v1",
            "canonical_digest": "39917d5bf35cd7b538ecd38db6f5c26604cda8370faae0069aa1acc1d2bde916",
            "qualification_platform": "Windows-AMD64-CPython3.12.14"},
        "pre": {"cycle_id": admission.cycle, "snapshot_ref": "fake-precreate-native-entry:" + admission.cycle,
            "nodes": _copy(observations[:-1]), "target": _copy(observations[-1]["fact"]),
            "launcher_runtime": _copy(runtime), "quiescence": _unknown(), "lock_pin": _unknown(),
            "wheel_pin": _unknown()}, "created": None, "installed": None}
    if lock_proved:
        data["pre"]["lock_pin"] = {"state": "OBSERVED", "value": {"sha256": LOCK_SHA,
            "byte_size": 7299, "requirement_count": 74}, "source_ref": "fake-precreate-native-entry:" + admission.cycle + ":lock"}
    if (type(independent) is _FakeIndependentEvidence and independent.packet_sha == admission.packet_sha
        and independent.cycle == admission.cycle):
        if independent.quiescence is not None:
            data["pre"]["quiescence"] = _copy(independent.quiescence)
        if independent.wheel is not None:
            data["pre"]["wheel_pin"] = _copy(independent.wheel)
    # A manifest hash alone never supplies a current 74-wheel comparison; a
    # fresh Job alone never discharges the broader quiescence obligation.
    plan = _copy(guard.evaluate_preparation("PRE_CREATE", _copy(data)))
    if (not _keys(plan, ("contract_id", "candidate_id", "stage", "verdict", "reasons", "next_step",
            "evidence_scope", "execute", "cleanup", "partial_candidate", "registered", "qualified", "available", "admission"))
        or plan["contract_id"] != data["contract_id"] or plan["candidate_id"] != data["candidate_id"]
        or plan["stage"] != "PRE_CREATE" or plan["verdict"] not in ("BLOCKED", "PLAN_CREATE")
        or plan["next_step"] != ("NONE" if plan["verdict"] == "BLOCKED" else "CREATE_REQUIRES_SEPARATE_PACKET")
        or plan["evidence_scope"] != "CALLER_SUPPLIED_CONSISTENCY_ONLY"
        or not all(plan[k] is False for k in ("execute", "registered", "qualified", "available", "admission"))
        or plan["cleanup"] != "NONE" or plan["partial_candidate"] != "KEEP_IF_PRESENT"
        or type(plan["reasons"]) is not list or len(plan["reasons"]) > 64
        or not all(_keys(r, ("code", "subject")) and _text(r["code"]) and _text(r["subject"], 512) for r in plan["reasons"])):
        raise NotReady("GUARD_RESULT_INVALID")
    return data, plan


class _FakeIndependentEvidence:
    """Separate model receipts, not a native proof provider or caller grant.

    A test may model a fully covered operation set plus a wheel comparison.
    Neither an empty fresh Job nor the manifest hash constructs this object.
    Its Facts remain exclusively under the FAKE result envelope.
    """
    def __init__(self, admission, named_operations, operation_receipts, wheel_comparison):
        self.packet_sha, self.cycle = admission.packet_sha, admission.cycle
        self.quiescence = self.wheel = None
        prefix = "fake-precreate-independent:" + self.cycle
        if (type(named_operations) is list and _typed_equal(named_operations, admission.packet["operation_set"])
            and 0 < len(named_operations) <= 64
            and all(_text(item) for item in named_operations) and len(set(named_operations)) == len(named_operations)
            and type(operation_receipts) is list and len(operation_receipts) == len(named_operations)):
            good = True
            for name, receipt in zip(named_operations, operation_receipts):
                if (not _keys(receipt, ("operation_id", "cycle_id", "packet_sha256", "source_ref", "root_exited", "job_active", "ownership"))
                    or receipt["operation_id"] != name or receipt["cycle_id"] != self.cycle
                    or receipt["packet_sha256"] != self.packet_sha or not _text(receipt["source_ref"])
                    or not receipt["source_ref"].startswith(prefix + ":") or receipt["root_exited"] is not True
                    or type(receipt["job_active"]) is not int or receipt["job_active"] != 0 or receipt["ownership"] != "CONFIRMED"):
                    good = False
            if good:
                self.quiescence = {"state": "OBSERVED", "value": True, "source_ref": prefix + ":coverage"}
        expected = {"manifest_sha256": MANIFEST_SHA, "artifact_count": 74,
                    "aggregate_bytes": 220256232, "comparison_mismatches": []}
        if (_keys(wheel_comparison, ("cycle_id", "packet_sha256", "source_ref", "comparison"))
            and wheel_comparison["cycle_id"] == self.cycle and wheel_comparison["packet_sha256"] == self.packet_sha
            and _text(wheel_comparison["source_ref"]) and wheel_comparison["source_ref"].startswith(prefix + ":")
            and _typed_equal(wheel_comparison["comparison"], expected)):
            self.wheel = {"state": "OBSERVED", "value": _copy(expected), "source_ref": prefix + ":wheels"}


class FakeReadServices:
    """Explicit inert test ports; not an authenticity or sandbox boundary."""
    def __init__(self, codec, sha256, digest_factory, claim_store, metadata, job_factory, boundary, clock, guard, independent=None):
        self.codec, self.sha256, self.digest_factory = codec, sha256, digest_factory
        self.claim_store, self.metadata, self.job_factory = claim_store, metadata, job_factory
        self.boundary, self.clock, self.guard = boundary, clock, guard
        self.used = False
        self.independent = independent


def _output(status="NOT_READY"):
    return {"entry_id": ENTRY_ID, "status": status, "provenance": "SOURCE_FAKE_PREPARATION_ONLY",
        "native_ready": False, "live_authority": False, "real_observations": False,
        "current_runtime": _unknown(), "current_quiescence": "UNKNOWN", "current_child_termination": "UNKNOWN",
        "issue": "NATIVE_ADMISSION_AND_ENFORCEMENT_UNBOUND", "fake_facts": None, "fake_plan": None,
        "native_blockers": ["EXTERNAL_PACKET_UNBOUND", "ENVIRONMENT_UNBOUND", "CURRENT_CONTENT_PINS_UNBOUND", "NATIVE_ENFORCEMENT_UNBOUND"],
        "diagnostics": [], "effects": {"claim_attempts": 0, "create_process_calls": 0, "cancel_calls": 0, "release_calls": 0},
        "owned_termination": "UNKNOWN", "retained_leases": 0, "execute": False, "install_allowed": False,
        "registered": False, "qualified": False, "available": False, "admission": False,
        "cleanup": "NONE", "partial_candidate": "KEEP_IF_PRESENT"}


class OwnedPrecreateRead:
    def __init__(self, services=None):
        self.services = services
        self.used = False
        self.pending_job = self.pending_session = None
        self._admission = None
        self._cancel_used = False
        self.cancel_calls = 0

    def cancel_pending_fake_once(self):
        a, job, session = self._admission, self.pending_job, self.pending_session
        if (type(self.services) is not FakeReadServices or a is None or not a.packet["cancel_authorized"]
            or self._cancel_used or session is None or not session.assigned or session.empty):
            return False
        self._cancel_used = True
        self.cancel_calls += 1
        # No extra observation, retry, release or termination inference.
        receipt = job.cancel(session)
        return _owned_receipt(receipt, session, a.cycle, "cancel", ("sent",)) and receipt["sent"] is True

    def collect(self, packet=None, activation=None):
        # No current SystemRoot/current content pins/native enforcement provider
        # or externally validated live capability exists in this revision.
        return _output()

    def collect_fake(self, raw=None, activation=None):
        result = _output("STOPPED_FAKE_ONLY")
        s = self.services
        if type(s) is not FakeReadServices:
            return result
        if self.used or s.used:
            result["issue"] = "ENTRY_CONSUMED"
            return result
        try:
            admission = validate_read_packet(raw, activation, s.codec, s.sha256)
        except Exception:
            admission = None
        if admission is None:
            result["issue"] = "PACKET_REJECTED"
            return result
        self.used = s.used = True
        self._admission = admission
        metadata, job, session, stdout, observation = s.metadata, None, None, bytearray(), None
        result["effects"]["claim_attempts"] = 1
        try:
            if not claim_read_once(admission, s.claim_store, s.codec):
                raise NotReady("CLAIM_UNCONFIRMED")
            first = collect_finite_nodes(metadata, admission, 1)
            for pin in admission.packet["contents"]:
                hash_content_pass(metadata, open_content_lease(metadata, pin["path"]), pin, s.digest_factory)
            second = collect_finite_nodes(metadata, admission, 2, first)
            for pin in admission.packet["contents"]:
                hash_content_pass(metadata, open_content_lease(metadata, pin["path"]), pin, s.digest_factory)
            seal = seal_launch_inputs(metadata, admission, s.boundary, s.sha256)
            job = s.job_factory(seal)
            self.pending_job = job
            session = job.new_session(admission.cycle, runtime_request(admission.cycle))
            self.pending_session = session
            started = s.clock.monotonic()
            last = started
            if type(started) not in (int, float) or not started == started:
                raise NotReady("CLOCK_UNCONFIRMED")
            for operation in ("create_job", "create_suspended", "assign", "resume"):
                last = _tick(s.clock, started, last)
                receipt = getattr(job, operation)(session)
                last = _tick(s.clock, started, last)
                if not _owned_receipt(receipt, session, admission.cycle, operation):
                    raise NotReady("OWNED_RECEIPT_INVALID")
            for ordinal in range(512):
                last = _tick(s.clock, started, last)
                observation = job.observe(session, 4097 - len(stdout))
                last = _tick(s.clock, started, last)
                if not _owned_receipt(observation, session, admission.cycle, "observe", ("chunk", "eof", "root_exited", "exit_code", "active_processes")):
                    raise NotReady("OWNED_RECEIPT_INVALID")
                chunk = observation.get("chunk")
                if (type(chunk) is not bytes or len(chunk) > 4097 - len(stdout)
                    or type(observation["eof"]) is not bool or type(observation["root_exited"]) is not bool
                    or type(observation["active_processes"]) is not int or not 0 <= observation["active_processes"] < 2**32
                    or (type(observation["exit_code"]) is not int if observation["root_exited"] else observation["exit_code"] is not None)):
                    raise NotReady("OUTPUT_INVALID")
                stdout.extend(chunk)
                if len(stdout) > 4096:
                    raise NotReady("OUTPUT_LIMIT")
                if (observation.get("root_exited") is True and type(observation.get("active_processes")) is int
                    and observation["active_processes"] == 0 and observation.get("eof") is True):
                    break
            else:
                raise NotReady("POLL_LIMIT")
            if type(observation.get("exit_code")) is not int or observation["exit_code"] != 0:
                raise NotReady("PROBE_EXIT_NONZERO")
            result["effects"]["release_calls"] = 1
            receipt = job.close(session)
            if not _owned_receipt(receipt, session, admission.cycle, "close"):
                raise NotReady("RELEASE_UNCONFIRMED")
            result["owned_termination"] = "CONFIRMED_FAKE_OWNED_JOB_ONLY"
            if not all([close_lease_once(metadata, lease) for lease in metadata.leases.values()]):
                raise NotReady("LEASE_CLOSE_FAILED")
            owned = {k: observation[k] for k in ("exit_code", "root_exited", "active_processes", "eof")}
            owned["released"] = True
            runtime = observe_runtime9(bytes(stdout), metadata.leases[CFG].passes[1]["cfg"], owned,
                s.codec, "fake-precreate-native-entry:" + admission.cycle + ":runtime")
            independent = s.independent(admission) if s.independent is not None else None
            data, plan = assemble_precreate(s.guard, admission, second, runtime, True, independent)
            result.update(status="COMPLETE_FAKE_ONLY", issue=None, fake_facts=data, fake_plan=plan)
        except Exception as error:
            result["issue"] = error.args[0] if type(error) is NotReady and error.args and _text(error.args[0]) else "READ_UNCONFIRMED"
            result["diagnostics"] = _copy(metadata.metadata)
            # No child attempt: close owned observation leases once. After any
            # partial process attempt, keep them until owned safe termination.
            if job is None or job.create_process_calls == 0:
                for lease in metadata.leases.values():
                    if not lease.close_attempted:
                        close_lease_once(metadata, lease)
        finally:
            result["effects"]["create_process_calls"] = 0 if job is None else job.create_process_calls
            result["effects"]["cancel_calls"] = self.cancel_calls
            result["retained_leases"] = sum(not lease.closed for lease in metadata.leases.values())
            result["diagnostics"] = {"metadata": _copy(metadata.metadata), "logical_reads": metadata.logical_reads,
                "errors": _copy(metadata.errors),
                "content_identity_checks": metadata.identity_checks, "read_file_calls": metadata.read_calls,
                "successful_data_bytes": metadata.data_bytes, "eof_request_bytes": metadata.eof_requests,
                "eof_returned_bytes": metadata.eof_returned,
                "lease_close_calls": metadata.close_calls, "stdout_bytes": len(stdout),
                "owned": None if session is None else {
                    "returned_handles": {name: getattr(session, name) is not None for name in
                                         ("job", "root", "thread", "read", "write", "stdin")},
                    "assigned": session.assigned, "resumed": session.resumed,
                    "closed": session.closed, "polls": session.polls}}
        return result


def _owned_receipt(receipt, session, cycle, operation, extra=()):
    return (_keys(receipt, ("session", "cycle_id", "operation", "ok") + extra)
        and receipt["session"] is session and receipt["cycle_id"] == cycle
        and receipt["operation"] == operation and receipt["ok"] is True)


def _tick(clock, started, last):
    now = clock.monotonic()
    if type(now) not in (int, float) or not started <= last <= now or not 0 <= now - started < 5:
        raise NotReady("TIME_LIMIT")
    return now
