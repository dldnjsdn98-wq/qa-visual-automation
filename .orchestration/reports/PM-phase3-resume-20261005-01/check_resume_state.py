"""Saved DATA comparison only; this source grants no execution or product approval.

Run later with cwd equal to ROOT. Inputs: sibling before/{PROJECT_STATE.yaml,
TASKS.yaml,ACCEPTANCE.yaml,DECISIONS.md} and resume-record.json. The JSON input
must contain one UTF-8 JSON mapping line (an optional final LF/CRLF is allowed).
Each live YAML must be exactly its snapshot, an LF only if needed, then
``phase3_resume_20261005: <the exact JSON input line>\n``. DECISIONS must retain
its complete snapshot prefix and append an operational entry containing that
same exact line. Optional prose in that Markdown append is saved DATA only.
Only PyYAML from ROOT/.venv/Lib/site-packages is used beyond the stdlib, solely
for safe_load. No host query, subprocess, product code, or evidence execution.
"""

import collections
import importlib
import json
import os
from pathlib import Path
import stat
import sys


ROOT = Path("C:/Dev/qa-visual-automation")
REPORT = ROOT / ".orchestration/reports/PM-phase3-resume-20261005-01"
KEY = "phase3_resume_20261005"
LIMIT = 1024 * 1024
YAMLS = ("PROJECT_STATE.yaml", "TASKS.yaml", "ACCEPTANCE.yaml")


class Invalid(Exception):
    pass


def require(ok, label):
    if not ok:
        raise Invalid(label)


def checked_path(path, directory=False):
    """Bounded lexical ancestry checks, including drive/root, without resolve."""
    path = Path(os.path.abspath(path))
    root = Path(os.path.abspath(ROOT))
    require(path == root or root in path.parents, "outside_project")
    chain = list(reversed(path.parents)) + [path]
    require(len(chain) <= 32, "ancestor_limit")
    for index, part in enumerate(chain):
        info = part.lstat()
        require(not stat.S_ISLNK(info.st_mode), "link_rejected")
        require(not (getattr(info, "st_file_attributes", 0) & 0x400),
                "reparse_point_rejected")
        is_directory = index < len(chain) - 1 or directory
        require(stat.S_ISDIR(info.st_mode) if is_directory
                else stat.S_ISREG(info.st_mode), "non_regular_path")
    return path


def read_data(path):
    path = checked_path(path)
    before = path.lstat()
    require(before.st_size <= LIMIT, "input_size_limit")
    flags = os.O_RDONLY | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(path, flags)
    with os.fdopen(fd, "rb") as stream:
        opened = os.fstat(stream.fileno())
        require(stat.S_ISREG(opened.st_mode), "opened_non_regular")
        require((before.st_dev, before.st_ino) == (opened.st_dev, opened.st_ino),
                "file_changed_before_read")
        data = stream.read(LIMIT + 1)
        finished = os.fstat(stream.fileno())
    checked_path(path)
    after = path.lstat()
    signature = lambda value: (value.st_dev, value.st_ino, value.st_size,
                               value.st_mtime_ns, value.st_ctime_ns)
    require(len(data) <= LIMIT, "input_size_limit")
    require(signature(before) == signature(opened) == signature(finished)
            == signature(after), "file_changed_during_read")
    return data


def json_pairs(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate_json_key")
        result[key] = value
    return result


def bad_constant(value):
    raise Invalid("non_finite_json")


def equal(left, right, budget=None):
    """Type-sensitive whole-structure equality; reject cycles/oversized graphs."""
    if budget is None:
        budget = [200000, set()]
    budget[0] -= 1
    require(budget[0] >= 0, "structure_budget")
    require(type(left) is type(right), "structure_type_changed")
    if isinstance(left, (dict, list, tuple)):
        pair = (id(left), id(right))
        require(pair not in budget[1], "cyclic_structure")
        budget[1].add(pair)
        try:
            require(len(left) == len(right), "structure_length_changed")
            if isinstance(left, dict):
                require(left.keys() == right.keys(), "structure_keys_changed")
                for key in left:
                    equal(left[key], right[key], budget)
            else:
                for a, b in zip(left, right):
                    equal(a, b, budget)
        finally:
            budget[1].remove(pair)
    else:
        require(left == right, "structure_value_changed")


def load_yaml_module():
    site = checked_path(ROOT / ".venv/Lib/site-packages", directory=True)
    checked_path(site / "yaml", directory=True)
    checked_path(site / "yaml/__init__.py")
    require("yaml" not in sys.modules, "yaml_already_imported")
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(site))
    module = importlib.import_module("yaml")
    origin = checked_path(module.__file__)
    require(origin == site / "yaml/__init__.py", "yaml_origin_mismatch")
    return module


