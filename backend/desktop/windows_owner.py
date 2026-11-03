"""Win32 ownership for the sealed B closed-startup host; no import-time effects.

The verifier supplies ``VerifiedInstallation`` and native-authenticated root
policy plus immutable artifacts with relative_path/digest/length/lifetime.
``artifact_views`` is keyed by relative_path and retains the *opened* bytes.
No input here is a replacement for the installed verifier or native host proof.

Native host ABI (WINAPI, exported by the already loaded executable):
  uint64_t BLeaseRetainHandle(HANDLE, DWORD kind); // duplicate; zero = failure
  BOOL BLeaseReleaseHandle(uint64_t token);       // self tokens NEVER released
  BOOL BLeaseQuiesce(void);                       // seal new access, not an ACK
  DWORD BLeaseQueryQuiescence(void);              // bits: IO=1, workers=2, tail=4
Kinds: SELF=1, SESSION=2, CHILD=3. Native ownership outlives Python finalization.
The tail bit requires a real native last-access/finalizer barrier. Missing ABI,
unsupported barrier, or uncertain completion cannot produce a successful close.
Native qualification, including death containment/power-loss behavior, is NOT
established by this source. This module never builds/loads the native host.

Provision schema: control/coordinator.lock (existing, exclusive open),
control/epoch.journal (two 4096-byte records), control/root-registration.json.
Initial journal is encode_epoch_record(root_id=...) * EPOCH_RECORD_COUNT.
Checksums detect corruption; they confer no authenticity/rollback protection.
Native record layout, little-endian, offsets in bytes:
  0 magic[8]=BDESKJ01; 8 version:u32=1; 12 record_size:u32=4096;
  16 sequence:u64<=2^63-1; 24 epoch:u64<=2^63-1;
  32 root UUID network-order bytes[16]; 48 launch UUID bytes[16] (zero if absent);
  64 state:u32 (CLOSED=0,EPOCH_COMMITTED=1,LAUNCH_INTENT=2,
                CHILD_REGISTERED=3,REVOKED=4); 68 child_count:u32<=2;
  72 child[0],120 child[1]: each 48 bytes, <B3xIQ32s:
    role:u8(A=1,M=2), three zero bytes, pid:u32, creation FILETIME:u64,
    image SHA256 bytes[32]. Unused child slots/padding to byte4063 are zero.
  4064 SHA256 bytes[32] of bytes0..4063. File=two records, exactly8192bytes.
Only the two identical sequence0/epoch0/CLOSED records may tie. Otherwise the
two sequences differ by exactly one and must form a legal state transition.
stage_session_tail(journal_handle, offset, closed_record, root_lock_handle,
                   owned_process_handles, job_handle, original_handles,
                   outcome_exit_code) is the built-in native tail handoff.
Python never writes the staged CLOSED record or treats exit72 as completion.
S1 current commit: the complete locked verification byte set is passed to the
native same-bytes namespace/durability gate. Its one-shot capsule is bound to
the original root-lock keeper token and must be consumed before epoch writing.
Readonly handles are not presumed flush-capable. Unsupported rights/OS/recipe
are HOLD; no reopen-for-write, volume/admin flush, repair, or marker fallback.
Fresh ProvisionOwner only drives the sealed native operation from the real
VerifiedProvisionSeed. Registration v1 remains the sole commit record.
Requested gpt-6.1-sol/xhigh; actual unverified. No tests/native calls executed.
"""
from __future__ import annotations

import ctypes as C
from ctypes import wintypes as W
import hashlib
import importlib
from importlib.machinery import BuiltinImporter
import json
import math
import ntpath
import os
from pathlib import Path, PureWindowsPath
import re
import struct
import threading
import time
from types import BuiltinFunctionType, MappingProxyType
from typing import Mapping
import uuid
from dataclasses import dataclass, field


U63_MAX = (1 << 63) - 1
EPOCH_RECORD_SIZE = 4096
EPOCH_RECORD_COUNT = 2
LOCK_RELATIVE = ("control", "coordinator.lock")
JOURNAL_RELATIVE = ("control", "epoch.journal")
REGISTRATION_RELATIVE = ("control", "root-registration.json")
_MAGIC = b"BDESKJ01"
_HEADER = struct.Struct("<8sIIQQ16s16sII")
_CHILD = struct.Struct("<B3xIQ32s")
_STATES = {"CLOSED": 0, "EPOCH_COMMITTED": 1, "LAUNCH_INTENT": 2,
           "CHILD_REGISTERED": 3, "REVOKED": 4}
_ROLES = {"A": 1, "M": 2}
_SELF, _SESSION, _CHILD_LEASE = 1, 2, 3
_INVALID = C.c_void_p(-1).value
_RECOVERY_LEASES: list[object] = []  # Native keeper, not this list, owns handles.
_KEEP = object()
_LOCAL_APP_DATA = "f1b32785-6fba-4fcf-9d55-7b8e7f157091"
_PROVISION_SESSIONS: list[object] = []


class OwnershipError(RuntimeError):
    """A bounded, path-free reason suitable for the coordinator result."""


class RecoveryRequired(OwnershipError):
    pass


def _native_method(name):
    """Resolve a sealed built-in method; Python stand-ins cannot issue proof."""
    try:
        if BuiltinImporter.find_spec("_qa_bootstrap") is None:
            raise OwnershipError("NATIVE_OPERATION_UNAVAILABLE")
        module = importlib.import_module("_qa_bootstrap")
        if (module.__spec__ is None or module.__spec__.origin != "built-in"
                or module.__spec__.loader is not BuiltinImporter):
            raise OwnershipError("NATIVE_OPERATION_ORIGIN")
        method = getattr(module, name)
        if (not isinstance(method, BuiltinFunctionType) or method.__self__ is not module
                or method.__module__ != "_qa_bootstrap"):
            raise OwnershipError("NATIVE_OPERATION_ORIGIN")
        return method
    except (ImportError, AttributeError, TypeError):
        raise OwnershipError("NATIVE_OPERATION_UNAVAILABLE") from None


def _opaque_native_result(value):
    # This is only a transport sanity check. The built-in consumer validates the
    # actual capsule name, pointer, lease generation and single-use provenance.
    if type(value).__name__ != "PyCapsule":
        raise RecoveryRequired("NATIVE_COMMIT_EVIDENCE_ENCODING")
    return value


def _uuid(value: str) -> uuid.UUID:
    try:
        parsed = uuid.UUID(value)
    except (ValueError, TypeError, AttributeError):
        raise OwnershipError("INVALID_UUID") from None
    if str(parsed) != value or parsed.int == 0:
        raise OwnershipError("INVALID_UUID")
    return parsed


def _u63(value: int, *, zero: bool = False) -> int:
    if type(value) is not int or not (0 if zero else 1) <= value <= U63_MAX:
        raise OwnershipError("INVALID_U63")
    return value


def _digest(value: str) -> str:
    if type(value) is not str or re.fullmatch(r"[0-9a-f]{64}", value) is None:
        raise OwnershipError("INVALID_DIGEST")
    return value


def _parts(value) -> tuple[str, ...]:
    if isinstance(value, str):
        value = tuple(value.split("/"))
    if not isinstance(value, (tuple, list)) or not value:
        raise OwnershipError("INVALID_RELATIVE_PATH")
    reserved = {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)),
                *(f"LPT{i}" for i in range(1, 10))}
    result = tuple(value)
    for part in result:
        if (type(part) is not str or not part or part in (".", "..")
                or part[-1:] in (" ", ".") or part.split(".")[0].upper() in reserved
                or any(ord(c) < 32 or c in '\\/:*?"<>|' for c in part)):
            raise OwnershipError("INVALID_RELATIVE_PATH")
    return result


@dataclass(frozen=True)
class FileIdentity:
    volume_serial: int
    file_id: str

    def __post_init__(self):
        if (type(self.volume_serial) is not int or not 0 <= self.volume_serial < 1 << 64
                or re.fullmatch(r"[0-9a-f]{32}", self.file_id) is None):
            raise OwnershipError("INVALID_FILE_IDENTITY")

    def as_dict(self) -> dict:
        return {"volume_serial": self.volume_serial, "file_id": self.file_id}


@dataclass(frozen=True)
class OwnerRootSpec:
    known_folder_id: str
    relative_root: tuple[str, ...]
    root_id: str
    identities: Mapping[str, FileIdentity | Mapping]

@dataclass(frozen=True)
class _Record:
    sequence: int
    epoch: int
    root_id: str
    state: str
    launch_id: str | None
    children: tuple[tuple[str, int, str, str], ...]


def encode_epoch_record(*, root_id: str, sequence: int = 0, epoch: int = 0,
                        state: str = "CLOSED", launch_id: str | None = None,
                        children=()) -> bytes:
    """Encode one fixed record. Children: (role, pid, creation_id, image_digest)."""
    root = _uuid(root_id)
    _u63(sequence, zero=True)
    _u63(epoch, zero=True)
    if state not in _STATES or len(children) > 2:
        raise OwnershipError("JOURNAL_SCHEMA")
    launch = _uuid(launch_id).bytes if launch_id is not None else bytes(16)
    if ((sequence < epoch)
            or (epoch == 0 and (sequence != 0 or state != "CLOSED" or children or launch_id))
            or (epoch > 0 and state in ("LAUNCH_INTENT", "CHILD_REGISTERED") and not launch_id)
            or (state == "EPOCH_COMMITTED" and (launch_id or children))
            or (state == "CHILD_REGISTERED" and not children)):
        raise OwnershipError("JOURNAL_SCHEMA")
    body = bytearray(EPOCH_RECORD_SIZE - 32)
    _HEADER.pack_into(body, 0, _MAGIC, 1, EPOCH_RECORD_SIZE, sequence, epoch,
                      root.bytes, launch, _STATES[state], len(children))
    roles, pids = set(), set()
    for index, child in enumerate(children):
        role, pid, creation_id, digest = child
        if (role not in _ROLES or role in roles or type(pid) is not int
                or not 0 < pid < 1 << 32 or pid in pids or type(creation_id) is not str
                or re.fullmatch(r"win32-filetime:[0-9a-f]{16}", creation_id) is None):
            raise OwnershipError("JOURNAL_CHILD_SCHEMA")
        roles.add(role)
        pids.add(pid)
        _CHILD.pack_into(body, _HEADER.size + index * _CHILD.size, _ROLES[role], pid,
                         int(creation_id.split(":")[1], 16), bytes.fromhex(_digest(digest)))
    return bytes(body) + hashlib.sha256(body).digest()


