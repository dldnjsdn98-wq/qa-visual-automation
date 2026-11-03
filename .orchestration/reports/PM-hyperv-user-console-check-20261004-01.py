"""CHECKPOINT-HYPERV-USER-CONSOLE-20261004-01; parent-run metadata only.

Authoring execution/checkpoint/tests: NOT_RUN. Requested gpt-6.1-sol/medium;
actual unverified. Parent uses established bundled Python -I -S -B only.
Run the old checker with a non-main name after bounded no-link source checks;
call only its load_yaml_files function, exactly once, for three named YAMLs.
No old main, JSON traversal, owner imports/artifacts, pin hashing, tests,
runtime queries, commands, messages, writes, retries or review activation.
This metadata checkpoint is not a test fallback or independent acceptance.
"""
import json
import runpy
import stat
import sys
from pathlib import Path

ROOT = Path("C:/Dev/qa-visual-automation")
PYTHON = Path("C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe")
OLD_SOURCE = ROOT / ".orchestration/reports/PM-hyperv-environment-blocked-check-20261004-01.py"
SOURCE_LIMIT = 256 * 1024
YAML_FILES = (".orchestration/TASKS.yaml", ".orchestration/PROJECT_STATE.yaml",
              ".orchestration/ACCEPTANCE.yaml")
POLICY_KEY = "hyperv_internal_read_policy_r3_20261004"
ADMISSION = "BLOCKED_USER_REPORTED_TEST_ERRORS_PENDING_CORRECTED_SOURCE_AND_VERIFICATION"
PREP_STATUS = "USER_REPORTED_PARTIAL_TEST_EXECUTION_PENDING_ERROR_EVIDENCE"
CONSOLE = {
    "provenance": "DIRECT_HUMAN_REPORT_PM_READ_THREAD",
    "source_thread": "01a0d49d-f040-7e93-954c-25fcebdae0a8",
    "result_message": "01a1066e-bd1c-7113-ad57-ede947a94f65",
    "console_base_version": [3, 12, 10],
    "console_venv_version": [3, 12, 10], "pytest_version": "9.1.1",
    "passed": 179, "errors": 14, "reported_duration_seconds": 1.08,
    "full_traceback_received": False, "error_test_names_received": False,
    "executed_source_hash": None, "execution_time_utc": None, "exit_code": None,
    "case_to_requirement_mapping": "UNVERIFIED",
    "independent_acceptance": "NOT_GRANTED",
}
READ_COUNTS = {}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def fields(record, expected, label, exact=False):
    require(isinstance(record, dict), label + ": expected mapping")
    if exact:
        require(set(record) == set(expected), label + ": exact keys differ")
    for key, value in expected.items():
        require(key in record and type(record[key]) is type(value)
                and record[key] == value, label + ": differs at " + key)


def no_link_source():
    """Named source components only; reject Windows reparse points too."""
    for component in reversed((OLD_SOURCE,) + tuple(OLD_SOURCE.parents)):
        info = component.lstat()
        require(not stat.S_ISLNK(info.st_mode) and not
                (getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT),
                "old source link/reparse point rejected: " + str(component))
        require(stat.S_ISREG(info.st_mode) if component == OLD_SOURCE
                else stat.S_ISDIR(info.st_mode), "invalid source component: " + str(component))
    require(0 < info.st_size <= SOURCE_LIMIT, "old checker source byte bound exceeded")
    return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns)


def diagnostic(record, label):
    fields(record, {"python_started": False, "authority_consumed": True}, label)
    # Explicit metadata aliases only: no recursive search or path following.
    for keys, expected in (
        (("tool_receipt", "receipt", "launcher_receipt"), "ca065f"),
        (("exit_code", "launcher_exit_code"), 1),
        (("attempts", "launcher_attempts"), 1),
    ):
        present = [key for key in keys if key in record]
        require(bool(present), label + ": missing " + keys[0])
        for key in present:
            fields(record, {key: expected}, label)


