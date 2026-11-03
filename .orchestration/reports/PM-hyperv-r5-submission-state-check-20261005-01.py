"""CHECKPOINT-HYPERV-R5-SUBMISSION-STATE-20261005-01.
Authoring only; checker execution, tests, runtime and probes NOT_RUN.
Requested gpt-6.1-sol/medium (difficulty medium); actual unverified.
Author-only assignment 2026-10-05 KST; requested sol/medium, actual unverified.
Parent-run only with established bundled Python -I -S -B.
Copied safe metadata definitions; never import/execute old checker or old main.
Exactly three bounded named YAML data reads, at most 2 MiB each.
No owner imports/reads, rehash, intake JSON, writes, tests, probes or messages.
No activation, grant consumption, retry or fallback; metadata declarations only.
Successful-human receipt/input/output/argv integrity and JUnit-case correspondence
are independent parent/support scopes; this checker never opens their artifacts.
Parent owns shared YAML, DECISIONS, pair/source/intake and execution decision.
R4 480 PASS is bound predecessor history; mutable r5 source is never read.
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
POLICY_KEY = "hyperv_internal_read_policy_r3_20261004"
ADMISSION = "BLOCKED_R4_OPEN_FINDINGS_AND_R5_VERIFICATION_AND_REREVIEW"
SUBMISSION_STATUS = "SOURCE_SUBMISSION_WITH_ENVIRONMENT_FAILED_FAKE_VERIFICATION"
CHAIN = ("ARCH-HYPERV-READINESS-001", "REVIEW-ARCH-HYPERV-READINESS-001",
         "PREP-HYPERV-READINESS-001", "REVIEW-HYPERV-READINESS-001", "HYPERV-READINESS-001")
OWNERS = ("02", "08", "03", "08", "03")
READ_LIMITS = {path: 2 * 1024 * 1024 for path in YAML_FILES}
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
            require(opened.st_size <= READ_LIMITS[relative], "byte bound exceeded: " + relative)
            data = stream.read(READ_LIMITS[relative])
            require(len(data) == opened.st_size, "incomplete or changed input: " + relative)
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



REVIEW_KEY = "hyperv_r3_implementation_review_20261004"
FINDINGS = ["HYI08-%03d" % number for number in range(1, 8)]
CORRECTION_ACTIVATION = ".orchestration/handoffs/PREP-HYPERV-READINESS-001-r3-corrections-01.md"
REVIEW_EXPECTED = {
    "task_id": "REVIEW-HYPERV-READINESS-001", "result": "CHANGES_REQUESTED",
    "executable": "NOT_EXECUTABLE", "findings": FINDINGS,
    "report_sha256": "8afd93b7a77e4c825d37b483ccc6f95dee9cd09aa922d5d8fb9b6cecc46deb50",
    "handoff_sha256": "9bcd36bf3fefe69c16ac9e30cedef6a7ce83253ffa4b887e301b4c52a4680cc8",
}
CORRECTION_EXPECTED = {
    "task_id": "PREP-HYPERV-READINESS-001", "owner": "03", "status": "SOURCE_SUBMITTED_FULL_PREP_BLOCKED",
    "requested_model": "gpt-6.1-sol", "requested_reasoning_effort": "xhigh",
    "actual_model": "unverified", "activation": CORRECTION_ACTIVATION,
}
HISTORY_KEYS = ("console186_verification", "implementation_submission",
                "user_console_verification", "static_test_id_correction",
                "environment_start_diagnostic")


# Canonical new metadata schema for parent review; no permissive aliases.
R4_REVIEW_KEY = "hyperv_r4_implementation_review_20261004"
R5_KEY = "hyperv_r5_correction_20261004"
R5_ACTIVATION = ".orchestration/handoffs/PREP-HYPERV-READINESS-001-r4-corrections-01.md"
R4_CLOSED = ["HYI08-001", "HYI08-003", "HYI08-004", "HYI08-007"]
R4_OPEN = ["HYI08-002", "HYI08-005", "HYI08-006"]
R4_REVIEW_EXPECTED = {
    "task_id": "REVIEW-HYPERV-READINESS-001", "result": "CHANGES_REQUESTED",
    "executable": "NOT_EXECUTABLE",
    "report_sha256": "665fa5e5c8fbe870e2abf61f5e424fbb77e38855b98bdb0e2be784f22e1aef3f",
    "report_bytes": 19955,
    "handoff_sha256": "39609ba665091a36bde036993427e7c2f03bc9a698c2e85cb51a96f10a265da5",
    "handoff_bytes": 4413,
    "closed_findings": R4_CLOSED, "open_findings": R4_OPEN,
    "remaining_severity": "P2",
}
R5_EXPECTED = {
    "task_id": "PREP-HYPERV-READINESS-001", "owner": "03",
    "status": "STATIC_SOURCE_SUBMITTED_CURRENT_VERIFICATION_PENDING", "finding_ids": R4_OPEN,
    "activation": R5_ACTIVATION,
    "activation_sha256": "5674a1ccd882896411c66b39c5d4b07d05fdbec8b3f17cf3457fde8cbda34238",
    "activation_bytes": 8258,
    "execution_status": "COMPLETED_STATIC_SOURCE_SUBSTEP_ERROR_NULL",
    "requested_model": "gpt-6.1-sol", "requested_reasoning_effort": "high",
    "actual_model": "unverified", "tests": "NOT_RUN",
    "management_reads": 0, "grant": "UNCONSUMED",
    "independent_rereview": "NOT_ACTIVATED",
}

R5_SUBMISSION_KEY = "hyperv_r5_submission_20261005"
R5_SOURCE_INTAKE = "PASS_DATA_ONLY_1e4ca5_EXIT0_45_INPUTS_49_FILES_949347_BYTES_NOT_BEHAVIORAL_ACCEPTANCE"
# Field names follow the direct request literally; no unknown schema aliases.
R5_SUBMISSION_EXPECTED = {
    "task_id": "PREP-HYPERV-READINESS-001",
    "candidate_id": "PREP-HYPERV-READINESS-001/03/r5-01",
    "status": "SOURCE_INTAKE_PASS_CURRENT_BEHAVIORAL_VERIFICATION_PENDING",
    "report_sha256": "cc647830849520e927681b3e8d959a1e3b19c7128667f49e5545f770c40c17c7",
    "report_bytes": 16079,
    "handoff_sha256": "0cb5e8bb78824d4de24400318e6039ababe247902cdfdd8ed1c320721c594b6f",
    "handoff_bytes": 8574,
    "candidate_sha256": "4ceba39e880fd8b6ed0f82af1f91788ad4b35c16110fd0a20c9723e82c82930f",
    "candidate_bytes": 19345,
    "integrity_sha256": "b39e1ccdcf2a1d8a5fde8cd7e4f4cca8cc61e32424f2174cf5538d5e5df9a2ad",
    "integrity_bytes": 10439,
    "candidate_inputs": 45, "unique_verified_files": 49, "verified_bytes": 949347,
    "publication_files": 24, "publication_bytes": 527928, "pair_integrity_bytes": 35092,
    "immutable_history": 18, "exact_before_snapshots": 4, "unchanged_sources": 5,
    "source_literal_definitions": 142, "new_definitions": 5,
    "behavior": "NOT_RUN", "collected": None, "passed": None, "failed": None,
    "exit_code": None, "execution_receipt": None,
    "management_reads": 0, "grant": "UNCONSUMED", "independent_rereview": "NOT_ACTIVATED",
    "requested_model": "gpt-6.1-sol", "requested_reasoning_effort": "high",
    "actual_model": "unverified",
}
QUERY_AUTHORITY_KEY = "hyperv_necessary_query_authority_20261004"
QUERY_AUTHORITY_EXPECTED = {
    "source": "DIRECT_HUMAN_MESSAGE_CURRENT_PM_CHAT",
    "instruction": "실제 조회 필요하면 진행해도 괜찮아",
    "authorization": "Necessary_actual_queries_within_previously_approved_information_only_one_shot_scope",
    "prerequisites": "Current_corrected_source_evidence_and_independent_EXECUTABLE_verdict_and_exact_PM_activation",
    "no_repeat_permission": True, "actual_queries": 0, "gate_waived": False,
    "prohibited": "Security_account_feature_VM_start_changes_and_unreviewed_expanded_commands",
}


def preparation_only(value, label, key=""):
    """Optional equal preparation fields cannot declare execution, PASS or native grants."""
    if isinstance(value, dict):
        for child_key, child in value.items():
            require(isinstance(child_key, str), label + ": non-string preparation key")
            preparation_only(child, label + "." + child_key, child_key.lower())
    elif isinstance(value, list):
        for child in value:
            preparation_only(child, label, key)
    else:
        upper = value.upper() if isinstance(value, str) else ""
        require("PASS" not in upper, label + ": optional metadata claims PASS")
        require(upper not in ("EXECUTABLE", "ACCEPTED", "ACTIVATED", "DISPATCHED",
                             "STARTED", "COMPLETED", "CONSUMED", "GRANTED"),
                label + ": optional metadata claims execution or acceptance")
        sensitive = any(part in key for part in (
            "execution", "executed", "runtime", "native", "grant", "consumed",
            "actual_read", "actual_quer", "collected", "passed", "failed",
            "exit_code", "gate_waived", "executiongo"))
        if sensitive:
            # Preparation artifact paths/hashes are not result or grant fields.
            artifact = any(part in key for part in ("planned", "preparation", "prepared"))
            artifact = artifact and any(key.endswith(part) for part in
                                        ("_path", "_sha256", "_bytes"))
            require(artifact or value is None or value is False or
                    (type(value) is int and value == 0) or
                    upper in ("NOT_RUN", "NOT_STARTED", "NOT_ACTIVATED", "UNCONSUMED",
                              "NOT_DISPATCHED", "BLOCKED", "PENDING", "PLANNED"),
                    label + ": optional execution/native result must remain absent")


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
    policies, reviews = [], []
    for doc, label in zip((tasks_doc, state, acceptance), YAML_FILES):
        policy = doc[POLICY_KEY]
        fields(policy, {"actual_read_attempts": 0, "current_execution_admission": ADMISSION}, label)
        fields(policy["console186_verification"], CONSOLE186, label + " console186")
        fields(policy["implementation_submission"], SUBMISSION, label + " historical d1c637")
        fields(policy["user_console_verification"], HISTORICAL_CONSOLE, label + " historical console")
        fields(policy["static_test_id_correction"], STATIC_CORRECTION, label + " static correction")
        diagnostic(policy["environment_start_diagnostic"], label + " historical ca065f")
        fields(policy["environment_start_diagnostic"], {
            "attempts": 1, "result": "ENVIRONMENT_FAILED_BEFORE_PYTHON_START",
            "retries": 0, "pytest_runs": 0, "file_modifications": 0,
            "actual_management_reads": 0, "permission_rejection_observed": False,
            "versions_observed": None,
        }, label + " diagnostic preservation")
        policies.append(policy)
        record = doc[REVIEW_KEY]
        fields(record, REVIEW_EXPECTED, label + " implementation review")
        fields(record["owner_correction"], CORRECTION_EXPECTED, label + " correction")
        exact_ids(record["findings"], FINDINGS, label + " historical seven r3 findings")
        # These are historical r3 findings, not the current r4 dispositions.
        # Source/fidelity review and owner artifacts remain outside this checker.
        reviews.append(record)
    require(reviews[0] == reviews[1] == reviews[2], "common historical r3 review record differs")
    r4_reviews = [doc[R4_REVIEW_KEY] for doc in (tasks_doc, state, acceptance)]
    require(r4_reviews[0] == r4_reviews[1] == r4_reviews[2],
            "common entire r4 implementation review differs")
    r5_records = [doc[R5_KEY] for doc in (tasks_doc, state, acceptance)]
    require(r5_records[0] == r5_records[1] == r5_records[2],
            "common entire r5 static correction record differs")
    require(set(R4_CLOSED).isdisjoint(R4_OPEN)
            and set(R4_CLOSED) | set(R4_OPEN) == set(FINDINGS),
            "checker r4 disposition does not partition seven findings")
    for r4_review, r5_record, label in zip(r4_reviews, r5_records, YAML_FILES):
        fields(r4_review, R4_REVIEW_EXPECTED, label + " r4 independent disposition")
        exact_ids(r4_review["closed_findings"], R4_CLOSED, label + " four CLOSED")
        exact_ids(r4_review["open_findings"], R4_OPEN, label + " three OPEN P2")
        fields(r5_record, R5_EXPECTED, label + " r5 static correction only")
        exact_ids(r5_record["finding_ids"], R4_OPEN, label + " narrow r5 findings")
        # An r5 reviewer turn, handoff or requested model must not be activated.
        for key in ("review_activation", "review_activation_handoff", "review_observed_turn",
                    "review_requested_model", "review_requested_reasoning_effort"):
            require(r5_record.get(key) in (None, ""),
                    label + ": unexpected new reviewer activation: " + key)
    r4_records = [doc["hyperv_r4_submission_20261004"] for doc in (tasks_doc,state,acceptance)]
    require(r4_records[0] == r4_records[1] == r4_records[2], "common r4 submission differs")
    fields(r4_records[0], {
        "task_id": "PREP-HYPERV-READINESS-001",
        "status": "INDEPENDENTLY_REVIEWED_CHANGES_REQUESTED_NOT_EXECUTABLE",
        "candidate_id": "PREP-HYPERV-READINESS-001/03/r4-01",
        "candidate_sha256": "b4dae85f12d6440c0c6c4a2f90e1c3b49395d47114aa5ee5860d6d2f03215720",
        "candidate_inputs": 47, "unique_verified_files": 51, "verified_bytes": 790654,
        "publication_bytes": 547895, "pair_integrity_bytes": 33412,
        "independent_findings": "FOUR_CLOSED_THREE_OPEN",
        "behavioral_requirements": "R4_EXTERNAL_480PASS_BOUND_THREE_INDEPENDENT_FIDELITY_DEFECTS_R5_NOT_RUN",
        "collected": None, "passed": 480, "failed": 0, "exit_code": 0,
        "execution_candidate_sha256": "b4dae85f12d6440c0c6c4a2f90e1c3b49395d47114aa5ee5860d6d2f03215720",
        "execution_receipt": ".orchestration/reports/PM-hyperv-r4-pure-verification-20261004-01/run-20261004T134532716Z-cc838af614dd48bd91bd4f471fadd220/receipt.json",
        "verification_route": "R4_EXTERNAL_480PASS_HISTORY_R5_STATIC_CORRECTION_PENDING_NEW_VERIFICATION",
        "independent_rereview": "COMPLETED_R4_CHANGES_REQUESTED_NOT_EXECUTABLE",
        "management_reads": 0, "grant": "UNCONSUMED", "executable": "NOT_EXECUTABLE",
    }, "r4 predecessor evidence and completed independent disposition")
    fields(r4_records[0]["utf8_runner_correction"], {
        "authority": "DIRECT_HUMAN_ASYNC_REPLY_UTF8_RUNNER_EXTERNAL_ONE_RUN_ONLY",
        "execution": "ACTUAL_HUMAN_EXTERNAL_PROCESS_COMPLETED_EXIT0",
    }, "UTF8 correction direct human authority and execution declaration")
    # Freeze the entire prior failed receipt record, including its provenance gaps.
    # These literals describe historical metadata; the receipt is never opened.
    failed_prelaunch = {
        "path": ".orchestration/reports/PM-hyperv-r4-pure-verification-20261004-01/run-20261004T132442584Z-3f8bd994dc2648208eb059406fd3945c/receipt.json",
        "sha256": "da9d9fa47bc2215344b40b1eb3d99ad04b31e636c265cf137791cfac2069075f",
        "bytes": 21684, "status": "FAILED_OR_INCOMPLETE_NO_RETRY_NO_ACCEPTANCE",
        "channel": "HUMAN_EXTERNAL_POWERSHELL", "wrapper_invocations_observed": 1,
        "python_start_attempts": 0, "process_started": False, "exit_code": None,
        "suite_counts": None, "start_utc": None, "end_utc": "2026-10-04T13:24:42.7395447Z",
        "raw_test_outputs": "ABSENT_STDOUT_STDERR_JUNIT", "executed_runner_sha256": None,
        "executed_runner_binding": "Human_path_and_current_pin_context_only_not_recorded_in_failed_receipt",
        "cause": "Original_wrapper_default_JSON_text_decoding_no_explicit_UTF8;frozen_candidate_valid_UTF8;actual_shell_version_codepage_unknown",
        "current_pin_intake": "PASS_47_inputs_53files_828817bytes_POST_RECEIPT_ONLY_6ef220",
        "current_pin_result": ".orchestration/reports/PM-hyperv-r4-external-receipt-intake-result-20261004-02.json",
        "retry": "NOT_AUTHORIZED_NOT_PERFORMED",
    }
    failed_record = r4_records[0]["external_prelaunch_receipt"]
    fields(failed_record, failed_prelaunch, "historical failed external prelaunch")
    require(failed_record == failed_prelaunch,
            "historical failed external prelaunch record changed or extended")
    for key in HISTORY_KEYS:
        require(policies[0][key] == policies[1][key] == policies[2][key],
                "common historical record differs: " + key)

    dependencies = {}
    for task_id, owner, predecessor in zip(CHAIN, OWNERS, ("REVIEW-DESKTOP-Q0-SPEC-001",) + CHAIN[:-1]):
        task = tasks[task_id]
        require(type(task["owner"]) in (str, int) and str(task["owner"]).zfill(2) == owner,
                task_id + ": owner differs")
        fields(task, {"phase": 3, "actual_model": "unverified", "tests": []}, task_id)
        dependencies[task_id] = check_dependencies(task, tasks)
        require(dependencies[task_id] == [predecessor], task_id + ": chain differs")
    for task_id in CHAIN[:2]:
        fields(tasks[task_id], {
            "status": "DONE", "last_accepted_revision": "r3",
            "last_accepted_review_result": "ACCEPTED", "current_revision": "r3",
            "current_revision_review_result": "ACCEPTED", "review_result": "ACCEPTED",
            "r3_review_result": "ACCEPTED_EXACT_R3_CONTRACT_ONLY",
        }, task_id + " accepted contract unchanged")
    prep, review, hyperv = (tasks[key] for key in CHAIN[2:])
    fields(prep, {
        "status": "BLOCKED", "current_revision": "r5",
        "current_candidate": R5_SUBMISSION_EXPECTED["candidate_id"],
        "current_candidate_sha256": R5_SUBMISSION_EXPECTED["candidate_sha256"],
        "source_intake": R5_SOURCE_INTAKE,
        "requested_model": "gpt-6.1-sol",
        "requested_reasoning_effort": "high", "actual_model": "unverified",
        "activation_handoff": R5_ACTIVATION,
    }, "PREP narrow r5 static correction declaration")
    fields(prep, {"review_result": None}, "PREP independent acceptance pending")
    fields(prep["static_test_id_correction"], {
        "status": "DONE_STATIC_CORRECTION_ONLY_OVERALL_PREP_BLOCKED",
        "current_source_sha256": CONSOLE186["current_source_sha256"],
        "corrected_source_tests": "NOT_RUN",
    }, "PREP historical static correction")
    fields(review, {
        "status": "DONE", "review_result": "CHANGES_REQUESTED",
        "executable_result": "NOT_EXECUTABLE",
        "report_sha256": R4_REVIEW_EXPECTED["report_sha256"],
        "handoff_sha256": R4_REVIEW_EXPECTED["handoff_sha256"],
    }, "live REVIEW binds completed r4 verdict; no r5 activation")
    fields(hyperv, {
        "status": "BLOCKED", "delivery_status": "NOT_DISPATCHED", "execution_status": "NOT_STARTED",
        "requested_model": None, "requested_reasoning_effort": None, "review_result": None,
    }, "HYPERV")
    for key in ("observed_turn", "activation_handoff", "activation_handoff_sha256"):
        require(hyperv.get(key) in (None, ""), "HYPERV unexpected activation: " + key)
    documents = (tasks_doc, state, acceptance)
    r5_submissions = [doc[R5_SUBMISSION_KEY] for doc in documents]
    require(r5_submissions[0] == r5_submissions[1] == r5_submissions[2],
            "common entire r5 submission differs")
    authorities = [doc[QUERY_AUTHORITY_KEY] for doc in documents]
    require(authorities[0] == authorities[1] == authorities[2],
            "common entire necessary-query authority differs")
    for submission, authority, label in zip(r5_submissions, authorities, YAML_FILES):
        fields(submission, R5_SUBMISSION_EXPECTED, label + " r5 DATA-only submission")
        preparation_only({key: value for key, value in submission.items()
                          if key not in R5_SUBMISSION_EXPECTED},
                         label + " optional verifier preparation")
        fields(authority, QUERY_AUTHORITY_EXPECTED, label + " necessary-query authority")
        require(authority == QUERY_AUTHORITY_EXPECTED,
                label + ": necessary-query authority changed or extended")
    require(review.get("current_revision") != "r5", "r5 reviewer revision activated")
    for key in ("r5_activation", "r5_activation_handoff", "r5_observed_turn",
                "r5_requested_model", "r5_requested_reasoning_effort"):
        require(review.get(key) in (None, ""), "new r5 reviewer activation: " + key)

    for task_id in OLD_DONE:
        fields(tasks[task_id], {"status": "DONE"}, task_id + " historical DONE")
    for task_id in OLD_DONE[:-1]:
        fields(tasks[task_id], {"review_result": "ACCEPTED"}, task_id + " historical acceptance")
    for doc, label in ((state, "state"), (acceptance, "acceptance")):
        fields(doc["guest_setup_next_step_20261003"], {
            "actual_read_attempts": 0, "actual_execution_admission": ADMISSION,
        }, label + " actual-execution gate")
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
        require(isinstance(criteria, list) and all(isinstance(row, dict) for row in criteria),
                "invalid criteria")
        exact_ids([row["id"] for row in criteria], expected, label)
        require(all(row["status"] == "NOT_RUN" for row in criteria), label + ": NOT_RUN lost")
    q0 = acceptance["desktop_q0_spec_review_gate_20261003"]
    fields(q0, {"status": "ACCEPTED_EXACT_SPECIFICATION_AND_FINITE_NO_GO_PACKET_ONLY"}, "Q0")
    tokens(q0["owner_result"], ("NO_GO", "N4"), "Q0 result")
    tokens(q0["remaining"], ("N4",), "Q0 remaining")
    tokens(q0["runtime"], ("NOT_RUN", "NOT_MATERIALIZED", "executionGo=false"), "Q0 runtime")
    require(set(READS) == set(READ_LIMITS) == set(READ_COUNTS) == set(YAML_FILES)
            and len(READ_COUNTS) == 3 and all(count == 1 for count in READ_COUNTS.values()),
            "exact three data reads required")
    print(json.dumps({
        "result": "PASS_PM_HYPERV_R5_SUBMISSION_STATE_METADATA_ONLY",
        "unique_task_ids": 66, "chain_statuses": {key: tasks[key]["status"] for key in CHAIN},
        "dependencies": dependencies, "historical_r3_implementation_review": reviews[0],
        "r4_implementation_review": r4_reviews[0], "r5_correction": r5_records[0],
        "declared_finding_statuses": {finding: ("CLOSED" if finding in R4_CLOSED else "OPEN")
                                      for finding in FINDINGS},
        "remaining_finding_severities": {finding: "P2" for finding in R4_OPEN},
        "finding_status_basis": "DECLARED_R4_FOUR_CLOSED_THREE_OPEN_P2_NO_SOURCE_REVIEW",
        "historical_records": {key: policies[0][key] for key in HISTORY_KEYS},
        "r4_submission": r4_records[0],
        "r5_submission": r5_submissions[0],
        "necessary_query_authority": authorities[0],
        "current_execution_admission": ADMISSION, "actual_read_attempts": 0, "grant": "UNCONSUMED",
        "phase_statuses": ["ACCEPTED", "ACCEPTED", "IN_PROGRESS"], "ac_not_run": 12,
        "proof": "BLOCKED", "r5_owner_tests": "NOT_RUN", "owner_tests": "NOT_RUN",
        "old_main": "NOT_RUN", "r5_review_activation": "NOT_ACTIVATED",
        "pin_verification": "DECLARATIONS_ONLY_NO_REHASH", "activation_performed": False,
        "data_reads": {path: {"count": READ_COUNTS[path], "bytes": len(READS[path]),
                             "limit": READ_LIMITS[path]} for path in YAML_FILES},
        "assignment": {"difficulty": "medium", "requested_model": "gpt-6.1-sol",
                       "requested_reasoning_effort": "medium", "actual_model": "unverified"},
        "limitations": [
            "Sequential snapshot, not atomic or live evidence",
            "Hashes and correction activation are declarations, not verified files",
            "R3 history retained; current r4 four CLOSED and three OPEN P2 are declarations only",
            "Required historical fields and whole common records checked; preparation extras grant no execution",
            "New names follow request literally: publication_files, immutable_history, unchanged_sources, behavior",
            "Parent adoption is a target state; author-only turn does not claim it already matches",
            "External 480 PASS remains bound to r4 predecessor; r5 verification NOT_RUN",
            "Collected remains null: no collection-header evidence inferred from passed count",
            "Parent owns r5 pair/source/intake/adoption and execution decision; Kuhn owns new wrapper/report",
            "Metadata PASS grants no activation, dispatch, execution or grant-consumption authority",
        ],
        "retry": "NOT_ATTEMPTED", "bypass": "NOT_ATTEMPTED",
    }, indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(json.dumps({
            "result": "FAIL_PM_HYPERV_R5_SUBMISSION_STATE_METADATA_CHECK",
            "error_type": type(error).__name__, "raw_error": str(error),
            "data_read_counts": READ_COUNTS, "owner_tests": "NOT_RUN", "old_main": "NOT_RUN",
            "activation_performed": False, "retry": "NOT_ATTEMPTED", "bypass": "NOT_ATTEMPTED",
        }, indent=2), file=sys.stderr)
        raise SystemExit(1)
