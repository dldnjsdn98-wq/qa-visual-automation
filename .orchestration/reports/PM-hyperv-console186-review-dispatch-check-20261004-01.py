"""CHECKPOINT-CONSOLE186-REVIEW-DISPATCH-20261004-01.
Parent-run metadata checker; authoring execution/checkpoint/tests NOT_RUN.
Requested gpt-6.1-sol/medium; actual unverified. Only established Python -I -S -B.
Copied safe definitions, never old main/import/runpy. Exactly three bounded
no-link YAML reads and two exact PM intake JSON reads; no owner rehash.
No owner execution/imports/tests, probes, installs, messages, writes or retries.
Sequential metadata evidence only; no human provenance validation or activation.
"""
import json
import os
import stat
import sys
from pathlib import Path

ROOT = Path("C:/Dev/qa-visual-automation")
PYTHON = Path("C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe")
YAML_FILES = (".orchestration/TASKS.yaml", ".orchestration/PROJECT_STATE.yaml",
              ".orchestration/ACCEPTANCE.yaml")
MANIFEST = ".orchestration/reports/PM-hyperv-console186-current-intake-20261004-01.json"
RECEIPT = ".orchestration/reports/PM-hyperv-console186-current-intake-result-20261004-01.json"
POLICY_KEY = "hyperv_internal_read_policy_r3_20261004"
ADMISSION = "PENDING_INDEPENDENT_IMPLEMENTATION_REVIEW_AND_EXACT_PM_ACTIVATION"
SUBMISSION_STATUS = "SOURCE_SUBMISSION_WITH_ENVIRONMENT_FAILED_FAKE_VERIFICATION"
REVIEW_ACTIVATION = ".orchestration/handoffs/REVIEW-ARCH-HYPERV-READINESS-001-r3-01.md"
CHAIN = ("ARCH-HYPERV-READINESS-001", "REVIEW-ARCH-HYPERV-READINESS-001",
         "PREP-HYPERV-READINESS-001", "REVIEW-HYPERV-READINESS-001", "HYPERV-READINESS-001")
OWNERS = ("02", "08", "03", "08", "03")
READ_LIMITS = {path: 2 * 1024 * 1024 for path in YAML_FILES}
READ_LIMITS.update({MANIFEST: 128 * 1024, RECEIPT: 128 * 1024})
READS, READ_COUNTS = {}, {}
SUBMISSION = {
    "status": SUBMISSION_STATUS,
    "owner_turn": "01a10653-a581-7771-bb0c-68ce52f73aed",
    "launcher_receipt": "d1c637", "pytest_attempts": 1, "pytest_exit_code": 1,
    "suite_started": False, "collected": None, "passed": None, "failed": None,
    "case_count": 18, "tests": "NOT_RUN", "retry_count": 0,
    "final_source_tests": "NOT_RUN", "actual_management_reads": 0,
    "grant": "UNCONSUMED", "pin_intake_status": "PASS", "pin_file_count": 12,
    "pin_total_bytes": 182501,
    "pin_manifest": ".orchestration/reports/PM-hyperv-prep-intake-20261004-01.json",
    "pin_result": ".orchestration/reports/PM-hyperv-prep-intake-result-20261004-01.json",
}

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

def require(condition, message):
    if not condition:
        raise ValueError(message)


def no_link(path, directory=False):
    """Inspect only named components; never enumerate or follow reparse points."""
    require(path.is_absolute(), "absolute path required")
    for component in reversed((path,) + tuple(path.parents)):
        info = component.lstat()
        require(not stat.S_ISLNK(info.st_mode) and not
                (getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT),
                "link/reparse point rejected: " + str(component))
        if component != path or directory:
            require(stat.S_ISDIR(info.st_mode), "expected named directory: " + str(component))
        else:
            require(stat.S_ISREG(info.st_mode), "expected named regular file: " + str(component))
    return info


