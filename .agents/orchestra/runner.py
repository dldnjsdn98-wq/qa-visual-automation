#!/usr/bin/env python3
"""
Hybrid Development Agent Orchestra Runner for qa-visual-automation.

Supports:
  - 5-role ownership & guardrail enforcement (.agents/orchestra/config.json)
  - Claude Opus 5.6 High for implementation workers + Fable 5.2 High for independent reviewer
  - Direct mode (fast single-role cycles with post-run ownership audit)
  - Git worktree mode (isolated parallel branches with zero file collisions)
  - Full feature cycle: Implement -> Verify -> Independent Review -> Fix loop (max 2 cycles)
  - Single-writer board management (.agents/orchestra/board.json)

Zero external dependencies (Python 3.10+ stdlib only).
"""

from __future__ import annotations

import argparse
import datetime as dt
import fnmatch
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
import uuid
from pathlib import Path
from typing import Any

ORCHESTRA_DIR = Path(__file__).resolve().parent
WORKSPACE_ROOT = ORCHESTRA_DIR.parent.parent
CONFIG_PATH = ORCHESTRA_DIR / "config.json"

DEFAULT_WORK_TOOLS = [
    "Read",
    "Grep",
    "Glob",
    "Edit",
    "Write",
    "Bash",
    "PowerShell",
    "WebFetch",
    "WebSearch",
    "NotebookEdit",
    "Agent",
    "Task",
    "Skill",
]

READ_ONLY_TOOLS = ["Read", "Grep", "Glob"]
READ_ONLY_DISALLOWED_TOOLS = [
    "Edit",
    "Write",
    "NotebookEdit",
    "Bash",
    "PowerShell",
    "Agent",
    "Task",
    "Skill",
]

NO_DELETE_SYSTEM_POLICY = (
    "Policy: File and directory deletion is strictly prohibited (never run rm, rmdir, rd, "
    "del, erase, Remove-Item, ri, unlink, shred, git rm, git clean, or script-based deletion). "
    "Never run git push, deployment commands, or DB resets. Never modify files under .orchestration/."
)

SHORT_PROMPT_LIMIT = 3500
VALID_EFFORTS = {"low", "medium", "high", "xhigh", "max"}
VALID_VERDICTS = {"PASS", "CHANGES_REQUESTED", "BLOCKED"}


def now_iso() -> str:
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")


def run_id_stamp(prefix: str) -> str:
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    short = uuid.uuid4().hex[:6]
    return f"{stamp}-{prefix}-{short}"


def normalize_rel_path(path_str: str) -> str:
    cleaned = path_str.strip().replace("\\", "/")
    while cleaned.startswith("./"):
        cleaned = cleaned[2:]
    return cleaned


def load_config(config_path: Path = CONFIG_PATH) -> dict[str, Any]:
    with config_path.open("r", encoding="utf-8") as f:
        return json.load(f)


def resolve_workspace_root(cfg: dict[str, Any]) -> Path:
    configured = cfg.get("workspace_root")
    if configured:
        p = Path(configured)
        if p.exists():
            return p.resolve()
    return WORKSPACE_ROOT.resolve()


def resolve_claude_binary() -> tuple[bool, str | None, list[str]]:
    checked: list[str] = []
    env_bin = os.environ.get("CLAUDE_CLI_PATH", "").strip()
    if env_bin:
        checked.append(env_bin)
        if Path(env_bin).is_file():
            return True, env_bin, checked

    home = Path.home()
    candidates: list[Path] = []
    if os.name == "nt":
        app_data = Path(os.environ.get("APPDATA", str(home / "AppData" / "Roaming")))
        local_app_data = Path(
            os.environ.get("LOCALAPPDATA", str(home / "AppData" / "Local"))
        )
        candidates.extend(
            [
                app_data / "npm" / "node_modules" / "@anthropic-ai" / "claude-code" / "bin" / "claude.exe",
                home / ".local" / "bin" / "claude.exe",
                home / ".claude" / "local" / "claude.exe",
                local_app_data / "AnthropicClaude" / "claude.exe",
                app_data / "npm" / "claude.exe",
                app_data / "npm" / "claude.cmd",
            ]
        )
    else:
        candidates.extend(
            [
                home / ".local" / "bin" / "claude",
                home / ".claude" / "local" / "claude",
                Path("/usr/local/bin/claude"),
                Path("/opt/homebrew/bin/claude"),
            ]
        )

    for candidate in candidates:
        s = str(candidate)
        checked.append(s)
        if candidate.is_file():
            return True, s, checked

    which_bin = shutil.which("claude")
    if which_bin:
        checked.append(which_bin)
        return True, which_bin, checked

    return False, None, checked


def build_child_env(strip_api_key: bool = True) -> dict[str, str]:
    env = dict(os.environ)
    if strip_api_key and env.get("CLAUDE_DELEGATE_ALLOW_API_KEY") != "1":
        env.pop("ANTHROPIC_API_KEY", None)
    return env


def matches_any_glob(rel_path: str, patterns: list[str]) -> bool:
    norm = normalize_rel_path(rel_path)
    for raw_pattern in patterns:
        pat = normalize_rel_path(raw_pattern)
        if pat.endswith("/**"):
            prefix = pat[:-3].rstrip("/")
            if norm == prefix or norm.startswith(prefix + "/"):
                return True
        elif fnmatch.fnmatch(norm, pat):
            return True
    return False


def check_ownership(
    changed_files: list[str],
    role_cfg: dict[str, Any],
    guardrails: dict[str, Any],
) -> dict[str, Any]:
    owned = list(role_cfg.get("owned_paths", []))
    protected = list(guardrails.get("protected_paths", []))
    read_only = bool(role_cfg.get("read_only", False))

    violations: list[dict[str, str]] = []
    for raw in changed_files:
        rel = normalize_rel_path(raw)
        if not rel:
            continue
        if matches_any_glob(rel, protected):
            violations.append({"file": rel, "reason": "protected_path"})
        elif read_only:
            violations.append({"file": rel, "reason": "read_only_role_modified_file"})
        elif owned and not matches_any_glob(rel, owned):
            violations.append({"file": rel, "reason": "outside_role_ownership"})

    return {
        "ok": len(violations) == 0,
        "changed_count": len(changed_files),
        "violations": violations,
    }


