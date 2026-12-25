# QA Visual Automation — 전체 상세 기획서 & 실제 구현분 감사 (v4 · UI/UX 심층 보강 최종판)

- **총괄 / 기획 / 감사**: Gemini 4 Neon (High) · **화면 / UI·UX 심층 보강**: Gemini 4 Carbon (High)
- **전담 구현**: Claude Opus 5.5 (`effortLevel: "high"`, 3분 타임아웃 방지 → **건당 90~150초 마이크로 WP**)
- **목표 제품**: Docker/개발환경 탈의존 **로컬 올인원 데스크톱 앱** + 다중 프로젝트 **iOS/AOS 게임·앱 QA 자동화**
- **마일스톤 순서**: `M5 마무리 + M5-Fix` → `M1` → `M2` → `M3` → `M4` (기준선 `M1-0` 포함 총 32 WP · 기능 WP 31건)

---

## Part 0. GitHub 오픈소스 채택 매트릭스 (허용적 라이선스 검증 완료)

강한 카피레프트(GPL/AGPL)는 올인원 번들에서 배제하고, **MIT / Apache-2.0 / BSD / PSF** 오픈소스만 채택합니다.

| 적용 구간 | 채택 GitHub 오픈소스 | 라이선스 | 역할 & 채택 사유 |
| --- | --- | --- | --- |
| **M3 · iOS 터널/USB/앱 제어** | [`danielpaulus/go-ios`](https://github.com/danielpaulus/go-ios) | **MIT** ✅ | `pymobiledevice3`(GPL-3.0) 대체. 단일 실행파일(`ios.exe`/`ios`)로 Windows/macOS iOS 17+ 터널, USB 조회, 포트 포워딩, WDA 실행, `.ipa` 설치/실행/종료 일괄 처리. |
| **M3 · iOS Black-Box 자동화** | [`appium/WebDriverAgent`](https://github.com/appium/WebDriverAgent) + [`openatx/facebook-wda`](https://github.com/openatx/facebook-wda) | **BSD-3-Clause / MIT** ✅ | iOS 17/18 W3C 포인터 액션·스크린샷·앱 제어 표준. Loopback(`127.0.0.1`) 강제 래퍼로 보안 유지. |
| **M2 · Android 고속 제어** | [`openatx/adbutils`](https://github.com/openatx/adbutils) | **MIT** ✅ | ADB TCP 소켓(`127.0.0.1:5037`) 직접 통신으로 캡처·폴링 3~5배 고속화 (`adb.exe` 폴백 유지). |
| **M2 · 다해상도 게임 비전** | 기설치 `opencv-contrib-python` + [`AirtestProject/Airtest`](https://github.com/AirtestProject/Airtest) 패턴 | **Apache-2.0** ✅ | 다중 스케일 템플릿 매칭 + AKAZE/ORB 특징점 매칭 폴백 + 제외 마스크 Diff만 경량 적용. |
| **M2+ · 고속 미러링 슬롯** | [`Genymobile/scrcpy`](https://github.com/Genymobile/scrcpy) *(확장 슬롯)* | **Apache-2.0** ✅ | M2는 `adbutils` 고속화로 우선 완료하고 Provider에 스트림 슬롯만 확보(추후 60fps 필요 시 플러그인 연결). |
| **M5 · 이식형 Python 번들** | [`astral-sh/python-build-standalone`](https://github.com/astral-sh/python-build-standalone) | **PSF / MPL-2.0(빌드)** ✅ | 비-이식성 venv(`PYTHON_VENV_NOTE`) 한계 근본 해결 → `resources/runtime/python/` 완전 이식형 Python 3.12 번들. |
| **M5 · 포터블 PostgreSQL** | [`theseus-rs/postgresql-binaries`](https://github.com/theseus-rs/postgresql-binaries) *(EDB zip 병행)* | **MIT / Apache-2.0 + PostgreSQL** ✅ | Windows/macOS/Linux 경량 PG 17 바이너리(SHA256 검증). |
| **M5 · 데스크톱 패키징** | [`electron-userland/electron-builder`](https://github.com/electron-userland/electron-builder) | **MIT** ✅ | Windows Portable/NSIS EXE + macOS `.dmg` + `THIRD_PARTY_NOTICES.txt` 자동 동봉. |
| **M4 · 문자열/리포트** | `openpyxl` + `jinja2` *(UX 참고: [`mobile-dev-inc/Maestro`](https://github.com/mobile-dev-inc/Maestro))* | **MIT / BSD-3-Clause** ✅ | `.xlsx` 입출력 + `autoescape=True` 단일 오프라인 HTML Diff 리포트. |

---

## Part A. 실제 구현분 적용성 감사 (총 9건: P0 4건 / P1 3건 / P2 2건)

| ID | 심각도 | 위치 | 발견된 문제 (실제 코드 근거) | 실제 영향 | 수정 방안 |
| --- | --- | --- | --- | --- | --- |
| **AUD-01** | **P0 치명** | [main.py](file:///C:/Dev/qa-visual-automation/backend/app/main.py#L22-L28) | CORS `allow_origins`가 `3001` 포트 고정, 반면 [runtime-supervisor.ts](file:///C:/Dev/qa-visual-automation/desktop/main/runtime-supervisor.ts#L151-L160)는 동적 포트 할당. | 3001 포트 충돌 시 **모든 API 요청 CORS 차단**. | `allow_origin_regex=r"^http://(localhost\|127\.0\.0\.1\|\[::1\]):[0-9]+$"` + `expose_headers`에 `X-Screen-Width`, `X-Screen-Height` 추가. |
| **AUD-02** | **P0 치명** | [scenarios.py](file:///C:/Dev/qa-visual-automation/backend/app/api/v1/scenarios.py#L56-L60), [recorder.py](file:///C:/Dev/qa-visual-automation/backend/app/services/recorder.py#L48-L55) | `qa_runner.py`만 `runtime_paths` 연동, **`scenarios.py`·`recorder.py`는 `REPO_ROOT` 하드코딩**. | Managed 올인원 모드에서 UI 저장·녹화 Export 후 실행 시 **404 / 쓰기 권한 오류**. | `runtime_paths.resolve_scenarios_root()` / `resolve_recordings_root()` 통일. |
| **AUD-08** | **P0 치명** | [pyproject.toml](file:///C:/Dev/qa-visual-automation/pyproject.toml#L10-L28) | `pyyaml`이 `dev` 의존성에만 있고 **런타임 `dependencies` 누락**. | 번들 Python에서 `scenarios.py`/`recorder.py` 실행 즉시 `ModuleNotFoundError: yaml`. | `pyyaml>=6,<7`을 `[project].dependencies`로 승격. |
| **AUD-09** | **P0 치명** | [electron-builder.json](file:///C:/Dev/qa-visual-automation/desktop/electron-builder.json#L23-L26) vs [runtime-supervisor.ts](file:///C:/Dev/qa-visual-automation/desktop/main/runtime-supervisor.ts#L121-L128) | `electron-builder.json`은 백엔드 소스를 `resources/backend/`에 배치하는데 `runtime-supervisor.ts`는 `backendCwd = resourcesRoot`로 실행. | **패키징 EXE 실행 시 `ModuleNotFoundError: backend.desktop` 100% 발생** + `alembic.ini` 못 찾음. | `packaged` 시 `backendCwd = join(resourcesRoot, "backend")`로 수정(`existsSync` 가드 포함) + `build-desktop-bundle.ps1`에 `-IncludePortablePython`, `-IncludeAdb`, `-IncludeGoIos`, `THIRD_PARTY_NOTICES.txt` 옵션 추가. |
| **AUD-03** | **P1 중요** | [device_manager.py](file:///C:/Dev/qa-visual-automation/backend/app/services/device_manager.py#L35-L52), [L185-L208](file:///C:/Dev/qa-visual-automation/backend/app/services/device_manager.py#L185-L208) | `resolve_adb_executable()`가 번들/app_data 경로 미탐색 + `validate_apk_path()`가 `REPO_ROOT`만 허용. | 번들 ADB 미인식 + `%LOCALAPPDATA%` 하위 APK 설치 거부(400). | `runtime_paths.resolve_adb_path()` 추가, `resolve_storage_root().parent`·`default_app_data_dir()/apps` 허용. |
| **AUD-04** | **P1 중요** | [runtime_paths.py](file:///C:/Dev/qa-visual-automation/backend/app/runtime_paths.py#L111-L128), [all_in_one.py](file:///C:/Dev/qa-visual-automation/backend/desktop/all_in_one.py#L147) | `QA_MANAGED_RUNTIME=1` 단독 실행 시 PG는 `%LOCALAPPDATA%`, 스토리지/시나리오는 `REPO_ROOT`로 분리. | 데이터 경로 스플릿 브레인. | `is_managed_app_mode(e)` 기준으로 `_data_root_or_repo()` 통일 + `all_in_one.py`가 managed 모드 시 `QA_APP_DATA_DIR` 항상 자식 env 주입. |
| **AUD-05** | **P1 중요** | [local_launcher.py](file:///C:/Dev/qa-visual-automation/backend/desktop/local_launcher.py#L105-L143), [qa_runner.py](file:///C:/Dev/qa-visual-automation/backend/app/services/qa_runner.py#L53-L54) | `--no-worker`/macOS에서 등록 OCR 프로파일 부재 시 API 전체 기동 실패 + Windows 프로파일명 하드코딩. | macOS(`.dmg`) 및 비-OCR 경량 모드 기동 불가. | `--no-worker`·미설치 시 optional degrade 허용 + OS별 프로파일 조회 헬퍼 도입. |
| **AUD-06** | **P2 개선** | [runtime_paths.py](file:///C:/Dev/qa-visual-automation/backend/app/runtime_paths.py#L411-L413) | `can_migrate_legacy_cache`가 `not app_data_models.exists()`만 검사. | 복사 중단 시 복구 버튼 영구 비활성화. | 대상 폴더 파일 수/크기가 원본보다 적으면 `True` 유지. |
| **AUD-07** | **P2 개선** | [runtime-supervisor.ts](file:///C:/Dev/qa-visual-automation/desktop/main/runtime-supervisor.ts#L91) vs [runtime_paths.py](file:///C:/Dev/qa-visual-automation/backend/app/runtime_paths.py#L30) | Linux 앱 데이터 폴더명 불일치(`QAVisualAutomation` vs `qa-visual-automation`). | Linux 단독 실행 시 경로 불일치. | `runtime-supervisor.ts` Linux 분기도 `qa-visual-automation` 통일. |

---

## Part B-1. 실전 QA 요구사항 보강 (`PLAN-GAP-01 ~ 05`)

| ID | 반영 마일스톤 | 보강 내용 |
| --- | --- | --- |
| **PLAN-GAP-01** | **M2** | **플랫폼별 Baseline 분리 + Pin/승격**: 현재 `qa_runner._resolve_baseline()`은 `scenario_filename`만으로 매칭해 Android/iOS Baseline이 섞임. 리포트에 `platform`·`screen_size`·`pinned` 메타데이터를 기록하고, 자동 비교 시 동일 `platform`의 Pin(우선) 또는 최신 Baseline을 매칭하며, 현재 실행 결과를 새 Baseline으로 즉시 승격(`promote-baseline`) 지원. |
| **PLAN-GAP-02** | **M2** | **화면 회전(Orientation) 가드**: 세로 스플래시 → 가로 인게임 전환 시 좌표 찌그러짐 방지를 위해 시나리오에 `expected_orientation: "landscape" \| "portrait" \| "any"` 추가 (불일치 시 폴링 대기 또는 `ORIENTATION_MISMATCH` 명시). |
| **PLAN-GAP-03** | **M1 / M5-Fix** | **로컬 앱 폴더 열기 & 디스크 용량 관리**: Electron `qaDesktop.openPath("data" \| "logs" \| "project")` (허용된 appDataDir 하위만 `shell.openPath`) + 환경 진단 화면에 디스크 사용량 표시 및 비파괴 정리(Pin Baseline 보존, 오래된 Run만 휴지통 이동). |
| **PLAN-GAP-04** | **M3** | **Windows `go-ios` Wintun 관리자 권한 UX**: Windows iOS 17+ 터널은 `wintun.dll` + 관리자 권한 필요. 진단 화면에서 터널 기동 여부/Wintun 존재를 자동 감지하고, 미기동 시 1-클릭 복사 가능한 관리자 PowerShell 명령 및 3초 자동 재감지 안내 카드 제공. |
| **PLAN-GAP-05** | **M4** | **앱 클린 재시작 & 게임 팝업 내성**: 배치 실행 옵션 `restart_app: bool`(실행 전 `force-stop` 후 `start`) + 시나리오 선택 필드 `dismiss_popups`(공지/권한 팝업 닫기 앵커 감지 시 자동 탭, 최대 3회 제한). |

---

## Part B-2. 화면 · UI/UX 심층 검토 통합 사양 (`UI-UX-01 ~ 08`)

현재 UI 코드([workspace.tsx](file:///C:/Dev/qa-visual-automation/frontend/components/workspace.tsx), [live-manager.tsx](file:///C:/Dev/qa-visual-automation/frontend/components/live-manager.tsx), [globals.css](file:///C:/Dev/qa-visual-automation/frontend/app/globals.css) 등)의 **DB 카탈로그 vs 파일시스템 자동화 이원화, 1,200px 상하 스크롤 단절, Android 전용 하드코딩** 문제를 해결하기 위해 아래 8대 UI/UX 설계 기준을 마일스톤에 확정 반영합니다.

### 1) 우선순위별 UI/UX 보강 매트릭스 (`P0` / `P1` / `P2`)

| ID | 등급 | 목표 WP | 대상 컴포넌트 / 파일 | 확정 UI/UX 사양 |
| --- | --- | --- | --- | --- |
| **UI-UX-01** | **P0** | **`M1-4b`** | [workspace.tsx](file:///C:/Dev/qa-visual-automation/frontend/components/workspace.tsx), [navigation.ts](file:///C:/Dev/qa-visual-automation/frontend/lib/navigation.ts), [globals.css](file:///C:/Dev/qa-visual-automation/frontend/app/globals.css) | **사이드바 4그룹 IA & `100vh` 데스크톱 앱 셸**: 평면 12개 메뉴를 `① 개요(대시보드)` / `② 실기기 자동화(라이브 스튜디오 · 시나리오)` / `③ 다국어·OCR 검수(스크린샷 검수 · 다국어 문자열)` / `④ 기준정보·시스템(프로젝트·카탈로그 접이식 그룹 · 환경 진단)`으로 계층화(기존 해시 라우트 100% 호환). 데스크톱 뷰포트에서 사이드바·상단 헤더(52px)를 고정하고 `<main>`만 내부 스크롤. |
| **UI-UX-02** | **P0** | **`M1-4a/b`** | [workspace.tsx](file:///C:/Dev/qa-visual-automation/frontend/components/workspace.tsx), `project-profile-panel.tsx` | **다중 프로젝트 스코프 & 공용(Legacy) 구분 안전장치**: `LiveManagerView`·`ScenariosView`에 활성 `project`(`id` + `slug`) 전달. 미선택 시 `"전체 / 선택 안 함"` 대신 호박색 **`[공용 Legacy 공간]`** 배지 명시 + 최근 선택 프로젝트 `localStorage` 자동 복원. 녹화/배치 실행 중 프로젝트 전환 확인 가드(`pageKey`에서 불필요 카탈로그 키 분리). 프로젝트 시나리오 0건 시 `[📥 공용 시나리오에서 가져오기]` 빈 상태 온보딩 제공. `star-tap-quest` 하드코딩 제거 및 `ProjectProfile` 패키지/번들ID 자동 주입. |
| **UI-UX-03** | **P0** | **`M1-3a/b` → `M2-3a`** | `live/device-panel.tsx`, `live/live-canvas-roi.tsx`, [recording-studio.tsx](file:///C:/Dev/qa-visual-automation/frontend/components/recording-studio.tsx) | **`라이브 스튜디오` 워크벤치 재구성 & 스크롤 단절 해소**: `M1-3b`는 기존 DOM/테스트 셀렉터 100% 무회귀 분리 수행. `M2-3a`부터 정상 연결된 기기 패널을 **1줄 컴팩트 바(~52px)**로 접고(`앱 설치`·오류 시 드로어 확장), **좌측 실시간 캔버스 Sticky 고정 + 녹화 시 상단 `● REC [■중지]` 바 직결**, 우측 **`[실행·배치 | 매크로 녹화 | 변경 리포트]` 워크벤치 탭**으로 배치해 1,200px 상하 왕복 스크롤 제거. ROI 인스펙터는 영역 드래그 후에만 조건부 펼침. |
| **UI-UX-04** | **P0** | **`M2-3a/b`** | `live/device-panel.tsx`, `live/live-canvas-roi.tsx`, [scenarios.tsx](file:///C:/Dev/qa-visual-automation/frontend/components/scenarios.tsx) | **AOS/iOS 적응형 컨트롤 & 3색 마스크 오버레이**: `!adb_available` 전체 차단 조건 제거(**ADB 미설치 PC에서도 iOS 단독 QA 허용**, Provider별 상태 독립 표시). iOS 기기 선택 시 미지원 `BACK` 버튼 숨김, `Bundle ID`/`.ipa` 전환, `px ↔ pt (@2x/@3x)` 배율 배지 표시, `.apk/.ipa` 파일 선택/목록 드롭다운 제공. 캔버스에 **Watch(청록 실선) · Anchor(초록 점선) · Ignore Mask(주황 사선 빗금)** 3색 오버레이와 **상단 상태바(4%)·하단 홈바(3.5%) 1-클릭 제외 마스크 프리셋**, `% 비율(px 병기)` 좌표, `expected_orientation` 불일치 경고 칩 제공. |
| **UI-UX-05** | **P0** | **`M3-3a/b`** | `live/ios-setup-guide.tsx`, [system-diagnostics.tsx](file:///C:/Dev/qa-visual-automation/frontend/components/system-diagnostics.tsx) | **iOS 3단계 진단 스테퍼 & 자동 폴링**: `[1. USB·기기 신뢰] → [2. iOS 17+ Wintun 보안 터널] → [3. WDA 127.0.0.1 응답]` 3단계 독립 스테퍼. Windows 터널 미기동 시 관리자 PowerShell 명령 원클릭 복사 + **3초 간격 자동 폴링**(터널 기동 즉시 초록 전환) 및 `[WDA 재기동]` 버튼 제공. |
| **UI-UX-06** | **P0** | **`M4-4a`** | `live/batch-job-panel.tsx`, `live/run-diff-report.tsx`, [workspace.tsx](file:///C:/Dev/qa-visual-automation/frontend/components/workspace.tsx) | **비동기 배치 진행/취소 · 슬라이더 Diff · 막힘 없는 DB OCR 등록**: SSE 스텝 진행률·안전 취소(`취소 요청됨` 중복 클릭 방지)·작업 기기 수동터치 Mutex 잠금 + 상단 헤더 `[▶ 배치 실행 중 2/4 · 보기]` 미니 알약. 리포트 기본 필터 `"변경/회귀 스텝만 보기"`, `[📌 기준선 고정]` + **`[⤴ 현재 결과를 새 기준선으로 승격]`**, 순수 CSS **슬라이더 커튼(Swipe) / 플리커(Blink A↔B) 확대 비교 모달**. DB OCR 등록 모달 내 **`Build`·`Locale`·`Category` 인라인 즉시 생성** 및 `detected_state`→`Situation` 자동 매칭으로 빈 FK 데드엔드 원천 차단. |
| **UI-UX-07** | **P1** | **`M5-Fix-b`, `M1-4b`, `M4-4b`** | [runtime-supervisor.ts](file:///C:/Dev/qa-visual-automation/desktop/main/runtime-supervisor.ts), [system-diagnostics.tsx](file:///C:/Dev/qa-visual-automation/frontend/components/system-diagnostics.tsx), [strings.tsx](file:///C:/Dev/qa-visual-automation/frontend/components/strings.tsx) | **스플래시 단계 갱신 · 저장소 정리 미리보기 · Strings 원문 보존**: 초기 스플래시 `onStatusChange` 연동 단계 표시(`DB → Backend → Web`), 창 제목 `"QA Visual Automation"` 변경, 헤더 연결 배지 슬림화 + `restartBackend` 버튼 노출, 폴더별 디스크 스택 바 & Pin 보존 휴지통 정리 미리보기. Strings Import 시 `미등록 String Key 자동 생성` 기본 ON + `dry_run` 변경 Diff 테이블 + **수식 인젝션 이스케이프는 Export 시에만 적용해 DB 원문(`+10% 공격력` 등) 무변조 보존**. |
| **UI-UX-08** | **P1/P2** | **`M1-4b`, `M4-4c`** | [globals.css](file:///C:/Dev/qa-visual-automation/frontend/app/globals.css), [app.ts](file:///C:/Dev/qa-visual-automation/desktop/main/app.ts), [workspace.tsx](file:///C:/Dev/qa-visual-automation/frontend/components/workspace.tsx) | **시각 토큰 통합 · 반화면 도킹 레일 · 단축키 · 첫 실행 부트스트랩**: 4벌 중복 배지 CSS 토큰 단일화(`NO_CAPTURE` 시스템 오류와 `REGRESSION` 제품 버그 색상 분리) + `tabular-nums` 숫자 고정폭 정렬. 에뮬레이터 반화면 도킹(`960~1150px`) 대응 **접이식 사이드바(`210px ↔ 56px`)** + 창 크기/위치 저장, 단축키(`Ctrl+S` 시나리오 저장 가로채기, `Ctrl+B`, `Alt+R`, `Space`/화살표), 첫 실행 0-프로젝트 1-클릭 샘플 생성 카드. |

### 2) 핵심 화면 목표 레이아웃 (`라이브 스튜디오` 워크벤치)

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│ [사이드바 210/56px] │ [상단 고정 바 52px] 프로젝트: [별탭 원정대 (star-tap) ▾] [AOS·iOS]  [▶ 배치 2/4] [● 엔진 정상] │
├───────────────────┼────────────────────────────────────────────────────────────────────┤
│ ▸ 대시보드         │ [컴팩트 기기 바] [AOS] Galaxy S24 (연결됨) │ 앱: com.game.rpg [▶시작][■종료] │ [📦설치▾] [🔄] │
│                   ├──────────────────────────────────┬─────────────────────────────────┤
│ [실기기 자동화]    │ [좌측 Sticky: 실시간 캔버스]       │ [우측 3탭 워크벤치]               │
│ ● 라이브 스튜디오  │  [캡처 갱신] [1.5s▾] [가로 1920×1080]│  [▶ 실행·배치] [● 매크로 녹화] [📊 변경 리포트(2)] │
│   시나리오·템플릿  │  모드: [ROI] [제외마스크] [터치] [HOME]│ ─────────────────────────────── │
│                   │  (녹화 시: ● REC 00:14 · 3스텝 [■중지])│  • 실행·배치: 시나리오 복수 선택, │
│ [다국어·OCR 검수]  │  ┌────────────────────────────┐  │    클린 재시작/팝업 자동닫기,      │
│   스크린샷 검수    │  │  청록 실선 = Watch ROI      │  │    SSE 실시간 스텝 진행률 & 취소  │
│   다국어 문자열    │  │  초록 점선 = Anchor 템플릿   │  │  • 매크로 녹화: 캔버스 옆에서 즉시│
│                   │  │  주황 빗금 = 제외 마스크     │  │    시작/중지·스텝 간격·YAML 변환  │
│ [기준정보·시스템]  │  └────────────────────────────┘  │  • 변경 리포트: 변경 스텝만 필터, │
│ ▸ 프로젝트·카탈로그│  [드래그 선택 시 인스펙터 펼침]    │    슬라이더/블링크 확대 비교,      │
│ ⚙ 환경 진단·저장소 │   50.0% (960px) │ [Watch│템플릿│마스크]│    [📌고정][⤴승격][📄HTML][📥DB등록] │
└───────────────────┴──────────────────────────────────┴─────────────────────────────────┘
```

---

## Part C. 전체 마일스톤 마이크로 WP 로드맵 (총 31 WP · 건당 ≤ 150초)

### 0. `M5-Fix` (M5 마무리 직후 최우선 · 2 WP)
- **`M5-Fix-a` (Backend/Packaging P0·P1)**: `pyproject.toml`(`pyyaml`), `backend/app/main.py`(동적 loopback CORS + screen header 노출), `backend/app/runtime_paths.py`(`resolve_adb_path`, managed 모드 통일, 부분 복사 `can_migrate`), `backend/app/api/v1/scenarios.py`, `backend/app/services/recorder.py`, `backend/app/services/device_manager.py`, `backend/desktop/all_in_one.py`, `backend/desktop/local_launcher.py` + 회귀 pytest PASS.
- **`M5-Fix-b` (Desktop/Bundle P0·P1 — `UI-UX-07` 스플래시/창 제목 포함)**: `desktop/main/runtime-supervisor.ts`(`backendCwd = join(resourcesRoot, "backend")` 수정 + Linux 폴더명 통일 + `onStatusChange` 연동 스플래시 단계 실시간 갱신), `desktop/main/app.ts` + `desktop/preload/app.ts`(`qaDesktop.openPath` 및 `.apk/.ipa` 파일 선택 안전 IPC 추가, 창 제목 `"QA Visual Automation"` 변경), `scripts/prepare-portable-python.ps1`(`astral-sh/python-build-standalone`), `scripts/build-desktop-bundle.ps1`(`-IncludePortablePython`/`-IncludeAdb`/`THIRD_PARTY_NOTICES.txt`), `frontend/tests/desktop-runtime-supervisor.test.ts` + desktop build/typecheck/vitest PASS.

### 1. `M1` — 기준선 고정 + 다중 프로젝트 통합 + Live UI 분해 (8 WP + 기준선 커밋)
- **`M1-0`**: M5-Fix + 비샌드박스 `next build` + 격리 PG 통합테스트 PASS 후 기준선 Git 커밋.
- **`M1-1a`**: `0005_project_profiles.py` + `models/catalog.py` + `schemas/catalog.py` (`ProjectProfile` 1:1 분리 테이블, 기존 Phase 1 `Project` 무파괴, 플랫폼별 프리셋 기본값 포함).
- **`M1-1b`**: `api/v1/projects.py` + `services/catalog.py` (`GET/PUT /projects/{id}/profile`) + 테스트.
- **`M1-2a`**: `runtime_paths.py`(`resolve_project_namespace`) + `api/v1/scenarios.py`(`project_slug` 격리 + `POST /scenarios/import-shared`) + 경로 이탈 차단 테스트.
- **`M1-2b`**: `services/qa_runner.py` + `api/v1/qa_runs.py` + `services/recorder.py` + `api/v1/recordings.py` (`project_slug` 격리, 미지정 시 레거시 호환) + 테스트.
- **`M1-3a`**: `frontend/components/live/{live-helpers.ts, device-panel.tsx, live-canvas-roi.tsx}` 분리 (`UI-UX-03` 1단계: 기존 DOM/ARIA 계약 유지).
- **`M1-3b`**: `frontend/components/live/run-diff-report.tsx` + `live-manager.tsx`(~180줄 컨테이너 + 기존 export re-export) → 기존 `live-manager.test.tsx` 100% 무회귀 PASS.
- **`M1-4a`**: `frontend/lib/{types,api}.ts` + `frontend/components/project-profile-panel.tsx` (`UI-UX-02`: 가로형 게임/세로형 앱/크로스플랫폼 3종 프리셋 + 패키지/번들ID 자동 주입, `star-tap` 하드코딩 분리).
- **`M1-4b`**: `workspace.tsx` + `navigation.ts` + `globals.css` + `live-manager.tsx` + `scenarios.tsx` + `recording-studio.tsx` + `system-diagnostics.tsx` (`UI-UX-01·02·07·08`: 사이드바 4그룹 계층화·라우트 하위 호환, `100vh` 고정 셸·배지 토큰 통합·`tabular-nums`, `[공용 Legacy]` 배지·전환 가드·`import-shared` 빈 상태 온보딩, 헤더 상태 슬림화·`restartBackend` 연결, 진단 화면 디스크 스택 바·폴더 열기·Pin 보존 휴지통 정리 미리보기) + OpenAPI 갱신 + Vitest PASS.

### 2. `M2` — 플랫폼 중립 모바일 어댑터 + `adbutils` 고속화 + 정규화 좌표·제외 마스크 (7 WP)
- **`M2-1a`**: `pyproject.toml`(`adbutils` 추가) + `backend/app/services/device_providers/{__init__,base,android_adb,registry}.py` (`adbutils` 소켓 고속 + `adb` 폴백 + 선택적 스트림 슬롯).
- **`M2-1b`**: `device_manager.py`(퍼사드) + `api/v1/devices.py`(`platform`/`providers`, `/install-app`) + `qa_runner.py`(`create_adapter` 단일화 + **플랫폼별 Baseline 분리, `pin-baseline`, `promote-baseline` — `PLAN-GAP-01`**) + 테스트.
- **`M2-2a`**: `core/models.py` + `core/coordinates.py` (`Resolution`, `NormalizedRegion`, **`expected_orientation` — `PLAN-GAP-02`**, `ignore_regions`) + 테스트.
- **`M2-2b`**: `execution/scenario_loader.py` + `vision/diff.py`(마스크 제외 연산 + 교차 해상도 비교) + 테스트.
- **`M2-2c`**: `vision/detector.py` + `vision/matching.py`(Airtest 패턴 다중 스케일/AKAZE 폴백) + `execution/runner.py`(라이브 해상도·orientation 가드) + `qa_runner.py` + `recorder.py`(정규화 Export) + 테스트.
- **`M2-3a`**: `frontend/lib/{types,api}.ts` + `live/device-panel.tsx` + `live-manager.tsx` (`UI-UX-03·04`: `!adb_available` 전체 잠금 해제해 iOS 단독 허용, 컴팩트 1줄 기기 바 + 설치 드로어, iOS 시 `BACK` 숨김·px↔pt 배율 표시, 좌측 Sticky 캔버스 + 상단 `● REC [■중지]` 바 결합 및 우측 워크벤치 배치).
- **`M2-3b`**: `live/live-canvas-roi.tsx` + `live/live-helpers.ts` + `live/run-diff-report.tsx` + `scenarios.tsx` (`UI-UX-04·06`: 조건부 ROI 인스펙터, Watch/Anchor/Ignore 3색 캔버스 오버레이, 상단 상태바·하단 홈바 1-클릭 제외 마스크 프리셋, `% + px` 병기, `expected_orientation` 경고 칩, 동일 플랫폼 Baseline 필터 + `[📌 고정]` + `[⤴ 새 기준선 승격]`) + Vitest PASS.

### 3. `M3` — iOS 실기기 어댑터 (`go-ios` MIT + `facebook-wda` MIT + WDA) (6 WP)
- **`M3-1a`**: `pyproject.toml`(`facebook-wda`) + `agent/visual_automation/adapters/ios_wda.py` (`IosWdaBlackBoxAdapter`, px↔pt 자동 보정, Loopback 강제, Black-Box 통과) + mock 테스트.
- **`M3-1b`**: `runtime_paths.py`(`resolve_go_ios_path`) + `scripts/prepare-go-ios.ps1` + `device_providers/ios_go_ios.py`(USB 목록, 포트 포워딩, **Wintun·관리자 터널 감지 — `PLAN-GAP-04`**) + mock 테스트.
- **`M3-2a`**: `device_providers/ios_wda.py` + `registry.py` 등록 + `/system/diagnostics` iOS 블록 추가 + 테스트.
- **`M3-2b`**: `api/v1/devices.py`(`GET /devices/{serial}/ios-status`) + `frontend/lib/{types,api}.ts`.
- **`M3-3a`**: `live/ios-setup-guide.tsx` + `live/device-panel.tsx` (`UI-UX-05`: `USB 신뢰 → Wintun 보안 터널 → WDA` 3단계 독립 스테퍼, Windows 관리자 PowerShell 원클릭 복사 + **3초 자동 폴링 감지**, `[WDA 재기동]` 액션).
- **`M3-3b`**: `system-diagnostics.tsx` + `tests/ios-diagnostics.test.tsx` + `docs/architecture/ios-setup-guide.md` + Vitest PASS.

### 4. `M4` — 비동기 실행 엔진 + 실전 QA 워크플로 연결 + 데스크톱 폴리싱 (8 WP)
- **`M4-1a`**: `execution/runner.py`(`cancel_check` + **`dismiss_popups` — `PLAN-GAP-05`**) + `services/qa_runner.py`(`restart_app`) + `services/qa_job_manager.py`(기기별 Mutex·배치·취소·영속화) + 테스트.
- **`M4-1b`**: `api/v1/qa_runs.py` (`/qa-runs/jobs`, `/jobs/{id}`, `/jobs/{id}/events` SSE, `/jobs/{id}/cancel`) + 테스트.
- **`M4-2a`**: `services/qa_db_bridge.py` + `api/v1/qa_runs.py` (`POST /projects/{id}/qa-runs/{run_id}/register-screenshots` — 기존 `upload_agent(UUIDv5)` + `verification_runs.create_or_replay()` 재사용) + 멱등 테스트.
- **`M4-3a`**: `pyproject.toml`(`openpyxl`, `jinja2`) + `services/string_io.py` + `api/v1/strings.py` (CSV BOM/JSON/XLSX Export 시 수식 인젝션 이스케이프 적용, Import 시 DB 원문 무변조 보존 & `dry_run` Diff, 미등록 `StringKey` 선택적 자동 생성) + 테스트.
- **`M4-3b`**: `services/html_report.py` + `templates/qa_diff_report.html` + `api/v1/qa_runs.py` (`jinja2` `autoescape=True` 단일 오프라인 HTML Diff 리포트) + 테스트.
- **`M4-4a`**: `frontend/lib/{types,api}.ts` + `live/batch-job-panel.tsx` + `live/run-diff-report.tsx` + `workspace.tsx` (`UI-UX-06`: SSE 실시간 진행률·안전 취소·기기 수동터치 Mutex·헤더 진행 알약, `restart_app`·`dismiss_popups` 토글, `"변경/회귀 스텝만 보기"` 필터 + 순수 CSS 슬라이더 커튼/플리커 확대 비교 모달, **DB OCR 등록 모달 내 인라인 Build/Locale/Category 생성 및 스텝→Situation 자동 매핑**) + Vitest.
- **`M4-4b`**: `frontend/components/strings.tsx` (`UI-UX-07`: CSV/XLSX/JSON Export & `dry_run` 신규/변경 Diff 미리보기 모달, `+10%` 등 원문 보존 안내, `Expected 설정` String Key 검색 추가 보조기) + `backend/openapi.json` 동기화 + Vitest.
- **`M4-4c` (UI 폴리싱 · `UI-UX-08` P2)**: `desktop/main/app.ts`(창 크기·위치 복원) + `workspace.tsx`(에뮬레이터 반화면 도킹용 접이식 사이드바 `210px↔56px`, 첫 실행 0-프로젝트 1-클릭 샘플 생성 카드, 글로벌 단축키 `Ctrl+S`/`Ctrl+B`/`Alt+R`/`Space`·화살표) + `scenarios.tsx`(간편 폼 라벨 및 `expected_orientation`·`dismiss_popups` 입력 보강) + 전체 회귀 검증 PASS.

---

## Part D. 진행 현황 및 검증 이력

### `M5-Fix` (`M5-Fix-a` + `M5-Fix-b` — 2026-12-02 구현 및 검증 완료)
- **완료 항목 (`M5-Fix-a` — Backend/Packaging P0·P1)**:
  - `AUD-08`: [pyproject.toml](file:///C:/Dev/qa-visual-automation/pyproject.toml) `[project].dependencies`에 `pyyaml>=6,<7` 승격 (`dev` extra 보존).
  - `AUD-01`: [backend/app/main.py](file:///C:/Dev/qa-visual-automation/backend/app/main.py) 동적 loopback `allow_origin_regex` + `expose_headers`에 `X-Screen-Width`, `X-Screen-Height` 추가.
  - `AUD-04`: [backend/app/runtime_paths.py](file:///C:/Dev/qa-visual-automation/backend/app/runtime_paths.py) `_data_root_or_repo()`에서 `is_managed_app_mode(e)` 통일, [backend/app/config.py](file:///C:/Dev/qa-visual-automation/backend/app/config.py) 동일 기준 적용, [backend/desktop/all_in_one.py](file:///C:/Dev/qa-visual-automation/backend/desktop/all_in_one.py) `child_env()` managed 모드 시 `QA_APP_DATA_DIR` 항상 주입.
  - `AUD-02`: [backend/app/api/v1/scenarios.py](file:///C:/Dev/qa-visual-automation/backend/app/api/v1/scenarios.py), [backend/app/services/recorder.py](file:///C:/Dev/qa-visual-automation/backend/app/services/recorder.py)가 `runtime_paths.resolve_scenarios_root()` / `resolve_recordings_root()`를 사용하도록 통일.
  - `AUD-03`: `runtime_paths.resolve_adb_path()` 추가 및 [backend/app/services/device_manager.py](file:///C:/Dev/qa-visual-automation/backend/app/services/device_manager.py) 연동 + `validate_apk_path()`에 managed `storage/`·`apps/` 허용 추가.
  - `AUD-06`: `runtime_paths.collect_runtime_diagnostics()`에서 부분 복사 상태(`_dir_regular_stats`)를 검사해 `can_migrate_legacy_cache` 유지.
  - `AUD-05`: [backend/desktop/local_launcher.py](file:///C:/Dev/qa-visual-automation/backend/desktop/local_launcher.py) OS별 등록 OCR 프로파일 부재 및 `--no-worker`/OCR 미설치 시 graceful API-only degrade 허용, [backend/app/services/qa_runner.py](file:///C:/Dev/qa-visual-automation/backend/app/services/qa_runner.py) `resolve_ocr_profile_id()` OS별 프로파일 조회 도입.
  - [backend/openapi.json](file:///C:/Dev/qa-visual-automation/backend/openapi.json) 동기화 (`55` paths).
- **완료 항목 (`M5-Fix-b` — Desktop/Bundle P0·P1)**:
  - `AUD-07` / `AUD-09`: [desktop/main/runtime-supervisor.ts](file:///C:/Dev/qa-visual-automation/desktop/main/runtime-supervisor.ts) packaged 모드 `backendCwd = join(resourcesRoot, "backend")`(+ legacy `alembic.ini` fallback 가드), Linux 앱 데이터 폴더명 `qa-visual-automation` 통일, 스플래시 제목 `QA Visual Automation` 갱신.
  - `UI-UX-07` / `PLAN-GAP-03`: [desktop/main/app.ts](file:///C:/Dev/qa-visual-automation/desktop/main/app.ts) · [desktop/preload/app.ts](file:///C:/Dev/qa-visual-automation/desktop/preload/app.ts) · [frontend/lib/api.ts](file:///C:/Dev/qa-visual-automation/frontend/lib/api.ts) 창 제목 `QA Visual Automation` 변경, `onStatusChange` 연동 스플래시 단계 실시간 갱신(`starting-db` → `starting-backend` → `starting-web`), `qaDesktop.openPath("data"|"logs"|"project")` 및 `qaDesktop.selectInstallerFile()` 안전 IPC 추가.
  - `AUD-09`: [scripts/prepare-portable-python.ps1](file:///C:/Dev/qa-visual-automation/scripts/prepare-portable-python.ps1) 신규 작성 및 [scripts/build-desktop-bundle.ps1](file:///C:/Dev/qa-visual-automation/scripts/build-desktop-bundle.ps1) `-IncludePortablePython`, `-IncludeAdb`, `-IncludeGoIos`, `THIRD_PARTY_NOTICES.txt` 스테이징 추가.
- **검증 결과 (2026-12-02)**:
  - Python 비DB 백엔드 + 자동화 스위트 (`tests/backend/` 17개 파일 + `tests/automation/` 중 Windows 샌드박스 `os.link` 2건 제외, `--basetemp=.pytest_cache\basetemp`): **587 passed, 3 skipped, 2 deselected, 29 subtests passed** (121.95s).
  - `pip check`: **No broken requirements found**.
  - `desktop`: `npm.cmd run typecheck` **PASS**, `npm.cmd run build:app` **PASS**, `node -e "require('./desktop/dist/main/app.cjs')"` **PASS**.
  - `frontend`: `npm.cmd run typecheck` **PASS**, `npm.cmd test` **21 files / 636 tests PASS**.
  - PowerShell dry-run: `scripts/prepare-portable-python.ps1 -DryRun -AllowUnverifiedDownload` **PASS**, `scripts/build-desktop-bundle.ps1 -DryRun -IncludePortablePg -IncludePortablePython -IncludeAdb -IncludeGoIos` **PASS**.
  - `NOT_RUN / BLOCKED` (초기 M5-Fix 회차 기록 → `M1-0`에서 해소 여부 갱신):
    - `tests/automation/test_runner_and_checkpoints.py`의 `os.link` 2건 — Windows 샌드박스 `WinError 5`로 제외 (`NOT_RUN`).
    - `tests/backend/test_desktop_bootstrap_entry.py` — `crypto-target` (`tuf`/`cryptography`) 별도 PYTHONPATH 필요로 제외 (`NOT_RUN`).

### `M1-0` (기준선 검증 & 로컬 Git 커밋 — 2026-12-02 완료, `4f1aaec`)
- **검증 결과**:
  - `frontend`: 비샌드박스 `npm.cmd run build` (`next build --webpack`) **PASS** (`/` · `/_not-found` 정적 생성 포함, exit 0).
  - 격리 PostgreSQL 17 통합테스트 (`.venv\Scripts\python.exe backend/tools/run_postgres_tests.py -q --tb=short --ignore=tests/backend/test_desktop_bootstrap_entry.py`): **833 passed, 17 skipped, 550 subtests passed** (144.57s, exit 0).
  - 오케스트라 헬스체크 (`python .agents/orchestra/runner.py health`): **PASS** (`claude-opus-5-5`, `--effort high`, 5역할 정렬 확인).
  - `NOT_RUN`: `tests/backend/test_desktop_bootstrap_entry.py` (`crypto-target` 별도 PYTHONPATH 필요), `tests/automation/test_runner_and_checkpoints.py` 내 `os.link` 2건.

### `M1-1a` + `M1-3a` (병렬 worktree 구현·독립 리뷰·통합 검증 — 2026-12-02 완료)
- **완료 항목 (`M1-1a` — Backend, `7daeed6` → `main` 병합)**:
  - [0005_project_profiles.py](file:///C:/Dev/qa-visual-automation/backend/migrations/versions/0005_project_profiles.py): `0004_phase3_ocr_verification` 기반 추가 마이그레이션. 기존 Phase 1 `projects` 테이블 무변경, 1:1 `project_profiles` 테이블(`ON DELETE CASCADE`, 7종 named CHECK 제약) 및 `downgrade()` 구현.
  - [backend/app/models/catalog.py](file:///C:/Dev/qa-visual-automation/backend/app/models/catalog.py) · [backend/app/models/__init__.py](file:///C:/Dev/qa-visual-automation/backend/app/models/__init__.py): `ProjectProfile(Audit, Base)` ORM 모델 추가 및 `Base.metadata` 등록.
  - [backend/app/schemas/catalog.py](file:///C:/Dev/qa-visual-automation/backend/app/schemas/catalog.py): `PROJECT_PROFILE_PRESETS`(`landscape_game`, `portrait_app`, `cross_platform`, `custom`), `ProjectProfileUpsert`, `ProjectProfile` 스키마 및 필드 검증 추가.
- **완료 항목 (`M1-3a` — Frontend, `48b79f2` → `main` 병합)**:
  - [live-helpers.ts](file:///C:/Dev/qa-visual-automation/frontend/components/live/live-helpers.ts), [device-panel.tsx](file:///C:/Dev/qa-visual-automation/frontend/components/live/device-panel.tsx), [live-canvas-roi.tsx](file:///C:/Dev/qa-visual-automation/frontend/components/live/live-canvas-roi.tsx) 분리 및 [live-manager.tsx](file:///C:/Dev/qa-visual-automation/frontend/components/live-manager.tsx) 리팩터링(기존 DOM/ARIA 계약 및 모든 export 재노출 유지).
- **검증 및 독립 리뷰 결과 (2026-12-02)**:
  - 독립 리뷰 (`reviewer`, `claude-opus-5-5`, read-only, receipt `20261202-214037-reviewer-b27b7d.json`): **verdict: PASS** (`ownership_ok: true`, `verification_honest: true`).
  - 격리 PostgreSQL 17 마이그레이션/API 스위트 (`test_migrations_storage.py`, `test_ocr_migrations.py`, `test_project_workspace.py`, `test_api.py`): **60 passed, 1 skipped** (6.02s, `0005_project_profiles` upgrade · `alembic compare_metadata == []` · `0001_bootstrap` downgrade & re-upgrade 포함 PASS).
  - `frontend`: `npm.cmd run typecheck` **PASS**, `npm.cmd test` **21 files / 636 tests PASS** (`tests/live-manager.test.tsx` 8/8 무회귀 PASS).
  - `NOT_RUN`: `frontend` `npm.cmd run build` (M1-3b 통합 후 재실행 예정), `M1-1b` DB 프로파일 API 엔드포인트 테스트(아직 미구현).
  - **리뷰어 후속 메모 (`M1-1b` 착수 시 반영)**: `schemas/catalog.py` `visual_threshold`의 초대형 int `OverflowError` 가드 추가, 읽기 스키마 vs DB 행 검증 정책 점검, `app_artifact_path` 사용 시 허용 루트 검증 유지.

### `M1-1b` + `M1-3b` (+ `M1-1b` QA PG 테스트 — 2026-12-02 완료)
- **완료 항목 (`M1-1b` — Backend, `d85eafd` → `main` 병합)**:
  - [backend/app/api/v1/projects.py](file:///C:/Dev/qa-visual-automation/backend/app/api/v1/projects.py): `GET /api/v1/projects/{project_id}/profile` 및 `PUT /api/v1/projects/{project_id}/profile` 엔드포인트 추가(기존 `/projects`·파일 기반 `/project-profiles` 무변경).
  - [backend/app/services/catalog.py](file:///C:/Dev/qa-visual-automation/backend/app/services/catalog.py): `get_project_profile`(미저장 시 DB 무쓰기 `landscape_game` 기본값 `exists=False` 반환) 및 `upsert_project_profile`(`READ COMMITTED` + `FOR KEY SHARE` 프로젝트 잠금 + `INSERT ... ON CONFLICT (project_id) DO UPDATE ... RETURNING` 원자 업서트) 구현.
  - [backend/app/schemas/catalog.py](file:///C:/Dev/qa-visual-automation/backend/app/schemas/catalog.py): `visual_threshold` 초대형 정수 `OverflowError` 가드 추가(422 `DomainError`로 변환).
  - [backend/openapi.json](file:///C:/Dev/qa-visual-automation/backend/openapi.json): `export_openapi.py` 재실행으로 `56` paths 동기화.
- **완료 항목 (`M1-3b` — Frontend, `dcfdce8` → `main` 병합)**:
  - [run-diff-report.tsx](file:///C:/Dev/qa-visual-automation/frontend/components/live/run-diff-report.tsx) 및 [run-execution-panel.tsx](file:///C:/Dev/qa-visual-automation/frontend/components/live/run-execution-panel.tsx) 분리, [live-manager.tsx](file:///C:/Dev/qa-visual-automation/frontend/components/live-manager.tsx) 경량 상태 컨테이너(1000줄 → 697줄, 기존 8종 export 100% 유지)로 정리.
- **완료 항목 (`M1-1b` QA — `tests/backend/`)**:
  - [test_health.py](file:///C:/Dev/qa-visual-automation/tests/backend/test_health.py): Alembic readiness head 기대값을 `0005_project_profiles`로 갱신.
  - [test_project_profiles_db.py](file:///C:/Dev/qa-visual-automation/tests/backend/test_project_profiles_db.py): 18건의 실 PG 통합테스트 추가(404/기본값 무쓰기/프리셋 업서트/전체 교체/422 검증·`10**400` OverflowError 방어/`DELETE /projects/{id}` CASCADE/동시 PUT 무충돌).
- **검증 및 독립 리뷰 결과 (2026-12-02)**:
  - 격리 PostgreSQL 17 테스트 (`test_project_profiles_db.py`, `test_health.py`, `test_packaging_contract.py`): **41 passed** (1.83s, exit 0).
  - `frontend`: `npm.cmd run typecheck` **PASS**, `npm.cmd test` **21 files / 636 tests PASS**, `npm.cmd run build` (`next build --webpack`) **PASS**.
  - 독립 리뷰 (`reviewer`, `claude-opus-5-5`, read-only):
    - `M1-1b` QA cycle 리뷰 (receipt `20261202-215349-reviewer-0a5f7a.json`): **verdict: PASS** (`ownership_ok: true`, `verification_honest: true`).
    - 병합 `M1-1b` + `M1-3b` 통합 리뷰 (receipt `20261202-215445-reviewer-0ceef1.json`): **verdict: PASS** (`ownership_ok: true`, `verification_honest: true`).
  - `NOT_RUN`: 전체 `tests/backend/` 풀 리그레션(833+건)은 `M1-2a/2b` 완료 후 통합 실행 예정(`tests/backend/test_prototype_ready_slice.py`의 `_HEAD=0004_phase3_ocr_verification` 핀 검토 포함).
  - **잔여 경미 메모 (최종 통합 시 정리)**: `run-diff-report.tsx:31` `repeat_count === 0` 렌더링 가드(`(report.repeat_count ?? 0) > 1`), DB 직접 삽입 비정규 행 조회 시 `ProjectProfile` 읽기 검증 완화 여부, 레거시 파일 기반 `/project-profiles/{slug}`와 DB `/projects/{id}/profile` 통합 방향(`M1-4a`에서 확정).

### `M1-2a` + `M1-4a` + `M1-2a-qa` + `M1-2b` (병렬 worktree 구현·독립 리뷰·풀 PG 리그레션 — 2026-12-02 완료)
- **완료 항목 (`M1-2a` — Backend, `1a2780c` → `main` 병합 + `e13a140` OpenAPI 57 paths)**:
  - [backend/app/runtime_paths.py](file:///C:/Dev/qa-visual-automation/backend/app/runtime_paths.py): `PROJECT_SLUG_RE`, `validate_project_slug`, `resolve_project_namespace`(symlink/reparse·경로 탈출 차단, 미지정 시 기존 레거시 루트 유지) 추가 및 `resolve_{scenarios,qa_runs,recordings}_root(..., project_slug=None)` 확장.
  - [backend/app/api/v1/scenarios.py](file:///C:/Dev/qa-visual-automation/backend/app/api/v1/scenarios.py): 전 시나리오 API `project_slug` 격리 및 `POST /api/v1/scenarios/import-shared`(참조 `templates/` 안전 복사·`overwrite` 제어·원자 쓰기) 구현.
- **완료 항목 (`M1-4a` — Frontend, `e986fdf` → `main` 병합)**:
  - [frontend/lib/types.ts](file:///C:/Dev/qa-visual-automation/frontend/lib/types.ts) · [frontend/lib/api.ts](file:///C:/Dev/qa-visual-automation/frontend/lib/api.ts): DB `ProjectProfile`·`ScenarioImportSharedResult` 타입 및 `getProjectProfile`/`saveProjectProfile`/`importSharedScenarios` + 기존 호출 100% 하위 호환 `projectSlug` 선택 파라미터 추가.
  - [frontend/components/project-profile-panel.tsx](file:///C:/Dev/qa-visual-automation/frontend/components/project-profile-panel.tsx) · [frontend/tests/project-profile-panel.test.tsx](file:///C:/Dev/qa-visual-automation/frontend/tests/project-profile-panel.test.tsx): `UI-UX-02` 3종 프리셋(`가로형 게임`/`세로형 앱`/`크로스플랫폼` + `custom`)·`resolveProfileAppTarget`(`star-tap` 하드코딩 제거)·Electron 설치 파일 선택 연동 + 13건 Vitest 추가.
- **완료 항목 (`M1-2a-qa` — QA, `ef4f88c` → `main` 병합)**:
  - [test_runtime_paths_and_diagnostics.py](file:///C:/Dev/qa-visual-automation/tests/backend/test_runtime_paths_and_diagnostics.py) · [test_scenarios_api.py](file:///C:/Dev/qa-visual-automation/tests/backend/test_scenarios_api.py): 네임스페이스 격리·NTFS junction/reparse 거부·`import-shared` 시나리오/템플릿 복사 테스트 추가.
- **완료 항목 (`M1-2b` — Backend, `21fe742` → `main` 병합 + `b543465` OpenAPI 갱신)**:
  - [qa_runner.py](file:///C:/Dev/qa-visual-automation/backend/app/services/qa_runner.py) · [qa_runs.py](file:///C:/Dev/qa-visual-automation/backend/app/api/v1/qa_runs.py) · [recorder.py](file:///C:/Dev/qa-visual-automation/backend/app/services/recorder.py) · [recordings.py](file:///C:/Dev/qa-visual-automation/backend/app/api/v1/recordings.py): `project_slug` 격리(활성 녹화 세션 교차 프로젝트 접근 404 차단, 프로젝트별 Baseline·Export 분리, 미지정 시 레거시 호환).
- **검증 및 독립 리뷰 결과 (2026-12-02)**:
  - 독립 리뷰 (`reviewer`, `claude-opus-5-5`, read-only):
    - `M1-2a` + `M1-4a` 리뷰 (`20261202-221649-reviewer-2c2ae5.json`): **verdict: PASS** (`ownership_ok: true`, `verification_honest: true`).
    - `M1-2a-qa` + `M1-2b` 리뷰 (`20261202-222619-reviewer-5897f0.json`): **verdict: PASS** (`ownership_ok: true`, `verification_honest: true`).
  - 격리 PostgreSQL 17 **전체 백엔드 풀 리그레션** (`.venv\Scripts\python.exe backend/tools/run_postgres_tests.py -q --tb=short --ignore=tests/backend/test_desktop_bootstrap_entry.py`): **904 passed, 18 skipped, 550 subtests passed** (134.15s, exit 0).
  - `frontend`: `npm.cmd run typecheck` **PASS**, `npm.cmd test` **22 files / 649 tests PASS**, `npm.cmd run build` (`next build --webpack`) **PASS**.
  - `NOT_RUN / BLOCKED_EXTERNAL` (2026-12-02 회차 기록 → 2026-12-04 해소 완료):
    - `tests/backend/test_desktop_bootstrap_entry.py` (`crypto-target` 별도 PYTHONPATH 필요), `test_import_shared_skips_symlinked_shared_template` (Windows 파일 symlink 권한 필요, junction 테스트로 대체 확인).

### `M1-2b-qa` + `M1-4b` (**M1 마일스톤 전체 완료** — 2026-12-04 완료)
- **완료 항목 (`M1-2b-qa` — QA, `f9d751f` → `main` 병합)**:
  - [test_qa_runs_api.py](file:///C:/Dev/qa-visual-automation/tests/backend/test_qa_runs_api.py) · [test_recordings_api.py](file:///C:/Dev/qa-visual-automation/tests/backend/test_recordings_api.py): `project_slug` 교차 프로젝트 격리(Baseline/Run/Artifact/Media 404 차단, 활성 녹화 세션 교차 제어 차단, Export `scenarios/projects/<slug>/` 격리, 5종 잘못된 slug 400 무부작용, query/body 불일치 400) 통합 테스트 추가.
  - [test_runtime_paths_and_diagnostics.py](file:///C:/Dev/qa-visual-automation/tests/backend/test_runtime_paths_and_diagnostics.py): `INVALID_SLUGS`에 실제 백슬래시(`"a\\b"`, `"..\\escape"`) 테스트 케이스 보완.
- **완료 항목 (`M1-4b` — Frontend, `fc3ce19` + 2차 cycle `20261204-004540` 완료)**:
  - [workspace.tsx](file:///C:/Dev/qa-visual-automation/frontend/components/workspace.tsx) · [globals.css](file:///C:/Dev/qa-visual-automation/frontend/app/globals.css): `UI-UX-01` 4그룹 사이드바 IA(기존 12개 메뉴 링크·해시 라우트 100% 호환), 960px+ `100vh` 고정 셸(사이드바·헤더 고정, `<main>` 내부 스크롤), `tabular-nums`, `NO_CAPTURE` vs `REGRESSION` 배지 분리, `localStorage` 최근 프로젝트 복원(복원 대기 중 legacy 미마운트), `live`/`scenarios` `pageKey` 필터 분리, `Projects` 뷰 하단 `ProjectProfilePanel` 연결, `DesktopConnectionStatus` `Backend 재시작` 버튼(`bridge.restartBackend` 존재 시).
  - [api.ts](file:///C:/Dev/qa-visual-automation/frontend/lib/api.ts) · [project-scope-badge.tsx](file:///C:/Dev/qa-visual-automation/frontend/components/project-scope-badge.tsx) · [live-manager.tsx](file:///C:/Dev/qa-visual-automation/frontend/components/live-manager.tsx) · [run-diff-report.tsx](file:///C:/Dev/qa-visual-automation/frontend/components/live/run-diff-report.tsx) · [recording-studio.tsx](file:///C:/Dev/qa-visual-automation/frontend/components/recording-studio.tsx) · [scenarios.tsx](file:///C:/Dev/qa-visual-automation/frontend/components/scenarios.tsx) · [system-diagnostics.tsx](file:///C:/Dev/qa-visual-automation/frontend/components/system-diagnostics.tsx): `UI-UX-02/07` `[공용 Legacy 공간]` 호박색 배지, 전 Live/Scenarios/Recordings API `project_slug` 스코프 연결(미선택 시 레거시 100% 동일), 프로젝트 빈 시나리오 `"공용 시나리오에서 가져오기"` 온보딩, `run-diff-report.tsx` `repeat_count === 0` 가드 수정, `SystemDiagnosticsView` 로컬 폴더 열기(`bridge.openPath` 존재 시).
  - [workspace-m1-4b.test.tsx](file:///C:/Dev/qa-visual-automation/frontend/tests/workspace-m1-4b.test.tsx): 15건 신규 Vitest 추가.
- **검증 및 독립 리뷰 결과 (2026-12-04)**:
  - 백엔드 격리 스위트 (`test_qa_runs_api.py`, `test_recordings_api.py`, `test_runtime_paths_and_diagnostics.py`, `test_scenarios_api.py`): **123 passed, 1 skipped** (7.20s, exit 0).
  - `frontend`: `npm.cmd run typecheck` **PASS**, `npm.cmd test` **23 files / 664 tests PASS** (+15 신규), `npm.cmd run build` (`next build --webpack`) **PASS**.
  - 독립 리뷰 (`reviewer`, `claude-opus-5-5`, read-only):
    - `M1-4b` 2차 cycle 리뷰 (`20261204-004540-reviewer-845094.json`): **verdict: PASS** (`ownership_ok: true`, `verification_honest: true`).
    - `M1-2b-qa` + `M1-4b` 1차 통합 리뷰 (`20261204-005016-reviewer-7dab8d.json`): **verdict: PASS** (`ownership_ok: true`, `verification_honest: true`).
  - `NOT_RUN`: 실브라우저/Electron 뷰포트(960px+/650px-) 시각 레이아웃 확인, ESLint(`exhaustive-deps`), `tests/backend/test_desktop_bootstrap_entry.py`, Windows 파일 symlink 1건.
  - **잔여 경미 메모 (최종 통합 시 정리)**: `scenarios.tsx:73` 프로젝트 스코프 시 CLI 명령 경로 안내, `system-diagnostics.tsx:29` `"프로젝트 폴더 열기"` 라벨/대상 정렬, `live-manager.tsx:574` `executeQaRun` slug 전달 방식(query vs body) 통일, `qa_runs`/`recordings` 404/mismatch 오류 코드 통일, 첫 프로젝트 목록 실패 후 재시도 시 `localStorage` 재복원 여부.
- **다음 마일스톤 (`M2` 착수 — 병렬 worktree 추천)**:
  - `backend` (`M2-1a`): `pyproject.toml`(`adbutils`) + `backend/app/services/device_providers/{__init__,base,android_adb,registry}.py`.
  - `qa` (`M2-2a`): `agent/visual_automation/core/{models,coordinates}.py` (`Resolution`, `NormalizedRegion`, `expected_orientation`, `ignore_regions`) + 테스트.

### `M2` Wave 1 (`M2-1a` + `M2-2a` — 2026-12-05 완료)
- **완료 항목 (`M2-1a` — Backend, `af53210` → `main` 병합)**:
  - [pyproject.toml](file:///C:/Dev/qa-visual-automation/pyproject.toml): `[project].dependencies`에 `adbutils>=2.8,<3` 추가(기존 패키지 계약 유지).
  - [device_providers/base.py](file:///C:/Dev/qa-visual-automation/backend/app/services/device_providers/base.py) · [android_adb.py](file:///C:/Dev/qa-visual-automation/backend/app/services/device_providers/android_adb.py) · [registry.py](file:///C:/Dev/qa-visual-automation/backend/app/services/device_providers/registry.py) · [__init__.py](file:///C:/Dev/qa-visual-automation/backend/app/services/device_providers/__init__.py): 플랫폼 중립 `MobileDeviceProvider` 계약(`PlatformKind`, `DeviceCapabilities`, `ProviderDeviceInfo`, `ProviderStatus`, scrcpy 확장 슬롯 `supports_live_stream`/`open_live_stream`), `adbutils` loopback(`127.0.0.1:5037`) 고속 경로 + `AdbBlackBoxAdapter`/`adb` subprocess(`shell=False`) 자동 폴백, `DeviceProviderRegistry` 구현.
- **완료 항목 (`M2-2a` — QA/Agent Core, `572f647` → `main` 병합)**:
  - [coordinates.py](file:///C:/Dev/qa-visual-automation/agent/visual_automation/core/coordinates.py) · [models.py](file:///C:/Dev/qa-visual-automation/agent/visual_automation/core/models.py) · [core/__init__.py](file:///C:/Dev/qa-visual-automation/agent/visual_automation/core/__init__.py) · [visual_automation/__init__.py](file:///C:/Dev/qa-visual-automation/agent/visual_automation/__init__.py): `ExpectedOrientation`, `Resolution`, `NormalizedPoint`, `NormalizedRegion`, `align_logical_size`, `map_screenshot_point_to_logical`(Retina px↔pt), `scale_pixel_region` 추가 및 `InputAction`(정규화 좌표 `nx`/`ny`/`resolve_for_resolution`), `AnchorSpec`/`WatchRegionSpec`(`normalized_region`/`resolve_region`), `ScenarioSpec`(`reference_resolution`/`expected_orientation`/`ignore_regions`/`resolve_ignore_regions`) 하위 호환 확장.
- **완료 항목 (`M2-1a`/`M2-2a` 단위 테스트 — QA, `3172c40`)**:
  - [test_device_providers.py](file:///C:/Dev/qa-visual-automation/tests/backend/test_device_providers.py) · [test_coordinates.py](file:///C:/Dev/qa-visual-automation/tests/automation/test_coordinates.py): `adbutils` mock 고속/폴백·Black-Box 검증·레지스트리·정규화 좌표·Retina 3x 방향 정렬 단위 테스트 추가.
- **검증 및 독립 리뷰 결과 (2026-12-05)**:
  - Wave 1 pytest (`test_device_providers.py`, `test_coordinates.py`, `test_packaging_contract.py`, `test_devices_api.py`, `test_visual_diff.py`, `--basetemp=.pytest_cache\basetemp`): **242 passed** (2.60s, exit 0).
  - 독립 리뷰 (`reviewer`, `claude-opus-5-5`, read-only):
    - 테스트 리뷰 (`20261205-002958-reviewer-2f1ce4.json`): **verdict: PASS** (`ownership_ok: true`, `verification_honest: true`).
    - 구현 본체 리뷰 (`20261205-003047-reviewer-ddf505.json`): **verdict: PASS** (`ownership_ok: true`, `verification_honest: true`).

### `M2` Wave 2 & Wave 3 (**M2 마일스톤 7/7 전체 완료** — 2026-12-06 완료)
- **완료 항목 (`M2-1b` — Backend, `f60c124` · `2bd3528` · `d7d7919` → `main`)**:
  - [device_manager.py](file:///C:/Dev/qa-visual-automation/backend/app/services/device_manager.py) · [api/v1/devices.py](file:///C:/Dev/qa-visual-automation/backend/app/api/v1/devices.py): 프로바이더 파사드 통합, `GET /api/v1/devices`(`platform`, `include_providers` 하위 호환 유지) 및 `POST /api/v1/devices/{serial}/install-app` 추가.
  - [qa_runner.py](file:///C:/Dev/qa-visual-automation/backend/app/services/qa_runner.py) · [api/v1/qa_runs.py](file:///C:/Dev/qa-visual-automation/backend/app/api/v1/qa_runs.py) · [recorder.py](file:///C:/Dev/qa-visual-automation/backend/app/services/recorder.py) · [openapi.json](file:///C:/Dev/qa-visual-automation/backend/openapi.json): `create_adapter` 통일, 플랫폼별 Baseline 분리(`latest_baselines_by_platform`, `pinned_baselines`), `POST /qa-runs/{run_id}/pin-baseline` · `/promote-baseline`, 정규화 ROI/제외 마스크/교차 해상도 diff, `_execute_step` 라이브 해상도 액션 변환 및 `expected_orientation`(`ORIENTATION_MISMATCH`) 가드, 녹화기 `reference_resolution`/`normalized=True` 내보내기 및 OpenAPI 동기화.
- **완료 항목 (`M2-2b` + `M2-2c` — QA/Agent, `d68ccf9` · `a432a2d` → `main`)**:
  - [scenario_loader.py](file:///C:/Dev/qa-visual-automation/agent/visual_automation/execution/scenario_loader.py) · [vision/diff.py](file:///C:/Dev/qa-visual-automation/agent/visual_automation/vision/diff.py) · [adapters/adb.py](file:///C:/Dev/qa-visual-automation/agent/visual_automation/adapters/adb.py) · [vision/detector.py](file:///C:/Dev/qa-visual-automation/agent/visual_automation/vision/detector.py) · [vision/matching.py](file:///C:/Dev/qa-visual-automation/agent/visual_automation/vision/matching.py) · [execution/runner.py](file:///C:/Dev/qa-visual-automation/agent/visual_automation/execution/runner.py): `reference_resolution`/`expected_orientation`/`ignore_regions`/정규화 액션·ROI 파싱, 제외 마스크 픽셀 마스킹·교차 해상도 diff(`ignored_pixel_ratio`), `adb.py` 미변환 `is_normalized` 거부 가드, 멀티스케일/AKAZE/ORB 폴백 매칭, 실행기 방향 가드 및 [test_scenario_loader_m2.py](file:///C:/Dev/qa-visual-automation/tests/automation/test_scenario_loader_m2.py) · [test_visual_diff.py](file:///C:/Dev/qa-visual-automation/tests/automation/test_visual_diff.py) · [test_m2_runner_and_matching.py](file:///C:/Dev/qa-visual-automation/tests/automation/test_m2_runner_and_matching.py) 추가.
- **완료 항목 (`M2-1b-qa` — QA, `c29a0a7` → `714573a`)**:
  - [test_devices_api.py](file:///C:/Dev/qa-visual-automation/tests/backend/test_devices_api.py) · [test_qa_runs_api.py](file:///C:/Dev/qa-visual-automation/tests/backend/test_qa_runs_api.py): 플랫폼별 Baseline·pin/promote·정규화 실행·`ORIENTATION_MISMATCH` 통합 테스트 추가.
- **완료 항목 (`M2-3a` + `M2-3b` — Frontend, `0291539` · `59f90e4` · `f2eb20d` → `main`)**:
  - [types.ts](file:///C:/Dev/qa-visual-automation/frontend/lib/types.ts) · [api.ts](file:///C:/Dev/qa-visual-automation/frontend/lib/api.ts) · [device-panel.tsx](file:///C:/Dev/qa-visual-automation/frontend/components/live/device-panel.tsx) · [live-helpers.ts](file:///C:/Dev/qa-visual-automation/frontend/components/live/live-helpers.ts) · [live-canvas-roi.tsx](file:///C:/Dev/qa-visual-automation/frontend/components/live/live-canvas-roi.tsx) · [run-execution-panel.tsx](file:///C:/Dev/qa-visual-automation/frontend/components/live/run-execution-panel.tsx) · [run-diff-report.tsx](file:///C:/Dev/qa-visual-automation/frontend/components/live/run-diff-report.tsx) · [live-manager.tsx](file:///C:/Dev/qa-visual-automation/frontend/components/live-manager.tsx) · [scenarios.tsx](file:///C:/Dev/qa-visual-automation/frontend/components/scenarios.tsx) · [globals.css](file:///C:/Dev/qa-visual-automation/frontend/app/globals.css): `!adb_available` iOS 단독 해제(`include_providers=true` 리뷰 수정 반영), AOS/iOS 적응 컨트롤·`@2x/@3x` pt 표시·iOS `BACK` 숨김·Sticky 캔버스 + 상단 `● REC` 바, 조건부 ROI 인스펙터, Watch/Anchor/Ignore 3색 오버레이, 상태바(4%)·홈바(3.5%) 1-클릭 제외 마스크 프리셋, `% + px` 병기, 동일 플랫폼 Baseline 필터 + `[📌 기준선 고정]`/`[⤴ 새 기준선 승격]`, `ORIENTATION_MISMATCH` 경고 칩, [live-m2-3a-3b.test.tsx](file:///C:/Dev/qa-visual-automation/frontend/tests/live-m2-3a-3b.test.tsx) 18건 추가.
- **검증 및 독립 리뷰 결과 (2026-12-06)**:
  - 백엔드/QA pytest (`--basetemp=.pytest_cache/basetemp`): `M2-1b/2b/2c` **247 passed, 3 skipped** · **138 passed, 3 skipped**; `M2-1b-qa` **167 passed, 3 skipped** (exit 0).
  - 프론트엔드 (`M2-3a` + `M2-3b`): `npm.cmd run typecheck` **PASS**, `npm.cmd test` **24 files / 682 tests PASS** (+18 신규), `npm.cmd run build` (`next build --webpack`) **PASS** (exit 0).
  - 독립 리뷰 (`reviewer`, `claude-opus-5-5`, read-only):
    - `M2-1b/2b/2c` (`20261206-011007-reviewer-2c5819.json`): **verdict: PASS** (`ownership_ok: true`, `verification_honest: true`).
    - `M2-1b-qa` (`20261206-161348-reviewer-eeef7b.json`): 백엔드 테스트 건전 확인(`M2-3a`의 `include_providers` 결함은 `M2-3b`에서 수정 완료).
    - `M2-3b` 통합 (`20261206-163354-reviewer-0e96ab.json`): **verdict: PASS** (`ownership_ok: true`, `verification_honest: true`).
  - `NOT_RUN`: 실제 `adbutils`/`cv2`(3건 skipped)/실기기 테스트, 실브라우저 시각 레이아웃 확인.

### `M3` (**iOS 실기기 어댑터 `go-ios` MIT + WDA 6/6 전체 완료** — 2026-12-06 완료)
- **완료 항목 (`M3-1a` — QA/Agent, `552c1c1` → `11992c1`)**:
  - [ios_wda.py](file:///C:/Dev/qa-visual-automation/agent/visual_automation/adapters/ios_wda.py) · [adapters/__init__.py](file:///C:/Dev/qa-visual-automation/agent/visual_automation/adapters/__init__.py) · [visual_automation/__init__.py](file:///C:/Dev/qa-visual-automation/agent/visual_automation/__init__.py) · [test_ios_wda_adapter.py](file:///C:/Dev/qa-visual-automation/tests/automation/test_ios_wda_adapter.py): `IosWdaBlackBoxAdapter`(엄격 Black-Box `/source` 미호출, Loopback `127.0.0.1`/`localhost`/`[::1]` 강제·무프록시·무리다이렉트, Retina `@2x/@3x` 가로/세로 방향 정렬 `px↔pt` 자동 보정, `is_normalized` 거부, `HOME` 허용/`BACK` 거부) + mock 단위 테스트 추가.
- **완료 항목 (`M3-1b` + `M3-1b-qa` — Backend + QA, `ff30b6c` → `38f99c9`, `6af08c1`)**:
  - [pyproject.toml](file:///C:/Dev/qa-visual-automation/pyproject.toml) · [runtime_paths.py](file:///C:/Dev/qa-visual-automation/backend/app/runtime_paths.py) · [scripts/prepare-go-ios.ps1](file:///C:/Dev/qa-visual-automation/scripts/prepare-go-ios.ps1) · [ios_go_ios.py](file:///C:/Dev/qa-visual-automation/backend/app/services/device_providers/ios_go_ios.py) · [test_ios_go_ios.py](file:///C:/Dev/qa-visual-automation/tests/backend/test_ios_go_ios.py): `resolve_go_ios_path()`, `prepare-go-ios.ps1`(zip-slip·reparse·비파괴 스테이징), `GoIosClient`(`shell=False`, UDID/Bundle/IPA 검증, `detect_wintun`, `probe_tunnel_status` — `PLAN-GAP-04`, 포트 포워딩, WDA 실행/종료) + 159건 mock 단위 테스트 추가.
- **완료 항목 (`M3-2a` + `M3-2b` + `M3-2a-qa` — Backend + QA, `441fc43` · `c2c79bc` · `820c52a` · `6856a32` · `e4c4279`)**:
  - [device_providers/ios_wda.py](file:///C:/Dev/qa-visual-automation/backend/app/services/device_providers/ios_wda.py) · [registry.py](file:///C:/Dev/qa-visual-automation/backend/app/services/device_providers/registry.py) · [device_manager.py](file:///C:/Dev/qa-visual-automation/backend/app/services/device_manager.py) · [api/v1/devices.py](file:///C:/Dev/qa-visual-automation/backend/app/api/v1/devices.py) · [api/v1/system.py](file:///C:/Dev/qa-visual-automation/backend/app/api/v1/system.py) · [openapi.json](file:///C:/Dev/qa-visual-automation/backend/openapi.json): `IosWdaProvider` 등록, `GET /api/v1/devices/{serial}/ios-status`, `POST /api/v1/devices/{serial}/ios-wda/restart`, `GET /api/v1/system/diagnostics` `ios` 블록, 확장 `GET /api/v1/devices?include_providers=true`(`os_version`·`screen_size` 포함 + **ADB 미설치 호스트에서도 iOS 기기 유지 수정** `6856a32`), OpenAPI 동기화 및 [test_ios_wda_provider_and_api.py](file:///C:/Dev/qa-visual-automation/tests/backend/test_ios_wda_provider_and_api.py) 51건 추가.
- **완료 항목 (`M3-3a` + `M3-3b` — Frontend + Docs, `ffd7bb9` · `0b03440` · `2c48103` · `2197332`)**:
  - [types.ts](file:///C:/Dev/qa-visual-automation/frontend/lib/types.ts) · [api.ts](file:///C:/Dev/qa-visual-automation/frontend/lib/api.ts) · [ios-setup-guide.tsx](file:///C:/Dev/qa-visual-automation/frontend/components/live/ios-setup-guide.tsx) · [device-panel.tsx](file:///C:/Dev/qa-visual-automation/frontend/components/live/device-panel.tsx) · [live-manager.tsx](file:///C:/Dev/qa-visual-automation/frontend/components/live-manager.tsx) · [system-diagnostics.tsx](file:///C:/Dev/qa-visual-automation/frontend/components/system-diagnostics.tsx) · [globals.css](file:///C:/Dev/qa-visual-automation/frontend/app/globals.css): `UI-UX-05` 3단계 독립 스테퍼(`USB 신뢰 → Wintun 보안 터널 → WDA 127.0.0.1`), 관리자 PowerShell 원클릭 복사 + 3초 자동 폴링(`go-ios` 미설치 시 비가시 무한 폴링 방지 가드 `2197332`), `[WDA 재기동]` 액션, 환경 진단 `iOS (go-ios · WDA)` 카드, [ios-setup-guide.test.tsx](file:///C:/Dev/qa-visual-automation/frontend/tests/ios-setup-guide.test.tsx) (6건) · [ios-diagnostics.test.tsx](file:///C:/Dev/qa-visual-automation/frontend/tests/ios-diagnostics.test.tsx) (7건) 및 [ios-setup-guide.md](file:///C:/Dev/qa-visual-automation/docs/architecture/ios-setup-guide.md) 작성.
- **검증 및 독립 리뷰 결과 (2026-12-06)**:
  - M3 통합 pytest (`test_ios_wda_provider_and_api.py`, `test_ios_go_ios.py`, `test_ios_wda_adapter.py`, `test_devices_api.py`, `test_device_providers.py`, `test_runtime_paths_and_diagnostics.py`, `test_packaging_contract.py`, `--basetemp=.pytest_cache/basetemp`): **503 passed, 3 skipped, 0 xfailed** (13.52s, exit 0).
  - PowerShell DryRun (`scripts/prepare-go-ios.ps1 -DryRun -AllowUnverifiedDownload`): **PASS** (exit 0).
  - `frontend`: `npm.cmd run typecheck` **PASS**, `npm.cmd test` **26 files / 695 tests PASS** (+13 신규 iOS 테스트), `npm.cmd run build` (`next build --webpack`) **PASS** (exit 0).
  - 독립 리뷰 (`reviewer`, `claude-opus-5-5`, read-only):
    - `M3-1a` + `M3-1b` (`20261206-163511-reviewer-377ddf.json`): **verdict: PASS**.
    - `M3-2a` 파트 2 (`20261206-232237-reviewer-5e9579.json`, `20261206-232445-reviewer-5fd860.json`): **verdict: PASS**.
    - `M3-2a-qa` + no-ADB 수정 (`20261206-233158-reviewer-e072b2.json`, `20261206-233419-reviewer-73b1d7.json`): **verdict: PASS**.
    - `M3-1b-qa` + `M3-3a` + `M3-3b` (`20261206-233628-reviewer-c8532c.json` → 폴링 가드 수정 후 `20261206-234038-reviewer-365624.json`): **verdict: PASS** (`ownership_ok: true`, `verification_honest: true`).
  - `NOT_RUN`: 실제 iOS 물리 기기·WDA·`go-ios`·`wintun.dll` 실기 연동, 실브라우저 시각 레이아웃 확인.
- **다음 마일스톤 (`M4` — 마지막 마일스톤 8 WP, 상세 보완 사양은 Part E 참조)**:
  - **M4 Wave 1 (`M4-1a` + `M4-1b` + `M4-4a-part1`)**: `execution/runner.py`(`cancel_check` + `dismiss_popups` 최대 3회 — `PLAN-GAP-05`) + `services/qa_runner.py`(`restart_app`) + `services/qa_job_manager.py`(기기별 Mutex·배치·취소·영속화) + `api/v1/qa_runs.py` (`/qa-runs/jobs`, SSE `/events`, `/cancel`) + `frontend` 배치/SSE 타입·순수 CSS 슬라이더/블링크 Diff 모달·변경/회귀 필터.
  - **M4 Wave 2 (`M4-2a` + `M4-3a` + `M4-3b` + `M4-4a-part2`)**: DB OCR 브리지(`qa_bridge.py` 별도 DB 라우터, `upload_agent(UUIDv5)` + `verification_runs.create_or_replay()`) + Strings Export/Import(`BoundaryMiddleware` multipart 허용 + `Content-Disposition` CORS 노출 + Export 전용 수식 이스케이프 + 원문 무변조 Import + stdlib OOXML 폴백) + 단일 오프라인 HTML Diff 리포트(`jinja2` + `html.escape` 폴백) + 저장소 용량/Pin 보존 휴지통 정리(`PLAN-GAP-03`) + 라이브 3탭 워크벤치·배치 패널·인라인 DB 등록 모달.
  - **M4 Wave 3 (`M4-4b` + `M4-4c` + 전체 회귀)**: Strings I/O UI + Electron 창 크기/위치 복원·접이식 사이드바(`210px↔56px`)·0-프로젝트 1-클릭 샘플 부트스트랩·글로벌 단축키·저장소 정리 UI + M1~M3 리뷰 잔여 경미 항목 일괄 정리 + 격리 PG 17 풀 리그레션·Frontend·Desktop 최종 검증.

---

## Part E. `M4` 착수 전 심층 감사 · 계약 고정 · 기획 보완 (2026-12-07 · Gemini 4 Neon)

실제 저장소 코드(`main` `b05be18`)를 전수 대조해 M1~M3 실제 달성도를 검증하고, `M4` 구현 중 발생할 수 있는 미들웨어·의존성·계약 충돌 7건을 사전에 고정했습니다.

### 1) 마일스톤별 실제 진행도 요약 (2026-12-07 기준)

| 마일스톤 | 범위 | 완료 / 전체 | 달성률 | 최신 검증 증거 (`main`) |
| --- | --- | --- | --- | --- |
| **`M5-Fix`** | P0/P1 패키징·CORS·경로·IPC·번들 스크립트 | **2 / 2** | **100%** | 비DB pytest 587 passed · Desktop `build:app` PASS · PowerShell DryRun PASS |
| **`M1`** | 기준선(`M1-0`) · `0005_project_profiles` · `project_slug` 격리 · Live UI 분리 · 4그룹 IA | **9 / 9** | **100%** | 격리 PG 17 풀 스위트 **904 passed, 18 skipped, 550 subtests** · Vitest 664 PASS · Opus PASS |
| **`M2`** | `MobileDeviceProvider` · `adbutils` · 정규화 좌표·방향 가드·제외 마스크·플랫폼별 Baseline·3색 ROI UI | **7 / 7** | **100%** | pytest 247/167 passed · Vitest **682 passed** (+18) · `next build` PASS · Opus PASS |
| **`M3`** | `IosWdaBlackBoxAdapter` · `go-ios` MIT · Wintun/터널 감지 · `/ios-status` · 3단계 스테퍼 · 진단 카드 · 가이드 문서 | **6 / 6** | **100%** | M3 pytest **503 passed, 3 skipped, 0 xfailed** · Vitest **695 passed** (+13) · `next build` PASS · DryRun PASS · Opus PASS |
| **`M4`** | 비동기 배치/SSE · 팝업 닫기/클린 재시작 · DB OCR 브리지 · Strings I/O · HTML Diff · 저장소 정리 · 데스크톱 폴리싱 | **0 / 8** | **0%** | Wave 1 준비 완료 (직전 시도는 편집 전 5h 한도 중단, `changed=0`) |
| **합계** | **전체 로드맵 (`M1-0` 포함 32 WP / 기능 31 WP)** | **24 / 32** | **75.0%** | 기능 WP 기준 **23 / 31 (74.2%)** 완료 · `main` 깨끗함 (`b05be18`) |

### 2) 코드 대조로 사전 포착한 `M4` 기술 함정 및 확정 설계 (`M4-GAP-01 ~ 07`)

| ID | 대상 WP | 코드상 실제 함정 / 누락 | 확정 보완 설계 (구현 시 필수 준수) |
| --- | --- | --- | --- |
| **M4-GAP-01** | **`M4-3a`** | [middleware.py](file:///C:/Dev/qa-visual-automation/backend/app/api/middleware.py#L95) `BoundaryMiddleware`가 `POST .../screenshots`만 `multipart/form-data`를 허용하고 그 외 모든 `POST`는 `application/json` 강제(`415`). | `BoundaryMiddleware`에서 `POST .../strings/import`도 `multipart/form-data` **또는** `application/json` 모두 허용하도록 확장(기존 21 MiB 상한·`_body_slots` 세마포어 유지). |
| **M4-GAP-02** | **`M4-3a/3b`** | [main.py](file:///C:/Dev/qa-visual-automation/backend/app/main.py#L27) CORS `expose_headers`에 `Content-Disposition` 누락. | `expose_headers`에 `"Content-Disposition"` 추가해 브라우저가 CSV/XLSX/JSON Export 및 오프라인 HTML 리포트 파일명을 정상 수신하도록 보장. |
| **M4-GAP-03** | **`M4-3a/3b`** | 현재 `.venv`에 `openpyxl`·`jinja2` 미설치 확인(`NOT_INSTALLED`). 설치 없이 import하면 즉시 테스트 실패. | `pyproject.toml`에 `openpyxl>=3.1,<4`, `jinja2>=3.1,<4` 추가하되, **`html_report.py`는 `jinja2(autoescape=True)` 우선 + stdlib `html.escape` 폴백**, **`string_io.py`는 `openpyxl` 우선 + stdlib OOXML(`zipfile`+`ET`, zip-bomb/엔트리·크기 상한 포함) 폴백**으로 최소 환경에서도 100% 동작·테스트 가능하게 구현. |
| **M4-GAP-04** | **`M4-2a`** | [qa_runs.py](file:///C:/Dev/qa-visual-automation/backend/app/api/v1/qa_runs.py)는 무DB 라우터이며, [screenshots.py](file:///C:/Dev/qa-visual-automation/backend/app/services/screenshots.py#L140) `upload_agent`는 `client_upload_id` + `AgentScreenshotUpload`를 요구하고 [verification_runs.py](file:///C:/Dev/qa-visual-automation/backend/app/services/verification_runs.py#L508) `create_or_replay`는 `client_run_id`를 요구. | `qa_runs.py`는 무DB로 유지하고 별도 DB 라우터(`backend/app/api/v1/qa_bridge.py` → `router.py` 마운트)로 `POST /api/v1/projects/{project_id}/qa-runs/{run_id}/register-screenshots` 구현. 결정적 UUIDv5(`qa-run:{project_id}:{run_id}:step:{idx}:{sha256}`)로 재실행 멱등성 보장, OCR 프로파일 미가용 시 스크린샷 등록은 유지하고 스텝별 `verification_error`만 부분 보고. |
| **M4-GAP-05** | **`M4-1b`** | `/qa-runs/{run_id}` 와일드카드 경로 충돌 위험 및 strict-JSON 미들웨어의 본문 없는 POST `415` 거부. | `/qa-runs/jobs`, `/qa-runs/jobs/{job_id}`, `/jobs/{job_id}/events`, `/jobs/{job_id}/cancel`은 반드시 `/{run_id}` **앞에** 등록. 프론트엔드·테스트는 `POST .../cancel` 호출 시 항상 `{}` JSON 본문 전송. SSE `GET .../events`는 `_body_slots` 미점유 확인 완료. |
| **M4-GAP-06** | **`M4-3b/4a/4c`** | `PLAN-GAP-03`(디스크 사용량 스택 바 + Pin 보존 비파괴 휴지통 정리 미리보기)과 `UI-UX-03/02`의 **우측 3탭 워크벤치(`[실행·배치 \| 매크로 녹화 \| 변경 리포트]`)** 및 **녹화/배치 중 프로젝트 전환 확인 가드**가 아직 미구현. | 저장소 용량·정리 API(`GET /api/v1/system/storage`, `POST /api/v1/system/storage/cleanup` `dry_run` 기본 `true`, Pin Baseline 제외·오래된 Run만 OS 휴지통 이동)를 `M4-3b`에, UI를 `M4-4c`에 편입. 라이브 3탭 워크벤치와 프로젝트 전환 가드는 `M4-4a`에 명시 편입. |
| **M4-GAP-07** | **`M4-4c`** | M1~M3 Opus 리뷰에서 누적된 경미 `deferred_notes` 정리 필요. | `M4-4c` 최종 폴리싱에서 일괄 해소: ① `ios-setup-guide.tsx:67` `tunnelPending`에 `go_ios_available && admin_command` 가드 정렬, ② `live-manager.tsx` 프로젝트 전환 시 `autoPackageRef`/`autoApkRef` 일관 초기화, ③ `device_providers` `screen_size` HTTP `{width,height}` 변환 경계 문서화, ④ `pyproject.toml` 미사용 `facebook-wda`를 optional extra(`[project.optional-dependencies] ios`)로 이동 검토, ⑤ `tests/backend/test_prototype_ready_slice.py` 등 전체 격리 PG 17 풀 리그레션 재실행. |

### 3) `M4` 고정 JSON 계약 (병렬 구현 시 프론트·백엔드 무충돌 기준)
- **`QaBatchJob` (`POST /api/v1/qa-runs/jobs` → `202`, `GET /api/v1/qa-runs/jobs/{job_id}` → `200`)**:
  `{ job_id, status ("QUEUED"|"RUNNING"|"CANCELLING"|"SUCCEEDED"|"FAILED"|"CANCELLED"|"INTERRUPTED"), serial, platform, project_slug, scenario_filenames, mode, package_name, restart_app, dismiss_popups, run_ocr, ocr_language, repeat_count, total_scenarios, completed_scenarios, current_scenario, current_step_index, current_step_total, current_step_name, run_ids, results: [{ scenario_filename, run_id, status, headline, error }], error, created_at, started_at, finished_at }`
- **SSE (`GET /api/v1/qa-runs/jobs/{job_id}/events`)**:
  `event: job_snapshot | scenario_started | step_progress | scenario_finished | job_cancelling | job_finished` + keepalive `: ping\n\n` + 터미널 상태 시 정상 종료.
- **`POST /api/v1/projects/{project_id}/qa-runs/{run_id}/register-screenshots`**:
  요청 `{ build_id, locale_id, category_id, step_mappings: [{ step_index, situation_id }], project_slug?, trigger_ocr?: bool, profile_id?: string | null }` → 응답 `{ run_id, project_id, registered_count, replayed_count, verification_triggered_count, items: [{ step_index, step_name, situation_id, screenshot_id, screenshot_replayed, verification_run_id, verification_replayed, error }] }`.
- **`GET /api/v1/projects/{project_id}/strings/export` & `POST /api/v1/projects/{project_id}/strings/import`**:
  Export 쿼리 `format=csv|json|xlsx`, `build_id?`, `locale_id?` (Export 셀만 `= + - @ \t \r` 선두 수식 이스케이프 `'` 적용). Import 요청 `multipart/form-data`(`file`, `format`, `build_id`, `locale_id`, `dry_run`, `auto_create_keys`) 또는 JSON 동일 필드 → DB에는 원문 무변조 저장, `dry_run=true` 시 `{ dry_run, created_keys, added, updated, unchanged, errors, preview: [...] }` 반환.
- **`GET /api/v1/qa-runs/{run_id}/report.html`**:
  단일 오프라인 HTML(`Content-Type: text/html; charset=utf-8`, `Content-Disposition: attachment; filename="qa_report_<run_id>.html"`, 외부 CDN/스크립트 0건, PNG Base64 인라인, `autoescape=True`).

### 4) `M4` 권장 병렬 실행 웨이브 (소유 경로 완전 분리 · 건당 ≤ 150초 유지)
- **Wave 1 (3-역할 병렬 `worktree`)**:
  - `qa`: `M4-1a-agent` (`core/models.py` `DismissPopupSpec`, `scenario_loader.py`, `runner.py` `cancel_check` + `dismiss_popups` 최대 3회 + `test_m4_cancel_and_popups.py`)
  - `backend`: `M4-1a-1b` (`qa_runner.py` `restart_app`/취소/진행 콜백, `qa_job_manager.py`, `api/v1/qa_runs.py` `/jobs*`, `api/v1/devices.py` `409 DEVICE_BUSY` + `openapi.json`)
  - `frontend`: `M4-4a-part1` (배치/SSE 타입·API + 순수 CSS `diff-compare-modal.tsx` 슬라이더/블링크 + `run-diff-report.tsx` 변경/회귀 필터 + 테스트)
- **Wave 2 (3-역할 병렬 `worktree`)**:
  - `qa`: `M4-1b-qa` (`tests/backend/test_qa_jobs_api.py` — 배치·기기 Mutex `409`·SSE·취소·재시작 `INTERRUPTED` 복구)
  - `backend`: `M4-2a` + `M4-3b` (`qa_db_bridge.py` + `qa_bridge.py` + `html_report.py` + `templates/qa_diff_report.html` + `main.py` `Content-Disposition` + `system.py` 저장소 용량/Pin 보존 정리)
  - `frontend`: `M4-4a-part2` (`batch-job-panel.tsx` + 헤더 진행 알약 + 라이브 3탭 워크벤치 + 프로젝트 전환 가드 + DB OCR 등록 모달 인라인 `Build`/`Locale`/`Category` 생성)
- **Wave 3 (2-역할 → QA 검증)**:
  - `backend`: `M4-3a` (`pyproject.toml` `openpyxl`/`jinja2` + `middleware.py` multipart + `string_io.py` + `strings.py` Export/Import + `openapi.json`)
  - `frontend`: `M4-4b` (`strings.tsx` CSV/XLSX/JSON Export·`dry_run` Diff 모달·String Key 검색 보조기 + 테스트)
- **Wave 4 (마무리 폴리싱 + 전체 최종 검증)**:
  - `qa`: `M4-2a/3a/3b-qa` (격리 PG 17 `register-screenshots` 멱등성 + Strings I/O 수식 이스케이프/원문 보존/dry_run + HTML autoescape/오프라인 검증)
  - `frontend`: `M4-4c` (`desktop/main/app.ts` 창 크기·위치 복원 + `workspace.tsx` 접이식 사이드바 `210px↔56px`·0-프로젝트 1-클릭 샘플 카드·글로벌 단축키 + `system-diagnostics.tsx` 저장소 정리 UI + `scenarios.tsx` `dismiss_popups` 입력 + `M4-GAP-07` 잔여 정리)
  - **최종 게이트**: 격리 PostgreSQL 17 풀 리그레션(`run_postgres_tests.py`) + `frontend` (`typecheck` · `vitest` · `next build`) + `desktop` (`typecheck` · `build:app`) + Opus 5.5 High 최종 통합 리뷰.

### 5) 운영 위생 메모 (`NOT_RUN` 및 정리 예정)
- **미실행(`NOT_RUN`) 누적 항목**: 실기기(Android/iOS)·실제 `adbutils`/`cv2`/`go-ios`/`wintun.dll`/WDA 연동, 실브라우저/Electron 뷰포트 시각 레이아웃 확인, `tests/backend/test_desktop_bootstrap_entry.py`(`crypto-target` 별도 PYTHONPATH 필요).
- **병합 완료 Worktree 누적**: `.agents/orchestra/worktrees/`에 M1~M3 과거 병합 완료 worktree가 누적되어 있으나 삭제 금지 규칙에 따라 자동 삭제하지 않았으며, 필요 시 사용자 승인 하에 휴지통 이동 또는 `git worktree prune`으로 정리할 수 있습니다.

### 6) `M4` Wave 1 진행 및 최초 듀얼 리뷰(Neon High 완료 / Opus 5.5 High `03:00 KST` 대기 — 2026-12-07)
- **듀얼 독립 리뷰 체계 도입 (`3f712bb`)**: `neon-reviewer`(Gemini 4 Neon High, 읽기 전용) + `reviewer`(Claude Opus 5.5 High, 읽기 전용) 병렬 듀얼 게이트 활성화.
- **M4 Wave 1 구현·병합 현황 (`3bde6fc`, `fb26db7`, `e85e0df`, `138ae91`, `9ccddea`, `23a8759`, `b2dbf2c`)**:
  - `M4-1a-agent` (`qa`): [popups.py](file:///C:/Dev/qa-visual-automation/agent/visual_automation/execution/popups.py)(최대 3회 예산 독립 모듈), [runner.py](file:///C:/Dev/qa-visual-automation/agent/visual_automation/execution/runner.py)(`cancel_check`·`CANCELLED_REASON`), [models.py](file:///C:/Dev/qa-visual-automation/agent/visual_automation/core/models.py)(`DismissPopupSpec`), [detector.py](file:///C:/Dev/qa-visual-automation/agent/visual_automation/vision/detector.py)(`evaluate_anchor`), [scenario_loader.py](file:///C:/Dev/qa-visual-automation/agent/visual_automation/execution/scenario_loader.py), [test_m4_cancel_and_popups.py](file:///C:/Dev/qa-visual-automation/tests/automation/test_m4_cancel_and_popups.py) — 자동화 스위트 **전원 PASS**, Neon High 리뷰 **양호**.
  - `M4-1a-1b` (`backend`): [qa_runner.py](file:///C:/Dev/qa-visual-automation/backend/app/services/qa_runner.py), [qa_job_manager.py](file:///C:/Dev/qa-visual-automation/backend/app/services/qa_job_manager.py), [api/v1/qa_runs.py](file:///C:/Dev/qa-visual-automation/backend/app/api/v1/qa_runs.py), [api/v1/devices.py](file:///C:/Dev/qa-visual-automation/backend/app/api/v1/devices.py), [openapi.json](file:///C:/Dev/qa-visual-automation/backend/openapi.json)(66 paths).
  - `M4-4a-part1` (`frontend`): [types.ts](file:///C:/Dev/qa-visual-automation/frontend/lib/types.ts), [api.ts](file:///C:/Dev/qa-visual-automation/frontend/lib/api.ts), [diff-compare-modal.tsx](file:///C:/Dev/qa-visual-automation/frontend/components/live/diff-compare-modal.tsx), [run-diff-report.tsx](file:///C:/Dev/qa-visual-automation/frontend/components/live/run-diff-report.tsx), [globals.css](file:///C:/Dev/qa-visual-automation/frontend/app/globals.css), [diff-compare-modal.test.tsx](file:///C:/Dev/qa-visual-automation/frontend/tests/diff-compare-modal.test.tsx) — `typecheck` **PASS**, **Vitest 27 files / 725 tests (+30) PASS**, `next build --webpack` **PASS**.
- **로컬 검증 & Neon High 독립 리뷰 결과 (`CHANGES_REQUESTED`, 8건 `must_fix`)**:
  - `pytest` 결과: 207 passed, 3 skipped, **18 failed**(`test_qa_runs_api.py` — `qa_runner.py:1278` `bool` `dismiss_popups` 오전달 원인 확인).
  - Neon High 독립 리뷰(`19eac427`) 포착 필수 수정 8건:
    1. `qa_runner.py:1278`: `spec.dismiss_popups if dismiss_popups else ()` + 스텝 단위 공유 `PopupDismissalBudget(3)` 전달
    2. `qa_runner.py:932`: 협력적 취소(`cancel_check`) 분할 sleep·`_restart_or_launch`/`_await_orientation`/`perform_action` 직전 검사·취소 시 fallback 캡처/diff/OCR 스킵·`progress` `"CANCELLED"` 발행
    3. `frontend/lib/types.ts:65`: `QaBatchJob.current_step_index`/`current_step_total`을 `number | null`로 백엔드 실제 응답과 정렬(+ `QaRunStatus` `"CANCELLED"`)
    4. `backend/app/api/v1/qa_runs.py:23`: `ExecuteRequest`에 `restart_app`·`dismiss_popups` 필드 추가 및 `openapi.json` 갱신
    5. `qa_runner.py:826` + `run-diff-report.tsx:61`: `CANCELLED` 비교 실행의 기준선 승격 차단
    6. `qa_job_manager.py:342`: `with job.cond:` 안에서 `QUEUED -> RUNNING` 원자 전환(취소 `CANCELLING` 덮어쓰기 레이스 제거)
    7. `qa_job_manager.py:408` + `devices.py`/`qa_runs.py`: 커스텀 `runs_root` 전달 + 동기 `/execute` 및 기기 변경 라우트(`/launch`, `/install-*`, `/ios-wda/restart`) `409 DEVICE_BUSY` Mutex 보호
    8. `tests/backend/test_qa_job_manager.py`: 배치 잡/SSE/Mutex `409`/재시작 `INTERRUPTED` 복구 전용 테스트 작성 및 실행(`NOT_RUN`)
- **8건 수정 + Mutex 선해제 레이스 보강 완료 (`02d8748`, `implemented_by: conductor/gemini-4-neon`)**:
  - 사용자 직접 요청(`22:37 KST`)에 따라 위 8건 전량 수정([qa_runner.py](file:///C:/Dev/qa-visual-automation/backend/app/services/qa_runner.py), [qa_job_manager.py](file:///C:/Dev/qa-visual-automation/backend/app/services/qa_job_manager.py), [api/v1/qa_runs.py](file:///C:/Dev/qa-visual-automation/backend/app/api/v1/qa_runs.py), [api/v1/devices.py](file:///C:/Dev/qa-visual-automation/backend/app/api/v1/devices.py), [openapi.json](file:///C:/Dev/qa-visual-automation/backend/openapi.json), [types.ts](file:///C:/Dev/qa-visual-automation/frontend/lib/types.ts), [run-diff-report.tsx](file:///C:/Dev/qa-visual-automation/frontend/components/live/run-diff-report.tsx), [diff-compare-modal.test.tsx](file:///C:/Dev/qa-visual-automation/frontend/tests/diff-compare-modal.test.tsx), [test_qa_job_manager.py](file:///C:/Dev/qa-visual-automation/tests/backend/test_qa_job_manager.py)) + 스트레스 검증 중 포착된 `QaJobManager._run` `finally:` 블록의 터미널 상태 노출 전 Mutex 선해제 보강 완료.
  - **최신 로컬 검증 (전부 PASS)**:
    - `pytest` (`tests/automation/` + 비DB 백엔드 13개 스위트): **999 passed, 8 skipped, 0 failed** (16.09s)
    - `tests/backend/test_qa_job_manager.py` 5회 연속 스트레스 실행: **5/5 PASS (각 8 passed)**
    - `frontend`: `tsc --noEmit` **PASS**, **Vitest 27 files / 726 tests PASS**, `next build --webpack` **PASS**
    - `NOT_RUN`: PostgreSQL 17 DB 의존 pytest 스위트(이번 커밋에 DB 스키마/ORM 변경 없음, Wave 2에서 격리 PG 실행 예정).
  - **Neon High 독립 Read-Only 재리뷰 (`19eac427`)**: **`PASS`** (`must_fix: []`, 8건 전량 해결 + Mutex 선해제 안전성 확인; `run-diff-report.tsx:102` 툴팁 문구 폴리싱 1건은 Wave 2 `deferred_notes`로 기록).
- **듀얼 독립 리뷰 정족수 최종 완료 (`DONE` — 2026-12-07 22:57 KST)**:
  - **Neon High 독립 재리뷰 (`19eac427`)**: **`PASS`** (`must_fix: []`).
  - **Claude Opus 5.5 High 독립 리뷰 (`20261207-225444-reviewer-666fb4`, `actual_model: claude-opus-5-5`, 26 turns)**: **`PASS`** (`must_fix: []`, `ownership_ok: true`, `verification_honest: true`).
  - **M4 Wave 1 (`M4-1a-agent`, `M4-1a-1b`, `M4-4a-part1`) 3/3 `DONE`** (누적 27 / 32 WP = **84.4%**, 기능 26 / 31 WP = **83.9%**). Opus/Neon `deferred_notes`(장시간 기기 뮤테이션 라우트 `acquire_device` 승격, `runner.py` 팝업 탭 직전 `cancel_check`, `run-diff-report.tsx:102` 툴팁, `DiffCompareModal` heatmap 탭 폴백)는 Wave 2에 반영합니다.