def verify():
    require(Path(os.path.abspath(Path.cwd())) == ROOT, "cwd_must_be_project_root")
    checked_path(REPORT, directory=True)
    raw = read_data(REPORT / "resume-record.json")
    line = raw[:-2] if raw.endswith(b"\r\n") else raw[:-1] if raw.endswith(b"\n") else raw
    require(bool(line) and b"\r" not in line and b"\n" not in line,
            "resume_record_must_be_one_json_line")
    record = json.loads(line.decode("utf-8"), object_pairs_hook=json_pairs,
                        parse_constant=bad_constant)
    require(type(record) is dict and bool(record), "resume_record_mapping_required")
    appended_line = KEY.encode("ascii") + b": " + line + b"\n"
    yaml = load_yaml_module()
    before, after = {}, {}
    for name in YAMLS:
        old = read_data(REPORT / "before" / name)
        new = read_data(ROOT / ".orchestration" / name)
        separator = b"" if not old or old.endswith(b"\n") else b"\n"
        require(new == old + separator + appended_line, "yaml_exact_bytes_" + name)
        baseline = yaml.safe_load(old.decode("utf-8-sig"))
        current = yaml.safe_load(new.decode("utf-8-sig"))
        require(type(baseline) is dict and type(current) is dict, "yaml_mapping_required")
        require(KEY not in baseline and KEY in current, "resume_key_not_new")
        equal(current.pop(KEY), record)
        equal(baseline, current)
        before[name], after[name] = baseline, current

    tasks_before = before["TASKS.yaml"]["tasks"]
    tasks_after = after["TASKS.yaml"]["tasks"]
    require(type(tasks_before) is list and type(tasks_after) is list, "tasks_list_required")
    ids_before = [task["id"] for task in tasks_before]
    ids_after = [task["id"] for task in tasks_after]
    require(all(type(value) is str for value in ids_before + ids_after), "task_id_type")
    require(len(ids_before) == len(set(ids_before)) == 66, "baseline_66_unique_tasks")
    require(len(ids_after) == len(set(ids_after)) == 66, "after_66_unique_tasks")
    equal(ids_before, ids_after)
    equal(dict(collections.Counter(task["status"] for task in tasks_before)),
          dict(collections.Counter(task["status"] for task in tasks_after)))
    proof = [task for task in tasks_after if task["id"] == "PROOF-DESKTOP-EXPORT-001"]
    require(len(proof) == 1 and proof[0]["status"] == "BLOCKED", "proof_not_blocked")
    phases = after["ACCEPTANCE.yaml"]["phases"]
    for number, status in ((1, "ACCEPTED"), (2, "ACCEPTED"), (3, "IN_PROGRESS")):
        rows = [row for row in phases if row["phase"] == number]
        require(len(rows) == 1 and rows[0]["status"] == status, "phase_status_changed")
    expected = {"AC-DESKTOP-%02d" % n for n in range(1, 9)} | {
        "AC-P3-%02d" % n for n in range(1, 5)}
    criterion_groups = phases + [after["ACCEPTANCE.yaml"]["desktop_transition"]]
    criteria = [criterion for phase in criterion_groups for criterion in phase.get("criteria", [])
                if criterion.get("id") in expected]
    require(len(criteria) == 12 and {row["id"] for row in criteria} == expected
            and all(row["status"] == "NOT_RUN" for row in criteria), "twelve_ac_not_run")
    for name in ("PROJECT_STATE.yaml", "ACCEPTANCE.yaml"):
        for field, status_field in (("hyperv_native_one_shot_activation_20261005", "grant"),
                                    ("hyperv_user_class_probe_20261005", "execution_admission")):
            equal(before[name][field], after[name][field])
            require(after[name][field][status_field] == "CONSUMED_NO_RESET_NO_RETRY",
                    "consumed_grant_changed")
    for name, field in (("PROJECT_STATE.yaml", "desktop_q0_review_dispatch_20261003"),
                        ("ACCEPTANCE.yaml", "desktop_q0_spec_review_gate_20261003")):
        require(type(before[name][field]) is dict and bool(before[name][field]), "q0_record_required")
        equal(before[name][field], after[name][field])
    old = read_data(REPORT / "before/DECISIONS.md")
    new = read_data(ROOT / ".orchestration/DECISIONS.md")
    require(new.startswith(old), "decisions_prefix_changed")
    suffix = new[len(old):]
    require(bool(suffix) and (not old or old.endswith(b"\n") or suffix.startswith(b"\n")),
            "decisions_append_boundary")
    suffix.decode("utf-8")
    require(suffix.splitlines().count(appended_line[:-1]) == 1,
            "decisions_exact_operational_record_required")
    return {"status": "PASS", "scope": "SAVED_DATA_EQUALITY_ONLY", "unique_task_ids": 66,
            "desktop_p3_ac_not_run": 12, "execution_or_approval_claim": False}


def main():
    try:
        result = verify()
    except Exception as exc:
        # Do not echo input values, paths, or potentially huge parser diagnostics.
        result = {"status": "FAIL", "scope": "SAVED_DATA_EQUALITY_ONLY",
                  "error": str(exc)[:160] if isinstance(exc, Invalid) else type(exc).__name__,
                  "execution_or_approval_claim": False}
    output = json.dumps(result, ensure_ascii=True, separators=(",", ":")) + "\n"
    if len(output.encode("utf-8")) > 4096:
        output = '{"status":"FAIL","error":"output_limit"}\n'
    sys.stdout.write(output)
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
