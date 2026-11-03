"""Disabled live binding; bounded PRE_CREATE synthetic response replay only.

The sole dependency is the accepted pure preparation guard. There is no live
transport, callback, CLI, environment switch, observation, retry or cleanup.
SyntheticTransport holds inert builtin data; it is not an execution capability.
Even a PLAN_CREATE from replay leaves current live facts UNKNOWN and action0.
"""

from .preparation_guard import evaluate_preparation


COLLECTOR_ID = "ocr31210-precreate-collector-v1-20261009-01"
_SCOPE = "SYNTHETIC_TRANSPORT_REPLAY_ONLY"
_CONTRACT_ID = "ocr31210-preparation-guard-v1-20261009-01"
_CANDIDATE_ID = "paddleocr-unified-medium-windows-amd64-cpython31210-candidate-v1"
_P = "C:/Dev/qa-visual-automation"
_B = _P + "/.pytest_cache/phase3-ocr-05"
_R = _B + "/prototype-native-runtime-candidate-cpython31210"
_PATHS = {
    "project": _P,
    "candidate": _R,
    "launcher": _P + "/.venv/Scripts/python.exe",
    "candidate_python": _R + "/Scripts/python.exe",
    "wheelhouse": _B + "/windows-wheelhouse",
    "lock": _P + "/worker/ocr/requirements-windows.lock",
    "wheel_manifest": _B + "/windows-wheel-manifest.json",
    "model_root": _B + "/model-cache/official_models",
    "paddlex_cache": _R + "/cache/paddlex",
    "paddle_cache": _R + "/cache/paddle",
    "scratch": _R + "/scratch",
}
_BASELINE = {
    "profile_id": "paddleocr-unified-medium-windows-amd64-cpython312-v1",
    "canonical_digest": "39917d5bf35cd7b538ecd38db6f5c26604cda8370faae0069aa1acc1d2bde916",
    "qualification_platform": "Windows-AMD64-CPython3.12.14",
}
_INVALID = object()


def _text(value, limit):
    return type(value) is str and 0 < len(value) <= limit and all(
        32 <= ord(char) <= 126 for char in value
    )


def _labels(cycle_id, snapshot_ref):
    return (
        _text(cycle_id, 64)
        and cycle_id[0] in "abcdefghijklmnopqrstuvwxyz0123456789"
        and all(char in "abcdefghijklmnopqrstuvwxyz0123456789._-" for char in cycle_id)
        and _text(snapshot_ref, 160)
        and snapshot_ref.startswith("synthetic:")
        and len(snapshot_ref) > len("synthetic:")
    )


def _clone(value, depth=0, budget=None):
    """Copy only bounded exact builtin data without invoking caller hooks."""
    if budget is None:
        budget = [2048]
    budget[0] -= 1
    if budget[0] < 0 or depth > 12:
        return _INVALID
    kind = type(value)
    if value is None or kind is bool:
        return value
    if kind is int:
        return value if -(2**63) <= value < 2**63 else _INVALID
    if kind is str:
        return value if len(value) <= 512 and all(32 <= ord(c) <= 126 for c in value) else _INVALID
    if kind is list:
        if len(value) > 64:
            return _INVALID
        result = []
        for item in value:
            copied = _clone(item, depth + 1, budget)
            if copied is _INVALID:
                return _INVALID
            result.append(copied)
        return result
    if kind is dict:
        if len(value) > 64:
            return _INVALID
        result = {}
        for key, item in value.items():
            if not _text(key, 160):
                return _INVALID
            budget[0] -= 1
            copied = _clone(item, depth + 1, budget)
            if copied is _INVALID:
                return _INVALID
            result[key] = copied
        return result
    return _INVALID


def _keys(value, keys):
    return type(value) is dict and all(type(key) is str for key in value) and set(value) == set(keys)


def _node_subjects():
    """Finite section4 PRE_CREATE union; no discovery or model-root subject."""
    subjects = set()
    for directory in (_B, _P + "/.venv/Scripts", _PATHS["wheelhouse"], _P + "/worker/ocr"):
        subjects.add("C:/")
        prefix = "C:"
        for component in directory[3:].split("/"):
            prefix += "/" + component
            subjects.add(prefix)
    subjects.update(_PATHS[role] for role in ("launcher", "lock", "wheel_manifest"))
    return sorted(subjects)


def precreate_requests(cycle_id, snapshot_ref):
    """Return fake requests only; invalid labels produce None and no calls."""
    if not _labels(cycle_id, snapshot_ref):
        return None
    subjects = [("TARGET", _R)]
    subjects.extend(("NODE", subject) for subject in _node_subjects())
    subjects.extend((operation, "pre." + field) for operation, field in (
        ("LAUNCHER_RUNTIME", "launcher_runtime"), ("QUIESCENCE", "quiescence"),
        ("LOCK_PIN", "lock_pin"), ("WHEEL_PIN", "wheel_pin"),
    ))
    return [{
        "collector_id": COLLECTOR_ID, "evidence_scope": _SCOPE,
        "contract_id": _CONTRACT_ID, "candidate_id": _CANDIDATE_ID,
        "cycle_id": cycle_id, "snapshot_ref": snapshot_ref,
        "ordinal": ordinal, "operation": operation, "subject": subject,
    } for ordinal, (operation, subject) in enumerate(subjects)]


def _unknown():
    return {"state": "UNKNOWN", "value": None, "source_ref": None}


