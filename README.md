# Game Multilingual QA Visual Automation System

Android · iOS 실기기 화면을 Black Box 방식(ADB · scrcpy · go-ios/WDA · OpenCV/Pillow · OCR)으로 실시간 모니터링·녹화·자동 비교하고, 다국어 문자열과 스크린샷 OCR 검수까지 한곳에서 수행하는 게임 QA 자동화 워크스페이스입니다.

> **처음 사용하시나요?** 비개발자 QA 담당자를 위한 단계별 화면 안내 · Android/iOS 실기기 연결 · 교차 기기 실행 매뉴얼은 **[사용자 퀵스타트 가이드 (docs/USER-QUICKSTART.md)](docs/USER-QUICKSTART.md)**를 먼저 보세요.

---

## 1-Click Quick Start (Windows 로컬 실행)

Docker나 PostgreSQL 설정 없이도 프로젝트 루트의 배치 파일 더블클릭으로 바로 시작할 수 있습니다.

| 실행 파일 | 추천 용도 | 동작 요약 |
| --- | --- | --- |
| **`QA-Live-Web.bat`** | **즉시 라이브 QA (추천)** | Docker/DB 없이 백엔드(`--no-worker`) + 웹을 기동하고 브라우저로 `#/live` 자동 오픈 |
| **`QA-iOS-Tunnel-Admin.bat`** | **iOS 17+/26+ 보안 터널** | Windows UAC 관리자 승격으로 `go-ios` Wintun 터널 창 실행 (Apple Devices 앱 실행 필요) |
| **`QA-Visual-Automation.bat`** | **올인원 데스크톱 앱** | Electron이 DB + 백엔드 + 웹 라이프사이클을 자동 관리 (창 닫으면 전체 종료) |
| **`QA-Demo-Game.bat`** | **연습용 데모 게임** | 로컬 샘플 게임(`http://127.0.0.1:4173`) 기동 |

PowerShell로 세부 옵션을 지정해 실행할 수도 있습니다([scripts/start-app.ps1](scripts/start-app.ps1)):

```powershell
.\scripts\start-app.ps1 -WebOnly -NoDb                  # DB 없이 브라우저 라이브 QA 바로 실행
.\scripts\start-app.ps1 -WebOnly -NoDb -StartIosTunnel  # iOS 관리자 터널 창도 함께 열기
.\scripts\start-app.ps1 -WebOnly                        # Docker DB 연결 시도 → 꺼져 있으면 자동 독립 모드 폴백
.\scripts\start-app.ps1 -DryRun                         # 서버를 띄우지 않고 ADB/scrcpy/iOS 사전 점검만 실행
```

### 실기기 스트림 · iOS 도구 준비 (선택 · 최초 1회)

```powershell
# Android 15~24fps 실시간 H.264 스트림 (scrcpy-server v3.1, SHA-256 검증)
powershell -ExecutionPolicy Bypass -File .\scripts\prepare-scrcpy.ps1

# Windows iOS 17+/26+ 지원 (go-ios + wintun.dll)
powershell -ExecutionPolicy Bypass -File .\scripts\prepare-go-ios.ps1
```

---

## 주요 기능 현황

- **실기기 멀티 QA & 실시간 스트리밍 (`#/live`)**
  - **4단계 흐름**: `기기 연결 → 녹화 → 실행 → 결과`, 지금 할 단계가 자동으로 열림 + DB 미연결 시 로컬 독립 모드 안내.
  - **멀티 기기 라이브 월 & Stage 2 실시간 스트림**: 단일 WebSocket으로 Android(`scrcpy` H.264 WebCodecs) + iOS(`WDA` MJPEG) N대 동시 스트리밍, 타일 클릭 시 실시간 Focus 조작으로 연속 전환.
  - **인터랙티브 매크로 녹화 & 원클릭 배치 연결**: 실시간 스트림 위 클릭(탭)·드래그(스와이프) 녹화 → `ui_scale_mode` 지정 `.yaml` 내보내기 → 단일 실행 또는 전체 연결 기기 병렬 배치 자동 선택.
  - **멀티 기기 병렬 배치 실행**: `/api/v1/qa-runs/jobs/multi` 기반 Android+iOS 동시 실행, 기기별 SSE 진행률 레인, OCR 동시성 세마포어 제어.
