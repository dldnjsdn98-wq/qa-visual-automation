"""Synthetic preparation inputs, independent of guard implementation constants.

Claim: TESTS ONLY, prototype-ocr31210-guard-20261009-01.
Contract source: ocr31210-candidate-preparation-20261009-01.md,
30357 bytes, SHA256 3dd2f191eed9288decfee9cf5975afc69bbb9287e998a7d677053ec7f37f1d0f.
These labels/paths describe fabricated facts, never observations of real files.
"""

from copy import deepcopy


PROJECT = "C:/Dev/qa-visual-automation"
BASE = PROJECT + "/.pytest_cache/phase3-ocr-05"
ROOT = BASE + "/prototype-native-runtime-candidate-cpython31210"
LAUNCHER = PROJECT + "/.venv/Scripts/python.exe"
CANDIDATE_PYTHON = ROOT + "/Scripts/python.exe"
LOCK = PROJECT + "/worker/ocr/requirements-windows.lock"
MANIFEST = BASE + "/windows-wheel-manifest.json"
FAKE_BASE_PREFIX = "C:/Synthetic/Python31210"

PATHS = {
    "project": PROJECT,
    "candidate": ROOT,
    "launcher": LAUNCHER,
    "candidate_python": CANDIDATE_PYTHON,
    "wheelhouse": BASE + "/windows-wheelhouse",
    "lock": LOCK,
    "wheel_manifest": MANIFEST,
    "model_root": BASE + "/model-cache/official_models",
    "paddlex_cache": ROOT + "/cache/paddlex",
    "paddle_cache": ROOT + "/cache/paddle",
    "scratch": ROOT + "/scratch",
}

# Explicit finite full ancestry, including drive/root and both source parents.
# No model-root/archive nodes are needed or read by this contract.
PRE_NODE_SPECS = (
    ("C:/", "DIRECTORY"),
    ("C:/Dev", "DIRECTORY"),
    (PROJECT, "DIRECTORY"),
    (PROJECT + "/.pytest_cache", "DIRECTORY"),
    (BASE, "DIRECTORY"),
    (PROJECT + "/.venv", "DIRECTORY"),
    (PROJECT + "/.venv/Scripts", "DIRECTORY"),
    (BASE + "/windows-wheelhouse", "DIRECTORY"),
    (PROJECT + "/worker", "DIRECTORY"),
    (PROJECT + "/worker/ocr", "DIRECTORY"),
    (LAUNCHER, "FILE"),
    (LOCK, "FILE"),
    (MANIFEST, "FILE"),
)
CREATED_NODE_SPECS = (
    (ROOT, "DIRECTORY"),
    (ROOT + "/Scripts", "DIRECTORY"),
    (ROOT + "/cache", "DIRECTORY"),
    (CANDIDATE_PYTHON, "FILE"),
)


def observed(value, source_ref="synthetic:observation"):
    return {"state": "OBSERVED", "value": value, "source_ref": source_ref}


def absent(state="MISSING"):
    return {
        "state": state,
        "value": None,
        "source_ref": "synthetic:absence" if state == "MISSING" else None,
    }


def node(path, kind, object_id):
    return {
        "path": path,
        "kind": kind,
        "resolved_path": path,
        "object_id": object_id,
        "reparse": False,
        "hardlink_count": 1 if kind == "FILE" else None,
    }


def entry(path, kind, object_id):
    return {"subject": path, "fact": observed(node(path, kind, object_id))}


def node_fact(data, phase, path):
    """Address a synthetic fact by its fixture label; no path resolution."""
    return next(item["fact"] for item in data[phase]["nodes"] if item["subject"] == path)


def runtime(executable, prefix):
    return {
        "executable": executable,
        "implementation": "CPython",
        "version": "3.12.10",
        "system": "Windows",
        "machine": "AMD64",
        "pointer_bits": 64,
        "prefix": prefix,
        "base_prefix": FAKE_BASE_PREFIX,
        "system_site_packages": False,
    }


def lock_pin():
    return observed({
        "sha256": "b51a4c325caf2bcfb6be89efa20168b77ae60d36ec9db11a2bee383ca67d4da6",
        "byte_size": 7299,
        "requirement_count": 74,
    })


