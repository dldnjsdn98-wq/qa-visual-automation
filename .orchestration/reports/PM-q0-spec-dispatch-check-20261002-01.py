"""Read-only Q0 specification dispatch metadata checkpoint; parent runs after edits.

Parser pattern reused from PM-isolation-route-dispatch-check-20261002-01.py;
that historical module is never imported, executed or modified. Read only the
three named YAML documents and exact new ARCH activation handoff; hash only that
handoff. Reuse prior closure/package integrity results without repeating reviews.

Support assignment: medium (bounded metadata consistency), requested
gpt-6-astra/high after PM tool-observed 14:40Z before 2026-10-02T16:50:00Z expiry;
actual model unverified. New ARCH metadata separately requires high difficulty.
No live delivery/model verification, policy execution, owner imports/tests,
discovery, native/host diagnostics/fixture/copy/ACL/Git/network/messages, writes,
retries or bypasses. This checkpoint neither dispatches work nor opens a gate.
"""

import hashlib
import json
import sys
from pathlib import Path


ROOT = Path("C:/Dev/qa-visual-automation")
PYTHON = Path("C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe")
YAML_FILES = tuple(".orchestration/" + name + ".yaml"
                   for name in ("TASKS", "PROJECT_STATE", "ACCEPTANCE"))
ARCH = "ARCH-DESKTOP-Q0-SPEC-001"
REVIEW = "REVIEW-DESKTOP-Q0-SPEC-001"
ROUTE_ARCH = "ARCH-DESKTOP-ISOLATION-ROUTE-001"
ROUTE_REVIEW = "REVIEW-DESKTOP-ISOLATION-ROUTE-001"
PREP_REVIEW = "REVIEW-DESKTOP-ISOLATION-PREPARATION-001"
PROOF = "PROOF-DESKTOP-EXPORT-001"
CLOSED_TASKS = (
    "ARCH-DESKTOP-PROOF-ISOLATION-001",
    "REVIEW-DESKTOP-PROOF-ISOLATION-001",
    "PREP-DESKTOP-ISOLATION-CAPABILITY-001",
    "PREP-DESKTOP-ISOLATION-MANIFEST-001",
    PREP_REVIEW, ROUTE_ARCH, ROUTE_REVIEW,
)
FINDINGS = {"R08-ISOLATION-PREP-%03d" % n for n in range(1, 4)}
HANDOFF = ".orchestration/handoffs/" + ARCH + "-01.md"
ALLOWED_READS = set(YAML_FILES) | {HANDOFF}
READS = {}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(relative):
    require(relative in ALLOWED_READS, "file outside exact read allowlist: " + str(relative))
    if relative not in READS:
        target = ROOT / relative
        require(target.resolve(strict=True) == target, "resolved path differs: " + relative)
        READS[relative] = target.read_bytes()
    return READS[relative]


def load_yaml_files():
    parser_root = ROOT / ".venv/Lib/site-packages"
    sys.path.insert(0, str(parser_root))
    import yaml  # Established data parser only; no owner imports or venv executable.

    require(Path(yaml.__file__).resolve().is_relative_to((parser_root / "yaml").resolve()),
            "unexpected PyYAML source")

    class UniqueLoader(yaml.SafeLoader):
        def construct_mapping(self, node, deep=False):
            self.flatten_mapping(node)
            result = {}
            for key_node, value_node in node.value:
                key = self.construct_object(key_node, deep=deep)
                require(key not in result, "duplicate YAML key at " + str(key_node.start_mark))
                result[key] = self.construct_object(value_node, deep=deep)
            return result

    documents = []
    for relative in YAML_FILES:
        try:
            document = yaml.load(read(relative).decode("utf-8-sig"), Loader=UniqueLoader)
            require(isinstance(document, dict), "expected YAML mapping")
        except Exception as error:
            raise ValueError(relative + ": " + str(error)) from error
        documents.append(document)
    return documents


def exact_ids(values, expected, label):
    require(isinstance(values, list) and all(isinstance(value, str) for value in values)
            and len(values) == len(expected) and set(values) == expected,
            label + ": missing, duplicate or unexpected IDs")


def roles(state, key):
    values = state[key]
    require(isinstance(values, list), key + " must be a list")
    require(all(type(value) in (str, int) for value in values), key + ": invalid role type")
    normalized = [str(value).zfill(2) for value in values]
    require(len(normalized) == len(set(normalized)), key + ": duplicate roles")
    return set(normalized)


def check_request(record, label):
    require(record["difficulty"] == "high", label + ": expected high difficulty")
    require(record["requested_model"] == "gpt-6-astra", label + ": expected requested gpt-6-astra")
    require(record["requested_reasoning_effort"] == "high", label + ": expected requested high")
    require(record["actual_model"] == "unverified", label + ": actual model must remain unverified")