def read(relative):
    require(relative in READ_LIMITS, "outside exact data allowlist: " + str(relative))
    if relative not in READS:
        target = ROOT / relative
        before = no_link(target)
        with target.open("rb") as stream:
            opened = os.fstat(stream.fileno())
            require((before.st_dev, before.st_ino) == (opened.st_dev, opened.st_ino),
                    "file replaced before read: " + relative)
            require(stat.S_ISREG(opened.st_mode), "nonregular opened input")
            READ_COUNTS[relative] = 1
            data = stream.read(READ_LIMITS[relative] + 1)
            after = os.fstat(stream.fileno())
        current = no_link(target)
        signature = lambda item: (item.st_dev, item.st_ino, item.st_size, item.st_mtime_ns)
        require(signature(before) == signature(opened) == signature(after) == signature(current),
                "input changed during read: " + relative)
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


def exact_ids(values, expected, label):
    require(isinstance(values, list) and all(isinstance(value, str) for value in values)
            and len(values) == len(expected) and set(values) == set(expected),
            label + ": missing, duplicate or unexpected IDs")


def load_yaml_files():
    parser_root = ROOT / ".venv/Lib/site-packages"
    no_link(parser_root / "yaml", directory=True)
    no_link(parser_root / "yaml/__init__.py")
    sys.path.insert(0, str(parser_root))
    import yaml  # Established metadata parser only; never import owner modules.
    require(Path(yaml.__file__) == parser_root / "yaml/__init__.py", "unexpected PyYAML source")
    no_link(Path(yaml.__file__))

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
        document = yaml.load(read(relative).decode("utf-8-sig"), Loader=UniqueLoader)
        require(isinstance(document, dict), relative + ": expected mapping")
        documents.append(document)
    return documents


def json_mapping(relative):
    def unique(pairs):
        record = {}
        for key, value in pairs:
            require(key not in record, relative + ": duplicate JSON key " + key)
            record[key] = value
        return record
    def invalid_constant(value):
        raise ValueError(relative + ": invalid JSON constant " + value)
    result = json.loads(read(relative).decode("utf-8-sig"), object_pairs_hook=unique,
                        parse_constant=invalid_constant)
    require(isinstance(result, dict), relative + ": expected mapping")
    return result


def check_dependencies(task, tasks):
    values = task["depends_on"]
    require(isinstance(values, list) and values and all(isinstance(item, str)
            and item in tasks and item != task["id"] for item in values)
            and len(values) == len(set(values)), task["id"] + ": invalid dependencies")
    return values


CONSOLE186 = {
    "source_thread": "01a0d49d-f040-7e93-954c-25fcebdae0a8",
    "result_user_message": "01a1069b-3d32-75d1-90b6-185c926fbbac",
    "command_context_turn": "01a1069a-bf50-7831-9741-24729ff4056e",
    "provenance": "DIRECT_HUMAN_REPORT_PM_READ_THREAD",
    "passed": 186, "duration_seconds": 0.53,
    "execution_source_sha256": None, "exit_code": None,
    "agent_test_execution": "NOT_RUN", "independent_acceptance": "NOT_GRANTED",
    "current_source_sha256": "0cee1488acb9a50f8163c504e973a51d9ee99439c8b43a820a8bc2e59dab56bf",
    "current_source_bytes": 44209,
    "current16_intake_receipt": "a6b1a7", "current16_bytes": 238241,
}
HISTORICAL_CONSOLE = {
    "provenance": "DIRECT_HUMAN_REPORT_PM_READ_THREAD",
    "source_thread": "01a0d49d-f040-7e93-954c-25fcebdae0a8",
    "result_message": "01a1066e-bd1c-7113-ad57-ede947a94f65",
    "console_base_version": [3, 12, 10], "console_venv_version": [3, 12, 10],
    "pytest_version": "9.1.1", "passed": 179, "errors": 14,
    "reported_duration_seconds": 1.08, "full_traceback_received": False,
    "error_test_names_received": False, "executed_source_hash": None,
    "execution_time_utc": None, "exit_code": None,
    "case_to_requirement_mapping": "UNVERIFIED", "independent_acceptance": "NOT_GRANTED",
}
STATIC_CORRECTION = {
    "status": "STATIC_CORRECTION_DONE_PM_INTAKE_PASS_NOT_TEST_ACCEPTANCE",
    "source_sha256": CONSOLE186["current_source_sha256"], "source_bytes": 44209,
    "before_bytes": 44085, "intake_receipt": "72e1d1", "intake_files": 5,
    "intake_bytes": 99825, "corrected_source_tests": "NOT_RUN",
    "implementation_review": "NOT_ACTIVATED", "actual_management_reads": 0,
}