def wheel_pin():
    return observed({
        "manifest_sha256": "c3f263a6155e635379d118ea3d5b4c622d092f727967060d909a4f4c26f50c61",
        "artifact_count": 74,
        "aggregate_bytes": 220256232,
        "comparison_mismatches": [],
    })


def result(operation, executable):
    return observed({
        "operation": operation,
        "executable": executable,
        "target": ROOT,
        "cycle_id": "synthetic-cycle-01",
        "exit_code": 0,
        "termination": "CONFIRMED",
        "ownership": "CONFIRMED",
    })


def f0():
    return {
        "contract_id": "ocr31210-preparation-guard-v1-20261009-01",
        "candidate_id": "paddleocr-unified-medium-windows-amd64-cpython31210-candidate-v1",
        "cycle_id": "synthetic-cycle-01",
        "paths": deepcopy(PATHS),
        "baseline": {
            "profile_id": "paddleocr-unified-medium-windows-amd64-cpython312-v1",
            "canonical_digest": "39917d5bf35cd7b538ecd38db6f5c26604cda8370faae0069aa1acc1d2bde916",
            "qualification_platform": "Windows-AMD64-CPython3.12.14",
        },
        "pre": {
            "cycle_id": "synthetic-cycle-01",
            "snapshot_ref": "synthetic:pre",
            "nodes": [entry(path, kind, "fake-pre-%02d" % i)
                      for i, (path, kind) in enumerate(PRE_NODE_SPECS)],
            "target": absent(),
            "launcher_runtime": observed(runtime(LAUNCHER, PROJECT + "/.venv")),
            "quiescence": observed(True),
            "lock_pin": lock_pin(),
            "wheel_pin": wheel_pin(),
        },
        "created": None,
        "installed": None,
    }


def f1():
    data = f0()
    data["created"] = {
        "cycle_id": "synthetic-cycle-01",
        "snapshot_ref": "synthetic:created",
        "parent_ref": "synthetic:pre",
        "result": result("CREATE_CANDIDATE", LAUNCHER),
        "nodes": deepcopy(data["pre"]["nodes"]) + [
            entry(path, kind, "fake-created-%02d" % i)
            for i, (path, kind) in enumerate(CREATED_NODE_SPECS)
        ],
        "runtime": observed(runtime(CANDIDATE_PYTHON, ROOT)),
        "layout": {"paddlex_cache": absent(), "paddle_cache": absent(), "scratch": absent()},
    }
    return data


def f2():
    data = f1()
    data["installed"] = {
        "cycle_id": "synthetic-cycle-01",
        "snapshot_ref": "synthetic:installed",
        "parent_ref": "synthetic:created",
        "result": result("INSTALL_LOCKED_WHEELS", CANDIDATE_PYTHON),
        "nodes": deepcopy(data["created"]["nodes"]),
        "runtime": deepcopy(data["created"]["runtime"]),
        "layout": deepcopy(data["created"]["layout"]),
        "lock_pin": lock_pin(),
        "wheel_pin": wheel_pin(),
        "installed_set": observed({"locked_distribution_count": 74, "comparison_mismatches": []}),
    }
    return data


def null_postdata(data, phase):
    fields = ("nodes", "runtime", "layout") if phase == "created" else (
        "nodes", "runtime", "layout", "lock_pin", "wheel_pin", "installed_set"
    )
    for field in fields:
        data[phase][field] = None


def ascii_case_variant(data):
    """Case-only edits to known path fields; opaque IDs/refs stay unchanged."""
    data["paths"] = {role: path.upper() for role, path in data["paths"].items()}
    for phase in ("pre", "created", "installed"):
        snapshot = data[phase]
        if snapshot is None:
            continue
        for item in snapshot["nodes"]:
            item["subject"] = item["subject"].upper()
            value = item["fact"]["value"]
            if value is not None:
                for key in ("path", "resolved_path"):
                    value[key] = value[key].upper()
        runtime_key = "launcher_runtime" if phase == "pre" else "runtime"
        for key in ("executable", "prefix", "base_prefix"):
            snapshot[runtime_key]["value"][key] = snapshot[runtime_key]["value"][key].upper()
        if phase != "pre":
            for key in ("executable", "target"):
                snapshot["result"]["value"][key] = snapshot["result"]["value"][key].upper()
    return data


