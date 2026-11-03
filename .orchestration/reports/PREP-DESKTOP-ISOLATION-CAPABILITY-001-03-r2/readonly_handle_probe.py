"""PROPOSED_NOT_RUN r2. One self-file API sample, never an isolation certificate.

PM has activated source preparation and fake cleanup tests only, not this file.
No child, write, privilege, fixture, link or source inventory is implemented.
"""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import time


def parse_mount_point(raw):
    """Decode raw data only; decoding does not admit or follow a target."""
    if type(raw) is not bytes or not 16 <= len(raw) <= 16384:
        raise ValueError('REPARSE_LENGTH')
    tag = int.from_bytes(raw[:4], 'little')
    data_length = int.from_bytes(raw[4:6], 'little')
    if tag != 0xA0000003 or len(raw) != data_length + 8 or data_length < 8:
        raise ValueError('REPARSE_TAG_OR_LENGTH')
    fields = [int.from_bytes(raw[i:i + 2], 'little') for i in (8, 10, 12, 14)]
    paths, decoded = raw[16:], []
    for offset, size in zip(fields[::2], fields[1::2]):
        if offset % 2 or size % 2 or offset + size > len(paths):
            raise ValueError('REPARSE_OFFSETS')
        name = paths[offset:offset + size].decode('utf-16-le', 'strict')
        if '\x00' in name:
            raise ValueError('REPARSE_NUL')
        decoded.append(name)
    return {'tag': tag, 'substitute_name': decoded[0], 'print_name': decoded[1]}


