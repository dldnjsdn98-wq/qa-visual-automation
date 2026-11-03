"""Windows observation SOURCE ONLY; default disabled, live packet unbound.

Native method definitions below are concrete, not replay transport. No native
library/process dependency is loaded at import/default construction. This
revision exposes fake-service orchestration only; live authorization, stable
action-time identity and owned-tree supervision need a separate reviewed packet.
No synthetic-collector/guard integration or current quiescence claim is made.
"""

import json


BINDING_ID = "ocr31210-precreate-windows-binding-v1-20261009-01"
P = "C:/Dev/qa-visual-automation"
B = P + "/.pytest_cache/phase3-ocr-05"
CANDIDATE = B + "/prototype-native-runtime-candidate-cpython31210"
LAUNCHER = P + "/.venv/Scripts/python.exe"
_FAKE_REF = "fake-windows-binding:"
_NATIVE_REF = "win32-precreate:"
PROBE_CODE = (
    "import json,sys,struct,platform;"
    "sys.stdout.write(json.dumps({'executable':sys.executable.replace(chr(92),'/'),"
    "'implementation':'CPython' if sys.implementation.name=='cpython' else sys.implementation.name,"
    "'version':'.'.join(str(n) for n in sys.version_info[:3]),"
    "'system':'Windows' if sys.platform=='win32' else sys.platform,"
    "'machine':platform.machine(),'pointer_bits':struct.calcsize('P')*8},ensure_ascii=True))"
)


class LiveBindingUnbound(RuntimeError):
    """Source preparation provides no live execution capability."""


def _text(value, limit=160):
    return type(value) is str and 0 < len(value) <= limit and all(32 <= ord(c) <= 126 for c in value)


def _cycle(value):
    return _text(value, 64) and value[0] in "abcdefghijklmnopqrstuvwxyz0123456789" and all(
        c in "abcdefghijklmnopqrstuvwxyz0123456789._-" for c in value)


def _keys(value, keys):
    return type(value) is dict and all(type(k) is str for k in value) and set(value) == set(keys)


def _path(value):
    if not _text(value, 512) or value[:3].lower() != "c:/":
        return False
    if value.lower() == "c:/":
        return True
    for part in value[3:].split("/"):
        if not part or part in (".", "..") or part[-1] in ". " or any(c in part for c in '\\:%<>"|?*'):
            return False
        stem = part.split(".", 1)[0].upper()
        if stem in ("CON", "PRN", "AUX", "NUL") or (
            len(stem) == 4 and stem[:3] in ("COM", "LPT") and stem[3] in "123456789"):
            return False
    return True


def observation_paths():
    """Only necessary section4 ancestors plus launcher; no discovery."""
    return sorted(("C:/", "C:/Dev", P, P + "/.pytest_cache", B,
                   P + "/.venv", P + "/.venv/Scripts", LAUNCHER))


def _subject(path):
    if not _path(path):
        return None
    return next((p for p in observation_paths() + [CANDIDATE] if p.lower() == path.lower()), None)


def _ref(value):
    return _text(value) and value.startswith((_FAKE_REF, _NATIVE_REF))


def _fact(state="UNKNOWN", value=None, ref=None):
    return {"state": state, "value": value, "source_ref": ref}


def _node_copy(node):
    if not _keys(node, ("path", "kind", "resolved_path", "object_id", "reparse", "hardlink_count")):
        return None
    if not (_path(node["path"]) and _path(node["resolved_path"]) and _text(node["object_id"])
            and type(node["kind"]) is str and node["kind"] in ("DIRECTORY", "FILE")
            and type(node["reparse"]) is bool
            and (node["hardlink_count"] is None or type(node["hardlink_count"]) is int)):
        return None
    return dict(node)


def _node_issue(node, subject):
    if (node["path"].lower() != subject.lower() or node["resolved_path"].lower() != subject.lower()
            or node["reparse"] or node["hardlink_count"] != (1 if node["kind"] == "FILE" else None)):
        return "LINK_OR_ALIAS"
    if node["kind"] != ("FILE" if subject == LAUNCHER else "DIRECTORY"):
        return "NODE_KIND_MISMATCH"
    return None


def _error_code(error):
    # Provider callbacks are explicit seams, not untrusted response objects.
    try:
        code = getattr(error, "winerror", None)
    except Exception:
        return None
    return code if type(code) is int else None


