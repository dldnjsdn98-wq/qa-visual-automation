"""One-shot closed-startup framing and the Windows private pipe transport.

Locators select a transport; only retained kernel process handles authenticate peers.
Importing this module never opens a pipe or loads a Windows DLL.
"""
from __future__ import annotations

import ctypes
import hashlib
import json
import re
import secrets
import struct
import time
import uuid
from dataclasses import dataclass

PROFILE = "closed-startup/1"
CONTEXT_LIMIT = 65536
ACK_LIMIT = 1024
U63_MAX = (1 << 63) - 1
CONTEXT_KEYS = frozenset((
    "v", "type", "profile", "context_id", "recipient", "root_id", "launch_id",
    "epoch_u63", "release_digest", "component_digest", "process_identity",
    "registration_digest", "root_set_digest", "active_slot_digest", "ipc_version",
    "pending_schema", "service_state", "renderer_state",
))
ACK_KEYS = frozenset(("v", "type", "profile", "context_id", "recipient", "root_id", "launch_id", "epoch_u63"))
HEX64 = re.compile(r"[0-9a-f]{64}\Z", re.ASCII)
CREATION = re.compile(r"win32-filetime:[0-9a-f]{16}\Z", re.ASCII)
PIPE = re.compile(r"\\\\\.\\pipe\\qa-desktop-[0-9a-f]{32}-[AM]\Z", re.ASCII)


class StartupRejected(RuntimeError):
    """A safe bounded subreason, never an untrusted body or private locator."""


class CompletionUnknown(StartupRejected):
    pass


# GetOverlappedResult observation errors such as INVALID_HANDLE/PARAMETER are
# not evidence that the operation finished. Only these terminal pipe I/O
# results (or success) permit freeing its OVERLAPPED and buffer.
_TERMINAL_IO_ERRORS = frozenset({109, 232, 233, 234, 995})


def epoch_value(value: object) -> int:
    if not isinstance(value, str) or not re.fullmatch(r"[1-9][0-9]{0,18}", value, re.ASCII):
        raise StartupRejected("EPOCH_ENCODING")
    result = int(value)
    if result > U63_MAX:
        raise StartupRejected("EPOCH_OVERFLOW")
    return result


def _uuid(value: object) -> None:
    if not isinstance(value, str):
        raise StartupRejected("UUID_ENCODING")
    try:
        if str(uuid.UUID(value)) != value:
            raise ValueError
    except ValueError as exc:
        raise StartupRejected("UUID_ENCODING") from exc


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise StartupRejected("DUPLICATE_KEY")
        result[key] = value
    return result


def _depth(value, level=0):
    stack = [(value, level)]
    maximum = level
    while stack:
        item, level = stack.pop()
        if isinstance(item, (dict, list)):
            level += 1
            maximum = max(maximum, level)
            if maximum > 12:
                return maximum
            children = item.values() if isinstance(item, dict) else item
            stack.extend((child, level) for child in children)
    return maximum


