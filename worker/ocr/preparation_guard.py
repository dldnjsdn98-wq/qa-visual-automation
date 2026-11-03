"""Pure caller-fact consistency guard; no observation, authority or execution.

Bound to ocr31210-candidate-preparation-20261009-01 revision r1.
No project/native imports: even importing this file performs no host inquiry.
"""

CONTRACT_ID = "ocr31210-preparation-guard-v1-20261009-01"
CANDIDATE_ID = "paddleocr-unified-medium-windows-amd64-cpython31210-candidate-v1"
_P = "C:/Dev/qa-visual-automation"
_B = _P + "/.pytest_cache/phase3-ocr-05"
_R = _B + "/prototype-native-runtime-candidate-cpython31210"
_PATHS = {
    "project": _P, "candidate": _R,
    "launcher": _P + "/.venv/Scripts/python.exe",
    "candidate_python": _R + "/Scripts/python.exe",
    "wheelhouse": _B + "/windows-wheelhouse",
    "lock": _P + "/worker/ocr/requirements-windows.lock",
    "wheel_manifest": _B + "/windows-wheel-manifest.json",
    "model_root": _B + "/model-cache/official_models",
    "paddlex_cache": _R + "/cache/paddlex",
    "paddle_cache": _R + "/cache/paddle", "scratch": _R + "/scratch",
}
_BASELINE = {
    "profile_id": "paddleocr-unified-medium-windows-amd64-cpython312-v1",
    "canonical_digest": "39917d5bf35cd7b538ecd38db6f5c26604cda8370faae0069aa1acc1d2bde916",
    "qualification_platform": "Windows-AMD64-CPython3.12.14",
}
_LOCK = {
    "sha256": "b51a4c325caf2bcfb6be89efa20168b77ae60d36ec9db11a2bee383ca67d4da6",
    "byte_size": 7299, "requirement_count": 74,
}
_WHEEL = {
    "manifest_sha256": "c3f263a6155e635379d118ea3d5b4c622d092f727967060d909a4f4c26f50c61",
    "artifact_count": 74, "aggregate_bytes": 220256232,
    "comparison_mismatches": [],
}
_STAGES = ("PRE_CREATE", "POST_CREATE", "POST_INSTALL")
_STATES = ("OBSERVED", "MISSING", "UNKNOWN", "DENIED")
_ORDER = (
    "IDENTITY_MISMATCH", "PATH_INVALID", "PATH_MISMATCH", "CHAIN_MISMATCH",
    "EVIDENCE_DENIED", "EVIDENCE_UNKNOWN", "EVIDENCE_MISSING", "TARGET_COLLISION",
    "NODE_SET_MISMATCH", "LINK_OR_ALIAS", "IDENTITY_CHANGED", "OVERLAP_UNRESOLVED",
    "RUNTIME_MISMATCH", "LOCK_PIN_MISMATCH", "WHEEL_PIN_MISMATCH", "LAYOUT_MISMATCH",
    "RESULT_UNCONFIRMED", "CREATE_FAILED", "INSTALL_FAILED", "INSTALLED_SET_MISMATCH",
)


def _text(value, limit=160):
    return type(value) is str and 0 < len(value) <= limit and all(
        32 <= ord(char) <= 126 for char in value
    )


def _sha(value):
    return type(value) is str and len(value) == 64 and all(
        char in "0123456789abcdef" for char in value
    )


def _keys(value, keys):
    return type(value) is dict and all(type(key) is str for key in value) and set(value) == set(keys)


def _strings(value):
    return type(value) is list and all(_text(item) for item in value)


def _cycle(value):
    return _text(value, 64) and value[0] in "abcdefghijklmnopqrstuvwxyz0123456789" and all(
        char in "abcdefghijklmnopqrstuvwxyz0123456789._-" for char in value
    )


def _node_shape(node):
    return _keys(node, ("path", "kind", "resolved_path", "object_id", "reparse", "hardlink_count")) and (
        _text(node["path"], 512) and _text(node["resolved_path"], 512)
        and type(node["kind"]) is str and node["kind"] in ("DIRECTORY", "FILE")
        and _text(node["object_id"]) and type(node["reparse"]) is bool
        and (node["hardlink_count"] is None or type(node["hardlink_count"]) is int)
    )


