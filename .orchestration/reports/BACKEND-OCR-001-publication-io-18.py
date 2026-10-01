"""UNAPPLIED blocking file backend; import ONLY in separately owned I/O helper.

No CLI/process launcher, DB/Docker API, directory durability shim or retry.
Parent must bind exact qualified roots/rights/bridge and isolate helper authority.
Functions may block indefinitely; never invoke on the controller event loop.
"""
from dataclasses import dataclass
import ctypes
from ctypes import wintypes
import hashlib
import os
from pathlib import Path
import re
import stat

MAX_RECORD = 32768
CAPABILITIES = frozenset({"evidence_io"})


@dataclass(frozen=True)
class Result:
    status: str
    raw: bytes = b""
    file_identity: str | None = None
    error_type: str | None = None


def _name(name):
    if not isinstance(name, str) or re.fullmatch(r"[a-zA-Z0-9_-]{1,96}", name) is None:
        raise ValueError("invalid scoped name")
    return name


def _root(root):
    # Qualification must also exclude concurrent namespace/rights changes.
    path = Path(root)
    if not path.is_absolute():
        raise ValueError("absolute qualified root required")
    for part in (path, *path.parents):
        info = part.lstat()
        if not stat.S_ISDIR(info.st_mode) or stat.S_ISLNK(info.st_mode) or (
                getattr(info, "st_file_attributes", 0) & 0x400):
            raise ValueError("redirected/non-directory root unsupported")
    return path


def _identity(info):
    return f"{info.st_dev}:{info.st_ino}"


