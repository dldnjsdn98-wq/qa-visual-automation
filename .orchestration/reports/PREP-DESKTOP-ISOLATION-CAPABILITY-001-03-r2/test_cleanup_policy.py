"""Deterministic fake callbacks only. Parent-run; never imports the native candidate.

Load only the NEW sibling helper by explicit path, including under -I -S -B.
Print one complete raw JSON record per case plus summary; fail with nonzero exit.
"""

import importlib.util
import json
from pathlib import Path


HELPER_PATH = Path(__file__).resolve().parent / "cleanup_policy.py"
SPEC = importlib.util.spec_from_file_location("r2_fake_cleanup_policy", HELPER_PATH)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError("NEW_HELPER_BINDING_UNAVAILABLE")
POLICY = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(POLICY)
OperationFailure = POLICY.OperationFailure
CleanupStop = POLICY.CleanupStop
run_policy = POLICY.run_policy


def failure(operation, code, message):
    return OperationFailure(operation, code, message)


def record(operation, code, message, error_type="OperationFailure"):
    return {"operation": operation, "type": error_type,
            "code": code, "message": message}


def resource(name, operation, error=None, attempted=True):
    return {"resource": name, "release_operation": operation, "obtained": True,
            "release_attempted": attempted,
            "release_succeeded": attempted and error is None,
            "release_attempts": 1 if attempted else 0, "cleanup_error": error}


def expected(resources, primary=None, cleanup=None, value=None):
    cleanup = [] if cleanup is None else cleanup
    stopped = primary is not None or bool(cleanup)
    return {"status": "STOP" if stopped else "PASS",
            "qualification": "NOT_ESTABLISHED" if stopped else "POLICY_ONLY",
            "primary_error": primary, "cleanup_errors": cleanup,
            "resources": resources, "value": None if stopped else value}


def callback(calls, name, error=None):
    def release():
        calls.append(name)
        if error is not None:
            raise error
    return release


def evidence(result, calls, wanted, wanted_calls, facts=None, wanted_facts=None):
    return {"result": result, "release_callbacks": calls,
            "expected_result": wanted, "expected_release_callbacks": wanted_calls,
            "facts": {} if facts is None else facts,
            "expected_facts": {} if wanted_facts is None else wanted_facts}


def read_primary_and_close_failure():
    calls = []
    read = record("ReadFile", 5, "read denied")
    close = record("CloseHandle", 6, "invalid close")
    def body(ledger):
        ledger.obtain("file", "CloseHandle", callback(calls, "file", failure(**close_args())))
        raise failure("ReadFile", 5, "read denied")
    return evidence(run_policy(body), calls,
                    expected([resource("file", "CloseHandle", close)], read, [close]), ["file"])


def close_args():
    return {"operation": "CloseHandle", "code": 6, "message": "invalid close"}


def success_then_final_close_failure():
    calls = []
    close = record("CloseHandle", 6, "invalid close")
    def body(ledger):
        ledger.obtain("file", "CloseHandle", callback(calls, "file", failure(**close_args())))
        return "body succeeded"
    return evidence(run_policy(body), calls,
                    expected([resource("file", "CloseHandle", close)], cleanup=[close]), ["file"])


def descriptor_primary_and_localfree_failure():
    calls = []
    primary = record("DescriptorProcessing", 13, "descriptor malformed")
    local = record("LocalFree", 6, "invalid descriptor free")
    def body(ledger):
        ledger.obtain("file", "CloseHandle", callback(calls, "file"))
        ledger.obtain("descriptor", "LocalFree", callback(
            calls, "descriptor", failure("LocalFree", 6, "invalid descriptor free")))
        try:
            raise failure("DescriptorProcessing", 13, "descriptor malformed")
        finally:
            # Do not raise the cleanup sentinel while a primary is propagating.
            ledger.release("descriptor")
    return evidence(run_policy(body), calls, expected([
        resource("file", "CloseHandle"), resource("descriptor", "LocalFree", local)
    ], primary, [local]), ["descriptor", "file"])


def cleanup_only_sentinel():
    calls = []
    close = record("CloseHandle", 6, "invalid close")
    def body(ledger):
        ledger.obtain("file", "CloseHandle", callback(calls, "file", failure(**close_args())))
        ledger.release("file")
        ledger.stop_if_cleanup_failed()
        return "unreachable"
    return evidence(run_policy(body), calls,
                    expected([resource("file", "CloseHandle", close)], cleanup=[close]), ["file"])


def successful_release_once():
    calls, facts = [], {}
    def body(ledger):
        ledger.obtain("file", "CloseHandle", callback(calls, "file"))
        facts["release_return"] = ledger.release("file")
        ledger.stop_if_cleanup_failed()
        return {"fake_bytes": 3}
    return evidence(run_policy(body), calls,
                    expected([resource("file", "CloseHandle")], value={"fake_bytes": 3}),
                    ["file"], facts, {"release_return": True})


