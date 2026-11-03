"""DRAFT pre-import bootstrap. NOT_RUN; published manifest is intentionally closed."""
import sys
import os
import json
import hashlib
from pathlib import Path
import importlib.util
import importlib.machinery

ROOT = Path("C:/Dev/qa-visual-automation")
PACKAGE = ROOT / ".orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-case-binding-20261009-01"
MODULES = ("shared", "validation", "ledger", "control", "core", "observation",
           "fixtures", "test_validation", "test_ledger", "test_control",
           "test_core", "test_observation", "run_fake")
SOURCE_LEAVES = tuple(n + ".py" for n in MODULES) + (
    "contract-fixtures.json", "interfaces.md", "preflight.py", "wrapper.ps1",
    "README.md", "static-cases.json", "coverage.json", "retained-input-goldens.json",
    "expected-case-inventory.json")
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


# Finite static expectation only; never substitutes for execution authorization.
PRESERVED_LEAVES = tuple(n + ".py" for n in MODULES) + (
    "contract-fixtures.json", "interfaces.md", "retained-input-goldens.json")
REGISTRATION_LEAVES = (
    "run_fake.py", "test_validation.py", "test_ledger.py", "test_control.py",
    "test_core.py", "test_observation.py", "contract-fixtures.json",
    "retained-input-goldens.json", "shared.py", "fixtures.py", "observation.py")


def binding_json(path, pin, cap):
    demand(type(pin["bytes"]) is int and 0 < pin["bytes"] <= cap, "BINDING_METADATA_CAP")
    plain(path)
    demand(path.stat().st_size == pin["bytes"], "BINDING_BYTE_PIN")
    raw = pinned(path, pin, True)
    demand(not raw.startswith(b"\xef\xbb\xbf"), "BINDING_UTF8_BOM")
    return json_unique(raw)


def inventory_bounds(value, depth=0, budget=None):
    # Dedicated inventory budget; result/privacy limits are unchanged.
    if budget is None:
        budget = [0, 0]
    budget[0] += 1
    demand(depth <= 32 and budget[0] <= 20000, "BINDING_METADATA_CAP")
    if type(value) is dict:
        demand(len(value) <= 64, "BINDING_METADATA_CAP")
        for key, child in value.items():
            inventory_bounds(key, depth + 1, budget)
            inventory_bounds(child, depth + 1, budget)
    elif type(value) is list:
        demand(len(value) <= 828, "BINDING_METADATA_CAP")
        for child in value:
            inventory_bounds(child, depth + 1, budget)
    elif type(value) is str:
        budget[1] += len(value)
        demand(len(value) <= 8192 and budget[1] <= 131072, "BINDING_METADATA_CAP")
    else:
        demand(value is None or type(value) in (bool, int, float), "BINDING_VALUE_TYPE")


