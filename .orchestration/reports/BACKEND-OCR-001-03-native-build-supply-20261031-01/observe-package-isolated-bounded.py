"""Owned evidence operation only: ZIP memory reads, no supply code execution."""
import sys
if not (sys.flags.isolated and sys.flags.no_site and sys.flags.ignore_environment and
        sys.flags.dont_write_bytecode and sys.flags.safe_path):
    raise RuntimeError('ISOLATED_STARTUP_FLAGS_REQUIRED')
import ctypes
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import subprocess
import sys

ROOT = Path('C:/Dev/qa-visual-automation')
OWN = ROOT / '.orchestration/reports/BACKEND-OCR-001-03-native-build-supply-20261031-01'
PLAN = json.loads((OWN / 'isolated-bounded-observation-plan.json').read_text(encoding='utf-8-sig'))
SOURCE = ROOT / 'desktop/bootstrap/build_bootstrap.py'
if hashlib.sha256(SOURCE.read_bytes()).hexdigest() != PLAN['builder_sha256']:
    raise RuntimeError('BUILDER_SOURCE_DRIFT')
sys.dont_write_bytecode = True
sys.pycache_prefix = str(OWN / 'unused-pycache')

def forbidden(*args, **kwargs):
    raise RuntimeError('OBSERVATION_REAL_EFFECT')

def audit(event, args):
    if event.startswith(('socket.', 'ctypes.dlopen', 'subprocess.Popen', 'os.system')):
        forbidden()

sys.addaudithook(audit)
ctypes.CDLL = ctypes.WinDLL = forbidden
subprocess.Popen = subprocess.run = os.system = forbidden
spec = importlib.util.spec_from_file_location('_qa_static_supply_reader', SOURCE)
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)
for name in ('prepare', 'pin_host', 'collect', 'output_file', 'authenticode',
             'native_build_inputs', 'expected_build_lock', 'load_build_lock'):
    setattr(builder, name, forbidden)

payload = builder.read_local(OWN / 'python.3.12.10.nupkg', 14515433)
builder.require(len(payload) == 14515433 and hashlib.sha512(payload).hexdigest() ==
                'bbda4dcf688a94211b62d50968a91b38f305d0b8d1ecd90269f74a86f8a0a4fcebb7ca162a0753a47691eb3df0c964009bd3d8194c6fd19afae8d5fd01e1cc0f',
                'PACKAGE_BYTES_MISMATCH')
