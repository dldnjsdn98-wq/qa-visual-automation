"""DRAFT pre-import bootstrap. NOT_RUN; published manifest is intentionally closed."""
import sys
import os
import json
import hashlib
from pathlib import Path
import importlib.util
import importlib.machinery

ROOT = Path("C:/Dev/qa-visual-automation")
PACKAGE = ROOT / ".orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-wrapper-20261008-02"
MODULES = ("shared", "validation", "ledger", "control", "core", "observation",
           "fixtures", "test_validation", "test_ledger", "test_control",
           "test_core", "test_observation", "run_fake")
SOURCE_LEAVES = tuple(n + ".py" for n in MODULES) + (
    "contract-fixtures.json", "interfaces.md", "preflight.py", "wrapper.ps1",
    "README.md", "static-cases.json", "coverage.json", "retained-input-goldens.json")
FILE_ATTRIBUTE_REPARSE_POINT = 1024


def demand(ok, code):
    if not ok:
        raise ValueError(code)


def plain(path, directory=False):
    # Every existing component, including drive/root, is checked sequentially.
    path = Path(path)
    demand(path.is_absolute(), "ABSOLUTE_PATH_REQUIRED")
    for component in reversed((path,) + tuple(path.parents)):
        st = component.lstat()
        demand(not (getattr(st, "st_file_attributes", 0) & FILE_ATTRIBUTE_REPARSE_POINT),
               "LINK_COMPONENT")
        demand(not component.is_symlink(), "SYMLINK_COMPONENT")
    demand(path.is_dir() if directory else path.is_file(), "PATH_KIND")
    return path


def root_file(relative):
    demand(type(relative) is str and relative and "\\" not in relative
           and ":" not in relative, "RELATIVE_PATH")
    parts = relative.split("/")
    demand(all(p and p not in (".", "..") for p in parts), "PATH_COMPONENT")
    return plain(ROOT.joinpath(*parts))


def pinned(path, pin, text=False):
    plain(path)
    data = path.read_bytes()
    demand(len(data) == pin["bytes"] and
           hashlib.sha256(data).hexdigest() == pin["sha256"], "BYTE_PIN")
    if text:
        data.decode("utf-8", "strict")
    demand(path.read_bytes() == data, "SEQUENTIAL_READ_DRIFT")
    return data


def json_unique(raw):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            demand(key not in result, "DUPLICATE_JSON_KEY")
            result[key] = value
        return result
    return json.loads(raw.decode("utf-8", "strict"), object_pairs_hook=unique,
                      parse_constant=lambda value: demand(False, "NONFINITE_JSON"))


def runtime_module(module, identity):
    kind = identity["kind"]
    spec = getattr(module, "__spec__", None)
    origin = getattr(spec, "origin", None)
    if module.__name__ == "__main__" and origin is None:
        origin = getattr(module, "__file__", None)
    if kind in ("built-in", "frozen"):
        demand(origin == kind, "RUNTIME_MODULE_KIND")
    else:
        demand(kind == "file" and origin is not None and
               os.path.normcase(os.path.abspath(origin)) ==
               os.path.normcase(identity["path"]), "RUNTIME_MODULE_ORIGIN")
        pinned(Path(identity["path"]), identity)


