---
name: electron-all-in-one-desktop
description: Security, process-supervision, and local packaging checklist for Electron desktop apps running embedded local services (Next.js standalone + FastAPI + portable PostgreSQL). Use for desktop/main, desktop/preload, and packaging scripts.
license: MIT
metadata:
  references:
    - https://www.electronjs.org/docs/latest/tutorial/security
  adapted_for: qa-visual-automation
---

# Electron Local All-in-One Desktop App Guide

Use this skill when modifying `desktop/main/**`, `desktop/preload/**`, `desktop/scripts/**`, or packaging/launcher scripts.

## 1. Mandatory Electron Security Defaults
Never relax these BrowserWindow `webPreferences`:
- `contextIsolation: true`
- `nodeIntegration: false`
- `sandbox: true`
- `webSecurity: true`
- `allowRunningInsecureContent: false`

## 2. Preload & IPC Boundary
- Expose ONLY a `Object.freeze(...)` minimal API on `window.qaDesktop` via `contextBridge.exposeInMainWorld`.
- **Never** expose raw `ipcRenderer`, `send`, `invoke`, or arbitrary channel names to the renderer.
- On every `ipcMain.handle(...)`, verify `event.senderFrame?.url` matches the exact expected loopback `frontendOrigin` (`isAuthorizedStatusSender`).
- Lock `will-navigate` and `will-redirect` to `allowedOrigin` and deny all `setWindowOpenHandler` popups (`{ action: "deny" }`). Only `loadURL` from main may load self-contained escaped `data:text/html` splash/error screens.

## 3. Loopback & Child Process Supervision
- Restrict all local service binds and URLs strictly to loopback (`127.0.0.1`, `localhost`, `::1`) without embedded URL credentials.
- Always spawn child processes with `shell: false` and `windowsHide: true`.
- Run Next.js standalone `server.js` using Electron's built-in Node runtime (`process.execPath` with `ELECTRON_RUN_AS_NODE=1`) so end users never need a separate Node.js install; strip `ELECTRON_RUN_AS_NODE` from non-Node children (Python backend).
- Guard TypeScript `SpawnOptions.env` against Next.js's `@types/node` `ProcessEnv` augmentation (`env as NodeJS.ProcessEnv`).
- Clean up child process trees idempotently on `before-quit`, `window-all-closed`, `SIGINT`, and `SIGTERM` (Windows `taskkill /PID <pid> /T /F` fallback after graceful stop).

## 4. Packaging & Secrets Hygiene (`electron-builder`)
- Never bundle `.env`, `.env.*`, `__pycache__`, `*.pyc`, `.pytest_cache`, or developer credentials into `extraResources`.
- Keep all mutable runtime data (`pgdata`, `storage`, `scenarios`, `logs`, `secrets/pg_password`) in OS app-data (`%LOCALAPPDATA%\QAVisualAutomation` / `~/Library/Application Support/QAVisualAutomation`), never inside the read-only installed app bundle.
- Verify CJS output loads cleanly (`node -e "require('./desktop/dist/main/app.cjs')"`) and run both `desktop/npm run typecheck` and `frontend/npm run typecheck` after any desktop edit.
