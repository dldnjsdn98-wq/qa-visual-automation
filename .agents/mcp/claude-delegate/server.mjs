#!/usr/bin/env node
/**
 * claude-delegate MCP Server v1.2.0 (Stdio, zero external dependencies)
 *
 * Wraps the locally logged-in Claude Code CLI (`claude`) as standard MCP tools
 * so Antigravity (now) and Hermes Agent (later) can delegate subagent tasks
 * using a personal Claude Pro/Max subscription, with real-time stream-json
 * logging and tool execution trace summaries.
 */

import { spawn } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import readline from "node:readline";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const WORK_SETTINGS_PATH = path.join(__dirname, "work-settings.json");
const LOGS_DIR = path.join(__dirname, "logs");
const LATEST_LOG_PATH = path.join(LOGS_DIR, "latest.log");

const SERVER_NAME = "claude-delegate";
const SERVER_VERSION = "1.2.0";
const DEFAULT_PROTOCOL_VERSION = "2025-03-26";
const DEFAULT_TIMEOUT_SEC = 180;
const MAX_TIMEOUT_SEC = 600;
const SHORT_PROMPT_LIMIT = 4000;
const MAX_TRACE_ITEMS = 60;

const DEFAULT_WORK_TOOLS = [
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
];

const NO_DELETE_SYSTEM_POLICY =
  "Policy: File and directory deletion is strictly prohibited (never run rm, rmdir, rd, del, erase, Remove-Item, ri, unlink, shred, git rm, git clean, or script-based deletion). All other tools and commands are permitted.";

function logErr(msg) {
  process.stderr.write(`[${SERVER_NAME}] ${msg}\n`);
}

function sendJson(obj) {
  process.stdout.write(`${JSON.stringify(obj)}\n`);
}

function sendResult(id, result) {
  sendJson({ jsonrpc: "2.0", id, result });
}

function sendError(id, code, message, data) {
  const err = { code, message };
  if (data !== undefined) err.data = data;
  sendJson({ jsonrpc: "2.0", id, error: err });
}