package_sha = hashlib.sha256(payload).hexdigest()
filename = 'python.3.12.10.nupkg'
inventory, headers, texts = [], [], {}
actual_total = 0
with builder.checked_zip(payload) as archive:
    infos = archive.infolist()
    builder.require(len(infos) <= 10000 and sum(p.file_size for p in infos) <= 134217728,
                    'PACKAGE_EXPANDED_BOUND')
    names = set()
    for info in infos:
        name = info.filename
        builder.require(info.orig_filename == name and not info.is_dir() and
                        stat.S_IFMT(info.external_attr >> 16) in (0, stat.S_IFREG) and
                        not info.flag_bits & 1 and info.compress_type in (0, 8),
                        'PACKAGE_MEMBER_KIND')
        # This exact OPC metadata root is the only NuGet control-name exception.
        # All selected supply names and all other names use the existing rule.
        if name != '[Content_Types].xml':
            builder.relative(name)
        key = name.casefold()
        builder.require(key not in names, 'PACKAGE_MEMBER_COLLISION')
        names.add(key)
        builder.require(0 <= info.file_size <= 134217728 and
                        0 <= info.compress_size <= len(payload), 'PACKAGE_MEMBER_BOUND')
        inventory.append({'member': name, 'length': info.file_size,
                          'compressed_length': info.compress_size,
                          'compression': info.compress_type})
    builder.require(all(str(parent) not in names for key in names
                        for parent in PurePosixPath(key).parents if str(parent) != '.'),
                    'PACKAGE_FILE_DIRECTORY_COLLISION')
    required = {'tools/include/Python.h', 'tools/include/pyconfig.h',
                'tools/include/patchlevel.h', 'tools/libs/python312.lib'}
    builder.require(required <= set(archive.namelist()), 'BUILD_SUPPLY_MEMBERS_MISSING')

    def bounded_member(info, maximum):
        global actual_total
        builder.require(info.file_size <= maximum, 'SELECTED_MEMBER_BOUND')
        parts, total = [], 0
        with archive.open(info, 'r') as stream:
            while True:
                chunk = stream.read(min(65536, maximum - total + 1))
                if not chunk:
                    break
                total += len(chunk)
                actual_total += len(chunk)
                builder.require(total <= maximum and actual_total <= 134217728,
                                'ACTUAL_EXPANDED_BOUND')
                parts.append(chunk)
        builder.require(total == info.file_size, 'ACTUAL_MEMBER_SIZE')
        return b''.join(parts)

    for info in sorted(infos, key=lambda p: p.filename):
        if info.filename.startswith('tools/include/'):
            data = bounded_member(info, 4194304)
            suffix = info.filename.removeprefix('tools/include/')
            path = builder.relative('build/include/' + suffix)
            headers.append({'member': info.filename, 'path': path,
                            'length': len(data), 'sha256': hashlib.sha256(data).hexdigest()})
            if info.filename in required:
                text = data.decode('utf-8', 'strict')
                texts[info.filename] = {'includes': re.findall(r'^\s*#\s*include\s*[<"]([^>"\r\n]+)', text, re.M),
                                       'version_config_defines': [line for line in text.splitlines()
                                           if re.match(r'^\s*#\s*define\s+(?:PY_(?:MAJOR|MINOR|MICRO)_VERSION|PY_VERSION|MS_WIN\w*|Py_ENABLE_SHARED|SIZEOF_VOID_P)\b', line)]}
    lib_data = bounded_member(archive.getinfo('tools/libs/python312.lib'), 8388608)
    lib = {'member': 'tools/libs/python312.lib', 'path': 'build/lib/python312.lib',
           'length': len(lib_data), 'sha256': hashlib.sha256(lib_data).hexdigest()}
    lib_observation = {'ar_magic_matches': lib_data.startswith(b'!<arch>\n'),
                       'python312_dll_ascii_present': b'python312.dll' in lib_data.lower(),
                       'coff_machine': 'UNKNOWN', 'symbols_abi': 'UNKNOWN'}
    builder.require(lib_observation['ar_magic_matches'], 'IMPORT_LIBRARY_MAGIC')
    dll_comparison = {'status': 'NOT_PRESENT_NOT_READ'}
    if 'tools/python312.dll' in archive.namelist():
        basis_path = ROOT / '.orchestration/reports/BACKEND-OCR-001-03-runtime-selection-20261031-01/candidate-verification-lock.json'
        basis, basis_bytes = builder.read_json(basis_path)
        builder.require(hashlib.sha256(basis_bytes).hexdigest() ==
                        'b43edd2ef130b89ed8c32925043b86b417ce583ba77b6bdab7766c6979b5f905', 'BASIS_DRIFT')
        old = next(p for p in basis['runtime_files'] if p['member'] == 'python312.dll')
        data = bounded_member(archive.getinfo('tools/python312.dll'), old['length'])
        dll_comparison = {'member': 'tools/python312.dll', 'length': len(data),
                          'sha256': hashlib.sha256(data).hexdigest(),
                          'prior_embed_length': old['length'], 'prior_embed_sha256': old['sha256'],
                          'same_bytes': len(data) == old['length'] and hashlib.sha256(data).hexdigest() == old['sha256'],
                          'runtime_selection_changed': False}

result = {'startup_flags': {name: getattr(sys.flags, name) for name in ('isolated', 'no_site', 'ignore_environment', 'dont_write_bytecode', 'safe_path')}, 'status': 'BOUNDED_STATIC_OBSERVATIONS_ONLY', 'package': {'filename': filename,
          'length': len(payload), 'sha256': package_sha},
          'member_count': len(inventory), 'expanded_metadata_total': sum(p['length'] for p in inventory),
          'actual_selected_bytes_read': actual_total, 'inventory': sorted(inventory, key=lambda p: p['member']),
          'headers_artifact': {'filename': filename, 'length': len(payload), 'sha256': package_sha, 'files': headers},
          'import_library_artifact': {'filename': filename, 'length': len(payload), 'sha256': package_sha, 'files': [lib]},
          'text_observations': texts, 'import_library_observation': lib_observation,
          'dll_comparison': dll_comparison, 'signature_publisher': 'UNKNOWN',
          'compiler_sdk_crt_abi': 'UNKNOWN', 'include_compiler_closure': 'NOT_QUALIFIED',
          'native_collect_staging_build_install_pytest': 'NOT_RUN', 'operational': 'HOLD'}
with (OWN / 'static-member-observations-isolated-bounded.json').open('xb') as stream:
    stream.write(builder.canonical(result) + b'\n')
print(json.dumps({'status': result['status'], 'members': len(inventory), 'headers': len(headers),
                  'actual_selected_bytes_read': actual_total, 'dll_same_bytes': dll_comparison.get('same_bytes'),
                  'import_library': lib, 'qualification': 'UNKNOWN'}))
