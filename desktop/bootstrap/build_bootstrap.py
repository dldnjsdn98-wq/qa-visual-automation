"""Create the sealed host's real code archive, resources and addon identity pins.

Authoring this file does not authorize invoking it. prepare performs no download,
install, signing or compiler invocation; it accepts only the reviewed, explicitly
listed supply artifacts/files in the fixed derivative lock and CONFIGURED PM policy.
The build must compile b_host_win.cc + generated/qa_resources.rc with /MT,
/DELAYLOAD:python312.dll and the pinned CPython 3.12 import library/headers. Sign
that PE externally; only then call pin-host <signed-host>. The resulting
b_build_pins.h is an addon input. The host does not embed its own final digest,
the addon, or the final M component catalog, so there is no circular identity.

Unresolved hashes/file lists/toolchain pins are intentionally null in the lock.
Neither prepare nor pin-host treats null, a version, or npm dist.integrity as a
verified installed runtime. No environment or command-line trust override exists.
"""
from __future__ import annotations

import argparse
import base64
import ctypes as C
from ctypes import wintypes as W
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import struct
import sys
import zipfile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OUT = HERE / "generated"
INPUTS = HERE / "vendor"
POLICY = HERE / "trust-policy.json"  # PM owns this input; never rewrite it.
HISTORICAL_LOCK = HERE / "verification-lock.json"  # Immutable prior input.
DERIVATIVE_BASIS = ROOT / ".orchestration/reports/BACKEND-OCR-001-03-runtime-selection-20261031-01/candidate-verification-lock.json"
DERIVATIVE_BASIS_SHA256 = "b43edd2ef130b89ed8c32925043b86b417ce583ba77b6bdab7766c6979b5f905"
NATIVE_SUPPLY_RECEIPT = ROOT / ".orchestration/reports/BACKEND-OCR-001-03-native-build-supply-20261031-01/static-member-observations-isolated-bounded.json"
NATIVE_SUPPLY_RECEIPT_SHA256 = "929de180dd8d208d04d61751d79c6d0d66b9a6bf42fcca0bcd7f31cf88aadb0c"
WHEELHOUSE = ROOT / ".orchestration/reports/BACKEND-OCR-001-03-desktop-derivative-preparation-20261031-01/wheelhouse"
CPYTHON_ARCHIVE = ROOT / ".orchestration/reports/BACKEND-OCR-001-03-cpython-members-20261031-01/python-3.12.10-embed-amd64.zip"
LOCK = ROOT / ".orchestration/reports/BACKEND-OCR-001-03-compile-only-20261101-01/resource-wide-fix-1/candidate-verification-lock.json"
COMPILE_ONLY_RELATIVE = ".orchestration/reports/BACKEND-OCR-001-03-compile-only-20261101-01/resource-wide-fix-1"
COMPILE_ONLY_OUTPUT = ROOT / COMPILE_ONLY_RELATIVE / "declarations-1"
# Reviewed source selection, not acceptance of arbitrary newly observed B bytes.
COMPILE_ONLY_B_PIN = {"path": "desktop/bootstrap/b_host_win.cc", "length": 120124,
                      "sha256": "374104cdb616e647d92cc04cbab71a3894b99cd2302695bd09d6d6941311a138"}
MANIFEST_STRUCTS = (
    "struct File {const char* path; const char* sha256; std::uint64_t length; const char* publisher_sha256;};",
    "struct Extension {const char* module; const char* path;};",
    "struct DirectoryEntry {const char* directory; const char* name;};",
)
SOURCE_FILES = (
    "backend/__init__.py",
    "backend/desktop/__init__.py",
    "backend/desktop/bootstrap.py",
    "backend/desktop/coordinator.py",
    "backend/desktop/launch_plan.py",
    "backend/desktop/windows_owner.py",
    "backend/desktop/startup_channel.py",
    "backend/desktop/api_supervisor.py",
    "backend/desktop/installed_verifier.py",
    "backend/desktop/provision_control.py",
)
MAX_FILE = 256 * 1024 * 1024
MAX_ARCHIVE = 128 * 1024 * 1024
HEX = re.compile(r"[0-9a-f]{64}\Z", re.ASCII)
NATIVE = {".dll", ".pyd", ".exe", ".node"}


class BuildBlocked(RuntimeError):
    """Bounded reasons only: no input file contents, paths or secrets in logs."""


def require(condition, code):
    if not condition:
        raise BuildBlocked(code)


def pairs(items):
    out = {}
    for key, value in items:
        require(key not in out, "DUPLICATE_JSON_KEY")
        out[key] = value
    return out


def read_json(path):
    data = read_local(path, MAX_FILE)
    require(not data.startswith(b"\xef\xbb\xbf"), "JSON_BOM")
    try:
        obj = json.loads(data.decode("utf-8", "strict"), object_pairs_hook=pairs,
                         parse_constant=lambda _: require(False, "JSON_NONFINITE"))
    except (ValueError, UnicodeError, RecursionError):
        raise BuildBlocked("JSON_ENCODING") from None
    require(type(obj) is dict, "JSON_OBJECT")
    return obj, data


def relative(value):
    require(type(value) is str and 0 < len(value) <= 240, "RELATIVE_PATH")
    require(re.fullmatch(r"[A-Za-z0-9_./-]+", value, re.ASCII) is not None,
            "RELATIVE_PATH")
    path = PurePosixPath(value)
    require(not path.is_absolute() and str(path) == value, "RELATIVE_PATH")
    reserved = {"CON", "PRN", "AUX", "NUL", *[f"COM{i}" for i in range(10)],
                *[f"LPT{i}" for i in range(10)]}
    require(all(p not in (".", "..") and not p.endswith((".", " ")) and
                p.split(".")[0].upper() not in reserved for p in path.parts),
            "RELATIVE_PATH")
    return value


def digest(value):
    require(type(value) is str and HEX.fullmatch(value) is not None,
            "UNRESOLVED_SHA256")
    return value


def integer(value, *, minimum=1):
    require(type(value) is int and minimum <= value <= MAX_FILE,
            "UNRESOLVED_LENGTH_OR_VERSION")
    return value


def no_reparse(path):
    # This source-build input check is not the production host's lifetime lease.
    for part in (path, *path.parents):
        if not part.exists():
            continue
        info = part.lstat()
        require(not stat.S_ISLNK(info.st_mode) and not
                getattr(info, "st_file_attributes", 0) & 0x400, "BUILD_REPARSE")


def read_local(path, limit=MAX_FILE):
    no_reparse(path)
    try:
        require(path.is_file(), "INPUT_FILE_MISSING")
        with path.open("rb") as stream:
            data = stream.read(limit + 1)
    except OSError:
        raise BuildBlocked("INPUT_UNREADABLE") from None
    require(0 < len(data) <= limit, "INPUT_LENGTH")
    return data


def pinned_bytes(path, pin):
    expected = digest(pin.get("sha256"))
    length = integer(pin.get("length"))
    data = read_local(path)
    require(len(data) == length and hashlib.sha256(data).hexdigest() == expected,
            "INPUT_HASH_OR_LENGTH")
    return data


def canonical(value):
    # Resource encoding only; this is not a reimplementation of TUF canonical
    # serialization or a signature verifier. Signed TUF bytes remain unchanged.
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True, allow_nan=False).encode("ascii")