def _hash_file_or_sentinel(path: Path) -> str:
    try:
        if not path.exists():
            return "<MISSING>"
        if path.is_dir():
            return "<DIR>"
        h = hashlib.sha256()
        with path.open("rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                h.update(chunk)
        return h.hexdigest()
    except OSError as exc:
        return f"<ERR:{type(exc).__name__}>"


RUNNER_INTERNAL_PATHS = [
    ".agents/orchestra/board.json",
    ".agents/orchestra/board.lock",
    ".agents/orchestra/board.json.*",
    ".agents/orchestra/logs/**",
    ".agents/orchestra/runs/**",
    ".agents/orchestra/worktrees/**",
]

WRITE_OR_EXEC_TOOLS = {
    "Edit",
    "Write",
    "NotebookEdit",
    "Bash",
    "PowerShell",
    "Agent",
    "Task",
}


def snapshot_working_tree(cwd: Path) -> tuple[bool, dict[str, str], str | None]:
    """Capture git status paths + content SHA-256 hashes (fail-closed on git error),
    excluding orchestra runner's own bookkeeping files."""
    try:
        proc = subprocess.run(
            ["git", "status", "--porcelain", "-uall"],
            cwd=str(cwd),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=25,
        )
    except Exception as exc:
        return False, {}, f"git status exception: {exc}"

    if proc.returncode != 0:
        return False, {}, (proc.stderr or proc.stdout).strip() or f"git status exit {proc.returncode}"

    snap: dict[str, str] = {}
    for line in proc.stdout.splitlines():
        if len(line) < 4:
            continue
        entry = line[3:].strip()
        if " -> " in entry:
            entry = entry.split(" -> ", 1)[1].strip()
        entry = entry.strip('"')
        if entry:
            rel = normalize_rel_path(entry)
            if matches_any_glob(rel, RUNNER_INTERNAL_PATHS):
                continue
            snap[rel] = _hash_file_or_sentinel(cwd / rel)
    return True, snap, None


def diff_snapshots(before: dict[str, str], after: dict[str, str]) -> list[str]:
    """Return every file path added, removed, or content-modified between snapshots."""
    changed: list[str] = []
    for path in sorted(set(before.keys()) | set(after.keys())):
        if before.get(path) != after.get(path):
            changed.append(path)
    return changed


def git_status_files(cwd: Path) -> set[str]:
    ok, snap, _ = snapshot_working_tree(cwd)
    return set(snap.keys()) if ok else set()


def git_diff_stat(cwd: Path, ref: str = "HEAD") -> str:
    cmd = ["git", "diff", "--stat"]
    if ref == "staged":
        cmd.append("--cached")
    elif ref and ref != "working":
        cmd.append(ref)
    proc = subprocess.run(
        cmd,
        cwd=str(cwd),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=20,
    )
    return proc.stdout.strip() if proc.returncode == 0 else proc.stderr.strip()


def load_role_prompt(workspace_root: Path, role_cfg: dict[str, Any]) -> str:
    prompt_rel = role_cfg.get("prompt_file")
    if not prompt_rel:
        return ""
    p = workspace_root / prompt_rel
    if not p.is_file():
        return ""
    return p.read_text(encoding="utf-8").strip()


def compose_worker_prompt(
    role_name: str,
    role_cfg: dict[str, Any],
    role_prompt: str,
    task: str,
    read_only_override: bool = False,
) -> str:
    owned = role_cfg.get("owned_paths", [])
    owned_text = ", ".join(owned) if owned else "(없음 — 읽기 전용)"
    mode_notice = (
        "READ-ONLY DRY-RUN / PLAN MODE: Do not create, edit, or delete any files and do not run state-mutating commands."
        if (role_cfg.get("read_only") or read_only_override)
        else f"OWNED PATHS ONLY: Only modify files matching [{owned_text}]. Do not modify files outside ownership or under .orchestration/."
    )
    return (
        f"[ORCHESTRA ROLE: {role_name} | {role_cfg.get('label', role_name)}]\n"
        f"{mode_notice}\n\n"
        f"--- ROLE INSTRUCTIONS ---\n{role_prompt}\n\n"
        f"--- ASSIGNED TASK ---\n{task.strip()}\n"
    )


def build_claude_command(
    *,
    claude_bin: str,
    prompt: str,
    permission_mode: str,
    model: str,
    effort: str,
    allowed_tools: list[str],
    disallowed_tools: list[str] | None = None,
    builtin_tools: list[str] | None = None,
    settings_path: Path | None,
    append_system_prompt: str | None,
    resume_session_id: str | None = None,
    max_turns: int | None = None,
) -> tuple[list[str], str]:
    args: list[str] = [claude_bin, "-p"]
    stdin_text = ""

    is_win_cmd = os.name == "nt" and claude_bin.lower().endswith((".cmd", ".bat"))
    if is_win_cmd or len(prompt) > SHORT_PROMPT_LIMIT or "\n" in prompt:
        args.append("Follow the complete task instructions provided on stdin.")
        stdin_text = prompt
    else:
        args.append(prompt)

    args.extend(["--output-format", "stream-json", "--verbose"])
    args.extend(["--permission-mode", permission_mode])
    args.extend(["--permission-prompts", "none"])

    if settings_path and settings_path.is_file():
        args.extend(["--settings", str(settings_path)])
    if append_system_prompt:
        args.extend(["--append-system-prompt", append_system_prompt])
    if builtin_tools is not None:
        args.extend(["--tools", ",".join(builtin_tools)])
    if allowed_tools:
        args.extend(["--allowedTools", ",".join(allowed_tools)])
    if disallowed_tools:
        args.extend(["--disallowedTools", ",".join(disallowed_tools)])
    if model:
        args.extend(["--model", model])
    if effort and effort in VALID_EFFORTS:
        args.extend(["--effort", effort])
    if resume_session_id:
        args.extend(["--resume", resume_session_id])
    if max_turns and max_turns > 0:
        args.extend(["--max-turns", str(int(max_turns))])

    return args, stdin_text


def parse_stream_json_lines(lines: list[str]) -> dict[str, Any]:
    session_id: str | None = None
    actual_model: str | None = None
    final_result_event: dict[str, Any] | None = None
    fallback_chunks: list[str] = []
    tool_trace: list[dict[str, str]] = []

    for raw in lines:
        line = raw.strip()
        if not line or not line.startswith("{"):
            continue
        try:
            evt = json.loads(line)
        except json.JSONDecodeError:
            continue

        if isinstance(evt.get("session_id"), str) and not session_id:
            session_id = evt["session_id"]

        evt_type = evt.get("type")
        if evt_type == "system" and isinstance(evt.get("model"), str):
            actual_model = evt["model"]
        elif evt_type == "assistant":
            msg = evt.get("message") or {}
            if isinstance(msg.get("model"), str):
                actual_model = msg["model"]
            content = msg.get("content")
            if isinstance(content, list):
                for block in content:
                    if not isinstance(block, dict):
                        continue
                    btype = block.get("type")
                    if btype == "text" and isinstance(block.get("text"), str):
                        fallback_chunks.append(block["text"])
                    elif btype == "tool_use":
                        tool_trace.append(
                            {
                                "tool": str(block.get("name", "unknown")),
                                "input": str(block.get("input", ""))[:160],
                            }
                        )
        elif evt_type == "result":
            final_result_event = evt
            model_usage = evt.get("modelUsage")
            if isinstance(model_usage, dict) and model_usage and not actual_model:
                actual_model = next(iter(model_usage.keys()))

    result_text = ""
    num_turns = None
    duration_ms = None
    is_error = False
    if final_result_event:
        result_text = str(final_result_event.get("result") or "")
        num_turns = final_result_event.get("num_turns")
        duration_ms = final_result_event.get("duration_ms")
        is_error = bool(final_result_event.get("is_error"))
        if isinstance(final_result_event.get("session_id"), str):
            session_id = final_result_event["session_id"]
    if not result_text and fallback_chunks:
        result_text = "\n".join(fallback_chunks)

    return {
        "session_id": session_id,
        "actual_model": actual_model or "unverified",
        "result_text": result_text,
        "num_turns": num_turns,
        "duration_ms": duration_ms,
        "is_error": is_error,
        "tool_trace": tool_trace[:60],
    }


def extract_review_verdict(text: str) -> dict[str, Any]:
    """Extract structured JSON verdict from reviewer output."""
    if not text:
        return {"parsed": False, "verdict": "PARSE_ERROR", "error": "Empty reviewer output"}

    fenced = re.findall(r"```json\s*(\{.*?\})\s*```", text, flags=re.DOTALL | re.IGNORECASE)
    candidates = list(reversed(fenced))

    if not candidates:
        brace_match = re.search(r"(\{[\s\S]*\"verdict\"[\s\S]*\})", text)
        if brace_match:
            candidates.append(brace_match.group(1))

    for raw in candidates:
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            continue
        verdict = str(data.get("verdict", "")).upper().strip()
        if verdict in VALID_VERDICTS:
            data["verdict"] = verdict
            data["parsed"] = True
            return data

    return {
        "parsed": False,
        "verdict": "PARSE_ERROR",
        "error": "No valid JSON block with verdict in {PASS, CHANGES_REQUESTED, BLOCKED}",
    }


def create_isolated_worktree(
    workspace_root: Path, worktrees_dir: Path, role: str, run_id: str, branch: str | None = None
) -> dict[str, str]:
    worktrees_dir.mkdir(parents=True, exist_ok=True)
    wt_name = f"{run_id}-{role}"
    wt_path = (worktrees_dir / wt_name).resolve()
    branch_name = branch or f"orchestra/{role}/{run_id}"

    proc = subprocess.run(
        ["git", "worktree", "add", "-b", branch_name, str(wt_path), "HEAD"],
        cwd=str(workspace_root),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=60,
    )
    if proc.returncode != 0:
        raise RuntimeError(
            f"Failed to create git worktree at {wt_path}: {proc.stderr.strip() or proc.stdout.strip()}"
        )
    return {
        "name": wt_name,
        "path": str(wt_path),
        "branch": branch_name,
        "created_at": now_iso(),
    }


def _atomic_write_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_name(f"{path.name}.{os.getpid()}.{uuid.uuid4().hex[:6]}.tmp")
    tmp_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp_path, path)


