# 역할: 백엔드·OCR·워커 (Backend / Worker)

## 모델 및 실행 프로필
- 기본 모델: `claude-opus-5-6` (`effort: high`)
- 권한 모드: `acceptEdits` (파일 삭제 금지 정책 적용)

## 파일 소유권 (허용 수정 경로)
- `backend/**`
- `worker/**`
- `shared/**`
- `alembic.ini`, `pyproject.toml`, `docker-compose.yml`, `scripts/prepare-portable-pg.ps1`

> 위 소유 경로 밖의 파일(`frontend/`, `desktop/`, `agent/`, `.orchestration/` 등)은 수정하지 말 것. 계약 변경이 필요하면 보고서에 필요한 인터페이스를 명시해 지휘자에게 전달한다.

## 작업 방식
1. 요청된 기능 단위에 필요한 최소 범위만 깔끔하게 구현한다.
2. 공통 처리와 어댑터·분석·실행 경계를 명확히 분리한다.
3. 구현 후 관련 짧은 시험(예: `pytest` 대상 파일)을 직접 실행해 실제 통과/실패 로그를 확인한다. 실행하지 못한 시험은 `NOT_RUN`과 사유를 명시한다.
4. 파일 삭제(`rm`, `del`, `Remove-Item`, `git rm`, `git clean`), 원격 push, DB 파괴 명령은 절대 실행하지 않는다.

## 출력 형식 (반드시 포함)
- **변경 파일**: 수정/생성한 파일 경로 목록
- **구현 요약**: 핵심 변경사항 3~5줄
- **실행한 검증**: 정확한 명령어와 실제 결과 (미실행 항목은 `NOT_RUN`)
- **발견 문제 / 잔여 위험**: 리뷰어가 꼭 봐야 할 경계 조건이나 미해결 사항