def decode_frame(frame: bytes, *, ack: bool = False) -> dict:
    limit = ACK_LIMIT if ack else CONTEXT_LIMIT
    if type(frame) is not bytes or not 4 < len(frame) <= limit:
        raise StartupRejected("FRAME_SIZE")
    size = struct.unpack_from("<I", frame)[0]
    if size != len(frame) - 4:
        raise StartupRejected("FRAME_LENGTH")
    try:
        body = frame[4:].decode("utf-8", errors="strict")
        if body.startswith("\ufeff"):
            raise StartupRejected("BOM")
        obj = json.loads(body, object_pairs_hook=_pairs,
                         parse_constant=lambda _: (_ for _ in ()).throw(StartupRejected("JSON_CONSTANT")))
    except (UnicodeError, ValueError, RecursionError) as exc:
        raise StartupRejected("FRAME_JSON") from exc
    if type(obj) is not dict or _depth(obj) > (4 if ack else 12):
        raise StartupRejected("FRAME_DEPTH")
    expected = ACK_KEYS if ack else CONTEXT_KEYS
    if obj.keys() != expected:
        raise StartupRejected("FRAME_KEYS")
    if type(obj["v"]) is not int or obj["v"] != 1 or obj["profile"] != PROFILE:
        raise StartupRejected("FRAME_VERSION")
    if obj["type"] != ("STARTUP_ACK" if ack else "STARTUP_CONTEXT"):
        raise StartupRejected("FRAME_TYPE")
    if obj["recipient"] not in ("A", "M"):
        raise StartupRejected("RECIPIENT")
    if not isinstance(obj["context_id"], str) or not re.fullmatch(r"[0-9a-f]{32}", obj["context_id"], re.ASCII):
        raise StartupRejected("CONTEXT_ID")
    _uuid(obj["root_id"])
    _uuid(obj["launch_id"])
    epoch_value(obj["epoch_u63"])
    if not ack:
        for key in ("release_digest", "component_digest", "registration_digest", "root_set_digest", "active_slot_digest"):
            if not isinstance(obj[key], str) or not HEX64.fullmatch(obj[key]):
                raise StartupRejected("DIGEST")
        identity = obj["process_identity"]
        if type(identity) is not dict or identity.keys() != {"pid", "creation_id"}:
            raise StartupRejected("PROCESS_IDENTITY")
        if type(identity["pid"]) is not int or not 1 <= identity["pid"] <= 0xffffffff:
            raise StartupRejected("PROCESS_PID")
        if not isinstance(identity["creation_id"], str) or not CREATION.fullmatch(identity["creation_id"]):
            raise StartupRejected("PROCESS_CREATION")
        if any(type(obj[k]) is not int or obj[k] != 1 for k in ("ipc_version", "pending_schema")):
            raise StartupRejected("PROTOCOL")
        if obj["service_state"] != "NOT_STARTED" or obj["renderer_state"] != "UNAVAILABLE":
            raise StartupRejected("CLOSED_PROFILE")
    return obj


def encode_frame(obj: dict, *, ack=False) -> bytes:
    raw = json.dumps(obj, ensure_ascii=True, separators=(",", ":"), sort_keys=True, allow_nan=False).encode("utf-8")
    frame = struct.pack("<I", len(raw)) + raw
    decode_frame(frame, ack=ack)
    return frame


def ack_for(context: dict) -> dict:
    return {key: ("STARTUP_ACK" if key == "type" else context[key]) for key in ACK_KEYS}


def verify_ack(context: dict, frame: bytes) -> None:
    if decode_frame(frame, ack=True) != ack_for(context):
        raise StartupRejected("ACK_BINDING")


def make_context(verified, *, root_id, launch_id, epoch, child, root_set_digest, registration_digest):
    if type(epoch) is not int or not 1 <= epoch <= U63_MAX:
        raise StartupRejected("EPOCH_RANGE")
    result = dict(v=1, type="STARTUP_CONTEXT", profile=PROFILE,
                  context_id=secrets.token_hex(16), recipient=child.role,
                  root_id=root_id, launch_id=launch_id, epoch_u63=str(epoch),
                  release_digest=verified.release_digest, component_digest=verified.component_digest,
                  process_identity={"pid": child.pid, "creation_id": child.creation_id},
                  registration_digest=registration_digest, root_set_digest=root_set_digest,
                  active_slot_digest=verified.active_slot_digest, ipc_version=1, pending_schema=1,
                  service_state="NOT_STARTED", renderer_state="UNAVAILABLE")
    decode_frame(encode_frame(result))
    return result


def canonical_digest(record: dict) -> str:
    """The profile's secret-free ASCII-key, integer/string-only encoding."""
    return hashlib.sha256(json.dumps(record, sort_keys=True, ensure_ascii=True,
                                     separators=(",", ":"), allow_nan=False).encode("ascii")).hexdigest()


@dataclass(frozen=True)
class DrainResult:
    io_drained: bool
    workers_quiesced: bool