def _runtime_shape(value):
    return _keys(value, ("executable", "implementation", "version", "system", "machine",
                         "pointer_bits", "prefix", "base_prefix", "system_site_packages")) and (
        all(_text(value[key], 512) for key in ("executable", "prefix", "base_prefix"))
        and all(_text(value[key]) for key in ("implementation", "version", "system", "machine"))
        and type(value["pointer_bits"]) is int and type(value["system_site_packages"]) is bool
    )


def _result_shape(value):
    return _keys(value, ("operation", "executable", "target", "cycle_id", "exit_code",
                         "termination", "ownership")) and (
        type(value["operation"]) is str and value["operation"] in (
            "CREATE_CANDIDATE", "INSTALL_LOCKED_WHEELS")
        and _text(value["executable"], 512) and _text(value["target"], 512)
        and _cycle(value["cycle_id"]) and type(value["exit_code"]) is int
        and all(type(value[key]) is str and value[key] in ("CONFIRMED", "UNKNOWN")
                for key in ("ownership", "termination"))
    )


def _lock_shape(value):
    return _keys(value, _LOCK) and _sha(value["sha256"]) and all(
        type(value[key]) is int for key in ("byte_size", "requirement_count")
    )


def _wheel_shape(value):
    return _keys(value, _WHEEL) and _sha(value["manifest_sha256"]) and all(
        type(value[key]) is int for key in ("artifact_count", "aggregate_bytes")
    ) and _strings(value["comparison_mismatches"])


def _installed_shape(value):
    return _keys(value, ("locked_distribution_count", "comparison_mismatches")) and (
        type(value["locked_distribution_count"]) is int and _strings(value["comparison_mismatches"])
    )


def _fact_shape(value, check):
    if not _keys(value, ("state", "value", "source_ref")):
        return False
    state, data, ref = value["state"], value["value"], value["source_ref"]
    if type(state) is not str or state not in _STATES:
        return False
    if state == "OBSERVED":
        return data is not None and _text(ref) and check(data)
    if state == "MISSING":
        return data is None and _text(ref)
    return data is None and (ref is None or _text(ref))


def _nodes_shape(nodes):
    if type(nodes) is not list:
        return False
    subjects = set()
    for record in nodes:
        if not _keys(record, ("subject", "fact")) or not _text(record["subject"], 512):
            return False
        subject = record["subject"].lower()
        if subject in subjects or not _fact_shape(record["fact"], _node_shape):
            return False
        subjects.add(subject)
    return True


def _layout_shape(value):
    return _keys(value, ("paddlex_cache", "paddle_cache", "scratch")) and all(
        _fact_shape(fact, _node_shape) for fact in value.values()
    )


def _pre_shape(value):
    return _keys(value, ("cycle_id", "snapshot_ref", "nodes", "target", "launcher_runtime",
                         "quiescence", "lock_pin", "wheel_pin")) and (
        _cycle(value["cycle_id"]) and _text(value["snapshot_ref"])
        and _nodes_shape(value["nodes"]) and _fact_shape(value["target"], _node_shape)
        and _fact_shape(value["launcher_runtime"], _runtime_shape)
        and _fact_shape(value["quiescence"], lambda item: type(item) is bool)
        and _fact_shape(value["lock_pin"], _lock_shape)
        and _fact_shape(value["wheel_pin"], _wheel_shape)
    )


def _post_shape(value, installed=False):
    keys = ("cycle_id", "snapshot_ref", "parent_ref", "result", "nodes", "runtime", "layout")
    if installed:
        keys += ("lock_pin", "wheel_pin", "installed_set")
    if not _keys(value, keys) or not (
        _cycle(value["cycle_id"]) and _text(value["snapshot_ref"]) and _text(value["parent_ref"])
        and _fact_shape(value["result"], _result_shape)
    ):
        return False
    checks = {"nodes": _nodes_shape, "runtime": lambda item: _fact_shape(item, _runtime_shape),
              "layout": _layout_shape}
    if installed:
        checks.update(lock_pin=lambda item: _fact_shape(item, _lock_shape),
                      wheel_pin=lambda item: _fact_shape(item, _wheel_shape),
                      installed_set=lambda item: _fact_shape(item, _installed_shape))
    return all(value[key] is None or check(value[key]) for key, check in checks.items())