RATE_LIMIT_PATTERNS = (
    "5-hour limit",
    "rate limit",
    "usage limit",
    "quota reached",
    "overloaded_error",
)


def detect_rate_limit(result_text: str | None, stderr_text: str | None) -> bool:
    haystack = f"{result_text or ''}\n{stderr_text or ''}".lower()
    return any(pat in haystack for pat in RATE_LIMIT_PATTERNS)


def check_quota_cooldown(cfg: dict[str, Any], workspace_root: Path) -> dict[str, Any] | None:
    """Return waiting info if the most recent run hit a rate limit within cooldown window."""
    cooldown = int(cfg.get("defaults", {}).get("quota_cooldown_seconds", 300))
    if cooldown <= 0:
        return None
    board_path = workspace_root / cfg.get("board_path", ".agents/orchestra/board.json")
    if not board_path.is_file():
        return None
    try:
        board = json.loads(board_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return None
    recent = board.get("recent_runs") or []
    if not recent:
        return None
    latest = recent[0]
    if latest.get("status") != "rate_limited":
        return None
    ts_str = latest.get("timestamp")
    if not isinstance(ts_str, str):
        return None
    try:
        last_ts = dt.datetime.fromisoformat(ts_str)
    except ValueError:
        return None
    elapsed = (dt.datetime.now().astimezone() - last_ts).total_seconds()
    if 0 <= elapsed < cooldown:
        return {
            "last_run_id": latest.get("run_id"),
            "last_timestamp": ts_str,
            "retry_after_seconds": int(cooldown - elapsed),
        }
    return None


def _try_timeout_checkpoint_commit(worktree_cwd: Path, run_id: str) -> str | None:
    """Commit dirty changes inside an isolated worktree on timeout so work is never lost."""
    try:
        st = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=str(worktree_cwd),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=15,
        )
        if st.returncode != 0 or not st.stdout.strip():
            return None
        subprocess.run(
            ["git", "add", "-A"],
            cwd=str(worktree_cwd),
            capture_output=True,
            text=True,
            timeout=30,
        )
        cm = subprocess.run(
            ["git", "commit", "-m", f"chore(checkpoint): timeout checkpoint for {run_id}"],
            cwd=str(worktree_cwd),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=30,
        )
        if cm.returncode != 0:
            return None
        sha = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=str(worktree_cwd),
            capture_output=True,
            text=True,
            timeout=10,
        )
        return sha.stdout.strip() if sha.returncode == 0 else "committed"
    except (OSError, subprocess.SubprocessError):
        return None