def expected_build_lock():
    """Derive only approved source/provenance and observed package-member facts.

    A pinned prior basis avoids a self-hash cycle. Read wheel bytes, never
    extract/import them; native observations do not select runtime signatures.
    This is local source-build consistency, not a signing/qualification grant.
    """
    expected, basis_bytes = read_json(DERIVATIVE_BASIS)
    require(hashlib.sha256(basis_bytes).hexdigest() == DERIVATIVE_BASIS_SHA256,
            "DERIVATIVE_BASIS_PIN")
    native_sources = expected["native_build"]["source_files"]
    require(tuple(p["path"] for p in native_sources) ==
            (COMPILE_ONLY_B_PIN["path"], "desktop/bootstrap/build_bootstrap.py"),
            "NATIVE_SOURCE_LIST_NOT_CLOSED")
    pinned_bytes(ROOT / COMPILE_ONLY_B_PIN["path"], COMPILE_ONLY_B_PIN)
    native_sources[0] = dict(COMPILE_ONLY_B_PIN)
    builder_bytes = read_local(HERE / "build_bootstrap.py")
    native_sources[1].update(sha256=hashlib.sha256(builder_bytes).hexdigest(),
                             length=len(builder_bytes))
    expected["preparation_binding"].update(
        status="DERIVATIVE_SOURCE_BINDING_ONLY_NOT_EXECUTION_AUTHORITY",
        consumer_status="FIXED_DERIVATIVE_INPUT_CONNECTED_NOT_BUILD_AUTHORITY",
        promotion_status="SOURCE_BINDING_ONLY_EXECUTION_NOT_AUTHORIZED",
        source_manifest="source-binding.json",
        derivative_basis_sha256=DERIVATIVE_BASIS_SHA256,
        builder_binding="fixed-path/compile-only-two-source-rebase/v1",
        native_supply_receipt_sha256=NATIVE_SUPPLY_RECEIPT_SHA256)
    payloads = {p["filename"]: read_local(WHEELHOUSE / relative(p["filename"]))
                for p in expected["packages"]}
    mapped = package_members(expected["packages"], payloads)
    for package, mapping in zip(expected["packages"], mapped):
        package.update(mapping)
    expected["cpython"]["distribution_artifact"].update(
        cpython_members(expected["cpython"], read_local(CPYTHON_ARCHIVE)))
    expected["native_import_observations"] = native_import_observations(
        expected, read_local(CPYTHON_ARCHIVE), payloads)
    # Select the observed app-local bytes and future authentication mechanism,
    # never a signer, certificate or qualified dependency closure.
    observed_members = expected["cpython"]["distribution_artifact"]["runtime_members"]
    observed_members = observed_members + [row for package in expected["packages"]
                                           for row in package["native_members"]]
    imports = {(row["artifact"], row["member"]): row
               for row in expected["native_import_observations"]}
    selected = []
    for observed in sorted(observed_members, key=lambda row: (row["artifact"], row["member"])):
        row = {key: observed[key] for key in ("artifact", "member", "path", "length", "sha256")}
        native = PurePosixPath(row["path"]).suffix.lower() in NATIVE
        row.update(module=observed.get("module_basename", observed["module"]),
                   signature_binding="signed-host-resource-manifest" if native else None,
                   publisher_sha256=None)
        if native:
            row["static_imports_sha256"] = imports[(row["artifact"], row["member"])]["static_imports_sha256"]
        selected.append(row)
    cpython_runtime_bindings(expected["cpython"], selected)
    package_runtime_bindings(expected["packages"], selected)
    native_import_bindings(expected["native_import_observations"], selected)
    expected["runtime_files"] = selected
    # Reuse accepted static facts, never reopen the NuGet ZIP or qualify a
    # toolchain. load_build_lock seals these exact lists for native_build_inputs.
    receipt, receipt_bytes = read_json(NATIVE_SUPPLY_RECEIPT)
    require(hashlib.sha256(receipt_bytes).hexdigest() == NATIVE_SUPPLY_RECEIPT_SHA256,
            "NATIVE_SUPPLY_RECEIPT_PIN")
    package = receipt.get("package")
    require(package == {"filename": "python.3.12.10.nupkg", "length": 14515433,
                        "sha256": "0eb85c2dfccccf1b17352de4c397f69194035b7d37149eacc16f1147d93de3b8"},
            "NATIVE_SUPPLY_IDENTITY")
    for key, prefix, count in (("headers_artifact", "tools/include/", 214),
                               ("import_library_artifact", "tools/libs/", 1)):
        artifact = receipt.get(key)
        require(type(artifact) is dict and set(artifact) ==
                {"filename", "length", "sha256", "files"} and
                all(artifact.get(k) == v for k, v in package.items()), "NATIVE_SUPPLY_IDENTITY")
        entries = artifact["files"]
        require(type(entries) is list and len(entries) == count and
                all(type(p) is dict and set(p) == {"member", "path", "length", "sha256"}
                    for p in entries), "NATIVE_SUPPLY_MEMBER_SELECTION")
        members, paths = set(), set()
        for entry in entries:
            member, path = relative(entry["member"]), relative(entry["path"])
            require(member.startswith(prefix) and path ==
                    ("build/include/" if key == "headers_artifact" else "build/lib/") +
                    member.removeprefix(prefix), "NATIVE_SUPPLY_MEMBER_SELECTION")
            integer(entry["length"])
            digest(entry["sha256"])
            require(member.casefold() not in members and not any(
                path.casefold() == old or path.casefold().startswith(old + "/") or
                old.startswith(path.casefold() + "/") for old in paths),
                "NATIVE_SUPPLY_MEMBER_SELECTION")
            members.add(member.casefold())
            paths.add(path.casefold())
        require(entries == sorted(entries, key=lambda p: p["member"]),
                "NATIVE_SUPPLY_MEMBER_SELECTION")
        required = {"tools/include/Python.h", "tools/include/pyconfig.h", "tools/include/patchlevel.h"}
        require(required <= {p["member"] for p in entries} if key == "headers_artifact" else
                entries[0]["member"] == "tools/libs/python312.lib", "NATIVE_SUPPLY_MEMBER_SELECTION")
        expected["native_build"][key] = artifact
    expected["cpython"]["unresolved"] = (
        "Runtime bytes selected structurally; native runtime signatures, import closure "
        "and supply qualification remain UNKNOWN")
    expected["remaining_limitations"][4] = (
        "CPython runtime and observed native build supply bytes bound; native "
        "signature/import/COFF/ABI/compiler/SDK/CRT and actual Electron remain UNKNOWN")
    expected["remaining_limitations"][3] = (
        "Seven package member lists are mapped from fixed wheel bytes; native "
        "runtime signatures and full CPython/import closure remain UNKNOWN")
    expected["remaining_limitations"][7] = (
        "Fixed derivative input is connected; unresolved supply/policy/qualification "
        "still block build and launch. Historical lock and prior basis are unchanged")
    return expected


def load_build_lock():
    """Select one exact derivative; no CLI/env path or historical fallback."""
    expected = expected_build_lock()
    lock, lock_bytes = read_json(LOCK)
    require(lock_bytes == canonical(expected) + b"\n", "DERIVATIVE_LOCK_BINDING")
    return lock, lock_bytes


def configured_policy(policy, lock):
    require(policy.get("schema_version") == 1 and
            policy.get("profile") == "closed-startup/1" and
            policy.get("status") == "CONFIGURED" and
            policy.get("production_build_and_launch_authorized") is True,
            "TRUST_POLICY_UNCONFIGURED")
    require(policy.get("custodian") and policy.get("product") and policy.get("channel"),
            "TRUST_POLICY_IDENTITY")
    anchor = policy.get("tuf_root_anchor")
    require(type(anchor) is dict and set(anchor) == {"metadata_base64", "sha256", "version"},
            "TUF_ROOT_UNCONFIGURED")
    integer(anchor["version"])
    try:
        root = base64.b64decode(anchor["metadata_base64"], validate=True)
    except (ValueError, TypeError):
        raise BuildBlocked("TUF_ROOT_ENCODING") from None
    require(root and hashlib.sha256(root).hexdigest() == digest(anchor["sha256"]),
            "TUF_ROOT_HASH")
    publishers = policy.get("publisher_constraints")
    require(type(publishers) is dict and set(publishers) == {"certificate_sha256"},
            "PUBLISHERS_UNCONFIGURED")
    certs = publishers["certificate_sha256"]
    require(type(certs) is list and 1 <= len(certs) <= 32 and
            len(set(certs)) == len(certs), "PUBLISHERS_UNCONFIGURED")
    for cert in certs:
        digest(cert)
    host_signer = digest(lock.get("host_publisher_sha256"))
    require(host_signer in certs, "HOST_PUBLISHER_NOT_APPROVED")
    location = policy.get("root_location_policy")
    require(type(location) is dict and location.get("known_folder") == "LocalAppData",
            "ROOT_LOCATION_UNCONFIGURED")
    suffix = relative(location.get("relative_path"))
    require("/" in suffix, "ROOT_SUFFIX_TOO_BROAD")
    return host_signer, suffix.replace("/", "\\")


def explicit_lock(lock):
    require(lock.get("schema_version") == 1 and lock.get("profile") == "closed-startup/1",
            "LOCK_SCHEMA")
    require(lock.get("closure_review_status") == "PINNED_REVIEWED", "CLOSURE_UNREVIEWED")
    cpython = lock.get("cpython", {})
    require(re.fullmatch(r"3\.12\.[0-9]+", cpython.get("version", "")) is not None and
            cpython.get("architecture") == "win_amd64", "CPYTHON_PIN")
    require(lock.get("native_build", {}).get("review_status") == "PINNED_REVIEWED",
            "NATIVE_TOOLCHAIN_UNRESOLVED")
    for key in ("headers_artifact", "import_library_artifact"):
        pin = lock["native_build"].get(key)
        require(type(pin) is dict, "NATIVE_BUILD_INPUT_UNRESOLVED")
        pinned_bytes(INPUTS / relative(pin["filename"]), pin)
    build = lock["native_build"]
    require(build.get("compiler_version") and build.get("windows_sdk_version") and
            build.get("crt") == "MT" and
            build.get("delay_load") == ["python312.dll"], "NATIVE_BUILD_CONFIGURATION")
    native_sources = build.get("source_files")
    require(type(native_sources) is list and tuple(p.get("path") for p in native_sources) ==
            ("desktop/bootstrap/b_host_win.cc", "desktop/bootstrap/build_bootstrap.py"),
            "NATIVE_SOURCE_LIST_NOT_CLOSED")
    for pin in native_sources:
        pinned_bytes(ROOT / pin["path"], pin)
    sources = lock.get("source_files")
    require(type(sources) is list and tuple(x.get("path") for x in sources) == SOURCE_FILES,
            "SOURCE_LIST_NOT_CLOSED")
    require(type(lock.get("packages")) is list and lock["packages"], "PACKAGE_LIST_MISSING")
    require(type(lock.get("runtime_files")) is list and lock["runtime_files"],
            "RUNTIME_CLOSURE_UNRESOLVED")