def sample(expected_sha256):
    # Late imports: NEVER imported/executed during this preparation.
    import ctypes as c
    from ctypes import wintypes as w
    helper_path = Path(__file__).absolute().parent / 'cleanup_policy.py'
    spec = importlib.util.spec_from_file_location('owned_r2_cleanup_policy', helper_path)
    policy = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(policy)
    if os.name != 'nt' or not re.fullmatch('[0-9a-f]{64}', expected_sha256):
        raise ValueError('WINDOWS_OR_PIN_REQUIRED')
    target = os.path.abspath(__file__)
    if len(target.encode('utf-16-le')) // 2 > 240 or ':' in target[2:]:
        raise ValueError('TARGET_PATH')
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

    def fail(operation, message, code=None, error_type=ValueError):
        error = OSError(code, message) if code is not None else error_type(message)
        error.operation = operation
        raise error

    def require(ok, operation):
        if not ok:
            fail(operation, operation, c.get_last_error())

    def information(handle, snapshot, ledger):
        identity, standard, basic = FileId(), Standard(), Basic()
        require(kernel.GetFileInformationByHandleEx(handle, 18, c.byref(identity), c.sizeof(identity)), 'FileIdInfo')
        require(kernel.GetFileInformationByHandleEx(handle, 1, c.byref(standard), c.sizeof(standard)), 'FileStandardInfo')
        require(kernel.GetFileInformationByHandleEx(handle, 0, c.byref(basic), c.sizeof(basic)), 'FileBasicInfo')
        if standard.directory or standard.delete_pending or basic.attributes & 0x400:
            fail('RegularFileValidation', 'NOT_REGULAR_NO_REPARSE')
        if not 0 <= standard.size <= 128 * 1024 * 1024 or not standard.nlink:
            fail('SizeNlinkValidation', 'SIZE_OR_NLINK')
        descriptor = c.c_void_p()
        # Native allocation happens BEFORE admission. Its ceiling is UNQUALIFIED.
        code = advapi.GetSecurityInfo(handle, 1, 0x5, None, None, None, None, c.byref(descriptor))
        resource = 'owner_dacl_' + snapshot
        if descriptor:
            def free_descriptor():
                if kernel.LocalFree(descriptor):
                    fail('LocalFree descriptor ' + snapshot, 'LocalFree descriptor', c.get_last_error())
            # Record obtained resource before descriptor processing/error propagation.
            ledger.obtain(resource, 'LocalFree descriptor ' + snapshot, free_descriptor)
        try:
            if code:
                fail('GetSecurityInfo owner/DACL', 'GetSecurityInfo owner/DACL', code)
            if not descriptor:
                fail('DescriptorValidation', 'MISSING_DESCRIPTOR')
            control, revision = w.WORD(), w.DWORD()
            require(advapi.GetSecurityDescriptorControl(descriptor, c.byref(control), c.byref(revision)), 'GetSecurityDescriptorControl')
            if not control.value & 0x8000:
                fail('DescriptorValidation', 'ABSOLUTE_DESCRIPTOR_NOT_SUPPORTED')
            length = advapi.GetSecurityDescriptorLength(descriptor)
            # Accepted/copied bytes only; cannot cap the earlier native allocation.
            if not 20 <= length <= 65536:
                fail('DescriptorByteAdmission', 'DESCRIPTOR_ACCEPTED_COPY_BOUND')
            security_digest = hashlib.sha256(c.string_at(descriptor, length)).hexdigest()
        except Exception as error:
            if getattr(error, 'operation', None) is None:
                error.operation = 'DescriptorProcessing ' + snapshot
            raise  # Preserve the same exception object and its original code/text.
        finally:
            if descriptor:
                ledger.release(resource)  # Captures cleanup error, never masks primary.
        ledger.stop_if_cleanup_failed()  # Cleanup-only error -> STOP, not continuation.
        return {'volume_serial': identity.volume, 'file_id_128': bytes(identity.identifier).hex(),
                'size': standard.size, 'nlink': standard.nlink, 'attributes': basic.attributes,
                'creation_time': basic.creation, 'write_time': basic.write, 'change_time': basic.change,
                'owner_dacl_descriptor_sha256': security_digest}

    def body(ledger):
        # GENERIC_READ|READ_CONTROL, SHARE_READ, OPEN_EXISTING, OPEN_REPARSE_POINT.
        handle = kernel.CreateFileW(target, 0x80020000, 1, None, 3, 0x00200000, None)
        if handle == c.c_void_p(-1).value or not handle:
            fail('CreateFileW read-only self file', 'CreateFileW read-only self file', c.get_last_error())
        def close_file():
            require(kernel.CloseHandle(handle), 'CloseHandle self file')
        ledger.obtain('self_file', 'CloseHandle self file', close_file)
        started = time.monotonic()
        before = information(handle, 'before', ledger)
        raw, returned = c.create_string_buffer(16384), w.DWORD()
        ok = kernel.DeviceIoControl(handle, 0x000900A8, None, 0, raw, len(raw), c.byref(returned), None)
        raw_error = c.get_last_error() if not ok else 0
        if ok or raw_error != 4390:
            fail('RawReparseValidation', 'UNEXPECTED_RAW_REPARSE_RESULT', raw_error)
        final_buffer = c.create_unicode_buffer(1024)
        final_length = kernel.GetFinalPathNameByHandleW(handle, final_buffer, len(final_buffer), 0)
        if not 0 < final_length < len(final_buffer):
            fail('GetFinalPathNameByHandleW bound', 'GetFinalPathNameByHandleW bound', c.get_last_error())
        buffer, count = c.create_string_buffer(65536), w.DWORD()
        digest, byte_count = hashlib.sha256(), 0
        while True:
            if time.monotonic() - started >= 10:
                fail('ReadDeadlineCheckpoint', 'READ_SAMPLE_10_SECONDS', error_type=TimeoutError)
            require(kernel.ReadFile(handle, buffer, len(buffer), c.byref(count), None), 'ReadFile')
            if not count.value:
                break
            byte_count += count.value
            if byte_count > before['size']:
                fail('ByteCountValidation', 'BYTE_COUNT_CHANGED')
            digest.update(buffer.raw[:count.value])
        after = information(handle, 'after', ledger)
        if after != before or byte_count != before['size'] or digest.hexdigest() != expected_sha256:
            fail('MetadataPinValidation', 'METADATA_OR_PIN_CHANGED')
        # No success-path close here. run_policy releases all pending resources ONCE.
        return {'status': 'SAMPLE_MATCH_ONLY', 'target': target, 'handle_final_path': final_buffer.value,
                'before': before, 'after': after, 'sha256': digest.hexdigest(),
                'raw_reparse_result': 'ERROR_NOT_A_REPARSE_POINT', 'explicit_file_handles_peak': 1,
                'process_handle_total': 'NOT_MEASURED', 'deadline': 'COOPERATIVE_10S_NOT_HARD_IO_TIMEOUT',
                'descriptor_accepted_copied_bytes_max': 65536, 'descriptor_native_allocation_bound': 'UNQUALIFIED',
                'namespace_protection': 'NOT_QUALIFIED', 'child_confinement': 'NOT_RUN',
                'flush_reopen': 'NOT_RUN', 'scope': 'ONE_SELF_OWNED_REGULAR_FILE'}

    outcome = policy.run_policy(body)
    if outcome['status'] == 'PASS':
        value = outcome.pop('value')
        outcome.update(value)
        outcome['qualification'] = 'SAMPLE_MATCH_ONLY'
    return outcome


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--activate-readonly-sample', action='store_true', required=True)
    parser.add_argument('--expected-sha256', required=True)
    args = parser.parse_args()
    try:
        outcome = sample(args.expected_sha256)
    except Exception as error:
        # Before any tracked native resources are obtained: preflight error only.
        code = getattr(error, 'winerror', None)
        if code is None:
            code = getattr(error, 'errno', None)
        outcome = {'status': 'STOP', 'qualification': 'NOT_ESTABLISHED',
                   'primary_error': {'operation': getattr(error, 'operation', 'SamplePreflight'),
                                     'type': type(error).__name__, 'code': code,
                                     'message': str(error)}, 'cleanup_errors': [], 'resources': []}
    print(json.dumps(outcome, sort_keys=True))
    return 0 if outcome['status'] == 'SAMPLE_MATCH_ONLY' else 1


if __name__ == '__main__':
    raise SystemExit(main())
