"""Bounded read-only Hyper-V readiness metadata checkpoint for parent execution.

Support: medium / gpt-6.1-sol / medium requested; actual unverified.
Only six named data files are read, once each with byte bounds. The named prior
PM checker is a parser-definition dependency loaded by runpy under a non-main
name; its old main and owner sources are never run. Established PyYAML is the
only non-stdlib parser dependency. No discovery, host/native/network/VM calls,
fixture/copy/build/ACL/Git/messages, writes, retries or gate activation.
Parent source-reviews and runs after its metadata changes. PASS is metadata
consistency only, never live delivery, independent acceptance or Q0 admission.
"""

import hashlib
import json
import runpy
import sys
from pathlib import Path


ROOT = Path("C:/Dev/qa-visual-automation")
PYTHON = Path("C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe")
PARSER = ROOT / ".orchestration/reports/PM-q0-spec-dispatch-check-20261002-01.py"
YAML_FILES = tuple(".orchestration/" + name + ".yaml"
                   for name in ("TASKS", "PROJECT_STATE", "ACCEPTANCE"))
PACKET = ".orchestration/handoffs/PM-guest-setup-next-step-20261003-01.md"
ACTIVATION = ".orchestration/handoffs/ARCH-HYPERV-READINESS-001-01.md"
PACKET_SHA = "41eb4d909af78e39ece27ba905499d0a50e60e815c0cdd1fa728cf2cbf612cc1"
ACTIVATION_SHA = "31ef3e2443beee0e04b0fcba9947769ef62e889733d1f2452588b5aaea7ecb59"
APPROVAL = "01a10204-f7d6-7bd2-838d-dcdfe77f89d0"
QUESTION = "msg_010eb4eb99683f68016ac10261d5bc87d0b423a87f20b76f12"
QUESTION_TURN = "01a101f0-9213-7c71-96f0-0ba1cf20168c"
NEW_IDS = (
    "ARCH-HYPERV-READINESS-001", "REVIEW-ARCH-HYPERV-READINESS-001",
    "PREP-HYPERV-READINESS-001", "REVIEW-HYPERV-READINESS-001",
    "HYPERV-READINESS-001",
)
OLD_IDS = (
    "ARCH-DESKTOP-Q0-SPEC-001", "REVIEW-DESKTOP-Q0-SPEC-001",
    "REVIEW-INITIAL-HOST-FACTS-001", "INITIAL-HOST-FACTS-001",
)
OWNERS = ("02", "08", "03", "08", "03")
EFFORTS = ("high", "high", "high", "high", "medium")
STATUSES = {"READY", "IN_PROGRESS", "READY_FOR_REVIEW", "DONE", "BLOCKED"}
READ_LIMITS = {relative: 2 * 1024 * 1024 for relative in YAML_FILES}
READ_LIMITS.update({"AGENTS.md": 128 * 1024, PACKET: 9508, ACTIVATION: 64 * 1024})
READS = {}
READ_COUNTS = {}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(relative):
    require(relative in READ_LIMITS, "outside exact data allowlist: " + str(relative))
    if relative not in READS:
        target = ROOT / relative
        require(target.resolve(strict=True) == target, "resolved path differs: " + relative)
        with target.open("rb") as stream:
            data = stream.read(READ_LIMITS[relative] + 1)
        READ_COUNTS[relative] = READ_COUNTS.get(relative, 0) + 1
        require(len(data) <= READ_LIMITS[relative], "input exceeds byte bound: " + relative)
        READS[relative] = data
    return READS[relative]


def text(value, label):
    require(isinstance(value, str) and bool(value), label + ": expected nonempty text")
    return value


def tokens(value, expected, label):
    value = text(value, label)
    require(all(token in value for token in expected), label + ": missing preserved boundary")


def attempt_count(value, label):
    require(type(value) is int and 0 <= value <= 1, label + ": expected integer 0 or 1")
    return value


