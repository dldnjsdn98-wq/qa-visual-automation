# claude-delegate MCP Server

로컬에 로그인된 **Claude Code CLI (`claude`, Claude Pro/Max 구독 계정)** 를 표준 **Stdio MCP 서버**로 감싸 Antigravity와 추후 Hermes Agent에서 동일하게 서브에이전트처럼 위임할 수 있게 만든 서버입니다.

## 제공 도구
- `claude_health`: `claude` CLI 설치 경로, 버전, 로그인 상태 확인
- `claude_ask`: 읽기 전용 분석·코드 리뷰·디버깅 (`--permission-mode plan`, `Read/Grep/Glob`)
- `claude_work`: 구현·디버깅·테스트·명령 실행 위임 (`--permission-mode acceptEdits` + `work-settings.json`, **파일/폴더 삭제만 차단하고 나머지 모든 도구 허용**)
  - 삭제 차단 2중 적용: `work-settings.json`의 `permissions.deny` + `PreToolUse` 훅(`block-delete-hook.mjs`)으로 `rm`/`del`/`Remove-Item`/`rmdir`/`git rm`/`git clean`/Python·Node 삭제 API 차단

> 기본값으로 자식 프로세스에서 `ANTHROPIC_API_KEY`를 제거해 API 종량제 대신 **Claude Pro/Max 구독 로그인**을 우선 사용합니다. (API 키를 허용하려면 `CLAUDE_DELEGATE_ALLOW_API_KEY=1` 설정)

---

## 1. Claude Code CLI 설치 및 구독 로그인 (Windows PowerShell)

```powershell
# 공식 네이티브 설치 (또는: winget install Anthropic.ClaudeCode)
irm https://claude.ai/install.ps1 | iex
```

설치 후 **새 PowerShell 창**을 열어 버전 확인 후 로그인합니다:

```powershell
claude --version
claude
```

---

## 2. Antigravity 등록 (`%USERPROFILE%\.gemini\config\mcp_config.json`)

아래 내용을 `%USERPROFILE%\.gemini\config\mcp_config.json` 에 붙여넣고 저장한 뒤 Antigravity에서 MCP 서버를 새로고침(또는 앱 재시작)합니다.

```json
{
  "mcpServers": {
    "claude-delegate": {
      "command": "node",
      "args": [
        "C:/Dev/qa-visual-automation/.agents/mcp/claude-delegate/server.mjs"
      ]
    }
  }
}
```

---

## 실시간 진행 로그 보기 (PowerShell)

Claude가 작업하는 동안 어떤 파일을 읽고, 수정하고, 어떤 명령을 실행하는지 실시간 중계처럼 보려면 PowerShell 창에 아래 명령을 띄워 두세요:

```powershell
Get-Content -Path C:\Dev\qa-visual-automation\.agents\mcp\claude-delegate\logs\latest.log -Wait -Tail 30
```

완료된 세션을 Claude Code 원래 TUI에서 열어 전체 내역을 보거나 이어서 대화하려면:

```powershell
claude --resume <session_id>
```

---

## 3. 추후 Hermes Agent 연결 시 재사용 (`~/.hermes/config.yaml`)

나중에 Hermes를 도입할 때 같은 MCP 서버를 그대로 연결할 수 있습니다:

```yaml
mcp_servers:
  claude-delegate:
    command: "node"
    args:
      - "C:/Dev/qa-visual-automation/.agents/mcp/claude-delegate/server.mjs"
```