def launch():
    demand(len(sys.argv) == 5 and sys.argv[1] == "--sealed-manifest" and sys.argv[3] == "--sealed-integrity", "FIXED_ARGV")
    expected_digest = sys.argv[2]
    expected_integrity_digest = sys.argv[4]
    demand(len(expected_integrity_digest) == 64 and all(c in "0123456789abcdef" for c in expected_integrity_digest), "INTEGRITY_DIGEST_FORM")
    demand(len(expected_digest) == 64 and
           all(c in "0123456789abcdef" for c in expected_digest), "DIGEST_FORM")
    demand(os.path.normcase(os.path.abspath(os.getcwd())) ==
           os.path.normcase(str(ROOT)), "CWD_DRIFT")
    plain(ROOT, True); plain(PACKAGE, True)
    demand(sys.flags.isolated == 1 and sys.flags.no_site == 1 and
           sys.dont_write_bytecode is True, "ISOLATION_FLAGS")
    demand(os.path.normcase(sys.executable) ==
           os.path.normcase(str(ROOT / ".venv/Scripts/python.exe")), "INTERPRETER")
    manifest_path = plain(PACKAGE / "wrapper-inputs.json")
    manifest_raw = manifest_path.read_bytes()
    demand(len(manifest_raw) <= 27000 and
           hashlib.sha256(manifest_raw).hexdigest() == expected_digest, "MANIFEST_PIN")
    manifest = json_unique(manifest_raw)
    demand(manifest["schema"] == "management-wrapper-inputs/1" and
           manifest["revision"] == "management-wrapper-preparation-20261008-02",
           "MANIFEST_SCHEMA")
    # No CLI value bypasses these gates. A future reviewed revision is required.
    demand(manifest["executionStatus"] == "EXPLICITLY_AUTHORIZED_REVIEWED_REVISION",
           "PREPARATION_ONLY")
    runtime = manifest["runtime"]
    demand(runtime["status"] == "VERIFIED_PINNED" and
           runtime["transitiveClosureComplete"] is True and
           runtime["files"] and runtime["modules"], "RUNTIME_UNVERIFIED")
    demand(sys.version == runtime["sysVersion"] and
           sys.prefix == runtime["sysPrefix"] and
           sys.base_prefix == runtime["sysBasePrefix"], "RUNTIME_CONFIG")
    demand(sys.path == runtime["allowedSysPath"], "RUNTIME_SEARCH_PATH")
    demand(sum(pin["path"] == str(ROOT / ".venv/Scripts/python.exe")
               for pin in runtime["files"]) == 1 and
           sum(pin["path"] == str(ROOT / ".venv/pyvenv.cfg")
               for pin in runtime["files"]) == 1, "RUNTIME_EXE_CONFIG_REQUIRED")
    runtime_bytes = 0
    for pin in runtime["files"]:
        demand(pin["path"] in runtime["authorizedAbsoluteFiles"], "RUNTIME_FILE_SCOPE")
        demand(0 <= pin["bytes"] <= runtime["maxIdentityBytes"], "RUNTIME_FILE_CAP")
        runtime_bytes += pin["bytes"]
        demand(runtime_bytes <= runtime["maxIdentityBytes"], "RUNTIME_CUMULATIVE_CAP")
        pinned(Path(pin["path"]), pin)
    demand(runtime_bytes <= runtime["maxIdentityBytes"], "RUNTIME_IDENTITY_CAP")
    inputs = manifest["inputs"]
    demand(len(inputs) == 60 and manifest["historicalInputCount"] == 59 and
           len({pin["path"] for pin in inputs}) == 60, "INPUT_COUNT")
    input_bytes = 0
    for pin in inputs:
        input_bytes += len(pinned(root_file(pin["path"]), pin, True))
    demand(input_bytes == 1021613 and input_bytes + len(manifest_raw) <= 1048576,
           "INPUT_PACKET_CAP")
    demand(len(manifest["currentAuthority"]) == 4 and
           manifest["authorityPacketStatus"] == "PM_ACCEPTED_SEPARATE_PACKET",
           "AUTHORITY_PACKET_UNAPPROVED")
    authority_bytes = 0
    for pin in manifest["currentAuthority"]:
        authority_bytes += len(pinned(root_file(pin["path"]), pin, True))
    demand(authority_bytes == 29579 and authority_bytes + len(manifest_raw) <= 65536,
           "AUTHORITY_PACKET_CAP")
    demand(manifest["completeness"]["status"] == "INDEPENDENT_EXACT_SET_PINNED" and
           manifest["completeness"]["caseIds"], "COMPLETENESS_UNVERIFIED")
    artifacts = manifest["artifacts"]
    demand(len(artifacts) == 21 and
           {pin["name"] for pin in artifacts} == set(SOURCE_LEAVES), "ARTIFACT_SET")
    demand({p.name for p in PACKAGE.iterdir()} ==
           set(SOURCE_LEAVES) | {"wrapper-inputs.json", "publication-integrity.json"},
           "PACKAGE_EXTRA")
    source_pins = {}
    source_bytes = 0
    for pin in artifacts:
        path = plain(PACKAGE / pin["name"])
        source_bytes += len(pinned(path, pin, True))
        source_pins[pin["name"].removesuffix(".py")] = pin
    demand(source_bytes + len(manifest_raw) <= 1048576, "SOURCE_BINDING_CAP")
    golden_pin = next(pin for pin in artifacts if pin["name"] == "retained-input-goldens.json")
    demand(golden_pin["bytes"] <= 131072, "GOLDEN_CAP")
    golden = json_unique(pinned(PACKAGE / "retained-input-goldens.json", golden_pin, True))
    demand(golden["schema"] == "management-retained-input-goldens/1" and
           golden["revision"] == "management-wrapper-preparation-20261008-02" and
           len(golden["retained"]) == 3 and len(golden["scoped"]) == 2, "GOLDEN_BINDING")
    integrity_path = plain(PACKAGE / "publication-integrity.json")
    integrity_raw = integrity_path.read_bytes()
    demand(len(integrity_raw) <= 65536 and hashlib.sha256(integrity_raw).hexdigest() ==
           expected_integrity_digest, "INTEGRITY_SEAL")
    integrity = json_unique(integrity_raw)
    records = integrity["outputs"]
    expected_paths = {str((PACKAGE / leaf).relative_to(ROOT)).replace(os.sep, "/")
                      for leaf in SOURCE_LEAVES + ("wrapper-inputs.json",)}
    pair_paths = {
        ".orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-wrapper-20261008-02.md",
        ".orchestration/handoffs/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-wrapper-20261008-02.md"}
    demand(len(records) == 24 and {pin["path"] for pin in records} ==
           expected_paths | pair_paths, "INTEGRITY_OUTPUT_SET")
    package_pair_bytes = len(integrity_raw)
    pair_bytes = 0
    for pin in records:
        package_pair_bytes += len(pinned(root_file(pin["path"]), pin, True))
        if pin["path"] in pair_paths:
            pair_bytes += pin["bytes"]
    demand(pair_bytes <= 32768 and package_pair_bytes <= 1048576, "PACKAGE_PAIR_CAP")
    allowed_runtime = {p["name"]: p for p in runtime["modules"]}
    demand(len(allowed_runtime) == len(runtime["modules"]), "RUNTIME_DUPLICATE")
    # All startup/bootstrap modules must have a reviewed runtime identity.
    for name, module in tuple(sys.modules.items()):
        demand(module is not None and name in allowed_runtime, "UNEXPECTED_STARTUP_MODULE")
        runtime_module(module, allowed_runtime[name])
    original_finders = tuple(sys.meta_path)

    class Guard:
        def find_spec(self, fullname, path=None, target=None):
            demand(os.path.normcase(os.path.abspath(os.getcwd())) ==
                   os.path.normcase(str(ROOT)), "IMPORT_CWD_DRIFT")
            if fullname in MODULES:
                demand(path is None, "REVIEWED_MODULE_PACKAGE")
                pin = source_pins[fullname]
                location = plain(PACKAGE / (fullname + ".py"))
                pinned(location, pin, True)
                return importlib.util.spec_from_file_location(fullname, location)
            demand(fullname in allowed_runtime, "UNEXPECTED_IMPORT")
            identity = allowed_runtime[fullname]
            for finder in original_finders:
                method = getattr(finder, "find_spec", None)
                if method is None:
                    continue
                spec = method(fullname, path, target)
                if spec is None:
                    continue
                if identity["kind"] in ("built-in", "frozen"):
                    demand(spec.origin == identity["kind"], "RUNTIME_IMPORT_KIND")
                else:
                    demand(spec.origin is not None and
                           os.path.normcase(os.path.abspath(spec.origin)) ==
                           os.path.normcase(identity["path"]), "RUNTIME_IMPORT_ORIGIN")
                    pinned(Path(identity["path"]), identity)
                return spec
            raise ValueError("RUNTIME_IMPORT_MISSING")

    sys.meta_path[:] = [Guard()]
    # No package search path insertion; the finite finder resolves reviewed names.
    spec = sys.meta_path[0].find_spec("run_fake")
    module = importlib.util.module_from_spec(spec)
    module._WRAPPER_BINDING = {
        "schema": "wrapper-preimport-binding/1", "manifest": manifest,
        "manifestBytes": len(manifest_raw), "manifestSha256": expected_digest}
    demand("run_fake" not in sys.modules, "RUNNER_PRELOADED")
    sys.modules["run_fake"] = module
    spec.loader.exec_module(module)
    code = module.main()
    # This checkpoint does not replace pre-import binding or prove containment.
    for name, loaded in tuple(sys.modules.items()):
        demand(name in MODULES or name in allowed_runtime, "UNEXPECTED_FINAL_MODULE")
        if name in MODULES:
            demand(Path(loaded.__file__) == PACKAGE / (name + ".py"), "FINAL_MODULE_ORIGIN")
            pinned(Path(loaded.__file__), source_pins[name], True)
        else:
            runtime_module(loaded, allowed_runtime[name])
    return code


if __name__ == "__main__":
    try:
        raise SystemExit(launch())
    except Exception:
        # Never expose exception text, traceback, runtime paths or supplied input.
        sys.stderr.buffer.write(b"BOOTSTRAP_REJECTED\n")
        sys.stderr.buffer.flush()
        raise SystemExit(2)
