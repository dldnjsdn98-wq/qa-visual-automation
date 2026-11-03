"""PM01 bounded r3 contract-review dispatch checkpoint; parent reviews and runs.

Medium / gpt-6.1-sol / medium requested; actual unverified. NOT_RUN at
publication. Only three exact YAML files and three exact handoffs are data
inputs, each read once with byte bounds. The prior Q0 checker supplies parser
definitions via non-main runpy; its main is NOT_RUN. Established project
.venv PyYAML and bundled Python only. No owner imports, discovery, queries,
host/native/network, tests/probes, IPC/new runtime, fixture/copy/build, ACL,
Git/messages, writes, retry or bypass. PASS checks a sequential metadata
snapshot, never human approval authenticity, delivery, execution, model
attestation, policy admission or an independent review/activation gate.

Authoring note: a report-directory filename search encountered access-denied
temporary subdirectories; stopped that search without retry/bypass. Source
inspection only; this checker, prior main, parser and tests remain NOT_RUN.
The two authority inputs are the r3 human-policy packet and frozen ARCH r3
activation, plus the separately frozen new REVIEW r3 activation.
"""

import hashlib
import json
import re
import runpy
import sys
from pathlib import Path


ROOT = Path("C:/Dev/qa-visual-automation")
PYTHON = Path("C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe")
PARSER = ROOT / ".orchestration/reports/PM-q0-spec-dispatch-check-20261002-01.py"
YAML_FILES = tuple(".orchestration/" + name + ".yaml"
                   for name in ("TASKS", "PROJECT_STATE", "ACCEPTANCE"))
REVIEW_ACTIVATION = ".orchestration/handoffs/REVIEW-ARCH-HYPERV-READINESS-001-r3-01.md"
POLICY_KEY = "hyperv_internal_read_policy_r3_20261004"
PACKET = ".orchestration/handoffs/PM-hyperv-internal-read-policy-20261004-01.md"
ACTIVATION = ".orchestration/handoffs/ARCH-HYPERV-READINESS-001-r3-01.md"
PACKET_SHA = "f2fcf62244007cd25d9038387e5c303a5842f053293b6d0b0f615501cf252cf7"
ACTIVATION_SHA = "cac6b5171fd66a1ccfbf2fd277f968f679ee90c45e79bf5c57857d5f8534cc22"
APPROVAL = "01a10286-9858-7331-9ee6-49793299a1d7"
INITIAL_APPROVAL = "01a10286-3cdc-71c0-a9be-8bbe37a542dc"
QUESTION = "msg_0c83cb245ddae882016ac1286c4f1487d09b362d2281485b6d"
CHAIN = ("ARCH-HYPERV-READINESS-001", "REVIEW-ARCH-HYPERV-READINESS-001",
         "PREP-HYPERV-READINESS-001", "REVIEW-HYPERV-READINESS-001",
         "HYPERV-READINESS-001")