def main():
    require(not sys.argv[1:], "usage: established-python -I -S -B this-checker.py")
    require(Path(sys.executable) == PYTHON, "use established bundled Python")
    require(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
            "use -I -S -B")
    before = no_link_source()
    old = runpy.run_path(str(OLD_SOURCE), run_name="pm_hyperv_metadata_definitions_only")
    require(no_link_source() == before, "old checker source changed while loading")
    require(old["ROOT"] == ROOT and old["YAML_FILES"] == YAML_FILES,
            "old checker named YAML contract differs")
    loader_globals = old["load_yaml_files"].__globals__
    require(not loader_globals["READS"] and not loader_globals["READ_COUNTS"],
            "old checker performed unexpected data reads at definition load")
    loader_globals["READ_LIMITS"] = {name: 2 * 1024 * 1024 for name in YAML_FILES}
    tasks_doc, state, acceptance = old["load_yaml_files"]()
    READ_COUNTS.update(loader_globals["READ_COUNTS"])
    require(READ_COUNTS == {name: 1 for name in YAML_FILES}
            and set(loader_globals["READS"]) == set(YAML_FILES),
            "exactly three named YAML reads once required")
    rows = tasks_doc["tasks"]
    require(isinstance(rows, list) and all(isinstance(row, dict) for row in rows),
            "invalid task rows")
    ids = [row["id"] for row in rows]
    require(len(old["EXPECTED_IDS"]) == 66 and len(ids) == 66
            and all(isinstance(item, str) for item in ids)
            and len(set(ids)) == 66 and set(ids) == old["EXPECTED_IDS"],
            "66 unique task IDs differ")
    tasks = {row["id"]: row for row in rows}
    policies = []
    for document, label in zip((tasks_doc, state, acceptance), YAML_FILES):
        policy = document[POLICY_KEY]
        fields(policy, {"actual_read_attempts": 0,
                        "current_execution_admission": ADMISSION}, label)
        fields(policy["implementation_submission"], old["SUBMISSION"],
               label + " historical implementation_submission")
        fields(policy["user_console_verification"], CONSOLE,
               label + " user_console_verification")
        diagnostic(policy["environment_start_diagnostic"], label + " diagnostic")
        policies.append(policy)
    for key in ("implementation_submission", "user_console_verification",
                "environment_start_diagnostic"):
        require(policies[0][key] == policies[1][key] == policies[2][key],
                "three common records differ: " + key)
    chain = old["CHAIN"]
    for task_id in chain[:2]:
        fields(tasks[task_id], {"status": "DONE", "last_accepted_revision": "r3",
                              "last_accepted_review_result": "ACCEPTED",
                              "current_revision": "r3",
                              "current_revision_review_result": "ACCEPTED",
                              "r3_review_result": "ACCEPTED_EXACT_R3_CONTRACT_ONLY"}, task_id)
    fields(tasks[chain[2]], {"status": "BLOCKED", "execution_status": PREP_STATUS}, "PREP")
    for task_id in chain[3:]:
        task = tasks[task_id]
        fields(task, {"status": "BLOCKED", "delivery_status": "NOT_DISPATCHED",
                      "execution_status": "NOT_STARTED", "requested_model": None,
                      "requested_reasoning_effort": None, "review_result": None}, task_id)
        for key in ("observed_turn", "activation_handoff", "activation_handoff_sha256"):
            require(task.get(key) in (None, ""), task_id + ": unexpected activation " + key)
    fields(state, {"current_phase": 3}, "state")
    fields(tasks["PROOF-DESKTOP-EXPORT-001"], {"status": "BLOCKED"}, "proof")
    for document, label in ((state, "state"), (acceptance, "acceptance")):
        fields(document["guest_setup_next_step_20261003"],
               {"actual_read_attempts": 0, "actual_execution_admission": ADMISSION}, label)
    phase_rows = acceptance["phases"]
    require(isinstance(phase_rows, list) and all(isinstance(row, dict)
            and type(row.get("phase")) is int for row in phase_rows), "invalid phases")
    phases = {row["phase"]: row for row in phase_rows}
    require(len(phases) == len(phase_rows), "duplicate phase IDs")
    for number, status in ((1, "ACCEPTED"), (2, "ACCEPTED"), (3, "IN_PROGRESS")):
        fields(phases[number], {"status": status}, "phase " + str(number))
    for criteria, expected, label in (
        (phases[3]["criteria"], {"AC-P3-%02d" % n for n in range(1, 5)}, "P3"),
        (acceptance["desktop_transition"]["criteria"],
         {"AC-DESKTOP-%02d" % n for n in range(1, 9)}, "desktop"),
    ):
        require(isinstance(criteria, list) and all(isinstance(row, dict) for row in criteria),
                label + ": invalid criteria")
        require(len(criteria) == len(expected)
                and {row["id"] for row in criteria} == expected, label + ": IDs differ")
        require(all(row["status"] == "NOT_RUN" for row in criteria), label + ": NOT_RUN lost")
    print(json.dumps({
        "result": "PASS_PM_HYPERV_USER_CONSOLE_METADATA_ONLY",
        "unique_task_ids": 66, "chain_statuses": {key: tasks[key]["status"] for key in chain},
        "execution_admission": ADMISSION, "user_console_verification": CONSOLE,
        "historical_implementation_submission": policies[0]["implementation_submission"],
        "environment_start_diagnostic": policies[0]["environment_start_diagnostic"],
        "actual_read_attempts": 0, "ac_not_run": 12, "proof": "BLOCKED",
        "phase_statuses": ["ACCEPTED", "ACCEPTED", "IN_PROGRESS"],
        "implementation_review_activation": "NOT_ACTIVATED",
        "old_main": "NOT_RUN", "owner_tests": "NOT_RUN", "runtime_queries": "NOT_RUN",
        "data_read_counts": READ_COUNTS,
        "assignment": {"difficulty": "medium", "requested_model": "gpt-6.1-sol",
                       "requested_reasoning_effort": "medium", "actual_model": "unverified"},
        "limitations": ["Sequential metadata snapshot; no live or atomic evidence",
                        "Human report has no traceback, source hash, execution time or exit code",
                        "No independent acceptance, test fallback or execution admission"],
        "retry": "NOT_ATTEMPTED", "bypass": "NOT_ATTEMPTED",
    }, indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(json.dumps({"result": "FAIL_PM_HYPERV_USER_CONSOLE_METADATA_CHECK",
                          "error_type": type(error).__name__, "raw_error": str(error),
                          "data_read_counts": READ_COUNTS, "old_main": "NOT_RUN",
                          "retry": "NOT_ATTEMPTED", "bypass": "NOT_ATTEMPTED"}, indent=2),
              file=sys.stderr)
        raise SystemExit(1)
