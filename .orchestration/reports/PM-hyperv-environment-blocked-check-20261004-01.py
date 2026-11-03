"""CHECKPOINT-HYPERV-ENV-BLOCKED-20261004-01; parent-run metadata only.

Authoring/checkpoint/tests NOT_RUN. Medium; requested gpt-6.1-sol/medium;
actual unverified. Exactly three named YAML and two named JSON data inputs.
Established bundled Python -I -S -B and project PyYAML only. No discovery,
Git, subprocess, owner code/import/tests, probes, management reads, messages,
writes, retries, admission or artifact rehash. Manifest pins are declarations.
The intake result did not exist at authoring; parent must finish it before run.
Prior checkers supply copied structural patterns only, never runtime imports.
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
MANIFEST = ".orchestration/reports/PM-hyperv-prep-intake-20261004-01.json"
RECEIPT = ".orchestration/reports/PM-hyperv-prep-intake-result-20261004-01.json"
POLICY_KEY = "hyperv_internal_read_policy_r3_20261004"
ADMISSION = "BLOCKED_ENVIRONMENT_FAILED_PURE_FAKES_AND_PENDING_IMPLEMENTATION_REVIEW"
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
    "pin_total_bytes": 182501, "pin_manifest": MANIFEST,
    "pin_result": RECEIPT,
}
PIN_BASE = ".orchestration/reports/PREP-HYPERV-READINESS-001-03/"
PIN_ROWS = (
    (PIN_BASE + "readiness.ps1", 12034, "3dea0d9e74810df766f4e089773471d4b15225ba2a8c6f7dcb0bab0f84ff5ca4"),
    (PIN_BASE + "agent-binding.js.txt", 20347, "4be8eb83f481f127538d429cd9c5873c775b5314719f1258c6067f62207c08de"),
    (PIN_BASE + "readiness_policy.py", 36307, "3b849f0add477cb4dcb7156f943dfc38727ea2dcd845f99a8ba7b69759b518a8"),
    (PIN_BASE + "test_readiness_policy.py", 44085, "a97afe3489dcf69155ec20f9dba92e739fc61628b5e59bce0377ccf9573b234a"),
    (PIN_BASE + "payload_source_fake.py", 10086, "a10e2e5d4fc48343e86146c54f691d24315e04a55190216a0f887eca9f6095e1"),
    (PIN_BASE + "purepolicy-notes.md", 5326, "ca1d0383e041fde51f2a2bda7bbe60b4be5d3358a3dc0b6cb14ef4018232b91a"),
    (PIN_BASE + "test-case-map.json", 6446, "774c7d9aeb7fe0e357f646beba59463e5932b922c6f38f170cc964d002ad1011"),
    (PIN_BASE + "invocation.json", 10567, "472f820b590f5b24ab3903b3d3afad7d0c05c27cbc9c43fff95a8e892467520f"),
    (PIN_BASE + "fake-results.json", 7201, "4ea7a8d0193779050bcc690886626a3e66e5fec5bec7dd8cd9c39cc10225984c"),
    (PIN_BASE + "publication-integrity.json", 6898, "b5fbe2b97522ccf33143e61cca55ecb241c6fe75c85a19341781542817d14ecd"),
    (".orchestration/reports/PREP-HYPERV-READINESS-001-03.md", 16310, "a3ab50b133898d025a0b295029cdac831630b99905f3c95cb892669b0256c456"),
    (".orchestration/handoffs/PREP-HYPERV-READINESS-001-03.md", 6894, "9411c621ca5dcf8f01e42da97266c71020f74d80a1f54eaed04b8f3bdd7427a6"),
)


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


def check_pins():
    manifest, receipt = json_mapping(MANIFEST), json_mapping(RECEIPT)
    rows = manifest["files"]
    require(isinstance(rows, list) and all(isinstance(row, dict) for row in rows), "invalid manifest files")
    exact_ids([row["path"] for row in rows], {item[0] for item in PIN_ROWS}, "12 explicit pins")
    indexed = {row["path"]: row for row in rows}
    for path, size, digest in PIN_ROWS:
        fields(indexed[path], {"path": path, "bytes": size, "sha256": digest}, "manifest pin " + path)
    require(len(rows) == 12 and sum(row["bytes"] for row in rows) == 182501, "pin count/total differs")
    # Intake result schema was unavailable at authoring. Accept an explicit PASS
    # result (including a named PASS_* checkpoint) and validate any repeated
    # manifest/count/byte/file declarations, without following artifact paths.
    result = receipt.get("result", receipt.get("status"))
    require(isinstance(result, str) and (result == "PASS" or result.startswith("PASS_")),
            "intake receipt must explicitly report PASS")
    for key in ("result", "status"):
        if key in receipt:
            value = receipt[key]
            require(isinstance(value, str) and (value == "PASS" or value.startswith("PASS_")),
                    "conflicting intake receipt outcome: " + key)
    for key in ("file_count", "pin_file_count"):
        if key in receipt:
            fields(receipt, {key: 12}, "intake receipt")
    for key in ("total_bytes", "pin_total_bytes"):
        if key in receipt:
            fields(receipt, {key: 182501}, "intake receipt")
    for key in ("manifest", "pin_manifest"):
        if key in receipt:
            fields(receipt, {key: MANIFEST}, "intake receipt")
    if "files" in receipt:
        entries = receipt["files"]
        require(isinstance(entries, list) and all(isinstance(row, dict) for row in entries), "invalid receipt files")
        exact_ids([row["path"] for row in entries], set(indexed), "receipt pins")
        for row in entries:
            fields(row, {key: indexed[row["path"]][key] for key in ("path", "bytes", "sha256")}, "receipt pin")
    return result


def main():
    require(not sys.argv[1:], "usage: established-python -I -S -B this-checker.py")
    require(Path(sys.executable).resolve() == PYTHON.resolve(), "use established bundled Python")
    require(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode, "use -I -S -B")
    tasks_doc, state, acceptance = load_yaml_files()
    rows = tasks_doc["tasks"]
    require(isinstance(rows, list) and all(isinstance(row, dict) for row in rows), "invalid tasks")
    require(len(EXPECTED_IDS) == 66, "checker ID count differs")
    exact_ids([row["id"] for row in rows], EXPECTED_IDS, "66 unique task IDs")
    tasks = {row["id"]: row for row in rows}
    submissions = []
    for doc, label in zip((tasks_doc, state, acceptance), YAML_FILES):
        policy = doc[POLICY_KEY]
        fields(policy, {"actual_read_attempts": 0, "current_execution_admission": ADMISSION}, label)
        submission = policy["implementation_submission"]
        fields(submission, SUBMISSION, label + " implementation submission")
        submissions.append(submission)
    require(submissions[0] == submissions[1] == submissions[2], "common submission dicts differ")
    dependencies = {}
    for task_id, owner, predecessor in zip(CHAIN, OWNERS, ("REVIEW-DESKTOP-Q0-SPEC-001",) + CHAIN[:-1]):
        task = tasks[task_id]
        require(type(task["owner"]) in (str, int) and str(task["owner"]).zfill(2) == owner, task_id + ": owner differs")
        fields(task, {"phase": 3, "actual_model": "unverified", "tests": []}, task_id)
        dependencies[task_id] = check_dependencies(task, tasks)
        require(dependencies[task_id] == [predecessor], task_id + ": chain differs")
    arch, review, prep = (tasks[key] for key in CHAIN[:3])

    for task in (arch, review):
        fields(task, {"status": "DONE", "last_accepted_revision": "r3",
                      "prior_accepted_revision": "r2",
                      "last_accepted_review_result": "ACCEPTED",
                      "current_revision": "r3", "current_revision_review_result": "ACCEPTED",
                      "historical_generic_fields_revision": "r2",
                      "review_result": "ACCEPTED", "initial_review_result": "CHANGES_REQUESTED",
                      "review_scope": "EXACT_R2_STATIC_DOCUMENT_CORRECTION_ONLY;noexecutionqualification",
                      "execution_admission": "NOT_EXECUTABLE/PAYLOAD_ADMISSION_UNBOUND",
                      "closed_findings": ["HYR08-001"], "required_findings": [],
                      "r3_review_result": "ACCEPTED_EXACT_R3_CONTRACT_ONLY"}, task["id"])
    fields(arch, {
        "output_report": ".orchestration/reports/ARCH-HYPERV-READINESS-001-02-r2.md",
        "output_report_sha256": ARCH_R2_REPORT,
        "output_handoff": ".orchestration/handoffs/ARCH-HYPERV-READINESS-001-02-r2.md",
        "output_handoff_sha256": ARCH_R2_HANDOFF,
        "output_amendment": "docs/architecture/hyperv-readiness-amendment.md",
        "output_amendment_sha256": AMENDMENT_R2,
        "activation_handoff_sha256": "31ef3e2443beee0e04b0fcba9947769ef62e889733d1f2452588b5aaea7ecb59",
        "correction_handoff_sha256": "104f7ee65b75d5cf3d258e1fda671e4b575427d71dfd0bae5d3b2416ff48a0d2",
        "r3_activation_handoff": ".orchestration/handoffs/ARCH-HYPERV-READINESS-001-r3-01.md",
        "r3_activation_handoff_sha256": "cac6b5171fd66a1ccfbf2fd277f968f679ee90c45e79bf5c57857d5f8534cc22",
        "r3_requested_model": "gpt-6.1-sol", "r3_requested_reasoning_effort": "high",
        "r3_actual_model": "unverified", "r3_delivery_status": "DELIVERED",
        "r3_execution_status": "COMPLETED_NO_ERROR",
        "r3_output_report": ".orchestration/reports/ARCH-HYPERV-READINESS-001-02-r3.md",
        "r3_output_report_sha256": "28f2c646d41c2e79abaaa90f670a4957406ce847491a08b146005266817b2232",
        "r3_output_handoff": ".orchestration/handoffs/ARCH-HYPERV-READINESS-001-02-r3.md",
        "r3_output_handoff_sha256": "cb41090b94c47dbf34ba8056e5d18fa287ea08e7738107506a0efa2745fc94dd",
        "r3_output_amendment": "docs/architecture/hyperv-readiness-amendment.md",
        "r3_output_amendment_sha256": "f25122df0d90d03a76c9d64d7df216f8b90de048ea954738ce062864308da0a4",
    }, "ARCH r3 / historical r2 metadata")
    fields(review, {
        "output_report": ".orchestration/reports/REVIEW-ARCH-HYPERV-READINESS-001-08-r2.md",
        "output_report_sha256": REVIEW_R2_REPORT,
        "output_handoff": ".orchestration/handoffs/REVIEW-ARCH-HYPERV-READINESS-001-08-r2.md",
        "output_handoff_sha256": REVIEW_R2_HANDOFF,
        "r2_activation_handoff_sha256": "c8dcb95f4340b510ab51116bf4f3521053d3258ec8c15686f1f68f060de84f99",
        "r3_activation_handoff": REVIEW_ACTIVATION,
        "r3_activation_handoff_sha256": "845869fd4014168f9abf9b983e9fb222c8ddfe60bc4b59a1ca1a9b9f68cfe9d2",
        "r3_requested_model": "gpt-6.1-sol", "r3_requested_reasoning_effort": "high",
        "r3_actual_model": "unverified", "r3_delivery_status": "DELIVERED",
        "r3_execution_status": "COMPLETED_NO_ERROR", "r3_required_findings": [],
        "r3_output_report": ".orchestration/reports/REVIEW-ARCH-HYPERV-READINESS-001-08-r3.md",
        "r3_output_report_sha256": "59dda481a01f75829464054053ab63f3bed589a81e65c7346e7a46c145a61793",
        "r3_output_handoff": ".orchestration/handoffs/REVIEW-ARCH-HYPERV-READINESS-001-08-r3.md",
        "r3_output_handoff_sha256": "99ad87d48f8e6275c2dc34d744c1b32818ff67dd0881d4c30b671e86fc82ad93",
    }, "REVIEW accepted r3 / historical r2 metadata")

    fields(prep, {"status": "BLOCKED", "execution_status": SUBMISSION_STATUS}, "PREP environment failure")
    for task_id in CHAIN[3:]:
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
    fields(state_setup, {"actual_read_attempts": 0, "actual_execution_admission": ADMISSION,
                        "arch_r2_final_report_sha256": ARCH_R2_REPORT,
                        "arch_r2_final_handoff_sha256": ARCH_R2_HANDOFF,
                        "arch_r2_final_amendment_sha256": AMENDMENT_R2,
                        "amendment_review_r2_report_sha256": REVIEW_R2_REPORT,
                        "amendment_review_r2_handoff_sha256": REVIEW_R2_HANDOFF}, "state historical r2")
    fields(ac_setup, {"actual_read_attempts": 0, "actual_execution_admission": ADMISSION,
                     "arch_amendment_sha256": AMENDMENT_R2,
                     "r2_review_report_sha256": REVIEW_R2_REPORT,
                     "r2_review_handoff_sha256": REVIEW_R2_HANDOFF,
                     "r2_review_result": "ACCEPTED_EXACT_R2_STATIC_DOCUMENT_CORRECTION"}, "acceptance historical r2")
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

    intake_result = check_pins()
    require(set(READS) == set(READ_LIMITS) == set(READ_COUNTS)
            and all(value == 1 for value in READ_COUNTS.values()), "exact five-file read accounting differs")
    print(json.dumps({
        "result": "PASS_PM_HYPERV_ENVIRONMENT_BLOCKED_METADATA_ONLY",
        "unique_task_ids": 66, "chain_statuses": {key: tasks[key]["status"] for key in CHAIN},
        "dependencies": dependencies, "execution_admission": ADMISSION,
        "implementation_submission": submissions[0], "intake_receipt_result": intake_result,
        "pin_file_count": 12, "pin_total_bytes": 182501,
        "pin_verification": "DECLARATIONS_ONLY_PRIOR_INTAKE_REUSED_NO_OWNER_REHASH",
        "actual_read_attempts": 0, "actual_management_reads": 0, "grant": "UNCONSUMED",
        "phase_statuses": ["ACCEPTED", "ACCEPTED", "IN_PROGRESS"],
        "ac_not_run": 12, "proof": "BLOCKED", "full_q0": "NO_GO_NOT_RUN",
        "policy_implementation_tests": "NOT_RUN", "final_source_tests": "NOT_RUN",
        "data_reads": {path: {"count": READ_COUNTS[path], "bytes": len(READS[path]),
                              "limit": READ_LIMITS[path]} for path in READ_LIMITS},
        "assignment": {"difficulty": "medium", "requested_model": "gpt-6.1-sol",
                       "requested_reasoning_effort": "medium", "actual_model": "unverified"},
        "limitations": ["Sequential metadata snapshot, not atomic or live evidence",
                        "PASS grants no execution or review admission",
                        "Intake PASS and pins are metadata, not fresh owner integrity verification",
                        "No owner code, tests, management reads, host probes or model verification"],
        "retry": "NOT_ATTEMPTED", "bypass": "NOT_ATTEMPTED",
    }, indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(json.dumps({"result": "FAIL_PM_HYPERV_ENVIRONMENT_BLOCKED_METADATA_CHECK",
                          "error_type": type(error).__name__, "raw_error": str(error),
                          "data_read_counts": READ_COUNTS, "retry": "NOT_ATTEMPTED",
                          "bypass": "NOT_ATTEMPTED"}, indent=2), file=sys.stderr)
        raise SystemExit(1)