def checked_zip(data):
    try:
        archive = zipfile.ZipFile(io.BytesIO(data))
        names = archive.namelist()
        require(len(names) == len(set(names)) and len(names) <= 50000, "SUPPLY_ZIP_MEMBERS")
        return archive
    except (ValueError, zipfile.BadZipFile):
        raise BuildBlocked("SUPPLY_ZIP_ENCODING") from None


def member_bytes(archive, entry):
    name = relative(entry.get("member"))
    try:
        info = archive.getinfo(name)
        require(not info.is_dir() and info.file_size <= MAX_FILE and not
                stat.S_ISLNK(info.external_attr >> 16), "SUPPLY_MEMBER_KIND")
        data = archive.read(info)
    except (KeyError, OSError, RuntimeError, zipfile.BadZipFile):
        raise BuildBlocked("SUPPLY_MEMBER_READ") from None
    require(len(data) == integer(entry.get("length"), minimum=0) and
            hashlib.sha256(data).hexdigest() == digest(entry.get("sha256")),
            "SUPPLY_MEMBER_PIN")
    return data


def package_members(packages, payloads, *, verify_declared=False):
    """Exact file coverage with archive/native separation, without extraction."""
    filenames = [relative(p.get("filename")) for p in packages]
    require(len(filenames) == len({n.casefold() for n in filenames}) and
            all("/" not in n for n in filenames) and set(payloads) == set(filenames),
            "PACKAGE_SUPPLY_SET")
    archive_names = {p.casefold() for p in SOURCE_FILES}
    native_names = set()

    def reserve(name, names):
        key = name.casefold()
        require(not any(key == old or key.startswith(old + "/") or
                        old.startswith(key + "/") for old in names),
                "PACKAGE_MEMBER_COLLISION")
        names.add(key)

    result = []
    for pin in packages:
        payload = payloads[pin["filename"]]
        require(len(payload) == integer(pin.get("length")) and
                hashlib.sha256(payload).hexdigest() == digest(pin.get("sha256")),
                "INPUT_HASH_OR_LENGTH")
        pure, native = [], []
        with checked_zip(payload) as archive:
            require(sum(i.file_size for i in archive.infolist()) <= MAX_ARCHIVE,
                    "PACKAGE_EXPANDED_BOUND")
            for info in sorted(archive.infolist(), key=lambda i: i.filename):
                require(info.orig_filename == info.filename, "RELATIVE_PATH")
                require(not info.is_dir() and stat.S_IFMT(info.external_attr >> 16) in
                        (0, stat.S_IFREG)
                        and not info.flag_bits & 1, "PACKAGE_MEMBER_KIND")
                name = relative(info.filename)
                require(not any(p.endswith(".data") for p in PurePosixPath(name).parts),
                        "WHEEL_RELOCATION_UNRESOLVED")
                suffix = PurePosixPath(name).suffix.lower()
                require(suffix not in {".pth", ".pyc", ".so", ".dylib"}, "PACKAGE_MEMBER_KIND")
                require(info.file_size <= MAX_FILE, "PACKAGE_MEMBER_BOUND")
                try:
                    data = archive.read(info)
                except (OSError, RuntimeError, zipfile.BadZipFile):
                    raise BuildBlocked("SUPPLY_MEMBER_READ") from None
                require(len(data) == info.file_size, "SUPPLY_MEMBER_PIN")
                require(suffix in NATIVE or not data.startswith((b"MZ", b"\x7fELF")),
                        "PACKAGE_NATIVE_MEMBER_KIND")
                row = {"member": name, "length": len(data),
                       "sha256": hashlib.sha256(data).hexdigest()}
                if suffix in NATIVE:
                    path = "runtime/" + name
                    reserve(path, native_names)
                    module = pin.get("native_module") if suffix == ".pyd" else None
                    observed = ".".join((*PurePosixPath(name).parts[:-1],
                                         PurePosixPath(name).name.split(".")[0]))
                    module = module if module == observed else None
                    row.update(artifact=pin["filename"], path=path, module=module,
                               signature_binding=None, publisher_sha256=None)
                    native.append(row)
                else:
                    reserve(name, archive_names)
                    row["archive_path"] = name
                    pure.append(row)
        mapping = {"archive_members": pure, "native_members": native}
        if verify_declared:
            require(all(pin.get(k) == v for k, v in mapping.items()),
                    "PACKAGE_MAPPING_BINDING")
        result.append(mapping)
    return result


def package_runtime_bindings(packages, runtime_files):
    """Observing native bytes never authorizes a runtime/signature selection."""
    for package in packages:
        for observed in package["native_members"]:
            require(type(runtime_files) is list and all(type(p) is dict for p in runtime_files),
                    "PACKAGE_NATIVE_RUNTIME_UNRESOLVED")
            keys = ("artifact", "member", "path", "sha256", "length", "module")
            selected = [p for p in runtime_files if all(p.get(k) == observed[k] for k in keys)]
            require(len(selected) == 1 and selected[0].get("signature_binding") in
                    ("authenticode", "signed-host-resource-manifest"),
                    "PACKAGE_NATIVE_RUNTIME_UNRESOLVED")


def cpython_members(cpython, payload, *, verify_declared=False):
    """Observe outer/runtime and nested stdlib bytes, never extract or import."""
    pin = cpython["distribution_artifact"]
    outer, = package_members([pin], {pin["filename"]: payload})
    runtime, excluded, stdlib_rows = [], [], []
    stdlib_name = relative(cpython["stdlib_zip_path"]).removeprefix("runtime/")
    for source in sorted(outer["archive_members"] + outer["native_members"],
                         key=lambda p: p["member"]):
        name = source["member"]
        suffix = PurePosixPath(name).suffix.lower()
        row = {k: source[k] for k in ("member", "length", "sha256")}
        row.update(artifact=pin["filename"], module=None,
                   signature_binding=None, publisher_sha256=None)
        if suffix in {".exe", "._pth", ".cat"} or name in {"sitecustomize.py", "usercustomize.py"}:
            row.update(kind={".exe": "EXECUTABLE", "._pth": "STARTUP_CONFIG",
                             ".cat": "CATALOG"}.get(suffix, "STARTUP_CONFIG"),
                       path=None, allowed_use="OBSERVATION_ONLY")
            excluded.append(row)
            continue
        kind = "STDLIB_ZIP" if name == stdlib_name else {
            ".dll": "DLL", ".pyd": "PYD", ".txt": "DATA"}.get(suffix)
        if kind is None:
            row.update(kind="UNKNOWN", path=None, allowed_use="OBSERVATION_ONLY")
            excluded.append(row)
            continue
        row.update(kind=kind, path="runtime/" + name)
        if kind == "PYD":
            row["module_basename"] = PurePosixPath(name).stem  # Observation, not an import selection.
        runtime.append(row)
    paths = {p["path"] for p in runtime}
    require(cpython["dll_path"] in paths and cpython["stdlib_zip_path"] in paths,
            "CPYTHON_REQUIRED_MEMBER_MISSING")
    with checked_zip(payload) as archive:
        source = next(p for p in runtime if p["kind"] == "STDLIB_ZIP")
        inner = member_bytes(archive, source)
    with checked_zip(inner) as archive:
        require(sum(i.file_size for i in archive.infolist()) <= MAX_ARCHIVE,
                "CPYTHON_STDLIB_BOUND")
        seen = set()
        for info in sorted(archive.infolist(), key=lambda i: i.filename):
            require(info.orig_filename == info.filename, "RELATIVE_PATH")
            require(not info.is_dir() and stat.S_IFMT(info.external_attr >> 16) in
                    (0, stat.S_IFREG) and not info.flag_bits & 1, "CPYTHON_STDLIB_KIND")
            name = relative(info.filename)
            key = name.casefold()
            require(not any(key == p or key.startswith(p + "/") or
                            p.startswith(key + "/") for p in seen), "CPYTHON_STDLIB_COLLISION")
            seen.add(key)
            suffix = PurePosixPath(name).suffix.lower()
            require(suffix not in NATIVE | {".pth", "._pth", ".so", ".dylib"} and
                    PurePosixPath(name).name not in {"sitecustomize.py", "sitecustomize.pyc",
                                                     "usercustomize.py", "usercustomize.pyc"},
                    "CPYTHON_STDLIB_KIND")
            require(info.file_size <= MAX_FILE, "CPYTHON_STDLIB_BOUND")
            try:
                data = archive.read(info)
            except (OSError, RuntimeError, zipfile.BadZipFile):
                raise BuildBlocked("SUPPLY_MEMBER_READ") from None
            require(len(data) == info.file_size and not data.startswith((b"MZ", b"\x7fELF")),
                    "CPYTHON_STDLIB_KIND")
            stdlib_rows.append({"member": name, "length": len(data),
                                "sha256": hashlib.sha256(data).hexdigest()})
    require(bool(stdlib_rows), "CPYTHON_STDLIB_UNRESOLVED")
    mapping = {"archive_members": [], "runtime_members": runtime,
               "excluded_members": excluded, "stdlib_members": stdlib_rows}
    if verify_declared:
        require(all(pin.get(k) == v for k, v in mapping.items()), "CPYTHON_MEMBER_BINDING")
    return mapping


