"""DATA-ONLY successful human external r5 receipt/input/output verification.

Run only with established bundled metadata Python -I -S -B. Never import or
execute owner code, run tests, evaluate wrappers, probe native or mutate grants.
Exactly named evidence and pins; 2MiB aggregate data reads, 1MiB publications.
"""
import collections
import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import xml.etree.ElementTree as ET

ROOT = Path("C:/Dev/qa-visual-automation")
BASE = ".orchestration/reports/PM-hyperv-r5-pure-verification-20261005-01"
RUN = BASE + "/run-20261005T083921787Z-19fdd579510146cfa10ec073d6bbf93c"
CANDIDATE = ".orchestration/reports/PREP-HYPERV-READINESS-001-03-r5-01/candidate.json"
INTEGRITY = ".orchestration/reports/PREP-HYPERV-READINESS-001-03-r5-01/publication-integrity-r5.json"
WRAPPER = BASE + "/verify-r5-utf8.ps1"
CANDIDATE_HASH = "4ceba39e880fd8b6ed0f82af1f91788ad4b35c16110fd0a20c9723e82c82930f"
WRAPPER_HASH = "2f64bd221f98b2c589c479fb77c049e723a40aae7c9e873c044fb71e0aaa14f4"
EXACT = {
    CANDIDATE: (CANDIDATE_HASH, 19345),
    INTEGRITY: ("b39e1ccdcf2a1d8a5fde8cd7e4f4cca8cc61e32424f2174cf5538d5e5df9a2ad", 10439),
    WRAPPER: (WRAPPER_HASH, 17503),
    ".orchestration/reports/PREP-HYPERV-READINESS-001-03-r5-01.md":
        ("cc647830849520e927681b3e8d959a1e3b19c7128667f49e5545f770c40c17c7", 16079),
    ".orchestration/handoffs/PREP-HYPERV-READINESS-001-03-r5-01.md":
        ("0cb5e8bb78824d4de24400318e6039ababe247902cdfdd8ed1c320721c594b6f", 8574),
}
RUNTIME = {
    "pyproject.toml": ("55aff766409ac914d161f7c42ddfda7e8a8f8d80213791af6b23fe595423ce57", 1064),
    ".venv/pyvenv.cfg": ("105b80924da90a9db4628d1ee6a6e7cf3518243aca2c39d2301db9aa6a93d1ca", 319),
    ".venv/Scripts/python.exe": ("0b471133e110cfb53a061cad528ce8e517d7b9ac41a0a396c39ad795a487fc14", 274424),
    ".venv/Lib/site-packages/__editable__.qa_visual_automation-0.1.0.pth":
        ("d106c5f16042a3ec9246a797d1c2e7d635bc0dac0891945636a17394dd84cb56", 111),
    ".venv/Lib/site-packages/__editable___qa_visual_automation_0_1_0_finder.py":
        ("10f054d8d85c7c282fb0afb5323cafa3939037621b16ad74c3439d26498b79b4", 4151),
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
                "Unexpected named file type: " + str(component))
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
    require(sum(map(len, READS.values())) + len(data) <= 2097152, "Aggregate data read cap exceeded")
    READS[relative] = data
    return data


def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "Duplicate JSON key: " + key)
        result[key] = value
    return result


def decode_json(data):
    return json.loads(data.decode("utf-8-sig", "strict"), object_pairs_hook=unique_pairs, parse_constant=lambda value: (_ for _ in ()).throw(ValueError("Invalid JSON constant: " + value)))


def pin(relative, digest, size):
    require(type(size) is int and 0 <= size <= 1048576, "Invalid pin size")
    data = read(relative, size)
    require(len(data) == size and hashlib.sha256(data).hexdigest() == digest,
            "Current hash/size mismatch: " + relative)


def rows_exact(rows, expected, label):
    require(isinstance(rows, list) and len(rows) == len(expected), label + " count differs")
    observed = {}
    for row in rows:
        require(isinstance(row, dict) and row.get("path") not in observed, label + " duplicate row")
        require(row.get("match") is True and type(row.get("bytes")) is int, label + " unmatched row")
        observed[row["path"]] = (row["sha256"], row["bytes"])
    require(observed == expected, label + " pins differ")