OWNERS = ("02", "08", "03", "08", "03")
EXPECTED_IDS = frozenset("""
ARCH-001 BACKEND-WEB-001 FRONTEND-WEB-001 REVIEW-WEB-001 ENV-P1-DB-001
ARCH-UPLOAD-001 PREP-BACKEND-UPLOAD-001 PREP-UPLOAD-001 FRONTEND-UPLOAD-CHECK-001
REVIEW-UPLOAD-PREP-001 REVIEW-ARCH-UPLOAD-001 BACKEND-UPLOAD-001 UPLOAD-001
FRONTEND-UPLOAD-001 FRONTEND-UPLOAD-VERIFY-001 REVIEW-UPLOAD-001
OCR-001 AUTO-001 RECORD-001 GRAPH-001 INTEGRATION-001 ARCH-OCR-001 PREP-OCR-001
PREP-BACKEND-OCR-001 PREP-FRONTEND-OCR-001 REVIEW-OCR-PREP-001 REVIEW-ARCH-OCR-001
BACKEND-OCR-001 FRONTEND-OCR-001 REVIEW-OCR-001 FRONTEND-OCR-VERIFY-001
REVIEW-OCR-HARNESS-POLICY-001 ARCH-OCR-HARNESS-001 REVIEW-ARCH-OCR-HARNESS-001
ARCH-DESKTOP-001 IMPACT-DESKTOP-BACKEND-001 IMPACT-DESKTOP-UI-001
IMPACT-DESKTOP-OCR-001 IMPACT-DESKTOP-UPLOAD-001 REVIEW-ARCH-DESKTOP-001
CONTRACT-DESKTOP-LOCAL-001 FEAS-DESKTOP-SHELL-001 FEAS-DESKTOP-OCR-PACKAGE-001
CONTRACT-DESKTOP-QUEUE-001 ARCH-DESKTOP-CONTRACT-001 REVIEW-DESKTOP-CONTRACT-001
PROOF-DESKTOP-EXPORT-001 REVIEW-DESKTOP-EXPORT-001 PLAN-DESKTOP-DEPENDENCY-COPY-001
REVIEW-DESKTOP-DEPENDENCY-COPY-001 ARCH-DESKTOP-PROOF-ISOLATION-001
REVIEW-DESKTOP-PROOF-ISOLATION-001 PREP-DESKTOP-ISOLATION-CAPABILITY-001
PREP-DESKTOP-ISOLATION-MANIFEST-001 REVIEW-DESKTOP-ISOLATION-PREPARATION-001
ARCH-DESKTOP-ISOLATION-ROUTE-001 REVIEW-DESKTOP-ISOLATION-ROUTE-001
ARCH-DESKTOP-Q0-SPEC-001 REVIEW-DESKTOP-Q0-SPEC-001 REVIEW-INITIAL-HOST-FACTS-001
INITIAL-HOST-FACTS-001 ARCH-HYPERV-READINESS-001 REVIEW-ARCH-HYPERV-READINESS-001
PREP-HYPERV-READINESS-001 REVIEW-HYPERV-READINESS-001 HYPERV-READINESS-001
""".split())
OLD_DONE = (
    "ARCH-DESKTOP-PROOF-ISOLATION-001", "REVIEW-DESKTOP-PROOF-ISOLATION-001",
    "PREP-DESKTOP-ISOLATION-CAPABILITY-001", "PREP-DESKTOP-ISOLATION-MANIFEST-001",
    "REVIEW-DESKTOP-ISOLATION-PREPARATION-001", "ARCH-DESKTOP-ISOLATION-ROUTE-001",
    "REVIEW-DESKTOP-ISOLATION-ROUTE-001", "ARCH-DESKTOP-Q0-SPEC-001",
    "REVIEW-DESKTOP-Q0-SPEC-001", "REVIEW-INITIAL-HOST-FACTS-001", "INITIAL-HOST-FACTS-001",
)
ARCH_R2_REPORT = "b369d9ae3ef6e81e8e3c6648bb7611b84a650bc8ea4c1791664086c4593796fb"
ARCH_R2_HANDOFF = "81672a8288c7f6cb43de3be305336d4b9158152e1ca2d73fc51f4287cce1c6f4"
AMENDMENT_R2 = "b924489c166b60386b360733fcee3db5c61afa4920f797980b2ed1d72a469977"
REVIEW_R2_REPORT = "6a6f23ede0a8e7908e9af1a0f58469389dae45926c3483089c19ba084d00aaa1"
REVIEW_R2_HANDOFF = "03f8acac98a4dbd147931d966f9cd7f82a7fb416cf07f905320b4677947a8796"
READ_LIMITS = {path: 2 * 1024 * 1024 for path in YAML_FILES}
READ_LIMITS.update({PACKET: 128 * 1024, ACTIVATION: 128 * 1024, REVIEW_ACTIVATION: 128 * 1024})
READS, READ_COUNTS = {}, {}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(relative):
    require(relative in READ_LIMITS, "outside exact data allowlist: " + str(relative))
    if relative not in READS:
        target = ROOT / relative
        require(target.resolve(strict=True) == target, "resolved path differs: " + relative)
        READ_COUNTS[relative] = 1
        with target.open("rb") as stream:
            data = stream.read(READ_LIMITS[relative] + 1)
        require(len(data) <= READ_LIMITS[relative], "byte bound exceeded: " + relative)
        READS[relative] = data
    return READS[relative]


