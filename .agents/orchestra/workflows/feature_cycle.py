"""
Hybrid Orchestra Feature Cycle Workflow for Antigravity `run_workflow`.

Supports:
  1. Single-role cycle:
     Args = {
       "tasks": [{"role": "backend", "task": "...", "verify_cmd": "pytest tests/backend/test_system.py"}],
       "mode": "direct"   # or "worktree"
     }
  2. Multi-role parallel fan-out (auto-switches to isolated git worktrees when >1 writer):
     Args = {
       "tasks": [
         {"role": "backend", "task": "..."},
         {"role": "frontend", "task": "..."}
       ],
       "mode": "auto"     # "auto" | "direct" | "worktree"
     }

All implementation workers AND the independent reviewer run on Claude Opus 5.5 High.
"""

import asyncio
import json
import os
import sys
from pathlib import Path

WORKSPACE = Path(WORKSPACES[0]) if WORKSPACES else Path.cwd()
RUNNER = WORKSPACE / ".agents" / "orchestra" / "runner.py"


async def run_runner(cmd_args: list[str]) -> dict:
    env = dict(os.environ)
    env["PYTHONUTF8"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    proc = await asyncio.create_subprocess_exec(
        sys.executable,
        str(RUNNER),
        *cmd_args,
        cwd=str(WORKSPACE),
        env=env,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    stdout_b, stderr_b = await proc.communicate()
    stdout = stdout_b.decode("utf-8", errors="replace").strip()
    stderr = stderr_b.decode("utf-8", errors="replace").strip()
    try:
        parsed = json.loads(stdout)
    except json.JSONDecodeError as exc:
        log(f"[runner parse error] cmd={cmd_args[:3]} rc={proc.returncode} err={exc} stderr={stderr[:400]}")
        parsed = {"ok": False, "parse_error": str(exc), "raw_stdout": stdout[:400], "raw_stderr": stderr[:400]}
    parsed["_returncode"] = proc.returncode
    return parsed


tasks = args.get("tasks") or []
if not tasks and args.get("role") and args.get("task"):
    tasks = [
        {
            "role": args["role"],
            "task": args["task"],
            "verify_cmd": args.get("verify_cmd"),
        }
    ]

if not tasks:
    raise ValueError("Provide `tasks` (list of {role, task, verify_cmd?}) or `role` + `task` in Args.")

requested_mode = str(args.get("mode", "auto"))
read_only = bool(args.get("read_only", False))
skip_review = bool(args.get("skip_review", False))
max_turns = int(args.get("max_turns", 25))
timeout = int(args.get("timeout", 300))

if requested_mode == "auto":
    effective_mode = "worktree" if (len(tasks) > 1 and not read_only) else "direct"
else:
    effective_mode = requested_mode

phase("Health Check")
health = await run_runner(["health"])
log(f"Health ok={health.get('ok')} claude={health.get('claude_version')} logged_in={health.get('claude_logged_in')}")
if not health.get("ok"):
    raise RuntimeError(f"Orchestra health check failed: {json.dumps(health, ensure_ascii=False)}")

phase(f"Implementation Fan-out ({len(tasks)} role(s), mode={effective_mode}, Opus 5.5 High)")


async def dispatch_one(item: dict) -> dict:
    role = item["role"]
    task_text = item["task"]
    cmd = [
        "dispatch",
        "--role",
        role,
        "--task",
        task_text,
        "--mode",
        effective_mode,
        "--model",
        str(item.get("model") or "claude-opus-5-5"),
        "--effort",
        str(item.get("effort") or "high"),
        "--max-turns",
        str(int(item.get("max_turns") or max_turns)),
        "--timeout",
        str(int(item.get("timeout") or timeout)),
    ]
    if read_only or item.get("read_only"):
        cmd.append("--read-only")
    res = await run_runner(cmd)
    log(
        f"[{role}] ok={res.get('ok')} actual_model={res.get('actual_model')} "
        f"changed={len(res.get('newly_changed_files') or [])} receipt={res.get('receipt_path')}"
    )
    return {"item": item, "dispatch": res}


worker_results = await asyncio.gather(*(dispatch_one(t) for t in tasks))

if skip_review:
    phase("Independent Review Gate Deferred (Dual Review: Opus 5.5 High + Neon High on merged & verified diff)")
    review_res = {"ok": True, "skipped": True, "verdict": {"verdict": "DEFERRED_TO_DUAL_REVIEW"}}
    verdict_obj = review_res["verdict"]
else:
    phase("Independent Review Gate (Claude Opus 5.5 High, read-only)")
    review_summary_lines = []
    for entry in worker_results:
        d = entry["dispatch"]
        role = entry["item"]["role"]
        review_summary_lines.append(
            json.dumps(
                {
                    "role": role,
                    "ok": d.get("ok"),
                    "cwd": d.get("cwd"),
                    "worktree": d.get("worktree"),
                    "actual_model": d.get("actual_model"),
                    "changed_files": (d.get("newly_changed_files") or [])[:30],
                    "changed_files_total": len(d.get("newly_changed_files") or []),
                    "ownership_check": {
                        "ok": (d.get("ownership_check") or {}).get("ok"),
                        "violation_count": len((d.get("ownership_check") or {}).get("violations") or []),
                    },
                    "summary": (d.get("result") or "")[:500],
                },
                ensure_ascii=False,
            )
        )

    review_context = "\n".join(review_summary_lines)
    review_res = await run_runner(
        [
            "review",
            "--diff-ref",
            "HEAD",
            "--target-role",
            ",".join(t["role"] for t in tasks),
            "--context",
            review_context,
            "--model",
            "claude-opus-5-5",
            "--effort",
            "high",
            "--max-turns",
            "12",
            "--timeout",
            str(timeout),
        ]
    )
    verdict_obj = review_res.get("verdict") or {}
    log(
        f"[reviewer] ok={review_res.get('ok')} actual_model={review_res.get('actual_model')} "
        f"verdict={verdict_obj.get('verdict')} receipt={review_res.get('receipt_path')}"
    )

final_report = {
    "ok": all(w["dispatch"].get("ok") for w in worker_results)
    and (skip_review or (bool(review_res.get("ok")) and verdict_obj.get("verdict") == "PASS")),
    "mode": effective_mode,
    "read_only": read_only,
    "workers": [
        {
            "role": w["item"]["role"],
            "ok": w["dispatch"].get("ok"),
            "requested_model": w["dispatch"].get("requested_model"),
            "requested_effort": w["dispatch"].get("requested_effort"),
            "actual_model": w["dispatch"].get("actual_model"),
            "worktree": w["dispatch"].get("worktree"),
            "ownership_ok": (w["dispatch"].get("ownership_check") or {}).get("ok"),
            "receipt_path": w["dispatch"].get("receipt_path"),
        }
        for w in worker_results
    ],
    "review": {
        "ok": review_res.get("ok"),
        "requested_model": review_res.get("requested_model"),
        "requested_effort": review_res.get("requested_effort"),
        "actual_model": review_res.get("actual_model"),
        "verdict": verdict_obj,
        "receipt_path": review_res.get("receipt_path"),
    },
}
print(json.dumps(final_report, ensure_ascii=False, indent=2))