def cpython_runtime_bindings(cpython, runtime_files):
    pin = cpython["distribution_artifact"]
    require(type(runtime_files) is list and all(type(p) is dict for p in runtime_files),
            "CPYTHON_RUNTIME_SELECTION_UNRESOLVED")
    # Other artifacts contribute only native wheel members in this profile.
    # Their exact identities are checked by the package and import bindings.
    require(all(p.get("artifact") == pin["filename"] or
                type(p.get("path")) is str and PurePosixPath(p["path"]).suffix.lower() in NATIVE
                for p in runtime_files), "CPYTHON_UNOBSERVED_RUNTIME_SELECTION")
    excluded = {p["member"] for p in pin["excluded_members"]}
    require(not any(p.get("artifact") == pin["filename"] and p.get("member") in excluded
                    for p in runtime_files), "CPYTHON_EXCLUDED_MEMBER_SELECTION")
    allowed = {p["member"] for p in pin["runtime_members"]}
    require(all(p.get("artifact") != pin["filename"] or p.get("member") in allowed
                for p in runtime_files), "CPYTHON_UNOBSERVED_RUNTIME_SELECTION")
    selected_rows = [p for p in runtime_files if p.get("artifact") == pin["filename"]]
    require(len(selected_rows) == len(pin["runtime_members"]),
            "CPYTHON_RUNTIME_SELECTION_UNRESOLVED")
    for observed in pin["runtime_members"]:
        keys = ("artifact", "member", "path", "sha256", "length")
        selected = [p for p in selected_rows if all(p.get(k) == observed[k] for k in keys)]
        require(len(selected) == 1, "CPYTHON_RUNTIME_SELECTION_UNRESOLVED")
        if observed["kind"] in {"DLL", "PYD"}:
            require(selected[0].get("signature_binding") in
                    ("authenticode", "signed-host-resource-manifest"),
                    "CPYTHON_NATIVE_RUNTIME_UNRESOLVED")
        if observed["kind"] == "PYD":
            require(selected[0].get("module") == observed["module_basename"],
                    "CPYTHON_IMPORT_SELECTION_UNRESOLVED")