def fields(record, expected, label):
    require(isinstance(record, dict), label + ": expected mapping")
    for key, value in expected.items():
        require(key in record and type(record[key]) is type(value) and record[key] == value,
                label + ": differs at " + key)


def tokens(value, expected, label):
    require(isinstance(value, str) and all(item in value for item in expected),
            label + ": missing preserved boundary")


def main():
    require(not sys.argv[1:], "usage: bundled-python -I -S -B this-checker.py")
    require(Path(sys.executable).resolve() == PYTHON.resolve(), "use established bundled Python")
    require(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode, "use -I -S -B")
    require(PARSER.resolve(strict=True) == PARSER, "parser dependency path differs")
    definitions = runpy.run_path(str(PARSER), run_name="_pm_hyperv_r3_review_dispatch_parser_definitions")
    loader = definitions["load_yaml_files"]
    loader.__globals__.update(ROOT=ROOT, YAML_FILES=YAML_FILES, read=read,
                              ALLOWED_READS=set(READ_LIMITS), READS=READS)
    exact_ids = definitions["exact_ids"]
    check_dependencies = definitions["check_dependencies"]
    tasks_doc, state, acceptance = loader()
    rows = tasks_doc["tasks"]
    require(isinstance(rows, list) and all(isinstance(row, dict) for row in rows),
            "tasks must be a list of mappings")
    require(len(EXPECTED_IDS) == 66, "checker expected ID count differs")
    exact_ids([row["id"] for row in rows], EXPECTED_IDS, "same 66 task IDs")
    tasks = {row["id"]: row for row in rows}
    for doc, label in zip((tasks_doc, state, acceptance), YAML_FILES):
        fields(doc[POLICY_KEY], {
            "status": "APPROVED_LIMITED_POLICY_AND_IMPLEMENTATION_WITH_EXISTING_GATES",
            "packet": PACKET, "packet_sha256": PACKET_SHA,
            "approval_user_message": APPROVAL,
            "approval_initial_user_message": INITIAL_APPROVAL,
            "approval_question_message": QUESTION, "actual_read_attempts": 0,
            "current_execution_admission":
                "PENDING_R3_CONTRACT_IMPLEMENTATION_AND_INDEPENDENT_REVIEWS",
        }, label + " r3 policy")
        tokens(doc[POLICY_KEY]["retained"],
               ("NO_GO", "NOT_RUN", "BLOCKED", "IN_PROGRESS", "ACCEPTED"),
               label + " preserved execution boundaries")

    packet, activation = read(PACKET), read(ACTIVATION)
    require(hashlib.sha256(packet).hexdigest() == PACKET_SHA, "r3 authority hash differs")
    require(hashlib.sha256(activation).hexdigest() == ACTIVATION_SHA, "r3 activation hash differs")
    for data, label in ((packet, "authority"), (activation, "activation")):
        tokens(data.decode("utf-8-sig"), (APPROVAL, INITIAL_APPROVAL, QUESTION),
               label + " declared approval references")

    dependencies = {}
    for task_id, owner, predecessor in zip(
            CHAIN, OWNERS, ("REVIEW-DESKTOP-Q0-SPEC-001",) + CHAIN[:-1]):
        task = tasks[task_id]
        require(type(task["owner"]) in (str, int) and str(task["owner"]).zfill(2) == owner,
                task_id + ": owner differs")
        fields(task, {"phase": 3, "actual_model": "unverified", "tests": []}, task_id)
        dependencies[task_id] = check_dependencies(task, tasks)
        require(dependencies[task_id] == [predecessor], task_id + ": chain differs")
    arch, review = (tasks[key] for key in CHAIN[:2])
    require(arch["status"] == "READY_FOR_REVIEW", "ARCH must be READY_FOR_REVIEW")
    require(review["status"] in ("READY", "IN_PROGRESS"), "REVIEW must be READY or IN_PROGRESS")
    for task in (arch, review):
        fields(task, {"last_accepted_revision": "r2", "last_accepted_review_result": "ACCEPTED",
                      "current_revision": "r3", "current_revision_review_result": "PENDING",
                      "review_result": "ACCEPTED",
                      "initial_review_result": "CHANGES_REQUESTED",
                      "review_scope": "EXACT_R2_STATIC_DOCUMENT_CORRECTION_ONLY;noexecutionqualification",
                      "execution_admission": "NOT_EXECUTABLE/PAYLOAD_ADMISSION_UNBOUND",
                      "closed_findings": ["HYR08-001"], "required_findings": []}, task["id"])
    fields(arch, {
        "r3_activation_handoff": ACTIVATION, "r3_activation_handoff_sha256": ACTIVATION_SHA,
        "r3_requested_model": "gpt-6.1-sol", "r3_requested_reasoning_effort": "high",
        "r3_actual_model": "unverified",
        "output_report": ".orchestration/reports/ARCH-HYPERV-READINESS-001-02-r2.md",
        "output_report_sha256": ARCH_R2_REPORT,
        "output_handoff": ".orchestration/handoffs/ARCH-HYPERV-READINESS-001-02-r2.md",
        "output_handoff_sha256": ARCH_R2_HANDOFF,
        "output_amendment": "docs/architecture/hyperv-readiness-amendment.md",
        "output_amendment_sha256": AMENDMENT_R2,
        "activation_handoff_sha256": "31ef3e2443beee0e04b0fcba9947769ef62e889733d1f2452588b5aaea7ecb59",
        "correction_handoff_sha256": "104f7ee65b75d5cf3d258e1fda671e4b575427d71dfd0bae5d3b2416ff48a0d2",
    }, "ARCH r3 / historical r2")
    fields(review, {
        "output_report": ".orchestration/reports/REVIEW-ARCH-HYPERV-READINESS-001-08-r2.md",
        "output_report_sha256": REVIEW_R2_REPORT,
        "output_handoff": ".orchestration/handoffs/REVIEW-ARCH-HYPERV-READINESS-001-08-r2.md",
        "output_handoff_sha256": REVIEW_R2_HANDOFF,
        "r2_activation_handoff_sha256": "c8dcb95f4340b510ab51116bf4f3521053d3258ec8c15686f1f68f060de84f99",
    }, "REVIEW historical r2")
    fields(arch, {
        "r3_delivery_status": "DELIVERED",
        "r3_execution_status": "COMPLETED_NO_ERROR",
        "r3_output_report": ".orchestration/reports/ARCH-HYPERV-READINESS-001-02-r3.md",
        "r3_output_report_sha256": "28f2c646d41c2e79abaaa90f670a4957406ce847491a08b146005266817b2232",
        "r3_output_handoff": ".orchestration/handoffs/ARCH-HYPERV-READINESS-001-02-r3.md",
        "r3_output_handoff_sha256": "cb41090b94c47dbf34ba8056e5d18fa287ea08e7738107506a0efa2745fc94dd",
        "r3_output_amendment": "docs/architecture/hyperv-readiness-amendment.md",
        "r3_output_amendment_sha256": "f25122df0d90d03a76c9d64d7df216f8b90de048ea954738ce062864308da0a4",
    }, "ARCH completed r3 submission metadata")
    fields(review, {
        "r3_activation_handoff": REVIEW_ACTIVATION,
        "r3_requested_model": "gpt-6.1-sol",
        "r3_requested_reasoning_effort": "high",
        "r3_actual_model": "unverified",
    }, "REVIEW current r3 dispatch metadata")
    require(review["r3_delivery_status"] in ("NOT_DISPATCHED", "DELIVERED"),
            "REVIEW r3 delivery differs")
    require(review["r3_execution_status"] in ("READY_TO_DISPATCH", "IN_PROGRESS_OBSERVED"),
            "REVIEW r3 execution differs")
    if review["r3_delivery_status"] == "NOT_DISPATCHED":
        require(review["status"] == "READY"
                and review["r3_execution_status"] == "READY_TO_DISPATCH",
                "undelivered review cannot have observed execution")
    if review["r3_execution_status"] == "IN_PROGRESS_OBSERVED":
        require(review["status"] == "IN_PROGRESS"
                and review["r3_delivery_status"] == "DELIVERED",
                "observed review requires delivered/in-progress metadata")
    review_digest = review["r3_activation_handoff_sha256"]
    require(isinstance(review_digest, str) and len(review_digest) == 64
            and all(char in "0123456789abcdef" for char in review_digest),
            "invalid frozen REVIEW r3 activation SHA256")
    review_data = read(REVIEW_ACTIVATION)
    require(hashlib.sha256(review_data).hexdigest() == review_digest,
            "named REVIEW r3 activation hash differs from frozen YAML metadata")
    review_text = review_data.decode("utf-8-sig")
    tokens(review_text, (APPROVAL, PACKET_SHA), "review handoff authority references")
    # Publication declarations only: never open/re-hash any of these inputs.
    owner_input_pins = (
        ("amendment", 35831, "f25122df0d90d03a76c9d64d7df216f8b90de048ea954738ce062864308da0a4"),
        ("before", 29589, AMENDMENT_R2),
        ("localnotes", 9074, "196c1322a5fc66032183c81ba90d0e2ec324a0a2afb6255cb614a5d3c33fad2d"),
        ("report", 11097, "28f2c646d41c2e79abaaa90f670a4957406ce847491a08b146005266817b2232"),
        ("handoff", 6079, "cb41090b94c47dbf34ba8056e5d18fa287ea08e7738107506a0efa2745fc94dd"),
    )
    # One physical table/list line pairs each hash with its whole byte number.
    # Commas and the established "35831bytes" convention are accepted.
    for label, size, digest in owner_input_pins:
        declarations = [line for line in review_text.splitlines() if digest in line]
        require(declarations, "review handoff missing owner input pin: " + label)
        size_pattern = r"(?<![0-9A-Za-z])(?:%s|%s)(?![0-9])" % (size, format(size, ","))
        require(any(re.search(size_pattern, line) for line in declarations),
                "review handoff owner hash/bytes not paired on declaration: " + label)

    for task_id in CHAIN[2:]:
        fields(tasks[task_id], {"status": "BLOCKED", "delivery_status": "NOT_DISPATCHED",
                              "execution_status": "NOT_STARTED", "requested_model": None,
                              "requested_reasoning_effort": None, "review_result": None}, task_id)
        for key in ("observed_turn", "activation_handoff", "activation_handoff_sha256"):
            require(tasks[task_id].get(key) in (None, ""), task_id + ": unexpected activation " + key)
    for task_id in OLD_DONE:
        require(tasks[task_id]["status"] == "DONE", task_id + ": historical DONE lost")
    for task_id in OLD_DONE[:-1]:
        require(tasks[task_id]["review_result"] == "ACCEPTED", task_id + ": historical acceptance lost")

    state_setup = state["guest_setup_next_step_20261003"]
    ac_setup = acceptance["guest_setup_next_step_20261003"]
    exact_ids(state_setup["current_tasks"], set(CHAIN), "same five scopes")
    fields(state_setup, {"actual_read_attempts": 0, "arch_r2_final_report_sha256": ARCH_R2_REPORT,
                        "arch_r2_final_handoff_sha256": ARCH_R2_HANDOFF,
                        "arch_r2_final_amendment_sha256": AMENDMENT_R2,
                        "amendment_review_r2_report_sha256": REVIEW_R2_REPORT,
                        "amendment_review_r2_handoff_sha256": REVIEW_R2_HANDOFF}, "state historical r2")
    fields(ac_setup, {"actual_read_attempts": 0, "arch_amendment_sha256": AMENDMENT_R2,
                     "r2_review_report_sha256": REVIEW_R2_REPORT,
                     "r2_review_handoff_sha256": REVIEW_R2_HANDOFF,
                     "r2_review_result": "ACCEPTED_EXACT_R2_STATIC_DOCUMENT_CORRECTION"},
           "acceptance historical r2")
    fields(state, {"current_phase": 3}, "state")
    fields(tasks["PROOF-DESKTOP-EXPORT-001"], {"status": "BLOCKED"}, "PROOF")
    phase_rows = acceptance["phases"]
    require(isinstance(phase_rows, list) and all(isinstance(row, dict) and
            type(row.get("phase")) is int for row in phase_rows), "invalid phase rows")
    phases = {row["phase"]: row for row in phase_rows}
    require(len(phases) == len(phase_rows), "duplicate phase IDs")
    for phase, status in ((1, "ACCEPTED"), (2, "ACCEPTED"), (3, "IN_PROGRESS")):
        fields(phases[phase], {"status": status}, "phase " + str(phase))
    for criteria, expected, label in (
        (phases[3]["criteria"], {"AC-P3-%02d" % n for n in range(1, 5)}, "P3"),
        (acceptance["desktop_transition"]["criteria"],
         {"AC-DESKTOP-%02d" % n for n in range(1, 9)}, "desktop"),
    ):
        require(isinstance(criteria, list) and all(isinstance(row, dict) for row in criteria),
                label + ": invalid criteria")
        exact_ids([row["id"] for row in criteria], expected, label + " criteria")
        require(all(row["status"] == "NOT_RUN" for row in criteria), label + ": NOT_RUN lost")
    q0 = acceptance["desktop_q0_spec_review_gate_20261003"]
    fields(q0, {"status": "ACCEPTED_EXACT_SPECIFICATION_AND_FINITE_NO_GO_PACKET_ONLY"}, "Q0")
    tokens(q0["owner_result"], ("NO_GO", "N4"), "full Q0 result")
    tokens(q0["remaining"], ("N4",), "full Q0 remaining")
    tokens(q0["runtime"], ("NOT_RUN", "NOT_MATERIALIZED", "executionGo=false"), "full Q0 runtime")
    tokens(tasks["ARCH-DESKTOP-Q0-SPEC-001"]["submission_result"],
           ("NO_GO", "N1-N4", "NOT_RUN"), "old Q0 task result")
    tokens(state_setup["unchanged"], ("NO_GO", "NOT_RUN", "BLOCKED"), "state Q0 boundary")
    tokens(ac_setup["acceptance"], ("NO_GO", "NOT_RUN", "BLOCKED"), "acceptance Q0 boundary")
    require(set(READS) == set(READ_LIMITS) and all(value == 1 for value in READ_COUNTS.values()),
            "exact six-file read accounting differs")
    print(json.dumps({
        "result": "PASS_PM_HYPERV_R3_REVIEW_DISPATCH_METADATA_ONLY", "unique_task_ids": 66,
        "chain_statuses": {key: tasks[key]["status"] for key in CHAIN},
        "dependencies": dependencies, "r3_delivery_metadata": review["r3_delivery_status"],
        "r3_execution_metadata": review["r3_execution_status"], "actual_read_attempts": 0,
        "authority_sha256": PACKET_SHA, "arch_activation_sha256": ACTIVATION_SHA,
        "review_activation_sha256": review_digest,
        "owner_input_declarations": [{"label": label, "bytes": size, "sha256": digest}
                                     for label, size, digest in owner_input_pins],
        "data_reads": {path: {"count": READ_COUNTS[path], "bytes": len(READS[path]),
                              "limit": READ_LIMITS[path]} for path in READ_LIMITS},
        "parser_dependency": str(PARSER), "prior_main": "NOT_RUN",
        "historical_r2_pins": "METADATA_MATCH_ONLY_NOT_REHASHED",
        "phase_statuses": ["ACCEPTED", "ACCEPTED", "IN_PROGRESS"],
        "ac_not_run": 12, "proof": "BLOCKED", "full_q0": "NO_GO_NOT_RUN",
        "assignment": {"difficulty": "medium", "requested_model": "gpt-6.1-sol",
                       "requested_reasoning_effort": "medium", "actual_model": "unverified"},
        "limitations": ["Sequential snapshot; not atomic or live evidence",
                        "Declared approval references are not human authority verification",
                        "No policy/execution/model proof or gate activation from PASS",
                        "Owner artifacts and old pins not followed or rehashed; prior results reused",
                        "No owner contract implementation review or behavioral tests"],
        "retry": "NOT_ATTEMPTED", "bypass": "NOT_ATTEMPTED",
    }, indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(json.dumps({"result": "FAIL_PM_HYPERV_R3_REVIEW_DISPATCH_METADATA_CHECK",
                          "error_type": type(error).__name__, "raw_error": str(error),
                          "data_read_counts": READ_COUNTS, "retry": "NOT_ATTEMPTED",
                          "bypass": "NOT_ATTEMPTED"}, indent=2), file=sys.stderr)
        raise SystemExit(1)