class LinuxBackend:
    def __init__(self, root, expected_root_identity):
        if os.name != "posix":
            raise ValueError("backend mismatch")
        self.root = _root(root)
        if _identity(self.root.stat()) != expected_root_identity:
            raise ValueError("qualified root identity mismatch")
        self.expected_root_identity = expected_root_identity

    def _directory(self):
        fd = os.open(self.root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            if _identity(os.fstat(fd)) != self.expected_root_identity:
                raise ValueError("root changed")
            return fd
        except BaseException:
            os.close(fd)
            raise

    def publish_new(self, name, pending, raw):
        directory = self._directory()
        try:
            fd = os.open(_name(pending), os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                         0o600, dir_fd=directory)
            try:
                view = memoryview(raw)
                while view:
                    count = os.write(fd, view)
                    if count <= 0:
                        raise OSError("write made no progress")
                    view = view[count:]
                os.fsync(fd)
                identity = _identity(os.fstat(fd))
            finally:
                os.close(fd)
            # Same-directory hard-link publication is no-overwrite. Preserve
            # pending alias; no unlink/retry or directory-durability claim.
            os.link(_name(pending), _name(name), src_dir_fd=directory,
                    dst_dir_fd=directory, follow_symlinks=False)
            return identity
        finally:
            os.close(directory)

    def consume(self, name, expected):
        directory = self._directory()
        try:
            fd = os.open(_name(name), os.O_RDWR | os.O_NOFOLLOW | os.O_NONBLOCK,
                         dir_fd=directory)
            try:
                before = os.fstat(fd)
                if not stat.S_ISREG(before.st_mode) or before.st_size != len(expected):
                    raise ValueError("non-regular/partial/oversized record")
                raw = bytearray()
                while len(raw) <= MAX_RECORD:
                    part = os.read(fd, MAX_RECORD + 1 - len(raw))
                    if not part:
                        break
                    raw.extend(part)
                if bytes(raw) != expected:
                    raise ValueError("record bytes mismatch")
                os.fsync(fd)  # record-specific process-scope barrier
                after = os.fstat(fd)
                named = os.stat(_name(name), dir_fd=directory, follow_symlinks=False)
                if (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns) != (
                        after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns) or (
                        _identity(named) != _identity(before)):
                    raise ValueError("record identity changed")
                return _identity(after)
            finally:
                os.close(fd)
        finally:
            os.close(directory)


class _FileInfo(ctypes.Structure):
    _fields_ = [("attributes", wintypes.DWORD), ("creation", wintypes.FILETIME),
                ("access", wintypes.FILETIME), ("write", wintypes.FILETIME),
                ("volume", wintypes.DWORD), ("size_high", wintypes.DWORD),
                ("size_low", wintypes.DWORD), ("links", wintypes.DWORD),
                ("index_high", wintypes.DWORD), ("index_low", wintypes.DWORD)]


class WindowsBackend:
    """API candidate, not a qualification claim; no inherited handles."""
    def __init__(self, root, expected_root_identity):
        if os.name != "nt":
            raise ValueError("backend mismatch")
        self.root = _root(root)
        self.expected_root_identity = expected_root_identity
        self.api = ctypes.WinDLL("kernel32", use_last_error=True)
        signatures = {
            "CreateFileW": ([wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD,
                ctypes.c_void_p, wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE], wintypes.HANDLE),
            "WriteFile": ([wintypes.HANDLE, ctypes.c_void_p, wintypes.DWORD,
                ctypes.POINTER(wintypes.DWORD), ctypes.c_void_p], wintypes.BOOL),
            "ReadFile": ([wintypes.HANDLE, ctypes.c_void_p, wintypes.DWORD,
                ctypes.POINTER(wintypes.DWORD), ctypes.c_void_p], wintypes.BOOL),
            "FlushFileBuffers": ([wintypes.HANDLE], wintypes.BOOL),
            "CloseHandle": ([wintypes.HANDLE], wintypes.BOOL),
            "MoveFileExW": ([wintypes.LPCWSTR, wintypes.LPCWSTR, wintypes.DWORD], wintypes.BOOL),
            "GetFileInformationByHandle": ([wintypes.HANDLE, ctypes.POINTER(_FileInfo)], wintypes.BOOL),
        }
        for name, (args, result) in signatures.items():
            function = getattr(self.api, name)
            function.argtypes, function.restype = args, result

    def _ok(self, result):
        if not result:
            code = ctypes.get_last_error()
            raise ctypes.WinError(code)

    def _open(self, path, access, creation, flags, sharing=0):
        handle = self.api.CreateFileW(str(path), access, sharing, None, creation, flags, None)
        if handle == ctypes.c_void_p(-1).value:
            raise ctypes.WinError(ctypes.get_last_error())
        return handle

    def _info(self, handle):
        info = _FileInfo()
        self._ok(self.api.GetFileInformationByHandle(handle, ctypes.byref(info)))
        return info

    def _id(self, info):
        return f"{info.volume}:{(info.index_high << 32) | info.index_low}"

    def _directory(self):
        _root(self.root)
        # Hold exact directory open without FILE_SHARE_DELETE during operation.
        handle = self._open(self.root, 0x80, 3, 0x02000000 | 0x00200000, 1 | 2)
        try:
            info = self._info(handle)
            if info.attributes & 0x400 or not info.attributes & 0x10 or self._id(info) != self.expected_root_identity:
                raise ValueError("qualified directory changed")
            return handle
        except BaseException:
            self._ok(self.api.CloseHandle(handle))
            raise

    def publish_new(self, name, pending, raw):
        directory = self._directory()
        try:
            temporary = self.root / _name(pending)
            handle = self._open(temporary, 0x40000000, 1, 0x80000000 | 0x00200000)
            try:
                info = self._info(handle)
                if info.attributes & (0x400 | 0x10):
                    raise ValueError("not ordinary record")
                offset = 0
                while offset < len(raw):
                    buffer = ctypes.create_string_buffer(raw[offset:])
                    written = wintypes.DWORD()
                    self._ok(self.api.WriteFile(handle, buffer, len(raw) - offset,
                                               ctypes.byref(written), None))
                    if not 0 < written.value <= len(raw) - offset:
                        raise OSError("write made invalid progress")
                    offset += written.value
                self._ok(self.api.FlushFileBuffers(handle))
                identity = self._id(self._info(handle))
            finally:
                self._ok(self.api.CloseHandle(handle))
            # WRITE_THROUGH only: no REPLACE_EXISTING, COPY_ALLOWED or retry.
            self._ok(self.api.MoveFileExW(str(temporary), str(self.root / _name(name)), 0x8))
            return identity
        finally:
            self._ok(self.api.CloseHandle(directory))

    def consume(self, name, expected):
        directory = self._directory()
        try:
            handle = self._open(self.root / _name(name), 0x80000000 | 0x40000000,
                                3, 0x80000000 | 0x00200000)
            try:
                before = self._info(handle)
                size = (before.size_high << 32) | before.size_low
                if before.attributes & (0x400 | 0x10) or size != len(expected):
                    raise ValueError("not exact ordinary record")
                raw = bytearray()
                while len(raw) <= MAX_RECORD:
                    size = MAX_RECORD + 1 - len(raw)
                    buffer = ctypes.create_string_buffer(size)
                    count = wintypes.DWORD()
                    self._ok(self.api.ReadFile(handle, buffer, size, ctypes.byref(count), None))
                    if not count.value:
                        break
                    raw.extend(buffer.raw[:count.value])
                if bytes(raw) != expected:
                    raise ValueError("record bytes mismatch")
                self._ok(self.api.FlushFileBuffers(handle))
                after = self._info(handle)
                if (self._id(before), before.size_high, before.size_low,
                    before.write.dwHighDateTime, before.write.dwLowDateTime) != (
                        self._id(after), after.size_high, after.size_low,
                        after.write.dwHighDateTime, after.write.dwLowDateTime):
                    raise ValueError("record changed")
                return self._id(after)
            finally:
                self._ok(self.api.CloseHandle(handle))
        finally:
            self._ok(self.api.CloseHandle(directory))


def execute(request, backend):
    """One blocking request, reply only AFTER native calls/close succeed.

    Parent binds returned Result to original Request via retained private IPC.
    Mere visible final bytes never generate producer completion.
    """
    try:
        if request.capabilities != CAPABILITIES or request.action not in {"PREPARE", "PUBLISH", "CONSUME"}:
            return Result("UNSUPPORTED", error_type="CapabilityUnavailable")
        if type(request.raw) is not bytes or not 0 < len(request.raw) <= MAX_RECORD:
            return Result("UNSUPPORTED", error_type="InvalidRecord")
        if hashlib.sha256(request.raw).hexdigest() != request.sha256:
            return Result("UNSUPPORTED", error_type="DigestMismatch")
        _name(request.name)
        if request.action == "PUBLISH":
            pending = "p-" + hashlib.sha256(
                (request.controller + ":" + str(request.ticket)).encode("ascii")).hexdigest()
            identity = backend.publish_new(request.name, pending, request.raw)
            return Result("PUBLISHED_PROCESS_SCOPE", request.raw, identity)
        identity = backend.consume(request.name, request.raw)
        return Result("VALIDATED_PROCESS_SCOPE", request.raw, identity)
    except FileExistsError as error:
        return Result("COLLISION", error_type=type(error).__name__)
    except Exception as error:
        # Permission, partial write, failed close/flush, lost name, API error:
        # no inference of absence or rollback; leave all artifacts in place.
        return Result("UNCERTAIN", error_type=type(error).__name__)