function nowStamp() {
  const d = new Date();
  const pad = (n) => String(n).padStart(2, "0");
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}`;
}

function fileStamp() {
  const d = new Date();
  const pad = (n) => String(n).padStart(2, "0");
  return `${d.getFullYear()}${pad(d.getMonth() + 1)}${pad(d.getDate())}-${pad(d.getHours())}${pad(d.getMinutes())}${pad(d.getSeconds())}`;
}

function truncate(str, max = 180) {
  const s = String(str ?? "").replace(/\s+/g, " ").trim();
  if (s.length <= max) return s;
  return `${s.slice(0, max - 3)}...`;
}

function summarizeToolInput(name, input) {
  if (!input || typeof input !== "object") return "";
  if (input.file_path) return String(input.file_path);
  if (input.path) return String(input.path);
  if (input.command) return truncate(input.command, 140);
  if (input.pattern) return `pattern=${truncate(input.pattern, 80)}`;
  if (input.query) return `query=${truncate(input.query, 100)}`;
  if (input.url) return truncate(input.url, 120);
  if (input.prompt) return truncate(input.prompt, 100);
  return truncate(JSON.stringify(input), 120);
}

function createRunLogger(meta) {
  try {
    fs.mkdirSync(LOGS_DIR, { recursive: true });
  } catch {
    // ignore
  }
  const runLogPath = path.join(LOGS_DIR, `run-${fileStamp()}.log`);

  const writeLine = (line) => {
    const formatted = `[${nowStamp()}] ${line}\n`;
    try {
      fs.appendFileSync(LATEST_LOG_PATH, formatted, "utf8");
      fs.appendFileSync(runLogPath, formatted, "utf8");
    } catch {
      // ignore log I/O errors so tool execution never breaks
    }
  };

  writeLine("================================================================");
  writeLine(
    `START ${meta.tool} | mode=${meta.permissionMode} | model=${meta.model || "default"} | cwd=${meta.cwd}`,
  );
  writeLine(`PROMPT: ${truncate(meta.prompt, 300)}`);

  return { runLogPath, latestLogPath: LATEST_LOG_PATH, writeLine };
}

/**
 * Resolve the `claude` CLI executable path on Windows / POSIX, including
 * standard installer locations that may not yet be in an older parent PATH.
 */
function resolveClaudeBinary() {
  const envPath = process.env.CLAUDE_CLI_PATH?.trim();
  if (envPath && fs.existsSync(envPath)) {
    return { found: true, path: envPath, source: "CLAUDE_CLI_PATH" };
  }

  const home = os.homedir();
  const isWin = process.platform === "win32";
  const candidates = [];

  if (isWin) {
    const appData = process.env.APPDATA || path.join(home, "AppData", "Roaming");
    const localAppData =
      process.env.LOCALAPPDATA || path.join(home, "AppData", "Local");
    candidates.push(
      path.join(home, ".local", "bin", "claude.exe"),
      path.join(home, ".claude", "local", "claude.exe"),
      path.join(localAppData, "AnthropicClaude", "claude.exe"),
      path.join(
        appData,
        "npm",
        "node_modules",
        "@anthropic-ai",
        "claude-code",
        "bin",
        "claude.exe",
      ),
      path.join(appData, "npm", "claude.exe"),
      path.join(appData, "npm", "claude.cmd"),
    );
  } else {
    candidates.push(
      path.join(home, ".local", "bin", "claude"),
      path.join(home, ".claude", "local", "claude"),
      "/usr/local/bin/claude",
      "/opt/homebrew/bin/claude",
    );
  }

  for (const candidate of candidates) {
    if (fs.existsSync(candidate)) {
      return { found: true, path: candidate, source: "standard-path" };
    }
  }

  const pathEnv = process.env.PATH || "";
  const exts = isWin ? [".exe", ".cmd", ".bat", ""] : [""];
  for (const dir of pathEnv.split(path.delimiter)) {
    if (!dir) continue;
    for (const ext of exts) {
      const full = path.join(dir, `claude${ext}`);
      if (fs.existsSync(full)) {
        return { found: true, path: full, source: "PATH" };
      }
    }
  }

  return {
    found: false,
    path: null,
    checked: candidates,
  };
}

function buildChildEnv() {
  const env = { ...process.env, NO_COLOR: "1" };

  const localBin = path.join(os.homedir(), ".local", "bin");
  if (fs.existsSync(localBin)) {
    const currentPath = env.PATH || "";
    if (!currentPath.toLowerCase().includes(localBin.toLowerCase())) {
      env.PATH = `${localBin}${path.delimiter}${currentPath}`;
    }
  }

  // Prefer Claude Pro/Max subscription login over accidental API key billing
  if (process.env.CLAUDE_DELEGATE_ALLOW_API_KEY !== "1") {
    delete env.ANTHROPIC_API_KEY;
  }

  return env;
}

function killProcessTree(pid) {
  if (!pid) return;
  try {
    if (process.platform === "win32") {
      spawn("taskkill", ["/pid", String(pid), "/t", "/f"], {
        stdio: "ignore",
        windowsHide: true,
      });
    } else {
      process.kill(pid, "SIGTERM");
    }
  } catch {
    // ignore
  }
}

function runProcess(
  binaryPath,
  args,
  { cwd, stdinText, timeoutSec, onStdoutLine, onStderrLine },
) {
  return new Promise((resolve) => {
    const startedAt = Date.now();
    const isWinCmd =
      process.platform === "win32" && /\.(cmd|bat)$/i.test(binaryPath);

    let spawnCmd = binaryPath;
    let spawnArgs = args;
    if (isWinCmd) {
      spawnCmd = process.env.COMSPEC || "cmd.exe";
      spawnArgs = ["/d", "/s", "/c", binaryPath, ...args];
    }

    const child = spawn(spawnCmd, spawnArgs, {
      cwd,
      env: buildChildEnv(),
      stdio: ["pipe", "pipe", "pipe"],
      windowsHide: true,
    });

    let stdout = "";
    let stderr = "";
    let stdoutBuf = "";
    let stderrBuf = "";
    let timedOut = false;

    const timer = setTimeout(() => {
      timedOut = true;
      killProcessTree(child.pid);
    }, timeoutSec * 1000);

    child.stdout.setEncoding("utf8");
    child.stderr.setEncoding("utf8");

    child.stdout.on("data", (chunk) => {
      stdout += chunk;
      if (onStdoutLine) {
        stdoutBuf += chunk;
        const lines = stdoutBuf.split(/\r?\n/);
        stdoutBuf = lines.pop() ?? "";
        for (const line of lines) {
          if (line.trim()) onStdoutLine(line);
        }
      }
    });

    child.stderr.on("data", (chunk) => {
      stderr += chunk;
      if (onStderrLine) {
        stderrBuf += chunk;
        const lines = stderrBuf.split(/\r?\n/);
        stderrBuf = lines.pop() ?? "";
        for (const line of lines) {
          if (line.trim()) onStderrLine(line);
        }
      }
    });

    child.on("error", (err) => {
      clearTimeout(timer);
      resolve({
        exitCode: -1,
        stdout,
        stderr: `${stderr}\n${err.message}`.trim(),
        timedOut,
        durationMs: Date.now() - startedAt,
      });
    });

    child.on("close", (code) => {
      clearTimeout(timer);
      if (onStdoutLine && stdoutBuf.trim()) onStdoutLine(stdoutBuf);
      if (onStderrLine && stderrBuf.trim()) onStderrLine(stderrBuf);
      resolve({
        exitCode: code ?? -1,
        stdout,
        stderr,
        timedOut,
        durationMs: Date.now() - startedAt,
      });
    });

    if (stdinText && stdinText.length > 0) {
      child.stdin.write(stdinText, "utf8");
    }
    child.stdin.end();
  });
}

function validateCwd(cwdInput) {
  const resolved = cwdInput ? path.resolve(cwdInput) : process.cwd();
  if (!fs.existsSync(resolved) || !fs.statSync(resolved).isDirectory()) {
    return { ok: false, error: `Working directory does not exist: ${resolved}` };
  }
  return { ok: true, cwd: resolved };
}

function clampTimeout(val) {
  const n = Number(val);
  if (!Number.isFinite(n) || n <= 0) return DEFAULT_TIMEOUT_SEC;
  return Math.min(Math.max(Math.floor(n), 10), MAX_TIMEOUT_SEC);
}

function parseJsonSafe(text) {
  const trimmed = String(text ?? "").trim();
  if (!trimmed) return null;
  try {
    return JSON.parse(trimmed);
  } catch {
    return null;
  }
}

/**
 * Stateful parser for Claude Code `--output-format stream-json --verbose` NDJSON events.
 */
function createStreamTracker(logger) {
  const toolTrace = [];
  const toolIdToLabel = new Map();
  let sessionId = null;
  let finalResultEvent = null;
  const assistantTexts = [];

  const pushTrace = (entry) => {
    if (toolTrace.length < MAX_TRACE_ITEMS) {
      toolTrace.push(entry);
    }
  };

  const handleLine = (line) => {
    const evt = parseJsonSafe(line);
    if (!evt || typeof evt !== "object") {
      logger.writeLine(`RAW: ${truncate(line, 300)}`);
      return;
    }

    if (evt.session_id && !sessionId) {
      sessionId = String(evt.session_id);
      logger.writeLine(`SESSION: ${sessionId}`);
    }

    if (evt.type === "system") {
      if (evt.subtype === "init") {
        logger.writeLine(
          `INIT: model=${evt.model || "?"} | permissionMode=${evt.permissionMode || "?"}`,
        );
      } else if (evt.subtype) {
        logger.writeLine(`SYSTEM(${evt.subtype}): ${truncate(evt.message || "", 200)}`);
      }
      return;
    }

    if (evt.type === "assistant" && Array.isArray(evt.message?.content)) {
      for (const block of evt.message.content) {
        if (block?.type === "thinking" && block.thinking) {
          logger.writeLine(`THINK: ${truncate(block.thinking, 220)}`);
        } else if (block?.type === "text" && block.text) {
          assistantTexts.push(block.text);
          logger.writeLine(`CLAUDE: ${truncate(block.text, 300)}`);
        } else if (block?.type === "tool_use") {
          const summary = summarizeToolInput(block.name, block.input);
          const label = summary ? `${block.name}: ${summary}` : String(block.name);
          if (block.id) toolIdToLabel.set(block.id, label);
          pushTrace(label);
          logger.writeLine(`TOOL -> ${label}`);
        }
      }
      return;
    }

    if (evt.type === "user" && Array.isArray(evt.message?.content)) {
      for (const block of evt.message.content) {
        if (block?.type === "tool_result") {
          const label = toolIdToLabel.get(block.tool_use_id) || "tool";
          const contentText =
            typeof block.content === "string"
              ? block.content
              : Array.isArray(block.content)
                ? block.content.map((c) => c?.text || "").join(" ")
                : JSON.stringify(block.content ?? "");
          if (block.is_error) {
            const errNote = `BLOCKED/ERROR (${label}): ${truncate(contentText, 220)}`;
            pushTrace(errNote);
            logger.writeLine(errNote);
          } else {
            logger.writeLine(`TOOL OK (${label}): ${truncate(contentText, 180)}`);
          }
        }
      }
      return;
    }

    if (evt.type === "result") {
      finalResultEvent = evt;
      logger.writeLine(
        `DONE: is_error=${Boolean(evt.is_error)} | turns=${evt.num_turns ?? "?"} | duration_ms=${evt.duration_ms ?? "?"}`,
      );
      if (evt.result) {
        logger.writeLine(`RESULT: ${truncate(evt.result, 400)}`);
      }
    }
  };

  return {
    handleLine,
    getSummary: () => ({
      sessionId,
      finalResultEvent,
      toolTrace,
      fallbackText: assistantTexts.join("\n").trim(),
    }),
  };
}

async function handleClaudeHealth() {
  const bin = resolveClaudeBinary();
  const apiKeyPresentInHost = Boolean(process.env.ANTHROPIC_API_KEY);
  const apiKeyAllowed = process.env.CLAUDE_DELEGATE_ALLOW_API_KEY === "1";

  if (!bin.found) {
    return {
      isError: true,
      payload: {
        status: "not_installed",
        message:
          "Claude Code CLI (`claude`) was not found. Install it and sign in with your Claude subscription first.",
        install_commands_windows: [
          "irm https://claude.ai/install.ps1 | iex",
          "winget install Anthropic.ClaudeCode",
        ],
        next_step:
          "Open a new PowerShell window, run `claude` to sign in with your Claude Pro/Max account, then re-run claude_health.",
        checked_paths: bin.checked,
      },
    };
  }

  const ver = await runProcess(bin.path, ["--version"], {
    cwd: process.cwd(),
    stdinText: "",
    timeoutSec: 15,
  });

  const authCheck = await runProcess(bin.path, ["auth", "status"], {
    cwd: process.cwd(),
    stdinText: "",
    timeoutSec: 15,
  });

  const authParsed = parseJsonSafe(authCheck.stdout);
  const loggedIn =
    authParsed && typeof authParsed.loggedIn === "boolean"
      ? authParsed.loggedIn
      : null;

  let status = "ready";
  let isError = false;
  if (ver.exitCode !== 0) {
    status = "cli_error";
    isError = true;
  } else if (loggedIn === false) {
    status = "not_logged_in";
    isError = true;
  }

  return {
    isError,
    payload: {
      server_version: SERVER_VERSION,
      status,
      logged_in: loggedIn,
      auth_method: authParsed?.authMethod ?? null,
      binary_path: bin.path,
      binary_source: bin.source,
      version: ver.stdout.trim() || ver.stderr.trim(),
      live_log_path: LATEST_LOG_PATH,
      work_settings_path: WORK_SETTINGS_PATH,
      auth_status:
        authParsed ??
        (authCheck.stdout.trim() || authCheck.stderr.trim() || "unknown"),
      billing_mode: apiKeyAllowed
        ? "api_key_allowed"
        : "subscription_preferred (ANTHROPIC_API_KEY stripped)",
      host_api_key_detected: apiKeyPresentInHost,
      next_step:
        loggedIn === false
          ? "Run `claude` (or `claude auth login`) in a PowerShell window and sign in with your Claude Pro/Max subscription."
          : undefined,
    },
  };
}

async function invokeClaude({
  toolName,
  prompt,
  cwd,
  permissionMode,
  allowedTools,
  settingsPath,
  appendSystemPrompt,
  model,
  effort,
  resumeSessionId,
  maxTurns,
  timeoutSeconds,
}) {
  if (!prompt || typeof prompt !== "string" || !prompt.trim()) {
    return {
      isError: true,
      payload: { error: "Missing required non-empty `prompt`." },
    };
  }

  const bin = resolveClaudeBinary();
  if (!bin.found) {
    return {
      isError: true,
      payload: {
        error: "Claude Code CLI (`claude`) is not installed or not found.",
        install_hint:
          "Run `irm https://claude.ai/install.ps1 | iex` in PowerShell, open a new terminal, run `claude` to log in, then retry.",
      },
    };
  }

  const dirCheck = validateCwd(cwd);
  if (!dirCheck.ok) {
    return { isError: true, payload: { error: dirCheck.error } };
  }

  const timeoutSec = clampTimeout(timeoutSeconds);
  const logger = createRunLogger({
    tool: toolName,
    permissionMode,
    model,
    cwd: dirCheck.cwd,
    prompt,
  });
  const tracker = createStreamTracker(logger);

  const args = ["-p"];
  let stdinText = "";

  const isWinCmd =
    process.platform === "win32" && /\.(cmd|bat)$/i.test(bin.path);

  if (isWinCmd || prompt.length > SHORT_PROMPT_LIMIT) {
    args.push("Follow the complete task instructions provided on stdin.");
    stdinText = prompt;
  } else {
    args.push(prompt);
  }

  args.push("--output-format", "stream-json", "--verbose");
  args.push("--permission-mode", permissionMode);
  args.push("--permission-prompts", "none");

  if (settingsPath && fs.existsSync(settingsPath)) {
    args.push("--settings", settingsPath);
  }
  if (appendSystemPrompt) {
    args.push("--append-system-prompt", appendSystemPrompt);
  }
  if (allowedTools && allowedTools.length > 0) {
    args.push("--allowedTools", allowedTools.join(","));
  }
  if (model && typeof model === "string" && model.trim()) {
    args.push("--model", model.trim());
  }
  const allowedEfforts = new Set(["low", "medium", "high", "xhigh", "max"]);
  if (
    effort &&
    typeof effort === "string" &&
    allowedEfforts.has(effort.trim().toLowerCase())
  ) {
    args.push("--effort", effort.trim().toLowerCase());
  }
  if (
    resumeSessionId &&
    typeof resumeSessionId === "string" &&
    resumeSessionId.trim()
  ) {
    args.push("--resume", resumeSessionId.trim());
  }
  if (Number.isFinite(Number(maxTurns)) && Number(maxTurns) > 0) {
    args.push("--max-turns", String(Math.floor(Number(maxTurns))));
  }

  const res = await runProcess(bin.path, args, {
    cwd: dirCheck.cwd,
    stdinText,
    timeoutSec,
    onStdoutLine: (line) => tracker.handleLine(line),
    onStderrLine: (line) => logger.writeLine(`STDERR: ${truncate(line, 300)}`),
  });

  const summary = tracker.getSummary();

  if (res.timedOut) {
    logger.writeLine(`TIMEOUT after ${timeoutSec}s`);
    return {
      isError: true,
      payload: {
        error: `Claude Code timed out after ${timeoutSec}s.`,
        cwd: dirCheck.cwd,
        session_id: summary.sessionId,
        tool_trace: summary.toolTrace,
        latest_log_path: logger.latestLogPath,
        run_log_path: logger.runLogPath,
        stderr: res.stderr.trim().slice(0, 2000) || undefined,
      },
    };
  }

  const evt = summary.finalResultEvent;
  if (evt && typeof evt === "object") {
    const isErr = res.exitCode !== 0 || Boolean(evt.is_error);
    return {
      isError: isErr,
      payload: {
        ok: !isErr,
        result: evt.result ?? summary.fallbackText ?? "",
        session_id: evt.session_id ?? summary.sessionId,
        duration_ms: evt.duration_ms ?? res.durationMs,
        num_turns: evt.num_turns ?? null,
        tool_trace: summary.toolTrace,
        latest_log_path: logger.latestLogPath,
        run_log_path: logger.runLogPath,
        cwd: dirCheck.cwd,
        permission_mode: permissionMode,
        stderr: res.stderr.trim() || undefined,
      },
    };
  }

  return {
    isError: res.exitCode !== 0,
    payload: {
      ok: res.exitCode === 0,
      exit_code: res.exitCode,
      result: summary.fallbackText || res.stdout.trim(),
      session_id: summary.sessionId,
      tool_trace: summary.toolTrace,
      latest_log_path: logger.latestLogPath,
      run_log_path: logger.runLogPath,
      stderr: res.stderr.trim() || undefined,
      duration_ms: res.durationMs,
      cwd: dirCheck.cwd,
      permission_mode: permissionMode,
    },
  };
}