def check_dependencies(task, tasks):
    dependencies = task["depends_on"]
    require(isinstance(dependencies, list) and dependencies,
            task["id"] + ": expected nonempty concrete depends_on list")
    require(all(isinstance(dep, str) and dep in tasks and dep != task["id"]
                for dep in dependencies), task["id"] + ": unknown, nonconcrete or self dependency")
    require(len(dependencies) == len(set(dependencies)), task["id"] + ": duplicate dependencies")
    return dependencies


def check_not_dispatched(task):
    # Require NOT_DISPATCHED explicitly, optionally followed by explanatory prose.
    fields = ("delivery_status", "dispatch_status", "delivery")
    declared = [task[key] for key in fields if key in task]
    require(declared, REVIEW + ": explicit NOT_DISPATCHED metadata required")
    for value in declared:
        require(isinstance(value, str) and (
            value == "NOT_DISPATCHED" or any(value.startswith("NOT_DISPATCHED" + separator)
                                            for separator in ("_", ";", " "))),
            REVIEW + ": unexpected delivery/dispatch metadata")
    for key in ("observed_turn", "activation_handoff", "activation_handoff_sha256"):
        require(task.get(key) in (None, ""), REVIEW + ": unexpected active dispatch evidence: " + key)
    require(task.get("review_result") in (None, ""), REVIEW + ": unexpected review result")
    return declared


