"""Default-disabled synthetic diagnostic join; no imports or live wiring.

Accepted components are supplied explicitly by trusted isolated test setup.
The six-field fake probe is never translated into guard Runtime or current
facts. Every current Fact is UNKNOWN even after a full synthetic PLAN_CREATE.
This seam is not an authenticated capability or a hostile-code sandbox.
"""

COMPOSITION_ID = "ocr31210-synthetic-precreate-composition-v1-20261013-01"
PROVENANCE = "SYNTHETIC_PRECREATE_COMPOSITION_TEST_ONLY"
SCOPE = "SYNTHETIC_PRECREATE_COMPOSITION_ONLY"
_COLLECTOR_ID = "ocr31210-precreate-collector-v1-20261009-01"
_CONTRACT_ID = "ocr31210-preparation-guard-v1-20261009-01"
_CANDIDATE_ID = "paddleocr-unified-medium-windows-amd64-cpython31210-candidate-v1"
_INVALID = object()
_COLLECTOR_KEYS = ("collector_id", "stage", "mode", "status", "evidence_scope",
    "live_binding", "live_authority", "real_observations", "current_quiescence",
    "current_child_termination", "facts", "plan", "requests", "responses", "issues")
_PLAN_KEYS = ("contract_id", "candidate_id", "stage", "verdict", "reasons", "next_step",
    "evidence_scope", "execute", "cleanup", "partial_candidate", "registered",
    "qualified", "available", "admission")
_FACT_FIELDS = ("target", "launcher_runtime", "quiescence", "lock_pin", "wheel_pin")


def _text(value, limit=160):
    return type(value) is str and 0 < len(value) <= limit and all(32 <= ord(c) <= 126 for c in value)


def _cycle(value):
    return (_text(value, 64) and value[0] in "abcdefghijklmnopqrstuvwxyz0123456789"
            and all(c in "abcdefghijklmnopqrstuvwxyz0123456789._-" for c in value))


def _labels(cycle, ref):
    return _cycle(cycle) and _text(ref) and ref.startswith("synthetic:")


def _keys(value, keys):
    return type(value) is dict and all(type(k) is str for k in value) and set(value) == set(keys)


def _clone(value, depth=0, budget=None):
    """Finite builtin-only detached diagnostic copy; never invoke caller hooks."""
    if budget is None:
        budget = [12000]
    budget[0] -= 1
    if budget[0] < 0 or depth > 16:
        return _INVALID
    kind = type(value)
    if value is None or kind is bool:
        return value
    if kind is int:
        return value if value.bit_length() <= 16384 else _INVALID
    if kind is str:
        return value if len(value) <= 4096 and all(32 <= ord(c) <= 126 for c in value) else _INVALID
    if kind is bytes:
        return value if len(value) <= 4096 else _INVALID
    if kind is list:
        if len(value) > 518:
            return _INVALID
        copied = [_clone(item, depth + 1, budget) for item in value]
        return _INVALID if any(item is _INVALID for item in copied) else copied
    if kind is dict:
        if len(value) > 64 or not all(_text(k) for k in value):
            return _INVALID
        copied = {k: _clone(item, depth + 1, budget) for k, item in value.items()}
        return _INVALID if any(item is _INVALID for item in copied.values()) else copied
    return _INVALID


def _same_typed(left, right):
    if type(left) is not type(right):
        return False
    if type(left) is dict:
        return set(left) == set(right) and all(_same_typed(left[k], right[k]) for k in left)
    if type(left) is list:
        return len(left) == len(right) and all(_same_typed(a, b) for a, b in zip(left, right))
    return left == right


def _unknown():
    return {"state": "UNKNOWN", "value": None, "source_ref": None}


def _outer(status="DISABLED", cycle=None, ref=None, issue=None):
    return {"composition_id": COMPOSITION_ID, "stage": "PRE_CREATE", "status": status,
        "evidence_scope": SCOPE, "provenance": PROVENANCE, "live_binding": "UNBOUND",
        "live_authority": False, "real_observations": False, "cycle_id": cycle,
        "snapshot_ref": ref, "issue": issue, "probe_result": None, "collector_result": None,
        "current_facts": None, "current_plan": None, "current_runtime": _unknown(),
        "current_paths": "UNKNOWN", "current_quiescence": "UNKNOWN",
        "current_child_termination": "UNKNOWN", "calls": [], "execute": False,
        "admission": False, "install_allowed": False, "registered": False,
        "qualified": False, "available": False, "cleanup": "NONE",
        "partial_candidate": "KEEP_IF_PRESENT"}