def update_board_with_run(
    cfg: dict[str, Any], workspace_root: Path, receipt: dict[str, Any]
) -> None:
    board_path = workspace_root / cfg.get("board_path", ".agents/orchestra/board.json")
    lock_path = board_path.with_suffix(".lock")
    board_path.parent.mkdir(parents=True, exist_ok=True)

    lock_fd: int | None = None
    deadline = time.monotonic() + 5.0
    while time.monotonic() < deadline:
        try:
            lock_fd = os.open(str(lock_path), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            break
        except FileExistsError:
            time.sleep(0.05)

    try:
        if board_path.is_file():
            try:
                board = json.loads(board_path.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                board = {}
        else:
            board = {}

        if not board:
            board = {
                "schema_version": 1,
                "writer": "conductor",
                "mode": cfg.get("mode", "hybrid"),
                "tasks": [],
                "active_worktrees": [],
                "recent_runs": [],
            }

        board["updated_at"] = now_iso()
        recent = list(board.get("recent_runs", []))
        recent.insert(
            0,
            {
                "run_id": receipt["run_id"],
                "role": receipt["role"],
                "mode": receipt["mode"],
                "requested_model": receipt["requested_model"],
                "requested_effort": receipt["requested_effort"],
                "actual_model": receipt.get("actual_model", "unverified"),
                "actual_effort": receipt.get("actual_effort", "unverified"),
                "ok": receipt["ok"],
                "status": receipt.get("status", "ok" if receipt["ok"] else "error"),
                "verdict": receipt.get("verdict", {}).get("verdict") if isinstance(receipt.get("verdict"), dict) else None,
                "receipt_path": receipt.get("receipt_path"),
                "timestamp": receipt["finished_at"],
            },
        )
        board["recent_runs"] = recent[:30]

        existing_wts = [
            w for w in board.get("active_worktrees", [])
            if isinstance(w, dict) and w.get("path") and Path(w["path"]).exists()
        ]
        wt = receipt.get("worktree")
        if wt and isinstance(wt, dict) and Path(wt.get("path", "")).exists():
            existing_wts = [w for w in existing_wts if w.get("name") != wt.get("name")]
            existing_wts.insert(0, wt)
        board["active_worktrees"] = existing_wts[:20]

        _atomic_write_json(board_path, board)
    finally:
        if lock_fd is not None:
            try:
                os.close(lock_fd)
            except OSError:
                pass
            try:
                os.unlink(lock_path)
            except OSError:
                pass


def execute_role(
    *,
    cfg: dict[str, Any],
    role_name: str,
    task: str,
    mode: str = "direct",
    branch: str | None = None,
    cwd_override: Path | None = None,
    model_override: str | None = None,
    effort_override: str | None = None,
    read_only_override: bool = False,
    resume_session_id: str | None = None,
    max_turns: int | None = None,
    timeout_seconds: int | None = None,
    record_board: bool = True,
) -> dict[str, Any]:
    roles = cfg.get("roles", {})
    if role_name not in roles:
        raise ValueError(f"Unknown role '{role_name}'. Valid roles: {', '.join(roles.keys())}")
    role_cfg = roles[role_name]
    if role_cfg.get("provider") != "claude":
        raise ValueError(
            f"Role '{role_name}' uses provider '{role_cfg.get('provider')}'; "
            "dispatch targets worker/reviewer roles backed by Claude Opus 5.6 High / Fable 5.2 High."
        )

    found, claude_bin, checked = resolve_claude_binary()
    if not found or not claude_bin:
        return {
            "ok": False,
            "error": "Claude Code CLI (`claude`) not found.",
            "checked_paths": checked,
        }

    workspace_root = resolve_workspace_root(cfg)
    defaults = cfg.get("defaults", {})
    guardrails = cfg.get("guardrails", {})

    waiting = check_quota_cooldown(cfg, workspace_root)
    if waiting is not None:
        return {
            "ok": False,
            "status": "waiting_quota",
            "rate_limited": True,
            "error": (
                f"Recent run {waiting['last_run_id']} hit a rate limit at {waiting['last_timestamp']}. "
                f"Wait ~{waiting['retry_after_seconds']}s before retrying."
            ),
            "quota_wait": waiting,
        }

    effective_read_only = bool(role_cfg.get("read_only", False)) or read_only_override
    effective_mode = "direct" if effective_read_only else mode
    model = model_override or role_cfg.get("model") or defaults.get("implementation_model", "claude-opus-5-6")
    effort = effort_override or role_cfg.get("effort") or defaults.get("implementation_effort", "high")
    timeout_sec = int(timeout_seconds or defaults.get("timeout_seconds", 900))
    turns = max_turns if max_turns is not None else int(defaults.get("max_turns", 80))

    run_id = run_id_stamp(role_name)
    runs_dir = workspace_root / cfg.get("runs_dir", ".agents/orchestra/runs")
    logs_dir = workspace_root / cfg.get("logs_dir", ".agents/orchestra/logs")
    runs_dir.mkdir(parents=True, exist_ok=True)
    logs_dir.mkdir(parents=True, exist_ok=True)
    log_path = logs_dir / f"{run_id}.log"

    worktree_info: dict[str, str] | None = None
    exec_cwd = cwd_override.resolve() if cwd_override is not None else workspace_root
    if effective_mode == "worktree" and cwd_override is None:
        wt_dir = workspace_root / cfg.get("worktrees_dir", ".agents/orchestra/worktrees")
        worktree_info = create_isolated_worktree(workspace_root, wt_dir, role_name, run_id, branch)
        exec_cwd = Path(worktree_info["path"])

    role_prompt = load_role_prompt(workspace_root, role_cfg)
    composed_prompt = compose_worker_prompt(
        role_name, role_cfg, role_prompt, task, read_only_override=effective_read_only
    )

    permission_mode = "plan" if effective_read_only else str(role_cfg.get("permission_mode", "acceptEdits"))
    allowed_tools = READ_ONLY_TOOLS if effective_read_only else list(role_cfg.get("allowed_tools", DEFAULT_WORK_TOOLS))
    disallowed_tools = READ_ONLY_DISALLOWED_TOOLS if effective_read_only else None
    builtin_tools = READ_ONLY_TOOLS if effective_read_only else None
    settings_path = workspace_root / cfg.get(
        "work_settings_path", ".agents/mcp/claude-delegate/work-settings.json"
    )

    cmd, stdin_text = build_claude_command(
        claude_bin=claude_bin,
        prompt=composed_prompt,
        permission_mode=permission_mode,
        model=model,
        effort=effort,
        allowed_tools=allowed_tools,
        disallowed_tools=disallowed_tools,
        builtin_tools=builtin_tools,
        settings_path=settings_path,
        append_system_prompt=NO_DELETE_SYSTEM_POLICY,
        resume_session_id=resume_session_id,
        max_turns=turns,
    )

    before_ok, before_snap, before_err = snapshot_working_tree(exec_cwd)
    started_at = now_iso()
    t0 = time.monotonic()

    env = build_child_env(strip_api_key=bool(defaults.get("strip_anthropic_api_key", True)))
    stdout_lines: list[str] = []
    stderr_text = ""
    timed_out = False
    exit_code = -1

    with log_path.open("w", encoding="utf-8") as lf:
        lf.write(f"[{started_at}] START {run_id} role={role_name} mode={effective_mode} model={model} effort={effort} read_only={effective_read_only}\n")
        lf.write(f"[{started_at}] CWD={exec_cwd}\n")
        lf.flush()
        try:
            proc = subprocess.run(
                cmd,
                input=stdin_text,
                cwd=str(exec_cwd),
                env=env,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout_sec,
            )
            exit_code = proc.returncode
            stdout_lines = proc.stdout.splitlines()
            stderr_text = proc.stderr.strip()
            for line in stdout_lines:
                lf.write(line + "\n")
            if stderr_text:
                lf.write(f"STDERR:\n{stderr_text}\n")
        except subprocess.TimeoutExpired as exc:
            timed_out = True
            stdout_raw = exc.stdout.decode("utf-8", errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
            stderr_raw = exc.stderr.decode("utf-8", errors="replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
            stdout_lines = stdout_raw.splitlines()
            stderr_text = stderr_raw.strip()
            lf.write(f"TIMEOUT after {timeout_sec}s\n")
            if stderr_text:
                lf.write(f"STDERR:\n{stderr_text}\n")

    elapsed_ms = int((time.monotonic() - t0) * 1000)
    finished_at = now_iso()

    parsed = parse_stream_json_lines(stdout_lines)
    after_ok, after_snap, after_err = snapshot_working_tree(exec_cwd)
    concurrent_external_changes: list[str] = []
    if not before_ok or not after_ok:
        newly_changed = []
        ownership_report = {
            "ok": False,
            "changed_count": 0,
            "violations": [
                {
                    "file": "<git_status>",
                    "reason": f"git_snapshot_failed: {before_err or after_err}",
                }
            ],
        }
    else:
        raw_changed = diff_snapshots(before_snap, after_snap)
        used_write_tool = any(t.get("tool") in WRITE_OR_EXEC_TOOLS for t in parsed["tool_trace"])
        if effective_read_only and not used_write_tool and raw_changed:
            # Worker was hermetically restricted to Read/Grep/Glob and invoked zero write tools;
            # workspace deltas came from concurrent external processes.
            concurrent_external_changes = raw_changed
            newly_changed = []
        else:
            newly_changed = raw_changed
        ownership_report = check_ownership(
            newly_changed,
            {**role_cfg, "read_only": effective_read_only},
            guardrails,
        )
        if concurrent_external_changes:
            ownership_report["concurrent_external_changes"] = concurrent_external_changes

    checkpoint_commit: str | None = None
    if timed_out and worktree_info is not None and not effective_read_only:
        checkpoint_commit = _try_timeout_checkpoint_commit(exec_cwd, run_id)

    rate_limited = (exit_code != 0 or parsed["is_error"]) and detect_rate_limit(parsed["result_text"], stderr_text)
    ok = (not timed_out) and (exit_code == 0) and (not parsed["is_error"]) and (not rate_limited)
    if ok:
        run_status = "ok"
    elif rate_limited:
        run_status = "rate_limited"
    elif timed_out:
        run_status = "timeout"
    else:
        run_status = "error"

    receipt: dict[str, Any] = {
        "run_id": run_id,
        "role": role_name,
        "mode": effective_mode,
        "read_only": effective_read_only,
        "cwd": str(exec_cwd),
        "worktree": worktree_info,
        "requested_provider": "claude",
        "requested_model": model,
        "requested_effort": effort,
        "actual_model": parsed["actual_model"],
        "actual_effort": "unverified",
        "permission_mode": permission_mode,
        "started_at": started_at,
        "finished_at": finished_at,
        "duration_ms": parsed["duration_ms"] or elapsed_ms,
        "exit_code": exit_code,
        "timed_out": timed_out,
        "rate_limited": rate_limited,
        "status": run_status,
        "checkpoint_commit": checkpoint_commit,
        "ok": ok,
        "session_id": parsed["session_id"],
        "num_turns": parsed["num_turns"],
        "newly_changed_files": newly_changed,
        "ownership_check": ownership_report,
        "tool_trace": parsed["tool_trace"],
        "result": parsed["result_text"],
        "stderr": stderr_text[:2000] if stderr_text else None,
        "log_path": str(log_path),
    }

    if role_name == "reviewer":
        receipt["verdict"] = extract_review_verdict(parsed["result_text"])

    receipt_path = runs_dir / f"{run_id}.json"
    receipt["receipt_path"] = str(receipt_path)
    receipt_path.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    if record_board:
        update_board_with_run(cfg, workspace_root, receipt)

    return receipt


def run_verify_command(cmd_str: str, cwd: Path, timeout_sec: int = 180) -> dict[str, Any]:
    """Execute conductor-specified verification command with stripped API key env."""
    started_at = now_iso()
    t0 = time.monotonic()
    env = build_child_env(strip_api_key=True)
    try:
        proc = subprocess.run(
            cmd_str,
            shell=True,
            cwd=str(cwd),
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout_sec,
        )
        return {
            "command": cmd_str,
            "executed": True,
            "exit_code": proc.returncode,
            "ok": proc.returncode == 0,
            "duration_ms": int((time.monotonic() - t0) * 1000),
            "started_at": started_at,
            "stdout_tail": proc.stdout[-3000:],
            "stderr_tail": proc.stderr[-2000:],
        }
    except subprocess.TimeoutExpired:
        return {
            "command": cmd_str,
            "executed": True,
            "exit_code": -1,
            "ok": False,
            "timed_out": True,
            "duration_ms": int((time.monotonic() - t0) * 1000),
            "started_at": started_at,
            "stdout_tail": "",
            "stderr_tail": f"Verification command timed out after {timeout_sec}s",
        }


def cmd_health(args: argparse.Namespace) -> int:
    cfg = load_config()
    root = resolve_workspace_root(cfg)
    found, claude_bin, checked = resolve_claude_binary()

    version_str = None
    auth_info: Any = None
    logged_in = False
    if found and claude_bin:
        env = build_child_env(strip_api_key=True)
        ver = subprocess.run(
            [claude_bin, "--version"],
            cwd=str(root),
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=15,
        )
        version_str = (ver.stdout or ver.stderr).strip()
        auth = subprocess.run(
            [claude_bin, "auth", "status"],
            cwd=str(root),
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=15,
        )
        try:
            auth_info = json.loads(auth.stdout)
            logged_in = bool(auth_info.get("loggedIn"))
        except json.JSONDecodeError:
            auth_info = (auth.stdout or auth.stderr).strip()

    defaults = cfg.get("defaults", {})
    expected_impl_model = defaults.get("implementation_model", "claude-opus-5-6")
    expected_impl_effort = defaults.get("implementation_effort", "high")
    expected_rev_model = defaults.get("reviewer_model", "claude-fable-5-2")
    expected_rev_effort = defaults.get("reviewer_effort", "high")

    role_files = {}
    models_aligned = True
    for name, rcfg in cfg.get("roles", {}).items():
        p = root / rcfg.get("prompt_file", "")
        model_ok = True
        if rcfg.get("provider") == "claude":
            exp_m = expected_rev_model if name == "reviewer" else expected_impl_model
            exp_e = expected_rev_effort if name == "reviewer" else expected_impl_effort
            model_ok = (rcfg.get("model") == exp_m) and (rcfg.get("effort") == exp_e)
            if not model_ok:
                models_aligned = False
        role_files[name] = {
            "exists": p.is_file(),
            "model": rcfg.get("model"),
            "effort": rcfg.get("effort"),
            "model_policy_ok": model_ok,
            "read_only": bool(rcfg.get("read_only", False)),
        }

    settings_file = root / cfg.get("work_settings_path", "")
    payload = {
        "ok": found
        and logged_in
        and settings_file.is_file()
        and models_aligned
        and all(v["exists"] for v in role_files.values()),
        "workspace_root": str(root),
        "claude_found": found,
        "claude_binary": claude_bin,
        "claude_version": version_str,
        "claude_logged_in": logged_in,
        "subscription_type": auth_info.get("subscriptionType") if isinstance(auth_info, dict) else None,
        "work_settings_exists": settings_file.is_file(),
        "models_aligned": models_aligned,
        "defaults": defaults,
        "roles": role_files,
        "checked_paths": checked if not found else [],
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0 if payload["ok"] else 1


def cmd_dispatch(args: argparse.Namespace) -> int:
    cfg = load_config()
    receipt = execute_role(
        cfg=cfg,
        role_name=args.role,
        task=args.task,
        mode=args.mode,
        branch=args.branch,
        model_override=args.model,
        effort_override=args.effort,
        read_only_override=args.read_only,
        resume_session_id=args.resume,
        max_turns=args.max_turns,
        timeout_seconds=args.timeout,
        record_board=not args.no_board,
    )
    print(json.dumps(receipt, ensure_ascii=False, indent=2))
    return 0 if receipt.get("ok") else 1


def cmd_review(args: argparse.Namespace) -> int:
    cfg = load_config()
    root = resolve_workspace_root(cfg)
    diff_summary = git_diff_stat(root, args.diff_ref)
    target_files = ", ".join(args.files) if args.files else "(git diff 및 관련 파일 직접 점검)"
    review_prompt = (
        f"독립 코드 리뷰 요청 (Claude Fable 5.2 High, 읽기 전용):\n"
        f"- 대상 역할: {args.target_role or 'unspecified'}\n"
        f"- 점검 대상 파일/영역: {target_files}\n"
        f"- 추가 맥락: {args.context or '(없음)'}\n"
        f"- git diff --stat ({args.diff_ref}):\n{diff_summary or '(변경 없음 또는 untracked 파일 점검 필요)'}\n\n"
        f"실제 파일을 Read/Grep/Glob으로 직접 확인한 뒤, 필수 JSON 판정 블록을 포함해 보고하세요."
    )
    receipt = execute_role(
        cfg=cfg,
        role_name="reviewer",
        task=review_prompt,
        mode="direct",
        model_override=args.model,
        effort_override=args.effort,
        read_only_override=True,
        max_turns=args.max_turns,
        timeout_seconds=args.timeout,
        record_board=not args.no_board,
    )
    print(json.dumps(receipt, ensure_ascii=False, indent=2))
    verdict = receipt.get("verdict", {}).get("verdict")
    return 0 if receipt.get("ok") and verdict == "PASS" else 1


def evaluate_cycle_gate(
    *,
    impl_ok: bool,
    ownership_check: dict[str, Any] | None,
    verify_required: bool,
    verify_ok: bool,
    review_verdict: str,
) -> tuple[bool, str]:
    """Fail-closed gate for cmd_cycle: protected_path violations immediately BLOCK;
    any ownership violation prevents PASS regardless of reviewer verdict."""
    oc = ownership_check or {"ok": False, "violations": [{"reason": "missing_ownership_check"}]}
    violations = oc.get("violations") or []
    if any(v.get("reason") == "protected_path" for v in violations):
        return False, "BLOCKED_PROTECTED_PATH"
    if not oc.get("ok", False):
        return False, "OWNERSHIP_VIOLATION"
    if review_verdict == "PASS" and impl_ok and (not verify_required or verify_ok):
        return True, "PASS"
    return False, review_verdict


def cmd_cycle(args: argparse.Namespace) -> int:
    cfg = load_config()
    defaults = cfg.get("defaults", {})
    max_cycles = min(int(args.max_cycles), int(defaults.get("max_verify_cycles", 2)))
    max_cycles = max(1, max_cycles)

    history: list[dict[str, Any]] = []
    session_id: str | None = None
    active_cwd: Path | None = None
    worktree_info: dict[str, str] | None = None
    current_task = args.task

    for attempt in range(1, max_cycles + 1):
        impl_receipt = execute_role(
            cfg=cfg,
            role_name=args.role,
            task=current_task,
            mode="direct" if attempt > 1 else args.mode,
            branch=args.branch if attempt == 1 else None,
            cwd_override=active_cwd if attempt > 1 else None,
            model_override=args.model,
            effort_override=args.effort,
            resume_session_id=session_id,
            max_turns=args.max_turns,
            timeout_seconds=args.timeout,
        )
        session_id = impl_receipt.get("session_id") or session_id
        if attempt == 1:
            active_cwd = Path(impl_receipt.get("cwd", str(resolve_workspace_root(cfg))))
            worktree_info = impl_receipt.get("worktree")

        verify_result: dict[str, Any] = {"executed": False, "status": "NOT_RUN"}
        if args.verify_cmd and active_cwd:
            verify_result = run_verify_command(args.verify_cmd, active_cwd)

        review_context = (
            f"Attempt {attempt}/{max_cycles} for role={args.role}\n"
            f"Working dir: {active_cwd}\n"
            f"Changed files: {impl_receipt.get('newly_changed_files', [])}\n"
            f"Ownership check: {json.dumps(impl_receipt.get('ownership_check'), ensure_ascii=False)}\n"
            f"Verification: {json.dumps(verify_result, ensure_ascii=False)}\n"
            f"Worker summary:\n{impl_receipt.get('result', '')[:3000]}"
        )
        review_receipt = execute_role(
            cfg=cfg,
            role_name="reviewer",
            task=f"아래 구현 및 검증 결과를 독립 검토하고 필수 JSON 판정을 반환하세요.\n\n{review_context}",
            mode="direct",
            cwd_override=active_cwd,
            model_override=args.review_model,
            effort_override=args.review_effort,
            read_only_override=True,
            max_turns=15,
            timeout_seconds=args.timeout,
        )
        verdict_obj = review_receipt.get("verdict", {})
        verdict = verdict_obj.get("verdict", "PARSE_ERROR")

        history.append(
            {
                "attempt": attempt,
                "implementation": {
                    "run_id": impl_receipt.get("run_id"),
                    "ok": impl_receipt.get("ok"),
                    "actual_model": impl_receipt.get("actual_model"),
                    "newly_changed_files": impl_receipt.get("newly_changed_files"),
                    "ownership_check": impl_receipt.get("ownership_check"),
                    "receipt_path": impl_receipt.get("receipt_path"),
                },
                "verification": verify_result,
                "review": {
                    "run_id": review_receipt.get("run_id"),
                    "ok": review_receipt.get("ok"),
                    "actual_model": review_receipt.get("actual_model"),
                    "verdict": verdict_obj,
                    "receipt_path": review_receipt.get("receipt_path"),
                },
            }
        )

        passed, gate_status = evaluate_cycle_gate(
            impl_ok=bool(impl_receipt.get("ok")),
            ownership_check=impl_receipt.get("ownership_check"),
            verify_required=bool(args.verify_cmd),
            verify_ok=bool(verify_result.get("ok")),
            review_verdict=verdict,
        )
        history[-1]["gate_status"] = gate_status

        if passed:
            summary = {
                "ok": True,
                "final_verdict": "PASS",
                "attempts": attempt,
                "role": args.role,
                "worktree": worktree_info,
                "history": history,
            }
            print(json.dumps(summary, ensure_ascii=False, indent=2))
            return 0

        if gate_status == "BLOCKED_PROTECTED_PATH" or verdict == "BLOCKED" or attempt >= max_cycles:
            break

        current_task = (
            "독립 리뷰어(Fable 5.2 High)가 수정을 요청했습니다. 아래 must_fix 항목과 검증 결과를 바탕으로 "
            "소유 경로 내에서만 정확히 수정하고 재검증하세요:\n"
            f"{json.dumps(verdict_obj, ensure_ascii=False, indent=2)}"
        )

    summary = {
        "ok": False,
        "final_verdict": history[-1].get("gate_status", "FAILED") if history else "FAILED",
        "attempts": len(history),
        "role": args.role,
        "worktree": worktree_info,
        "history": history,
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 1


def cmd_worktree(args: argparse.Namespace) -> int:
    cfg = load_config()
    root = resolve_workspace_root(cfg)
    wt_root = root / cfg.get("worktrees_dir", ".agents/orchestra/worktrees")

    if args.action == "list":
        proc = subprocess.run(
            ["git", "worktree", "list", "--porcelain"],
            cwd=str(root),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=20,
        )
        print(proc.stdout.strip())
        return proc.returncode

    if not args.name:
        print(json.dumps({"error": "--name is required for status/diff"}))
        return 1

    target = wt_root / args.name
    if not target.exists():
        print(json.dumps({"error": f"Worktree not found: {target}"}))
        return 1

    if args.action == "status":
        print(json.dumps({"worktree": str(target), "changed": sorted(git_status_files(target))}, indent=2))
        return 0
    if args.action == "diff":
        print(git_diff_stat(target, "HEAD"))
        return 0
    return 1


def cmd_board(args: argparse.Namespace) -> int:
    cfg = load_config()
    root = resolve_workspace_root(cfg)
    board_path = root / cfg.get("board_path", ".agents/orchestra/board.json")
    if not board_path.is_file():
        print(json.dumps({"error": f"Board file not found: {board_path}"}))
        return 1
    board = json.loads(board_path.read_text(encoding="utf-8"))

    if args.action == "show":
        print(json.dumps(board, ensure_ascii=False, indent=2))
        return 0

    if args.action == "upsert-task":
        if not args.id or not args.role or not args.status:
            print(json.dumps({"error": "--id, --role, and --status are required"}))
            return 1
        tasks = [t for t in board.get("tasks", []) if t.get("id") != args.id]
        tasks.insert(
            0,
            {
                "id": args.id,
                "role": args.role,
                "status": args.status,
                "title": args.title or args.id,
                "mode": args.mode or "direct",
                "evidence": args.evidence or "",
                "updated_at": now_iso(),
            },
        )
        board["tasks"] = tasks
        board["updated_at"] = now_iso()
        _atomic_write_json(board_path, board)
        print(json.dumps({"ok": True, "task": tasks[0]}, ensure_ascii=False, indent=2))
        return 0

    return 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Hybrid Development Agent Orchestra Runner")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("health", help="Verify Claude CLI, subscription auth, and 5-role orchestra setup")

    p_dispatch = sub.add_parser("dispatch", help="Dispatch a single role task via Claude Opus 5.6 High")
    p_dispatch.add_argument("--role", required=True, choices=["backend", "frontend", "qa", "fullstack", "reviewer"])
    p_dispatch.add_argument("--task", required=True)
    p_dispatch.add_argument("--mode", default="direct", choices=["direct", "worktree"])
    p_dispatch.add_argument("--branch", default=None)
    p_dispatch.add_argument("--model", default=None)
    p_dispatch.add_argument("--effort", default=None, choices=sorted(VALID_EFFORTS))
    p_dispatch.add_argument("--read-only", action="store_true")
    p_dispatch.add_argument("--resume", default=None)
    p_dispatch.add_argument("--max-turns", type=int, default=None)
    p_dispatch.add_argument("--timeout", type=int, default=None)
    p_dispatch.add_argument("--no-board", action="store_true")

    p_review = sub.add_parser("review", help="Run read-only Independent Reviewer (Fable 5.2 High)")
    p_review.add_argument("--diff-ref", default="HEAD", help="HEAD | staged | working | <commit>")
    p_review.add_argument("--target-role", default=None)
    p_review.add_argument("--files", nargs="*", default=[])
    p_review.add_argument("--context", default="")
    p_review.add_argument("--model", default=None)
    p_review.add_argument("--effort", default=None, choices=sorted(VALID_EFFORTS))
    p_review.add_argument("--max-turns", type=int, default=15)
    p_review.add_argument("--timeout", type=int, default=None)
    p_review.add_argument("--no-board", action="store_true")

    p_cycle = sub.add_parser("cycle", help="Run Implement -> Verify -> Independent Review cycle")
    p_cycle.add_argument("--role", required=True, choices=["backend", "frontend", "qa", "fullstack"])
    p_cycle.add_argument("--task", required=True)
    p_cycle.add_argument("--mode", default="direct", choices=["direct", "worktree"])
    p_cycle.add_argument("--branch", default=None)
    p_cycle.add_argument("--verify-cmd", default=None)
    p_cycle.add_argument("--max-cycles", type=int, default=2)
    p_cycle.add_argument("--model", default=None)
    p_cycle.add_argument("--effort", default=None, choices=sorted(VALID_EFFORTS))
    p_cycle.add_argument("--review-model", default=None)
    p_cycle.add_argument("--review-effort", default=None, choices=sorted(VALID_EFFORTS))
    p_cycle.add_argument("--max-turns", type=int, default=25)
    p_cycle.add_argument("--timeout", type=int, default=None)

    p_wt = sub.add_parser("worktree", help="Inspect orchestra git worktrees")
    p_wt.add_argument("action", choices=["list", "status", "diff"])
    p_wt.add_argument("--name", default=None)

    p_board = sub.add_parser("board", help="Show or update .agents/orchestra/board.json")
    p_board.add_argument("action", choices=["show", "upsert-task"])
    p_board.add_argument("--id", default=None)
    p_board.add_argument("--role", default=None)
    p_board.add_argument("--status", default=None)
    p_board.add_argument("--title", default=None)
    p_board.add_argument("--mode", default=None)
    p_board.add_argument("--evidence", default=None)

    return parser


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "health":
        return cmd_health(args)
    if args.command == "dispatch":
        return cmd_dispatch(args)
    if args.command == "review":
        return cmd_review(args)
    if args.command == "cycle":
        return cmd_cycle(args)
    if args.command == "worktree":
        return cmd_worktree(args)
    if args.command == "board":
        return cmd_board(args)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