def _decode_record(raw: bytes) -> _Record:
    if (len(raw) != EPOCH_RECORD_SIZE
            or hashlib.sha256(raw[:-32]).digest() != raw[-32:]):
        raise RecoveryRequired("JOURNAL_CHECKSUM")
    magic, version, size, seq, epoch, root, launch, state, count = _HEADER.unpack_from(raw)
    if (magic != _MAGIC or version != 1 or size != EPOCH_RECORD_SIZE
            or state not in _STATES.values() or count > 2):
        raise RecoveryRequired("JOURNAL_SCHEMA")
    children = []
    for index in range(count):
        role, pid, creation, digest = _CHILD.unpack_from(raw, _HEADER.size + index * _CHILD.size)
        if role not in (1, 2):
            raise RecoveryRequired("JOURNAL_CHILD_SCHEMA")
        children.append(("A" if role == 1 else "M", pid, f"win32-filetime:{creation:016x}", digest.hex()))
    record = _Record(seq, epoch, str(uuid.UUID(bytes=root)),
                     next(k for k, v in _STATES.items() if v == state),
                     str(uuid.UUID(bytes=launch)) if any(launch) else None, tuple(children))
    try:
        canonical = encode_epoch_record(root_id=record.root_id, sequence=seq, epoch=epoch,
                                        state=record.state, launch_id=record.launch_id,
                                        children=record.children)
    except OwnershipError:
        raise RecoveryRequired("JOURNAL_SCHEMA") from None
    if canonical != raw:  # Includes fixed padding, reserved bits, and child slots.
        raise RecoveryRequired("JOURNAL_NONCANONICAL")
    return record


# Fixed-width Win32 ABI. No DLL lookup/load/call occurs while importing this file.
class _GUID(C.Structure):
    _fields_ = [("data", C.c_ubyte * 16)]


class _FILE_ID_INFO(C.Structure):
    _fields_ = [("volume", C.c_uint64), ("file_id", C.c_ubyte * 16)]


class _TAG_INFO(C.Structure):
    _fields_ = [("attributes", W.DWORD), ("tag", W.DWORD)]


class _STANDARD_INFO(C.Structure):
    _fields_ = [("allocation", C.c_int64), ("size", C.c_int64), ("links", W.DWORD),
                ("delete_pending", C.c_ubyte), ("directory", C.c_ubyte)]


class _STARTUPINFO(C.Structure):
    _fields_ = [("cb", W.DWORD), ("reserved", W.LPWSTR), ("desktop", W.LPWSTR),
                ("title", W.LPWSTR), ("x", W.DWORD), ("y", W.DWORD),
                ("xsize", W.DWORD), ("ysize", W.DWORD), ("xchars", W.DWORD),
                ("ychars", W.DWORD), ("fill", W.DWORD), ("flags", W.DWORD),
                ("show", W.WORD), ("reserved2_size", W.WORD), ("reserved2", C.c_void_p),
                ("stdin", W.HANDLE), ("stdout", W.HANDLE), ("stderr", W.HANDLE)]


class _STARTUPINFOEX(C.Structure):
    _fields_ = [("startup", _STARTUPINFO), ("attributes", C.c_void_p)]


class _PROCESS_INFO(C.Structure):
    _fields_ = [("process", W.HANDLE), ("thread", W.HANDLE), ("pid", W.DWORD), ("tid", W.DWORD)]


class _BASIC_LIMITS(C.Structure):
    _fields_ = [("process_time", C.c_int64), ("job_time", C.c_int64), ("flags", W.DWORD),
                ("min_ws", C.c_size_t), ("max_ws", C.c_size_t), ("active_limit", W.DWORD),
                ("affinity", C.c_size_t), ("priority", W.DWORD), ("scheduling", W.DWORD)]


class _IO_COUNTERS(C.Structure):
    _fields_ = [(name, C.c_uint64) for name in
                ("read_ops", "write_ops", "other_ops", "read_bytes", "write_bytes", "other_bytes")]


class _EXTENDED_LIMITS(C.Structure):
    _fields_ = [("basic", _BASIC_LIMITS), ("io", _IO_COUNTERS),
                ("process_memory", C.c_size_t), ("job_memory", C.c_size_t),
                ("peak_process_memory", C.c_size_t), ("peak_job_memory", C.c_size_t)]


class _JOB_PORT(C.Structure):
    _fields_ = [("key", C.c_void_p), ("port", W.HANDLE)]


class _ACCOUNTING(C.Structure):
    _fields_ = [("user", C.c_int64), ("kernel", C.c_int64), ("period_user", C.c_int64),
                ("period_kernel", C.c_int64), ("faults", W.DWORD), ("total", W.DWORD),
                ("active", W.DWORD), ("terminated", W.DWORD)]


class _Win32:
    def __init__(self):
        if os.name != "nt":
            raise OwnershipError("WINDOWS_REQUIRED")
        self.k = C.WinDLL("kernel32.dll", use_last_error=True, winmode=0x800)
        self.shell = C.WinDLL("shell32.dll", use_last_error=True, winmode=0x800)
        self.ole = C.WinDLL("ole32.dll", use_last_error=True, winmode=0x800)
        specs = {
            "CreateFileW": (W.HANDLE, [W.LPCWSTR, W.DWORD, W.DWORD, C.c_void_p, W.DWORD, W.DWORD, W.HANDLE]),
            "CloseHandle": (W.BOOL, [W.HANDLE]),
            "GetFileInformationByHandleEx": (W.BOOL, [W.HANDLE, C.c_int, C.c_void_p, W.DWORD]),
            "GetFinalPathNameByHandleW": (W.DWORD, [W.HANDLE, W.LPWSTR, W.DWORD, W.DWORD]),
            "GetVolumeInformationByHandleW": (W.BOOL, [W.HANDLE, W.LPWSTR, W.DWORD, C.c_void_p, C.c_void_p, C.c_void_p, W.LPWSTR, W.DWORD]),
            "GetDriveTypeW": (W.UINT, [W.LPCWSTR]),
            "SetFilePointerEx": (W.BOOL, [W.HANDLE, C.c_int64, C.c_void_p, W.DWORD]),
            "ReadFile": (W.BOOL, [W.HANDLE, C.c_void_p, W.DWORD, C.POINTER(W.DWORD), C.c_void_p]),
            "WriteFile": (W.BOOL, [W.HANDLE, C.c_void_p, W.DWORD, C.POINTER(W.DWORD), C.c_void_p]),
            "FlushFileBuffers": (W.BOOL, [W.HANDLE]),
            "GetCurrentProcess": (W.HANDLE, []),
            "DuplicateHandle": (W.BOOL, [W.HANDLE, W.HANDLE, W.HANDLE, C.POINTER(W.HANDLE), W.DWORD, W.BOOL, W.DWORD]),
            "CreateJobObjectW": (W.HANDLE, [C.c_void_p, W.LPCWSTR]),
            "SetInformationJobObject": (W.BOOL, [W.HANDLE, C.c_int, C.c_void_p, W.DWORD]),
            "QueryInformationJobObject": (W.BOOL, [W.HANDLE, C.c_int, C.c_void_p, W.DWORD, C.c_void_p]),
            "AssignProcessToJobObject": (W.BOOL, [W.HANDLE, W.HANDLE]),
            "IsProcessInJob": (W.BOOL, [W.HANDLE, W.HANDLE, C.POINTER(W.BOOL)]),
            "CreateIoCompletionPort": (W.HANDLE, [W.HANDLE, W.HANDLE, C.c_size_t, W.DWORD]),
            "GetQueuedCompletionStatus": (W.BOOL, [W.HANDLE, C.POINTER(W.DWORD), C.POINTER(C.c_size_t), C.POINTER(C.c_void_p), W.DWORD]),
            "InitializeProcThreadAttributeList": (W.BOOL, [C.c_void_p, W.DWORD, W.DWORD, C.POINTER(C.c_size_t)]),
            "UpdateProcThreadAttribute": (W.BOOL, [C.c_void_p, W.DWORD, C.c_size_t, C.c_void_p, C.c_size_t, C.c_void_p, C.c_void_p]),
            "DeleteProcThreadAttributeList": (None, [C.c_void_p]),
            "CreateProcessW": (W.BOOL, [W.LPCWSTR, W.LPWSTR, C.c_void_p, C.c_void_p, W.BOOL, W.DWORD, C.c_void_p, W.LPCWSTR, C.POINTER(_STARTUPINFOEX), C.POINTER(_PROCESS_INFO)]),
            "GetProcessId": (W.DWORD, [W.HANDLE]),
            "GetProcessTimes": (W.BOOL, [W.HANDLE, C.POINTER(W.FILETIME), C.POINTER(W.FILETIME), C.POINTER(W.FILETIME), C.POINTER(W.FILETIME)]),
            "QueryFullProcessImageNameW": (W.BOOL, [W.HANDLE, W.DWORD, W.LPWSTR, C.POINTER(W.DWORD)]),
            "WaitForSingleObject": (W.DWORD, [W.HANDLE, W.DWORD]),
            "ResumeThread": (W.DWORD, [W.HANDLE]),
            "GetWindowsDirectoryW": (W.UINT, [W.LPWSTR, W.UINT]),
            "GetModuleHandleW": (W.HMODULE, [W.LPCWSTR]),
            "GetProcAddress": (C.c_void_p, [W.HMODULE, C.c_char_p]),
        }
        for name, (result, arguments) in specs.items():
            fn = getattr(self.k, name)
            fn.restype, fn.argtypes = result, arguments
        self.shell.SHGetKnownFolderPath.restype = C.c_long
        self.shell.SHGetKnownFolderPath.argtypes = [C.POINTER(_GUID), W.DWORD, W.HANDLE, C.POINTER(C.c_void_p)]
        self.ole.CoTaskMemFree.restype, self.ole.CoTaskMemFree.argtypes = None, [C.c_void_p]

    @staticmethod
    def require(value, reason):
        if not value:
            raise OwnershipError(reason)
        return value

    def close(self, handle):
        self.require(self.k.CloseHandle(handle), "HANDLE_CLOSE_FAILED")

    def identity(self, handle) -> FileIdentity:
        info = _FILE_ID_INFO()
        self.require(self.k.GetFileInformationByHandleEx(handle, 18, C.byref(info), C.sizeof(info)), "FILE_ID_UNKNOWN")
        return FileIdentity(int(info.volume), bytes(info.file_id).hex())

    def standard(self, handle):
        info = _STANDARD_INFO()
        self.require(self.k.GetFileInformationByHandleEx(handle, 1, C.byref(info), C.sizeof(info)), "FILE_STATE_UNKNOWN")
        if info.delete_pending:
            raise OwnershipError("FILE_DELETE_PENDING")
        return info

    def open(self, path, *, directory=False, writable=False, exclusive=False):
        # OPEN_EXISTING + OPEN_REPARSE_POINT. No creation or transparent traversal.
        absolute = _absolute(path)
        access = 0x100080 if directory else 0x80000000
        if writable:
            access |= 0x40000000
        handle = self.k.CreateFileW("\\\\?\\" + absolute, access, 0 if exclusive else 1,
                                    None, 3, 0x00200000 | (0x02000000 if directory else 0), None)
        if handle in (None, _INVALID):
            raise OwnershipError("EXISTING_HANDLE_UNAVAILABLE")
        try:
            tag = _TAG_INFO()
            self.require(self.k.GetFileInformationByHandleEx(handle, 9, C.byref(tag), C.sizeof(tag)), "REPARSE_STATE_UNKNOWN")
            if tag.attributes & 0x400 or bool(tag.attributes & 0x10) != directory:
                raise OwnershipError("REPARSE_OR_TYPE_REJECTED")
            standard = self.standard(handle)
            if not directory and standard.links != 1:
                raise OwnershipError("FILE_ALIAS_REJECTED")
            final = C.create_unicode_buffer(32768)
            length = self.k.GetFinalPathNameByHandleW(handle, final, len(final), 0)
            if not length or length >= len(final) or ntpath.normcase(final.value) != ntpath.normcase("\\\\?\\" + absolute):
                raise OwnershipError("CANONICAL_PATH_MISMATCH")
            filesystem = C.create_unicode_buffer(32)
            self.require(self.k.GetVolumeInformationByHandleW(handle, None, 0, None, None, None,
                                                             filesystem, len(filesystem)), "VOLUME_STATE_UNKNOWN")
            if filesystem.value != "NTFS":
                raise OwnershipError("LOCAL_NTFS_REQUIRED")
            return int(handle)
        except BaseException:
            self.close(handle)
            raise

    def read(self, handle: int, offset: int, length: int) -> bytes:
        self.require(self.k.SetFilePointerEx(handle, offset, None, 0), "HANDLE_SEEK_FAILED")
        chunks = []
        remaining = length
        while remaining:
            buffer = C.create_string_buffer(min(remaining, 1024 * 1024))
            got = W.DWORD()
            self.require(self.k.ReadFile(handle, buffer, len(buffer), C.byref(got), None), "HANDLE_READ_FAILED")
            if not got.value or got.value > remaining:
                raise OwnershipError("HANDLE_SHORT_READ")
            chunks.append(buffer.raw[:got.value])
            remaining -= got.value
        return b"".join(chunks)


