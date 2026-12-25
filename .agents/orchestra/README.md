# qa-visual-automation 하이브리드 오케스트라

5인 편제(`conductor`, `backend`, `frontend`, `qa`, `reviewer`)로 동작하는 경량 하이브리드 멀티에이전트 오케스트라입니다.
- **구현 워커 (`fullstack`, `backend`, `frontend`, `qa`)**: `Claude Opus 5.6` · `effort: high` (`acceptEdits`, 파일 삭제 금지 훅 적용)
- **독립 리뷰어 (`reviewer`)**: `Claude Fable 5.2` · `effort: high` (`plan` 읽기 전용, 구조화 JSON 판정)
- **지휘자 (`conductor`)**: 현재 Antigravity 세션 (작업 분해, 소유권 배분, `.agents/orchestra/board.json` 단일 writer)

기존 `.orchestration/` 이력 파일은 건드리지 않고 보존합니다.

## 빠른 실행 (CLI)

```powershell
# 1) 상태 점검 (Claude CLI, 구독 로그인, 5인 역할 파일 확인)
python .agents/orchestra/runner.py health

# 2) 단일 기능 주기 (Opus 5.6 High 구현 -> 짧은 검증 -> Fable 5.2 High 독립 리뷰 -> 필요시 수정 1회)
python .agents/orchestra/runner.py cycle `
  --role backend `
  --mode direct `
  --task "backend/app/api/v1/system.py에 버전 필드 추가" `
  --verify-cmd "pytest tests/backend/test_runtime_paths_and_diagnostics.py"

# 3) 병렬 충돌 방지가 필요한 작업 (독립 git worktree 브랜치 생성)
python .agents/orchestra/runner.py dispatch `
  --role frontend `
  --mode worktree `
  --task "frontend/components/system-diagnostics.tsx에 버전 배지 표시"

# 4) 독립 리뷰어 단독 실행
python .agents/orchestra/runner.py review --diff-ref HEAD --target-role backend

# 5) Worktree / 보드 확인
python .agents/orchestra/runner.py worktree list
python .agents/orchestra/runner.py board show
```

## Antigravity `run_workflow` 실행
- **드라이런 검증 (읽기 전용)**: `.agents/orchestra/workflows/dry_run.py`
- **기능 구현·병렬 팬아웃 + 독립 리뷰**: `.agents/orchestra/workflows/feature_cycle.py`
  - 2개 이상 구현 역할이 동시에 투입되면 `mode: "auto"`가 자동으로 `worktree` 격리를 선택합니다.