def _same_node(left, right):
    return all(left[key].lower() == right[key].lower() if key in ("path", "resolved_path")
               else left[key] == right[key] for key in left)


class Win32MetadataReader:
    """Explicit open/inspect/close seam; default has no OS fallback.

    ERROR_FILE_NOT_FOUND2 is distinct from PATH_NOT_FOUND3. Wrapper permits
    target absence only when the finite parents and a second pass are stable.
    Metadata handle disposal is not filesystem deletion or candidate cleanup.
    """

    def __init__(self, ops=None):
        self._ops = ops
        self._unclosed = []

    def read(self, path, source_ref):
        subject = _subject(path)
        if subject is None or not _ref(source_ref):
            return {"fact": _fact(), "issue": "SUBJECT_INVALID" if subject is None else "INPUT_INVALID"}
        if self._ops is None:
            return {"fact": _fact(), "issue": "BINDING_UNBOUND"}
        if self._unclosed:
            return {"fact": _fact(), "issue": "HANDLE_CLOSE_UNCONFIRMED"}
        try:
            handle = self._ops.open(subject)
        except Exception as error:
            code = _error_code(error)
            if code == 2:
                return {"fact": _fact("MISSING", ref=source_ref), "issue": None}
            if code == 5:
                return {"fact": _fact("DENIED", ref=source_ref), "issue": "EVIDENCE_DENIED"}
            return {"fact": _fact(ref=source_ref), "issue": "EVIDENCE_UNKNOWN"}
        if type(handle) is not int or handle <= 0 or handle in (2**32 - 1, 2**64 - 1):
            return {"fact": _fact(ref=source_ref), "issue": "HANDLE_INVALID"}
        try:
            node = _node_copy(self._ops.inspect(handle))
            result = ({"fact": _fact(ref=source_ref), "issue": "METADATA_INVALID"} if node is None else
                      {"fact": _fact("OBSERVED", node, source_ref), "issue": _node_issue(node, subject)})
        except Exception as error:
            state = "DENIED" if _error_code(error) == 5 else "UNKNOWN"
            result = {"fact": _fact(state, ref=source_ref),
                      "issue": "EVIDENCE_DENIED" if state == "DENIED" else "EVIDENCE_UNKNOWN"}
        try:
            closed = self._ops.close(handle)
        except Exception:
            closed = False
        if closed is not True:
            self._unclosed.append(handle)
            return {"fact": _fact(ref=source_ref), "issue": "HANDLE_CLOSE_UNCONFIRMED"}
        return result


def runtime_request(cycle_id):
    if not _cycle(cycle_id):
        return None
    return {"request_id": "windows-precreate-runtime:" + cycle_id, "executable": LAUNCHER,
            "argv": [LAUNCHER, "-I", "-S", "-c", PROBE_CODE], "cwd": P,
            "timeout_ms": 5000, "max_output_bytes": 4096}


def _copy_request(request):
    return {**request, "argv": list(request["argv"])}


def _request_bound(actual, expected):
    return (_keys(actual, expected) and _text(actual["request_id"])
            and _text(actual["executable"], 512) and _text(actual["cwd"], 512)
            and type(actual["argv"]) is list and len(actual["argv"]) == 5
            and all(_text(arg, 4096) for arg in actual["argv"])
            and type(actual["timeout_ms"]) is int and type(actual["max_output_bytes"]) is int
            and actual == expected)


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key")
        result[key] = value
    return result


def _runtime_payload(stdout):
    try:
        data = json.loads(stdout.decode("ascii"), object_pairs_hook=_unique_object)
    except (ValueError, RecursionError):
        return None
    if not _keys(data, ("executable", "implementation", "version", "system", "machine", "pointer_bits")):
        return None
    if not (_path(data["executable"]) and all(_text(data[k]) for k in (
            "implementation", "version", "system", "machine")) and type(data["pointer_bits"]) is int):
        return None
    return dict(data)