class WindowsPipe:
    """Single-instance byte pipe; each pending operation owns its OVERLAPPED.

    A cancelled operation is kept alive until GetOverlappedResult proves completion.
    UNKNOWN intentionally retains the buffers, event and endpoint.
    """
    _recovery = []

    def __init__(self, name: str, *, server: bool, b_handle=0, b_digest=None):
        import os
        if os.name != "nt" or not PIPE.fullmatch(name):
            raise StartupRejected("PIPE_PLATFORM_OR_LOCATOR")
        from ctypes import wintypes as w
        self.w = w
        self.k = ctypes.WinDLL("kernel32", use_last_error=True)
        self.a = ctypes.WinDLL("advapi32", use_last_error=True)
        self.name, self.server = name, server
        self.active = True
        self.pending = None
        self.handle = None
        self.b_handle = b_handle
        self.b_digest = b_digest
        self.read_once = self.write_once = False
        self._configure()
        if server:
            self._create_server()
        else:
            self.handle = self.k.CreateFileW(name, 0xc0000000, 0, None, 3, 0x40000000, None)
            if self.handle in (None, ctypes.c_void_p(-1).value):
                raise StartupRejected("PIPE_OPEN")

    def _configure(self):
        w, k, a = self.w, self.k, self.a
        definitions = {
            "CreateFileW": (w.HANDLE, [w.LPCWSTR, w.DWORD, w.DWORD, ctypes.c_void_p, w.DWORD, w.DWORD, w.HANDLE]),
            "CreateNamedPipeW": (w.HANDLE, [w.LPCWSTR, w.DWORD, w.DWORD, w.DWORD, w.DWORD, w.DWORD, w.DWORD, ctypes.c_void_p]),
            "CreateEventW": (w.HANDLE, [ctypes.c_void_p, w.BOOL, w.BOOL, w.LPCWSTR]),
            "ConnectNamedPipe": (w.BOOL, [w.HANDLE, ctypes.c_void_p]),
            "ReadFile": (w.BOOL, [w.HANDLE, ctypes.c_void_p, w.DWORD, ctypes.c_void_p, ctypes.c_void_p]),
            "WriteFile": (w.BOOL, [w.HANDLE, ctypes.c_void_p, w.DWORD, ctypes.c_void_p, ctypes.c_void_p]),
            "GetOverlappedResult": (w.BOOL, [w.HANDLE, ctypes.c_void_p, ctypes.POINTER(w.DWORD), w.BOOL]),
            "CancelIoEx": (w.BOOL, [w.HANDLE, ctypes.c_void_p]),
            "CloseHandle": (w.BOOL, [w.HANDLE]),
            "GetNamedPipeClientProcessId": (w.BOOL, [w.HANDLE, ctypes.POINTER(w.ULONG)]),
            "GetNamedPipeServerProcessId": (w.BOOL, [w.HANDLE, ctypes.POINTER(w.ULONG)]),
            "WaitForSingleObject": (w.DWORD, [w.HANDLE, w.DWORD]),
            "GetProcessId": (w.DWORD, [w.HANDLE]),
            "GetCurrentProcess": (w.HANDLE, []),
            "LocalFree": (w.HLOCAL, [w.HLOCAL]),
            "PeekNamedPipe": (w.BOOL, [w.HANDLE, ctypes.c_void_p, w.DWORD, ctypes.c_void_p, ctypes.POINTER(w.DWORD), ctypes.c_void_p]),
        }
        for name, (result, args) in definitions.items():
            fn = getattr(k, name)
            fn.restype, fn.argtypes = result, args
        a.OpenProcessToken.argtypes = [w.HANDLE, w.DWORD, ctypes.POINTER(w.HANDLE)]
        a.GetTokenInformation.argtypes = [w.HANDLE, ctypes.c_int, ctypes.c_void_p, w.DWORD, ctypes.POINTER(w.DWORD)]
        a.ConvertSidToStringSidW.argtypes = [ctypes.c_void_p, ctypes.POINTER(w.LPWSTR)]
        a.ConvertStringSecurityDescriptorToSecurityDescriptorW.argtypes = [w.LPCWSTR, w.DWORD, ctypes.POINTER(ctypes.c_void_p), ctypes.c_void_p]

    def _create_server(self):
        w, k, a = self.w, self.k, self.a
        token, needed = w.HANDLE(), w.DWORD()
        if not a.OpenProcessToken(k.GetCurrentProcess(), 8, ctypes.byref(token)):
            raise StartupRejected("OPERATOR_TOKEN")
        sid_text, descriptor = w.LPWSTR(), ctypes.c_void_p()
        try:
            a.GetTokenInformation(token, 1, None, 0, ctypes.byref(needed))
            if not 0 < needed.value <= 65536:
                raise StartupRejected("OPERATOR_TOKEN_SIZE")
            buf = ctypes.create_string_buffer(needed.value)
            if not a.GetTokenInformation(token, 1, buf, len(buf), ctypes.byref(needed)):
                raise StartupRejected("OPERATOR_IDENTITY")
            sid = ctypes.cast(buf, ctypes.POINTER(ctypes.c_void_p))[0]
            if not a.ConvertSidToStringSidW(sid, ctypes.byref(sid_text)):
                raise StartupRejected("OPERATOR_SID")
            if not a.ConvertStringSecurityDescriptorToSecurityDescriptorW(
                    "D:P(A;;GA;;;" + sid_text.value + ")", 1, ctypes.byref(descriptor), None):
                raise StartupRejected("PIPE_SECURITY")
            class Security(ctypes.Structure):
                _fields_ = [("length", w.DWORD), ("descriptor", ctypes.c_void_p), ("inherit", w.BOOL)]
            sa = Security(ctypes.sizeof(Security), descriptor.value, False)
            self.handle = k.CreateNamedPipeW(self.name, 3 | 0x40000000 | 0x80000,
                                            8, 1, CONTEXT_LIMIT, ACK_LIMIT, 0, ctypes.byref(sa))
            if self.handle in (None, ctypes.c_void_p(-1).value):
                raise StartupRejected("PIPE_CREATE_OR_COLLISION")
        finally:
            k.CloseHandle(token)
            if sid_text:
                k.LocalFree(ctypes.cast(sid_text, w.HLOCAL))
            if descriptor.value:
                k.LocalFree(descriptor)

    def _operation(self, function, buffer, length, deadline, *, connect=False):
        w, k = self.w, self.k
        class Overlapped(ctypes.Structure):
            _fields_ = [("internal", ctypes.c_size_t), ("internal_high", ctypes.c_size_t),
                        ("offset", w.DWORD), ("offset_high", w.DWORD), ("event", w.HANDLE)]
        if self.pending is not None or not self.active:
            raise StartupRejected("PIPE_INACTIVE_OR_PENDING")
        event = k.CreateEventW(None, True, False, None)
        if not event:
            raise StartupRejected("PIPE_EVENT")
        ov = Overlapped(0, 0, 0, 0, event)
        self.pending = (ov, buffer, event)
        ok = function(self.handle, ctypes.byref(ov)) if connect else function(self.handle, buffer, length, None, ctypes.byref(ov))
        err = ctypes.get_last_error() if not ok else 0
        if connect and err == 535:  # ERROR_PIPE_CONNECTED: connection predates ConnectNamedPipe
            self.pending = None
            k.CloseHandle(event)
            return 0
        if not ok and err != 997:
            self.pending = None
            k.CloseHandle(event)
            raise StartupRejected("PIPE_IO")
        remaining = max(0, int((deadline - time.monotonic()) * 1000))
        if not ok and k.WaitForSingleObject(event, remaining) != 0:
            self.active = False
            k.CancelIoEx(self.handle, ctypes.byref(ov))
            raise CompletionUnknown("PIPE_COMPLETION_PENDING")
        count = w.DWORD()
        if not k.GetOverlappedResult(self.handle, ctypes.byref(ov), ctypes.byref(count), False):
            err = ctypes.get_last_error()
            if err not in _TERMINAL_IO_ERRORS:
                self.active = False
                raise CompletionUnknown("PIPE_COMPLETION_UNOBSERVED")
            if not k.CloseHandle(event):
                self.active = False
                raise CompletionUnknown("PIPE_EVENT_CLOSE_UNKNOWN")
            self.pending = None
            raise StartupRejected("PIPE_COMPLETION_FAILED")
        if not k.CloseHandle(event):
            self.active = False
            raise CompletionUnknown("PIPE_EVENT_CLOSE_UNKNOWN")
        self.pending = None
        return count.value

    def authenticate_child(self, child, deadline):
        self._operation(self.k.ConnectNamedPipe, None, 0, deadline, connect=True)
        pid = self.w.ULONG()
        if not self.k.GetNamedPipeClientProcessId(self.handle, ctypes.byref(pid)):
            raise StartupRejected("PIPE_PEER")
        child.assert_peer(pid.value)

    def authenticate_server(self, evidence):
        """Consume native observations, never JSON's claim to be its own peer."""
        import _qa_bootstrap
        if self.server or type(self.b_handle) is not int or self.b_handle <= 0:
            raise StartupRejected("INHERITED_B_HANDLE")
        # The sealed host owns this operation and its compiled/embedded B pins.
        # A generic Python module cannot provide the native evidence/host module.
        return _qa_bootstrap.verify_b_peer(self.handle, self.b_handle)

    def wait_for_revoke(self):
        # No service work is admitted in this profile. EOF/B death closes A.
        while self.active:
            if self.k.WaitForSingleObject(self.b_handle, 0) != 258:
                self.revoke()
                return
            available = self.w.DWORD()
            if not self.k.PeekNamedPipe(self.handle, None, 0, None, ctypes.byref(available), None):
                if ctypes.get_last_error() in (109, 232, 233):
                    self.revoke()
                    return
                raise StartupRejected("PIPE_LOSS")
            if available.value:
                raise StartupRejected("EXTRA_FRAME")
            time.sleep(0.01)

    def _read_exact(self, size, deadline):
        result = bytearray()
        while len(result) < size:
            buf = ctypes.create_string_buffer(size - len(result))
            count = self._operation(self.k.ReadFile, buf, len(buf), deadline)
            if not count:
                raise StartupRejected("PIPE_EOF")
            result.extend(buf.raw[:count])
        return bytes(result)

    def read_frame(self, deadline, *, ack=False):
        if self.read_once:
            raise StartupRejected("SECOND_FRAME")
        self.read_once = True
        prefix = self._read_exact(4, deadline)
        size = struct.unpack("<I", prefix)[0]
        if not 0 < size <= (ACK_LIMIT if ack else CONTEXT_LIMIT) - 4:
            raise StartupRejected("FRAME_SIZE")
        frame = prefix + self._read_exact(size, deadline)
        decode_frame(frame, ack=ack)
        self.assert_no_extra()
        return frame

    def write_frame(self, frame, deadline, *, ack=False):
        decode_frame(frame, ack=ack)
        if self.write_once:
            raise StartupRejected("SECOND_FRAME")
        self.write_once = True
        offset = 0
        while offset < len(frame):
            buf = ctypes.create_string_buffer(frame[offset:])
            count = self._operation(self.k.WriteFile, buf, len(frame) - offset, deadline)
            if not count:
                raise StartupRejected("PIPE_WRITE")
            offset += count

    def assert_no_extra(self):
        available = self.w.DWORD()
        if not self.k.PeekNamedPipe(self.handle, None, 0, None, ctypes.byref(available), None):
            raise StartupRejected("PIPE_LOSS")
        if available.value:
            raise StartupRejected("EXTRA_FRAME")

    def revoke(self):
        self.active = False
        if self.pending is not None:
            self.k.CancelIoEx(self.handle, ctypes.byref(self.pending[0]))

    def close_and_drain(self, deadline):
        self.revoke()
        if self.pending is not None:
            ov, _, event = self.pending
            remaining = max(0, int((deadline - time.monotonic()) * 1000))
            if self.k.WaitForSingleObject(event, remaining) != 0:
                self._recovery.append(self)
                return DrainResult(False, True)
            count = self.w.DWORD()
            if not self.k.GetOverlappedResult(self.handle, ctypes.byref(ov), ctypes.byref(count), False):
                if ctypes.get_last_error() not in _TERMINAL_IO_ERRORS:
                    self._recovery.append(self)
                    return DrainResult(False, True)
            if not self.k.CloseHandle(event):
                self._recovery.append(self)
                return DrainResult(False, True)
            self.pending = None
        if self.handle:
            if not self.k.CloseHandle(self.handle):
                self._recovery.append(self)
                return DrainResult(False, True)
            self.handle = None
        return DrainResult(True, True)


class ChannelFactory:
    def create(self, role):
        if role not in ("A", "M"):
            raise StartupRejected("RECIPIENT")
        return WindowsPipe("\\\\.\\pipe\\qa-desktop-" + secrets.token_hex(16) + "-" + role, server=True)