def repeated_release_and_release_all():
    calls, facts = [], {}
    def body(ledger):
        ledger.obtain("file", "CloseHandle", callback(calls, "file"))
        facts["first"] = ledger.release("file")
        facts["second"] = ledger.release("file")
        ledger.release_all()
        ledger.release_all()
        return "repeated"
    return evidence(run_policy(body), calls,
                    expected([resource("file", "CloseHandle")], value="repeated"),
                    ["file"], facts, {"first": True, "second": True})


def both_resources_fail_with_primary():
    calls = []
    primary = record("ReadFile", 5, "read denied")
    local = record("LocalFree", 8, "descriptor free failed")
    close = record("CloseHandle", 6, "invalid close")
    def body(ledger):
        ledger.obtain("file", "CloseHandle", callback(calls, "file", failure(**close_args())))
        ledger.obtain("descriptor", "LocalFree", callback(
            calls, "descriptor", failure("LocalFree", 8, "descriptor free failed")))
        raise failure("ReadFile", 5, "read denied")
    return evidence(run_policy(body), calls, expected([
        resource("file", "CloseHandle", close), resource("descriptor", "LocalFree", local)
    ], primary, [local, close]), ["descriptor", "file"])


def acquisition_failure_no_obtained_resource():
    calls = []
    def body(ledger):
        # Acquisition failed before obtain: no resource is registered or released.
        raise failure("CreateFileW", 5, "acquisition denied")
    return evidence(run_policy(body), calls, expected([], primary=record(
        "CreateFileW", 5, "acquisition denied")), [])


def descriptor_cleanup_stops_next_processing():
    calls, facts = [], {"processing": []}
    local = record("LocalFree", 6, "invalid descriptor free")
    def body(ledger):
        ledger.obtain("file", "CloseHandle", callback(calls, "file"))
        ledger.obtain("descriptor", "LocalFree", callback(
            calls, "descriptor", failure("LocalFree", 6, "invalid descriptor free")))
        facts["processing"].append("descriptor")
        ledger.release("descriptor")
        ledger.stop_if_cleanup_failed()
        facts["processing"].append("next")
        return "unreachable"
    return evidence(run_policy(body), calls, expected([
        resource("file", "CloseHandle"), resource("descriptor", "LocalFree", local)
    ], cleanup=[local]), ["descriptor", "file"], facts, {"processing": ["descriptor"]})


def descriptor_registered_before_processing():
    calls, facts = [], {}
    def body(ledger):
        ledger.obtain("file", "CloseHandle", callback(calls, "file"))
        ledger.obtain("descriptor", "LocalFree", callback(calls, "descriptor"))
        facts["before_processing"] = ledger.resources
        raise failure("DescriptorProcessing", 13, "descriptor malformed")
    pending = [resource("file", "CloseHandle", attempted=False),
               resource("descriptor", "LocalFree", attempted=False)]
    return evidence(run_policy(body), calls, expected([
        resource("file", "CloseHandle"), resource("descriptor", "LocalFree")
    ], primary=record("DescriptorProcessing", 13, "descriptor malformed")),
        ["descriptor", "file"], facts, {"before_processing": pending})


def sentinel_without_cleanup_is_invariant_failure():
    def body(ledger):
        raise CleanupStop()
    return evidence(run_policy(body), [], expected([], primary=record(
        "run_policy", "CLEANUP_SENTINEL_WITHOUT_FAILURE",
        "CleanupStop raised without recorded cleanup failure")), [])


def duplicate_obtain_cannot_replace_callback():
    calls = []
    def body(ledger):
        ledger.obtain("file", "CloseHandle", callback(calls, "first"))
        ledger.obtain("file", "CloseHandle", callback(calls, "replacement"))
    return evidence(run_policy(body), calls, expected([
        resource("file", "CloseHandle")
    ], primary=record("obtain", "RESOURCE_ALREADY_OBTAINED", "Resource already obtained")),
        ["first"])


def repeated_failed_release_never_retries():
    calls, facts = [], {}
    close = record("CloseHandle", 6, "invalid close")
    def body(ledger):
        ledger.obtain("file", "CloseHandle", callback(calls, "file", failure(**close_args())))
        facts["first"] = ledger.release("file")
        facts["second"] = ledger.release("file")
        ledger.release_all()
        ledger.release_all()
        return "discarded"
    return evidence(run_policy(body), calls,
                    expected([resource("file", "CloseHandle", close)], cleanup=[close]),
                    ["file"], facts, {"first": False, "second": False})


def generic_primary_and_bound_cleanup_operation():
    calls = []
    close = record("CloseHandle", "E_CLOSE", "original cleanup text")
    def body(ledger):
        ledger.obtain("file", "CloseHandle", callback(
            calls, "file", failure("wrapper-label", "E_CLOSE", "original cleanup text")))
        raise ValueError("original primary text")
    return evidence(run_policy(body), calls, expected([
        resource("file", "CloseHandle", close)
    ], record(None, None, "original primary text", "ValueError"), [close]), ["file"])


def original_code_type_is_not_coerced():
    def body(ledger):
        raise failure("FakeOperation", False, "boolean code preserved")
    result = run_policy(body)
    facts = {"code_is_bool": type(result["primary_error"]["code"]) is bool}
    return evidence(result, [], expected([], primary=record(
        "FakeOperation", False, "boolean code preserved")), [], facts, {"code_is_bool": True})


