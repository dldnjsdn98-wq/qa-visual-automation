---
name: claude-delegate
description: Delegate read-only reviews, debugging, or scoped implementation subtasks to the user's locally authenticated Claude Code CLI via the `claude-delegate` MCP server. Use when the user asks to run a subtask on their subscribed Claude account or request a Claude second opinion/subagent.
---

# Claude Code Subagent Delegation (`claude-delegate`)

Use the `claude-delegate` MCP server tools to invoke the user's locally logged-in Claude Code CLI (Claude Pro/Max subscription):

## Tools
1. **`claude_health`**: Always call first if you have not verified `claude` availability in the current session.
2. **`claude_ask`** (default for analysis, code review, root-cause debugging, design checks):
   - Runs read-only (`--permission-mode plan`, `Read/Grep/Glob`).
   - Always pass `cwd` as the absolute workspace path (`c:/Dev/qa-visual-automation`).
   - Reuse `resume_session_id` from a previous response when asking follow-up questions on the same subtask.
3. **`claude_work`** (for scoped implementation, debugging, and command execution):
   - Opens all tools by default (`Read, Grep, Glob, Edit, Write, Bash, PowerShell, WebFetch, WebSearch, NotebookEdit, Agent, Task, Skill`) via `work-settings.json` with `--permission-mode acceptEdits`.
   - File/directory deletion is hard-blocked by both `permissions.deny` and `block-delete-hook.mjs` (`PreToolUse`).
   - Specify exact owned file paths in `prompt` and **never** edit the same files concurrently from the main agent while `claude_work` is running.
   - After `claude_work` finishes, inspect changed files and run relevant verification checks before reporting done.

## Subscription Quota Hygiene
- Keep prompts concise and scoped to specific files/questions.
- Use `model: "sonnet"` (or `"haiku"` for quick checks) unless deep architecture/hard bug work calls for `"opus"`.
