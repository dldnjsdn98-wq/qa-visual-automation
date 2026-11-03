"""Read-only post-edit PM r2 closure checkpoint; parent runs after YAML edits.

Use the established bundled Python with -I -S -B and no arguments. Reuses
check_policy.py's SafeLoader/duplicate-key and explicit-path reading approach,
without importing or running that checker. Only three named YAML documents and
four named review documents are read; only the four review documents are hashed.
Prior owner-package integrity results are reused, not re-audited here.

Assignment: medium (bounded metadata consistency); requested gpt-6-astra/high
under temporary policy ending 2026-10-02T16:50:00Z; actual model unverified.
No owner code execution, writes, discovery, retries, dispatch or gate activation.
"""

import hashlib
import json
import sys
from pathlib import Path


ROOT = Path("C:/Dev/qa-visual-automation")
PYTHON = Path("C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe")
YAML_FILES = tuple(".orchestration/" + name + ".yaml"
                   for name in ("TASKS", "PROJECT_STATE", "ACCEPTANCE"))
CAPABILITY = "PREP-DESKTOP-ISOLATION-CAPABILITY-001"
MANIFEST = "PREP-DESKTOP-ISOLATION-MANIFEST-001"
REVIEW = "REVIEW-DESKTOP-ISOLATION-PREPARATION-001"
PROOF = "PROOF-DESKTOP-EXPORT-001"
FINDINGS = {"R08-ISOLATION-PREP-%03d" % n for n in range(1, 4)}
R2_PINS = {
    "report": (".orchestration/reports/" + REVIEW + "-08-r2.md",
               "5fe5c69172f34a9ecefc72cdbef5103276304fddd7f96a96b17c751ed2020515", 28041),
    "handoff": (".orchestration/handoffs/" + REVIEW + "-08-r2.md",
                "450d7c28e0958d84f70f0eff680ea6f43d5be815d01942809358663aeabe8374", 10105),
}
INITIAL_PINS = {
    "report": (".orchestration/reports/" + REVIEW + "-08.md",
               "44ce670ef9db5f61221d1f7704d3e2a3746b01dd4d677ab81a4eb841cabb7478", None),
    "handoff": (".orchestration/handoffs/" + REVIEW + "-08.md",
                "2bf273ec616bed1b70da16737a6022902a693f93e3c49b121d7bd2415ad29db2", None),
}
ALLOWED_READS = set(YAML_FILES) | {
    pin[0] for pins in (R2_PINS, INITIAL_PINS) for pin in pins.values()
}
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
    require(isinstance(values, list) and len(values) == len(expected)
            and set(values) == expected, label + ": missing, duplicate or unexpected IDs")


def roles(state, key):
    values = state[key]
    require(isinstance(values, list), key + " must be a list")
    require(all(type(value) in (str, int) for value in values), key + ": invalid role type")
    normalized = [str(value).zfill(2) for value in values]
    require(len(normalized) == len(set(normalized)), key + ": duplicate roles")
    return set(normalized)


def verify_pins(submission, pins):
    verified = []
    for key, (relative, digest, size) in pins.items():
        require(submission[key] == relative, key + ": submission path differs")
        require(submission[key + "_sha256"] == digest, key + ": submission SHA256 differs")
        data = read(relative)
        require(hashlib.sha256(data).hexdigest() == digest, "SHA256 mismatch: " + relative)
        if size is not None:
            require(len(data) == size, "byte count mismatch: " + relative)
        # Existing schema uses flat SHA256 pins. If byte metadata is supplied,
        # ensure that it too agrees; a new byte field is not required.
        if key + "_bytes" in submission:
            declared = submission[key + "_bytes"]
            require(type(declared) is int and declared == len(data),
                    "declared byte count mismatch: " + relative)
        verified.append({"path": relative, "sha256": digest, "bytes": len(data)})
    return verified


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
    require(len(rows) == len(tasks) == 55, "expected 55 unique task IDs")
    for task_id in (CAPABILITY, MANIFEST, REVIEW):
        require(tasks[task_id]["status"] == "DONE", task_id + ": expected DONE")
        require(tasks[task_id]["review_result"] == "ACCEPTED", task_id + ": expected ACCEPTED")
    reviewer = tasks[REVIEW]
    findings = reviewer["required_findings"]
    exact_ids([finding["id"] for finding in findings], FINDINGS, "review required_findings")
    require(all(finding["status"] == "CLOSED" for finding in findings), "all three findings must be CLOSED")
    require(reviewer["r2_review_gate"]["status"] == "DONE", "r2_review_gate must be DONE")
    initial = reviewer["final_submission_20261001"]
    require(initial["result"] == "CHANGES_REQUESTED", "initial CHANGES_REQUESTED must be preserved")
    exact_ids(initial["required_findings"], FINDINGS, "initial review findings")
    active, waiting = (roles(state, key) for key in ("active_roles", "waiting_roles"))
    require(active == {"01"} and "08" in waiting and not active.intersection(waiting),
            "expected only 01 active and 08 waiting, without active/waiting overlap")
    require(type(state["current_phase"]) is int and state["current_phase"] == 3, "expected current_phase 3")
    require(state["desktop_preparation_r2_review_dispatch_20261002"]["status"] == "DONE",
            "PROJECT_STATE r2 review dispatch must be DONE")
    gate = acceptance["desktop_r2_independent_review_gate_20261002"]
    require(gate["status"] == "ACCEPTED_EXACT_R2_STATIC_PREPARATION", "ACCEPTANCE r2 gate differs")
    exact_ids(gate["findings_closed"], FINDINGS, "ACCEPTANCE findings_closed")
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
        require(all(criterion["status"] == "NOT_RUN" for criterion in criteria), label + " criteria must remain NOT_RUN")
    require(tasks[PROOF]["status"] == "BLOCKED", PROOF + " must remain BLOCKED")
    verified = verify_pins(reviewer["final_submission_r2_20261002"], R2_PINS)
    verified += verify_pins(initial, INITIAL_PINS)
    print(json.dumps({
        "result": "PASS_PM_R2_CLOSURE_METADATA_ONLY",
        "unique_yaml_documents": 3, "unique_task_ids": 55,
        "accepted_done_tasks": [CAPABILITY, MANIFEST, REVIEW],
        "findings_closed": sorted(FINDINGS), "initial_result": "CHANGES_REQUESTED",
        "active_roles": sorted(active), "reviewer_waiting": True,
        "phase_statuses": ["ACCEPTED", "ACCEPTED", "IN_PROGRESS"],
        "ac_not_run": 12, "proof_status": "BLOCKED", "review_documents_verified": verified,
        "owner_package_integrity": "PRIOR_RESULTS_REUSED_NOT_REHASHED",
        "assignment": {"difficulty": "medium", "requested_model": "gpt-6-astra",
                       "requested_reasoning_effort": "high", "actual_model": "unverified"},
        "not_run": ["owner scripts/imports/tests", "independent source review", "policy audit",
                    "native/runtime/fixture/copy/build/ACL/Git/dispatch/settings"],
        "limitations": "Sequential read-only checkpoint, not an atomic snapshot or execution qualification; no retries.",
    }, indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(json.dumps({"result": "FAIL_PM_R2_CLOSURE_METADATA_CHECK",
                          "error_type": type(error).__name__, "raw_error": str(error),
                          "retry": "NOT_ATTEMPTED"}, indent=2), file=sys.stderr)
        raise SystemExit(1)