- **교차 기기 화면비 자동 적응 (Cross-Device Phase 1~3)**
  - `reference_resolution` + `ui_scale_mode`(`stretch` / `expand` / `shrink` / `match_width` / `match_height` / `letterbox`) 기반 멀티스케일 매칭 및 ROI 자동 확장.
  - **Find-then-Tap (`tap_target`)**: 버튼 시각/OCR 타깃을 먼저 탐색해 정중앙을 탭하고 실패 시 스케일 좌표로 폴백(가장자리 클램프·저텍스처 자동 가드).
  - **화면비 불일치 보호 & 기준선 격리**: `CROSS_DEVICE_UNVERIFIED` 오탐 방지(OCR 검증 유지) + 플랫폼·화면비 버킷/호환 비율 우선 기준선 매칭 및 고정(Pin)/승격(Promote).
- **시나리오 편집기 & 환경 진단 (`#/scenarios`, `#/diagnostics`)**
  - YAML/JSON 편집, `expected_orientation` · `ui_scale_mode` · `ignore_regions` · `dismiss_popups` 간편 빌더, 미저장 이탈 방지(`beforeunload`), ADB · scrcpy · iOS(go-ios/WDA) · 저장소 진단.
- **다국어 문자열 · OCR 검수 · 스풀 업로더 (Phase 1~7, DB 연동)**
  - Project/Build/Locale/Category/Situation CRUD, `string_id` 다국어 문자열 CSV/XLSX/JSON Import/Export, PaddleOCR 3.7.0·RapidFuzz 기반 자동 검증(`>=95 PASS / 85~95 REVIEW / <85 FAIL`), 오프라인 스풀 업로더(`agent/screenshot_upload/`), 오프라인 HTML 리포트, Electron 로컬 셸.

세부 운영 문서는 아래 Runbook을 참고하세요:
- [사용자 퀵스타트 가이드 (QA 담당자용)](docs/USER-QUICKSTART.md)
- [Backend owner runbook](backend/README.md)
- [Frontend owner runbook](frontend/README.md)
- [Visual Automation Module Architecture](docs/architecture/automation-module-architecture.md)

---

## Docker Compose Full Stack (DB · OCR 포함 전체 기동)

Docker Desktop Engine이 실행 중일 때 프로젝트 루트 PowerShell에서 실행합니다.

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\setup-env.ps1
docker compose up -d --build
docker compose ps
docker compose logs -f
```

`setup-env.ps1`은 `.env`가 없을 때만 임의의 로컬 DB 비밀번호를 생성하며, 기존 `.env`는 보존합니다. 전체 종료는 `docker compose down`입니다(named volume 보존).

| 서비스 | 호스트 주소 | 컨테이너 내부 포트 |
| --- | --- | --- |
| Frontend | http://127.0.0.1:3001 | 3000 |
| Backend liveness | http://127.0.0.1:8001/health | 8000 |
| Backend DB readiness | http://127.0.0.1:8001/ready | 8000 |
| FastAPI Docs | http://127.0.0.1:8001/docs | 8000 |
| PostgreSQL | 127.0.0.1:5433 | 5432 |

---

## Local Development Setup (`.venv` + Frontend)

Python `>=3.12,<3.13` 가상환경(`.venv`)과 Node.js를 사용합니다.

```powershell
# 1. 가상환경 생성 (최초 1회)
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --require-hashes -r backend/requirements.lock
.\.venv\Scripts\python.exe -m pip install --no-deps --no-build-isolation -e .

# 2. .env 생성 및 (선택) PostgreSQL 기동
powershell -ExecutionPolicy Bypass -File .\scripts\setup-env.ps1
docker compose up -d postgres
.\.venv\Scripts\python.exe -m alembic upgrade head

# 3. Backend 실행
.\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8001
```

두 번째 터미널에서 Frontend 개발 서버를 실행합니다:

```powershell
cd frontend
npm.cmd ci
$env:NEXT_PUBLIC_API_BASE_URL = "http://127.0.0.1:8001"
npm.cmd run dev -- -H 127.0.0.1 -p 3001
```

---

## Migration

```powershell
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m alembic current
```

현재 Alembic migration head는 `0005_project_profiles`입니다 (`0001_bootstrap` → `0002_phase1_domain` → `0003_phase2_upload_receipts` → `0004_phase3_ocr_verification` → `0005_project_profiles`). downgrade/roundtrip은 폐기 가능한 테스트 DB에서만 수행합니다.

---

## Tests and Build

```powershell
# Backend · Automation 단위/API 테스트 (DB 불필요 스위트)
.\.venv\Scripts\python.exe -m pytest --basetemp=".pytest_cache/tmp_verify" tests/automation/ tests/backend/test_cross_device_qa_and_recorder.py tests/backend/test_devices_api.py tests/backend/test_device_stream.py tests/backend/test_qa_job_manager.py tests/backend/test_scenarios_api.py tests/backend/test_recordings_api.py

