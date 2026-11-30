# Visual Automation Module Architecture (Phase 4–7)

작성일: 2026-11-30  
적용 범위: `agent/` (Phase 4 `AUTO-001`, Phase 5 `RECORD-001`, Phase 6 `GRAPH-001`, Phase 7 `INTEGRATION-001`)

## 1. 모듈 분리 원칙
1. **공통 처리 vs 게임/플랫폼 어댑터 분리**: 스크린샷 캡처·시각 매칭·상태 판별·제한 폴링·체크포인트 업로드는 공통 모듈에 두고, 디바이스/게임별 연결은 `adapters/` 인터페이스로 격리한다.
2. **캡처 · 분석 · 실행 경계 분리**:
   - `adapters/`는 원시 화면 캡처와 허용된 입력 실행만 담당한다(판정·스풀 쓰기 금지).
   - `vision/`은 이미지 바이트와 앵커 정의를 받아 상태 판정 결과만 반환한다(디바이스 I/O 금지).
   - `execution/`은 어댑터와 비전을 조합해 제한 폴링·체크포인트 전달·디버그 저장을 오케스트레이션한다.
3. **Black Box 기본 정책 & 소스 보유 게임 확장성**:
   - 기본 경로는 `AdbBlackBoxAdapter`(`adb devices`, `screencap`, `tap`/`swipe`/`keyevent`/`text` 전용, `shell=False`, 게임 내부 API/메모리/후킹 금지)로 강제한다.
   - 소스 보유 게임용 선택 어댑터는 `adapters/base.py`의 `ExternalGameAdapterBase`를 구현해 별도 어댑터 모듈(`adapters/<game>.py`)로 플러그인 추가하되, 기본 실행은 `enforce_black_box_adapter`가 명시적 옵트인 없이 차단한다.
4. **Phase 2 업로더 계약 보존**:
   - 체크포인트는 반드시 Phase 2 `Producer` + `BindingGuard`로 `captures/pending/<uuid>/`에 원본 무손실 게시한다.
   - `debug_dir`, `recordings_dir`, `failure_dir` 등 보조 출력은 반드시 `spool_root` 바깥 경로로 격리한다.

---

## 2. 패키지 / 모듈 구조

```text
agent/
  __init__.py
  __main__.py                       # 통합 CLI 라우터 (`python -m agent <cmd>`)
  screenshot_upload/                # Phase 2 오프라인 스풀 업로더 (기존 유지)
  visual_automation/
    __init__.py                     # 최상위 공개 API re-export (하위 호환 유지)
    __main__.py                     # `python -m agent.visual_automation` 진입점
    cli.py                          # Phase 4~6 통합 CLI 서브커맨드
    ocr_hook.py                     # 선택적 `worker.ocr` 어댑터 연동 훅
    core/                           # [Phase 4 공통] 모델·오류 계약
      __init__.py
      errors.py                     # VisualAutomationError 계층
      models.py                     # InputAction, AnchorSpec, StateSpec, ScenarioSpec 등
    adapters/                       # [Phase 4 연결 계층] 디바이스·게임 어댑터
      __init__.py
      base.py                       # DeviceAdapter, ExternalGameAdapterBase, enforce_black_box_adapter
      adb.py                        # AdbBlackBoxAdapter (allowlist, 메타문자/길이 가드)
    vision/                         # [Phase 4 분석 계층] 템플릿 매칭·상태 판별
      __init__.py
      matching.py                   # OpenCvTemplateMatcher, PillowTemplateMatcher, clamp_unit_score
      detector.py                   # StateDetector, OcrHook, required/optional/forbidden/uncertain
    execution/                      # [Phase 4 실행 계층] 시나리오·폴링·체크포인트
      __init__.py
      scenario_loader.py            # JSON + YAML 로더, 경로 이탈/NUL/symlink 차단
      checkpoint.py                 # UploadSpoolCheckpointSink, assert_path_outside_spool, 디버그 저장
      runner.py                     # ScenarioRunner, bounded polling (timeout/interval/max_attempts)
    recording/                      # [Phase 5 전담] Record & Replay + 초안 생성
      __init__.py
      recorder.py                   # ActionRecorder, load_recording (이미지 SHA-256 무결성 검증)
      replayer.py                   # RecordingReplayer (전/후 상태 검증, --allow-unlabeled-after)
      draft_generator.py            # 템플릿 후보·candidates.json·scenario_draft.json 생성
    graph/                          # [Phase 6 전담] State Graph & goto_state
      __init__.py
      state_graph.py                # StateGraph, Dijkstra 최소 비용 경로 탐색, JSON/YAML/candidates 로더
      navigator.py                  # StateNavigator, goto_state, 제한 복구·진단 리포트
scenarios/
  example.yaml                      # Phase 4 시나리오 예제 (`python -m agent run-scenario scenarios/example.yaml`)
```

---

## 3. 단계별 모듈 완성 계획 (Phase 4 → 5 → 6 → 7)

| Phase | 대상 모듈 | 완료 기준 및 핵심 보완 항목 |
| --- | --- | --- |
| **Phase 4** (`AC-P4-01..04`) | `agent/__main__.py`, `core/`, `adapters/`, `vision/`, `execution/`, `cli.py`, `scenarios/example.yaml` | ① Phase 4 코드를 `core/`·`adapters/`·`vision/`·`execution/`으로 모듈화 ② 통합 CLI(`python -m agent`) 라우터 추가 ③ `screenshot`, `detect-state`, `run-scenario` 서브커맨드 및 YAML 시나리오 로딩 지원 ④ `tests/automation/` + 실제 OpenCV 4.10 스모크 통과 |
| **Phase 5** (`AC-P5-01..03`) | `recording/` (`recorder.py`, `replayer.py`, `draft_generator.py`), `cli.py` | ① `recording/` 패키지로 분리 ② `record` CLI 서브커맨드 추가 ③ `load_recording` 이미지 SHA-256 무결성 검증 추가 ④ `replayer.py` 및 CLI에 `--allow-unlabeled-after` 옵션 및 양방향 테스트 보강 |
| **Phase 6** (`AC-P6-01..03`) | `graph/` (`state_graph.py`, `navigator.py`), `cli.py` | ① `graph/` 패키지로 분리 ② 저장된 네비게이션 리포트 JSON의 `report_path` 일관 기록 수정 ③ `goto-state` CLI에 `--candidates` 입력 지원 및 Phase 5 `candidates.json` → `StateGraph` → `goto_state` 실전 E2E 테스트 추가 |
| **Phase 7** (`AC-P7-01..04`) | `tests/integration/`, `docker-compose.yml` | ① 모듈화 반영 후 크로스 컴포넌트 E2E 회귀 ② Docker Desktop 격리 PG 17 기반 `--run-live-db` 실DB E2E 실행(0 skipped) ③ `docs/phases/phase-4..7.md` 완료 근거 문서화 |

---

## 4. 의존 방향 규칙 (순환 참조 금지)
- `core` → 외부 의존 없음 (표준 라이브러리만)
- `adapters` → `core`
- `vision` → `core` (선택적 `cv2`/`numpy`/`PIL`)
- `execution` → `core`, `adapters`, `vision`, `agent.screenshot_upload` (Phase 2 계약)
- `recording` → `core`, `adapters`, `vision`, `execution`
- `graph` → `core`, `adapters`, `vision`, `execution`, `recording`(선택적 candidates 입력)
- `cli` / `agent.__main__` → 모든 하위 모듈 조율 진입점
- **금지**: `agent/visual_automation/**`가 `backend/**`, `frontend/**`, 게임 내부 API/메모리 모듈을 직접 import하지 않는다.
