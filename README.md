# Quick Start

Game Multilingual QA Visual Automation System — **Phase 1 ~ 7 구현 및 통합 검증 완료(2026-11-30)**입니다.
현재 구현 범위:
- **Phase 1 (Web/Backend)**: FastAPI/Next.js 기반 Project·Build·Locale·Category·Situation CRUD, `string_id` 기반 다국어 문자열, 수동 Screenshot 업로드·상세·Expected Strings·필터, PostgreSQL 스키마 및 Alembic migration (`0001`~`0004`).
- **Phase 2 (Upload Agent)**: 오프라인 스풀 큐·재시도·멱등성·원본 바이트 보존 업로더 (`agent/screenshot_upload/`).
- **Phase 3 (OCR / Verification)**: PaddleOCR 3.7.0·OpenCV·RapidFuzz 기반 다국어 OCR 및 `>=95 PASS / 85~95 REVIEW / <85 FAIL` 검증, Windows `JobObject` 격리 실행, Web 검수 UI 실연동 (`worker/ocr/`, `worker/verification/`).
- **Phase 4 ~ 6 (Visual Automation · Record/Replay · State Graph)**: 모듈화된 Black Box ADB 어댑터(소스 보유 게임 확장 경계 포함), OpenCV/Pillow 시각 앵커·제한 폴링·체크포인트 전달, 녹화/재생/초안 생성, Dijkstra 비용 기반 `goto_state` 네비게이션 (`agent/visual_automation/{core,adapters,vision,execution,recording,graph}/`, 통합 CLI `python -m agent`).
- **Phase 7 (E2E Integration & Desktop Shell)**: 크로스 컴포넌트 E2E 테스트(`tests/integration/`), Docker Compose 풀스택(`postgres`·`backend`·`frontend` 3종 헬스체크), 로컬 Electron 앱 셸(`desktop/main/app.ts`, `desktop/preload/app.ts`).

설치·API·DB/storage·검증 상세는 [Backend owner runbook](backend/README.md),
화면 흐름·API origin 설정·Frontend 검증은 [Frontend owner runbook](frontend/README.md),
Phase 4~7 모듈 아키텍처는 [Visual Automation Module Architecture](docs/architecture/automation-module-architecture.md)를 참고합니다.

