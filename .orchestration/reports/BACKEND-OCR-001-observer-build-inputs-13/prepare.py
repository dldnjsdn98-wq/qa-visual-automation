"""Freeze authorized source bytes only; stdlib, no product imports or subprocesses."""
import ast
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import tarfile
from datetime import datetime, timezone

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
REPORTS = ROOT / '.orchestration/reports'
SCOPES = ('backend', 'worker', 'tests/backend', 'tests/ocr/fixtures/runtime')
ADDED = {'backend/app/workers/ocr_child_environment.py',
         'tests/backend/test_ocr_child_environment.py'}
RAW = {
    'backend/app/workers/ocr_child_environment.py': '4329d761e0885c40635abe4eba7c1f99114b7dd5ccfc6bb2a52492cad4d757eb',
    'backend/app/workers/ocr.py': 'b2fed1ebec25069821e3ddcd3f7c7368375dbf810575c232dad005b55a4fd314',
    'tests/backend/test_ocr_containment.py': '06a18c444f3013e3f0779c7281a0479f9648a158d562dc14c30bdbb021777a09',
    'tests/backend/test_ocr_child_environment.py': '9af76bb156d689ce2b10361f7d689ce08bfcd50a63028e15b9a62f3b55a87068',
    'backend/app/workers/ocr_containment.py': '9a47c3348980b4f5d25afafce5407ed067cd974caff2b60b87d2dc5f8228dbd9',
    'backend/Dockerfile.test': '5f93a520ceee7612def4fae20ed2d9d6ef06ff5d83efebdba54592c828ab8418',
    'backend/requirements.lock': '30c023d97b69a0d4e82a449bb88bc0fb542e95bf5c07674215821bd769661352',
    'pyproject.toml': '55aff766409ac914d161f7c42ddfda7e8a8f8d80213791af6b23fe595423ce57',
}
LF = {
    'TEST_LF': ('tests/backend/test_ocr_containment.py', '0df9a14848f66024eaa2aef8aa301ba35871f8c29c230df32d172030c18c689d'),
    'RUNNER_LF': ('backend/app/workers/ocr.py', '3eecadf757f4ad945f67ff02c7f4347efda342e491ed85250780010d7d55d9f1'),
    'ENVIRONMENT_LF': ('backend/app/workers/ocr_child_environment.py', '06f2ca8428fca1740d77b3b9dd7515eeecbf28d9760cc87b3688f6501fd23c0d'),
    'HELPER_LF': ('backend/app/workers/ocr_containment.py', '6129ff42c0789df51c105068cbda48d0b299885f53c491e7d3a777315661467c'),
}


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def hashes(data):
    return {'sha256': sha(data), 'lf_sha256': sha(data.replace(b'\r\n', b'\n'))}


def checked(name):
    part = PurePosixPath(name)
    require(not part.is_absolute() and '..' not in part.parts and '\\' not in name,
            'Unsafe input path')
    current = ROOT
    for component in part.parts:
        current = current / component
        info = current.lstat()
        require(not stat.S_ISLNK(info.st_mode) and
                not (getattr(info, 'st_file_attributes', 0) & 0x400),
                'Link/reparse point: ' + name)
    require(current.resolve().is_relative_to(ROOT), 'Path escapes workspace')
    return current


def scan():
    found, excluded = set(), []
    def visit(name):
        folder = checked(name)
        with os.scandir(folder) as iterator:
            entries = sorted(iterator, key=lambda entry: entry.name)
        for entry in entries:
            rel = name + '/' + entry.name
            path = checked(rel)
            info = path.lstat()
            low = entry.name.lower()
            reason = None
            if low in {'__pycache__', '.pytest_cache', 'node_modules', '.venv', 'venv'}:
                reason = 'cache_or_dependency_tree'
            elif low == '.gitkeep':
                reason = 'hidden_placeholder'
            elif low.startswith('.env') or low in {'credentials', 'secrets', 'credentials.json'} or low.endswith(('.pem', '.key', '.pfx')):
                reason = 'credential_or_environment_input'
            elif (low in {'models', 'model_weights', 'model-cache', '.paddleocr', '.paddlex'} and rel != 'backend/app/models') or low.endswith(('.onnx', '.pdparams', '.pdmodel', '.safetensors', '.pt', '.pth')):
                reason = 'model_weights_or_cache'
            elif low.startswith('.'):
                raise RuntimeError('Unknown hidden input (not read): ' + rel)
            elif low.endswith(('.pyc', '.pyo')):
                reason = 'compiled_python_cache'
            if reason:
                excluded.append({'path': rel, 'class': reason, 'contents_read': False})
                continue
            if stat.S_ISDIR(info.st_mode):
                visit(rel)
            else:
                require(stat.S_ISREG(info.st_mode), 'Nonregular source: ' + rel)
                found.add(rel)
    for scope in SCOPES:
        visit(scope)
    for name in ('.dockerignore', 'alembic.ini', 'pyproject.toml'):
        require(checked(name).is_file(), 'Missing root COPY input: ' + name)
        found.add(name)
    return found, excluded