def _input_shape(stage, value):
    if not _keys(value, ("contract_id", "candidate_id", "cycle_id", "paths", "baseline",
                         "pre", "created", "installed")):
        return False
    if not (_text(value["contract_id"]) and _text(value["candidate_id"]) and _cycle(value["cycle_id"])
            and _keys(value["paths"], _PATHS)
            and all(_text(path, 512) for path in value["paths"].values())
            and _keys(value["baseline"], _BASELINE)
            and _text(value["baseline"]["profile_id"])
            and _sha(value["baseline"]["canonical_digest"])
            and _text(value["baseline"]["qualification_platform"])
            and _pre_shape(value["pre"])):
        return False
    if stage == "PRE_CREATE":
        return value["created"] is None and value["installed"] is None
    if not _post_shape(value["created"]):
        return False
    return value["installed"] is None if stage == "POST_CREATE" else _post_shape(value["installed"], True)


def _path_valid(path):
    if not _text(path, 512) or len(path) < 3 or path[:3].lower() != "c:/":
        return False
    if path.lower() == "c:/":
        return True
    for part in path[3:].split("/"):
        if (not part or part in (".", "..") or part[-1] in ". "
                or any(char in part for char in '\\:%<>"|?*')):
            return False
        stem = part.split(".", 1)[0].upper()
        if stem in ("CON", "PRN", "AUX", "NUL") or (
            len(stem) == 4 and stem[:3] in ("COM", "LPT") and stem[3] in "123456789"
        ):
            return False
    return True


def _same(left, right):
    return left.lower() == right.lower()


def _prefixes(path):
    result = ["C:/"]
    current = "C:"
    for part in path[3:].split("/"):
        current += "/" + part
        result.append(current)
    return result


def _expected_nodes(post=False):
    nodes = {}
    directories = (_B, _P + "/.venv/Scripts", _PATHS["wheelhouse"], _P + "/worker/ocr")
    if post:
        directories += (_R + "/Scripts", _R + "/cache")
    for directory in directories:
        nodes.update((path, "DIRECTORY") for path in _prefixes(directory))
    for role in ("launcher", "lock", "wheel_manifest"):
        nodes[_PATHS[role]] = "FILE"
    if post:
        nodes[_PATHS["candidate_python"]] = "FILE"
    return nodes


def _required(fact, subject, reasons, allow_missing=False):
    if fact["state"] == "OBSERVED":
        return fact["value"]
    if fact["state"] != "MISSING" or not allow_missing:
        reasons.append(({"DENIED": "EVIDENCE_DENIED", "UNKNOWN": "EVIDENCE_UNKNOWN",
                         "MISSING": "EVIDENCE_MISSING"}[fact["state"]], subject))
    return None


def _node_check(node, subject, kind, reasons, kind_subject):
    if not _path_valid(node["path"]) or not _path_valid(node["resolved_path"]):
        reasons.append(("PATH_INVALID", kind_subject if ".layout." in kind_subject else subject))
        return
    if node["kind"] != kind:
        reasons.append(("LAYOUT_MISMATCH" if ".layout." in kind_subject else "NODE_SET_MISMATCH",
                        kind_subject))
    if (not _same(node["path"], subject) or not _same(node["resolved_path"], subject)
            or node["reparse"] or node["hardlink_count"] != (1 if node["kind"] == "FILE" else None)):
        reasons.append(("LINK_OR_ALIAS", kind_subject if ".layout." in kind_subject else subject))


def _nodes_check(records, phase, reasons, old=None):
    expected = _expected_nodes(phase != "pre")
    supplied = {record["subject"].lower(): record["fact"] for record in records}
    if set(supplied) != {path.lower() for path in expected}:
        reasons.append(("NODE_SET_MISMATCH", phase + ".nodes"))
    observed = {}
    for path, kind in expected.items():
        if path.lower() not in supplied:
            continue
        optional = path == _R + "/cache" and (old is None or path not in old)
        node = _required(supplied[path.lower()], path, reasons, optional)
        if node is not None:
            _node_check(node, path, kind, reasons, phase + ".nodes")
            observed[path] = node
    return observed, supplied


def _aliases(observed, phase, reasons):
    identities = {}
    for path, node in observed.items():
        identities.setdefault(node["object_id"], []).append(path)
    leaves = {_PATHS[role] for role in ("paddlex_cache", "paddle_cache", "scratch")}
    for paths in identities.values():
        if len(paths) > 1:
            subject = phase + (".layout" if leaves.intersection(paths) else ".nodes")
            reasons.append(("LINK_OR_ALIAS", subject))