def dispatched(task):
    label = task["id"]
    delivery = text(task.get("delivery_status"), label + " delivery_status")
    if delivery == "NOT_DISPATCHED" or any(
            delivery.startswith("NOT_DISPATCHED" + sep) for sep in ("_", ";", " ")):
        require(task.get("requested_model") is None
                and task.get("requested_reasoning_effort") is None,
                label + ": undispatched requested model/effort must be null")
        for key in ("observed_turn", "activation_handoff", "activation_handoff_sha256",
                    "dispatch_clock_utc"):
            require(task.get(key) in (None, ""), label + ": undispatched has " + key)
        require(task["status"] in {"BLOCKED", "READY"}, label + ": activity without dispatch")
        require(task.get("execution_status") == "NOT_STARTED",
                label + ": undispatched execution must be NOT_STARTED")
        require(task.get("review_result") in (None, ""), label + ": undispatched review result")
        require(task.get("tests") == [], label + ": undispatched tests must be empty")
        return False
    require(delivery == "DELIVERED" or any(delivery.startswith("DELIVERED" + sep)
                                          for sep in ("_", ";", " ")),
            label + ": unknown delivery state; not inferred as dispatched")
    text(task.get("activation_handoff"), label + " activation_handoff")
    digest = text(task.get("activation_handoff_sha256"), label + " activation_handoff_sha256")
    require(len(digest) == 64 and all(char in "0123456789abcdef" for char in digest),
            label + ": invalid activation pin")
    # Paths/pins for later handoffs are metadata only, never followed or rehashed.
    return True


def accepted(task, label):
    require(task["status"] == "DONE" and task.get("review_result") == "ACCEPTED",
            label + ": predecessor independent DONE/ACCEPTED required")