def oracle_input(case):
    """The document's single edits, not guard algorithms or expected outputs."""
    if case in (3, 26, 27, 28, 29):
        data = f2()
    elif case == 2 or case in (19, 20, 21, 22, 23, 24, 25, 33, 34, 35, 36, 37, 38, 39):
        data = f1()
    else:
        data = f0()
    if case == 4:
        data["candidate_id"] = "paddleocr-unified-medium-windows-amd64-cpython312-v1"
    elif case == 5:
        data["pre"]["target"] = observed(node(ROOT, "DIRECTORY", "fake-collision"))
    elif case in (6, 7, 32):
        data["pre"]["target"] = absent("UNKNOWN" if case == 7 else "DENIED")
        if case == 32:
            data["pre"]["lock_pin"]["value"]["sha256"] = "0" * 64
    elif case == 8:
        del data["pre"]["target"]
    elif case == 9:
        data["pre"]["nodes"] = [item for item in data["pre"]["nodes"] if item["subject"] != "C:/Dev"]
    elif case == 10:
        node_fact(data, "pre", "C:/Dev")["value"]["reparse"] = True
    elif case == 11:
        node_fact(data, "pre", "C:/Dev").update(absent())
    elif case == 12:
        data["paths"]["candidate"] = PROJECT + "-sibling/candidate"
    elif case == 13:
        data["paths"]["candidate"] = BASE + "/../candidate"
    elif case == 14:
        data["paths"]["scratch"] = PATHS["model_root"]
    elif case == 15:
        data["pre"]["launcher_runtime"]["value"]["version"] = "3.12.14"
    elif case == 16:
        data["pre"]["lock_pin"]["value"]["sha256"] = "0" * 64
    elif case == 17:
        data["pre"]["wheel_pin"] = absent("UNKNOWN")
    elif case == 18:
        data["pre"]["quiescence"]["value"] = False
    elif case in (19, 20, 37, 38, 39):
        null_postdata(data, "created")
        if case in (19, 39):
            data["created"]["result"]["value"]["exit_code"] = 1
        elif case == 20:
            data["created"]["result"]["value"]["termination"] = "UNKNOWN"
        elif case == 37:
            data["pre"]["target"] = absent("DENIED")
    elif case == 21:
        data["created"]["runtime"]["value"]["executable"] = LAUNCHER
    elif case == 22:
        data["created"]["parent_ref"] = "synthetic:unrelated-pre"
    elif case == 23:
        node_fact(data, "created", ROOT)["value"]["resolved_path"] = ROOT + "-alias"
    elif case == 24:
        data["created"]["layout"]["scratch"] = observed(node(PATHS["scratch"], "FILE", "fake-scratch"))
    elif case == 25:
        node_fact(data, "created", LOCK)["value"]["hardlink_count"] = 2
    elif case in (26, 27):
        null_postdata(data, "installed")
        data["installed"]["result"]["value"]["exit_code" if case == 26 else "ownership"] = (
            1 if case == 26 else "UNKNOWN"
        )
    elif case == 28:
        node_fact(data, "installed", ROOT)["value"]["object_id"] = "fake-changed-root"
    elif case == 29:
        data["installed"]["installed_set"]["value"]["locked_distribution_count"] = 73
    elif case == 30:
        data["available"] = True
    elif case == 31:
        ascii_case_variant(data)
    elif case == 33:
        for role in ("paddlex_cache", "paddle_cache"):
            data["created"]["layout"][role] = observed(node(PATHS[role], "DIRECTORY", "fake-shared-leaf"))
    elif case == 34:
        node_fact(data, "created", LAUNCHER)["value"]["object_id"] = "fake-changed-launcher"
    elif case in (35, 36):
        node_fact(data, "created", ROOT + "/cache").update(absent())
        if case == 36:
            data["created"]["layout"]["paddlex_cache"] = observed(
                node(PATHS["paddlex_cache"], "DIRECTORY", "fake-present-child")
            )
    return data