def oserror_primary_and_cleanup_preserve_original():
    calls = []
    read_error = OSError(5, "fake ReadFile denied")
    read_error.operation = "ReadFile"
    read_error.winerror = None
    read_error.code = 99  # errno 5 must win over fallback code.
    close_error = OSError(6, "fake CloseHandle failed")
    close_error.operation = "CloseHandle"
    close_error.winerror = None
    close_error.code = 99
    primary = record("ReadFile", 5, str(read_error), type(read_error).__name__)
    cleanup = record("CloseHandle", 6, str(close_error), type(close_error).__name__)
    def body(ledger):
        ledger.obtain("file", "CloseHandle", callback(calls, "file", close_error))
        raise read_error
    return evidence(run_policy(body), calls, expected([
        resource("file", "CloseHandle", cleanup)
    ], primary, [cleanup]), ["file"])


def oserror_subclass_and_winerror_zero_preserved():
    error = PermissionError(13, "original subclass message")
    error.operation = "ReadFile"
    error.winerror = 0
    error.code = 99
    def body(ledger):
        raise error
    result = run_policy(body)
    facts = {"code_is_int_zero": type(result["primary_error"]["code"]) is int
             and result["primary_error"]["code"] == 0}
    return evidence(result, [], expected([], primary=record(
        "ReadFile", 0, str(error), "PermissionError")), [], facts, {"code_is_int_zero": True})


def errno_zero_precedes_fallback_code():
    error = OSError(0, "original errno-zero message")
    error.operation = "FakeOperation"
    error.winerror = None
    error.code = 99
    def body(ledger):
        raise error
    result = run_policy(body)
    return evidence(result, [], expected([], primary=record(
        "FakeOperation", 0, str(error), type(error).__name__)), [])


def reentrant_release_is_already_attempted():
    calls, facts = [], {}
    def body(ledger):
        def release():
            calls.append("file")
            facts["during_callback"] = ledger.resources
            facts["reentrant_return"] = ledger.release("file")
        ledger.obtain("file", "CloseHandle", release)
        ledger.release("file")
        return "reentrant"
    during = resource("file", "CloseHandle")
    during["release_succeeded"] = False
    return evidence(run_policy(body), calls,
                    expected([resource("file", "CloseHandle")], value="reentrant"),
                    ["file"], facts,
                    {"during_callback": [during], "reentrant_return": False})


def unknown_release_records_invariant_without_callback():
    facts = {}
    def body(ledger):
        facts["release_return"] = ledger.release("never-obtained")
    invariant = record("release", "RESOURCE_NOT_OBTAINED", "Resource was not obtained")
    return evidence(run_policy(body), [], expected([], cleanup=[invariant]), [],
                    facts, {"release_return": False})


def no_resources_success():
    return evidence(run_policy(lambda ledger: 7), [], expected([], value=7), [])


CASES = (
    read_primary_and_close_failure,
    success_then_final_close_failure,
    descriptor_primary_and_localfree_failure,
    cleanup_only_sentinel,
    successful_release_once,
    repeated_release_and_release_all,
    both_resources_fail_with_primary,
    acquisition_failure_no_obtained_resource,
    descriptor_cleanup_stops_next_processing,
    descriptor_registered_before_processing,
    sentinel_without_cleanup_is_invariant_failure,
    duplicate_obtain_cannot_replace_callback,
    repeated_failed_release_never_retries,
    generic_primary_and_bound_cleanup_operation,
    original_code_type_is_not_coerced,
    oserror_primary_and_cleanup_preserve_original,
    oserror_subclass_and_winerror_zero_preserved,
    errno_zero_precedes_fallback_code,
    reentrant_release_is_already_attempted,
    unknown_release_records_invariant_without_callback,
    no_resources_success,
)


def main():
    passed = 0
    failed = []
    for case in CASES:
        try:
            case_evidence = case()
            checks = {
                "full_policy_result": case_evidence["result"] == case_evidence["expected_result"],
                "callback_order_and_count": case_evidence["release_callbacks"] == case_evidence["expected_release_callbacks"],
                "case_specific_facts": case_evidence["facts"] == case_evidence["expected_facts"],
            }
            ok = all(checks.values())
            output = {"kind": "case", "case": case.__name__,
                      "test_status": "PASS" if ok else "FAIL", "checks": checks,
                      **case_evidence}
        except Exception as error:
            ok = False
            output = {"kind": "case", "case": case.__name__, "test_status": "FAIL",
                      "result": None, "harness_error": POLICY.error_record(error)}
        print(json.dumps(output, sort_keys=True, ensure_ascii=False, allow_nan=False))
        if ok:
            passed += 1
        else:
            failed.append(case.__name__)
    print(json.dumps({"kind": "summary", "scope": "FAKE_CALLBACK_POLICY_ONLY",
                      "total": len(CASES), "passed": passed, "failed": len(failed),
                      "failed_cases": failed, "status": "PASS" if not failed else "FAIL",
                      "native_candidate_imported": False, "native_calls": "NOT_RUN"},
                     sort_keys=True, allow_nan=False))
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