def expected_case_binding(manifest):
    ref = manifest["expectedCaseBinding"]
    old_package = ".orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-wrapper-20261009-03"
    demand(ref["status"] == "INDEPENDENT_STATIC_EXPECTATION_BOUND_BEHAVIOR_NOT_RUN" and
           ref["artifact"] == "expected-case-inventory.json" and
           type(ref["count"]) is int and ref["count"] == 828 and
           ref["bytes"] == 111470 and
           ref["sha256"] == "485df78fd03f7674ffc58a74ea1b1b616c59e5c951e69264680591f94499cd96" and
           ref["sortedBytes"] == 26290 and
           ref["sortedSha256"] == "1fe805f7218f2008ee9c004d2285dcedc2d5576833ab3f670d68d47af493318d" and
           ref["sourcePackage"] == old_package and
           ref["sourceRevision"] == "management-wrapper-preparation-20261009-03" and
           ref["readinessRevision"] == "management-exact-case-readiness-20261009-01",
           "BINDING_REFERENCE")
    artifacts = manifest["artifacts"]
    names = {pin["name"]: pin for pin in artifacts}
    demand(len(names) == 22 and len(artifacts) == 22, "ARTIFACT_SET")
    inventory_pin = names[ref["artifact"]]
    demand(inventory_pin["bytes"] == ref["bytes"] and
           inventory_pin["sha256"] == ref["sha256"], "BINDING_ARTIFACT_PIN")
    inv = binding_json(PACKAGE / ref["artifact"], inventory_pin, 131072)
    inventory_bounds(inv)
    demand(inv["schema"] == "expected-runner-case-inventory/1" and
           inv["task"] == "PREP-DESKTOP-ISOLATION-CAPABILITY-001" and
           inv["root"] == "C:/Dev/qa-visual-automation" and inv["sourcePackage"] == old_package and
           inv["acceptedSourceRevision"] == ref["sourceRevision"] and
           inv["readinessRevision"] == ref["readinessRevision"] and
           inv["executionStatus"] == "NOT_RUN" and inv["actual"] is None and
           inv["behavior"] == {"attempts": 0, "tests": 0, "passed": 0, "failed": 0},
           "BINDING_SCHEMA")
    counts = {"expected": 828, "unique": 828, "duplicates": 0,
              "registrationUnits": 78, "unresolved": 0}
    demand(inv["counts"] == counts and
           all(type(v) is int for v in inv["counts"].values()) and
           inv["unresolved"] == [], "BINDING_COUNTS")
    groups, units, rows = inv["groups"], inv["registrationUnits"], inv["cases"]
    demand(type(groups) is list and len(groups) == 8 and
           type(units) is list and len(units) == 78 and
           type(rows) is list and len(rows) == 828, "BINDING_COUNTS")
    group_names = {}
    for order, group in enumerate(groups, 1):
        demand(type(group["name"]) is str and group["name"] not in group_names and
               type(group["registrationGroupOrder"]) is int and
               group["registrationGroupOrder"] == order and
               type(group["count"]) is int and 0 < group["count"] <= 828, "BINDING_GROUP")
        group_names[group["name"]] = group["count"]
    unit_names, per_unit, per_group = {}, {}, {name: 0 for name in group_names}
    for unit in units:
        demand(type(unit["key"]) is str and unit["key"] not in unit_names and
               unit["group"] in group_names and unit["file"] in REGISTRATION_LEAVES and
               type(unit["declaredCount"]) is int and 0 < unit["declaredCount"] <= 828,
               "BINDING_UNIT")
        unit_names[unit["key"]] = unit
        per_unit[unit["key"]] = 0
    ids, seen = [], set()
    for ordinal, row in enumerate(rows, 1):
        demand(type(row) is dict and set(row) == {"id", "ordinal", "site", "withinSite"},
               "BINDING_CASE_SHAPE")
        cid = row["id"]
        demand(type(cid) is str and 0 < len(cid) <= 128 and
               all(c in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_." for c in cid),
               "BINDING_CASE_ID")
        demand(cid not in seen, "BINDING_DUPLICATE_ID")
        demand(type(row["ordinal"]) is int and row["ordinal"] == ordinal and
               row["site"] in unit_names and type(row["withinSite"]) is int,
               "BINDING_ORDINAL")
        per_unit[row["site"]] += 1
        demand(row["withinSite"] == per_unit[row["site"]], "BINDING_WITHIN_SITE")
        per_group[unit_names[row["site"]]["group"]] += 1
        ids.append(cid)
        seen.add(cid)
    demand(all(per_unit[key] == unit["declaredCount"] for key, unit in unit_names.items()) and
           per_group == group_names, "BINDING_COUNTS")
    saved_set = ("\n".join(sorted(ids)) + "\n").encode("ascii")
    demand(len(saved_set) == ref["sortedBytes"] and
           hashlib.sha256(saved_set).hexdigest() == ref["sortedSha256"] and
           inv["sortedSetDigest"]["count"] == 828 and
           inv["sortedSetDigest"]["bytes"] == ref["sortedBytes"] and
           inv["sortedSetDigest"]["sha256"] == ref["sortedSha256"], "BINDING_SET_DIGEST")
    metadata = {}
    for key, leaf, size, digest in (
        ("sourceManifest", "wrapper-inputs.json", 22776,
         "fb1521c1bdcea2b305e268dc8b3754146f21de0e8ca5c122c331191a7edd8d02"),
        ("sourceIntegrity", "publication-integrity.json", 34924,
         "d2313e764f1afe98e212eed2c39f2891104693f10957ba50dccf38bd54d7ee43")):
        pin = ref[key]
        demand(pin == {"path": old_package + "/" + leaf, "bytes": size, "sha256": digest},
               "BINDING_LINEAGE_PIN")
        metadata[leaf] = binding_json(root_file(pin["path"]), pin, 65536)
    old = metadata["wrapper-inputs.json"]
    seal = metadata["publication-integrity.json"]
    demand(old["schema"] == "management-wrapper-inputs/1" and
           old["package"] == old_package and old["revision"] == ref["sourceRevision"] and
           seal["revision"] == ref["sourceRevision"] and
           manifest["inputs"] == old["inputs"] and len(old["inputs"]) == 60 and
           manifest["inputBytes"] == old["inputBytes"] == 1021613 and
           manifest["historicalInputCount"] == old["historicalInputCount"] == 59 and
           manifest["policyMapping"] == old["policyMapping"] and
           manifest["lineage"] == old["lineage"] and
           manifest["currentAuthority"][:4] == old["currentAuthority"] and
           len(old["currentAuthority"]) == 4, "BINDING_LINEAGE")
    old_names = {pin["name"]: pin for pin in seal["sourceBindings"]}
    demand(len(old_names) == len(seal["sourceBindings"]) == 21 and
           seal["sourceBindings"] == old["artifacts"], "BINDING_SOURCE_SEAL")
    for leaf in PRESERVED_LEAVES:
        demand(leaf in names and names[leaf] == old_names[leaf], "BINDING_SOURCE_DRIFT")
    historical_pins = inv["sourcePins"]
    required = set(REGISTRATION_LEAVES) | {"wrapper-inputs.json", "publication-integrity.json"}
    demand(type(historical_pins) is list and len(historical_pins) == 13 and
           {pin["path"] for pin in historical_pins} ==
           {old_package + "/" + leaf for leaf in required}, "BINDING_SOURCE_SET")
    for pin in historical_pins:
        leaf = pin["path"][len(old_package) + 1:]
        expected = ref["sourceManifest"] if leaf == "wrapper-inputs.json" else (
            ref["sourceIntegrity"] if leaf == "publication-integrity.json" else
            {"path": old_package + "/" + leaf, "bytes": names[leaf]["bytes"],
             "sha256": names[leaf]["sha256"]})
        demand(pin == expected, "BINDING_SOURCE_DRIFT")
        if leaf in REGISTRATION_LEAVES:
            pinned(root_file(pin["path"]), pin, True)
    adoption_pin = ref["adoption"]
    demand(adoption_pin == {
        "path": ".orchestration/reports/PM-exact-cases-acceptance-20261009-01/intake-receipt.json",
        "bytes": 1379, "sha256": "9c0f4e78fc7209ce9da410512d991760dff5fd856ec3bcc737328a1326f59476"
    } and sum(pin == adoption_pin for pin in manifest["currentAuthority"]) == 1,
           "BINDING_ADOPTION_PIN")
    adoption = binding_json(root_file(adoption_pin["path"]), adoption_pin, 32768)
    demand(adoption["status"] == "PASS_PM_EXACT_FINAL_INVENTORY_REVIEW_INTAKE_ONLY" and
           adoption["accepted_scope"] == "ACCEPTED_STATIC_EXPECTED_CASE_INVENTORY_ONLY_WITH_BEHAVIOR_NOT_RUN" and
           type(adoption["independent_expected_ids"]) is int and
           adoption["independent_expected_ids"] == 828 and
           adoption["registration_units"] == 78 and adoption["groups"] == 8 and
           adoption["findings"] == [] and adoption["behavior"] == "NOT_RUN" and
           adoption["runtime_authorized"] is False and
           adoption["current_manifest_caseIds_empty"] is True, "BINDING_ADOPTION")
    return {"ids": tuple(ids), "sortedSha256": ref["sortedSha256"],
            "inventorySha256": ref["sha256"], "count": 828}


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
           manifest["revision"] == "management-static-case-binding-20261009-01",
           "MANIFEST_SCHEMA")
    # No CLI value bypasses these gates. A future reviewed revision is required.
    demand(manifest["executionStatus"] == "EXPLICITLY_AUTHORIZED_REVIEWED_REVISION",
           "PREPARATION_ONLY")
    demand(manifest["fixedLaunch"]["userCommandActivated"] is True, "USER_COMMAND_NOT_ACTIVATED")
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
    demand(len(manifest["currentAuthority"]) == 6 and
           len({pin["path"] for pin in manifest["currentAuthority"]}) == 6 and
           manifest["authorityPacketStatus"] == "PM_ACCEPTED_SEPARATE_PACKET",
           "AUTHORITY_PACKET_UNAPPROVED")
    authority_bytes = 0
    for pin in manifest["currentAuthority"]:
        authority_bytes += len(pinned(root_file(pin["path"]), pin, True))
    demand(authority_bytes == 39464 and authority_bytes + len(manifest_raw) <= 65536,
           "AUTHORITY_PACKET_CAP")
    demand(manifest["completeness"]["status"] == "UNVERIFIED" and
           manifest["completeness"]["caseIds"] == [], "ACTUAL_PLACEHOLDER_DRIFT")
    artifacts = manifest["artifacts"]
    demand(len(artifacts) == 22 and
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
        ".orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-case-binding-20261009-01.md",
        ".orchestration/handoffs/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-case-binding-20261009-01.md"}
    demand(len(records) == 25 and {pin["path"] for pin in records} ==
           expected_paths | pair_paths, "INTEGRITY_OUTPUT_SET")
    package_pair_bytes = len(integrity_raw)
    pair_bytes = 0
    for pin in records:
        package_pair_bytes += len(pinned(root_file(pin["path"]), pin, True))
        if pin["path"] in pair_paths:
            pair_bytes += pin["bytes"]
    demand(pair_bytes <= 32768 and package_pair_bytes <= 1048576, "PACKAGE_PAIR_CAP")
    expectation = expected_case_binding(manifest)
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
        "manifestBytes": len(manifest_raw), "manifestSha256": expected_digest,
        "expectedCaseBinding": expectation}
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