def _plan_shape(plan):
    return (_keys(plan, _PLAN_KEYS) and plan["contract_id"] == _CONTRACT_ID
        and plan["candidate_id"] == _CANDIDATE_ID and plan["stage"] == "PRE_CREATE"
        and type(plan["verdict"]) is str and plan["verdict"] in ("BLOCKED", "PLAN_CREATE")
        and plan["next_step"] == ("NONE" if plan["verdict"] == "BLOCKED" else "CREATE_REQUIRES_SEPARATE_PACKET")
        and plan["evidence_scope"] == "CALLER_SUPPLIED_CONSISTENCY_ONLY"
        and all(plan[k] is False for k in ("execute", "registered", "qualified", "available", "admission"))
        and plan["cleanup"] == "NONE" and plan["partial_candidate"] == "KEEP_IF_PRESENT"
        and type(plan["reasons"]) is list and len(plan["reasons"]) <= 64
        and all(_keys(item, ("code", "subject")) and _text(item["code"])
                and _text(item["subject"], 512) for item in plan["reasons"])
        and bool(plan["reasons"]) == (plan["verdict"] == "BLOCKED"))


def _fact_ref(fact):
    return (_keys(fact, ("state", "value", "source_ref"))
        and type(fact["state"]) is str and fact["state"] in ("OBSERVED", "MISSING", "UNKNOWN", "DENIED")
        and (fact["source_ref"] is None or (_text(fact["source_ref"])
                                             and fact["source_ref"].startswith("synthetic:"))))


def _collector_issue(value, cycle, ref, planned):
    if (not _keys(value, _COLLECTOR_KEYS) or value["collector_id"] != _COLLECTOR_ID
        or value["stage"] != "PRE_CREATE" or value["mode"] != "SYNTHETIC_ONLY"
        or type(value["status"]) is not str or value["status"] not in (
            "PARTIAL", "STOPPED", "COMPLETE", "RESPONSE_INVALID", "TRANSPORT_INVALID", "INPUT_INVALID")
        or value["evidence_scope"] != "SYNTHETIC_TRANSPORT_REPLAY_ONLY"
        or value["live_binding"] != "UNBOUND" or value["live_authority"] is not False
        or value["real_observations"] is not False or value["current_quiescence"] != "UNKNOWN"
        or value["current_child_termination"] != "UNKNOWN" or not _plan_shape(value["plan"])
        or type(value["requests"]) is not list or len(value["requests"]) > len(planned)
        or type(value["responses"]) is not list or len(value["responses"]) > len(value["requests"])
        or type(value["issues"]) is not list or len(value["issues"]) > 1
        or not all(_keys(item, ("code", "subject")) and _text(item["code"])
                   and _text(item["subject"], 512) for item in value["issues"])):
        return "COLLECTOR_ENVELOPE_INVALID"
    for index, request in enumerate(value["requests"]):
        if not _same_typed(request, planned[index]):
            return "COLLECTOR_CYCLE_MISMATCH"
    for index, response in enumerate(value["responses"]):
        if not _keys(response, ("request", "fact")) or not _fact_ref(response["fact"]):
            return "COLLECTOR_ENVELOPE_INVALID"
        if not _same_typed(response["request"], planned[index]):
            return "COLLECTOR_CYCLE_MISMATCH"
    data = value["facts"]
    if data is None:
        return None
    if (not _keys(data, ("contract_id", "candidate_id", "cycle_id", "paths", "baseline", "pre", "created", "installed"))
        or not _keys(data["pre"], ("cycle_id", "snapshot_ref", "nodes") + _FACT_FIELDS)
        or data["created"] is not None or data["installed"] is not None
        or type(data["pre"]["nodes"]) is not list or len(data["pre"]["nodes"]) > 64):
        return "COLLECTOR_ENVELOPE_INVALID"
    if data["cycle_id"] != cycle or data["pre"]["cycle_id"] != cycle or data["pre"]["snapshot_ref"] != ref:
        return "COLLECTOR_CYCLE_MISMATCH"
    if not all(_fact_ref(data["pre"][field]) for field in _FACT_FIELDS):
        return "COLLECTOR_ENVELOPE_INVALID"
    if not all(_keys(node, ("subject", "fact")) and _text(node["subject"], 512)
               and _fact_ref(node["fact"]) for node in data["pre"]["nodes"]):
        return "COLLECTOR_ENVELOPE_INVALID"
    return None


def _unknown_input(data):
    # Keep only planning identity/paths/labels; discard EVERY synthetic Fact.
    current = _clone(data)
    for node in current["pre"]["nodes"]:
        node["fact"] = _unknown()
    for field in _FACT_FIELDS:
        current["pre"][field] = _unknown()
    return current