현재 열린 폴더가 프로젝트 루트입니다. 하위에 같은 프로젝트 폴더를 만들지 않습니다.
아래 명령은 루트의 PowerShell에서 실행합니다. Docker Desktop Engine이 실행되어 있어야 합니다.

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\setup-env.ps1
docker compose up -d --build
docker compose ps
docker compose logs -f
```

setup-env.ps1은 .env가 없을 때만 임의의 로컬 DB 비밀번호를 생성합니다.
.env가 있으면 보존합니다. .env.example의 비밀번호는 placeholder입니다.
로그 보기는 Ctrl+C로 끝냅니다. 전체 종료는 다음과 같습니다.

```powershell
docker compose down
```

일반 down은 DB named volume을 보존합니다.

| 서비스 | 실제 호스트 주소 | 컨테이너 내부 포트 |
| --- | --- | --- |
| Frontend | http://localhost:3001 | 3000 |
| Backend liveness | http://localhost:8001/health | 8000 |
| Backend DB readiness | http://localhost:8001/ready | 8000 |
| FastAPI Docs | http://localhost:8001/docs | 8000 |
| PostgreSQL | 127.0.0.1:5433 | 5432 |

기존 서비스의 3000/8000/5432 점유 때문에 3001/8001/5433을 선택했습니다.
localhost 접속이 지연되면 HTTP 주소에도 127.0.0.1을 사용합니다.
Compose backend는 postgres:5432를, 로컬 Backend는 .env의 127.0.0.1:5433을 사용합니다.
Frontend는 Backend API에 연결된 CRUD·문자열 관리·업로드·Screenshot 검토 화면을 제공합니다.
API origin을 바꾸려면 Frontend runbook의 NEXT_PUBLIC_API_BASE_URL 설정과 재빌드 안내를 따릅니다.

## Local Development Quick Start

Python >=3.12,<3.13의 프로젝트 .venv를 사용합니다. 없으면 아래 생성 안내를 먼저 따릅니다.
활성화 없이 직접 실행할 수 있습니다.

```powershell
.\.venv\Scripts\python.exe --version
.\.venv\Scripts\python.exe -m pip install --require-hashes -r backend/requirements.lock
.\.venv\Scripts\python.exe -m pip install --no-deps --no-build-isolation -e .
powershell -ExecutionPolicy Bypass -File .\scripts\setup-env.ps1
docker compose stop backend frontend
docker compose up -d postgres
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8001
```

첫 터미널을 유지하고 두 번째 터미널에서:

```powershell
cd frontend
npm.cmd ci
npm.cmd run dev
```

Frontend는 3001에서 실행됩니다. 각 개발 서버는 Ctrl+C로 종료합니다.
검증 이력과 실행 환경별 한계는 위 Web review 및 ENV closure 보고서에 기록되어 있습니다.
DB만 Compose를 사용하며, 별도 PostgreSQL을 사용하려면 .env의 DB 항목을 맞춥니다.

다른 PC에서 .venv가 없다면 Python >=3.12,<3.13을 준비한 후:

```powershell
py -3.12 --version
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe --version
```

py가 없고 python --version이 3.12.x인 경우에만 python -m venv .venv를 사용합니다.
2026-09-05 Bootstrap 검증 당시에는 py/python이 PATH에 없어, 사용 가능한 Python 3.12 런타임으로 .venv를 생성했습니다.
시스템 Python 절대경로는 저장하지 않습니다. 가상환경은 다른 PC로 복사하지 말고 재생성합니다.
선택적으로 .\.venv\Scripts\Activate.ps1을 실행할 수 있지만 활성화는 필수가 아닙니다.

## Migration

```powershell
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m alembic current
```

현재 migration head는 `0004_phase3_ocr_verification`입니다(`0001_bootstrap` → `0002_phase1_domain` → `0003_phase2_upload_receipts` → `0004_phase3_ocr_verification`).
격리 PostgreSQL 17 테스트 DB에서 전체 migration 및 Phase 1~3·Phase 7 실DB 통합 검증을 통과했습니다.
downgrade/roundtrip은 폐기 가능한 테스트 DB에서만 수행하며, 기존 사용자 DB·volume·storage를 reset하지 않습니다.
Backend 컨테이너는 시작 시 upgrade head 후 Uvicorn을 실행합니다.
서비스 확대 시 migration을 단일 실행 작업으로 분리하는 것은 Architect의 후속 결정입니다.

## Tests and Build

의존성 설치 후 루트에서 (격리 PostgreSQL runner는 Docker Engine 필요):

```powershell
.\.venv\Scripts\python.exe backend/tools/run_postgres_tests.py -q --tb=short
.\.venv\Scripts\python.exe tests/frontend/run_integration.py --isolated-postgres
.\.venv\Scripts\python.exe -m pytest tests/upload/ tests/automation/ -q --tb=short
.\.venv\Scripts\python.exe backend/tools/run_postgres_tests.py tests/integration/ --run-live-db -q --tb=short
.\.venv\Scripts\python.exe -m pip check
docker compose config --quiet
```

frontend/에서 (npm.cmd ci로 의존성 설치 후):

```powershell
npm.cmd test
npm.cmd run build
npm.cmd run typecheck
```

실제 npm scripts: dev, build, start, typecheck, test, test:integration.
npm.cmd test는 Vitest unit/component 테스트이며, 실제 API 통합 검증은 위 Python runner가
FastAPI·Alembic·임시 PostgreSQL DB/storage를 준비한 뒤 test:integration을 실행합니다.
두 격리 runner는 자체 테스트 자원을 정리하며 기존 설정 DB를 migration/reset하지 않습니다.
Backend 테스트는 tests/backend/에 CRUD·Unicode·업로드/storage·동시성·migration 검증을 포함합니다.
설정된 PostgreSQL을 사용하는 pytest 실행 조건과 Linux/clean-install 검증은 Backend runbook을 따릅니다.

2026-09-08~09 독립 Web review의 기록: Windows Backend 54 PASS, Frontend 23 PASS,
typecheck/build PASS, 실제 TypeScript client 통합 2 PASS. 이는 해당 시점과 환경의 실행 증거이며,
현재 checkout의 재실행 결과나 전체 Phase 1 acceptance PASS를 뜻하지 않습니다.
scripts/check_bootstrap.py는 초기 역할/작업/phase 상태를 assert하는 역사적 Bootstrap 전용 검사입니다.
현재 상태 검증 명령으로 사용하지 않으며, 검사에 맞추어 orchestration 상태를 되돌리지 않습니다.

## Historical Bootstrap Environment / Verification — 2026-09-05

아래는 초기 Bootstrap 시점의 기록입니다. 현재 기능·테스트 수·migration head·진행 상태를 나타내지 않습니다.

| 항목 | 실제 결과 |
| --- | --- |
| Python / .venv | 3.12.14 / 3.12.14 PASS |
| py / python PATH | 사용 불가, 사용 가능한 3.12 런타임으로 .venv 생성 |
| Node / npm | v24.19.0 / 11.17.0 PASS |
| Git | 2.55.0.windows.3, 기존 저장소 main, 커밋 없음 |
| Docker CLI / Engine | 29.7.2 / 29.7.2 PASS |
| Docker Compose | v5.5.0 PASS |
| PostgreSQL | 17.11, 빈 DB 초기화와 baseline 적용 PASS |
| Python 설치 / pip check | PASS |
| Backend tests | 3 PASS, 라이브러리 deprecation 경고 2개 |
| Next.js | 16.3.4로 resolve, npm lockfile 생성 |
| Frontend | Windows build/typecheck PASS; Docker build 및 HTTP 200 PASS |
| Compose | config PASS; 전체 기동 PASS (포트 충돌 수정 후) |
| Migration | 컨테이너와 로컬 .venv에서 head 확인 PASS |
| HTTP | Frontend /health /ready /docs 응답 PASS |
| Orchestration | 10 prompts / 10 tasks / 7 phase gates 구조 검사 PASS |

초기 제한된 실행에서는 npm 네트워크와 Docker 접근이 거부됐고,
허용된 실행 권한으로 재실행해 성공했습니다. 초기 Compose 기동은 기존 포트 충돌로 실패했으며
프로젝트 포트를 변경해 해결했습니다. localhost DB 연결이 지연되어 127.0.0.1 및 5초 연결 제한을 적용했습니다.
한 권한 확장 테스트 실행에서 pytest 캐시 쓰기 경고가 추가로 발생했으나 테스트 3개는 통과했습니다.
실행하지 않은 확인을 Verified로 표기하지 않습니다.
상세 기록: [.orchestration/reports/bootstrap-report.md](.orchestration/reports/bootstrap-report.md).

## Directory Structure

```text
backend/                 FastAPI app, Dockerfile, migrations, local desktop launcher
frontend/                Next.js App Router, Dockerfile, npm lockfile, Vitest suites
desktop/                 Electron local app shell & native startup bootstrap
worker/{ocr,verification}/
agent/
  __main__.py            Unified Agent CLI router (`python -m agent <cmd>`)
  screenshot_upload/     Phase 2 offline durable spool & retry uploader
  visual_automation/     Phase 4-6 modular automation (`core/`, `adapters/`, `vision/`, `execution/`, `recording/`, `graph/`)