def main():
    require(not sys.argv[1:], "usage: bundled-python -I -S -B this-checker.py")
    require(Path(sys.executable).resolve() == PYTHON.resolve(), "use established bundled Python")
    require(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode, "use -I -S -B")
    tasks_doc, state, acceptance = load_yaml_files()
    rows = tasks_doc["tasks"]
    require(isinstance(rows, list), "tasks must be a list")
    require(all(isinstance(row, dict) and isinstance(row.get("id"), str) for row in rows),
            "task IDs must be strings")
    tasks = {row["id"]: row for row in rows}
    require(len(rows) == len(tasks) == 59, "expected 59 unique task IDs")
    arch, review = tasks[ARCH], tasks[REVIEW]
    require(arch["status"] in ("READY", "IN_PROGRESS"), ARCH + ": expected READY or IN_PROGRESS")
    require(str(arch["owner"]).zfill(2) == "02", ARCH + ": expected owner 02")
    check_request(arch, ARCH)
    require(arch["tests"] == [], ARCH + ": tests must remain empty; no actual tests")
    require(arch.get("review_result") in (None, ""), ARCH + ": no review result before independent review")
    require(review["status"] == "BLOCKED", REVIEW + ": expected BLOCKED")
    require(str(review["owner"]).zfill(2) == "08", REVIEW + ": expected owner 08")
    nondispatch = check_not_dispatched(review)
    dependencies = {task["id"]: check_dependencies(task, tasks) for task in (arch, review)}
    require(ARCH in dependencies[REVIEW], REVIEW + ": must depend on new ARCH")
    require(REVIEW not in dependencies[ARCH], "new ARCH must not depend on its blocked review")
    require({ROUTE_ARCH, ROUTE_REVIEW}.issubset(dependencies[ARCH]),
            ARCH + ": must depend on both completed route tasks")

    for task_id in CLOSED_TASKS:
        require(tasks[task_id]["status"] == "DONE", task_id + ": expected DONE")
        require(tasks[task_id]["review_result"] == "ACCEPTED", task_id + ": expected ACCEPTED")
    closed_review = tasks[PREP_REVIEW]
    findings = closed_review["required_findings"]
    exact_ids([finding["id"] for finding in findings], FINDINGS, "closed review required_findings")
    require(all(finding["status"] == "CLOSED" for finding in findings), "three findings must remain CLOSED")
    require(closed_review["r2_review_gate"]["status"] == "DONE", "r2_review_gate must remain DONE")
    require(closed_review["final_submission_r2_20261002"]["result"] == "ACCEPTED",
            "r2 submission must remain ACCEPTED")
    initial = closed_review["final_submission_20261001"]
    require(initial["result"] == "CHANGES_REQUESTED", "initial CHANGES_REQUESTED must be preserved")
    exact_ids(initial["required_findings"], FINDINGS, "initial review findings")
    require(state["desktop_preparation_r2_review_dispatch_20261002"]["status"] == "DONE",
            "PROJECT_STATE r2 review dispatch must remain DONE")
    gate = acceptance["desktop_r2_independent_review_gate_20261002"]
    require(gate["status"] == "ACCEPTED_EXACT_R2_STATIC_PREPARATION", "r2 acceptance gate differs")
    exact_ids(gate["findings_closed"], FINDINGS, "ACCEPTANCE findings_closed")

    active, waiting = (roles(state, key) for key in ("active_roles", "waiting_roles"))
    require(active == {"01", "02"} and "08" in waiting and not active.intersection(waiting),
            "expected only 01/02 active and 08 waiting, without active/waiting overlap")
    require(type(state["current_phase"]) is int and state["current_phase"] == 3, "expected current_phase 3")
    phase_rows = acceptance["phases"]
    phases = {phase["phase"]: phase for phase in phase_rows}
    require(len(phases) == len(phase_rows), "duplicate phase IDs")
    for phase, status in ((1, "ACCEPTED"), (2, "ACCEPTED"), (3, "IN_PROGRESS")):
        require(phases[phase]["status"] == status, "phase %s must remain %s" % (phase, status))
    for criteria, expected, label in (
        (phases[3]["criteria"], {"AC-P3-%02d" % n for n in range(1, 5)}, "Phase 3"),
        (acceptance["desktop_transition"]["criteria"],
         {"AC-DESKTOP-%02d" % n for n in range(1, 9)}, "desktop"),
    ):
        exact_ids([criterion["id"] for criterion in criteria], expected, label + " criteria")
        require(all(criterion["status"] == "NOT_RUN" for criterion in criteria),
                label + " criteria must remain NOT_RUN")
    require(tasks[PROOF]["status"] == "BLOCKED", PROOF + " must remain BLOCKED")

    decision = state["desktop_isolation_policy_decision_20261002"]
    require(decision["status"] == "CONDITIONALLY_ADOPTED_FOR_Q0_SPEC_ONLY",
            "policy decision must be conditionally adopted for Q0 specification only")
    require(isinstance(decision["execution"], str) and decision["execution"].startswith("NOT_STARTED"),
            "policy decision execution must start with NOT_STARTED")
    require(acceptance["desktop_isolation_route_gate_20261002"]["status"]
            == "ACCEPTED_DESIGN_CONDITIONAL_DIRECTION_ONLY",
            "route acceptance must remain design and conditional direction only")

    require(arch["activation_handoff"] == HANDOFF, "ARCH activation handoff path differs")
    digest = arch["activation_handoff_sha256"]
    require(isinstance(digest, str) and len(digest) == 64
            and all(char in "0123456789abcdef" for char in digest), "invalid ARCH activation handoff SHA256")
    data = read(HANDOFF)
    require(hashlib.sha256(data).hexdigest() == digest, "ARCH activation handoff SHA256 mismatch")
    print(json.dumps({
        "result": "PASS_PM_Q0_SPEC_DISPATCH_METADATA_ONLY",
        "unique_yaml_documents": 3, "unique_task_ids": 59,
        "architecture_status": arch["status"], "architecture_difficulty": "high",
        "architecture_tests": [], "architecture_review_result": arch.get("review_result"),
        "review_status": "BLOCKED", "review_nondispatch_metadata": nondispatch,
        "new_task_dependencies": dependencies,
        "accepted_done_tasks": list(CLOSED_TASKS), "findings_closed": sorted(FINDINGS),
        "initial_result": "CHANGES_REQUESTED", "active_roles": sorted(active), "reviewer_waiting": True,
        "phase_statuses": ["ACCEPTED", "ACCEPTED", "IN_PROGRESS"], "current_phase": 3,
        "ac_not_run": 12, "proof_status": "BLOCKED",
        "policy_decision_status": decision["status"], "policy_execution_metadata": decision["execution"],
        "route_acceptance_status": acceptance["desktop_isolation_route_gate_20261002"]["status"],
        "activation_handoff_verified": {"path": HANDOFF, "sha256": digest, "bytes": len(data)},
        "prior_closure_and_package_integrity": "PRIOR_RESULTS_REUSED_NOT_REHASHED",
        "assignment": {"difficulty": "medium", "requested_model": "gpt-6-astra",
                       "requested_reasoning_effort": "high", "actual_model": "unverified"},
        "not_run": ["owner execution/imports/tests", "prior package hashing/reviews", "discovery",
                    "native/host diagnostics/fixture/copy/ACL/Git/network/messages", "independent review",
                    "live delivery/model verification", "actual policy/Q0 execution"],
        "limitations": "Sequential metadata checkpoint, not atomic or live evidence; no retries or bypasses.",
    }, indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(json.dumps({"result": "FAIL_PM_Q0_SPEC_DISPATCH_METADATA_CHECK",
                          "error_type": type(error).__name__, "raw_error": str(error),
                          "retry": "NOT_ATTEMPTED", "bypass": "NOT_ATTEMPTED"}, indent=2), file=sys.stderr)
        raise SystemExit(1)