const TOOLS = [
  {
    name: "claude_health",
    description:
      "Check whether the local Claude Code CLI (`claude`) is installed, reachable, and authenticated with a Claude subscription.",
    inputSchema: {
      type: "object",
      properties: {},
      additionalProperties: false,
    },
  },
  {
    name: "claude_ask",
    description:
      "Delegate a read-only analysis, code review, debugging, or design question to the locally logged-in Claude Code CLI (`--permission-mode plan`, read-only tools). Streams progress to logs/latest.log and returns tool_trace.",
    inputSchema: {
      type: "object",
      properties: {
        prompt: {
          type: "string",
          description: "Task or question for Claude Code.",
        },
        cwd: {
          type: "string",
          description:
            "Absolute path to the project workspace directory for Claude to inspect.",
        },
        model: {
          type: "string",
          description:
            "Optional Claude model alias or name (e.g. 'claude-opus-5-5', 'opus', 'sonnet', 'haiku').",
        },
        effort: {
          type: "string",
          enum: ["low", "medium", "high", "xhigh", "max"],
          description:
            "Optional reasoning effort level (e.g. 'high' for Opus 5.5 High).",
        },
        resume_session_id: {
          type: "string",
          description:
            "Optional session_id returned from an earlier call to continue the same Claude subagent conversation.",
        },
        max_turns: {
          type: "integer",
          description: "Optional maximum agent turns.",
        },
        timeout_seconds: {
          type: "integer",
          description: `Timeout in seconds (default ${DEFAULT_TIMEOUT_SEC}, max ${MAX_TIMEOUT_SEC}).`,
        },
      },
      required: ["prompt"],
      additionalProperties: false,
    },
  },
  {
    name: "claude_work",
    description:
      "Delegate an implementation, debugging, testing, or command-running task to the locally logged-in Claude Code CLI. All tools (Read, Edit, Write, Bash, PowerShell, WebFetch, WebSearch, Agent, etc.) are enabled by default while file/directory deletion is blocked by both deny rules and a PreToolUse hook. Streams live progress to logs/latest.log and returns tool_trace.",
    inputSchema: {
      type: "object",
      properties: {
        prompt: {
          type: "string",
          description:
            "Clear, scoped task (include owned file paths and acceptance checks).",
        },
        cwd: {
          type: "string",
          description:
            "Absolute path to the workspace directory where Claude should work.",
        },
        allowed_tools: {
          type: "array",
          items: { type: "string" },
          description:
            "Optional explicit allowedTools list overriding the default open-except-delete toolset.",
        },
        model: {
          type: "string",
          description:
            "Optional Claude model alias or name (e.g. 'claude-opus-5-5', 'opus', 'sonnet', 'haiku').",
        },
        effort: {
          type: "string",
          enum: ["low", "medium", "high", "xhigh", "max"],
          description:
            "Optional reasoning effort level (e.g. 'high' for Opus 5.5 High).",
        },
        resume_session_id: {
          type: "string",
          description:
            "Optional session_id from a previous call to continue the same task.",
        },
        max_turns: {
          type: "integer",
          description: "Optional maximum agent turns.",
        },
        timeout_seconds: {
          type: "integer",
          description: `Timeout in seconds (default ${DEFAULT_TIMEOUT_SEC}, max ${MAX_TIMEOUT_SEC}).`,
        },
      },
      required: ["prompt", "cwd"],
      additionalProperties: false,
    },
  },
];