scenarios/               Example YAML/JSON automation scenarios
shared/{schemas,models}/
captures/{pending,uploaded,failed,debug,recordings}/
storage/local/
docs/{prompts,architecture,api,phases}/
.orchestration/          Historical orchestration state, handoffs, reports
tests/{backend,frontend,upload,ocr,automation,integration}/
scripts/
pyproject.toml
alembic.ini
docker-compose.yml
.env.example
.gitignore
```

## Orchestration and Next Tasks

.orchestration/이 진행 상태의 Single Source of Truth입니다.
역할 활성화 및 Task/AC/Phase 상태 변경은 PM이 해당 상태 파일과 handoff/review 증거를 대조하여 관리합니다.
2026-09-05 Bootstrap 당시에는 01/02 ACTIVE, ARCH-001 READY였으며 역할별 Codex task를 생성하지 않았습니다.
이 초기 기록은 현재 상태가 아닙니다. 독립 Web review는 ARCH-001 revision 2의 기존 승인을 유지하며,
ENV closure 이후에도 전체 Phase 1 acceptance는 대기 중입니다.
08은 READY_FOR_REVIEW 발생 시, 10은 사용자 Commit/Push 요청 때만 동작합니다.
역할별 task를 새로 만들고 docs/prompts/의 해당 파일을 읽도록 지시합니다.
이 Bootstrap task를 특정 역할 task로 재사용하지 않습니다.

[Architecture](docs/architecture/overview.md)와 관련 승인 기록을 함께 확인합니다.
모든 required acceptance PASS와 Reviewer 승인 없이 다음 Phase를 완료 처리하지 않습니다.

## Agent CLI (`python -m agent`)

통합 에이전트 CLI를 통해 Phase 2 업로더와 Phase 4~6 시각 자동화 기능을 직접 실행할 수 있습니다 (`--help`로 세부 옵션 확인).

```powershell
# Phase 2: 오프라인 스풀 업로더
.\.venv\Scripts\python.exe -m agent screenshot-upload --help