def _absolute(path) -> str:
    text = os.fspath(path)
    win = PureWindowsPath(text)
    if (not isinstance(text, str) or not win.is_absolute() or len(win.drive) != 2
            or win.drive[1] != ":" or not win.drive[0].isascii() or not win.drive[0].isalpha()
            or text.startswith(("\\\\", "//"))):
        raise OwnershipError("LOCAL_ABSOLUTE_PATH_REQUIRED")
    if win.parts[1:]:
        _parts(win.parts[1:])
    return str(win)


def _chain(path):
    path = PureWindowsPath(_absolute(path))
    result = [Path(path.anchor)]
    for part in path.parts[1:]:
        result.append(result[-1] / part)
    return result


def known_folder_root(policy) -> Path:
    """Resolve a configured Known Folder; do not expand environment/CLI paths."""
    # Production build policy names the same Known Folder the native host uses.
    # The explicit GUID/tuple spelling is also used by the provision helper.
    if isinstance(policy, Mapping) and "known_folder" in policy:
        if policy["known_folder"] != "LocalAppData":
            raise OwnershipError("KNOWN_FOLDER_PROFILE")
        folder_id, suffix = _LOCAL_APP_DATA, policy["relative_path"]
    else:
        folder_id = policy["known_folder_id"] if isinstance(policy, Mapping) else policy.known_folder_id
        suffix = policy["relative_root"] if isinstance(policy, Mapping) else policy.relative_root
    if folder_id != _LOCAL_APP_DATA:
        raise OwnershipError("KNOWN_FOLDER_PROFILE")
    folder = _uuid(folder_id)
    components = _parts(suffix)
    if len(components) < 2:
        raise OwnershipError("ROOT_SUFFIX_TOO_BROAD")
    api = _Win32()
    guid = _GUID((C.c_ubyte * 16).from_buffer_copy(folder.bytes_le))
    allocated = C.c_void_p()
    # KF_FLAG_DONT_VERIFY avoids creation; owner opens every existing ancestor.
    hr = api.shell.SHGetKnownFolderPath(C.byref(guid), 0x4000, None, C.byref(allocated))
    if hr < 0 or not allocated.value:
        raise OwnershipError("KNOWN_FOLDER_UNAVAILABLE")
    try:
        base = _absolute(C.wstring_at(allocated))
        if api.k.GetDriveTypeW(PureWindowsPath(base).anchor) != 3:
            raise OwnershipError("FIXED_LOCAL_VOLUME_REQUIRED")
        return Path(base).joinpath(*components)
    finally:
        api.ole.CoTaskMemFree(allocated)


def inspect_ntfs_no_reparse(path) -> FileIdentity:
    """Read-only provision helper; handles stay pinned through the whole walk."""
    api, handles = _Win32(), []
    try:
        absolute = _absolute(path)
        if api.k.GetDriveTypeW(PureWindowsPath(absolute).anchor) != 3:
            raise OwnershipError("FIXED_LOCAL_VOLUME_REQUIRED")
        for component in _chain(absolute):
            handles.append(api.open(component, directory=True))
        return api.identity(handles[-1])
    finally:
        for handle in reversed(handles):
            api.close(handle)


class _NativeKeeper:
    """Use only sealed host entry points, never a Python callback/trusted flag.

    The existing built-in keep_handles/begin_quiescence ABI can retain UNKNOWN
    ownership. It has no release or finalizer barrier, so cannot close a session.
    The documented BLease ABI additionally supports qualified normal teardown.
    """
    def __init__(self, api: _Win32, evidence):
        try:
            self.module = importlib.import_module("_qa_bootstrap")
            if (self.module.__spec__ is None or self.module.__spec__.origin != "built-in"
                    or not isinstance(self.module.keep_handles, BuiltinFunctionType)
                    or not isinstance(self.module.begin_quiescence, BuiltinFunctionType)):
                raise OwnershipError("NATIVE_KEEPER_ORIGIN")
            self.capsule = evidence["protection_keeper"]
        except (ImportError, AttributeError, KeyError, TypeError):
            raise OwnershipError("NATIVE_KEEPER_UNAVAILABLE") from None
        self.functions = {}
        host = api.k.GetModuleHandleW(None)
        signatures = {
            "BLeaseRetainHandle": (C.c_uint64, (W.HANDLE, W.DWORD)),
            "BLeaseReleaseHandle": (W.BOOL, (C.c_uint64,)),
            "BLeaseQuiesce": (W.BOOL, ()),
            "BLeaseQueryQuiescence": (W.DWORD, ()),
        }
        for name, (result, arguments) in signatures.items():
            pointer = api.k.GetProcAddress(host, name.encode("ascii"))
            if pointer:
                self.functions[name] = C.WINFUNCTYPE(result, *arguments)(pointer)
        if len(self.functions) != len(signatures):
            self.functions.clear()

    def retain(self, handle: int, kind: int) -> int | None:
        if self.functions:
            token = int(self.functions["BLeaseRetainHandle"](handle, kind))
            if not token:
                raise RecoveryRequired("NATIVE_KEEPER_RETAIN_FAILED")
            return token
        count = self.module.keep_handles([handle], closure="self" if kind == _SELF else "recovery")
        if type(count) is not int or count != 1:
            raise RecoveryRequired("NATIVE_KEEPER_RETAIN_FAILED")
        return None  # Process-lifetime native duplicate; intentionally unreleasable.

    def release(self, token: int | None):
        if not self.functions or token is None:
            raise RecoveryRequired("NATIVE_KEEPER_RELEASE_UNAVAILABLE")
        if not self.functions["BLeaseReleaseHandle"](token):
            raise RecoveryRequired("NATIVE_KEEPER_RELEASE_FAILED")

    def quiesce(self) -> tuple[bool, bool, bool]:
        if self.functions:
            if not self.functions["BLeaseQuiesce"]():
                return False, False, False
            bits = int(self.functions["BLeaseQueryQuiescence"]())
            if bits & ~7:
                raise RecoveryRequired("NATIVE_QUIESCENCE_SCHEMA")
            return bool(bits & 1), bool(bits & 2), bool(bits & 4)
        observed = self.module.begin_quiescence(self.capsule)
        # This observes owner/native work only. Coordinator separately requires
        # channel OVERLAPPED drain and channel worker completion before staging.
        if not isinstance(observed, dict) or type(observed.get("active_native_work")) is not int:
            raise RecoveryRequired("NATIVE_QUIESCENCE_SCHEMA")
        count = observed["active_native_work"]
        if count < 0:
            raise RecoveryRequired("NATIVE_QUIESCENCE_SCHEMA")
        return (count == 0, count == 0,
                observed.get("python_finalization") == "COMPLETE")

    def stage_tail(self, *args):
        stage = getattr(self.module, "stage_session_tail", None)
        if not isinstance(stage, BuiltinFunctionType):
            raise RecoveryRequired("NATIVE_TAIL_UNAVAILABLE")
        stage(*args)


@dataclass
class _Held:
    handle: int
    path: Path | None
    identity: FileIdentity | None
    kind: int
    token: int | None
    closed: bool = False
    self_token: int | None = None
    shared_self: bool = False


@dataclass
class ArtifactView:
    path: Path
    identity: FileIdentity
    digest: str
    length: int
    handle: int
    _lease: object = field(repr=False)

    def read_bytes(self, limit: int | None = None) -> bytes:
        self._lease.require_verification_lock()
        if limit is not None and (type(limit) is not int or self.length > limit):
            raise OwnershipError("VERIFICATION_FILE_BOUND")
        with self._lease._io_lock:
            data = self._lease._api.read(self.handle, 0, self.length)
        if hashlib.sha256(data).hexdigest() != self.digest:
            self._lease.retain_recovery("PROTECTED_BYTES_CHANGED")
            raise RecoveryRequired("PROTECTED_BYTES_CHANGED")
        return data


@dataclass(frozen=True)
class Completion:
    owned_exit: bool
    descendants_exit: bool
    io_drained: bool
    workers_quiesced: bool
    finalizers_quiesced: bool

    @property
    def complete(self) -> bool:
        return all((self.owned_exit, self.descendants_exit, self.io_drained,
                    self.workers_quiesced, self.finalizers_quiesced))


@dataclass
class OwnedChild:
    role: str
    pid: int
    creation_id: str
    process_handle: int
    image_digest: str
    image_identity: FileIdentity
    image: Path
    thread_handle: int
    b_query_handle: int
    _lease: object = field(repr=False)
    registered: bool = False
    resumed: bool = False

    def assert_peer(self, pid: int) -> None:
        """Compare kernel pipe PID with the original still-live process handle."""
        lease = self._lease
        lease._live()
        if (type(pid) is not int or pid != self.pid or self not in lease._children
                or not self.registered or not self.resumed or lease._revoked):
            raise OwnershipError("CHILD_PEER_MISMATCH")
        actual_pid, creation = lease._process_identity(self.process_handle, alive=True)
        if actual_pid != self.pid or creation != self.creation_id:
            raise OwnershipError("CHILD_CREATION_MISMATCH")
        lease._assert_child_image(self)
        if lease._process_identity(self.process_handle, alive=True) != (self.pid, self.creation_id):
            raise OwnershipError("CHILD_PEER_CHANGED")


class WindowsOwner:
    def __init__(self, evidence):
        self.evidence = evidence
        self.lease = None
        self._attempted = False

    def open_existing_root(self, verified) -> OwnerLease:
        if self._attempted:
            raise RecoveryRequired("OWNER_REUSE_FORBIDDEN")
        self._attempted = True
        lease = OwnerLease(self.evidence, verified)
        self.lease = lease  # Retain before any resource acquisition can fail.
        try:
            lease._open()
            return lease
        except BaseException:
            lease.retain_recovery("ROOT_ACQUISITION_FAILED")
            raise

    def acquire_protection(self, lease=None):
        return (lease or self.lease).acquire_protection()

    def commit_epoch(self):
        return self.lease.commit_epoch()

    def establish_current_commit(self, verified):
        return self.lease.establish_current_commit(verified)

    def persist_launch_intent(self, launch_id):
        return self.lease.persist_launch_intent(launch_id)

    def create_suspended(self, plan, pipe_name):
        return self.lease.create_suspended(plan, pipe_name)

    def register_child(self, child):
        return self.lease.register_child(child)

    def resume(self, child):
        return self.lease.resume(child)

    def revoke(self):
        return self.lease.revoke()

    def observe_completion(self, deadline):
        return self.lease.observe_completion(deadline)

    def quiesce(self):
        return self.lease.quiesce()

    def mark_closed(self):
        return self.lease.mark_closed()

    def release_child_only(self):
        return self.lease.release_child_only()

    def release_root_last(self):
        return self.lease.release_root_last()

    def retain_recovery(self, reason):
        return self.lease.retain_recovery(reason)

    def prepare_native_tail(self, *, outcome_exit_code):
        return self.lease.prepare_native_tail(outcome_exit_code=outcome_exit_code)