def main():
    require(not sys.argv[1:], "usage: bundled-python -I -S -B this-checker.py")
    require(Path(sys.executable).resolve() == PYTHON.resolve(), "use established bundled Python")
    require(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode, "use -I -S -B")
    require(PARSER.resolve(strict=True) == PARSER, "parser dependency path differs")
    definitions = runpy.run_path(str(PARSER), run_name="_pm_hyperv_parser_definitions")
    loader = definitions["load_yaml_files"]
    # runpy's returned mapping is not relied on as the function global namespace.
    loader.__globals__.update(ROOT=ROOT, YAML_FILES=YAML_FILES, read=read,
                              ALLOWED_READS=set(READ_LIMITS), READS=READS)
    exact_ids = definitions["exact_ids"]
    check_dependencies = definitions["check_dependencies"]
    tasks_doc, state, acceptance = loader()
    rows = tasks_doc["tasks"]
    require(isinstance(rows, list) and all(isinstance(row, dict)
            and isinstance(row.get("id"), str) and row["id"] for row in rows),
            "tasks must contain nonempty string IDs")
    tasks = {row["id"]: row for row in rows}
    require(len(rows) == len(tasks) == 66, "expected 66 unique task IDs")
    require(set(NEW_IDS + OLD_IDS).issubset(tasks), "missing bounded scope or retained old task")

    agents = read("AGENTS.md").decode("utf-8-sig")
    tokens(agents, ("EXPIRED", "2026-10-03", "gpt-6.1-sol", "medium", "high", "unverified"),
           "live AGENTS restoration policy")
    packet, activation = read(PACKET), read(ACTIVATION)
    require(len(packet) == 9508 and hashlib.sha256(packet).hexdigest() == PACKET_SHA,
            "approved historical packet bytes/hash changed")
    require(hashlib.sha256(activation).hexdigest() == ACTIVATION_SHA, "ARCH activation hash changed")
    activation_text = activation.decode("utf-8-sig")
    tokens(activation_text, (APPROVAL, QUESTION, QUESTION_TURN, PACKET_SHA, "9508bytes"),
           "ARCH activation human approval binding")
    # The frozen packet's historical PROPOSED header is not the current approval state.
    setup_records = [doc["guest_setup_next_step_20261003"]
                     for doc in (tasks_doc, state, acceptance)]
    for record, label in zip(setup_records, YAML_FILES):
        require(record["packet"] == PACKET and record["packet_sha256"] == PACKET_SHA,
                label + ": approved packet binding differs")
        require(record["approval_user_message"] == APPROVAL, label + ": human approval changed")
        require(text(record["status"], label + " approval status").startswith("APPROVED_"),
                label + ": exact exception approval missing")
    state_setup, ac_setup = setup_records[1:]
    require(state_setup["packet_bytes"] == 9508, "state packet byte pin differs")
    require(state_setup["approval_question_message"] == ac_setup["approval_question_message"] == QUESTION,
            "exact approval question changed")
    require(state_setup["approval_question_turn"] == QUESTION_TURN, "approval question turn changed")
    require(state_setup["arch_activation_sha256"] == ACTIVATION_SHA, "state ARCH activation pin differs")
    exact_ids(state_setup["current_tasks"], set(NEW_IDS), "state five new scopes")
    counts = [attempt_count(record["actual_read_attempts"], label)
              for record, label in ((state_setup, "state attempts"), (ac_setup, "acceptance attempts"))]
    require(len(set(counts)) == 1, "actual read attempt records disagree")
    for record in (setup_records[0], tasks[NEW_IDS[-1]]):
        if "actual_read_attempts" in record:
            require(attempt_count(record["actual_read_attempts"], "task attempts") == counts[0],
                    "task actual read attempts disagree")

    dependencies, dispatches = {}, {}
    predecessors = (OLD_IDS[1],) + NEW_IDS[:-1]
    for task_id, owner, effort, predecessor in zip(NEW_IDS, OWNERS, EFFORTS, predecessors):
        task = tasks[task_id]
        require(task["status"] in STATUSES, task_id + ": unexpected task status")
        require(type(task.get("phase")) is int and task["phase"] == 3, task_id + ": expected phase 3")
        require(str(task["owner"]).zfill(2) == owner, task_id + ": owner differs")
        require(task["actual_model"] == "unverified", task_id + ": actual must remain unverified")
        require(task["difficulty"] == ("medium" if effort == "medium" else "high"),
                task_id + ": difficulty differs")
        dependencies[task_id] = check_dependencies(task, tasks)
        exact_ids(dependencies[task_id], {predecessor}, task_id + " dependency chain")
        dispatches[task_id] = dispatched(task)
        if dispatches[task_id]:
            require(task["requested_model"] == "gpt-6.1-sol"
                    and task["requested_reasoning_effort"] == effort,
                    task_id + ": dispatched request model/effort differs")
        if task["status"] != "BLOCKED":
            previous = tasks[predecessor]
            if owner == "08":
                require(previous["status"] in {"READY_FOR_REVIEW", "DONE"},
                        task_id + ": review needs predecessor submission")
                require(str(previous["owner"]).zfill(2) != owner,
                        task_id + ": reviewer must be independent of predecessor owner")
                text(previous.get("output_report"), task_id + " predecessor output_report")
                text(previous.get("output_report_sha256"), task_id + " predecessor output_report_sha256")
            else:
                accepted(previous, task_id)
                require(str(previous["owner"]).zfill(2) == "08", task_id + ": independent reviewer missing")
        # BLOCKED is valid after dispatch (UNKNOWN/exception/permission failure).
        # Its model request is preserved; no speculative activation or retry follows.
    arch = tasks[NEW_IDS[0]]
    require(dispatches[NEW_IDS[0]], "ARCH delivery must remain recorded even if now BLOCKED")
    require(arch["activation_handoff"] == ACTIVATION
            and arch["activation_handoff_sha256"] == ACTIVATION_SHA, "ARCH activation binding differs")
    if counts[0]:
        require(dispatches[NEW_IDS[-1]], "actual read attempt without delivery")
        accepted(tasks[NEW_IDS[-2]], "actual read attempt")
    if tasks[NEW_IDS[-1]]["status"] == "DONE":
        require(counts[0] == 1, "read completion requires one attempt")

    for task_id in OLD_IDS:
        require(tasks[task_id]["status"] == "DONE", task_id + ": old completion lost")
    for task_id in OLD_IDS[:-1]:
        require(tasks[task_id]["review_result"] == "ACCEPTED", task_id + ": old acceptance lost")
    require(tasks["PROOF-DESKTOP-EXPORT-001"]["status"] == "BLOCKED", "PROOF must remain BLOCKED")
    require(type(state["current_phase"]) is int and state["current_phase"] == 3, "current phase must remain 3")
    phase_rows = acceptance["phases"]
    require(isinstance(phase_rows, list), "phases must be a list")
    phases = {row["phase"]: row for row in phase_rows}
    require(len(phases) == len(phase_rows), "duplicate phase IDs")
    for phase, status in ((1, "ACCEPTED"), (2, "ACCEPTED"), (3, "IN_PROGRESS")):
        require(phases[phase]["status"] == status, "phase %s must remain %s" % (phase, status))
    for criteria, ids, label in (
        (phases[3]["criteria"], {"AC-P3-%02d" % n for n in range(1, 5)}, "P3"),
        (acceptance["desktop_transition"]["criteria"],
         {"AC-DESKTOP-%02d" % n for n in range(1, 9)}, "desktop"),
    ):
        exact_ids([row["id"] for row in criteria], ids, label + " criteria")
        require(all(row["status"] == "NOT_RUN" for row in criteria), label + ": NOT_RUN lost")
    q0 = acceptance["desktop_q0_spec_review_gate_20261003"]
    require(q0["status"] == "ACCEPTED_EXACT_SPECIFICATION_AND_FINITE_NO_GO_PACKET_ONLY",
            "old Q0 acceptance boundary changed")
    tokens(q0["owner_result"], ("NO_GO", "N4"), "old full Q0 result")
    tokens(q0["remaining"], ("N4",), "old N4 remains unestablished")
    tokens(q0["runtime"], ("NOT_RUN", "NOT_MATERIALIZED", "executionGo=false"), "full Q0 runtime")
    tokens(tasks[OLD_IDS[0]]["submission_result"], ("NO_GO", "N1-N4", "NOT_RUN"), "old Q0 task result")
    tokens(state_setup["distinct_policy_gap"], ("N4", "32", "64MiB", "30s"), "full Q0 policy gap")
    tokens(state_setup["unchanged"], ("NO_GO", "NOT_RUN", "BLOCKED"), "state full Q0 boundary")
    tokens(ac_setup["acceptance"], ("NO_GO", "NOT_RUN", "BLOCKED"), "acceptance full Q0 boundary")
    require(set(READS) == set(READ_LIMITS) and all(value == 1 for value in READ_COUNTS.values()),
            "exact data read accounting differs")
    print(json.dumps({
        "result": "PASS_PM_HYPERV_READINESS_METADATA_ONLY", "unique_task_ids": 66,
        "new_scope_statuses": {key: tasks[key]["status"] for key in NEW_IDS},
        "dependencies": dependencies, "dispatched": dispatches,
        "approval_user_message": APPROVAL, "actual_read_attempts": counts[0],
        "packet": {"path": PACKET, "sha256": PACKET_SHA, "bytes": len(packet)},
        "arch_activation": {"path": ACTIVATION, "sha256": ACTIVATION_SHA, "bytes": len(activation)},
        "data_reads": {key: {"count": READ_COUNTS[key], "bytes": len(READS[key]),
                             "limit": READ_LIMITS[key]} for key in READ_LIMITS},
        "parser_dependency": str(PARSER), "old_main": "NOT_RUN",
        "retained_old_done": list(OLD_IDS), "phase_statuses": ["ACCEPTED", "ACCEPTED", "IN_PROGRESS"],
        "desktop_p3_not_run": 12, "proof": "BLOCKED", "full_q0": "NO_GO_NOT_RUN_N4_RETAINED",
        "assignment": {"difficulty": "medium", "requested_model": "gpt-6.1-sol",
                       "requested_reasoning_effort": "medium", "actual_model": "unverified"},
        "not_run": ["owner sources/imports/tests", "host/native/network/VM queries",
                    "fixture/copy/build/ACL/Git/messages", "live delivery/model verification",
                    "new independent acceptance", "gate activation", "prior package rehash"],
        "limitations": "Sequential bounded metadata snapshot; later pins are metadata only; no retries or bypasses.",
    }, indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(json.dumps({"result": "FAIL_PM_HYPERV_READINESS_METADATA_CHECK",
                          "error_type": type(error).__name__, "raw_error": str(error),
                          "data_read_counts": READ_COUNTS, "retry": "NOT_ATTEMPTED",
                          "bypass": "NOT_ATTEMPTED"}, indent=2), file=sys.stderr)
        raise SystemExit(1)