def pe_imports(data):
    """Bounded AMD64 PE32+ import/delay-import bytes, not image qualification.

    No mapping/loading/export/API-set/OS resolution. Unsupported PE variants
    fail closed. All file reads stay in headers or one file-backed section.
    """
    limits = {"file": MAX_FILE, "header_offset": 1 << 20, "sections": 96,
              "directory_bytes": 1 << 20, "dlls_per_kind": 512,
              "symbols_per_dll": 8192, "symbols_total": 65536,
              "dll_name_bytes": 240, "symbol_name_bytes": 4096}
    require(type(data) is bytes and 64 <= len(data) <= limits["file"], "PE_FILE_BOUND")

    def unpack(fmt, offset):
        size = struct.calcsize(fmt)
        require(0 <= offset <= len(data) - size, "PE_FILE_RANGE")
        return struct.unpack_from(fmt, data, offset)

    require(data[:2] == b"MZ", "PE_DOS_SIGNATURE")
    pe, = unpack("<I", 60)
    require(64 <= pe <= limits["header_offset"], "PE_HEADER_BOUND")
    require(data[pe:pe + 4] == b"PE\0\0", "PE_SIGNATURE")
    machine, count, _, _, _, optional_size, flags = unpack("<HHIIIHH", pe + 4)
    require(machine == 0x8664 and flags & 2, "PE_FORMAT_UNSUPPORTED")
    require(1 <= count <= limits["sections"] and 112 <= optional_size <= 512,
            "PE_HEADER_BOUND")
    optional = pe + 24
    require(optional + optional_size <= len(data), "PE_FILE_RANGE")
    magic, = unpack("<H", optional)
    require(magic == 0x20B, "PE_FORMAT_UNSUPPORTED")
    image_base, = unpack("<Q", optional + 24)
    image_size, headers = unpack("<II", optional + 56)
    directories, = unpack("<I", optional + 108)
    require(directories <= 16 and 112 + directories * 8 <= optional_size,
            "PE_DIRECTORY_BOUND")
    table = optional + optional_size
    require(table + count * 40 <= headers <= len(data) and
            headers < image_size <= (1 << 30), "PE_HEADER_BOUND")
    sections, virtual_ranges, raw_ranges = [], [], []
    for index in range(count):
        virtual_size, va, raw_size, raw = unpack("<IIII", table + index * 40 + 8)
        span = max(virtual_size, raw_size)
        require(va >= headers and va + span <= image_size, "PE_SECTION_RANGE")
        if span:
            require(not any(va < end and start < va + span for start, end in virtual_ranges),
                    "PE_SECTION_OVERLAP")
            virtual_ranges.append((va, va + span))
        if raw_size:
            require(raw >= headers and raw + raw_size <= len(data), "PE_SECTION_RANGE")
            require(not any(raw < end and start < raw + raw_size for start, end in raw_ranges),
                    "PE_SECTION_OVERLAP")
            raw_ranges.append((raw, raw + raw_size))
        sections.append((va, span, raw, raw_size))

    def locate(rva, size, *, backed=True):
        require(0 < rva and 0 < size <= MAX_FILE and rva + size <= image_size,
                "PE_RVA_RANGE")
        if rva < headers:
            require(rva + size <= headers, "PE_RVA_RANGE")
            return rva, headers - rva
        matching = [s for s in sections if s[0] <= rva and rva + size <= s[0] + s[1]]
        require(len(matching) == 1, "PE_RVA_RANGE")
        va, _, raw, raw_size = matching[0]
        delta = rva - va
        if backed:
            require(delta + size <= raw_size, "PE_RVA_UNBACKED")
        return raw + delta, max(0, raw_size - delta)

    def at(rva, fmt):
        offset, _ = locate(rva, struct.calcsize(fmt))
        return unpack(fmt, offset)

    def string(rva, maximum, *, dll=False):
        offset, available = locate(rva, 1)
        end = data.find(b"\0", offset, offset + min(available, maximum + 1))
        require(end > offset, "PE_STRING_TERMINATOR")
        raw = data[offset:end]
        require(all(33 <= c <= 126 for c in raw), "PE_STRING_ENCODING")
        value = raw.decode("ascii")
        if dll:
            require(re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.-]*\.dll", value, re.I | re.ASCII)
                    is not None, "PE_DLL_NAME_UNSUPPORTED")
            relative(value)
        return value

    total_symbols = 0

    def thunks(lookup, iat):
        nonlocal total_symbols
        symbols, seen = [], set()
        for index in range(limits["symbols_per_dll"] + 1):
            value, = at(lookup + index * 8, "<Q")
            if value == 0:
                break
            require(index < limits["symbols_per_dll"], "PE_THUNK_TERMINATOR")
            total_symbols += 1
            require(total_symbols <= limits["symbols_total"], "PE_IMPORT_BOUND")
            if value & (1 << 63):
                require(value & 0x7FFFFFFFFFFF0000 == 0, "PE_ORDINAL_BITS")
                row = {"ordinal": value & 0xFFFF}
                key = ("ordinal", row["ordinal"])
            else:
                require(value < (1 << 32), "PE_BOUND_IMPORT_UNSUPPORTED")
                hint, = at(value, "<H")
                name = string(value + 2, limits["symbol_name_bytes"])
                row, key = {"name": name, "hint": hint}, ("name", name)
            require(key not in seen, "PE_DUPLICATE_IMPORT")
            seen.add(key)
            symbols.append(row)
        else:
            raise BuildBlocked("PE_THUNK_TERMINATOR")
        offset, _ = locate(iat, (len(symbols) + 1) * 8)
        values = unpack("<" + "Q" * (len(symbols) + 1), offset)
        require(all(values[:-1]) and values[-1] == 0, "PE_IAT_TERMINATOR")
        return symbols

    spans = []

    def descriptors(directory, delayed):
        if directory >= directories:
            return []
        rva, size = unpack("<II", optional + 112 + directory * 8)
        if rva == size == 0:
            return []
        width = 32 if delayed else 20
        require(rva > 0 and width <= size <= limits["directory_bytes"], "PE_DIRECTORY_BOUND")
        locate(rva, size)
        require(not any(rva < end and start < rva + size for start, end in spans),
                "PE_DIRECTORY_OVERLAP")
        spans.append((rva, rva + size))
        result, seen, ended = [], set(), False
        for index in range(min(size // width, limits["dlls_per_kind"] + 1)):
            fields = at(rva + index * width, "<" + "I" * (width // 4))
            if not any(fields):
                ended = True
                break
            require(index < limits["dlls_per_kind"], "PE_DESCRIPTOR_BOUND")
            if delayed:
                attributes, name, handle, iat, lookup, bound, unload, stamp = fields
                require(attributes == 1, "PE_DELAY_FORMAT_UNSUPPORTED")
                require(handle > 0 and lookup > 0, "PE_DELAY_DESCRIPTOR")
                locate(handle, 8, backed=False)  # May be virtual zero-fill; never dereference.
            else:
                lookup, stamp, _, name, iat = fields
                require(lookup > 0 or stamp == 0, "PE_BOUND_IMPORT_UNSUPPORTED")
                lookup = lookup or iat
            require(name > 0 and iat > 0 and lookup > 0, "PE_IMPORT_DESCRIPTOR")
            dll = string(name, limits["dll_name_bytes"], dll=True)
            require(dll.casefold() not in seen, "PE_DUPLICATE_DLL")
            seen.add(dll.casefold())
            symbols = thunks(lookup, iat)
            if delayed:
                for extra, is_bound in ((bound, True), (unload, False)):
                    if extra:
                        offset, _ = locate(extra, (len(symbols) + 1) * 8)
                        values = unpack("<" + "Q" * (len(symbols) + 1), offset)
                        # An unbound delay descriptor may reserve an all-zero
                        # bound IAT. Its zero timestamp does not describe resolved
                        # addresses; lookup symbols still come only from INT.
                        if is_bound and stamp == 0:
                            require(not any(values), "PE_DELAY_BOUND_TABLE")
                        else:
                            require(all(values[:-1]) and values[-1] == 0,
                                    "PE_IAT_TERMINATOR")
            result.append({"dll": dll, "symbols": symbols,
                           "api_set_name": dll.lower().startswith(("api-ms-", "ext-ms-")),
                           "resolution": "UNKNOWN"})
        require(ended, "PE_DESCRIPTOR_TERMINATOR")
        return result

    normal = descriptors(1, False)
    delay = descriptors(13, True)
    return {"reader_profile": "amd64-pe32plus-static-imports/v1", "image_base": image_base,
            "normal_imports": normal, "delay_imports": delay, "limits": limits,
            "dynamic_load_library": "UNKNOWN", "api_set_mapping": "UNKNOWN",
            "os_target": "UNKNOWN", "forwarded_exports": "UNKNOWN",
            "closure_qualification": "UNKNOWN"}


def native_import_observations(lock, cpython_payload, package_payloads):
    """Static table metadata bound to exact ZIP member bytes; no resolution."""
    cp = lock["cpython"]["distribution_artifact"]
    pins = {p["filename"]: p for p in [cp, *lock["packages"]]}
    payloads = {cp["filename"]: cpython_payload, **package_payloads}
    require(len(pins) == len(lock["packages"]) + 1 and set(pins) == set(payloads),
            "NATIVE_IMPORT_SUPPLY_SET")
    for name, pin in pins.items():
        require(len(payloads[name]) == integer(pin["length"]) and
                hashlib.sha256(payloads[name]).hexdigest() == digest(pin["sha256"]),
                "INPUT_HASH_OR_LENGTH")
    rows = [p for p in cp["runtime_members"] if p["kind"] in {"DLL", "PYD"}]
    rows += [p for package in lock["packages"] for p in package["native_members"]]
    result, seen, paths = [], set(), set()
    for row in sorted(rows, key=lambda p: (p["artifact"], p["member"])):
        key = (row["artifact"], row["member"])
        path = relative(row["path"])
        require(key not in seen and path.casefold() not in paths, "NATIVE_IMPORT_COLLISION")
        seen.add(key)
        paths.add(path.casefold())
        with checked_zip(payloads[row["artifact"]]) as archive:
            imports = pe_imports(member_bytes(archive, row))
        result.append({**{k: row[k] for k in ("artifact", "member", "path", "length", "sha256")},
                       "imports": imports,
                       "static_imports_sha256": hashlib.sha256(canonical(imports)).hexdigest()})
    return result


def native_import_bindings(observations, runtime_files):
    require(type(runtime_files) is list and all(type(p) is dict and
            type(p.get("path")) is str for p in runtime_files), "NATIVE_IMPORT_SELECTION_UNRESOLVED")
    paths, modules, dlls = set(), set(), set()
    for row in runtime_files:
        path = relative(row["path"])
        native = PurePosixPath(path).suffix.lower() in NATIVE
        keys = {"artifact", "member", "path", "length", "sha256", "module",
                "signature_binding", "publisher_sha256"}
        require(set(row) == keys | ({"static_imports_sha256"} if native else set()),
                "RUNTIME_SELECTION_SCHEMA")
        relative(row["artifact"])
        relative(row["member"])
        integer(row["length"], minimum=0)
        digest(row["sha256"])
        key = path.casefold()
        require(path.startswith("runtime/") and not any(
            key == old or key.startswith(old + "/") or old.startswith(key + "/")
            for old in paths), "RUNTIME_SELECTION_COLLISION")
        paths.add(key)
        require(row["publisher_sha256"] is None and row["signature_binding"] ==
                ("signed-host-resource-manifest" if native else None),
                "RUNTIME_SELECTION_SIGNATURE")
        module = row["module"]
        if native and path.lower().endswith(".pyd"):
            require(type(module) is str and re.fullmatch(
                r"[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)*", module, re.ASCII)
                is not None, "RUNTIME_SELECTION_MODULE")
            require(module.casefold() not in modules, "RUNTIME_SELECTION_COLLISION")
            modules.add(module.casefold())
        else:
            require(module is None, "RUNTIME_SELECTION_MODULE")
        if path.lower().endswith(".dll"):
            name = PurePosixPath(path).name.casefold()
            require(name not in dlls, "RUNTIME_SELECTION_COLLISION")
            dlls.add(name)
    native = [p for p in runtime_files if PurePosixPath(p["path"]).suffix.lower() in NATIVE]
    require(len(native) == len(observations), "NATIVE_IMPORT_SELECTION_UNRESOLVED")
    for observed in observations:
        keys = ("artifact", "member", "path", "length", "sha256")
        selected = [p for p in native if all(p.get(k) == observed[k] for k in keys)]
        require(len(selected) == 1 and selected[0].get("static_imports_sha256") ==
                hashlib.sha256(canonical(observed["imports"])).hexdigest(),
                "NATIVE_IMPORT_SELECTION_UNRESOLVED")


def collect(lock, policy):
    cpython_pin = lock["cpython"]["distribution_artifact"]
    cpython_members(lock["cpython"], pinned_bytes(INPUTS / relative(cpython_pin["filename"]),
                                               cpython_pin), verify_declared=True)
    cpython_runtime_bindings(lock["cpython"], lock["runtime_files"])
    package_payloads = {p["filename"]: pinned_bytes(INPUTS / relative(p["filename"]), p)
                        for p in lock["packages"]}
    package_members(lock["packages"], package_payloads, verify_declared=True)
    package_runtime_bindings(lock["packages"], lock["runtime_files"])
    observed = native_import_observations(lock, pinned_bytes(
        INPUTS / relative(cpython_pin["filename"]), cpython_pin), package_payloads)
    require(lock.get("native_import_observations") == observed, "NATIVE_IMPORT_METADATA_BINDING")
    native_import_bindings(observed, lock["runtime_files"])
    members = {}
    runtime = {}
    def add_archive(name, data):
        name = relative(name)
        require(name not in members and name.casefold() not in {n.casefold() for n in members},
                "ARCHIVE_MEMBER_COLLISION")
        require(not name.endswith((".pyc", ".pth")) and
                PurePosixPath(name).suffix.lower() not in NATIVE, "ARCHIVE_MEMBER_KIND")
        members[name] = data
    for pin in lock["source_files"]:
        add_archive(pin["path"], pinned_bytes(ROOT / pin["path"], pin))
    artifacts = {}
    supplies = [lock["cpython"]["distribution_artifact"], *lock["packages"]]
    for pin in supplies:
        filename = relative(pin.get("filename"))
        require("/" not in filename and filename not in artifacts, "SUPPLY_ARTIFACT_NAME")
        artifacts[filename] = checked_zip(pinned_bytes(INPUTS / filename, pin))
        entries = pin.get("archive_members")
        require(type(entries) is list, "PACKAGE_MEMBER_LIST_UNRESOLVED")
        for entry in entries:
            require(type(entry) is dict, "PACKAGE_MEMBER_SCHEMA")
            add_archive(entry.get("archive_path"), member_bytes(artifacts[filename], entry))
    certs = policy["publisher_constraints"]["certificate_sha256"]
    for entry in lock["runtime_files"]:
        path = relative(entry.get("path"))
        require(path.startswith("runtime/") and path not in runtime and
                path.casefold() not in {n.casefold() for n in runtime}, "RUNTIME_PATH")
        supply = entry.get("artifact")
        require(supply in artifacts, "RUNTIME_SUPPLY")
        data = member_bytes(artifacts[supply], entry)
        native = PurePosixPath(path).suffix.lower() in NATIVE
        if native:
            signature = entry.get("signature_binding")
            require(signature in ("authenticode", "signed-host-resource-manifest"),
                    "RUNTIME_SIGNATURE_BINDING")
            if signature == "authenticode":
                require(digest(entry.get("publisher_sha256")) in certs, "RUNTIME_PUBLISHER_PIN")
            else:
                # An unsigned supply PYD is authenticated by its SHA256 in the
                # Authenticode-signed host resource manifest, never a fake
                # leaf-certificate claim for an unsigned wheel member.
                require(entry.get("publisher_sha256") is None, "MANIFEST_SIGNER_BINDING")
        else:
            require(entry.get("publisher_sha256") is None, "NON_PE_PUBLISHER")
        module = entry.get("module")
        if module is not None:
            require(native and path.endswith(".pyd") and
                    re.fullmatch(r"[A-Za-z_][A-Za-z0-9_.]*", module) is not None,
                    "EXTENSION_MODULE")
        runtime[path] = (entry, data)
    expected = {lock["cpython"].get("dll_path"), lock["cpython"].get("stdlib_zip_path")}
    require(None not in expected and expected <= set(runtime), "CPYTHON_RUNTIME_CLOSURE")
    dll_names = [PurePosixPath(p).name.casefold() for p in runtime if p.lower().endswith(".dll")]
    require(len(dll_names) == len(set(dll_names)), "AMBIGUOUS_DLL_SEARCH_CLOSURE")
    for path in runtime:
        require(not any(PurePosixPath(path).is_relative_to(PurePosixPath(other))
                        for other in runtime if other != path), "RUNTIME_FILE_DIRECTORY_COLLISION")
    # All packaged runtime bytes have an explicit per-file pin. No extractall,
    # wildcard, package discovery, installed site-packages or wheel execution.
    for archive in artifacts.values():
        archive.close()
    return members, runtime


def code_archive(members):
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w", compression=zipfile.ZIP_STORED,
                         strict_timestamps=True) as archive:
        for name in sorted(members):
            entry = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            entry.create_system = 0
            entry.external_attr = 0
            archive.writestr(entry, members[name])
    result = stream.getvalue()
    require(0 < len(result) <= MAX_ARCHIVE, "CODE_ARCHIVE_BOUND")
    return result


def native_build_inputs(lock):
    """Stage only explicitly pinned headers/import library; never a toolchain install."""
    outputs = {}
    for key, prefix in (("headers_artifact", "build/include/"),
                        ("import_library_artifact", "build/lib/")):
        pin = lock["native_build"][key]
        entries = pin.get("files")
        require(type(entries) is list and entries, "NATIVE_BUILD_MEMBER_LIST_UNRESOLVED")
        archive = checked_zip(pinned_bytes(INPUTS / relative(pin["filename"]), pin))
        try:
            for entry in entries:
                path = relative(entry.get("path"))
                require(path.startswith(prefix) and path not in outputs,
                        "NATIVE_BUILD_MEMBER_PATH")
                outputs[path] = member_bytes(archive, entry)
        finally:
            archive.close()
    require("build/include/Python.h" in outputs and "build/lib/python312.lib" in outputs,
            "NATIVE_BUILD_REQUIRED_INPUTS")
    return outputs


def cpp(value):
    require(type(value) is str and value.isascii(), "CPP_ASCII")
    return json.dumps(value, ensure_ascii=True)


def compile_only_declarations():
    """Synthetic extent1 type probes only: no storage, values or trust data."""
    lines = ["// Diagnostic declarations only; never a production manifest.\n#pragma once\n",
             "#if !defined(QA_B_COMPILE_ONLY) || QA_B_COMPILE_ONLY != 1\n",
             "#error Diagnostic_contract_requires_QA_B_COMPILE_ONLY_1\n#endif\n",
             "#include <cstdint>\nnamespace qa_b_compile_only {\n"]
    lines.extend(row + "\n" for row in MANIFEST_STRUCTS)
    for kind, names in (
        ("bool", ("policy_configured", "provisioning_authorized", "namespace_qualified")),
        ("unsigned", ("bootstrap_version",)),
        ("std::uint64_t", ("namespace_os_build", "namespace_filesystem_flags",
                          "namespace_volume_serial")),
    ):
        lines.extend(f"extern const {kind} {name};\n" for name in names)
    for name in ("archive_sha256", "policy_sha256", "manifest_sha256", "python_dll",
                 "python_version", "python_home", "stdlib_zip", "host_filename",
                 "root_suffix", "seed_target", "seed_bundle_relative",
                 "namespace_recipe_sha256", "namespace_ntdll_sha256"):
        lines.append(f"extern const char {name}[];\n")
    lines.append("// Synthetic type-probe extent1; no element values or real counts.\n")
    for kind, name in (("char* const", "host_publishers"), ("File", "files"),
                       ("Extension", "extensions"), ("char* const", "dll_directories"),
                       ("DirectoryEntry", "directory_entries")):
        lines.append(f"extern const {kind} {name}[1];\n")
    lines.append("}\n")
    return "".join(lines).encode("ascii")


def prepare_compile_only_declarations():
    """Write exactly two new diagnostic files; never call production prepare."""
    base = ROOT / COMPILE_ONLY_RELATIVE
    target = COMPILE_ONLY_OUTPUT
    require(target == base / "declarations-1" and base.is_absolute(),
            "COMPILE_ONLY_FIXED_OUTPUT")
    # lstat also checks dangling links. This bounded authoring check is not a
    # qualified Windows namespace lifetime lease or an atomic parent seal.
    for part in (target, *target.parents):
        try:
            info = part.lstat()
        except FileNotFoundError:
            continue
        require(not stat.S_ISLNK(info.st_mode) and not
                getattr(info, "st_file_attributes", 0) & 0x400, "COMPILE_ONLY_REPARSE")
    require(base.is_dir() and not target.exists(), "COMPILE_ONLY_OUTPUT_EXISTS_OR_PARENT")
    # Source-only binding: do not load policy, supply, runtime or qualification.
    lock, raw = read_json(LOCK)
    require(raw == canonical(lock) + b"\n", "DERIVATIVE_LOCK_BINDING")
    sources = lock["native_build"]["source_files"]
    require(type(sources) is list and tuple(p["path"] for p in sources) ==
            (COMPILE_ONLY_B_PIN["path"], "desktop/bootstrap/build_bootstrap.py") and
            sources[0] == COMPILE_ONLY_B_PIN, "COMPILE_ONLY_SOURCE_BINDING")
    for pin in sources:
        require(set(pin) == {"path", "length", "sha256"}, "COMPILE_ONLY_SOURCE_BINDING")
        pinned_bytes(ROOT / pin["path"], pin)
    header = compile_only_declarations()
    receipt = canonical({"schema_version": 1, "scope": "SYNTHETIC_DECLARATIONS_ONLY",
                         "source_files": sources, "header": {"path": "qa_b_compile_contract.hpp",
                         "length": len(header), "sha256": hashlib.sha256(header).hexdigest()},
                         "synthetic_range_extent": 1, "definitions": 0,
                         "production_inputs": False, "qualification": "NOT_ESTABLISHED"}) + b"\n"
    outputs = (("qa_b_compile_contract.hpp", header, 65536),
               ("diagnostic-receipt.json", receipt, 32768))
    require(all(0 < len(data) <= bound for _, data, bound in outputs), "COMPILE_ONLY_BOUND")
    # Exclusive directory + exclusive files: collisions/partial outputs remain
    # preserved; never overwrite, clean up, reuse or promote into product roots.
    target.mkdir(exist_ok=False)
    no_reparse(target)
    for name, data, _ in outputs:
        path = target / name
        no_reparse(path)
        with path.open("xb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())


def output_file(name, data):
    path = OUT / relative(name)
    no_reparse(path)
    require(path.resolve().is_relative_to(OUT.resolve()), "OUTPUT_BOUNDARY")
    path.parent.mkdir(parents=True, exist_ok=True)
    # Generated files belong to this action. Existing source/policy is never
    # replaced; no cleanup/deletion is performed, even after build failure.
    with path.open("wb") as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())


def namespace_inputs(lock, manifest, policy):
    """Seal reviewed support evidence, not an inferred FlushFileBuffers guarantee.

    Parent owns new derivative pins. An absent qualification is represented in
    generated constants and makes native require_support HOLD before mutation.
    The build binding excludes this qualification's own digest to avoid a hash
    cycle, but includes native/source/archive/policy/runtime/toolchain inputs.
    """
    build = lock["native_build"]
    fresh = lock.get("fresh_provision")
    selector, bundle = "", ""
    if fresh is not None:
        require(type(fresh) is dict and set(fresh) == {"seed_target", "seed_bundle_relative"},
                "FRESH_SELECTOR_SCHEMA")
        selector = relative(fresh["seed_target"])
        bundle = relative(fresh["seed_bundle_relative"])
        require(not bundle.startswith(("runtime/", "build/")), "FRESH_BUNDLE_LOCATION")
    # The normal-current gate also checks the same signed producer seed; a
    # selector is required for every production host, not only --provision.
    require(bool(selector and bundle), "SEALED_SEED_SELECTOR_UNCONFIGURED")
    binding = hashlib.sha256(canonical({
        "source_files": build["source_files"], "archive_sha256": manifest["archive_sha256"],
        "policy_sha256": manifest["policy_sha256"], "files": manifest["files"],
        "cpython": lock["cpython"]["version"], "compiler": build["compiler_version"],
        "sdk": build["windows_sdk_version"], "crt": build["crt"],
        "headers": build["headers_artifact"]["sha256"],
        "import_library": build["import_library_artifact"]["sha256"],
        "fresh_provision": fresh,
    })).hexdigest()
    selected = lock.get("namespace_durability_qualification")
    result = {"build_binding_sha256": binding, "seed_target": selector,
              "seed_bundle_relative": bundle, "recipe": None, "recipe_bytes": None}
    if selected is None:
        return result
    require(type(selected) is dict and set(selected) == {"recipe_artifact", "evidence_artifact"},
            "NAMESPACE_QUALIFICATION_INPUTS")
    recipe_pin, evidence_pin = selected["recipe_artifact"], selected["evidence_artifact"]
    raw = pinned_bytes(INPUTS / relative(recipe_pin["filename"]), recipe_pin)
    require(len(raw) <= 65536, "NAMESPACE_RECIPE_BOUND")
    try:
        recipe = json.loads(raw.decode("utf-8", "strict"), object_pairs_hook=pairs)
    except (ValueError, UnicodeError):
        raise BuildBlocked("NAMESPACE_RECIPE_ENCODING") from None
    keys = {"schema_version", "recipe_id", "qualification_status", "build_binding_sha256",
            "qualification_evidence_sha256", "documentation_url", "api_flags", "file_access_mask",
            "directory_access_mask", "os_major", "os_minor", "os_build", "ntdll_sha256",
            "filesystem_name", "filesystem_flags", "volume_serial", "ancestor_lease", "barrier_order"}
    require(type(recipe) is dict and set(recipe) == keys, "NAMESPACE_RECIPE_SCHEMA")
    require(recipe["schema_version"] == 1 and type(recipe["schema_version"]) is int and
            recipe["recipe_id"] == "ntfs-directory-ntflushbuffersfileex/v1" and
            recipe["qualification_status"] == "REVIEWED_QUALIFIED" and
            recipe["build_binding_sha256"] == binding,
            "NAMESPACE_RECIPE_NOT_FOR_THIS_BUILD")
    evidence = pinned_bytes(INPUTS / relative(evidence_pin["filename"]), evidence_pin)
    require(hashlib.sha256(evidence).hexdigest() == digest(recipe["qualification_evidence_sha256"]),
            "NAMESPACE_QUALIFICATION_EVIDENCE")
    require(recipe["documentation_url"] ==
            "https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/ntifs/nf-ntifs-ntflushbuffersfileex" and
            type(recipe["api_flags"]) is int and recipe["api_flags"] == 0 and
            recipe["file_access_mask"] == 0x100083 and
            recipe["directory_access_mask"] == 0x100187 and
            type(recipe["os_major"]) is int and recipe["os_major"] == 10 and
            type(recipe["os_minor"]) is int and recipe["os_minor"] == 0 and
            type(recipe["os_build"]) is int and recipe["os_build"] >= 22000 and
            recipe["filesystem_name"] == "NTFS" and
            recipe["ancestor_lease"] == "deny-write-delete-open-reparse/1" and
            recipe["barrier_order"] == "files-bottom-up-directories-readback",
            "NAMESPACE_RECIPE_UNSUPPORTED")
    for key in ("filesystem_flags", "volume_serial"):
        require(type(recipe[key]) is int and 0 <= recipe[key] < (1 << (32 if key == "filesystem_flags" else 64)),
                "NAMESPACE_RECIPE_INTEGER")
    require(recipe["filesystem_flags"] & 8, "NAMESPACE_REQUIRES_PERSISTENT_ACLS")
    digest(recipe["ntdll_sha256"])
    result.update(recipe=recipe, recipe_bytes=raw)
    return result


def prepare():
    policy, policy_bytes = read_json(POLICY)
    lock, lock_bytes = load_build_lock()
    signer, root_suffix = configured_policy(policy, lock)  # fail before output
    explicit_lock(lock)
    members, runtime = collect(lock, policy)
    native_inputs = native_build_inputs(lock)
    archive = code_archive(members)
    rows = []
    for path, (entry, data) in sorted(runtime.items()):
        rows.append({"path": path, "sha256": hashlib.sha256(data).hexdigest(),
                     "length": len(data), "publisher_sha256": entry.get("publisher_sha256"),
                     "module": entry.get("module")})
    manifest = {
        "schema_version": 1, "profile": "closed-startup/1",
        "bootstrap_version": integer(lock.get("bootstrap_version")),
        "host_filename": relative(lock.get("host_filename")),
        "archive_sha256": hashlib.sha256(archive).hexdigest(),
        "policy_sha256": hashlib.sha256(policy_bytes).hexdigest(),
        "verification_lock_sha256": hashlib.sha256(lock_bytes).hexdigest(),
        "source_files": [{"path": n, "sha256": hashlib.sha256(members[n]).hexdigest()}
                         for n in SOURCE_FILES],
        "archive_members": sorted(members), "files": rows,
        "host_publisher_sha256": signer,
    }
    namespace = namespace_inputs(lock, manifest, policy)
    recipe = namespace["recipe"]
    manifest["fresh_provision"] = {"seed_target": namespace["seed_target"],
                                   "seed_bundle_relative": namespace["seed_bundle_relative"]}
    manifest["namespace_durability"] = {
        "build_binding_sha256": namespace["build_binding_sha256"],
        "recipe_sha256": hashlib.sha256(namespace["recipe_bytes"]).hexdigest() if recipe else None,
        "qualification_evidence_sha256": recipe["qualification_evidence_sha256"] if recipe else None,
    }
    manifest_bytes = canonical(manifest)
    extensions = [(row["module"], row["path"]) for row in rows if row["module"]]
    require(extensions and len(set(m for m, _ in extensions)) == len(extensions),
            "EXTENSION_LIST_UNRESOLVED")
    dirs = sorted({str(PurePosixPath(row["path"]).parent) for row in rows})
    # Exact directory content expectations close initialization-time searches,
    # before the in-memory importer replaces PathFinder.
    allowed = {}
    for row in rows:
        path = PurePosixPath(row["path"])
        for child, parent in zip((path, *path.parents), path.parents):
            if str(parent) == ".":
                break
            allowed.setdefault(str(parent), set()).add(child.name)
    header = ["// Generated from reviewed signed-resource inputs.\n#pragma once\n",
              "#include <cstdint>\nnamespace qa_sealed {\n",
              "inline constexpr bool policy_configured = true;\n",
              "inline constexpr bool provisioning_authorized = " +
              ("true" if policy.get("provisioning_authorized") is True else "false") + ";\n",
              f"inline constexpr unsigned bootstrap_version = {manifest['bootstrap_version']};\n"]
    for key, value in {
        "archive_sha256": manifest["archive_sha256"],
        "policy_sha256": manifest["policy_sha256"],
        "manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
        "python_dll": lock["cpython"]["dll_path"],
        "python_version": lock["cpython"]["version"],
        "python_home": "runtime",
        "stdlib_zip": lock["cpython"]["stdlib_zip_path"],
        "host_filename": manifest["host_filename"], "root_suffix": root_suffix,
        "seed_target": namespace["seed_target"], "seed_bundle_relative": namespace["seed_bundle_relative"],
        "namespace_build_binding_sha256": namespace["build_binding_sha256"],
        "namespace_recipe_sha256": manifest["namespace_durability"]["recipe_sha256"] or "",
        "namespace_ntdll_sha256": recipe["ntdll_sha256"] if recipe else "",
    }.items():
        header.append(f"inline constexpr char {key}[] = {cpp(value)};\n")
    header.append("inline constexpr bool namespace_qualified = " + ("true" if recipe else "false") + ";\n")
    for key, value in {"namespace_os_build": recipe["os_build"] if recipe else 0,
                       "namespace_filesystem_flags": recipe["filesystem_flags"] if recipe else 0,
                       "namespace_volume_serial": recipe["volume_serial"] if recipe else 0}.items():
        header.append(f"inline constexpr std::uint64_t {key} = {value}ULL;\n")
    header.append(f"inline constexpr const char* host_publishers[] = {{{cpp(signer)}}};\n")
    header.append(MANIFEST_STRUCTS[0] + "\ninline constexpr File files[] = {\n")
    for row in rows:
        publisher = cpp(row["publisher_sha256"]) if row["publisher_sha256"] else "nullptr"
        header.append(f"{{{cpp(row['path'])},{cpp(row['sha256'])},{row['length']}ULL,{publisher}}},\n")
    header.append("};\n" + MANIFEST_STRUCTS[1] + "\ninline constexpr Extension extensions[] = {\n")
    for module, path in extensions:
        header.append(f"{{{cpp(module)},{cpp(path)}}},\n")
    header.append("};\ninline constexpr const char* dll_directories[] = {\n")
    header.extend(f"{cpp(d)},\n" for d in dirs)
    header.append("};\n" + MANIFEST_STRUCTS[2] + "\ninline constexpr DirectoryEntry directory_entries[] = {\n")
    for directory, names in sorted(allowed.items()):
        header.extend(f"{{{cpp(directory)},{cpp(n)}}},\n" for n in sorted(names))
    header.append("};\n}\n")
    # All validation/serialization is complete before any output mutation.
    output_file("bootstrap-code.zip", archive)
    output_file("trust-policy.json", policy_bytes)
    output_file("runtime-manifest.json", manifest_bytes)
    output_file("qa_bootstrap_manifest.h", "".join(header).encode("ascii"))
    resource = ["#include <windows.h>\n"]
    for number, name in ((101, "bootstrap-code.zip"), (102, "trust-policy.json"),
                         (103, "runtime-manifest.json")):
        resource.append(f"{number} RCDATA {cpp(str((OUT / name).resolve()))}\n")
    if recipe:
        output_file("namespace-recipe.json", namespace["recipe_bytes"])
        resource.append(f"104 RCDATA {cpp(str((OUT / 'namespace-recipe.json').resolve()))}\n")
    output_file("qa_resources.rc", "".join(resource).encode("ascii"))
    for path, (_, data) in runtime.items():
        output_file(path, data)
    for path, data in native_inputs.items():
        output_file(path, data)


def authenticode(path, expected, handle):
    """WinVerifyTrust + actual leaf DER SHA256, using the retained file handle.

    Cache-only chain checking matches the host's offline-current policy; online
    revocation/freshness qualification is not asserted by these source checks.
    """
    require(os.name == "nt", "AUTHENTICODE_REQUIRES_WINDOWS")
    class GUID(C.Structure):
        _fields_ = [("data1", W.DWORD), ("data2", W.WORD), ("data3", W.WORD),
                    ("data4", C.c_ubyte * 8)]
    class FILE(C.Structure):
        _fields_ = [("size", W.DWORD), ("path", W.LPCWSTR), ("file", W.HANDLE),
                    ("subject", C.c_void_p)]
    class TRUST(C.Structure):
        _fields_ = [("size", W.DWORD), ("policy", C.c_void_p), ("sip", C.c_void_p),
                    ("ui", W.DWORD), ("revocation", W.DWORD), ("choice", W.DWORD),
                    ("file", C.POINTER(FILE)), ("action", W.DWORD), ("state", W.HANDLE),
                    ("url", W.LPCWSTR), ("flags", W.DWORD), ("context", W.DWORD),
                    ("settings", C.c_void_p)]
    class CERT_CONTEXT(C.Structure):
        _fields_ = [("encoding", W.DWORD), ("data", C.POINTER(C.c_ubyte)),
                    ("length", W.DWORD), ("info", C.c_void_p), ("store", W.HANDLE)]
    class PROVIDER_CERT(C.Structure):
        _fields_ = [("size", W.DWORD), ("cert", C.POINTER(CERT_CONTEXT))]
    class SIGNER(C.Structure):
        _fields_ = [("size", W.DWORD), ("time", W.FILETIME), ("count", W.DWORD),
                    ("certs", C.POINTER(PROVIDER_CERT))]
    api = C.WinDLL("wintrust", use_last_error=True)
    api.WinVerifyTrust.argtypes = [W.HWND, C.POINTER(GUID), C.POINTER(TRUST)]
    api.WinVerifyTrust.restype = W.LONG
    api.WTHelperProvDataFromStateData.argtypes = [W.HANDLE]
    api.WTHelperProvDataFromStateData.restype = C.c_void_p
    api.WTHelperGetProvSignerFromChain.argtypes = [C.c_void_p, W.DWORD, W.BOOL, W.DWORD]
    api.WTHelperGetProvSignerFromChain.restype = C.POINTER(SIGNER)
    action = GUID(0x00AAC56B, 0xCD44, 0x11D0,
                  (C.c_ubyte * 8)(0x8C, 0xC2, 0, 0xC0, 0x4F, 0xC2, 0x95, 0xEE))
    file = FILE(C.sizeof(FILE), str(path), handle, None)
    trust = TRUST()
    trust.size = C.sizeof(TRUST)
    trust.ui, trust.choice, trust.file, trust.action = 2, 1, C.pointer(file), 1
    trust.flags = 0x1000 | 0x2000  # CACHE_ONLY_URL_RETRIEVAL | DISABLE_MD2_MD4
    try:
        require(api.WinVerifyTrust(None, C.byref(action), C.byref(trust)) == 0,
                "HOST_AUTHENTICODE")
        provider = api.WTHelperProvDataFromStateData(trust.state)
        signer = api.WTHelperGetProvSignerFromChain(provider, 0, False, 0)
        require(bool(signer) and signer.contents.count > 0, "HOST_SIGNER")
        cert = signer.contents.certs[0].cert.contents
        actual = hashlib.sha256(C.string_at(cert.data, cert.length)).hexdigest()
        require(actual == expected, "HOST_PUBLISHER")
        return actual
    finally:
        trust.action = 2
        api.WinVerifyTrust(None, C.byref(action), C.byref(trust))


def pin_host(path):
    require(os.name == "nt", "PIN_HOST_REQUIRES_WINDOWS")
    policy, policy_bytes = read_json(POLICY)
    lock, lock_bytes = load_build_lock()
    signer, _ = configured_policy(policy, lock)
    explicit_lock(lock)
    manifest, manifest_bytes = read_json(OUT / "runtime-manifest.json")
    require(manifest["verification_lock_sha256"] == hashlib.sha256(lock_bytes).hexdigest() and
            manifest["policy_sha256"] == hashlib.sha256(policy_bytes).hexdigest(),
            "GENERATED_INPUTS_STALE")
    path = Path(path).absolute()
    no_reparse(path)
    require(path.name == lock["host_filename"], "SIGNED_HOST_NAME")
    kernel = C.WinDLL("kernel32", use_last_error=True)
    kernel.CreateFileW.argtypes = [W.LPCWSTR, W.DWORD, W.DWORD, C.c_void_p,
                                  W.DWORD, W.DWORD, W.HANDLE]
    kernel.CreateFileW.restype = W.HANDLE
    kernel.CloseHandle.argtypes = [W.HANDLE]
    handle = kernel.CreateFileW(str(path), 0x80000000, 1, None, 3, 0x00200000, None)
    require(handle not in (None, C.c_void_p(-1).value), "SIGNED_HOST_OPEN")
    try:
        # Holding the read-only/no-write/no-delete handle keeps signature, file
        # digest and resource observation on the same immutable image.
        publisher = authenticode(path, signer, handle)
        data = read_local(path)
        kernel.LoadLibraryExW.argtypes = [W.LPCWSTR, W.HANDLE, W.DWORD]
        kernel.LoadLibraryExW.restype = W.HMODULE
        image = kernel.LoadLibraryExW(str(path), None, 0x2 | 0x20)
        require(bool(image), "SIGNED_HOST_RESOURCE_MAP")
        try:
            kernel.FindResourceW.argtypes = [W.HMODULE, C.c_void_p, C.c_void_p]
            kernel.FindResourceW.restype = W.HANDLE
            kernel.SizeofResource.argtypes = [W.HMODULE, W.HANDLE]
            kernel.SizeofResource.restype = W.DWORD
            kernel.LoadResource.argtypes = [W.HMODULE, W.HANDLE]
            kernel.LoadResource.restype = W.HANDLE
            kernel.LockResource.argtypes = [W.HANDLE]
            kernel.LockResource.restype = C.c_void_p
            resource_pins = [(101, manifest["archive_sha256"]), (102, manifest["policy_sha256"]),
                             (103, hashlib.sha256(manifest_bytes).hexdigest())]
            recipe_hash = manifest.get("namespace_durability", {}).get("recipe_sha256")
            if recipe_hash is not None:
                resource_pins.append((104, digest(recipe_hash)))
            for number, expected in resource_pins:
                resource = kernel.FindResourceW(image, C.c_void_p(number), C.c_void_p(10))
                require(bool(resource), "SIGNED_HOST_RESOURCE")
                size = kernel.SizeofResource(image, resource)
                ptr = kernel.LockResource(kernel.LoadResource(image, resource))
                require(0 < size <= MAX_ARCHIVE and ptr, "SIGNED_HOST_RESOURCE_SIZE")
                require(hashlib.sha256(C.string_at(ptr, size)).hexdigest() == expected,
                        "SIGNED_HOST_RESOURCE_BINDING")
        finally:
            kernel.FreeLibrary.argtypes = [W.HMODULE]
            kernel.FreeLibrary(image)  # datafile mapping only; no host code loaded
        host_hash = hashlib.sha256(data).hexdigest()
        header = ("// Generated ONLY after real host signing and verification.\n#pragma once\n"
                  f"#define QA_B_IMAGE_SHA256 {cpp(host_hash)}\n"
                  f"#define QA_B_PUBLISHER_SHA256 {cpp(publisher)}\n")
        output_file("b_build_pins.h", header.encode("ascii"))
        output_file("b_host_identity.json", canonical({"schema_version": 1,
                    "host_sha256": host_hash, "publisher_sha256": publisher,
                    "resource_manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest()}))
    finally:
        kernel.CloseHandle(handle)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    choice = parser.add_mutually_exclusive_group(required=True)
    choice.add_argument("--prepare", action="store_true")
    choice.add_argument("--pin-host", metavar="SIGNED_HOST")
    choice.add_argument("--prepare-compile-only-declarations", action="store_true")
    args = parser.parse_args()
    try:
        if args.prepare:
            prepare()
        elif args.prepare_compile_only_declarations:
            prepare_compile_only_declarations()
        else:
            pin_host(args.pin_host)
    except (BuildBlocked, OSError, KeyError, TypeError) as error:
        reason = str(error) if isinstance(error, BuildBlocked) else "INPUT_SCHEMA_OR_IO"
        print("qa-bootstrap build blocked: " + reason, file=sys.stderr)
        return 78
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