class OwnerLease:
    """One invocation, one existing root, one epoch, and at most A+M once.

    Registration schema: {v:1, root_id:UUID, identities:{root,control,trust,
    installation}}, values FileIdentity.as_dict(). It records provision mapping;
    the protected installer/native policy remains the authority for this data.
    Every failure after native acquisition retains handles. There is deliberately
    no __del__, context-manager close, retry, repair, PID-open, or terminate path.
    """
    def __init__(self, evidence, installed):
        self.evidence = self.native_evidence = evidence
        self.installed = self.verified = installed
        self._api = None
        self._keeper = None
        self._held: list[_Held] = []
        self._paths: dict[str, _Held] = {}
        self._identities: dict[FileIdentity, str] = {}
        self.artifact_views: dict[str, ArtifactView] = {}
        self._artifacts: dict[str, object] = {}
        self._metadata = {}
        self._metadata_bytes = {}
        self._verification_reads = set()
        self._current_commit = None
        self._current_commit_generation = None
        self._locked_verification_material = None
        self._current_commit_attempted = self._current_commit_consumed = False
        self._children: list[OwnedChild] = []
        self._pending_processes = []
        self._journal = self._lock = self._root = None
        self._job = self._job_port = None
        self._journal_bytes = None
        self._record = None
        self._record_index = 0
        self._epoch = None
        self._recovery = None
        self._revoked = self._closed = self._child_released = self._released = False
        self._protection = False
        self._job_assigned = self._job_zero = False
        self._completion = None
        self._tail_staged = False
        self._io_lock = threading.RLock()
        self._actor_thread = threading.get_ident()
        self.root_set_digest = ""

    def _live(self):
        if threading.get_ident() != self._actor_thread:
            raise OwnershipError("OWNER_ACTOR_THREAD")
        if self._released:
            raise OwnershipError("ROOT_ALREADY_RELEASED")
        if self._tail_staged:
            raise OwnershipError("NATIVE_TAIL_ALREADY_STAGED")
        if self._recovery:
            raise RecoveryRequired("RECOVERY_REQUIRED")

    def retain_recovery(self, reason):
        # No journal retry, handle close, relaunch, or forged recovery completion.
        if self._recovery is None:
            self._recovery = reason if isinstance(reason, str) and re.fullmatch(r"[A-Z0-9_]{1,64}", reason) else "OWNERSHIP_UNKNOWN"
            _RECOVERY_LEASES.append(self)
        self._revoked = True
        # Each acquisition was already duplicated into the native keeper. This
        # list only keeps diagnostics/objects; it is not the protection boundary.

    def _retain(self, handle, kind, path=None):
        held = _Held(handle, path, self._api.identity(handle) if path is not None else None, kind, None)
        self._held.append(held)  # Original numeric handle is never GC-closed.
        try:
            held.token = self._keeper.retain(handle, kind)
            if len(self._held) > 8192:
                raise RecoveryRequired("OWNER_HANDLE_LIMIT")
        except BaseException:
            self.retain_recovery("KEEPER_ACQUISITION_UNKNOWN")
            raise
        return held

    def _path_key(self, path):
        return ntpath.normcase(_absolute(path))

    def _open_path(self, path, *, directory, kind, writable=False, exclusive=False):
        key = self._path_key(path)
        old = self._paths.get(key)
        if old is not None:
            if exclusive or writable or old.closed:
                raise OwnershipError("HANDLE_MODE_CONFLICT")
            if kind == _SELF and old.kind != _SELF and not old.shared_self:
                old.self_token = self._keeper.retain(old.handle, _SELF)
                old.shared_self = True
            return old
        if self._api.k.GetDriveTypeW(PureWindowsPath(key).anchor) != 3:
            raise OwnershipError("FIXED_LOCAL_VOLUME_REQUIRED")
        handle = self._api.open(path, directory=directory, writable=writable, exclusive=exclusive)
        held = self._retain(handle, kind, Path(path))
        previous = self._identities.get(held.identity)
        if previous is not None and previous != key:
            raise OwnershipError("ROOT_OR_ARTIFACT_ALIAS")
        self._identities[held.identity] = key
        self._paths[key] = held
        return held

    def _walk(self, path, *, directory, kind, writable=False, exclusive=False):
        chain = _chain(path)
        for ancestor in chain[:-1]:
            self._open_path(ancestor, directory=True, kind=kind)
        return self._open_path(chain[-1], directory=directory, kind=kind,
                               writable=writable, exclusive=exclusive)

    def _read_metadata(self, area, relative, limit):
        if area not in ("root", "installation") or type(limit) is not int or not 0 < limit <= 1024 * 1024:
            raise OwnershipError("VERIFICATION_FILE_BOUND")
        parts = _parts(relative)
        # Reader cannot expose another root, lock/journal, arbitrary file or ADS.
        if area == "root":
            if not ((parts[0] == "trust" and len(parts) >= 2)
                    or parts in (("control", "active-current.json"),
                                 ("control", "installed-current.json"), REGISTRATION_RELATIVE)):
                raise OwnershipError("VERIFICATION_FILE_AREA")
            base = self.root_path
        else:
            if len(parts) != 2 or parts[0] != "catalogs" or re.fullmatch(r"[0-9a-f]{64}\.json", parts[1]) is None:
                raise OwnershipError("VERIFICATION_FILE_AREA")
            base = self.installation_dir
        key = (area, "/".join(parts))
        held = self._metadata.get(key)
        if held is None:
            held = self._walk(base.joinpath(*parts), directory=False, kind=_SESSION)
            self._metadata[key] = held
        info = self._api.standard(held.handle)
        if info.directory or not 0 < info.size <= limit:
            raise OwnershipError("VERIFICATION_FILE_BOUND")
        with self._io_lock:
            data = self._api.read(held.handle, 0, info.size)
        if key in self._metadata_bytes and self._metadata_bytes[key] != data:
            self.retain_recovery("LOCKED_VERIFICATION_BYTES_CHANGED")
            raise RecoveryRequired("LOCKED_VERIFICATION_BYTES_CHANGED")
        self._metadata_bytes[key] = data
        return data

    def _open(self):
        from .installed_verifier import VerifiedInstallation, _frozen, _native_facts
        if type(self.installed) is not VerifiedInstallation:
            raise OwnershipError("VERIFIED_INSTALLATION_REQUIRED")
        facts, raw_policy = _native_facts(self.native_evidence)
        # Compare the same canonical structure as VerifiedInstallation: native
        # JSON arrays (including certificate pins) become immutable tuples.
        policy = _frozen(raw_policy)
        if (facts.root_path != self.installed.root_path or facts.installation_dir != self.installed.installation_dir
                or facts.root_id != self.installed.root_id or policy != self.installed.policy):
            raise OwnershipError("NATIVE_INSTALLED_MAPPING")
        location = policy.get("root_location_policy")
        if not isinstance(location, Mapping):
            raise OwnershipError("ROOT_LOCATION_UNCONFIGURED")
        expected_root = known_folder_root(location)
        if self._path_key(expected_root) != self._path_key(facts.root_path):
            raise OwnershipError("KNOWN_FOLDER_ROOT_MISMATCH")
        self.root_path, self.installation_dir = expected_root, Path(facts.installation_dir)
        self.root_id = _uuid(facts.root_id).__str__()
        self._native_seed_target = getattr(facts, "seed_target", None)
        root, installation = PureWindowsPath(self.root_path), PureWindowsPath(self.installation_dir)
        if root == installation or root in installation.parents or installation in root.parents:
            raise OwnershipError("INSTALLATION_ROOT_OVERLAP")
        self._api = _Win32()
        self._keeper = _NativeKeeper(self._api, self.native_evidence)
        self._root = self._walk(self.root_path, directory=True, kind=_SESSION)
        # Share mode zero on the precreated lock is the OS ownership primitive.
        self._lock = self._walk(self.root_path.joinpath(*LOCK_RELATIVE), directory=False,
                                kind=_SESSION, exclusive=True)
        if self._api.standard(self._lock.handle).size != 0:
            raise OwnershipError("LOCK_FILE_LAYOUT")
        control = self._walk(self.root_path / "control", directory=True, kind=_SESSION)
        trust = self._walk(self.root_path / "trust", directory=True, kind=_SESSION)
        installed = self._walk(self.installation_dir, directory=True, kind=_SESSION)
        registration = self._read_metadata("root", "/".join(REGISTRATION_RELATIVE), 16384)
        def pairs(items):
            out = {}
            for key, value in items:
                if key in out:
                    raise OwnershipError("ROOT_REGISTRATION_DUPLICATE")
                out[key] = value
            return out
        try:
            if registration.startswith(b"\xef\xbb\xbf"):
                raise ValueError()
            record = json.loads(registration.decode("utf-8", "strict"), object_pairs_hook=pairs,
                                parse_constant=lambda _: (_ for _ in ()).throw(ValueError()))
        except (ValueError, UnicodeError, RecursionError):
            raise OwnershipError("ROOT_REGISTRATION_ENCODING") from None
        if (type(record) is not dict or set(record) != {"v", "root_id", "identities"}
                or type(record["v"]) is not int or record["v"] != 1 or record["root_id"] != self.root_id
                or type(record["identities"]) is not dict
                or set(record["identities"]) != {"root", "control", "trust", "installation"}):
            raise OwnershipError("ROOT_REGISTRATION_SCHEMA")
        observed = {"root": self._root.identity, "control": control.identity,
                    "trust": trust.identity, "installation": installed.identity}
        for name, identity in observed.items():
            recorded = record["identities"][name]
            if (type(recorded) is not dict or set(recorded) != {"volume_serial", "file_id"}
                    or type(recorded["volume_serial"]) is not int
                    or type(recorded["file_id"]) is not str or recorded != identity.as_dict()):
                raise OwnershipError("ROOT_IDENTITY_MISMATCH")
        self._mapping = observed
        self._journal = self._walk(self.root_path.joinpath(*JOURNAL_RELATIVE), directory=False,
                                   kind=_SESSION, writable=True, exclusive=True)
        if self._api.standard(self._journal.handle).size != EPOCH_RECORD_SIZE * EPOCH_RECORD_COUNT:
            raise RecoveryRequired("JOURNAL_SIZE")
        self._load_journal()
        if self._record.state != "CLOSED":
            raise RecoveryRequired("PRIOR_EPOCH_NOT_CLOSED")
        self.acquire_protection()
        self.require_verification_lock()

    def require_verification_lock(self):
        self._live()
        if not self._lock or self._lock.closed or not self._root or self._root.closed:
            raise OwnershipError("ROOT_LOCK_REQUIRED")
        # The original non-inheritable exclusive handles (and native duplicates)
        # remain open. Re-reading kernel identities detects stale/replaced handles.
        for held in (self._root, self._lock, self._journal):
            if held and (held.closed or self._api.identity(held.handle) != held.identity
                         or self._api.standard(held.handle).delete_pending):
                self.retain_recovery("ROOT_HANDLE_IDENTITY_CHANGED")
                raise RecoveryRequired("ROOT_HANDLE_IDENTITY_CHANGED")

    def read_verification_file(self, area, relative, limit):
        self.require_verification_lock()
        data = self._read_metadata(area, relative, limit)
        self._verification_reads.add((area, relative))
        return data

    def artifact_handle(self, artifact) -> int:
        self.require_verification_lock()
        parts = _parts(artifact.relative_path)
        key = "/".join(parts)
        if key not in self._artifacts or self._artifacts[key] != artifact:
            raise OwnershipError("ARTIFACT_NOT_IN_VERIFIED_CLOSURE")
        view = self.artifact_views[key]
        if self._api.identity(view.handle) != view.identity:
            self.retain_recovery("ARTIFACT_IDENTITY_CHANGED")
            raise RecoveryRequired("ARTIFACT_IDENTITY_CHANGED")
        return view.handle

    def acquire_protection(self):
        self.require_verification_lock()
        if self._protection:
            return
        for artifact in self.installed.artifacts:
            parts = _parts(artifact.relative_path)
            key = "/".join(parts)
            if key in self.artifact_views or artifact.lifetime not in ("self", "child", "shared"):
                raise OwnershipError("ARTIFACT_CLOSURE_SCHEMA")
            _digest(artifact.digest)
            _u63(artifact.length, zero=True)
            kind = _SELF if artifact.lifetime == "self" else _CHILD_LEASE
            held = self._walk(self.installation_dir.joinpath(*parts), directory=False, kind=kind)
            if artifact.lifetime == "shared":
                # Two native references; releasing a child reference cannot close
                # the self reference, including each common ancestor handle.
                for path in _chain(held.path):
                    shared = self._paths[self._path_key(path)]
                    if shared.kind != _SELF and not shared.shared_self:
                        shared.self_token = self._keeper.retain(shared.handle, _SELF)
                        shared.shared_self = True
            info = self._api.standard(held.handle)
            if info.size != artifact.length:
                raise OwnershipError("ARTIFACT_LENGTH_MISMATCH")
            digest = hashlib.sha256()
            with self._io_lock:
                offset = 0
                while offset < artifact.length:
                    chunk = self._api.read(held.handle, offset, min(1024 * 1024, artifact.length - offset))
                    digest.update(chunk)
                    offset += len(chunk)
            if digest.hexdigest() != artifact.digest:
                raise OwnershipError("ARTIFACT_DIGEST_MISMATCH")
            self._artifacts[key] = artifact
            self.artifact_views[key] = ArtifactView(held.path, held.identity, artifact.digest,
                                                   artifact.length, held.handle, self)
        self._protection = True
        self.artifact_views = MappingProxyType(self.artifact_views)
        self._refresh_root_digest()

    def _refresh_root_digest(self):
        entries = [{"area": name, **identity.as_dict()} for name, identity in sorted(self._mapping.items())]
        entries += [{"area": "artifact", "relative": key, "digest": view.digest,
                     **view.identity.as_dict()} for key, view in sorted(self.artifact_views.items())]
        self.root_set_digest = hashlib.sha256(json.dumps(entries, ensure_ascii=True, sort_keys=True,
                                                       separators=(",", ":")).encode("ascii")).hexdigest()

    def establish_current_commit(self, verified) -> None:
        """Check current persistence after locked V, without changing any bytes.

        Native verifies actual rights/OS/qualified recipe and retained same-file
        and parent identities, then performs the concrete supported barrier and
        readback. It may establish persistence NOW; this does not rewrite a past
        UNKNOWN receipt. Consistency, readonly preflight and file flush alone
        cannot stand in for that native namespace result.
        """
        from .installed_verifier import VerifiedInstallation, consume_locked_verification
        self.require_verification_lock()
        if (type(verified) is not VerifiedInstallation or verified != self.installed
                or self._current_commit_attempted or self._epoch is not None
                or self._revoked or not self._protection or self._record.state != "CLOSED"):
            raise OwnershipError("CURRENT_COMMIT_ORDER")
        required = {("root", "control/active-current.json"),
                    ("root", "control/installed-current.json"),
                    ("root", "trust/high-water.json"),
                    ("root", "trust/provision-seed.json")}
        if not required <= self._verification_reads:
            raise OwnershipError("LOCKED_REVALIDATION_REQUIRED")
        # A generation is an actual native root-lock lease token, not a Python
        # trusted flag, time stamp, extra persistent floor, or admission epoch.
        generation = self._lock.token
        if type(generation) is not int or not 0 < generation < 1 << 64:
            raise OwnershipError("NATIVE_ROOT_LEASE_GENERATION_REQUIRED")
        self._current_commit_attempted = True  # No second barrier/receipt attempt.
        try:
            # V registered this exact result only after native selector/UTC,
            # crypto and freshness checks. Its one-use consumer rejects equal
            # caller-constructed dataclasses and fixture body results.
            material = consume_locked_verification(verified, self)
            if (not isinstance(material, Mapping) or set(material) != {
                    "root_id", "release_digest", "component_digest", "active_slot_digest",
                    "component_target", "seed_target", "seed_sha256", "seed_bytes", "producer_host", "files"}
                    or material["root_id"] != self.root_id
                    or material["release_digest"] != verified.release_digest
                    or material["component_digest"] != verified.component_digest
                    or material["active_slot_digest"] != verified.active_slot_digest
                    or material["component_target"] != verified.current_record["component_target"]
                    or self._native_seed_target is None or material["seed_target"] != self._native_seed_target):
                raise OwnershipError("LOCKED_VERIFICATION_MATERIAL")
            producer = next(a for a in verified.artifacts if a.role == "B_HOST")
            if material["producer_host"] != {"relative_path": producer.relative_path,
                                             "digest": producer.digest, "length": producer.length}:
                raise OwnershipError("LOCKED_PRODUCER_BINDING")
            files = material["files"]
            if not isinstance(files, tuple) or not 1 <= len(files) <= 144:
                raise OwnershipError("LOCKED_VERIFICATION_FILE_SET")
            verified_files = {}
            for item in files:
                if (not isinstance(item, Mapping) or set(item) != {"name", "digest", "length", "bytes"}
                        or type(item["name"]) is not str or item["name"] in verified_files
                        or type(item["bytes"]) is not bytes or not 0 < len(item["bytes"]) <= 1024 * 1024
                        or type(item["length"]) is not int or item["length"] != len(item["bytes"])
                        or _digest(item["digest"]) != hashlib.sha256(item["bytes"]).hexdigest()):
                    raise OwnershipError("LOCKED_VERIFICATION_FILE_SET")
                verified_files[item["name"]] = item
            expected_names = {area + "/" + relative for area, relative in self._verification_reads}
            if set(verified_files) != expected_names:
                raise OwnershipError("LOCKED_VERIFICATION_FILE_SET")
            seed_bytes = verified_files["root/trust/provision-seed.json"]["bytes"]
            if (material["seed_bytes"] != seed_bytes
                    or material["seed_sha256"] != hashlib.sha256(seed_bytes).hexdigest()):
                raise OwnershipError("LOCKED_SEED_BYTES_BINDING")
            self._locked_verification_material = material
            rows = []
            for (area, relative), held in sorted(self._metadata.items()):
                data = self._metadata_bytes.get((area, relative))
                if data is None or held.closed or self._api.identity(held.handle) != held.identity:
                    raise RecoveryRequired("CURRENT_COMMIT_FILE_SET")
                info = self._api.standard(held.handle)
                if info.directory or info.size != len(data):
                    raise RecoveryRequired("CURRENT_COMMIT_FILE_SET")
                name = area + "/" + relative
                if name in verified_files and verified_files[name]["bytes"] != data:
                    raise RecoveryRequired("CURRENT_COMMIT_V_BYTES_CHANGED")
                if name not in verified_files and name != "root/control/root-registration.json":
                    raise RecoveryRequired("CURRENT_COMMIT_UNVERIFIED_FILE")
                with self._io_lock:
                    if self._api.read(held.handle, 0, len(data)) != data:
                        raise RecoveryRequired("CURRENT_COMMIT_BYTES_CHANGED")
                rows.append({"name": name, "handle": held.handle,
                             "digest": hashlib.sha256(data).hexdigest(), "length": len(data)})
            row_names = {row["name"] for row in rows}
            expected_catalog = "installation/catalogs/" + verified.component_digest + ".json"
            if ("root/control/root-registration.json" not in row_names or expected_catalog not in row_names
                    or not any(name.startswith("root/trust/metadata/") for name in row_names)):
                raise RecoveryRequired("CURRENT_COMMIT_FILE_SET")
            with self._io_lock:
                if (self._api.standard(self._journal.handle).size != len(self._journal_bytes)
                        or self._api.read(self._journal.handle, 0, len(self._journal_bytes)) != self._journal_bytes):
                    raise RecoveryRequired("CURRENT_COMMIT_EPOCH_CHANGED")
            rows.append({"name": "root/control/epoch.journal", "handle": self._journal.handle,
                         "digest": hashlib.sha256(self._journal_bytes).hexdigest(),
                         "length": len(self._journal_bytes)})
            directories = []
            for held in self._paths.values():
                if not held.closed and self._api.standard(held.handle).directory:
                    if self._api.identity(held.handle) != held.identity:
                        raise RecoveryRequired("CURRENT_COMMIT_PARENT_CHANGED")
                    directories.append(held.handle)
            # Native checks granted rights on these existing handles. A failed
            # FlushFileBuffers/access check cannot cause a write-capable reopen,
            # ACL/privilege change, alternate path, or volume-wide flush here.
            receipt = _native_method("verify_current_commit")(
                self.native_evidence, self.root_id, self._lock.handle, rows,
                list(dict.fromkeys(directories)), generation, verified.component_digest)
            self._current_commit = _opaque_native_result(receipt)
            self._current_commit_generation = generation
        except BaseException:
            self.retain_recovery("CURRENT_COMMIT_UNCONFIRMED")
            raise

    def _load_journal(self):
        with self._io_lock:
            raw = self._api.read(self._journal.handle, 0, EPOCH_RECORD_SIZE * EPOCH_RECORD_COUNT)
        records = [_decode_record(raw[i * EPOCH_RECORD_SIZE:(i + 1) * EPOCH_RECORD_SIZE]) for i in range(2)]
        if any(r.root_id != self.root_id for r in records):
            raise RecoveryRequired("JOURNAL_ROOT_MISMATCH")
        if records[0].sequence == records[1].sequence:
            if records[0] != records[1] or records[0].sequence != 0:
                raise RecoveryRequired("JOURNAL_SEQUENCE_AMBIGUOUS")
            newest = 1
        else:
            newest = int(records[1].sequence > records[0].sequence)
            old, new = records[1 - newest], records[newest]
            if new.sequence != old.sequence + 1 or not self._transition(old, new):
                raise RecoveryRequired("JOURNAL_TRANSITION_INVALID")
        self._journal_bytes, self._record_index, self._record = raw, newest, records[newest]

    @staticmethod
    def _transition(old, new):
        if old.root_id != new.root_id:
            return False
        if new.epoch == old.epoch + 1:
            return (old.state == "CLOSED" and new.state == "EPOCH_COMMITTED"
                    and new.launch_id is None and not new.children)
        if old.epoch != new.epoch or old.epoch == 0:
            return False
        allowed = {"EPOCH_COMMITTED": {"LAUNCH_INTENT", "REVOKED"},
                   "LAUNCH_INTENT": {"CHILD_REGISTERED", "REVOKED"},
                   "CHILD_REGISTERED": {"CHILD_REGISTERED", "REVOKED"},
                   "REVOKED": {"CLOSED"}, "CLOSED": set()}
        if new.state not in allowed[old.state]:
            return False
        if old.state == "EPOCH_COMMITTED" and new.state == "LAUNCH_INTENT":
            return new.launch_id is not None and not new.children
        if old.launch_id != new.launch_id:
            return False
        if new.state == "CHILD_REGISTERED":
            return len(new.children) == len(old.children) + 1 and set(old.children) < set(new.children)
        return old.children == new.children

    def _journal_step(self, *, state, epoch=None, launch_id=_KEEP, children=None):
        self.require_verification_lock()
        old = self._record
        new = _Record(_u63(old.sequence + 1), old.epoch if epoch is None else epoch,
                      self.root_id, state, old.launch_id if launch_id is _KEEP else launch_id,
                      old.children if children is None else tuple(children))
        if not self._transition(old, new):
            raise OwnershipError("JOURNAL_TRANSITION_INVALID")
        encoded = encode_epoch_record(root_id=new.root_id, sequence=new.sequence,
                                      epoch=new.epoch, state=new.state, launch_id=new.launch_id,
                                      children=new.children)
        target = 1 - self._record_index
        expected = bytearray(self._journal_bytes)
        expected[target * EPOCH_RECORD_SIZE:(target + 1) * EPOCH_RECORD_SIZE] = encoded
        try:
            with self._io_lock:
                if (self._api.standard(self._journal.handle).size != EPOCH_RECORD_SIZE * EPOCH_RECORD_COUNT
                        or self._api.read(self._journal.handle, 0, len(expected)) != self._journal_bytes):
                    raise RecoveryRequired("JOURNAL_CHANGED")
                self._api.require(self._api.k.SetFilePointerEx(self._journal.handle,
                                  target * EPOCH_RECORD_SIZE, None, 0), "JOURNAL_SEEK_FAILED")
                written = W.DWORD()
                buffer = C.create_string_buffer(encoded, EPOCH_RECORD_SIZE)
                # Exactly one write attempt. A short/failed write is never retried.
                self._api.require(self._api.k.WriteFile(self._journal.handle, buffer, len(encoded),
                                  C.byref(written), None), "JOURNAL_WRITE_UNKNOWN")
                if written.value != len(encoded):
                    raise RecoveryRequired("JOURNAL_SHORT_WRITE")
                self._api.require(self._api.k.FlushFileBuffers(self._journal.handle), "JOURNAL_FLUSH_UNKNOWN")
                if self._api.read(self._journal.handle, 0, len(expected)) != bytes(expected):
                    raise RecoveryRequired("JOURNAL_READBACK_UNKNOWN")
            self._journal_bytes, self._record_index, self._record = bytes(expected), target, new
        except BaseException:
            self.retain_recovery("JOURNAL_COMMIT_UNKNOWN")
            raise RecoveryRequired("JOURNAL_COMMIT_UNKNOWN") from None

    def commit_epoch(self) -> int:
        self.require_verification_lock()
        if self._epoch is not None or self._revoked or not self._protection:
            raise OwnershipError("EPOCH_NOT_ADMISSIBLE")
        required_reads = {("root", "control/active-current.json"),
                          ("root", "control/installed-current.json"),
                          ("root", "trust/high-water.json")}
        if not required_reads <= self._verification_reads:
            raise OwnershipError("LOCKED_REVALIDATION_REQUIRED")
        if self._record.state != "CLOSED":
            raise RecoveryRequired("PRIOR_EPOCH_NOT_CLOSED")
        epoch = _u63(self._record.epoch + 1)
        if self._current_commit is None or self._current_commit_consumed:
            raise OwnershipError("CURRENT_COMMIT_EVIDENCE_REQUIRED")
        receipt = self._current_commit
        self._current_commit, self._current_commit_consumed = None, True
        try:
            # Actual built-in capsule consumption is one shot and precedes the
            # first journal write. Failure holds the existing root and bytes.
            _native_method("consume_current_commit")(receipt, self._lock.handle,
                                                       self.root_id, self._current_commit_generation)
        except BaseException:
            self.retain_recovery("CURRENT_COMMIT_CONSUMPTION_UNKNOWN")
            raise
        self._journal_step(state="EPOCH_COMMITTED", epoch=epoch, launch_id=None, children=())
        self._epoch = epoch
        return epoch

    def persist_launch_intent(self, launch_id: str):
        self._live()
        _uuid(launch_id)
        if self._revoked or self._epoch is None or self._record.state != "EPOCH_COMMITTED":
            raise OwnershipError("LAUNCH_INTENT_ORDER")
        self._journal_step(state="LAUNCH_INTENT", launch_id=launch_id)

    def _ensure_job(self):
        if self._job:
            return
        job = self._api.k.CreateJobObjectW(None, None)
        self._api.require(job, "JOB_CREATE_FAILED")
        self._job = self._retain(int(job), _CHILD_LEASE)
        limits = _EXTENDED_LIMITS()
        limits.basic.flags = 0x2000  # KILL_ON_JOB_CLOSE; no breakaway/silent breakaway.
        self._api.require(self._api.k.SetInformationJobObject(job, 9, C.byref(limits), C.sizeof(limits)), "JOB_LIMIT_FAILED")
        observed = _EXTENDED_LIMITS()
        self._api.require(self._api.k.QueryInformationJobObject(job, 9, C.byref(observed), C.sizeof(observed), None), "JOB_LIMIT_UNKNOWN")
        if observed.basic.flags != limits.basic.flags:
            raise OwnershipError("JOB_LIMIT_MISMATCH")
        port = self._api.k.CreateIoCompletionPort(_INVALID, None, 0, 1)
        self._api.require(port, "JOB_COMPLETION_PORT_FAILED")
        self._job_port = self._retain(int(port), _CHILD_LEASE)
        association = _JOB_PORT(C.c_void_p(1), port)
        self._api.require(self._api.k.SetInformationJobObject(job, 7, C.byref(association),
                          C.sizeof(association)), "JOB_COMPLETION_ASSOCIATION_FAILED")

    def _process_identity(self, handle, *, alive):
        pid = int(self._api.k.GetProcessId(handle))
        created, ended, kernel, user = W.FILETIME(), W.FILETIME(), W.FILETIME(), W.FILETIME()
        self._api.require(pid and self._api.k.GetProcessTimes(handle, C.byref(created), C.byref(ended),
                          C.byref(kernel), C.byref(user)), "CHILD_IDENTITY_UNKNOWN")
        wait = self._api.k.WaitForSingleObject(handle, 0)
        if wait not in (0, 258) or (alive and wait != 258):
            raise OwnershipError("CHILD_NOT_LIVE")
        creation = (int(created.dwHighDateTime) << 32) | int(created.dwLowDateTime)
        return pid, f"win32-filetime:{creation:016x}"

    def _assert_child_image(self, child):
        buffer, size = C.create_unicode_buffer(32768), W.DWORD(32768)
        self._api.require(self._api.k.QueryFullProcessImageNameW(child.process_handle, 0, buffer,
                          C.byref(size)), "CHILD_IMAGE_UNKNOWN")
        if not 0 < size.value < len(buffer) or self._path_key(buffer.value) != self._path_key(child.image):
            raise OwnershipError("CHILD_IMAGE_MISMATCH")
        held = self._paths[self._path_key(child.image)]
        if self._api.identity(held.handle) != child.image_identity:
            raise OwnershipError("CHILD_IMAGE_IDENTITY_CHANGED")
        member = W.BOOL()
        self._api.require(self._api.k.IsProcessInJob(child.process_handle, self._job.handle,
                          C.byref(member)), "CHILD_JOB_UNKNOWN")
        if not member.value:
            raise OwnershipError("CHILD_JOB_MISMATCH")

    def _validate_plan(self, plan, pipe_name):
        if (plan.role not in ("A", "M") or any(c.role == plan.role for c in self._children)
                or self._pending_processes or len(self._children) >= 2
                or tuple(plan.artifacts) != tuple(self.installed.artifacts)):
            raise OwnershipError("LAUNCH_PLAN_CLOSURE")
        if (not isinstance(pipe_name, str)
                or re.fullmatch(r"\\\\\.\\pipe\\qa-desktop-[0-9a-f]{32}-[AM]", pipe_name) is None
                or not pipe_name.endswith("-" + plan.role)):
            raise OwnershipError("PIPE_LOCATOR_BINDING")
        role = "B_HOST" if plan.role == "A" else "M_RUNTIME"
        artifacts = [a for a in self.installed.artifacts if a.role == role]
        if len(artifacts) != 1:
            raise OwnershipError("LAUNCH_IMAGE_ROLE")
        artifact = artifacts[0]
        expected = self.installation_dir.joinpath(*_parts(artifact.relative_path))
        if self._path_key(plan.image) != self._path_key(expected) or plan.image_digest != artifact.digest:
            raise OwnershipError("LAUNCH_IMAGE_BINDING")
        # Exact fixed entry arguments, no NODE_OPTIONS, execArgv, script/debug
        # switches, loader overrides, shell command, or inherited environment.
        arguments = ("--role=A",) if plan.role == "A" else (str(self.installation_dir / "dist/main/index.cjs"),)
        if tuple(plan.arguments) != arguments:
            raise OwnershipError("LAUNCH_ARGUMENTS_CLOSED")
        return self.artifact_views[artifact.relative_path]

    def create_suspended(self, plan, pipe_name) -> OwnedChild:
        self.require_verification_lock()
        if (self._revoked or self._epoch is None or self._record.state not in ("LAUNCH_INTENT", "CHILD_REGISTERED")
                or any(child.resumed for child in self._children)):
            raise OwnershipError("SUSPENDED_CREATE_ORDER")
        view = self._validate_plan(plan, pipe_name)
        self._ensure_job()
        parent = self._api.k.GetCurrentProcess()
        inherited = W.HANDLE()
        self._api.require(self._api.k.DuplicateHandle(parent, parent, parent, C.byref(inherited),
                          0x100000 | 0x1000, True, 0), "B_QUERY_HANDLE_FAILED")
        # This is the only inheritable handle in the explicit startup allowlist.
        b_handle = self._retain(int(inherited.value), _CHILD_LEASE)
        attribute_size = C.c_size_t()
        if self._api.k.InitializeProcThreadAttributeList(None, 1, 0, C.byref(attribute_size)) or C.get_last_error() != 122:
            raise OwnershipError("HANDLE_LIST_SIZE")
        if not 0 < attribute_size.value <= 65536:
            raise OwnershipError("HANDLE_LIST_BOUND")
        attributes = C.create_string_buffer(attribute_size.value)
        initialized = False
        created = False
        try:
            self._api.require(self._api.k.InitializeProcThreadAttributeList(attributes, 1, 0,
                              C.byref(attribute_size)), "HANDLE_LIST_INIT")
            initialized = True
            allowed = (W.HANDLE * 1)(inherited.value)
            self._api.require(self._api.k.UpdateProcThreadAttribute(attributes, 0, 0x00020002,
                              allowed, C.sizeof(allowed), None, None), "HANDLE_LIST_SET")
            startup = _STARTUPINFOEX()
            startup.startup.cb, startup.attributes = C.sizeof(startup), C.cast(attributes, C.c_void_p)
            info = _PROCESS_INFO()
            argv = (str(plan.image), *plan.arguments, "--b-pipe", pipe_name,
                    "--b-handle", str(b_handle.handle))
            command = C.create_unicode_buffer(" ".join(_quote_windows(arg) for arg in argv))
            if len(command) > 32767:
                raise OwnershipError("COMMAND_LINE_BOUND")
            windows = C.create_unicode_buffer(32768)
            n = self._api.k.GetWindowsDirectoryW(windows, len(windows))
            if not 0 < n < len(windows):
                raise OwnershipError("SYSTEM_DIRECTORY_UNKNOWN")
            system = _absolute(windows.value)
            environment = C.create_unicode_buffer(f"SystemRoot={system}\0WINDIR={system}\0\0")
            ok = self._api.k.CreateProcessW(str(plan.image), command, None, None, True,
                                          0x4 | 0x400 | 0x80000, environment,
                                          str(Path(plan.image).parent), C.byref(startup), C.byref(info))
            if not ok:
                raise OwnershipError("SUSPENDED_CREATE_FAILED")
            created = True
            # Commit originals immediately before any other API can fail. The
            # thread stays suspended on failure; no PID-based reopen/kill occurs.
            self._pending_processes.append((int(info.process), int(info.thread)))
            self._retain(int(info.process), _CHILD_LEASE)
            self._retain(int(info.thread), _CHILD_LEASE)
            self._api.require(self._api.k.AssignProcessToJobObject(self._job.handle, info.process), "JOB_ASSIGN_FAILED")
            self._job_assigned, self._job_zero = True, False
            pid, creation = self._process_identity(info.process, alive=True)
            if pid != info.pid:
                raise OwnershipError("CHILD_PROCESS_INFO_MISMATCH")
            child = OwnedChild(plan.role, pid, creation, int(info.process), plan.image_digest,
                               view.identity, Path(plan.image), int(info.thread), b_handle.handle, self)
            self._assert_child_image(child)
            self._children.append(child)
            self._pending_processes.clear()
            return child
        except BaseException:
            if created:
                self.retain_recovery("SUSPENDED_CHILD_OWNERSHIP_UNKNOWN")
            raise
        finally:
            if initialized:
                self._api.k.DeleteProcThreadAttributeList(attributes)

    def register_child(self, child: OwnedChild):
        self._live()
        if (self._revoked or child not in self._children or child._lease is not self
                or child.registered or child.resumed or self._record.state not in ("LAUNCH_INTENT", "CHILD_REGISTERED")):
            raise OwnershipError("CHILD_REGISTRATION_ORDER")
        pid, creation = self._process_identity(child.process_handle, alive=True)
        if pid != child.pid or creation != child.creation_id:
            raise OwnershipError("CHILD_REGISTRATION_IDENTITY")
        self._assert_child_image(child)
        registered = sorted((*self._record.children, (child.role, child.pid, child.creation_id, child.image_digest)))
        self._journal_step(state="CHILD_REGISTERED", children=registered)
        child.registered = True

    def resume(self, child: OwnedChild):
        self._live()
        if (self._revoked or child not in self._children or not child.registered or child.resumed
                or {c.role for c in self._children if c.registered} != {"A", "M"}
                or len(self._record.children) != 2 or self._record.state != "CHILD_REGISTERED"):
            raise OwnershipError("CHILD_RESUME_ORDER")
        self._process_identity(child.process_handle, alive=True)
        self._assert_child_image(child)
        count = int(self._api.k.ResumeThread(child.thread_handle))
        if count != 1:
            self.retain_recovery("CHILD_RESUME_UNKNOWN")
            raise RecoveryRequired("CHILD_RESUME_UNKNOWN")
        child.resumed = True

    def revoke(self):
        self._live()
        if self._revoked:
            return
        self._revoked = True  # Publication/admission inactive before any I/O.
        if self._epoch is not None and self._record.state not in ("REVOKED", "CLOSED"):
            self._journal_step(state="REVOKED")

    def quiesce(self) -> tuple[bool, bool, bool]:
        self._live()
        if not self._revoked:
            raise OwnershipError("QUIESCENCE_BEFORE_REVOKE")
        return self._keeper.quiesce()

    def _owned_exit(self) -> bool:
        if self._pending_processes:
            return False
        for child in self._children:
            pid, creation = self._process_identity(child.process_handle, alive=False)
            if pid != child.pid or creation != child.creation_id:
                raise RecoveryRequired("OWNED_EXIT_IDENTITY_UNKNOWN")
            if self._api.k.WaitForSingleObject(child.process_handle, 0) != 0:
                return False
        return True

    def _descendants_exit(self) -> bool:
        if self._pending_processes:
            return False
        if not self._job_assigned:
            return not self._children
        # Drain real job notifications. ACTIVE_PROCESS_ZERO plus the kernel job
        # accounting observation is required, not a bare cached process count.
        drained = False
        for _ in range(1024):
            message, key, overlapped = W.DWORD(), C.c_size_t(), C.c_void_p()
            ok = self._api.k.GetQueuedCompletionStatus(self._job_port.handle, C.byref(message),
                                                     C.byref(key), C.byref(overlapped), 0)
            if not ok:
                if C.get_last_error() == 258 and not overlapped.value:
                    drained = True
                    break
                raise RecoveryRequired("JOB_COMPLETION_UNKNOWN")
            if key.value != 1:
                raise RecoveryRequired("JOB_COMPLETION_KEY_MISMATCH")
            if message.value == 4:  # JOB_OBJECT_MSG_ACTIVE_PROCESS_ZERO
                self._job_zero = True
        if not drained:
            raise RecoveryRequired("JOB_COMPLETION_BOUND")
        accounting = _ACCOUNTING()
        self._api.require(self._api.k.QueryInformationJobObject(self._job.handle, 1,
                          C.byref(accounting), C.sizeof(accounting), None), "JOB_ACCOUNTING_UNKNOWN")
        return accounting.active == 0 and self._job_zero

    def observe_completion(self, deadline) -> Completion:
        if self._recovery:
            return Completion(False, False, False, False, False)
        self._live()
        if not self._revoked or type(deadline) not in (float, int) or not math.isfinite(deadline):
            raise OwnershipError("COMPLETION_ORDER_OR_DEADLINE")
        end = min(float(deadline), time.monotonic() + 10.0)
        observed = Completion(False, False, False, False, False)
        try:
            while True:
                owned, descendants = self._owned_exit(), self._descendants_exit()
                io, workers, finalizers = self.quiesce()
                observed = Completion(owned, descendants, io, workers, finalizers)
                if owned and descendants and io and workers:
                    # A live Python actor cannot certify its own finalizers.
                    # The coordinator stages the native tail when only that
                    # final condition remains; this is not a completed result.
                    self._completion = observed
                    return observed
                if time.monotonic() >= end:
                    self.retain_recovery("OWNED_COMPLETION_UNKNOWN")
                    self._completion = observed
                    return observed
                # Bounded observation, never a new launch or journal retry.
                time.sleep(min(0.01, max(0.0, end - time.monotonic())))
        except BaseException:
            self.retain_recovery("OWNED_COMPLETION_UNKNOWN")
            self._completion = observed
            return observed

    def prepare_native_tail(self, *, outcome_exit_code: int) -> None:
        """Transfer a bounded CLOSED intent; native validates/writes after Python.

        Neither desired outcome nor these bytes prove successful completion.
        Native must validate the retained journal/current pair and root/epoch/
        sequence/launch/children binding, reobserve owned exit/job/work after
        Py_FinalizeEx, write/flush/read back, release deduplicated child/session
        references, release the root lock LAST, and retain self handles until OS
        exit. Any uncertainty holds B alive. The bootstrap's internal72 is only
        the handoff marker, never CLOSED_STARTUP_REGISTERED_AND_EXITED evidence.
        """
        self.require_verification_lock()
        if (type(outcome_exit_code) is not int or outcome_exit_code not in (0, 75)
                or not self._revoked or self._closed or self._epoch is None
                or self._record.state != "REVOKED" or not self._completion
                or not all((self._completion.owned_exit, self._completion.descendants_exit,
                            self._completion.io_drained, self._completion.workers_quiesced))
                or self._pending_processes or not self._job):
            raise RecoveryRequired("NATIVE_TAIL_ORDER")
        try:
            if not self._owned_exit() or not self._descendants_exit():
                raise RecoveryRequired("NATIVE_TAIL_OWNERSHIP_CHANGED")
            io, workers, _ = self.quiesce()
            if not io or not workers:
                raise RecoveryRequired("NATIVE_TAIL_WORK_CHANGED")
            with self._io_lock:
                if (self._api.standard(self._journal.handle).size != 8192
                        or self._api.read(self._journal.handle, 0, 8192) != self._journal_bytes):
                    raise RecoveryRequired("NATIVE_TAIL_JOURNAL_CHANGED")
            old = self._record
            record = _Record(_u63(old.sequence + 1), old.epoch, old.root_id,
                             "CLOSED", old.launch_id, old.children)
            if not self._transition(old, record):
                raise RecoveryRequired("NATIVE_TAIL_TRANSITION")
            encoded = encode_epoch_record(root_id=record.root_id, sequence=record.sequence,
                                          epoch=record.epoch, state="CLOSED", launch_id=record.launch_id,
                                          children=record.children)
            offset = (1 - self._record_index) * EPOCH_RECORD_SIZE
            handles = list(dict.fromkeys(held.handle for held in self._held if not held.closed))
            owned = [child.process_handle for child in self._children]
            self._keeper.stage_tail(self._journal.handle, offset, encoded, self._lock.handle,
                                    owned, self._job.handle, handles, outcome_exit_code)
            self._tail_staged = True  # No more root/child/session access in Python.
        except BaseException:
            self.retain_recovery("NATIVE_TAIL_STAGE_UNKNOWN")
            raise

    def mark_closed(self):
        self._live()
        if (not self._revoked or not self._completion or not self._completion.complete
                or self._closed or self._pending_processes):
            raise RecoveryRequired("CLOSED_WITHOUT_COMPLETION")
        # Re-observe direct handles/containment and native last access before the
        # irreversible journal transition. ACK/GC/CancelIoEx never enter here.
        if not self._owned_exit() or not self._descendants_exit() or not all(self.quiesce()):
            self.retain_recovery("CLOSED_COMPLETION_CHANGED")
            raise RecoveryRequired("CLOSED_COMPLETION_CHANGED")
        if self._epoch is not None:
            if self._record.state != "REVOKED":
                raise OwnershipError("CLOSED_JOURNAL_ORDER")
            self._journal_step(state="CLOSED")
        self._closed = True

    def _release(self, held):
        if held.closed or held.kind == _SELF:
            return
        # Native duplicate first, original last. A failure preserves the root
        # and all remaining protection and prevents a normal tail/relaunch.
        self._keeper.release(held.token)
        self._api.close(held.handle)
        held.closed = True

    def release_child_only(self):
        self._live()
        if not self._closed or self._child_released:
            raise OwnershipError("CHILD_RELEASE_ORDER")
        try:
            for held in reversed(self._held):
                if held.kind == _CHILD_LEASE:
                    self._release(held)
            self._child_released = True
        except BaseException:
            self.retain_recovery("CHILD_RELEASE_UNKNOWN")
            raise

    def release_root_last(self):
        self._live()
        if not self._closed or not self._child_released or not self._completion.complete:
            raise OwnershipError("ROOT_RELEASE_ORDER")
        try:
            # Close non-self session resources, leaving the exclusive lock to
            # the last operation. Self/shared native duplicates are untouched.
            for held in reversed(self._held):
                if held.kind == _SESSION and held is not self._lock:
                    self._release(held)
            self._release(self._lock)
            self._released = True
        except BaseException:
            self.retain_recovery("ROOT_RELEASE_UNKNOWN")
            raise