def diagnostic(record, label):
    fields(record, {"python_started": False, "authority_consumed": True}, label)
    for keys, expected in (
        (("tool_receipt", "receipt", "launcher_receipt"), "ca065f"),
        (("exit_code", "launcher_exit_code"), 1),
        (("attempts", "launcher_attempts"), 1),
    ):
        present = [key for key in keys if key in record]
        require(bool(present), label + ": missing " + keys[0])
        for key in present:
            fields(record, {key: expected}, label)


def current_intake():
    """PM declarations only. Never open any path contained in these records."""
    manifest, receipt = json_mapping(MANIFEST), json_mapping(RECEIPT)
    rows = manifest["files"]
    require(isinstance(rows, list) and len(rows) == 16
            and all(isinstance(row, dict) for row in rows), "current intake: 16 rows required")
    paths = [row["path"] for row in rows]
    require(all(isinstance(path, str) and path for path in paths)
            and len(set(paths)) == 16, "current intake duplicate/invalid paths")
    require(all(type(row.get("bytes")) is int and row["bytes"] >= 0
                and isinstance(row.get("sha256"), str) and len(row["sha256"]) == 64
                and all(ch in "0123456789abcdef" for ch in row["sha256"]) for row in rows),
            "current intake invalid pin declarations")
    require(sum(row["bytes"] for row in rows) == 238241, "current intake bytes differ")
    source_path = ".orchestration/reports/PREP-HYPERV-READINESS-001-03/test_readiness_policy.py"
    indexed = {row["path"]: row for row in rows}
    fields(indexed[source_path], {"bytes": 44209,
           "sha256": CONSOLE186["current_source_sha256"]}, "current source declaration")
    outcome = receipt.get("result", receipt.get("status"))
    require(isinstance(outcome, str) and (outcome == "PASS" or outcome.startswith("PASS_")),
            "current intake explicit PASS required")
    for key in ("result", "status"):
        if key in receipt:
            value = receipt[key]
            require(isinstance(value, str) and (value == "PASS" or value.startswith("PASS_")),
                    "conflicting current intake outcome")
    # Parent supplies the receipt schema; validate explicit pairing and counts,
    # accepting only these predeclared metadata aliases, never recursive lookup.
    for keys, expected in (
        (("manifest", "pin_manifest"), MANIFEST),
        (("file_count", "pin_file_count"), 16),
        (("total_bytes", "pin_total_bytes"), 238241),
    ):
        present = [key for key in keys if key in receipt]
        for key in present:
            fields(receipt, {key: expected}, "current intake receipt")
    require(isinstance(receipt.get("files"), list) and len(receipt["files"]) == 16,
            "current receipt must contain actual 16 verified rows")
    if "files" in receipt:
        entries = receipt["files"]
        require(isinstance(entries, list) and all(isinstance(row, dict) for row in entries),
                "current receipt files invalid")
        exact_ids([row["path"] for row in entries], set(paths), "current receipt paths")
        for row in entries:
            fields(row, {key: indexed[row["path"]][key] for key in ("path", "bytes", "sha256")},
                   "current receipt pin")
    return outcome


