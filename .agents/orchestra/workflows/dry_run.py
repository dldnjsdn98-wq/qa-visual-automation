"""
Read-only End-to-End Dry Run Workflow for the 5-Seat Hybrid Orchestra.

Verifies without mutating any project source files:
  1. Orchestra health & Claude Pro subscription auth
  2. Parallel worker fan-out (backend + frontend + qa) on Claude Opus 5.5 High (read-only)
  3. Independent Reviewer audit on Claude Opus 5.5 High (plan mode, structured JSON verdict)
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


phase("Phase 1: Health & Config Check")
health = await run_runner(["health"])
log(f"health ok={health.get('ok')} version={health.get('claude_version')} sub={health.get('subscription_type')}")
if not health.get("ok"):
    raise RuntimeError(f"Health check failed: {json.dumps(health, ensure_ascii=False)}")

phase("Phase 2: Parallel Read-Only Worker Probes (Claude Opus 5.5 High)")
probe_tasks = [
    (
        "backend",
        "Dry-run probe only (do not edit files). Inspect backend/app/main.py and return a 2-bullet summary of the FastAPI app entry point and confirm your owned_paths.",
    ),
    (
        "frontend",
        "Dry-run probe only (do not edit files). Inspect desktop/main/app.ts (first 40 lines) and return a 2-bullet summary of the Electron main entry point and confirm your owned_paths.",
    ),
    (
        "qa",
        "Dry-run probe only (do not edit files). Inspect agent/visual_automation/__init__.py and return a 2-bullet summary of exported automation modules and confirm your owned_paths.",
    ),
]


async def run_probe(role: str, prompt: str) -> dict:
    res = await run_runner(
        [
            "dispatch",
            "--role",
            role,
            "--task",
            prompt,
            "--mode",
            "direct",
            "--read-only",
            "--model",
            "claude-opus-5-5",
            "--effort",
            "high",
            "--max-turns",
            "4",
            "--timeout",
            "120",
        ]
    )
    log(
        f"[{role}] ok={res.get('ok')} actual_model={res.get('actual_model')} "
        f"ownership_ok={(res.get('ownership_check') or {}).get('ok')} duration_ms={res.get('duration_ms')}"
    )
    return res


probe_results = await asyncio.gather(*(run_probe(r, p) for r, p in probe_tasks))

phase("Phase 3: Independent Reviewer Gate (Claude Opus 5.5 High, plan mode)")
probe_digest = [
    {
        "role": r.get("role"),
        "ok": r.get("ok"),
        "actual_model": r.get("actual_model"),
        "ownership_ok": (r.get("ownership_check") or {}).get("ok"),
        "result_preview": (r.get("result") or "")[:400],
    }
    for r in probe_results
]
review_task = (
    "오케스트라 드라이런 감사(읽기 전용): .agents/orchestra/config.json, .agents/orchestra/runner.py, "
    ".agents/orchestra/roles/reviewer.md를 직접 Read로 확인하고 아래 병렬 워커 드라이런 결과를 점검하세요.\n"
    "1) 구현 및 리뷰 기본 모델이 모두 claude-opus-5-5 / effort=high인지,\n"
    "2) 삭제 금지·.orchestration 보호·소유권 검사·ANTHROPIC_API_KEY 스트립이 구현되었는지,\n"
    "3) 치명적 결함이 있는지 확인한 뒤 필수 JSON 판정 블록을 반환하세요.\n\n"
    f"Worker dry-run results:\n{json.dumps(probe_digest, ensure_ascii=False, indent=2)}"
)
review_res = await run_runner(
    [
        "dispatch",
        "--role",
        "reviewer",
        "--task",
        review_task,
        "--mode",
        "direct",
        "--read-only",
        "--model",
        "claude-opus-5-5",
        "--effort",
        "high",
        "--max-turns",
        "8",
        "--timeout",
        "180",
    ]
)
verdict_obj = review_res.get("verdict") or {}
log(
    f"[reviewer] ok={review_res.get('ok')} actual_model={review_res.get('actual_model')} "
    f"verdict={verdict_obj.get('verdict')} parsed={verdict_obj.get('parsed')}"
)

summary = {
    "ok": all(r.get("ok") for r in probe_results)
    and bool(review_res.get("ok"))
    and bool(verdict_obj.get("parsed")),
    "health": {
        "ok": health.get("ok"),
        "claude_version": health.get("claude_version"),
        "subscription_type": health.get("subscription_type"),
    },
    "workers": [
        {
            "role": r.get("role"),
            "ok": r.get("ok"),
            "requested_model": r.get("requested_model"),
            "requested_effort": r.get("requested_effort"),
            "actual_model": r.get("actual_model"),
            "ownership_ok": (r.get("ownership_check") or {}).get("ok"),
            "duration_ms": r.get("duration_ms"),
            "receipt_path": r.get("receipt_path"),
        }
        for r in probe_results
    ],
    "reviewer": {
        "ok": review_res.get("ok"),
        "requested_model": review_res.get("requested_model"),
        "requested_effort": review_res.get("requested_effort"),
        "actual_model": review_res.get("actual_model"),
        "duration_ms": review_res.get("duration_ms"),
        "verdict": verdict_obj,
        "receipt_path": review_res.get("receipt_path"),
    },
}
print(json.dumps(summary, ensure_ascii=False, indent=2))