class BoundedRuntimeReader:
    """Narrow version/architecture output only, never full guard Runtime.

    In3.12 -S affects venv prefix reporting; no prefix/site-package assertion is
    collected here. Parsed output alone cannot establish process-tree result.
    """

    def __init__(self, runner=None):
        self._runner = runner

    def read(self, cycle_id, source_ref):
        expected = runtime_request(cycle_id)
        if expected is None or not _ref(source_ref):
            return {"fact": _fact(), "issue": "INPUT_INVALID", "diagnostic": None}
        if self._runner is None:
            return {"fact": _fact(), "issue": "BINDING_UNBOUND", "diagnostic": None}
        try:
            reply = self._runner.run(_copy_request(expected))
        except Exception as error:
            denied = _error_code(error) == 5
            return {"fact": _fact("DENIED" if denied else "UNKNOWN", ref=source_ref),
                    "issue": "EVIDENCE_DENIED" if denied else "RESULT_UNCONFIRMED", "diagnostic": None}
        if not _keys(reply, ("request", "stdout", "exit_code", "ownership", "termination",
                             "output_complete", "elapsed_ms", "error_code")):
            return {"fact": _fact(ref=source_ref), "issue": "RESULT_INVALID", "diagnostic": None}
        if not _request_bound(reply["request"], expected):
            return {"fact": _fact(ref=source_ref), "issue": "RESULT_BINDING_MISMATCH", "diagnostic": None}
        if not (type(reply["stdout"]) is bytes
                and (reply["exit_code"] is None or type(reply["exit_code"]) is int)
                and all(type(reply[k]) is str and reply[k] in ("CONFIRMED", "UNKNOWN")
                        for k in ("ownership", "termination"))
                and type(reply["output_complete"]) is bool and type(reply["elapsed_ms"]) is int
                and (reply["error_code"] is None or type(reply["error_code"]) is int)):
            return {"fact": _fact(ref=source_ref), "issue": "RESULT_INVALID", "diagnostic": None}
        if len(reply["stdout"]) > expected["max_output_bytes"]:
            return {"fact": _fact(ref=source_ref), "issue": "OUTPUT_LIMIT", "diagnostic": None}
        if not 0 <= reply["elapsed_ms"] <= expected["timeout_ms"]:
            return {"fact": _fact(ref=source_ref), "issue": "TIME_LIMIT", "diagnostic": None}
        payload = _runtime_payload(reply["stdout"])
        if reply["error_code"] == 5:
            return {"fact": _fact("DENIED", ref=source_ref), "issue": "EVIDENCE_DENIED", "diagnostic": payload}
        if (reply["error_code"] not in (None, 0) or reply["exit_code"] != 0
                or reply["ownership"] != "CONFIRMED" or reply["termination"] != "CONFIRMED"
                or not reply["output_complete"]):
            return {"fact": _fact(ref=source_ref), "issue": "RESULT_UNCONFIRMED", "diagnostic": payload}
        if payload is None:
            return {"fact": _fact(ref=source_ref), "issue": "OUTPUT_INVALID", "diagnostic": None}
        match = (payload["executable"].lower() == LAUNCHER.lower()
                 and payload["implementation"] == "CPython" and payload["version"] == "3.12.10"
                 and payload["system"] == "Windows" and payload["machine"] == "AMD64"
                 and payload["pointer_bits"] == 64)
        return {"fact": _fact("OBSERVED", dict(payload), source_ref),
                "issue": None if match else "RUNTIME_MISMATCH", "diagnostic": dict(payload)}


class FakeWindowsServices:
    """Explicit fake method seams; not the accepted SyntheticTransport type."""

    def __init__(self, metadata_reader, runtime_reader):
        self.metadata = metadata_reader
        self.runtime = runtime_reader


def _output(status="DISABLED"):
    return {"binding_id": BINDING_ID, "stage": "PRE_CREATE", "status": status,
            "provenance": "FAKE_WINDOWS_API_TEST_ONLY", "live_binding": "UNBOUND",
            "live_authority": False, "real_observations": False,
            "current_quiescence": "UNKNOWN", "current_child_termination": "UNKNOWN",
            "nodes": [], "target": _fact(), "runtime": _fact(), "diagnostics": [],
            "calls": [], "issues": [], "execute": False, "admission": False,
            "cleanup": "NONE", "partial_candidate": "KEEP_IF_PRESENT"}


def _stop(output, code, subject):
    output["status"] = "STOPPED"
    output["issues"].append({"code": code, "subject": subject})
    return output


def _copy_fact(fact):
    return {**fact, "value": None if fact["value"] is None else dict(fact["value"])}


def _recheck_diagnostic(output, subject, prior, response):
    output["diagnostics"].append({"subject": subject, "prior_fact": _copy_fact(prior),
                                  "recheck_fact": _copy_fact(response["fact"])})


