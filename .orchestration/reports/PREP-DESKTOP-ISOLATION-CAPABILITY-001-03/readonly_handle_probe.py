"""PROPOSED_NOT_RUN. One self-owned regular-file metadata sample, NOT isolation.

Only a later PM-activated command may run this. No child, write, security change,
fixture, link, source-tree inventory or compiler operation is implemented.
"""
import argparse
import hashlib
import json
import os
import re
import time


def parse_mount_point(raw):
    """Decode a bounded raw mount-point record; no target following or creation."""
    if type(raw) is not bytes or not 16 <= len(raw) <= 16384:
        raise ValueError('REPARSE_LENGTH')
    tag = int.from_bytes(raw[:4], 'little')
    data_length = int.from_bytes(raw[4:6], 'little')
    if tag != 0xA0000003 or len(raw) != data_length + 8 or data_length < 8:
        raise ValueError('REPARSE_TAG_OR_LENGTH')
    fields = [int.from_bytes(raw[i:i + 2], 'little') for i in (8, 10, 12, 14)]
    paths = raw[16:]
    decoded = []
    for offset, size in zip(fields[::2], fields[1::2]):
        if offset % 2 or size % 2 or offset + size > len(paths):
            raise ValueError('REPARSE_OFFSETS')
        name = paths[offset:offset + size].decode('utf-16-le', 'strict')
        if '\x00' in name:
            raise ValueError('REPARSE_NUL')
        decoded.append(name)
    return {'tag': tag, 'substitute_name': decoded[0], 'print_name': decoded[1]}