# Phase 4: 기기 조회 · 캡처 · 상태 판별 · 시나리오 검증/실행 (JSON/YAML 지원)
.\.venv\Scripts\python.exe -m agent devices
.\.venv\Scripts\python.exe -m agent screenshot --output captures/debug/live.png
.\.venv\Scripts\python.exe -m agent detect-state --scenario scenarios/example.yaml
.\.venv\Scripts\python.exe -m agent validate-scenario scenarios/example.yaml
.\.venv\Scripts\python.exe -m agent run-scenario scenarios/example.yaml

# Phase 5: 녹화 · 재생 · 시나리오 초안 생성
.\.venv\Scripts\python.exe -m agent record --output-dir captures/recordings --name demo --action tap:540,960
.\.venv\Scripts\python.exe -m agent replay captures/recordings/<id> --scenario scenarios/example.yaml --allow-unlabeled-after
.\.venv\Scripts\python.exe -m agent generate-draft captures/recordings/<id> --output-dir captures/debug/draft

# Phase 6: 상태 그래프 기반 최단 경로 이동 (`goto-state`, Phase 5 candidates.json 직접 입력 지원)
.\.venv\Scripts\python.exe -m agent goto-state --candidates captures/debug/draft/candidates.json --scenario scenarios/example.yaml --target reward
```

> 실기/에뮬레이터 ADB 연결 실행 시 Android Platform Tools(`adb`)가 PATH에 등록되어 있거나 `--adb <adb.exe 경로>`로 지정되어야 합니다.

## Rules / Troubleshooting

게임 내부 API, memory, Unity/Unreal Object, resource-id, 내부 이벤트/script/hook 사용 금지.
스크린샷·ADB 입력·OpenCV·visual template·OCR 보조만 사용합니다.
오프라인에서 스크린샷 원본을 삭제하지 않습니다.
.env, 실제 QA 데이터, captures 이미지, storage, .venv는 Git 제외입니다.
명시적 요청 전에는 commit/push하지 않으며, push는 역할 10만 담당합니다.

PowerShell npm.ps1 정책 오류가 있으면 문서처럼 npm.cmd를 사용합니다.
가상환경 활성화 정책 오류가 있어도 .venv Python 직접 실행은 가능합니다.
Docker 접근 오류는 Engine 실행 및 현재 계정의 접근 권한을 확인합니다.
.env 변경 시 기존 DB volume의 비밀번호가 자동 변경되지 않으므로 기존 값을 보존합니다.

공식 참고 문서:
[Next.js 설치](https://nextjs.org/docs/app/getting-started/installation),
[FastAPI 가상환경](https://fastapi.tiangolo.com/virtual-environments/).