class WindowsPrecreateBinding:
    """Disabled default. Fake narrow-method tests do not create a live grant."""

    def __init__(self, services=None):
        self._services = services

    def collect(self, cycle_id=None, snapshot_ref=None):
        result = _output()
        if self._services is None:
            return result
        if type(self._services) is not FakeWindowsServices:
            result["status"] = "SERVICES_INVALID"
            result["issues"] = [{"code": "SERVICES_INVALID", "subject": "services"}]
            return result
        if not (_cycle(cycle_id) and _text(snapshot_ref, 140) and snapshot_ref.startswith(_FAKE_REF)):
            result["status"] = "INPUT_INVALID"
            result["issues"] = [{"code": "INPUT_INVALID", "subject": "input"}]
            return result
        # Exact reader classes keep seam invocation/parsing centralized. A
        # fake provider may return bounded raw method data, never a guard PASS.
        if (type(self._services.metadata) is not Win32MetadataReader
                or type(self._services.runtime) is not BoundedRuntimeReader):
            result["status"] = "SERVICES_INVALID"
            result["issues"] = [{"code": "SERVICES_INVALID", "subject": "services"}]
            return result
        identities = {}
        for ordinal, subject in enumerate(observation_paths()):
            result["calls"].append({"operation": "NODE", "subject": subject})
            response = self._services.metadata.read(subject, snapshot_ref + ":node-" + str(ordinal))
            fact = response["fact"]
            result["nodes"].append({"subject": subject, "fact": fact})
            if response["issue"] is not None or fact["state"] != "OBSERVED":
                return _stop(result, response["issue"] or "EVIDENCE_MISSING", subject)
            identity = fact["value"]["object_id"]
            if identity in identities:
                return _stop(result, "LINK_OR_ALIAS", subject)
            identities[identity] = subject
        result["calls"].append({"operation": "TARGET", "subject": CANDIDATE})
        response = self._services.metadata.read(CANDIDATE, snapshot_ref + ":target")
        result["target"] = response["fact"]
        if response["fact"]["state"] == "OBSERVED":
            return _stop(result, "TARGET_COLLISION", CANDIDATE)
        if response["issue"] is not None or response["fact"]["state"] != "MISSING":
            return _stop(result, response["issue"] or "EVIDENCE_UNKNOWN", CANDIDATE)
        # Second pass is explicit identity consistency, not retry on failure.
        # It is still not a race-free handle chain or an action-time receipt.
        for ordinal, old in enumerate(result["nodes"]):
            subject = old["subject"]
            result["calls"].append({"operation": "RECHECK_NODE", "subject": subject})
            response = self._services.metadata.read(subject, snapshot_ref + ":recheck-" + str(ordinal))
            fact = response["fact"]
            if response["issue"] is not None:
                _recheck_diagnostic(result, subject, old["fact"], response)
                old["fact"] = _fact(ref=source_ref_for_recheck(snapshot_ref, ordinal))
                return _stop(result, response["issue"], subject)
            if fact["state"] != "OBSERVED" or not _same_node(fact["value"], old["fact"]["value"]):
                _recheck_diagnostic(result, subject, old["fact"], response)
                old["fact"] = _fact(ref=source_ref_for_recheck(snapshot_ref, ordinal))
                return _stop(result, "IDENTITY_CHANGED", subject)
        result["calls"].append({"operation": "RECHECK_TARGET", "subject": CANDIDATE})
        response = self._services.metadata.read(CANDIDATE, snapshot_ref + ":recheck-target")
        if response["issue"] is not None or response["fact"]["state"] != "MISSING":
            _recheck_diagnostic(result, CANDIDATE, result["target"], response)
            result["target"] = _fact(ref=snapshot_ref + ":recheck-target")
            return _stop(result, response["issue"] or "IDENTITY_CHANGED", CANDIDATE)
        result["calls"].append({"operation": "RUNTIME", "subject": "launcher_runtime"})
        response = self._services.runtime.read(cycle_id, snapshot_ref + ":runtime")
        result["runtime"] = response["fact"]
        if response["diagnostic"] is not None:
            result["diagnostics"].append(response["diagnostic"])
        if response["issue"] is not None or response["fact"]["state"] != "OBSERVED":
            return _stop(result, response["issue"] or "RESULT_UNCONFIRMED", "launcher_runtime")
        result["status"] = "COMPLETE"
        return result


def source_ref_for_recheck(snapshot_ref, ordinal):
    return snapshot_ref + ":recheck-" + str(ordinal)