def sample(expected_sha256):
    # Late load only. This file has never been imported/executed in preparation.
    import ctypes as c
    from ctypes import wintypes as w
    if os.name != 'nt' or not re.fullmatch('[0-9a-f]{64}', expected_sha256):
        raise ValueError('WINDOWS_OR_PIN_REQUIRED')
    target = os.path.abspath(__file__)
    if len(target.encode('utf-16-le')) // 2 > 240 or ':' in target[2:]:
        raise ValueError('TARGET_PATH')
    # The ONLY eligible target is this candidate script's own regular file.
    # Parent/root path stability is NOT established by this sample.
    kernel = c.WinDLL('kernel32', use_last_error=True)
    advapi = c.WinDLL('advapi32', use_last_error=True)
    signatures = {
        'CreateFileW': ([w.LPCWSTR, w.DWORD, w.DWORD, c.c_void_p, w.DWORD, w.DWORD, w.HANDLE], w.HANDLE),
        'CloseHandle': ([w.HANDLE], w.BOOL),
        'GetFileInformationByHandleEx': ([w.HANDLE, c.c_int, c.c_void_p, w.DWORD], w.BOOL),
        'DeviceIoControl': ([w.HANDLE, w.DWORD, c.c_void_p, w.DWORD, c.c_void_p, w.DWORD, c.POINTER(w.DWORD), c.c_void_p], w.BOOL),
        'ReadFile': ([w.HANDLE, c.c_void_p, w.DWORD, c.POINTER(w.DWORD), c.c_void_p], w.BOOL),
        'GetFinalPathNameByHandleW': ([w.HANDLE, w.LPWSTR, w.DWORD, w.DWORD], w.DWORD),
        'LocalFree': ([c.c_void_p], c.c_void_p),
    }
    for name, (args, result) in signatures.items():
        function = getattr(kernel, name)
        function.argtypes, function.restype = args, result
    advapi.GetSecurityInfo.argtypes = [w.HANDLE, c.c_int, w.DWORD, c.c_void_p, c.c_void_p, c.c_void_p, c.c_void_p, c.POINTER(c.c_void_p)]
    advapi.GetSecurityInfo.restype = w.DWORD
    advapi.GetSecurityDescriptorLength.argtypes = [c.c_void_p]
    advapi.GetSecurityDescriptorLength.restype = w.DWORD
    advapi.GetSecurityDescriptorControl.argtypes = [c.c_void_p, c.POINTER(w.WORD), c.POINTER(w.DWORD)]
    advapi.GetSecurityDescriptorControl.restype = w.BOOL

    class FileId(c.Structure):
        _fields_ = [('volume', c.c_ulonglong), ('identifier', c.c_ubyte * 16)]
    class Standard(c.Structure):
        _fields_ = [('allocation', c.c_longlong), ('size', c.c_longlong),
                    ('nlink', w.DWORD), ('delete_pending', c.c_ubyte), ('directory', c.c_ubyte)]
    class Basic(c.Structure):
        _fields_ = [('creation', c.c_longlong), ('access', c.c_longlong),
                    ('write', c.c_longlong), ('change', c.c_longlong), ('attributes', w.DWORD)]
    if (c.sizeof(FileId), c.sizeof(Standard), c.sizeof(Basic)) != (24, 24, 40):
        raise ValueError('UNQUALIFIED_CTYPES_ABI')

    def require(ok, label):
        if not ok:
            raise OSError(c.get_last_error(), label)
    def information(handle):
        identity, standard, basic = FileId(), Standard(), Basic()
        require(kernel.GetFileInformationByHandleEx(handle, 18, c.byref(identity), c.sizeof(identity)), 'FileIdInfo')
        require(kernel.GetFileInformationByHandleEx(handle, 1, c.byref(standard), c.sizeof(standard)), 'FileStandardInfo')
        require(kernel.GetFileInformationByHandleEx(handle, 0, c.byref(basic), c.sizeof(basic)), 'FileBasicInfo')
        if standard.directory or standard.delete_pending or basic.attributes & 0x400:
            raise ValueError('NOT_REGULAR_NO_REPARSE')
        if not 0 <= standard.size <= 128 * 1024 * 1024 or not standard.nlink:
            raise ValueError('SIZE_OR_NLINK')
        descriptor = c.c_void_p()
        # OWNER_SECURITY_INFORMATION | DACL_SECURITY_INFORMATION, READ_ONLY.
        code = advapi.GetSecurityInfo(handle, 1, 0x5, None, None, None, None, c.byref(descriptor))
        if code:
            raise OSError(code, 'GetSecurityInfo owner/DACL')
        try:
            control, revision = w.WORD(), w.DWORD()
            require(advapi.GetSecurityDescriptorControl(descriptor, c.byref(control), c.byref(revision)), 'GetSecurityDescriptorControl')
            if not control.value & 0x8000:  # SE_SELF_RELATIVE needed for raw-byte snapshot.
                raise ValueError('ABSOLUTE_DESCRIPTOR_NOT_SUPPORTED')
            length = advapi.GetSecurityDescriptorLength(descriptor)
            if not descriptor or not 20 <= length <= 65536:
                raise ValueError('DESCRIPTOR_BOUND')
            security_digest = hashlib.sha256(c.string_at(descriptor, length)).hexdigest()
        finally:
            if descriptor:
                if kernel.LocalFree(descriptor):
                    raise OSError(c.get_last_error(), 'LocalFree descriptor')
        return {'volume_serial': identity.volume, 'file_id_128': bytes(identity.identifier).hex(),
                'size': standard.size, 'nlink': standard.nlink, 'attributes': basic.attributes,
                'creation_time': basic.creation, 'write_time': basic.write, 'change_time': basic.change,
                'owner_dacl_descriptor_sha256': security_digest}

    # GENERIC_READ | READ_CONTROL, FILE_SHARE_READ only, OPEN_EXISTING,
    # OPEN_REPARSE_POINT only; no backup semantics or privilege path for this file.
    handle = kernel.CreateFileW(target, 0x80020000, 1, None, 3, 0x00200000, None)
    if handle == c.c_void_p(-1).value or not handle:
        raise OSError(c.get_last_error(), 'CreateFileW read-only self file')
    closed = False
    started = time.monotonic()
    try:
        before = information(handle)
        raw, returned = c.create_string_buffer(16384), w.DWORD()
        ok = kernel.DeviceIoControl(handle, 0x000900A8, None, 0, raw, len(raw), c.byref(returned), None)
        raw_error = c.get_last_error() if not ok else 0
        if ok or raw_error != 4390:  # ERROR_NOT_A_REPARSE_POINT required for this target.
            raise ValueError('UNEXPECTED_RAW_REPARSE_RESULT:' + str(raw_error))
        final_buffer = c.create_unicode_buffer(1024)
        final_length = kernel.GetFinalPathNameByHandleW(handle, final_buffer, len(final_buffer), 0)
        if not 0 < final_length < len(final_buffer):
            raise OSError(c.get_last_error(), 'GetFinalPathNameByHandleW bound')
        buffer, count = c.create_string_buffer(65536), w.DWORD()
        digest, byte_count = hashlib.sha256(), 0
        while True:
            if time.monotonic() - started >= 10:
                raise TimeoutError('READ_SAMPLE_10_SECONDS')
            require(kernel.ReadFile(handle, buffer, len(buffer), c.byref(count), None), 'ReadFile')
            if not count.value:
                break
            byte_count += count.value
            if byte_count > before['size']:
                raise ValueError('BYTE_COUNT_CHANGED')
            digest.update(buffer.raw[:count.value])
        after = information(handle)
        if after != before or byte_count != before['size'] or digest.hexdigest() != expected_sha256:
            raise ValueError('METADATA_OR_PIN_CHANGED')
        require(kernel.CloseHandle(handle), 'CloseHandle')
        closed = True
        return {'status': 'SAMPLE_MATCH_ONLY', 'target': target, 'handle_final_path': final_buffer.value,
                'before': before, 'after': after, 'sha256': digest.hexdigest(),
                'raw_reparse_result': 'ERROR_NOT_A_REPARSE_POINT', 'explicit_file_handles_peak': 1,
                'process_handle_total': 'NOT_MEASURED', 'deadline': 'COOPERATIVE_10S_NOT_HARD_IO_TIMEOUT',
                'namespace_protection': 'NOT_QUALIFIED', 'child_confinement': 'NOT_RUN',
                'flush_reopen': 'NOT_RUN', 'scope': 'ONE_SELF_OWNED_REGULAR_FILE'}
    finally:
        if not closed:
            require(kernel.CloseHandle(handle), 'CloseHandle on failure')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--activate-readonly-sample', action='store_true', required=True)
    parser.add_argument('--expected-sha256', required=True)
    args = parser.parse_args()
    # This flag is an operator interlock, not a permission/review grant.
    try:
        result = sample(args.expected_sha256)
    except Exception as error:
        print(json.dumps({'status': 'STOP', 'error_type': type(error).__name__,
                          'error': str(error), 'qualification': 'NOT_ESTABLISHED'}))
        return 1
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
