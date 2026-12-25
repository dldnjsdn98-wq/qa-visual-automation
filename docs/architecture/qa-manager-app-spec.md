# Live QA Manager App & ROI Diff Architecture Spec

작성일: 2026-11-30  
목표: 유저가 데스크톱/웹 프로그램에서 **실시간 연결 기기·앱 화면을 보며 직접 ROI 영역을 지정해 시나리오를 구성·실행하고, 기존(Baseline) 대비 UI 시각 변화와 ROI 데이터(텍스트/수치) 변경을 자동 보고**받을 수 있는 통합 관리 프로그램 구축.

## 1. 모듈 구성

### Module 1 — Live Device & App Control (`backend/app/services/device_manager.py`, `backend/app/api/v1/devices.py`)
- 기존 `agent.visual_automation.adapters.AdbBlackBoxAdapter` 재사용 + `adb.exe` 자동 탐색(PATH 및 WinGet `Google.PlatformTools`).
- Black Box 규칙 유지(`shell=False`, allowlist 명령, 패키지명 정규식 검증, 게임 내부 API/메모리 금지).
- API:
  - `GET /api/v1/devices` — 연결된 ADB 기기 목록 + `adb_available` 상태
  - `GET /api/v1/devices/{serial}/screen` — 실시간 스크린샷 PNG (`image/png`, `X-Screen-Width`, `X-Screen-Height`, `Cache-Control: no-store`)
  - `GET /api/v1/devices/{serial}/packages` — 설치된 서드파티 앱 패키지 목록(`pm list packages -3`) + 현재 포그라운드 앱 패키지
  - `POST /api/v1/devices/{serial}/launch` — `{package_name, action: "start" | "stop"}` 앱 시작/강제 종료
  - `POST /api/v1/devices/{serial}/install-apk` — `{apk_path}` (`demo_game/` 또는 `storage/` 내부의 검증된 `.apk`만 허용)
  - `POST /api/v1/devices/{serial}/input` — `{kind: "tap" | "swipe" | "keyevent", ...}` 원격 테스트 입력

### Module 2 — ROI Visual & Data Diff Engine (`agent/visual_automation/vision/diff.py` + `core/models.py` + `execution/scenario_loader.py`)
- **시나리오 스키마 확장 (하위 호환 100%)**: 각 `ScenarioStep`에 선택 필드 `watch_regions: tuple[WatchRegionSpec, ...] = ()` 추가.
  - `WatchRegionSpec`: `name`, `region: Region(x, y, width, height)`, `check_visual: bool = True`, `visual_threshold: float = 0.98`, `check_ocr: bool = True`, `expected_text: str | None = None`, `expect_change: bool = False`.
- **시각 비교 (`compute_visual_diff`)**:
  - 전체 화면 또는 ROI 크롭 영역의 정규화 유사도(`0.0~1.0`), 변경 픽셀 비율(`changed_pixel_ratio`), 변경 영역 강조 디프 PNG(`diff_png_bytes`) 생성(순수 Pillow 기반, 추가 의존성 없음).
- **데이터 변경 비교 (`compare_roi_data`)**:
  - ROI별 OCR 텍스트/숫자 추출 결과에 대해 `baseline_text` vs `current_text` (및 선택적 `expected_text`) 비교 → `status`: `UNCHANGED` / `DATA_CHANGED` / `UI_CHANGED` / `REGRESSION` / `EXPECTED_CHANGE`.

### Module 3 — Scenario Execution, Baseline & Diff Report (`backend/app/services/qa_runner.py`, `backend/app/api/v1/qa_runs.py`)
- 저장 위치: `storage/qa_runs/<run_id>/` (기존 DB 테이블·Phase 2 스풀과 완전 분리).
- API:
  - `POST /api/v1/qa-runs/execute` — `{serial, scenario_filename, package_name?, mode: "baseline" | "compare", baseline_run_id?, run_ocr: true, ocr_language: "ko"}`
    - 앱 실행(선택) → 시나리오 스텝 실행(Phase 4 `ScenarioRunner`) → 스텝별 캡처 + `watch_regions` 시각 비교 및 실 OCR(`windows-venv` PaddleOCR subprocess 재사용, 미가용 시 graceful fallback 기록) → Baseline 저장 또는 Diff 리포트 생성.
  - `GET /api/v1/qa-runs` — 실행 이력 및 시나리오별 최신 Baseline 목록.
  - `GET /api/v1/qa-runs/{run_id}` — 스텝별/ROI별 상세 변경 보고서("기존과 달라진 점").
  - `GET /api/v1/qa-runs/{run_id}/artifacts/{filename}` — 캡처/기준선/디프 히트맵 PNG 서빙.
  - `POST /api/v1/scenarios/crop-template` — 라이브 화면 캡처에서 유저가 지정한 `{x, y, width, height}`를 크롭해 `scenarios/templates/<name>.png`로 저장.