def _require_live_packet(packet):
    # Deliberately no issuer/boolean/env grant. A later independent executor
    # must add exact packet binding and owned-tree result supervision first.
    raise LiveBindingUnbound("Live packet authorization and owned-tree binding are UNBOUND")


def _native_services_from_reviewed_packet(packet):
    _require_live_packet(packet)
    # Unreachable in this revision, including import/default/fake tests.
    import ctypes
    import subprocess
    import threading
    import time
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    return (_CtypesWin32Ops(ctypes, kernel), _PopenRuntimeOps(subprocess, threading, time))


class _CtypesWin32Ops:
    """Concrete native handle method source; dependencies explicitly supplied.

    FILE_ID_INFO failures are UNKNOWN upstream: no fallback legacy ID scheme.
    The native factory remains gated/unbound; tests must supply fake FFI/API.
    """

    def __init__(self, ffi, kernel):
        self.ffi, self.kernel = ffi, kernel
        if ffi.sizeof(ffi.c_void_p) != 8:
            raise ValueError("Native observation source requires the reviewed64-bit ABI")
        u32, u64 = ffi.c_uint32, ffi.c_uint64

        class FileTime(ffi.Structure):
            _fields_ = [("low", u32), ("high", u32)]

        class FileInformation(ffi.Structure):
            _fields_ = [("attributes", u32), ("creation", FileTime), ("access", FileTime),
                        ("write", FileTime), ("volume", u32), ("size_high", u32), ("size_low", u32),
                        ("links", u32), ("index_high", u32), ("index_low", u32)]

        class FileIdInformation(ffi.Structure):
            _fields_ = [("volume", u64), ("identifier", ffi.c_ubyte * 16)]

        self.Information, self.Identity = FileInformation, FileIdInformation
        if ffi.sizeof(FileInformation) != 52 or ffi.sizeof(FileIdInformation) != 24:
            raise ValueError("Unexpected Win32 metadata structure layout")
        kernel.CreateFileW.argtypes = [ffi.c_wchar_p, u32, u32, ffi.c_void_p, u32, u32, ffi.c_void_p]
        kernel.CreateFileW.restype = ffi.c_void_p
        kernel.GetFileInformationByHandle.argtypes = [ffi.c_void_p, ffi.POINTER(FileInformation)]
        kernel.GetFileInformationByHandle.restype = ffi.c_int32
        kernel.GetFileInformationByHandleEx.argtypes = [ffi.c_void_p, ffi.c_int32, ffi.c_void_p, u32]
        kernel.GetFileInformationByHandleEx.restype = ffi.c_int32
        kernel.GetFinalPathNameByHandleW.argtypes = [ffi.c_void_p, ffi.c_wchar_p, u32, u32]
        kernel.GetFinalPathNameByHandleW.restype = u32
        kernel.CloseHandle.argtypes = [ffi.c_void_p]
        kernel.CloseHandle.restype = ffi.c_int32
        self._subjects = {}

    def _error(self):
        error = OSError("Win32 metadata operation failed")
        error.winerror = self.ffi.get_last_error()
        return error

    def open(self, path):
        subject = _subject(path)
        if subject is None:
            raise ValueError("Outside finite metadata scope")
        # FILE_READ_ATTRIBUTES; READ|WRITE|DELETE sharing; OPEN_EXISTING;
        # BACKUP_SEMANTICS + OPEN_REPARSE_POINT (do not follow final link).
        handle = self.kernel.CreateFileW(subject.replace("/", "\\"), 0x80, 0x7, None, 3,
                                         0x02000000 | 0x00200000, None)
        if handle is None or handle in (0, -1, 2**32 - 1, 2**64 - 1):
            raise self._error()
        self._subjects[handle] = subject
        return handle

    def inspect(self, handle):
        if type(handle) is not int or handle not in self._subjects:
            raise ValueError("Unowned metadata handle")
        info, identity = self.Information(), self.Identity()
        if not self.kernel.GetFileInformationByHandle(handle, self.ffi.byref(info)):
            raise self._error()
        # FileIdInfo18:64-bit volume +128-bit file ID, not a basename/inode guess.
        if not self.kernel.GetFileInformationByHandleEx(handle, 18, self.ffi.byref(identity),
                                                       self.ffi.sizeof(identity)):
            raise self._error()
        buffer = self.ffi.create_unicode_buffer(513)
        count = self.kernel.GetFinalPathNameByHandleW(handle, buffer, 513, 0)
        if count == 0:
            raise self._error()
        if count >= 513:
            raise ValueError("Final path output limit")
        raw = buffer.value
        # Recognize only DOS paths returned by the handle API. Do not decode,
        # resolve, inspect aliases or follow any returned path.
        if raw.startswith("\\\\?\\"):
            raw = raw[4:]
        resolved = raw.replace("\\", "/")
        if not _path(resolved):
            raise ValueError("Non-DOS or noncanonical final path")
        directory = bool(info.attributes & 0x10)
        label = "win32-fileid:%016x:%s" % (identity.volume, bytes(identity.identifier).hex())
        return {"path": self._subjects[handle], "kind": "DIRECTORY" if directory else "FILE",
                "resolved_path": resolved, "object_id": label, "reparse": bool(info.attributes & 0x400),
                "hardlink_count": None if directory else int(info.links)}

    def close(self, handle):
        if type(handle) is not int or handle not in self._subjects:
            return False
        if not self.kernel.CloseHandle(handle):
            return False
        del self._subjects[handle]
        return True


