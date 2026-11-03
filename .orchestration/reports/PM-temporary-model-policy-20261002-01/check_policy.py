"""Read-only PM checkpoint validation; never import or execute owner code.

Run once with the established bundled Python, -I -S -B. The only added
import path is the project's PyYAML data parser. No discovery, retries,
subprocesses, writes, task activation, notifications, or runtime probes.
Historical author evidence (including old 02 intake) is not a current-policy
execution attestation. Delivery/execution/turn fields may change concurrently.
Default mode preserves the original policy checkpoint. --review-r2 validates
the later review-entry checkpoint without reviewing or hashing 04 artifacts.
"""

import ast
import hashlib
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path, PurePosixPath


ROOT = Path("C:/Dev/qa-visual-automation")
PYTHON = Path("C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe")
HERE = ".orchestration/reports/PM-temporary-model-policy-20261002-01"
HANDOFF = ".orchestration/handoffs/PM-temporary-model-policy-20261002-01.md"
SNAPSHOT = HERE + "/AGENTS-before.md"
OLD_HASH = "8bfd85f93dccae1efb8a8aac5ff4ef810ab1045df179d5426133057be6ce761e"
LIVE_HASH = "dcc6fd7f63c2d1532454abbba7dd6350e6a29937fccb3d1f13fa22de1a08e55d"
CUTOFF = datetime(2026, 10, 2, 16, 50, tzinfo=timezone.utc)
PRIOR = {"highest": "xhigh", "high": "high", "medium": "medium", "low": "low"}
CAPABILITY = "PREP-DESKTOP-ISOLATION-CAPABILITY-001"
FRONTEND = "PREP-DESKTOP-ISOLATION-MANIFEST-001"
REVIEW = "REVIEW-DESKTOP-ISOLATION-PREPARATION-001"
PROOF = "PROOF-DESKTOP-EXPORT-001"
R2 = ".orchestration/reports/" + CAPABILITY + "-03-r2"
OLD = ".orchestration/reports/" + CAPABILITY + "-03"
PINNED = {
    "report": (R2 + ".md", "48448eb750004aa58f964db891e4d4510fcd9097f478d563f36c52a6f5086f11"),
    "handoff": (".orchestration/handoffs/" + CAPABILITY + "-03-r2.md", "7773f33daf36bf6e91f51e558b310874465768ac03dbfc5d8519df1965594a45"),
    "manifest": (R2 + "/output-manifest.json", "c2e7b0a95b27949276f1c9a1e1678a35209f12e3a29e1bedd07b4eb70e40d416"),
}
OUTPUT_PATHS = {
    R2 + "/" + name for name in (
        "readonly_handle_probe.py", "cleanup_policy.py", "test_cleanup_policy.py",
        "cleanup-policy-notes.md", "descriptor-api-claims.md", "case-matrix.json",
        "static_validate.py", "publication_validate.py", "input-pins.json",
        "static-result.json", "cleanup-result.json", "raw-static-output.txt",
        "raw-cleanup-output.txt",
    )
} | {PINNED["report"][0], PINNED["handoff"][0]}
OLD_PATHS = {OLD + "/" + name for name in (
    "readonly_handle_probe.py", "case-matrix.json", "static_validate.py",
    "static-result.json", "official-source-record.json", "windows-api-notes.md",
    "child-confinement-notes.md",
)} | {OLD + ".md", ".orchestration/handoffs/" + CAPABILITY + "-03.md"}
INPUT_PATHS = OLD_PATHS | {
    OLD + "/output-manifest.json", ".orchestration/reports/" + REVIEW + "-08.md",
    ".orchestration/handoffs/" + REVIEW + "-08.md",
    ".orchestration/handoffs/" + REVIEW + "-rework-r2-01.md",
    "AGENTS.md", "docs/prompts/03_backend.md",
    ".pytest_cache/agent-clean-win/Scripts/python.exe",
}
READS = {}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(relative):
    """Read an explicit file once; reject traversal and resolved path aliases."""
    path = PurePosixPath(relative)
    require(not path.is_absolute() and ".." not in path.parts and "\\" not in relative
            and ":" not in relative and str(path) == relative, "unsafe path: " + relative)
    if relative not in READS:
        target = ROOT.joinpath(*path.parts)
        require(target.resolve(strict=True) == target, "resolved path differs: " + relative)
        READS[relative] = target.read_bytes()
    return READS[relative]