### Module 4 — Live QA Manager UI (`frontend/components/live-manager.tsx`)
- 사이드바 최상단 영역에 **"라이브 QA"** (`live`) 탭 추가:
  1. **연결 기기·앱 관리 패널**: 연결된 기기 선택, 현재 실행 중인 앱 표시, 설치된 앱 목록, **APK 설치 / 앱 시작 / 앱 종료** 버튼.
  2. **실시간 기기 화면 뷰어 + 드래그 ROI 지정**:
     - 라이브 화면 자동 갱신(1s / 2s / 수동) + 클릭-투-탭 원격 조작 토글.
     - 화면 위 마우스 드래그로 ROI 박스 선택 → 정확한 픽셀 좌표 표시 → **"감시 영역(ROI)으로 시나리오에 추가"** / **"앵커 템플릿 크롭 저장"** 1클릭 연결.
  3. **원클릭 시나리오 실행 & 변경 보고서 ("기존과 달라진 점")**:
     - 시나리오·대상 앱 선택 → **"기준선(Baseline) 실행"** / **"기존과 비교 실행"** 버튼.
     - 스텝별 Baseline vs Current vs Diff 히트맵 나란히 비교 + **지정 ROI별 텍스트/수치 변경 표(`기존 값 → 현재 값`, 시각 유사도 %, 판정 배지)**.

### Module 5 — Offline Android APK for Casual Demo Game (`demo_game/android/`)
- 패키지명: `com.qavisual.startapquest` (`MainActivity`, WebView로 `file:///android_asset/www/index.html` 로드 — 완전 오프라인 동작).
- Docker 컨테이너(`demo_game/android/Dockerfile`)로 빌드해 `demo_game/android/build/star-tap-quest.apk` 생성 → `OPD2413`에 설치 후 QA Manager 프로그램에서 직접 실행·시나리오 검증.

## 2. 구현 현황 (2026-11-30)
- **Module 1 (Live Device & App Control)**: 구현 및 단위 테스트 완료 (`tests/backend/test_devices_api.py`).
- **Module 2 (ROI Visual & Data Diff Engine)**: 구현 및 단위 테스트 완료 (`tests/automation/test_visual_diff.py`).
- **Module 3 (Scenario Execution, Baseline & Diff Report)**: 구현 및 단위 테스트 완료 (`tests/backend/test_qa_runs_api.py`, `tests/backend/test_scenarios_api.py`), 반복 실행(`repeat_count`, `iterations`) 및 WebP 리플레이(`video_artifact`) 추가, `backend/openapi.json` 동기화 확인(`51` paths).
- **Module 4 (Live QA Manager UI + Macro Recording Studio)**: `frontend/components/live-manager.tsx` (`LiveManagerView`), `frontend/components/recording-studio.tsx` (`RecordingStudio`), `backend/app/api/v1/recordings.py`, `backend/app/services/recorder.py`, `frontend/components/workspace.tsx` (`live` 탭), `frontend/components/scenarios.tsx`, `frontend/app/globals.css`, `frontend/tests/live-manager.test.tsx`, `frontend/tests/scenarios.test.tsx`, `frontend/tests/api.test.ts` 구현 및 검증 완료:
  - `npm.cmd run typecheck`: PASS
  - `npm.cmd test`: 19 files, 601 tests PASS (`live-manager.test.tsx` 패키지 비동기 로드 대기 Race 수정 반영)
  - `npm.cmd run build`: 컴파일(`2.3s`)·TypeScript(`3.2s`)·정적 페이지 생성(`3/3`) PASS; `.next/standalone` trace 복사 단계에서 Windows 샌드박스 `EPERM: symlink` 제한으로 종료 코드 1 (비샌드박스 또는 Docker 환경 필요).
  - Python 검증 (`--basetemp=.pytest_cache/basetemp`): Live QA·Recording·Diff 5개 스위트 `65 passed`, 비DB Backend 스위트 `175 passed`, `tests/ocr/` `1189 passed, 4 skipped`, `tests/automation/`(Windows 샌드박스 `os.link` 2건 제외) `80 passed, 2 deselected`. (격리 Docker PG 스위트 및 비샌드박스 `os.link` 스풀 테스트는 샌드박스 Docker/하드링크 제한으로 이번 회차 `NOT_RUN`.)
- **Module 5 (`demo_game/android/`)**: 오프라인 WebView Android 앱 소스·Docker APK 빌드 구성(`demo_game/android/Dockerfile`, `build-apk.ps1`, `AndroidManifest.xml`, `MainActivity.java`) 및 산출물(`demo_game/android/build/star-tap-quest.apk`), 라이브 시나리오(`scenarios/apk_star_tap_live.yaml`) 구현 완료.