class SyntheticPrecreateServices:
    """Explicit accepted-module/test-object seams; no imports or native defaults."""

    def __init__(self, adapter_module, collector_module, guard_module, probe_adapter, transport):
        self._probe_type = adapter_module.ProbeReceiptAdapter
        self._collector_type = collector_module.PreCreateCollector
        self._transport_type = collector_module.SyntheticTransport
        self.probe = probe_adapter
        self.transport = transport
        self.collector = self._collector_type(transport)
        self.validate_probe = adapter_module.validate_outer_result
        self.requests = collector_module.precreate_requests
        self.guard = guard_module.evaluate_preparation
        self._consumed = False

    def _valid(self):
        return (type(self.probe) is self._probe_type and type(self.transport) is self._transport_type
                and type(self.collector) is self._collector_type)


class SyntheticPrecreateComposition:
    def __init__(self, services=None):
        self._services = services
        self._used = False

    def collect_fake(self, cycle_id=None, snapshot_ref=None, max_polls=1):
        if self._services is None:
            return _outer()
        service = self._services
        if type(service) is not SyntheticPrecreateServices or not service._valid():
            return _outer("STOPPED", issue="SERVICES_INVALID")
        cycle = cycle_id if _cycle(cycle_id) else None
        ref = snapshot_ref if _text(snapshot_ref) and snapshot_ref.startswith("synthetic:") else None
        if self._used or service._consumed:
            return _outer("STOPPED", cycle, ref, "COMPOSITION_CONSUMED")
        if not _labels(cycle_id, snapshot_ref) or type(max_polls) is not int or not 1 <= max_polls <= 512:
            return _outer("STOPPED", cycle, ref, "INPUT_INVALID")
        self._used = service._consumed = True
        result = _outer("STOPPED", cycle, ref)
        result["calls"].append("probe.collect_fake")
        try:
            probe = _clone(service.probe.collect_fake(cycle, max_polls))
            probe_valid = probe is not _INVALID and service.validate_probe(probe) is True
        except Exception:
            result["issue"] = "PROBE_EXCEPTION"
            return result
        if not probe_valid:
            result["issue"] = "PROBE_ENVELOPE_INVALID"
            return result
        if probe["status"] == "DISABLED":
            result["probe_result"] = probe
            result["issue"] = "PROBE_DISABLED"
            return result
        if probe["cycle_id"] != cycle:
            result["issue"] = "PROBE_CYCLE_MISMATCH"
            return result
        result["probe_result"] = probe
        if probe["status"] != "COMPLETE_FAKE_ONLY":
            result["issue"] = probe["issue"]
            return result
        result["calls"].append("collector.collect")
        try:
            collected = _clone(service.collector.collect(cycle, ref))
            planned = _clone(service.requests(cycle, ref))
            issue = ("COLLECTOR_ENVELOPE_INVALID" if collected is _INVALID or type(planned) is not list
                     else _collector_issue(collected, cycle, ref, planned))
        except Exception:
            result["issue"] = "COLLECTOR_EXCEPTION"
            return result
        if issue is not None:
            result["issue"] = issue
            return result
        result["calls"].append("guard.validate_synthetic")
        try:
            checked = _clone(service.guard("PRE_CREATE", _clone(collected["facts"])))
        except Exception:
            result["issue"] = "GUARD_EXCEPTION"
            return result
        if (checked is _INVALID or not _plan_shape(checked) or not _same_typed(checked, collected["plan"])
            or (collected["facts"] is not None and any(r["code"] == "INPUT_INVALID" for r in checked["reasons"]))):
            result["issue"] = "COLLECTOR_PLAN_INVALID"
            return result
        result["collector_result"] = collected
        if collected["facts"] is None:
            result["issue"] = "COLLECTOR_STOPPED"
            return result
        current = _unknown_input(collected["facts"])
        result["current_facts"] = current
        result["calls"].append("guard.evaluate_current")
        try:
            plan = _clone(service.guard("PRE_CREATE", _clone(current)))
        except Exception:
            result["issue"] = "GUARD_EXCEPTION"
            return result
        if (plan is _INVALID or not _plan_shape(plan) or plan["verdict"] != "BLOCKED"
            or not all(r["code"] == "EVIDENCE_UNKNOWN" for r in plan["reasons"])):
            result["issue"] = "GUARD_RESULT_INVALID"
            return result
        result.update(status="BLOCKED", issue="CURRENT_EVIDENCE_UNBOUND", current_plan=plan)
        return result