def _runtime_check(fact, subject, reasons, post=False, base=None):
    runtime = _required(fact, subject, reasons)
    if runtime is None:
        return
    if not all(_path_valid(runtime[key]) for key in ("executable", "prefix", "base_prefix")):
        reasons.append(("PATH_INVALID", subject))
        return
    prefix = _R if post else _P + "/.venv"
    executable = _PATHS["candidate_python" if post else "launcher"]
    matches = (runtime["implementation"] == "CPython" and runtime["version"] == "3.12.10"
               and runtime["system"] == "Windows" and runtime["machine"] == "AMD64"
               and runtime["pointer_bits"] == 64 and runtime["system_site_packages"] is False
               and _same(runtime["executable"], executable) and _same(runtime["prefix"], prefix)
               and not _same(runtime["base_prefix"], prefix))
    if base is not None:
        matches = matches and _same(runtime["base_prefix"], base)
    if not matches:
        reasons.append(("RUNTIME_MISMATCH", subject))


def _pins(snapshot, phase, reasons):
    lock = _required(snapshot["lock_pin"], phase + ".lock_pin", reasons)
    if lock is not None and lock != _LOCK:
        reasons.append(("LOCK_PIN_MISMATCH", phase + ".lock_pin"))
    wheel = _required(snapshot["wheel_pin"], phase + ".wheel_pin", reasons)
    if wheel is not None and wheel != _WHEEL:
        reasons.append(("WHEEL_PIN_MISMATCH", phase + ".wheel_pin"))


def _pre_check(data):
    pre = data["pre"]
    if pre["cycle_id"] != data["cycle_id"]:
        return [("CHAIN_MISMATCH", "pre.binding")], {}
    reasons = []
    observed, _ = _nodes_check(pre["nodes"], "pre", reasons)
    if any(code == "PATH_INVALID" for code, _ in reasons):
        return reasons, observed
    _aliases(observed, "pre", reasons)
    if pre["target"]["state"] == "OBSERVED":
        reasons.append(("TARGET_COLLISION", "pre.target"))
    else:
        _required(pre["target"], "pre.target", reasons, True)
    _runtime_check(pre["launcher_runtime"], "pre.launcher_runtime", reasons)
    if any(code == "PATH_INVALID" for code, _ in reasons):
        return reasons, observed
    quiet = _required(pre["quiescence"], "pre.quiescence", reasons)
    if quiet is False:
        reasons.append(("OVERLAP_UNRESOLVED", "pre.quiescence"))
    _pins(pre, "pre", reasons)
    return reasons, observed


def _result_check(fact, phase, cycle, reasons):
    value = _required(fact, phase + ".result", reasons)
    if value is None:
        return
    if not _path_valid(value["executable"]) or not _path_valid(value["target"]):
        reasons.append(("PATH_INVALID", phase + ".result"))
        return
    creating = phase == "created"
    if (value["operation"] != ("CREATE_CANDIDATE" if creating else "INSTALL_LOCKED_WHEELS")
            or value["cycle_id"] != cycle or not _same(value["target"], _R)
            or not _same(value["executable"], _PATHS["launcher" if creating else "candidate_python"])):
        reasons.append(("CHAIN_MISMATCH", phase + ".result"))
        return
    if value["termination"] != "CONFIRMED" or value["ownership"] != "CONFIRMED":
        reasons.append(("RESULT_UNCONFIRMED", phase + ".result"))
    if value["exit_code"] != 0:
        reasons.append(("CREATE_FAILED" if creating else "INSTALL_FAILED", phase + ".result"))


def _layout_check(layout, phase, supplied, observed, old, reasons):
    cache_fact = supplied.get((_R + "/cache").lower())
    cache_missing = cache_fact is not None and cache_fact["state"] == "MISSING"
    for role in ("paddlex_cache", "paddle_cache", "scratch"):
        path = _PATHS[role]
        subject = phase + ".layout." + role
        node = _required(layout[role], subject, reasons, path not in old)
        if node is None:
            continue
        if cache_missing and role != "scratch":
            reasons.append(("LAYOUT_MISMATCH", subject))
            continue
        _node_check(node, path, "DIRECTORY", reasons, subject)
        observed[path] = node


