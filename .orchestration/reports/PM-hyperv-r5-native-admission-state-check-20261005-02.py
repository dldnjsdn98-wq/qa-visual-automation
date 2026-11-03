"""PM-HYPERV-R5-NATIVE-ADMISSION-STATE-20261005-01; author-only support.
Source: live AGENTS.md; previously reviewed external-review-state checker as
SOURCE text (safe strict three-YAML loader, 66 IDs, history definitions); current
TASKS.yaml, PROJECT_STATE.yaml, ACCEPTANCE.yaml as DATA only. No old main/import.
Difficulty medium; requested gpt-6.1-sol/medium; actual unverified. Reused support,
resume interface has no model override; this is not a model-application claim.
Checker/tests/runtime/probes NOT_RUN in authoring. Only this NEW file is authored.
PM separately intakes final08 pair, freezes native manifest, adopts shared state,
sets stage mapping, dispatches and decides checker execution. No role messages.
Author-time YAML is still pending review/native admission: target not adopted.
Runtime data allowlist: exactly the three YAML, once each, <=2 MiB, no-link,
unique-key SafeLoader and established bundled executable -I -S -B assertions.
No owner/hash/intake/receipt/JUnit query, store access, native call or grant action.
No completion stage: launch_observed=0, actual_read_attempts=0, management_reads=0,
grant=UNCONSUMED; native receipt/result outputs absent until a separate checker.

Canonical NEW fields, for PM review/mapping, not claimed existing schema:
activation record uses identity, activation/activation_sha256/activation_bytes,
input_manifest/input_manifest_sha256/input_manifest_bytes, candidate_id/sha256,
source_pins, status, delivery_status, execution_status and zero-count fields.
Native task maps activation to activation_handoff, manifest to
current_input_manifest (with corresponding sha256/bytes), identity to identity;
source_pins/counts/model/status/delivery/start match the common activation record.
source_pins has exactly policy/payload/agent/invocation, each path/sha256/bytes.
The same source_pins must be in the accepted r5 review record: PM populates these
from already reviewed r5 metadata. Invocation literal pin is known in the three
YAML; policy/payload/agent literals are not available there at author-time.
Their declared pin format and exact review/activation/task equality are checked;
this checker cannot independently prove their r5 source origin or actual bytes.
Native activation/manifest hashes are PM-frozen declarations, format/equality
checked only; neither referenced file is read. Pending status does not imply
message delivery, process launch or actual management query.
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



# Override only next-stage expectations; predecessor definitions remain history.
ADMISSION = "BLOCKED_PENDING_R5_INDEPENDENT_IMPLEMENTATION_REVIEW"
R5_REVIEW_KEY = "hyperv_r5_implementation_review_20261005"
R5_RECEIPT = (
    ".orchestration/reports/PM-hyperv-r5-pure-verification-20261005-01/"
    "run-20261005T083921787Z-19fdd579510146cfa10ec073d6bbf93c/receipt.json"
)
R5_RECEIPT_SHA256 = "f1251da01dc39221e8777784fb7fc790af922b4a1126ef185d2e7e4d101af0be"
R5_SUBMISSION_EXPECTED.update({
    "status": "VERIFIED_HUMAN_EXTERNAL_EXECUTION_PENDING_INDEPENDENT_R5_REVIEW",
    "behavior": "HUMAN_EXTERNAL_492PASS_BOUND_EXECUTION_EVIDENCE",
    "collected": None, "passed": 492, "failed": 0, "errors": 0, "skipped": 0,
    "exit_code": 0, "execution_receipt": R5_RECEIPT,
})
R4_SUBMISSION_EXPECTED = {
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
}


def common(documents, key):
    records = [document[key] for document in documents]
    require(all(isinstance(record, dict) for record in records), key + ": expected mappings")
    require(records[0] == records[1] == records[2], key + ": entire common record differs")
    return records[0]



def historical_records(documents):
    policies = [doc[POLICY_KEY] for doc in documents]
    for policy, label in zip(policies, YAML_FILES):
        fields(policy, {"actual_read_attempts": 0, "current_execution_admission": ADMISSION}, label)
        fields(policy["console186_verification"], CONSOLE186, label + " historical186")
        fields(policy["implementation_submission"], SUBMISSION, label + " historical failed submission")
        fields(policy["user_console_verification"], HISTORICAL_CONSOLE, label + " historical console")
        fields(policy["static_test_id_correction"], STATIC_CORRECTION, label + " static correction")
        diagnostic(policy["environment_start_diagnostic"], label + " historical diagnostic")
        fields(policy["environment_start_diagnostic"], {
            "attempts": 1, "result": "ENVIRONMENT_FAILED_BEFORE_PYTHON_START",
            "retries": 0, "pytest_runs": 0, "file_modifications": 0,
            "actual_management_reads": 0, "permission_rejection_observed": False,
            "versions_observed": None,
        }, label + " diagnostic preservation")
    for key in HISTORY_KEYS:
        require(policies[0][key] == policies[1][key] == policies[2][key], "historical common mismatch: " + key)
    r3 = common(documents, REVIEW_KEY)
    fields(r3, REVIEW_EXPECTED, "r3 implementation review history")
    fields(r3["owner_correction"], CORRECTION_EXPECTED, "r3 correction history")
    exact_ids(r3["findings"], FINDINGS, "r3 seven historical findings")
    r4 = common(documents, R4_REVIEW_KEY)
    fields(r4, R4_REVIEW_EXPECTED, "r4 completed review pins and outputs")
    fields(r4, {
        "report": ".orchestration/reports/REVIEW-HYPERV-READINESS-001-08-r4-implementation-01.md",
        "handoff": ".orchestration/handoffs/REVIEW-HYPERV-READINESS-001-08-r4-implementation-01.md",
        "completed_turn": "01a1073d-70f1-7c02-a9ce-09af8650ddc9",
        "completed_cursor": "88859a06-f724-42d5-9105-d57593ac4cc0:28",
        "management_reads": 0,
    }, "r4 preserved reviewer history")
    exact_ids(r4["closed_findings"], R4_CLOSED, "r4 four CLOSED")
    exact_ids(r4["open_findings"], R4_OPEN, "r4 three OPEN P2")
    require(set(R4_CLOSED).isdisjoint(R4_OPEN) and set(R4_CLOSED) | set(R4_OPEN) == set(FINDINGS),
            "historical finding partition differs")
    predecessor = common(documents, "hyperv_r4_submission_20261004")
    fields(predecessor, R4_SUBMISSION_EXPECTED, "r4 bound 480PASS predecessor")
    fields(predecessor["external_verification"], {
        "receipt_sha256": "a82393b556aaffa3f26b3c40ff30ba633d2e994f4ff8af159cb7a5a88e73821b",
        "receipt_bytes": 42717, "execution_attempts": 1, "process_started": True,
        "executed_testcases": 480, "failures": 0, "errors": 0, "skipped": 0,
        "independent_acceptance": "NOT_GRANTED",
    }, "r4 external declaration preserved")
    fields(predecessor["review_dispatch"], {
        "status": "COMPLETED_R4_CHANGES_REQUESTED_NOT_EXECUTABLE",
        "activation": ".orchestration/handoffs/REVIEW-HYPERV-READINESS-001-r4-implementation-01.md",
        "activation_sha256": "0036c9c59909205a6504ae83fb29b6db110aa752b0aea527a85e2bbaf1bd7243",
        "input_manifest": ".orchestration/reports/PM-hyperv-r4-review-inputs-20261004-01.json",
        "input_manifest_sha256": "f4ff6383e9c8b01a57affd5d2d67c8378b9be37459352c9c44eeec7fe2a4d7d0",
        "requested_model": "gpt-6.1-sol", "requested_reasoning_effort": "high", "actual_model": "unverified",
    }, "r4 reviewer dispatch/input pins preserved")
    fields(predecessor["utf8_runner_correction"], {
        "authority": "DIRECT_HUMAN_ASYNC_REPLY_UTF8_RUNNER_EXTERNAL_ONE_RUN_ONLY",
        "execution": "ACTUAL_HUMAN_EXTERNAL_PROCESS_COMPLETED_EXIT0",
    }, "r4 human authority history")
    return r4, predecessor



# New-stage overrides only; historical r3/r4 expectations stay unchanged.
ADMISSION = "EXACT_R5_EXECUTABLE_ONE_SHOT_PM_ACTIVATED"
NATIVE_KEY = "hyperv_native_one_shot_activation_20261005"
NATIVE_IDENTITY = "HYPERV-READINESS-001/r3/one"
NATIVE_ACTIVATION = ".orchestration/handoffs/HYPERV-READINESS-001-native-one-shot-20261005-01.md"
NATIVE_MANIFEST = ".orchestration/reports/PM-hyperv-r5-native-admission-inputs-20261005-01.json"
R5_REPORT = ".orchestration/reports/REVIEW-HYPERV-READINESS-001-08-r5-implementation-01.md"
R5_HANDOFF = ".orchestration/handoffs/REVIEW-HYPERV-READINESS-001-08-r5-implementation-01.md"
R5_REPORT_SHA256 = "a9c2e5c19ea6f90d8098bd42faf924f1ac2e03f21ca6e8ecc144831a5fc191d6"
R5_HANDOFF_SHA256 = "02ab49137bc1cd6b497fe66fbc98ced9157e78a792f93f951d7bd1aab5077b8a"
R5_INVOCATION_SHA256 = "d8777d49ac381a6e29057df316faf4d9062a47682b7248231623feb8fa7096d6"
R5_SUBMISSION_EXPECTED.update({
    "status": "INDEPENDENTLY_ACCEPTED_EXECUTABLE_EXACT_INFORMATION_ONLY",
    "independent_rereview": "COMPLETED_ACCEPTED_EXECUTABLE", "executable": "EXECUTABLE",
    "execution_receipt_sha256": R5_RECEIPT_SHA256,
    "invocation_sha256": R5_INVOCATION_SHA256, "invocation_bytes": 15166,
})
ZERO_NATIVE = {"launch_observed": 0, "actual_read_attempts": 0,
               "management_reads": 0, "grant": "UNCONSUMED"}
NATIVE_MODEL = {"requested_model": "gpt-6.1-sol", "requested_reasoning_effort": "medium",
                "actual_model": "unverified"}


def pin(record, path_key, hash_key, size_key, label):
    require(isinstance(record, dict), label + ": expected mapping")
    path, digest, size = (record.get(key) for key in (path_key, hash_key, size_key))
    require(isinstance(path, str) and path.startswith((".orchestration/", "docs/architecture/"))
            and "\\" not in path and ":" not in path
            and all(part not in ("", ".", "..") for part in path.split("/")),
            label + ": invalid relative declared path")
    require(isinstance(digest, str) and len(digest) == 64
            and all(char in "0123456789abcdef" for char in digest), label + ": invalid SHA256 declaration")
    require(type(size) is int and size > 0, label + ": invalid byte declaration")
    return {"path": path, "sha256": digest, "bytes": size}


def source_pins(record, label):
    require(isinstance(record, dict) and set(record) == {"policy", "payload", "agent", "invocation"},
            label + ": exact four reviewed source pins required")
    result = {}
    for name in ("policy", "payload", "agent", "invocation"):
        value = record[name]
        require(isinstance(value, dict) and set(value) == {"path", "sha256", "bytes"},
                label + ": invalid canonical pin " + name)
        result[name] = pin(value, "path", "sha256", "bytes", label + " " + name)
    require(len({item["path"] for item in result.values()}) == 4, label + ": duplicate source paths")
    fields(result["invocation"], {"sha256": R5_INVOCATION_SHA256, "bytes": 15166},
           label + " existing r5 invocation pin")
    return result


def native_progress(record, label):
    require(record.get("status") in ("READY", "IN_PROGRESS"), label + ": no completion stage allowed")
    fields(record, ZERO_NATIVE, label + " before any native receipt")
    fields(record, NATIVE_MODEL, label + " requested model")
    delivery, start = record.get("delivery_status"), record.get("execution_status")
    require(isinstance(delivery, str) and
            (delivery == "NOT_DISPATCHED" or delivery.startswith("DELIVERED")),
            label + ": separate explicit delivery required")
    require(isinstance(start, str) and
            (start in ("NOT_STARTED", "IN_PROGRESS", "STARTED") or start.startswith("STARTED_")),
            label + ": separate explicit start required")
    if delivery == "NOT_DISPATCHED":
        require(start == "NOT_STARTED", label + ": start without delivery")
    if start != "NOT_STARTED":
        require(delivery.startswith("DELIVERED"), label + ": start requires delivered declaration")
    # READY or IN_PROGRESS never supplies receipt/count evidence by itself.
    for key in ("native_receipt", "native_receipt_sha256", "execution_receipt", "execution_receipt_sha256",
                "native_result", "exit_code", "report", "report_sha256", "handoff", "handoff_sha256"):
        if key in record:
            fields(record, {key: None}, label + " completion evidence must remain absent")
    return {"status": record["status"], "delivery_status": delivery, "execution_status": start}


def main():
    require(not sys.argv[1:], "usage: established-python -I -S -B this-checker.py")
    require(Path(sys.executable) == PYTHON, "use established bundled Python")
    require(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode, "use -I -S -B")
    tasks_doc, state, acceptance = load_yaml_files()
    documents = (tasks_doc, state, acceptance)
    rows = tasks_doc["tasks"]
    require(isinstance(rows, list) and all(isinstance(row, dict) for row in rows), "invalid tasks")
    require(len(EXPECTED_IDS) == 66, "checker ID count differs")
    exact_ids([row["id"] for row in rows], EXPECTED_IDS, "66 task IDs")
    tasks = {row["id"]: row for row in rows}
    r4_review, r4_submission = historical_records(documents)
    submission = common(documents, R5_SUBMISSION_KEY)
    fields(submission, R5_SUBMISSION_EXPECTED, "r5 accepted information-only submission")
    correction = common(documents, R5_KEY)
    fields(correction, {key: value for key, value in R5_EXPECTED.items()
                        if key not in ("status", "independent_rereview")}, "r5 source correction history")
    exact_ids(correction["finding_ids"], R4_OPEN, "historical narrow r5 correction scope")
    r5_review = common(documents, R5_REVIEW_KEY)
    fields(r5_review, {
        "task_id": "REVIEW-HYPERV-READINESS-001", "revision": "r5", "status": "DONE",
        "result": "ACCEPTED", "executable": "EXECUTABLE", "required_findings": [],
        "report": R5_REPORT, "report_sha256": R5_REPORT_SHA256, "report_bytes": 22472,
        "handoff": R5_HANDOFF, "handoff_sha256": R5_HANDOFF_SHA256, "handoff_bytes": 2059,
        "requested_model": "gpt-6.1-sol", "requested_reasoning_effort": "high", "actual_model": "unverified",
        "management_reads": 0, "grant": "UNCONSUMED",
    }, "r5 final independent review declared pair")
    exact_ids(r5_review["closed_findings"], FINDINGS, "r5 all seven CLOSED")
    if "open_findings" in r5_review:
        fields(r5_review, {"open_findings": []}, "r5 no remaining open findings")
    authority = common(documents, QUERY_AUTHORITY_KEY)
    fields(authority, QUERY_AUTHORITY_EXPECTED, "necessary-query authority prerequisites unchanged")
    require(authority == QUERY_AUTHORITY_EXPECTED, "necessary-query authority changed or extended")
    native = common(documents, NATIVE_KEY)
    fields(native, {
        "task_id": "HYPERV-READINESS-001", "identity": NATIVE_IDENTITY,
        "activation": NATIVE_ACTIVATION, "input_manifest": NATIVE_MANIFEST,
        "candidate_id": submission["candidate_id"], "candidate_sha256": submission["candidate_sha256"],
    }, "exact PM native one-shot activation declarations")
    activation_pin = pin(native, "activation", "activation_sha256", "activation_bytes", "native activation")
    manifest_pin = pin(native, "input_manifest", "input_manifest_sha256", "input_manifest_bytes", "native manifest")
    accepted_pins = source_pins(r5_review["source_pins"], "accepted r5 source pins")
    require(source_pins(native["source_pins"], "native source pins") == accepted_pins,
            "native pins differ from accepted r5 source declarations")
    progress = native_progress(native, "common native pending stage")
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
            "status": "DONE", "last_accepted_revision": "r3", "last_accepted_review_result": "ACCEPTED",
            "current_revision": "r3", "current_revision_review_result": "ACCEPTED", "review_result": "ACCEPTED",
            "r3_review_result": "ACCEPTED_EXACT_R3_CONTRACT_ONLY",
        }, task_id + " accepted r3 contract unchanged")
    prep, review, hyperv = (tasks[key] for key in CHAIN[2:])
    fields(prep, {
        "status": "DONE", "current_revision": "r5", "review_result": "ACCEPTED",
        "current_candidate": submission["candidate_id"], "current_candidate_sha256": submission["candidate_sha256"],
        "requested_model": "gpt-6.1-sol", "requested_reasoning_effort": "high", "actual_model": "unverified",
    }, "PREP accepted r5")
    fields(review, {
        "status": "DONE", "current_revision": "r5", "review_result": "ACCEPTED",
        "executable_result": "EXECUTABLE", "required_findings": [],
        "report": R5_REPORT, "report_sha256": R5_REPORT_SHA256,
        "handoff": R5_HANDOFF, "handoff_sha256": R5_HANDOFF_SHA256,
        "requested_model": "gpt-6.1-sol", "requested_reasoning_effort": "high", "actual_model": "unverified",
    }, "live REVIEW accepted r5 final pair")
    fields(hyperv, {
        "identity": NATIVE_IDENTITY, "review_result": None,
        "activation_handoff": NATIVE_ACTIVATION,
        "activation_handoff_sha256": activation_pin["sha256"], "activation_handoff_bytes": activation_pin["bytes"],
        "current_input_manifest": NATIVE_MANIFEST,
        "current_input_manifest_sha256": manifest_pin["sha256"], "current_input_manifest_bytes": manifest_pin["bytes"],
    }, "native task exact activation/manifest matching common record")
    require(native_progress(hyperv, "live native pending stage") == progress, "native common/task progress differs")
    require(source_pins(hyperv["source_pins"], "native task source pins") == accepted_pins,
            "native task pins differ from accepted common review/activation")
    for task_id in OLD_DONE:
        fields(tasks[task_id], {"status": "DONE"}, task_id + " historical DONE")
    for task_id in OLD_DONE[:-1]:
        fields(tasks[task_id], {"review_result": "ACCEPTED"}, task_id + " historical acceptance")
    for doc, label in ((state, "state"), (acceptance, "acceptance")):
        fields(doc["guest_setup_next_step_20261003"], {
            "actual_read_attempts": 0, "actual_execution_admission": ADMISSION,
        }, label + " guest one-shot admission only")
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
        for criterion in criteria:
            fields(criterion, {"status": "NOT_RUN"}, label + " " + criterion["id"])
    q0 = acceptance["desktop_q0_spec_review_gate_20261003"]
    fields(q0, {"status": "ACCEPTED_EXACT_SPECIFICATION_AND_FINITE_NO_GO_PACKET_ONLY"}, "Q0")
    tokens(q0["owner_result"], ("NO_GO", "N4"), "full Q0 still NO_GO")
    tokens(q0["remaining"], ("N4",), "Q0 remaining")
    tokens(q0["runtime"], ("NOT_RUN", "NOT_MATERIALIZED", "executionGo=false"), "full Q0 runtime")
    require(set(READS) == set(READ_LIMITS) == set(READ_COUNTS) == set(YAML_FILES)
            and len(READ_COUNTS) == 3 and all(count == 1 for count in READ_COUNTS.values()),
            "exact three metadata data reads required")
    print(json.dumps({
        "result": "PASS_PM_HYPERV_R5_NATIVE_ADMISSION_STATE_METADATA_ONLY",
        "unique_task_ids": 66, "chain_statuses": {key: tasks[key]["status"] for key in CHAIN},
        "dependencies": dependencies, "r5_submission": submission, "r5_implementation_review": r5_review,
        "r5_correction": correction, "r4_implementation_review": r4_review, "r4_submission": r4_submission,
        "native_activation": native, "native_progress": progress, "declared_source_pins": accepted_pins,
        "necessary_query_authority": authority, "current_execution_admission": ADMISSION,
        "launch_observed": 0, "actual_management_reads": 0, "grant": "UNCONSUMED",
        "phase_statuses": ["ACCEPTED", "ACCEPTED", "IN_PROGRESS"], "ac_not_run": 12,
        "full_q0": "NO_GO/NOT_RUN", "proof": "BLOCKED", "completion_modeled": False,
        "agent_test_execution": "NOT_RUN", "old_main": "NOT_RUN", "activation_performed": False,
        "data_reads": {path: {"count": READ_COUNTS[path], "bytes": len(READS[path]),
                             "limit": READ_LIMITS[path]} for path in YAML_FILES},
        "assignment": {"difficulty": "medium", "requested_model": "gpt-6.1-sol",
                       "requested_reasoning_effort": "medium", "actual_model": "unverified",
                       "resume_model_override": "UNAVAILABLE_NOT_CLAIMED"},
        "limitations": [
            "PM review target schema; authoring does not adopt state, freeze manifests or dispatch",
            "Sequential YAML snapshot is not atomic; entire common records must agree including extra fields",
            "Final08 pair hash/bytes, 492PASS and receipt hash are declarations only, no evidence file queried",
            "Policy/payload/agent pin origin and bytes are unverified; exact declared review/activation/task equality only",
            "Invocation literal pin retained from existing r5 YAML; activation/manifest format/equality only",
            "R3/r4 histories retained; native READY/IN_PROGRESS models no launch/read/receipt completion",
            "Delivery/start are separate declarations; they imply no actual management launch or consumed grant",
            "No store/native call, grant action, runtime/probe/retry/bypass or wider/full-Q0 authority",
            "PM owns final08 intake, native manifest, stage mapping, shared-state edits, dispatch and checker execution",
        ],
        "retry": "NOT_ATTEMPTED", "bypass": "NOT_ATTEMPTED",
    }, indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(json.dumps({
            "result": "FAIL_PM_HYPERV_R5_NATIVE_ADMISSION_STATE_METADATA_CHECK",
            "error_type": type(error).__name__, "raw_error": str(error), "data_read_counts": READ_COUNTS,
            "agent_test_execution": "NOT_RUN", "old_main": "NOT_RUN", "activation_performed": False,
            "completion_modeled": False, "retry": "NOT_ATTEMPTED", "bypass": "NOT_ATTEMPTED",
        }, indent=2), file=sys.stderr)
        raise SystemExit(1)