# OpenAPI 스냅샷 일치 확인 & 의존성 체크
.\.venv\Scripts\python.exe backend/tools/export_openapi.py --check
.\.venv\Scripts\python.exe -m pip check

# 격리 PostgreSQL 17 통합 테스트 (Docker Engine 필요)
.\.venv\Scripts\python.exe backend/tools/run_postgres_tests.py -q --tb=short
.\.venv\Scripts\python.exe tests/frontend/run_integration.py --isolated-postgres
```

Frontend (`frontend/` 디렉터리):

```powershell
npm.cmd run typecheck
npm.cmd test
npm.cmd run build
```

데스크톱 올인원 번들 스테이징 점검 (`scripts/build-desktop-bundle.ps1`):

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\build-desktop-bundle.ps1 -DryRun -IncludeScrcpy -IncludeGoIos
```

---

## Agent CLI (`python -m agent`)

```powershell
# 오프라인 스풀 업로더
.\.venv\Scripts\python.exe -m agent screenshot-upload --help

# 기기 조회 · 캡처 · 상태 판별 · 시나리오 검증/실행 (YAML/JSON)
.\.venv\Scripts\python.exe -m agent devices
.\.venv\Scripts\python.exe -m agent screenshot --output captures/debug/live.png
.\.venv\Scripts\python.exe -m agent detect-state --scenario scenarios/example.yaml
.\.venv\Scripts\python.exe -m agent validate-scenario scenarios/example.yaml
.\.venv\Scripts\python.exe -m agent run-scenario scenarios/example.yaml

# 녹화 · 재생 · 초안 생성 · 상태 그래프 경로 탐색
.\.venv\Scripts\python.exe -m agent record --output-dir captures/recordings --name demo --action tap:540,960
.\.venv\Scripts\python.exe -m agent replay captures/recordings/<id> --scenario scenarios/example.yaml --allow-unlabeled-after
.\.venv\Scripts\python.exe -m agent generate-draft captures/recordings/<id> --output-dir captures/debug/draft
.\.venv\Scripts\python.exe -m agent goto-state --candidates captures/debug/draft/candidates.json --scenario scenarios/example.yaml --target reward
```

---

## Directory Structure

```text
QA-Live-Web.bat              1-click zero-Docker Live QA browser launcher
QA-iOS-Tunnel-Admin.bat      1-click Windows UAC iOS 17+/26+ Wintun tunnel launcher
QA-Visual-Automation.bat     1-click managed Electron desktop launcher
QA-Demo-Game.bat             Local Star Tap demo game server launcher
backend/                     FastAPI app, OpenAPI snapshot, Alembic migrations (0001..0005), local launcher
frontend/                    Next.js App Router UI, Vitest suites, standalone build
desktop/                     Electron app shell, runtime supervisor, runtime tool resources (scrcpy, go-ios)
worker/{ocr,verification}/   PaddleOCR / verification isolated worker
agent/
  __main__.py                Unified Agent CLI (`python -m agent <cmd>`)
  screenshot_upload/         Offline durable spool & retry uploader
  visual_automation/         Black-box adapters, scale-aware vision, Find-then-Tap runner, recorder, state graph
scenarios/                   YAML/JSON automation scenarios & templates
docs/
  USER-QUICKSTART.md         QA user quickstart & Android/iOS troubleshooting guide
  {architecture,api,phases}/ Technical specs & runbooks
scripts/                     start-app.ps1, setup-env.ps1, prepare-scrcpy.ps1, prepare-go-ios.ps1, build-desktop-bundle.ps1
tests/                       backend, frontend, upload, ocr, automation, integration test suites
```

---

## Rules / Guardrails

- **Black Box 원칙**: 게임 내부 API, 메모리, Unity/Unreal Object, resource-id, 내부 훅/스크립트 주입을 사용하지 않으며 스크린샷 · OS 입력(ADB/WDA) · 시각 매칭 · OCR만 사용합니다.
- **보안·데이터 보호**: `.env`, 실제 QA 데이터, `captures/`, `storage/`, `.venv/`, 다운로드된 바이너리(`desktop/resources/{scrcpy,go-ios}/`, `devimages/`)는 Git 제외 대상입니다.
- **PowerShell 팁**: 실행 정책으로 `npm.ps1` 오류가 나면 `npm.cmd`를 사용하고, 가상환경은 활성화 없이 `.\.venv\Scripts\python.exe`로 직접 실행할 수 있습니다.
- **역사적 기록**: 초기 Bootstrap 환경 검증 기록은 [.orchestration/reports/bootstrap-report.md](.orchestration/reports/bootstrap-report.md)에 보존되어 있으며, `scripts/check_bootstrap.py`는 초기 Bootstrap 전용 검사입니다.