def _seed(cycle_id, snapshot_ref):
    return {
        "contract_id": _CONTRACT_ID, "candidate_id": _CANDIDATE_ID,
        "cycle_id": cycle_id, "paths": dict(_PATHS), "baseline": dict(_BASELINE),
        "pre": {
            "cycle_id": cycle_id, "snapshot_ref": snapshot_ref,
            "nodes": [{"subject": subject, "fact": _unknown()} for subject in _node_subjects()],
            "target": _unknown(), "launcher_runtime": _unknown(), "quiescence": _unknown(),
            "lock_pin": _unknown(), "wheel_pin": _unknown(),
        },
        "created": None, "installed": None,
    }


def _put_fact(data, request, fact):
    # Arguments were copied/validated as exact bounded builtins before reaching
    # this helper. Unknown responses never manufacture absence or a prior PASS.
    if request["operation"] == "NODE":
        for record in data["pre"]["nodes"]:
            if record["subject"] == request["subject"]:
                record["fact"] = _clone(fact)
                return
    else:
        field = {
            "TARGET": "target", "LAUNCHER_RUNTIME": "launcher_runtime",
            "QUIESCENCE": "quiescence", "LOCK_PIN": "lock_pin", "WHEEL_PIN": "wheel_pin",
        }[request["operation"]]
        data["pre"][field] = _clone(fact)


def _bound_fact(response, request):
    if not _keys(response, ("request", "fact")):
        return False
    echoed = response["request"]
    if not _keys(echoed, request):
        return False
    # Dict equality treats bool and int as equal: keep the ordinal an exact int.
    if type(echoed["ordinal"]) is not int or echoed != request:
        return False
    fact = response["fact"]
    if not _keys(fact, ("state", "value", "source_ref")):
        return False
    if fact["state"] in ("OBSERVED", "MISSING"):
        ref = fact["source_ref"]
        if not _text(ref, 160) or not ref.startswith("synthetic:") or len(ref) <= 10:
            return False
    return True


def _result(status, mode, data=None, requests=None, responses=None, issue=None):
    return {
        "collector_id": COLLECTOR_ID, "stage": "PRE_CREATE", "mode": mode,
        "status": status, "evidence_scope": _SCOPE,
        "live_binding": "UNBOUND", "live_authority": False, "real_observations": False,
        "current_quiescence": "UNKNOWN", "current_child_termination": "UNKNOWN",
        "facts": data, "plan": evaluate_preparation("PRE_CREATE", data),
        "requests": [] if requests is None else requests,
        "responses": [] if responses is None else responses,
        "issues": [] if issue is None else [{"code": issue[0], "subject": issue[1]}],
    }


class SyntheticTransport:
    """Inert replay data only. No send/read/execute method or live fallback.

    The type check in collection excludes subclasses/duck types/callables.
    Replays are deterministic; there is no reusable live attempt grant/cursor.
    """

    __slots__ = ("_responses",)

    def __init__(self, responses):
        self._responses = _clone(responses) if type(responses) is list else _INVALID


class PreCreateCollector:
    """Default construction is inert; collect supports exact fake replay only."""

    __slots__ = ("_transport",)

    def __init__(self, transport=None):
        self._transport = transport

    def collect(self, cycle_id=None, snapshot_ref=None):
        return collect_precreate(cycle_id, snapshot_ref, transport=self._transport)


def collect_precreate(cycle_id=None, snapshot_ref=None, *, transport=None):
    """Translate finite fake responses into a non-executable consistency plan.

    This is not an executable live packet. A future observer must separately
    establish authenticated/current Windows node identities/no-link ancestry,
    launcher runtime/payload observations, and owned-child quiescence/termination
    with bounded result return. Those methods and authority are unbound here.
    """
    if transport is None:
        return _result("DISABLED", "DISABLED", issue=("TRANSPORT_REQUIRED", "transport"))
    if type(transport) is not SyntheticTransport:
        return _result("TRANSPORT_INVALID", "DISABLED", issue=("TRANSPORT_INVALID", "transport"))
    planned = precreate_requests(cycle_id, snapshot_ref)
    if planned is None:
        return _result("INPUT_INVALID", "SYNTHETIC_ONLY", issue=("INPUT_INVALID", "input"))
    replay = _clone(transport._responses)
    if type(replay) is not list or len(replay) > len(planned):
        return _result("TRANSPORT_INVALID", "SYNTHETIC_ONLY", issue=("TRANSPORT_INVALID", "transport"))
    data = _seed(cycle_id, snapshot_ref)
    requests, responses = [], []
    for index, request in enumerate(planned):
        requests.append(_clone(request))
        if index >= len(replay):
            return _result("PARTIAL", "SYNTHETIC_ONLY", data, requests, responses,
                           ("RESPONSE_MISSING", request["subject"]))
        response = replay[index]
        responses.append(_clone(response))
        if not _bound_fact(response, request):
            return _result("RESPONSE_INVALID", "SYNTHETIC_ONLY", data, requests, responses,
                           ("RESPONSE_INVALID", request["subject"]))
        proposed = _clone(data)
        _put_fact(proposed, request, response["fact"])
        plan = evaluate_preparation("PRE_CREATE", proposed)
        if any(reason["code"] == "INPUT_INVALID" for reason in plan["reasons"]):
            return _result("RESPONSE_INVALID", "SYNTHETIC_ONLY", data, requests, responses,
                           ("RESPONSE_INVALID", request["subject"]))
        data = proposed
        if (response["fact"]["state"] == "UNKNOWN"
                or any(reason["code"] != "EVIDENCE_UNKNOWN" for reason in plan["reasons"])):
            return _result("STOPPED", "SYNTHETIC_ONLY", data, requests, responses,
                           ("PRECONDITION_BLOCKED", request["subject"]))
    return _result("COMPLETE", "SYNTHETIC_ONLY", data, requests, responses)