def main():
    require(not sys.argv[1:], "usage: established-python -I -S -B this-checker.py")
    require(Path(sys.executable) == PYTHON, "use established bundled Python")
    require(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode, "use -I -S -B")
    tasks_doc, state, acceptance = load_yaml_files()
    rows = tasks_doc["tasks"]
    require(isinstance(rows, list) and all(isinstance(row, dict) for row in rows), "invalid tasks")
    require(len(EXPECTED_IDS) == 66, "checker ID count differs")
    exact_ids([row["id"] for row in rows], EXPECTED_IDS, "66 task IDs")
    tasks = {row["id"]: row for row in rows}
    policies = []
    for doc, label in zip((tasks_doc, state, acceptance), YAML_FILES):
        policy = doc[POLICY_KEY]
        fields(policy, {"actual_read_attempts": 0, "current_execution_admission": ADMISSION}, label)
        fields(policy["console186_verification"], CONSOLE186, label + " console186")
        fields(policy["implementation_submission"], SUBMISSION, label + " historical d1c637")
        fields(policy["user_console_verification"], HISTORICAL_CONSOLE, label + " historical console")
        fields(policy["static_test_id_correction"], STATIC_CORRECTION, label + " historical static correction")
        diagnostic(policy["environment_start_diagnostic"], label + " historical ca065f")
        policies.append(policy)
    for key in ("console186_verification", "implementation_submission", "user_console_verification",
                "static_test_id_correction", "environment_start_diagnostic"):
        require(policies[0][key] == policies[1][key] == policies[2][key], "common records differ: " + key)
    dependencies = {}
    for task_id, owner, predecessor in zip(CHAIN, OWNERS, ("REVIEW-DESKTOP-Q0-SPEC-001",) + CHAIN[:-1]):
        task = tasks[task_id]
        require(type(task["owner"]) in (str, int) and str(task["owner"]).zfill(2) == owner,
                task_id + ": owner differs")
        fields(task, {"phase": 3, "actual_model": "unverified", "tests": []}, task_id)
        dependencies[task_id] = check_dependencies(task, tasks)
        require(dependencies[task_id] == [predecessor], task_id + ": chain differs")
    for task_id in CHAIN[:2]:
        fields(tasks[task_id], {"status": "DONE", "last_accepted_revision": "r3",
               "last_accepted_review_result": "ACCEPTED", "current_revision": "r3",
               "current_revision_review_result": "ACCEPTED", "review_result": "ACCEPTED",
               "r3_review_result": "ACCEPTED_EXACT_R3_CONTRACT_ONLY"}, task_id)
    prep, review, hyperv = (tasks[key] for key in CHAIN[2:])
    fields(prep, {"status": "READY_FOR_REVIEW"}, "PREP")
    require(prep.get("review_result") in (None, ""), "PREP must not claim review result")
    fields(prep["static_test_id_correction"], {
        "status": "DONE_STATIC_CORRECTION_ONLY_OVERALL_PREP_BLOCKED",
        "current_source_sha256": CONSOLE186["current_source_sha256"],
        "corrected_source_tests": "NOT_RUN"}, "PREP historical static correction")
    fields(review, {"status": "IN_PROGRESS", "requested_model": "gpt-6.1-sol",
                   "requested_reasoning_effort": "high", "actual_model": "unverified"}, "REVIEW")
    require(review.get("review_result") in (None, ""), "REVIEW acceptance prematurely recorded")
    fields(hyperv, {"status": "BLOCKED", "delivery_status": "NOT_DISPATCHED",
                   "execution_status": "NOT_STARTED", "requested_model": None,
                   "requested_reasoning_effort": None, "review_result": None}, "HYPERV")
    for key in ("observed_turn", "activation_handoff", "activation_handoff_sha256"):
        require(hyperv.get(key) in (None, ""), "HYPERV unexpected activation: " + key)
    for task_id in OLD_DONE:
        fields(tasks[task_id], {"status": "DONE"}, task_id + " historical DONE")
    for task_id in OLD_DONE[:-1]:
        fields(tasks[task_id], {"review_result": "ACCEPTED"}, task_id + " historical acceptance")
    for doc, label in ((state, "state"), (acceptance, "acceptance")):
        fields(doc["guest_setup_next_step_20261003"], {
            "actual_read_attempts": 0, "actual_execution_admission": ADMISSION}, label + " gate")
    fields(state, {"current_phase": 3}, "state")
    fields(tasks["PROOF-DESKTOP-EXPORT-001"], {"status": "BLOCKED"}, "proof")
    phase_rows = acceptance["phases"]
    require(isinstance(phase_rows, list) and all(isinstance(row, dict)
            and type(row.get("phase")) is int for row in phase_rows), "invalid phases")
    phases = {row["phase"]: row for row in phase_rows}
    require(len(phases) == len(phase_rows), "duplicate phases")
    for number, status in ((1, "ACCEPTED"), (2, "ACCEPTED"), (3, "IN_PROGRESS")):
        fields(phases[number], {"status": status}, "phase " + str(number))
    for criteria, expected, label in (
        (phases[3]["criteria"], {"AC-P3-%02d" % n for n in range(1, 5)}, "P3"),
        (acceptance["desktop_transition"]["criteria"], {"AC-DESKTOP-%02d" % n for n in range(1, 9)}, "desktop"),
    ):
        require(isinstance(criteria, list) and all(isinstance(row, dict) for row in criteria), "invalid criteria")
        exact_ids([row["id"] for row in criteria], expected, label)
        require(all(row["status"] == "NOT_RUN" for row in criteria), label + ": NOT_RUN lost")
    q0 = acceptance["desktop_q0_spec_review_gate_20261003"]
    fields(q0, {"status": "ACCEPTED_EXACT_SPECIFICATION_AND_FINITE_NO_GO_PACKET_ONLY"}, "Q0")
    tokens(q0["owner_result"], ("NO_GO", "N4"), "Q0 result")
    tokens(q0["remaining"], ("N4",), "Q0 remaining")
    tokens(q0["runtime"], ("NOT_RUN", "NOT_MATERIALIZED", "executionGo=false"), "Q0 runtime")
    intake = current_intake()
    require(set(READS) == set(READ_LIMITS) == set(READ_COUNTS)
            and all(count == 1 for count in READ_COUNTS.values()), "exact five data reads required")
    print(json.dumps({
        "result": "PASS_PM_CONSOLE186_REVIEW_DISPATCH_METADATA_ONLY",
        "unique_task_ids": 66, "chain_statuses": {key: tasks[key]["status"] for key in CHAIN},
        "dependencies": dependencies, "console186_verification": policies[0]["console186_verification"],
        "historical_records": {key: policies[0][key] for key in ("implementation_submission",
            "environment_start_diagnostic", "user_console_verification", "static_test_id_correction")},
        "current_intake_result": intake, "current_intake_rows": 16, "current_intake_bytes": 238241,
        "pin_verification": "PM_DECLARATIONS_ONLY_NO_OWNER_REHASH",
        "current_execution_admission": ADMISSION, "actual_read_attempts": 0,
        "phase_statuses": ["ACCEPTED", "ACCEPTED", "IN_PROGRESS"], "ac_not_run": 12,
        "proof": "BLOCKED", "owner_tests": "NOT_RUN", "old_main": "NOT_RUN",
        "independent_acceptance": "NOT_GRANTED", "activation_performed": False,
        "data_reads": {path: {"count": READ_COUNTS[path], "bytes": len(READS[path]),
                             "limit": READ_LIMITS[path]} for path in READ_LIMITS},
        "assignment": {"difficulty": "medium", "requested_model": "gpt-6.1-sol",
                       "requested_reasoning_effort": "medium", "actual_model": "unverified"},
        "limitations": ["Sequential snapshot, not atomic or live evidence",
            "Human provenance is a parent declaration, not independently validated here",
            "186 passed is a human report, not agent test execution or independent acceptance",
            "Metadata PASS grants no activation or execution authority"],
        "retry": "NOT_ATTEMPTED", "bypass": "NOT_ATTEMPTED",
    }, indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(json.dumps({"result": "FAIL_PM_CONSOLE186_REVIEW_DISPATCH_METADATA_CHECK",
            "error_type": type(error).__name__, "raw_error": str(error),
            "data_read_counts": READ_COUNTS, "owner_tests": "NOT_RUN", "old_main": "NOT_RUN",
            "retry": "NOT_ATTEMPTED", "bypass": "NOT_ATTEMPTED"}, indent=2), file=sys.stderr)
        raise SystemExit(1)