def _post_check(data, phase, old):
    snapshot = data[phase]
    previous = data["pre" if phase == "created" else "created"]
    refs = [data["pre"]["snapshot_ref"]]
    if phase == "installed":
        refs.append(data["created"]["snapshot_ref"])
    if (snapshot["cycle_id"] != data["cycle_id"]
            or snapshot["parent_ref"] != previous["snapshot_ref"]
            or snapshot["snapshot_ref"] in refs):
        return [("CHAIN_MISMATCH", phase + ".binding")], {}
    reasons = []
    _result_check(snapshot["result"], phase, data["cycle_id"], reasons)
    if reasons:
        return reasons, {}
    needed = ("nodes", "runtime", "layout")
    if phase == "installed":
        needed += ("lock_pin", "wheel_pin", "installed_set")
    if any(snapshot[key] is None for key in needed):
        return [("INPUT_INVALID", "input")], {}
    observed, supplied = _nodes_check(snapshot["nodes"], phase, reasons, old)
    if any(code == "PATH_INVALID" for code, _ in reasons):
        return reasons, observed
    _layout_check(snapshot["layout"], phase, supplied, observed, old, reasons)
    if any(code == "PATH_INVALID" for code, _ in reasons):
        return reasons, observed
    _aliases(observed, phase, reasons)
    for path in old.keys() & observed.keys():
        if old[path]["object_id"] != observed[path]["object_id"]:
            reasons.append(("IDENTITY_CHANGED", path))
    base = data["pre"]["launcher_runtime"]["value"]["base_prefix"]
    _runtime_check(snapshot["runtime"], phase + ".runtime", reasons, True, base)
    if any(code == "PATH_INVALID" for code, _ in reasons):
        return reasons, observed
    if phase == "installed":
        _pins(snapshot, phase, reasons)
        installed = _required(snapshot["installed_set"], phase + ".installed_set", reasons)
        if installed is not None and (installed["locked_distribution_count"] != 74
                                      or installed["comparison_mismatches"]):
            reasons.append(("INSTALLED_SET_MISMATCH", phase + ".installed_set"))
    return reasons, observed


def _plan(stage, reasons=(), verdict="BLOCKED"):
    ordered = sorted(set(reasons), key=lambda item: (
        -1 if item[0] == "INPUT_INVALID" else _ORDER.index(item[0]), item[1]))
    return {
        "contract_id": CONTRACT_ID, "candidate_id": CANDIDATE_ID, "stage": stage,
        "verdict": verdict, "reasons": [{"code": code, "subject": subject} for code, subject in ordered],
        "next_step": {"BLOCKED": "NONE", "PLAN_CREATE": "CREATE_REQUIRES_SEPARATE_PACKET",
                      "PLAN_INSTALL": "INSTALL_REQUIRES_SEPARATE_PACKET",
                      "PLAN_REVIEW_PREPARATION": "SUBMIT_PREPARATION_FOR_REVIEW"}[verdict],
        "evidence_scope": "CALLER_SUPPLIED_CONSISTENCY_ONLY", "execute": False,
        "cleanup": "NONE", "partial_candidate": "KEEP_IF_PRESENT", "registered": False,
        "qualified": False, "available": False, "admission": False,
    }


def evaluate_preparation(stage, input):
    """Return a non-executable consistency plan, leaving all supplied facts intact.

    Strict builtin containers/types prevent caller hooks from becoming execution.
    Structural validation covers later records; semantic evaluation stops at the
    earliest reached blocker. In particular, nullable postdata is required only
    after the preceding phase and the current binding/action result pass.
    """
    safe_stage = stage if type(stage) is str and stage in _STAGES else None
    if safe_stage is None or not _input_shape(safe_stage, input):
        return _plan(safe_stage, [("INPUT_INVALID", "input")])
    reasons = []
    if (input["contract_id"] != CONTRACT_ID or input["candidate_id"] != CANDIDATE_ID
            or input["baseline"] != _BASELINE):
        reasons.append(("IDENTITY_MISMATCH", "identity"))
    for role, path in _PATHS.items():
        supplied = input["paths"][role]
        if not _path_valid(supplied):
            reasons.append(("PATH_INVALID", "paths." + role))
        elif not _same(supplied, path):
            reasons.append(("PATH_MISMATCH", "paths." + role))
    if reasons:
        return _plan(safe_stage, reasons)
    reasons, observed = _pre_check(input)
    if reasons:
        return _plan(safe_stage, reasons)
    if safe_stage == "PRE_CREATE":
        return _plan(safe_stage, verdict="PLAN_CREATE")
    reasons, observed = _post_check(input, "created", observed)
    if reasons:
        return _plan(safe_stage, reasons)
    if safe_stage == "POST_CREATE":
        return _plan(safe_stage, verdict="PLAN_INSTALL")
    reasons, _ = _post_check(input, "installed", observed)
    return _plan(safe_stage, reasons) if reasons else _plan(safe_stage, verdict="PLAN_REVIEW_PREPARATION")