def _quote_windows(argument: str) -> str:
    """MS CRT argument encoding without invoking a shell or subprocess module."""
    if type(argument) is not str or any(c in argument for c in ("\0", "\r", "\n")):
        raise OwnershipError("COMMAND_ARGUMENT_ENCODING")
    result, backslashes = ['"'], 0
    for char in argument:
        if char == "\\":
            backslashes += 1
        else:
            result.append("\\" * (backslashes * 2 + 1 if char == '"' else backslashes))
            result.append(char)
            backslashes = 0
    result.extend(("\\" * (backslashes * 2), '"'))
    return "".join(result)


class ProvisionOwner:
    """Single-use fresh-operation adapter; never reads an old destination.

    Native owns the operation capsule, exact current-token SID, protected
    installation/parent identities, one-shot verified seed and creation lease.
    Each method calls an origin-checked built-in, not a Python supplied action.
    The native implementation must provide concrete relative exclusive create,
    real rights/OS checks, record handles, flush/readback and a qualified
    namespace barrier. Unsupported qualification is HOLD before creation, not a
    fabricated durable Boolean. There is no mkdir/write/ACL/volume fallback.

    COMMITTED is set solely on native commit return. After that only owned I/O
    closure and result transport occur; no later freshness/semantic rejection
    retroactively invalidates commit. UNKNOWN never closes/drops the operation.
    """
    def __init__(self, native_evidence, verified_seed):
        from .installed_verifier import VerifiedProvisionSeed
        if type(verified_seed) is not VerifiedProvisionSeed:
            raise OwnershipError("VERIFIED_PROVISION_SEED_REQUIRED")
        self.native_evidence, self.verified_seed = native_evidence, verified_seed
        self.operation = verified_seed.operation
        self._actor_thread = threading.get_ident()
        self._supported = self._creation_attempted = self._created = False
        self._prepared = self._publish_validated = self._commit_attempted = False
        self._committed = self._closed = self._failed = False
        self._recovery_reason = None
        self._created_facts = self._commit_evidence = None
        self._records = {}
        # This supplements native ownership. It never releases native handles
        # through a capsule destructor, Python finalizer, with block, or GC.
        _PROVISION_SESSIONS.append(self)

    def _live(self, *, allow_failed=False):
        if threading.get_ident() != self._actor_thread:
            raise OwnershipError("PROVISION_ACTOR_THREAD")
        if self._closed:
            raise OwnershipError("PROVISION_OWNER_CLOSED")
        if not allow_failed and (self._failed or self._recovery_reason):
            raise RecoveryRequired("PROVISION_OPERATION_UNKNOWN")

    def _invoke(self, name, *args, allow_failed=False):
        self._live(allow_failed=allow_failed)
        try:
            return _native_method(name)(self.operation, *args)
        except BaseException:
            self._failed = True
            raise

    def require_supported(self) -> None:
        self._live()
        if self._supported or self._creation_attempted:
            raise OwnershipError("PROVISION_SUPPORT_ORDER")
        self._invoke("provision_require_supported")
        self._supported = True

    def create_absent(self) -> dict:
        self._live()
        if not self._supported or self._creation_attempted:
            raise OwnershipError("PROVISION_CREATE_ORDER")
        self._creation_attempted = True
        # The exclusive native operation creates and retains the directory
        # handle first, then issues the UUID. No Python absence check, old root
        # open, uuid fallback, unbound path creation, or partial-root repair.
        facts = self._invoke("provision_create_absent")
        try:
            if type(facts) is not dict or set(facts) != {"root_id", "identities"}:
                raise OwnershipError("PROVISION_CREATED_FACTS")
            _uuid(facts["root_id"])
            identities = facts["identities"]
            if (type(identities) is not dict
                    or set(identities) != {"root", "control", "trust", "installation"}):
                raise OwnershipError("PROVISION_CREATED_IDENTITIES")
            copied = {}
            for name, identity in identities.items():
                if type(identity) is not dict or set(identity) != {"volume_serial", "file_id"}:
                    raise OwnershipError("PROVISION_CREATED_IDENTITIES")
                copied[name] = FileIdentity(identity["volume_serial"], identity["file_id"]).as_dict()
            self._created_facts = {"root_id": facts["root_id"], "identities": copied}
            self._created = True
            return {"root_id": facts["root_id"], "identities": {k: dict(v) for k, v in copied.items()}}
        except BaseException:
            self._failed = True
            raise

    @staticmethod
    def _record_path(relative) -> str:
        if type(relative) is not str or "/".join(_parts(relative)) != relative:
            raise OwnershipError("PROVISION_RECORD_PATH")
        fixed = {"control/active-current.json", "control/installed-current.json",
                 "control/epoch.journal", "trust/high-water.json", "trust/provision-seed.json"}
        if relative in fixed:
            return relative
        match = re.fullmatch(r"trust/metadata/(?:(?P<version>[1-9][0-9]{0,18})\.root|timestamp|snapshot|targets)\.json", relative, re.ASCII)
        if match is None or (match.group("version") and int(match.group("version")) > U63_MAX):
            raise OwnershipError("PROVISION_RECORD_PATH")
        return relative

    def write_record(self, relative: str, data: bytes) -> None:
        self._live()
        relative = self._record_path(relative)
        if (not self._created or self._prepared or self._commit_attempted or relative in self._records
                or type(data) is not bytes or not 0 < len(data) <= 1024 * 1024
                # Anchor + up to128 rotations +3 other metadata +5 records.
                or len(self._records) >= 137):
            raise OwnershipError("PROVISION_RECORD_ORDER_OR_BOUND")
        if relative == "trust/provision-seed.json":
            if len(data) > 65536 or data != self.verified_seed.seed_bytes:
                raise OwnershipError("PROVISION_SEED_BYTES")
        elif relative == "control/epoch.journal":
            if data != encode_epoch_record(root_id=self._created_facts["root_id"]) * EPOCH_RECORD_COUNT:
                raise OwnershipError("PROVISION_INITIAL_EPOCH")
        elif relative.startswith("trust/metadata/"):
            expected = self.verified_seed.metadata.get(relative.removeprefix("trust/"))
            if data != expected:
                raise OwnershipError("PROVISION_METADATA_BYTES")
        # Native uses relative handles under this exact new root and refuses
        # CREATE_ALWAYS, replacement, duplicate writes and registration here.
        self._invoke("provision_write_record", relative, data)
        self._records[relative] = data

    def prepare_records(self) -> None:
        self._live()
        required = {"control/active-current.json", "control/installed-current.json",
                    "control/epoch.journal", "trust/high-water.json", "trust/provision-seed.json",
                    "trust/metadata/timestamp.json", "trust/metadata/snapshot.json", "trust/metadata/targets.json"}
        expected_metadata = {"trust/" + name for name in self.verified_seed.metadata}
        if (not self._created or self._prepared or self._commit_attempted
                or set(self._records) != required | expected_metadata
                or not any(re.fullmatch(r"trust/metadata/[1-9][0-9]*\.root\.json", name) for name in self._records)):
            raise OwnershipError("PROVISION_RECORD_SET_INCOMPLETE")
        # Prepare performs the native per-record durability/readback work while
        # registration remains absent. This is not the final commit decision.
        self._invoke("provision_prepare_records")
        self._prepared = True

    def revalidate_before_publish(self) -> None:
        self._live()
        if not self._prepared or self._publish_validated or self._commit_attempted:
            raise OwnershipError("PROVISION_PUBLISH_VALIDATION_ORDER")
        # Parent has just completed the real seed verifier's final UTC/expiry
        # checks. Native rechecks same SID/token, parent/root/file identity and
        # one-shot operation generation at the last prepublication boundary.
        self._invoke("provision_revalidate_before_publish")
        self._publish_validated = True

    def commit(self, registrationbytes: bytes):
        self._live()
        if (not self._publish_validated or self._commit_attempted or type(registrationbytes) is not bytes
                or not 0 < len(registrationbytes) <= 16384):
            raise OwnershipError("PROVISION_COMMIT_ORDER_OR_BOUND")
        expected = {"v": 1, **self._created_facts}
        canonical = json.dumps(expected, sort_keys=True, separators=(",", ":"),
                               ensure_ascii=True, allow_nan=False).encode("utf-8")
        if registrationbytes != canonical:
            raise OwnershipError("PROVISION_REGISTRATION_BINDING")
        self._commit_attempted = True
        # This native call performs exclusive registration publication followed
        # by the qualified barrier and same-handle whole-set readback. On return
        # COMMITTED is established; there are no later semantic/time checks.
        receipt = self._invoke("provision_commit", registrationbytes)
        try:
            self._commit_evidence = _opaque_native_result(receipt)
            if type(receipt) is not type(self.operation):
                raise RecoveryRequired("NATIVE_COMMIT_EVIDENCE_ENCODING")
        except BaseException:
            self._failed = True
            raise
        self._committed = True
        return self._commit_evidence

    def close_committed(self) -> None:
        self._live(allow_failed=True)
        if not self._committed:
            raise OwnershipError("PROVISION_CLOSE_WITHOUT_COMMIT")
        # Owned I/O/handle closure only. Native retains commit state if cleanup
        # is UNKNOWN; this method never revalidates or reclassifies the commit.
        self._invoke("provision_close_committed", self._commit_evidence, allow_failed=True)
        self._closed = True

    def close_unstarted(self) -> None:
        self._live(allow_failed=True)
        if self._committed:
            raise OwnershipError("PROVISION_RELEASE_AFTER_COMMIT")
        # The native operation is authoritative even when create_absent raised
        # before returning a fact projection. Partial native creation refuses
        # release and retains ownership; Python flags cannot waive that check.
        self._invoke("provision_close_unstarted", allow_failed=True)
        self._closed = True

    def retain_recovery(self, reason) -> None:
        self._live(allow_failed=True)
        safe = reason if isinstance(reason, str) and re.fullmatch(r"[A-Z0-9_]{1,80}", reason) else "PROVISION_UNKNOWN"
        if self._recovery_reason is not None:
            return
        self._recovery_reason = safe
        self._invoke("provision_retain_recovery", safe, allow_failed=True)
