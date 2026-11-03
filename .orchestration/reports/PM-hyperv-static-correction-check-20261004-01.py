"""Current metadata-only checkpoint. No owner import/tests or prior mains."""
import json
import runpy
import stat
import sys
from pathlib import Path

ROOT = Path("C:/Dev/qa-visual-automation")
BASE = ROOT / ".orchestration/reports/PM-hyperv-environment-blocked-check-20261004-01.py"
PYTHON = Path("C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe")
if Path(sys.executable) != PYTHON or not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode):
    raise ValueError("Established metadata Python -I -S -B only")
for component in reversed((BASE,) + tuple(BASE.parents)):
    info = component.lstat()
    if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError("Named helper link rejected")
    if not (stat.S_ISREG(info.st_mode) if component == BASE else stat.S_ISDIR(info.st_mode)):
        raise ValueError("Invalid helper component")
if info.st_size > 256 * 1024:
    raise ValueError("Helper source too large")
# Parent reviewed this exact helper; definitions have no data reads.
env = runpy.run_path(str(BASE), run_name="metadata_definitions_only")
env["load_yaml_files"].__globals__["READ_LIMITS"] = {
    path: 2 * 1024 * 1024 for path in env["YAML_FILES"]
}
tasks_doc, state, acceptance = env["load_yaml_files"]()
require = env["require"]
fields = env["fields"]
tasks = {row["id"]: row for row in tasks_doc["tasks"]}
require(len(tasks_doc["tasks"]) == len(tasks) == 66 and set(tasks) == env["EXPECTED_IDS"], "66 IDs")
records = []
for document in (tasks_doc, state, acceptance):
    policy = document["hyperv_internal_read_policy_r3_20261004"]
    fields(policy, {"current_execution_admission": "BLOCKED_USER_REPORTED_TEST_ERRORS_PENDING_CORRECTED_SOURCE_AND_VERIFICATION", "actual_read_attempts": 0}, "Gate")
    report = policy["user_console_verification"]
    fields(report, {"passed": 179, "errors": 14, "executed_source_hash": None, "independent_acceptance": "NOT_GRANTED"}, "Historical human report")
    record = policy["static_test_id_correction"]
    fields(record, {"status": "STATIC_CORRECTION_DONE_PM_INTAKE_PASS_NOT_TEST_ACCEPTANCE",
                    "source_sha256": "0cee1488acb9a50f8163c504e973a51d9ee99439c8b43a820a8bc2e59dab56bf",
                    "source_bytes": 44209, "before_bytes": 44085,
                    "intake_receipt": "72e1d1", "intake_files": 5, "intake_bytes": 99825,
                    "corrected_source_tests": "NOT_RUN", "implementation_review": "NOT_ACTIVATED",
                    "actual_management_reads": 0}, "Static correction")
    records.append(record)
require(records[0] == records[1] == records[2], "Common correction records differ")
chain = env["CHAIN"]
for task_id in chain[:2]:
    fields(tasks[task_id], {"status": "DONE", "current_revision_review_result": "ACCEPTED"}, task_id)
for task_id in chain[2:]:
    fields(tasks[task_id], {"status": "BLOCKED"}, task_id)
fields(tasks[chain[2]]["static_test_id_correction"],
       {"status": "DONE_STATIC_CORRECTION_ONLY_OVERALL_PREP_BLOCKED",
        "current_source_sha256": records[0]["source_sha256"], "corrected_source_tests": "NOT_RUN"}, "Owner correction")
phases = {row["phase"]: row for row in acceptance["phases"]}
for phase, status in ((1, "ACCEPTED"), (2, "ACCEPTED"), (3, "IN_PROGRESS")):
    fields(phases[phase], {"status": status}, str(phase))
criteria = phases[3]["criteria"] + acceptance["desktop_transition"]["criteria"]
require(len(criteria) == 12 and all(row["status"] == "NOT_RUN" for row in criteria), "12 NOT_RUN")
fields(tasks["PROOF-DESKTOP-EXPORT-001"], {"status": "BLOCKED"}, "Proof")
counts = env["load_yaml_files"].__globals__["READ_COUNTS"]
require(counts == {path: 1 for path in env["YAML_FILES"]}, "3 bounded named data reads")
print(json.dumps({"result": "PASS_PM_STATIC_CORRECTION_CURRENT_METADATA_ONLY",
                  "task_ids": 66, "chain": {key: tasks[key]["status"] for key in chain},
                  "static_correction": "DONE", "corrected_source_tests": "NOT_RUN",
                  "independent_review": "NOT_ACTIVATED", "management_reads": 0,
                  "phase_statuses": ["ACCEPTED", "ACCEPTED", "IN_PROGRESS"],
                  "data_read_counts": counts, "old_main": "NOT_RUN"}))
