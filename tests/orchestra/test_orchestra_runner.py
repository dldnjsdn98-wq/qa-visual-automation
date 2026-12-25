from __future__ import annotations

import importlib.util
import json
import subprocess
from pathlib import Path

WORKSPACE_ROOT = Path(__file__).resolve().parents[2]
ORCHESTRA_DIR = WORKSPACE_ROOT / ".agents" / "orchestra"
RUNNER_PATH = ORCHESTRA_DIR / "runner.py"
WORK_SETTINGS_PATH = WORKSPACE_ROOT / ".agents" / "mcp" / "claude-delegate" / "work-settings.json"
HOOK_PATH = WORKSPACE_ROOT / ".agents" / "mcp" / "claude-delegate" / "block-delete-hook.mjs"


def _load_runner():
    spec = importlib.util.spec_from_file_location("orchestra_runner", RUNNER_PATH)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_config_defaults_use_opus_5_6_high_and_fable_5_2_reviewer():
    runner = _load_runner()
    cfg = runner.load_config(ORCHESTRA_DIR / "config.json")

    assert cfg["mode"] == "hybrid"
    assert cfg["defaults"]["implementation_model"] == "claude-opus-5-6"
    assert cfg["defaults"]["implementation_effort"] == "high"
    assert cfg["defaults"]["reviewer_model"] == "claude-fable-5-2"
    assert cfg["defaults"]["reviewer_effort"] == "high"

    for role in ("backend", "frontend", "qa", "fullstack"):
        rcfg = cfg["roles"][role]
        assert rcfg["model"] == "claude-opus-5-6"
        assert rcfg["effort"] == "high"
        assert (WORKSPACE_ROOT / rcfg["prompt_file"]).is_file()

    reviewer = cfg["roles"]["reviewer"]
    assert reviewer["model"] == "claude-fable-5-2"
    assert reviewer["effort"] == "high"
    assert (WORKSPACE_ROOT / reviewer["prompt_file"]).is_file()
    assert reviewer["read_only"] is True
    assert reviewer["permission_mode"] == "plan"


def test_work_settings_blocks_orchestration_and_git_push():
    settings = json.loads(WORK_SETTINGS_PATH.read_text(encoding="utf-8"))
    deny = set(settings["permissions"]["deny"])
    assert "Edit(.orchestration/**)" in deny
    assert "Write(.orchestration/**)" in deny
    assert "Bash(git push *)" in deny
    assert "PowerShell(git push *)" in deny


def test_ownership_enforcement_and_dirty_file_hash_diff():
    runner = _load_runner()
    cfg = runner.load_config(ORCHESTRA_DIR / "config.json")
    guardrails = cfg["guardrails"]

    before = {
        "backend/app/main.py": "hash_v1",
        "frontend/components/workspace.tsx": "hash_fe_v1",
        ".orchestration/EXECUTION_BOARD.json": "hash_orch_v1",
    }
    after = {
        "backend/app/main.py": "hash_v2",
        "frontend/components/workspace.tsx": "hash_fe_v1",
        ".orchestration/EXECUTION_BOARD.json": "hash_orch_v2",
    }
    changed = runner.diff_snapshots(before, after)
    assert changed == [".orchestration/EXECUTION_BOARD.json", "backend/app/main.py"]

    report = runner.check_ownership(changed, cfg["roles"]["backend"], guardrails)
    assert report["ok"] is False
    reasons = {v["file"]: v["reason"] for v in report["violations"]}
    assert reasons[".orchestration/EXECUTION_BOARD.json"] == "protected_path"

    bad_reviewer = runner.check_ownership(
        ["backend/app/main.py"],
        cfg["roles"]["reviewer"],
        guardrails,
    )
    assert bad_reviewer["ok"] is False
    assert bad_reviewer["violations"][0]["reason"] == "read_only_role_modified_file"


def test_build_claude_command_passes_model_effort_disallowed_and_tools():
    runner = _load_runner()
    cmd, stdin_text = runner.build_claude_command(
        claude_bin="claude.exe",
        prompt="line1\nline2",
        permission_mode="plan",
        model="claude-opus-5-5",
        effort="high",
        allowed_tools=["Read", "Grep", "Glob"],
        disallowed_tools=runner.READ_ONLY_DISALLOWED_TOOLS,
        builtin_tools=["Read", "Grep", "Glob"],
        settings_path=WORK_SETTINGS_PATH,
        append_system_prompt=runner.NO_DELETE_SYSTEM_POLICY,
        resume_session_id="sess-123",
        max_turns=8,
    )
    assert cmd[0] == "claude.exe"
    assert "--model" in cmd and cmd[cmd.index("--model") + 1] == "claude-opus-5-5"
    assert "--effort" in cmd and cmd[cmd.index("--effort") + 1] == "high"
    assert "--permission-mode" in cmd and cmd[cmd.index("--permission-mode") + 1] == "plan"
    assert "--tools" in cmd and cmd[cmd.index("--tools") + 1] == "Read,Grep,Glob"
    assert "--disallowedTools" in cmd and "Bash" in cmd[cmd.index("--disallowedTools") + 1]
    assert "--settings" in cmd
    assert "--append-system-prompt" in cmd
    assert "--resume" in cmd and cmd[cmd.index("--resume") + 1] == "sess-123"
    assert "--max-turns" in cmd and cmd[cmd.index("--max-turns") + 1] == "8"
    assert stdin_text == "line1\nline2"


