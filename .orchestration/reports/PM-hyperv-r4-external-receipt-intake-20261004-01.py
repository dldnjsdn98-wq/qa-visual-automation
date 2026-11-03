"""Bounded DATA-ONLY intake of the exact human external r4 prelaunch receipt.

Use the established bundled metadata Python -I -S -B only. No owner imports,
tests, wrapper evaluation, native reads, messages, grant changes or retries.
Current pins are post-receipt observations, never before/after execution pins.
"""
import hashlib
import json
import os
from pathlib import Path
import stat
import sys

ROOT = Path("C:/Dev/qa-visual-automation")
BASE = ".orchestration/reports/PM-hyperv-r4-pure-verification-20261004-01"
RECEIPT = BASE + "/run-20261004T132442584Z-3f8bd994dc2648208eb059406fd3945c/receipt.json"
CANDIDATE = ".orchestration/reports/PREP-HYPERV-READINESS-001-03-r4-01/candidate.json"
INTEGRITY = ".orchestration/reports/PREP-HYPERV-READINESS-001-03-r4-01/publication-integrity-r4.json"
WRAPPER = BASE + "/verify-r4.ps1"
PINS = {
    CANDIDATE: ("b4dae85f12d6440c0c6c4a2f90e1c3b49395d47114aa5ee5860d6d2f03215720", 19276),
    INTEGRITY: ("ef150ae88ed4c64c24c274321ede7d5943bdc80a19112f3271ac4fd65e10a2b0", 10460),
    WRAPPER: ("4b7503d97869d36fda8f6d66699f42ac07aa05210eb88d56414813d533133e14", 16479),
    ".orchestration/reports/PREP-HYPERV-READINESS-001-03-r4-01.md":
        ("d0d0daa141798ea7897d23a033b365b38686b4036478b56b9f829a18f0471003", 14910),
    ".orchestration/handoffs/PREP-HYPERV-READINESS-001-03-r4-01.md":
        ("a51f232eac8b1f6f6d7e66c2d701679b905bb7a7006a2e9c4d7cf4391106d1e3", 8042),
}
READS = {}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def no_link(path):
    for component in reversed((path,) + tuple(path.parents)):
        info = component.lstat()
        require(not stat.S_ISLNK(info.st_mode) and not
                (getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT),
                "Link/reparse rejected: " + str(component))
        require(stat.S_ISREG(info.st_mode) if component == path else stat.S_ISDIR(info.st_mode),
                "Unexpected file type: " + str(component))
    return info


def read(relative, limit=65536):
    require(isinstance(relative, str) and relative and not any(
        char in relative for char in "\\:\x00\r\n"), "Unsafe relative input")
    require(not relative.startswith("/") and not any(part in ("", ".", "..")
            for part in relative.split("/")), "Unsafe path component")
    if relative in READS:
        return READS[relative]
    path = ROOT / relative
    before = no_link(path)
    require(before.st_size <= limit, "Input byte cap exceeded: " + relative)
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        data = stream.read(limit + 1)
        after = os.fstat(stream.fileno())
    current = no_link(path)
    signature = lambda info: (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns)
    require(signature(before) == signature(opened) == signature(after) == signature(current)
            and len(data) == before.st_size, "Input changed/incomplete: " + relative)
    require(sum(len(value) for value in READS.values()) + len(data) <= 1048576,
            "Aggregate read cap exceeded")
    READS[relative] = data
    return data


def pairs_unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "Duplicate JSON key: " + key)
        result[key] = value
    return result


def decode_json(data):
    return json.loads(data.decode("utf-8-sig", "strict"), object_pairs_hook=pairs_unique)


def check_pin(relative, digest, size):
    require(type(size) is int and 0 <= size <= 1048576, "Invalid pinned size")
    data = read(relative, size)
    require(len(data) == size and hashlib.sha256(data).hexdigest() == digest,
            "Current hash/size mismatch: " + relative)