class _PopenRuntimeOps:
    """Concrete bounded child capture source; whole-tree termination UNKNOWN.

    No communicate() unbounded buffering, automatic kill, retry or cleanup.
    Pending child/reader references are retained; subsequent calls are blocked.
    The child is never enough to clear historical/global unresolved children.
    """

    def __init__(self, process_api, thread_api, clock_api):
        self.process_api, self.thread_api, self.clock_api = process_api, thread_api, clock_api
        self.pending = None
        self.attempted = False

    def run(self, request):
        # Accept only the exact bounded designated request before any spawn.
        cycle = request["request_id"][len("windows-precreate-runtime:"):] if type(request) is dict and (
            type(request.get("request_id")) is str) else None
        expected = runtime_request(cycle)
        if expected is None or not _request_bound(request, expected):
            raise ValueError("Invalid designated runtime request")
        reply = {"request": _copy_request(expected), "stdout": b"", "exit_code": None,
                 "ownership": "UNKNOWN", "termination": "UNKNOWN", "output_complete": False,
                 "elapsed_ms": 0, "error_code": None}
        if self.attempted or self.pending is not None:
            return reply
        self.attempted = True
        start = self.clock_api.monotonic()
        try:
            process = self.process_api.Popen(expected["argv"], executable=LAUNCHER, cwd=P,
                stdin=self.process_api.DEVNULL, stdout=self.process_api.PIPE,
                stderr=self.process_api.STDOUT, shell=False, close_fds=True, creationflags=0x08000000)
        except OSError as error:
            reply["error_code"] = _error_code(error)
            return reply
        state = {"data": bytearray(), "eof": False, "error": False}

        def read_bounded():
            try:
                while len(state["data"]) <= expected["max_output_bytes"]:
                    chunk = process.stdout.read(1)
                    if type(chunk) is not bytes:
                        state["error"] = True
                        break
                    if not chunk:
                        state["eof"] = True
                        break
                    if len(chunk) != 1:
                        state["error"] = True
                        break
                    state["data"].extend(chunk)
            except Exception:
                state["error"] = True

        self.pending = (process, None, state)
        try:
            reader = self.thread_api.Thread(target=read_bounded, daemon=True)
            self.pending = (process, reader, state)
            reader.start()
            remaining = max(0.0, expected["timeout_ms"] / 1000 - (self.clock_api.monotonic() - start))
            reader.join(remaining)
            elapsed = self.clock_api.monotonic() - start
            reply["stdout"] = bytes(state["data"])
            reply["elapsed_ms"] = max(0, int(elapsed * 1000))
            if elapsed > expected["timeout_ms"] / 1000:
                reply["elapsed_ms"] = max(reply["elapsed_ms"], expected["timeout_ms"] + 1)
            reply["exit_code"] = process.poll()
            reply["output_complete"] = (not reader.is_alive() and state["eof"] and not state["error"])
            # Even locally created/root-exited does not establish owned tree
            # membership/termination. No fake CONFIRMED values are supplied.
            if reply["exit_code"] is not None and reply["output_complete"]:
                process.stdout.close()
                # Retain the session even after the direct child exits: its
                # whole tree remains UNKNOWN, so this instance cannot spawn
                # another child or reset the consumed attempt.
        except Exception:
            # Keep pending references; outcome stays unconfirmed/no retry.
            pass
        return reply