def publish(name, value):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as stream:
        stream.write(json.dumps(value, indent=2) + '\n')


def main():
    for name in ('source-pins.json', 'context.tar', 'context-manifest.json', 'preparation.md'):
        require(not (OUT / name).exists(), 'Output exists; do not rerun/overwrite: ' + name)
    old_context_path = '.orchestration/reports/BACKEND-OCR-001-linux-build-evidence-05/context-manifest.json'
    old_pins_path = '.orchestration/reports/BACKEND-OCR-001-linux-source-pins-05.json'
    old_context_raw = checked(old_context_path).read_bytes()
    old_pins_raw = checked(old_pins_path).read_bytes()
    require(sha(old_context_raw) == 'a42bb46f1119f200cc5ee9a43363094bdc4c22db51dd8e1a2f13b1f8c96ce120', 'Old membership manifest drift')
    require(sha(old_pins_raw) == 'd92e20493eb42a3d4d2702b17c3d5559c17cad78e31b364387039e649146f2bc', 'Old pin membership drift')
    old_context = json.loads(old_context_raw)
    old_pins = json.loads(old_pins_raw)
    allowed = {row['path'] for row in old_context['members']} | ADDED
    pin_names = set(old_pins['files']) | ADDED
    require(len(allowed) == 141 and len(pin_names) == 115, 'Unexpected approved membership count')
    found, excluded = scan()
    require(found == allowed, 'Membership mismatch; missing=' + str(sorted(allowed - found)) + '; unknown=' + str(sorted(found - allowed)))
    payloads = {}
    for name in sorted(allowed):
        path = checked(name)
        require(path.stat().st_size <= 16 * 1024 * 1024, 'Source exceeds capture bound: ' + name)
        payloads[name] = path.read_bytes()
    for name, expected in RAW.items():
        require(sha(payloads[name]) == expected, 'Raw hardpin drift: ' + name)
    capture_name = '.orchestration/reports/BACKEND-OCR-001-observer-capture-proposed-10.py'
    capture = checked(capture_name).read_bytes()
    require(sha(capture) == '7f77286aa437b977bb1d8d6b99157b28b841b51ec4853071aa7cadf1889b073c', 'Capture drift')
    # Parse literal constants only; never import/execute the candidate.
    tree = ast.parse(capture)
    constants = {n.targets[0].id: ast.literal_eval(n.value) for n in tree.body
                 if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name)
                 and n.targets[0].id in LF}
    for key, (name, expected) in LF.items():
        require(constants.get(key) == expected and hashes(payloads[name])['lf_sha256'] == expected,
                'Capture/source LF hardpin drift: ' + key)
    required = {'backend/__init__.py', 'backend/app/__init__.py', 'backend/app/workers/__init__.py',
                'backend/app/workers/ocr_child_environment.py', 'tests/backend/test_ocr_containment.py',
                'backend/app/workers/ocr_containment.py', 'backend/app/workers/ocr.py',
                'backend/app/workers/ocr_source.py', 'backend/app/workers/ocr_runtime.py',
                'tests/backend/conftest.py', 'backend/requirements.lock', 'backend/Dockerfile.test', 'pyproject.toml'}
    require(required <= pin_names <= allowed and len(pin_names) <= 128, 'Capture pin coverage failed')
    require(all(all(not p.startswith('.') for p in PurePosixPath(n).parts) for n in pin_names), 'Hidden pin')
    members = [{'path': n, 'bytes': len(data), **hashes(data)} for n, data in payloads.items()]
    pins = {'schema_version': 1, 'files': {n: hashes(payloads[n]) for n in sorted(pin_names)}}
    # All membership/source/capture checks finish before creating any data artifact.
    publish('source-pins.json', pins)
    with (OUT / 'context.tar').open('xb') as stream:
        with tarfile.open(fileobj=stream, mode='w', format=tarfile.USTAR_FORMAT) as archive:
            for row in members:
                info = tarfile.TarInfo(row['path'])
                info.size = row['bytes']
                info.mode = 0o644
                info.uid = info.gid = info.mtime = 0
                archive.addfile(info, io.BytesIO(payloads[row['path']]))
    with tarfile.open(OUT / 'context.tar', 'r:') as archive:
        actual = archive.getmembers()
        require([m.name for m in actual] == list(payloads), 'Archive membership/order mismatch')
        for member in actual:
            require(member.isfile() and archive.extractfile(member).read() == payloads[member.name], 'Archive byte mismatch')
    found_after, excluded_after = scan()
    require(found_after == found and excluded_after == excluded, 'Membership changed during freeze')
    for name, raw in payloads.items():
        require(checked(name).read_bytes() == raw, 'Source drift during freeze: ' + name)
    require(checked(capture_name).read_bytes() == capture, 'Capture changed during freeze')
    archive_hash = sha((OUT / 'context.tar').read_bytes())
    manifest = {'schema_version': 1, 'count': len(members), 'archive_sha256': archive_hash,
                'members': members, 'source_pins_sha256': sha((OUT / 'source-pins.json').read_bytes()),
                'capture_sha256': sha(capture), 'historical_membership_reference': old_context_path,
                'historical_membership_sha256': sha(old_context_raw), 'added_paths': sorted(ADDED),
                'excluded_entries': excluded, 'source_stable_during_freeze': True,
                'archive_bytes_verified': True, 'image_internal_verification': 'NOT_RUN'}
    publish('context-manifest.json', manifest)
    identities = {name: sha((OUT / name).read_bytes()) for name in ('source-pins.json', 'context.tar', 'context-manifest.json', 'prepare.py')}
    text = '# Observer13 frozen build-input preparation\n\n'
    text += 'Status: PREPARED_HOST_BYTES_ONLY; parent exact audit and Mill prereview pending. Actual model unverified.\n\n'
    text += 'Generated UTC: ' + datetime.now(timezone.utc).isoformat() + '\n\n'
    text += '115 source pins are separate from complete141-file allowlisted COPY context. No context truncation to128. All four applied raw identities, production containment identity, recipe/lock/pyproject identities, required initializers and four capture LF constants matched.\n\n'
    text += 'Prior05 supplies membership only; every archive member was read from current source. Full scoped directory enumeration (not Git ignore filtering) matched old139 plus two additions exactly. Unknown files, nonregular inputs, symlinks/reparse points, discovery errors or drift abort without repair/retry.\n\n'
    text += 'All hashes use raw bytes and bytes.replace(CRLF, LF), including PNGs. No source normalization. USTAR: sorted regular members, mode0644, uid/gid/mtime0, empty owner names; metadata normalization only. Archive was reopened without extraction and all141 names/bytes matched; scoped membership and current source bytes were rechecked after freezing.\n\n'
    text += 'Exclusion classes: caches/dependency trees; compiled bytecode; hidden placeholders; credential/environment/private-key inputs; model weights/caches; orchestration and all paths outside COPY scopes. Unknown hidden inputs fail closed. backend/app/models is ORM source, not model weights. Worker profiles/schemas are source configuration. Only .dockerignore is intentionally included as a hidden root file. No secret contents read or recorded. Encountered exclusions are listed by path/class only in context-manifest.json; excluded directories are never descended.\n\n'
    text += 'Interpreter: ' + sys.version.replace('\n', ' ') + '; SHA-256 ' + sha(Path(sys.executable).read_bytes()) + '. Flags: -I -S -B, optimize=' + str(sys.flags.optimize) + '. Standard-library hashlib/json/tarfile/ast/pathlib only; no product/candidate imports or child processes. ast was used only to read capture literal constants.\n\n'
    text += 'Invocation from workspace: .pytest_cache/agent-clean-win/Scripts/python.exe -I -S -B .orchestration/reports/BACKEND-OCR-001-observer-build-inputs-13/prepare.py\n\n'
    text += '| Artifact | SHA-256 |\n| --- | --- |\n' + ''.join('| ' + n + ' | ' + h + ' |\n' for n, h in identities.items())
    text += '\nNo Docker/build/container/test/collection/native/DB/model/ACL operations. No product/security/dependency edits. Historic evidence unchanged. Preparation does not prove image bytes, image dependency parity or native qualification. Parent owns build wrapper and full independent membership/bytes audit; Mill review required before build.\n'
    with (OUT / 'preparation.md').open('x', encoding='utf-8', newline='\n') as stream:
        stream.write(text)
    print(json.dumps({'pins': len(pin_names), 'context_members': len(members), 'excluded_entries': excluded,
                      'hashes': {**identities, 'preparation.md': sha((OUT / 'preparation.md').read_bytes())}}))


if __name__ == '__main__':
    main()