def pinned(relative, digest, size=None):
    data = read(relative)
    require(hashlib.sha256(data).hexdigest() == digest, "SHA256 mismatch: " + relative)
    if size is not None:
        require(type(size) is int and len(data) == size, "size mismatch: " + relative)
    return data


def unique_json(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON key: " + key)
        result[key] = value
    return result


def json_data(relative):
    return json.loads(read(relative).decode("utf-8-sig"), object_pairs_hook=unique_json)


def select_request(call_time, difficulty, *, confirmation_effective):
    """Pure selection at new/resumed call time, never running-task activation.

    No start timestamp is invented: callers must explicitly establish that the
    user's confirmation is effective. Expiry is exclusive, even in another zone.
    """
    require(call_time.utcoffset() is not None, "timezone-aware call time required")
    require(difficulty in PRIOR, "unknown difficulty")
    require(type(confirmation_effective) is bool, "explicit confirmation state required")
    if confirmation_effective and call_time < CUTOFF:
        return "gpt-6-astra", "high"
    return "gpt-6.1-sol", PRIOR[difficulty]


def check_boundaries():
    kst = timezone(timedelta(hours=9), "Asia/Seoul")
    require(datetime(2026, 10, 3, 1, 50, tzinfo=kst) == CUTOFF, "UTC/KST mismatch")
    cases = 0
    for difficulty, effort in PRIOR.items():
        for zone in (timezone.utc, kst):
            for offset in (-1, 0, 1):
                instant = (CUTOFF + timedelta(microseconds=offset)).astimezone(zone)
                expected = ("gpt-6-astra", "high") if offset < 0 else ("gpt-6.1-sol", effort)
                require(select_request(instant, difficulty, confirmation_effective=True) == expected,
                        "boundary selection failed")
                cases += 1
        require(select_request(CUTOFF - timedelta(seconds=1), difficulty,
                               confirmation_effective=False) == ("gpt-6.1-sol", effort),
                "temporary policy applied before confirmation")
        cases += 1
    return cases


def load_yaml_files():
    sys.path.insert(0, str(ROOT / ".venv/Lib/site-packages"))
    import yaml  # Data parser only; no owner modules or virtualenv executable.

    require(Path(yaml.__file__).resolve().is_relative_to((ROOT / ".venv/Lib/site-packages/yaml").resolve()),
            "unexpected PyYAML source")

    class UniqueLoader(yaml.SafeLoader):
        def construct_mapping(self, node, deep=False):
            self.flatten_mapping(node)
            result = {}
            for key_node, value_node in node.value:
                key = self.construct_object(key_node, deep=deep)
                require(key not in result, "duplicate YAML key at " + str(key_node.start_mark))
                result[key] = self.construct_object(value_node, deep=deep)
            return result

    return tuple(yaml.load(read(".orchestration/" + name + ".yaml").decode("utf-8-sig"),
                           Loader=UniqueLoader) for name in ("TASKS", "PROJECT_STATE", "ACCEPTANCE"))


def verify_entries(entries, expected_paths, *, historical=False):
    paths = [entry["path"] for entry in entries]
    require(len(paths) == len(set(paths)) and set(paths) == expected_paths, "manifest path set mismatch")
    substituted = 0
    for entry in entries:
        relative = entry["path"]
        require(type(entry["bytes"]) is int and entry["bytes"] >= 0, "invalid original size")
        if historical and relative == "AGENTS.md":
            require(entry["sha256"] == OLD_HASH and entry["bytes"] == 4986,
                    "historical AGENTS original pin changed")
            relative = SNAPSHOT
            substituted += 1
        pinned(relative, entry["sha256"], entry["bytes"])
    require(substituted == (1 if historical else 0), "unexpected provenance substitution count")


def check_review_r2(tasks, state, acceptance):
    """Validate PM review entry only; expiry bounds the request, not its run."""
    reviewer = tasks[REVIEW]
    gate = reviewer["r2_review_gate"]
    require(reviewer["status"] in {"READY", "IN_PROGRESS"}
            and gate["status"] == reviewer["status"], "review r2 statuses must match READY or IN_PROGRESS")
    require((gate["requested_model"], gate["requested_reasoning_effort"], gate["actual_model"])
            == ("gpt-6-astra", "high", "unverified"), "review r2 request/actual attribution differs")
    require(gate["request_policy_expires_at"] == "2026-10-02T16:50:00Z", "review r2 request expiry differs")
    activation = ".orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-r2-01.md"
    require(gate["activation_handoff"] == activation, "review r2 activation handoff differs")
    pinned(activation, gate["activation_handoff_sha256"])
    require(reviewer["review_result"] == "CHANGES_REQUESTED"
            and reviewer["final_submission_20261001"]["result"] == "CHANGES_REQUESTED"
            and acceptance["desktop_preparation_required_corrections_20261001"]["verdict"] == "CHANGES_REQUESTED",
            "initial CHANGES_REQUESTED must remain historical and unclosed")

    def roles(key):
        values = state[key]
        require(isinstance(values, list), "role state must be a list: " + key)
        normalized = [str(value).zfill(2) for value in values]
        require(len(normalized) == len(set(normalized)), "duplicate role: " + key)
        return set(normalized)

    active, waiting, conditional = (roles(key) for key in ("active_roles", "waiting_roles", "conditional_roles"))
    require(active == {"01", "08"} and {"03", "04"} <= waiting
            and not active.intersection(waiting) and not conditional, "review r2 role eligibility differs")


def check_checkpoint(tasks_doc, state, acceptance, *, review_r2=False):
    task_rows = tasks_doc["tasks"]
    tasks = {task["id"]: task for task in task_rows}
    require(len(task_rows) == len(tasks) == 55, "expected 55 unique task IDs")
    for difficulty, effort in PRIOR.items():
        require(tasks_doc["model_assignment_policy_20260930"][difficulty] ==
                {"model": "gpt-6.1-sol", "reasoning_effort": effort}, "prior model map changed")
    statuses = ((CAPABILITY, "READY_FOR_REVIEW"), (FRONTEND, "IN_PROGRESS"),
                (REVIEW, "BLOCKED"), (PROOF, "BLOCKED"))
    if review_r2:
        statuses = ((CAPABILITY, "READY_FOR_REVIEW"), (FRONTEND, "READY_FOR_REVIEW"), (PROOF, "BLOCKED"))
    for task_id, status in statuses:
        require(tasks[task_id]["status"] == status, "checkpoint status differs: " + task_id)
    if review_r2:
        check_review_r2(tasks, state, acceptance)
    else:
        require(tasks[REVIEW]["r2_review_gate"]["status"] == "BLOCKED", "r2 review activated")
    # Deliberately narrow: historical PHASE N ACCEPTED predicates are not task IDs.
    dependencies = {
        CAPABILITY: ["ARCH-DESKTOP-PROOF-ISOLATION-001", "REVIEW-DESKTOP-PROOF-ISOLATION-001"],
        FRONTEND: ["ARCH-DESKTOP-PROOF-ISOLATION-001", "REVIEW-DESKTOP-PROOF-ISOLATION-001", "PLAN-DESKTOP-DEPENDENCY-COPY-001"],
        REVIEW: [CAPABILITY, FRONTEND],
        PROOF: ["ARCH-DESKTOP-CONTRACT-001", "REVIEW-DESKTOP-CONTRACT-001", "FEAS-DESKTOP-SHELL-001", REVIEW],
    }
    for task_id, expected in dependencies.items():
        require(tasks[task_id]["depends_on"] == expected and all(dep in tasks for dep in expected),
                "scoped concrete dependency changed: " + task_id)
    phases = {phase["phase"]: phase for phase in acceptance["phases"]}
    require(len(phases) == len(acceptance["phases"]), "duplicate phase IDs")
    for phase, status in ((1, "ACCEPTED"), (2, "ACCEPTED"), (3, "IN_PROGRESS")):
        require(phases[phase]["status"] == status, "phase status changed")
    require(state["current_phase"] == 3, "current phase changed")
    criteria = phases[3]["criteria"] + acceptance["desktop_transition"]["criteria"]
    expected_ac = {"AC-P3-%02d" % n for n in range(1, 5)} | {"AC-DESKTOP-%02d" % n for n in range(1, 9)}
    require(len(criteria) == 12 and {c["id"] for c in criteria} == expected_ac
            and all(c["status"] == "NOT_RUN" for c in criteria), "12 AC NOT_RUN changed")
    findings = tasks[REVIEW]["required_findings"]
    expected_findings = {"R08-ISOLATION-PREP-%03d" % n for n in range(1, 4)}
    require(len(findings) == 3 and {f["id"] for f in findings} == expected_findings
            and all(f["status"] == "OPEN" for f in findings), "three OPEN findings changed")
    for document, key in ((state, "desktop_preparation_rework_disposition_20261001"),
                          (acceptance, "desktop_preparation_required_corrections_20261001")):
        require(document[key]["findings_open"] == sorted(expected_findings), "cross-document findings changed")
    require("UNADOPTED" in acceptance["desktop_isolation_alternative_gate_20261001"]["status"],
            "junction delta adopted")
    require("current no-link" in acceptance["desktop_isolation_alternative_gate_20261001"]["condition_delta"],
            "no-link condition changed")
    for task_id, effort in ((CAPABILITY, "high"), (FRONTEND, "medium")):
        historical = tasks[task_id]["rework_r2_20261001"]
        require((historical["requested_model"], historical["requested_reasoning_effort"], historical["actual_model"])
                == ("gpt-6.1-sol", effort, "unverified"), "historical r2 model changed")
    resumed = tasks[FRONTEND]["temporary_resume_20261002"]
    require((resumed["requested_model"], resumed["requested_reasoning_effort"], resumed["actual_model"])
            == ("gpt-6-astra", "high", "unverified"), "temporary resume attribution differs")
    require(resumed["request_policy_expires_at"] == "2026-10-02T16:50:00Z", "resume expiry changed")
    return tasks


def main():
    require(sys.argv[1:] in ([], ["--review-r2"]), "usage: check_policy.py [--review-r2]")
    review_r2 = sys.argv[1:] == ["--review-r2"]
    require(Path(sys.executable).resolve() == PYTHON.resolve(), "only established bundled PM Python is allowed")
    require(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode, "use -I -S -B")
    ast.parse(read(HERE + "/check_policy.py"), filename="check_policy.py")
    boundary_cases = check_boundaries()
    tasks_doc, state, acceptance = load_yaml_files()
    tasks = check_checkpoint(tasks_doc, state, acceptance, review_r2=review_r2)
    policy = state["temporary_model_policy_20261002"]
    require(policy["effective_until_exclusive_utc"] == "2026-10-02T16:50:00Z"
            and policy["effective_until_exclusive_kst"] == "2026-10-03T01:50:00+09:00", "explicit expiry changed")
    require(datetime.fromisoformat(policy["effective_until_exclusive_kst"]) == CUTOFF, "policy timezone mismatch")
    checkpoint = acceptance["temporary_model_policy_checkpoint_20261002"]
    require(checkpoint["expiry_kst"] == policy["effective_until_exclusive_kst"]
            and checkpoint["authority"] == HANDOFF, "acceptance policy checkpoint differs")
    require("gpt-6-astra/high" in checkpoint["request_before_expiry"]
            and "gpt-6.1-sol" in checkpoint["request_from_expiry"]
            and "not findingclosure-phaseacceptance-or taskactivation" in checkpoint["effect"], "policy activates work")
    require(policy["agents_before_snapshot"] == SNAPSHOT and policy["agents_before_sha256"] == OLD_HASH
            and policy["agents_current_sha256"] == LIVE_HASH and OLD_HASH != LIVE_HASH, "policy provenance pins differ")
    old_agents = pinned(SNAPSHOT, OLD_HASH, 4986)
    live_agents = pinned("AGENTS.md", LIVE_HASH)
    require(live_agents.startswith(old_agents), "old policy text not preserved in live instructions")
    for text in (live_agents.decode("utf-8-sig"), read(HANDOFF).decode("utf-8-sig")):
        require(all(token in text for token in ("2026-10-03 01:50:00 Asia/Seoul", "2026-10-02T16:50:00Z",
                                                "gpt-6-astra", "high", "unverified", "미만")), "policy authority missing explicit rule")
    require(policy["evidence"] == HANDOFF, "wrong policy handoff")
    pinned(HANDOFF, policy["evidence_sha256"])
    submission = tasks[CAPABILITY]["r2_submission_20261002"]
    for key, (relative, digest) in PINNED.items():
        require(submission[key] == relative and submission[key + "_sha256"] == digest, "TASKS full pin differs: " + key)
        pinned(relative, digest)
    manifest = json_data(PINNED["manifest"][0])
    verify_entries(manifest["files"], OUTPUT_PATHS)
    inputs = json_data(R2 + "/input-pins.json")
    require(inputs["old_package_preserved"] is True
            and {e["path"] for e in inputs["old_package_files"]} == OLD_PATHS, "old package scope changed")
    entries = inputs["old_package_files"] + inputs["authority_and_instruction_files"] + [inputs["runtime"]]
    verify_entries(entries, INPUT_PATHS, historical=True)
    require((manifest["requested_model"], manifest["requested_reasoning"], manifest["actual_model"])
            == ("gpt-6.1-sol", "high", "unverified"), "published owner attribution changed")
    require(manifest["candidate_import"] == manifest["native_execution"] == "NOT_RUN", "owner runtime status changed")
    result = {
        "result": "PASS_PM_METADATA_AND_INPUT_PROVENANCE_ONLY",
        "source_syntax": "PASS", "unique_yaml_documents": 3, "unique_task_ids": 55,
        "timezone_boundary_cases": boundary_cases, "cutoff_utc_exclusive": CUTOFF.isoformat(),
        "outputs_verified": len(OUTPUT_PATHS), "inputs_verified": len(INPUT_PATHS),
        "historical_input_resolution": {"AGENTS.md": {"resolved_to": SNAPSHOT, "sha256": OLD_HASH, "bytes": 4986}},
        "live_agents": {"sha256": LIVE_HASH, "original_live_unchanged": False},
        "phase_statuses": ["ACCEPTED", "ACCEPTED", "IN_PROGRESS"], "ac_not_run": 12, "findings_open": 3,
        "checkpoint": "03 READY_FOR_REVIEW;04 IN_PROGRESS;08 r2 BLOCKED;PROOF BLOCKED",
        "historical_models": "03 r2 sol/high;04 r2 sol/medium;old02 intake remains historical",
        "frontend_temporary_request": "gpt-6-astra/high;actual unverified",
        "not_asserted": ["concurrent delivery/execution fields", "exact turn IDs", "actual model attestation"],
        "not_run": ["owner scripts/imports/tests", "native/fixture/copy/build", "standalone backend03 checker"],
        "limitations": "Checkpoint only;no owner-code review,independent closure,task activation or general dependency audit",
    }
    if review_r2:
        result.update({
            "mode": "review-r2",
            "checkpoint": "03/04 READY_FOR_REVIEW;08/r2_gate " + tasks[REVIEW]["status"] + ";PROOF BLOCKED",
            "review_r2_request": "gpt-6-astra/high;actual unverified;exclusive request expiry 2026-10-02T16:50:00Z",
            "review_r2_activation": {
                "path": tasks[REVIEW]["r2_review_gate"]["activation_handoff"],
                "sha256": tasks[REVIEW]["r2_review_gate"]["activation_handoff_sha256"],
            },
            "role_eligibility": "active 01/08;03/04 waiting;no conditional roles",
            "initial_review": "CHANGES_REQUESTED preserved;three findings OPEN",
            "frontend_artifact_validation": "NOT_RUN_BY_THIS_CHECKER;parent-owned intake",
        })
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(json.dumps({"result": "FAIL_PM_METADATA_CHECK", "error_type": type(error).__name__,
                          "raw_error": str(error), "retry": "NOT_ATTEMPTED"}, indent=2), file=sys.stderr)
        raise SystemExit(1)