def main():
    require(not sys.argv[1:], "No extra arguments")
    require(Path(sys.executable) == Path("C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe"), "Established metadata Python required")
    require(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode, "-I -S -B required")
    for relative, values in EXACT.items():
        pin(relative, *values)
    candidate = decode_json(READS[CANDIDATE])
    decode_json(READS[INTEGRITY])
    source_rows = []
    for key in ("authority_pins", "contract_pins", "source_test_adapter_pins", "before_snapshot_pins",
                "metadata_note_pins", "historical_preserved_pins"):
        source_rows.extend(candidate[key])
    sources = {row["path"]: (row["sha256"], row["bytes"]) for row in source_rows}
    require(len(source_rows) == len(sources) == 45, "Candidate inventory differs")
    for relative, values in sources.items():
        pin(relative, *values)
    for relative, values in RUNTIME.items():
        pin(relative, *values)
    pin(RUN + "/receipt.json", "f1251da01dc39221e8777784fb7fc790af922b4a1126ef185d2e7e4d101af0be", 42399)
    receipt_raw = READS[RUN + "/receipt.json"]
    receipt = decode_json(receipt_raw)
    expected = {
        "schema_version": 1, "candidate_id": candidate["candidate_id"],
        "candidate_sha256": CANDIDATE_HASH, "cwd": str(ROOT),
        "channel": "HUMAN_EXTERNAL_POWERSHELL",
        "status": "EXECUTED_RESULT_PENDING_PM_INTAKE_AND_INDEPENDENT_REVIEW",
        "execution_attempts": 1, "process_started": True, "exit_code": 0,
        "management_reads": 0, "grant": "UNCONSUMED", "finding_closure": "NOT_GRANTED",
        "stdout_complete": True, "stderr_complete": True, "error": None,
        "runner_sha256": WRAPPER_HASH, "owned_process_timeout_seconds": 60,
        "owned_stop_request": "NOT_SENT", "executable": ".venv/Scripts/python.exe",
        "actual_python_version": None, "actual_pytest_version": None,
    }
    for key, value in expected.items():
        require(key in receipt and type(receipt[key]) is type(value) and receipt[key] == value,
                "Unexpected receipt field: " + key)
    require(receipt.get("timeout") in (None, False), "Timeout reported")
    rows_exact(receipt["before_pins"], sources, "before45")
    rows_exact(receipt["after_pins"], sources, "after45")
    rows_exact(receipt["before_runtime_pins"], RUNTIME, "before runtime5")
    rows_exact(receipt["after_runtime_pins"], RUNTIME, "after runtime5")
    require(receipt["launcher_sha256"] == RUNTIME[".venv/Scripts/python.exe"][0] and
            receipt["venv_config_sha256"] == RUNTIME[".venv/pyvenv.cfg"][0], "Launcher/config mismatch")
    target = ".orchestration/reports/PREP-HYPERV-READINESS-001-03/test_readiness_policy.py"
    argv = ["-m", "pytest", target, "-q", "--tb=line", "-p", "no:cacheprovider",
            "--junitxml=" + str(ROOT / RUN / "pytest.xml"),
            "--confcutdir=" + str(ROOT / ".orchestration/reports/PREP-HYPERV-READINESS-001-03"),
            "-c", str(ROOT / "pyproject.toml")]
    require(receipt["argv"] == argv and receipt["actual_argument_string"] == " ".join(argv),
            "Exact approved argv differs")
    require(receipt["frozen_base_command"] == ".venv/Scripts/python.exe -m pytest " + target + " -q",
            "Frozen base command differs")
    require(receipt["child_environment_controls"] ==
            "remove inherited PYTHON*/PYTEST_*;set plugin-autoload-disable/bytecode-disable/user-site-disable/safe-path/UTF8/UTF8-IO;no parent/global changes",
            "Child-only environment controls differ")
    def utc(value):
        require(isinstance(value, str) and value.endswith("Z"), "UTC observation missing")
        return datetime.datetime.fromisoformat(value[:-1] + "+00:00")
    start, end = utc(receipt["start_utc"]), utc(receipt["end_utc"])
    require(0 <= (end - start).total_seconds() <= 60, "Observed lifetime outside bounds")
    caps = {"stdout.txt": 262144, "stderr.txt": 262144, "pytest.xml": 393216}
    output_pins = {}
    for row in receipt["evidence_pins"]:
        name = row.get("name")
        require(name in caps and name not in output_pins, "Unexpected/duplicate output")
        data = read(RUN + "/" + name, caps[name])
        require(type(row["bytes"]) is int and len(data) == row["bytes"] and
                hashlib.sha256(data).hexdigest() == row["sha256"], "Output hash/size differs: " + name)
        output_pins[name] = {"sha256": row["sha256"], "bytes": len(data)}
    require(set(output_pins) == set(caps), "Output inventory incomplete")
    output_bytes = sum(row["bytes"] for row in output_pins.values())
    require(receipt["evidence_bytes_before_receipt"] == output_bytes and
            output_bytes + len(receipt_raw) <= 1048576, "Evidence accounting differs")
    stdout, stderr = READS[RUN + "/stdout.txt"], READS[RUN + "/stderr.txt"]
    require(receipt["stdout_source_bytes"] == len(stdout) and
            receipt["stderr_source_bytes"] == len(stderr) and not stderr, "Raw streams incomplete")
    require(re.search(rb"(?:^|\n)492 passed in 2\.32s\r?\n?$", stdout) is not None,
            "Observed stdout result differs")
    xml_bytes = READS[RUN + "/pytest.xml"]
    xml_text = xml_bytes.decode("utf-8", "strict")
    require("<!doctype" not in xml_text.lower() and "<!entity" not in xml_text.lower(),
            "DTD/entity forbidden")
    tree = ET.fromstring(xml_text)
    suites = list(tree.iter("testsuite"))
    require(len(suites) == 1, "Actual suite inventory differs")
    suite = suites[0]
    suite_fields = {key: suite.attrib.get(key) for key in ("name", "tests", "failures", "errors", "skipped", "time")}
    require(receipt["suite_counts"] == [suite_fields], "JUnit/receipt counters differ")
    require({key: suite_fields[key] for key in ("tests", "failures", "errors", "skipped")} ==
            {"tests": "492", "failures": "0", "errors": "0", "skipped": "0"}, "Nonclean suite")
    cases = list(suite.iter("testcase"))
    require(len(cases) == 492 and all(not any(child.tag in ("failure", "error", "skipped")
            for child in case) for case in cases), "Actual cases differ")
    identities = [(case.attrib.get("classname"), case.attrib.get("name")) for case in cases]
    require(len(set(identities)) == 492 and all(all(isinstance(value, str) and value
            for value in identity) for identity in identities), "Duplicate/empty test identity")
    class_counts = dict(collections.Counter(identity[0] for identity in identities))
    print(json.dumps({
        "result": "PASS_CURRENT_HUMAN_EXTERNAL_R5_EXECUTION_EVIDENCE_INTAKE",
        "channel": receipt["channel"], "receipt": RUN + "/receipt.json",
        "receipt_sha256": hashlib.sha256(receipt_raw).hexdigest(), "receipt_bytes": len(receipt_raw),
        "candidate_id": candidate["candidate_id"], "candidate_sha256": CANDIDATE_HASH,
        "runner": WRAPPER, "runner_sha256": WRAPPER_HASH, "runner_bytes": 17503,
        "execution_attempts": 1, "process_started": True, "exit_code": 0,
        "start_utc": receipt["start_utc"], "end_utc": receipt["end_utc"],
        "observed_process_seconds": (end - start).total_seconds(),
        "argv": argv, "powershell_version": receipt["powershell_version"],
        "actual_python_version": None, "actual_pytest_version": None,
        "executed_testcases": 492, "passed": 492, "failed": 0, "errors": 0, "skipped": 0,
        "collected": None, "collected_basis": "No explicit collection header; actual JUnit testcase total recorded separately",
        "stdout_result": "492 passed in 2.32s", "junit_suite": suite_fields,
        "class_counts": class_counts, "before_after_candidate_pins": 45,
        "before_after_runtime_pins": 5, "current_input_hashes": "MATCH",
        "output_pins": output_pins, "evidence_total_bytes": output_bytes + len(receipt_raw),
        "unique_files_read": len(READS), "data_read_bytes": sum(map(len, READS.values())),
        "independent_findings": "OPEN_PENDING_08", "native_executable_verdict": "NOT_GRANTED",
        "management_reads": 0, "grant": "UNCONSUMED",
        "agent_owner_test_execution": "NOT_RUN_HUMAN_EXTERNAL_EVIDENCE_ONLY",
        "limitations": ["Name/source mapping and adequate assertions require separate review",
                        "Receipt describes the recorded external attempt; no global hard resource attestation",
                        "Before/after and current hash observations are sequential, not continuous race proof",
                        "Observed pure tests do not execute native PowerShell/JS transport/provider commands"],
    }, ensure_ascii=True, indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(json.dumps({"result": "FAIL_CURRENT_HUMAN_EXTERNAL_R5_EVIDENCE_INTAKE",
                          "error": str(error), "owner_tests": "NOT_RUN",
                          "activation_performed": False, "retry_performed": False}, indent=2), file=sys.stderr)
        raise SystemExit(1)