async function handleRequest(msg) {
  const { id, method, params } = msg;

  // Notifications have no id and must not receive a response
  if (id === undefined || id === null) {
    return;
  }

  try {
    if (method === "initialize") {
      const requestedVersion =
        typeof params?.protocolVersion === "string"
          ? params.protocolVersion
          : DEFAULT_PROTOCOL_VERSION;
      sendResult(id, {
        protocolVersion: requestedVersion,
        capabilities: {
          tools: {},
        },
        serverInfo: {
          name: SERVER_NAME,
          version: SERVER_VERSION,
        },
      });
      return;
    }

    if (method === "ping") {
      sendResult(id, {});
      return;
    }

    if (method === "tools/list") {
      sendResult(id, { tools: TOOLS });
      return;
    }

    if (method === "tools/call") {
      const name = params?.name;
      const args = params?.arguments ?? {};
      let outcome;

      if (name === "claude_health") {
        outcome = await handleClaudeHealth();
      } else if (name === "claude_ask") {
        outcome = await invokeClaude({
          toolName: "claude_ask",
          prompt: args.prompt,
          cwd: args.cwd,
          permissionMode: "plan",
          allowedTools: ["Read", "Grep", "Glob"],
          model: args.model,
          effort: args.effort,
          resumeSessionId: args.resume_session_id,
          maxTurns: args.max_turns,
          timeoutSeconds: args.timeout_seconds,
        });
      } else if (name === "claude_work") {
        const tools =
          Array.isArray(args.allowed_tools) && args.allowed_tools.length > 0
            ? args.allowed_tools.map(String)
            : DEFAULT_WORK_TOOLS;
        outcome = await invokeClaude({
          toolName: "claude_work",
          prompt: args.prompt,
          cwd: args.cwd,
          permissionMode: "acceptEdits",
          allowedTools: tools,
          settingsPath: WORK_SETTINGS_PATH,
          appendSystemPrompt: NO_DELETE_SYSTEM_POLICY,
          model: args.model,
          effort: args.effort,
          resumeSessionId: args.resume_session_id,
          maxTurns: args.max_turns,
          timeoutSeconds: args.timeout_seconds,
        });
      } else {
        sendError(id, -32602, `Unknown tool: ${String(name)}`);
        return;
      }

      sendResult(id, {
        content: [
          {
            type: "text",
            text: JSON.stringify(outcome.payload, null, 2),
          },
        ],
        isError: Boolean(outcome.isError),
      });
      return;
    }

    sendError(id, -32601, `Method not found: ${String(method)}`);
  } catch (err) {
    logErr(`Error handling ${String(method)}: ${err?.stack || err}`);
    sendError(id, -32603, err?.message || "Internal server error");
  }
}

let pendingRequests = 0;
let stdinClosed = false;

function maybeExit() {
  if (stdinClosed && pendingRequests === 0) {
    process.exit(0);
  }
}

const rl = readline.createInterface({
  input: process.stdin,
  crlfDelay: Infinity,
});

rl.on("line", (line) => {
  const trimmed = line.trim();
  if (!trimmed) return;
  let msg;
  try {
    msg = JSON.parse(trimmed);
  } catch (err) {
    sendError(null, -32700, `Parse error: ${err.message}`);
    return;
  }
  pendingRequests += 1;
  Promise.resolve(handleRequest(msg)).finally(() => {
    pendingRequests -= 1;
    maybeExit();
  });
});

rl.on("close", () => {
  stdinClosed = true;
  maybeExit();
});
