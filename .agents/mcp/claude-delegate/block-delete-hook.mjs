#!/usr/bin/env node
/**
 * Claude Code PreToolUse hook for Bash / PowerShell tools.
 * Blocks file/directory deletion, git push, and .orchestration/ write commands
 * (exit code 2) while allowing safe commands to proceed normally.
 * Fails closed (exit code 2) if the hook payload cannot be parsed.
 */

import fs from "node:fs";

const BLOCKED_PATTERNS = [
  {
    name: "shell delete command",
    regex:
      /(?:^|[;&|(\r\n]\s*|\b(?:cmd(?:\.exe)?\s+(?:\/[a-z]\s+)*|powershell(?:\.exe)?\s+(?:-[a-z]+\s+)*|pwsh(?:\.exe)?\s+(?:-[a-z]+\s+)*|sudo\s+))(?:rm|rmdir|rd|del|erase|unlink|shred|remove-item|ri|rimraf)(?=\s|$|[\/\\])/i,
  },
  {
    name: "rimraf / robocopy destructive mirror",
    regex: /\brimraf\b|\brobocopy\b[^\r\n;&|]*\/(?:MIR|PURGE)\b/i,
  },
  {
    name: "git file deletion (git rm / git clean)",
    regex: /\bgit\s+(?:rm|clean)\b/i,
  },
  {
    name: "git push prohibited",
    regex: /\bgit\s+(?:-[^\r\n]*\s+)?push\b/i,
  },
  {
    name: "find -delete",
    regex: /\bfind\b[^\r\n;&|]*\s-delete\b/i,
  },
  {
    name: "Python file deletion API",
    regex:
      /\b(?:os\.remove|os\.unlink|os\.rmdir|os\.removedirs|shutil\.rmtree)\s*\(|\.\s*unlink\s*\(/,
  },
  {
    name: "Node.js file deletion API",
    regex:
      /(?:\b(?:fs|fsp|promises)|require\s*\(\s*['"](?:node:)?fs(?:\/promises)?['"]\s*\))\s*\.\s*(?:rm|rmSync|unlink|unlinkSync|rmdir|rmdirSync)\s*\(|\b(?:rmSync|unlinkSync|rmdirSync)\s*\(/,
  },
  {
    name: ".NET / PowerShell file deletion API",
    regex:
      /\[(?:System\.)?(?:IO\.)?(?:File|Directory|FileInfo|DirectoryInfo)\]::Delete\s*\(|\.\s*Delete\s*\(\s*\)|\bForEach-Object\b[^\r\n]*\bDelete\b|%\s*\{?[^\r\n]*\bDelete\b/i,
  },
  {
    name: "write or redirect into protected .orchestration/ directory",
    regex:
      /(?:>>?|Set-Content|Add-Content|Out-File|tee\b|Copy-Item|Move-Item|\bcp\b|\bmv\b)[^\r\n;&|]*\.orchestration[\/\\]/i,
  },
];

let raw = "";
try {
  raw = fs.readFileSync(0, "utf8");
} catch (err) {
  process.stderr.write(
    `Blocked by claude-delegate policy (fail-closed): unable to read hook stdin (${err?.message || err}).\n`,
  );
  process.exit(2);
}

if (!raw.trim()) {
  process.stderr.write(
    "Blocked by claude-delegate policy (fail-closed): empty hook payload.\n",
  );
  process.exit(2);
}

let payload;
try {
  payload = JSON.parse(raw);
} catch (err) {
  process.stderr.write(
    `Blocked by claude-delegate policy (fail-closed): malformed JSON hook payload (${err?.message || err}).\n`,
  );
  process.exit(2);
}

const toolName = String(payload?.tool_name ?? "");
const toolInput = payload?.tool_input ?? {};
const command =
  typeof toolInput === "string"
    ? toolInput
    : String(toolInput?.command ?? toolInput?.script ?? "");

if (!command) {
  process.exit(0);
}

for (const rule of BLOCKED_PATTERNS) {
  if (rule.regex.test(command)) {
    process.stderr.write(
      `Blocked by claude-delegate policy (${toolName}): ${rule.name}. Command: ${command}\n`,
    );
    process.exit(2);
  }
}

process.exit(0);