def main():
    for relative, (digest, size) in PINS.items():
        check_pin(relative, digest, size)
    candidate = decode_json(READS[CANDIDATE])
    require(candidate["candidate_id"] == "PREP-HYPERV-READINESS-001/03/r4-01",
            "Candidate identity mismatch")
    decode_json(READS[INTEGRITY])
    pins = []
    for key in ("authority_pins", "source_test_adapter_pins", "before_snapshot_pins",
                "metadata_note_pins", "historical_preserved_pins"):
        pins.extend(candidate[key])
    pins.append(candidate["historical_diagnostic_pointer"])
    require(len(pins) == len({pin["path"] for pin in pins}) == 47, "Inventory mismatch")
    for pin in pins:
        check_pin(pin["path"], pin["sha256"], pin["bytes"])
    raw = read(RECEIPT)
    receipt = decode_json(raw)
    expected = {
        "schema_version": 1, "candidate_id": candidate["candidate_id"],
        "candidate_sha256": PINS[CANDIDATE][0], "channel": "HUMAN_EXTERNAL_POWERSHELL",
        "cwd": str(ROOT), "status": "FAILED_OR_INCOMPLETE_NO_RETRY_NO_ACCEPTANCE",
        "execution_attempts": 0, "process_started": False, "exit_code": None,
        "start_utc": None, "suite_counts": None, "management_reads": 0,
        "grant": "UNCONSUMED", "finding_closure": "NOT_GRANTED",
        "stdout_complete": False, "stderr_complete": False,
    }
    for key, value in expected.items():
        require(key in receipt and type(receipt[key]) is type(value) and receipt[key] == value,
                "Unexpected receipt field: " + key)
    require(receipt.get("evidence_pins") == [] and
            receipt.get("evidence_bytes_before_receipt") in (0, None), "Unexpected output pins")
    require(not any(key in receipt for key in ("before_pins", "after_pins", "argv",
                "runner_sha256", "before_runtime_pins", "after_runtime_pins")),
            "Unexpected post-admission execution observations")
    directory = ROOT / RECEIPT.rsplit("/", 1)[0]
    for leaf in ("stdout.txt", "stderr.txt", "pytest.xml"):
        require(not os.path.lexists(directory / leaf), "Unexpected runtime artifact: " + leaf)
    error = receipt.get("error")
    require(isinstance(error, str) and "schema_version" in error and "1097" in error,
            "Unexpected parser-failure error")
    wrapper = READS[WRAPPER].decode("utf-8", "strict")
    original_line = "$taskCandidate = Get-Content -LiteralPath $taskCandidateFull -Raw | ConvertFrom-Json"
    require(wrapper.count(original_line) == 1, "Original decoder location differs")
    print(json.dumps({
        "result": "PASS_DATA_INTAKE_OF_FAILED_EXTERNAL_PRELAUNCH_RECEIPT",
        "receipt": RECEIPT, "receipt_sha256": hashlib.sha256(raw).hexdigest(),
        "receipt_bytes": len(raw), "receipt_status": receipt["status"],
        "external_wrapper_invocations_observed": 1, "python_start_attempts": 0,
        "process_started": False, "collected": None, "passed": None, "failed": None,
        "start_utc": None, "receipt_end_utc": receipt["end_utc"],
        "exit_code": None, "owner_tests": "NOT_RUN", "management_reads": 0,
        "grant": "UNCONSUMED", "independent_findings": "OPEN",
        "source_binding": "CURRENT_POST_RECEIPT_HASH_SIZE_ONLY_NOT_EXECUTION_PINS",
        "frozen_candidate_sha256": PINS[CANDIDATE][0], "candidate_inputs_matched": 47,
        "candidate_strict_utf8_json": "VALID_UNCHANGED_KOREAN_VALUES_PRESERVED",
        "candidate_difficulty": candidate["difficulty"],
        "support_difficulties": [support["difficulty"] for support in candidate["supports"]],
        "original_wrapper_sha256": PINS[WRAPPER][0],
        "decoder": "ORIGINAL_CANDIDATE_GET_CONTENT_RAW_WITHOUT_ENCODING",
        "diagnosis": "Receipt garbling and valid frozen UTF8 candidate support default-decoding failure; actual PowerShell version/codepage UNKNOWN",
        "error_text_sha256": hashlib.sha256(error.encode("utf-8")).hexdigest(),
        "unique_files_read": len(READS), "read_bytes": sum(map(len, READS.values())),
        "runner_evaluated": False, "retry_performed": False,
        "limitations": ["Human-generated receipt is evidence, not independent acceptance",
                        "Prelaunch failure supplies no argv/runtime versions or before/after execution pins",
                        "Current hash observations are sequential and occur after the external attempt"],
    }, ensure_ascii=True, indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(json.dumps({"result": "FAIL_DATA_RECEIPT_INTAKE", "error": str(error),
                          "owner_tests": "NOT_RUN", "retry_performed": False}, indent=2),
              file=sys.stderr)
        raise SystemExit(1)