def test_strip_anthropic_api_key(monkeypatch):
    runner = _load_runner()
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-should-be-stripped")
    monkeypatch.delenv("CLAUDE_DELEGATE_ALLOW_API_KEY", raising=False)
    env = runner.build_child_env(strip_api_key=True)
    assert "ANTHROPIC_API_KEY" not in env


def test_parse_stream_json_and_extract_verdict():
    runner = _load_runner()
    sample_lines = [
        json.dumps({"type": "system", "subtype": "init", "session_id": "s-1", "model": "claude-opus-5-5"}),
        json.dumps({
            "type": "assistant",
            "message": {
                "model": "claude-opus-5-5",
                "content": [
                    {"type": "tool_use", "name": "Read", "input": {"file_path": "backend/app/main.py"}},
                    {"type": "text", "text": "Checked file."},
                ],
            },
        }),
        json.dumps({
            "type": "result",
            "session_id": "s-1",
            "duration_ms": 1234,
            "num_turns": 2,
            "is_error": False,
            "result": 'Review complete.\n```json\n{"verdict": "PASS", "summary": "OK", "must_fix": [], "ownership_ok": true, "verification_honest": true}\n```',
        }),
    ]
    parsed = runner.parse_stream_json_lines(sample_lines)
    assert parsed["session_id"] == "s-1"
    assert parsed["actual_model"] == "claude-opus-5-5"
    assert parsed["num_turns"] == 2
    assert len(parsed["tool_trace"]) == 1

    verdict = runner.extract_review_verdict(parsed["result_text"])
    assert verdict["parsed"] is True
    assert verdict["verdict"] == "PASS"

    bad = runner.extract_review_verdict("Looks good without JSON")
    assert bad["parsed"] is False
    assert bad["verdict"] == "PARSE_ERROR"


def _run_hook(payload_str: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["node", str(HOOK_PATH)],
        input=payload_str,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=10,
    )


def test_block_delete_hook_blocks_evasion_and_fails_closed():
    blocked_commands = [
        "[IO.File]::Delete('x.txt')",
        "node -e \"require('fs').rm('foo', {recursive: true}, () => {})\"",
        "python -c \"from pathlib import Path; p = Path('a'); p.unlink()\"",
        "npx rimraf dist",
        "robocopy a b /MIR",
        "git push origin main",
        "echo hi > .orchestration/EXECUTION_BOARD.json",
    ]
    for cmd in blocked_commands:
        res = _run_hook(json.dumps({"tool_name": "Bash", "tool_input": {"command": cmd}}))
        assert res.returncode == 2, f"Expected exit 2 for: {cmd}, got {res.returncode}"

    # Malformed JSON must fail closed (exit 2)
    malformed = _run_hook("{not valid json")
    assert malformed.returncode == 2

    # Safe command must pass (exit 0)
    safe = _run_hook(json.dumps({"tool_name": "Bash", "tool_input": {"command": "git status --short"}}))
    assert safe.returncode == 0


def test_cycle_gate_blocks_protected_path_and_ownership_violations():
    runner = _load_runner()

    ok, status = runner.evaluate_cycle_gate(
        impl_ok=True,
        ownership_check={"ok": True, "violations": []},
        verify_required=True,
        verify_ok=True,
        review_verdict="PASS",
    )
    assert ok is True and status == "PASS"

    # Protected path must immediately block even if reviewer says PASS
    ok_prot, status_prot = runner.evaluate_cycle_gate(
        impl_ok=True,
        ownership_check={
            "ok": False,
            "violations": [{"file": ".orchestration/TASKS.yaml", "reason": "protected_path"}],
        },
        verify_required=False,
        verify_ok=False,
        review_verdict="PASS",
    )
    assert ok_prot is False and status_prot == "BLOCKED_PROTECTED_PATH"

    # Outside ownership must prevent PASS
    ok_own, status_own = runner.evaluate_cycle_gate(
        impl_ok=True,
        ownership_check={
            "ok": False,
            "violations": [{"file": "frontend/app/page.tsx", "reason": "outside_role_ownership"}],
        },
        verify_required=False,
        verify_ok=False,
        review_verdict="PASS",
    )
    assert ok_own is False and status_own == "OWNERSHIP_VIOLATION"


def test_runner_internal_paths_excluded_from_ownership_tracking():
    runner = _load_runner()
    assert runner.matches_any_glob(".agents/orchestra/board.json", runner.RUNNER_INTERNAL_PATHS)
    assert runner.matches_any_glob(".agents/orchestra/board.lock", runner.RUNNER_INTERNAL_PATHS)
    assert runner.matches_any_glob(".agents/orchestra/runs/foo.json", runner.RUNNER_INTERNAL_PATHS)
    assert not runner.matches_any_glob("backend/app/main.py", runner.RUNNER_INTERNAL_PATHS)

