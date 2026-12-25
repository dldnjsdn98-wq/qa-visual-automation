# iOS 실기기 Black-Box QA 자동화 설정 가이드 (`M3` · `go-ios` MIT + `WebDriverAgent`)

이 문서는 **QA Visual Automation**에서 iOS 17/18 실기기를 **완전 Black-Box 방식**(스크린샷 캡처 + 좌표 기반 터치/스와이프/홈 버튼 + `.ipa` 설치/실행/종료, WDA `/source` 접근성 트리 미사용)으로 연결하기 위한 Windows/macOS 설정 절차와 진단 방법을 정리합니다.

---

## 1. 아키텍처 및 라이선스 경계

| 구성 요소 | 역할 | 라이선스 | 보안·동작 경계 |
| --- | --- | --- | --- |
| [`danielpaulus/go-ios`](https://github.com/danielpaulus/go-ios) (`ios.exe` / `ios`) | USB 기기 조회, iOS 17+ RSD 보안 터널, 포트 포워딩, `.ipa` 설치, WDA 실행 | **MIT** | `shell=False` 서브프로세스, UDID/Bundle ID/`.ipa` 경로 엄격 검증 |
| [`appium/WebDriverAgent`](https://github.com/appium/WebDriverAgent) | 기기 내 HTTP 포인터/스크린샷 에이전트 | **BSD-3-Clause** | **Loopback(`127.0.0.1` / `localhost` / `[::1]`) 전용**, `/source`·`/element` 호출 금지 |
| `IosWdaBlackBoxAdapter` | 스크린샷 물리 픽셀(`px`) ↔ WDA 논리 포인트(`pt`, `@2x/@3x`) 및 가로/세로 방향 자동 보정 | 프로젝트 내부 | `agent/visual_automation/adapters/ios_wda.py` |
| `IosWdaProvider` | 플랫폼 중립 `MobileDeviceProvider` 구현 + 3단계 준비 상태 조회 | 프로젝트 내부 | `backend/app/services/device_providers/ios_wda.py` |

> **참고**: Android ADB가 설치되어 있지 않은 PC에서도 `GET /api/v1/devices?include_providers=true`와 라이브 스튜디오가 iOS 단독 모드로 정상 동작합니다.

---

## 2. 1단계 — `go-ios` 바이너리 준비

### Windows (PowerShell)
저장소의 비파괴 스테이징 스크립트로 `desktop/resources/go-ios/ios.exe`를 준비합니다.

```powershell
# 1) 드라이런으로 다운로드 대상 URL과 경로 확인
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/prepare-go-ios.ps1 -DryRun -AllowUnverifiedDownload

# 2) SHA256 검증과 함께 실제 스테이징 (오프라인 zip은 -ArchivePath 사용)
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/prepare-go-ios.ps1 -ExpectedSha256 <SHA256_HEX>
```

런타임은 아래 우선순위로 `go-ios` 바이너리를 탐색합니다(`backend/app/runtime_paths.py:resolve_go_ios_path`):
1. `QA_GO_IOS_PATH` 환경 변수 (일반 파일만 허용, 심볼릭 링크/reparse 거부)
2. `<QA_BUNDLE_ROOT>/runtime/go-ios/ios(.exe)`
3. `<QA_APP_DATA_DIR>/runtime/go-ios/ios(.exe)`
4. `<REPO_ROOT>/desktop/resources/go-ios/ios(.exe)`
5. 시스템 `PATH`의 `ios` 또는 `go-ios`

---

## 3. 2단계 — iOS 17+ 보안 터널 (`PLAN-GAP-04` · Windows Wintun)

iOS 17 이상 실기기는 개발자 서비스(WDA 실행·앱 제어)를 위해 보안 RSD 터널이 필요합니다.

1. **기기 측 사전 준비**:
   - iOS 설정 → `개인정보 보호 및 보안` → **개발자 모드(Developer Mode)** 켜기 및 재부팅
   - PC와 USB 연결 후 기기 화면의 **"이 컴퓨터를 신뢰하시겠습니까?"** 승인
2. **Windows 전용 `wintun.dll` 배치**:
   - WireGuard 공식 `wintun.dll` (`amd64`)을 `ios.exe`와 같은 폴더(`desktop/resources/go-ios/wintun.dll` 또는 `System32`)에 배치합니다.
3. **관리자 권한 터널 기동 (Windows)**:
   - 앱은 스스로 권한 상승을 수행하지 않으며, **라이브 스튜디오 3단계 가이드** 및 **환경 진단 화면**에서 복사 가능한 관리자 PowerShell 명령을 제공합니다.
   - 예:
     ```powershell
     Start-Process -Verb RunAs powershell -ArgumentList '-NoExit','-Command','& "C:\Dev\qa-visual-automation\desktop\resources\go-ios\ios.exe" tunnel start'
     ```
   - 터널을 기동하면 백엔드가 `127.0.0.1:60105/tunnels`를 자동 감지하고, UI의 **3초 자동 폴링**이 즉시 초록 상태(`실행 중`)로 전환합니다.

---

## 4. 3단계 — WebDriverAgent (WDA) 기동 및 확인

1. macOS Xcode에서 `appium/WebDriverAgent`의 `WebDriverAgentRunner` 타깃을 개발자 서명으로 iOS 기기에 1회 설치합니다(기본 번들 ID: `com.facebook.WebDriverAgentRunner.xctrunner`).
2. `go-ios` 포트 포워딩(`127.0.0.1:8100 -> device:8100`)과 WDA 기동은 UI의 **[WDA 재기동]** 버튼(`POST /api/v1/devices/{serial}/ios-wda/restart`)으로 트리거할 수 있습니다.
3. iOS 기기는 물리 `BACK` 키가 없으므로 UI에서 `뒤로(BACK)` 버튼이 자동으로 숨겨지며, 백엔드 API도 `BACK` 키 이벤트를 `400`으로 거부합니다(`HOME` 버튼 지원).

---

## 5. 진단 API 및 UI 확인 경로

| 경로 / 화면 | 용도 |
| --- | --- |
| `GET /api/v1/system/diagnostics` (`ios` 블록) | `go-ios`·`wintun.dll` 경로, 터널 실행 여부, 관리자 명령, 연결된 iOS 기기 수 전역 진단 |
| `GET /api/v1/devices?include_providers=true` | Android·iOS 통합 기기 목록, `providers` 상태, `os_version`, `scale_factor`, `capabilities` |
| `GET /api/v1/devices/{serial}/ios-status` | 개별 기기의 3단계 준비 상태(`usb_connected`/`trusted` → `tunnel_running` → `wda_reachable`/`ready`) |
| `POST /api/v1/devices/{serial}/ios-wda/restart` | `{"bundle_id": "..."}` (생략 시 `{}` 기본 WDA 번들)로 WDA 재기동 |
| **UI → 환경 진단** (`#/diagnostics`) | `iOS (go-ios · WDA)` 카드 및 Windows 터널 관리자 명령 1-클릭 복사 |
| **UI → 라이브 스튜디오** (`#/live`) | iOS 기기 선택 시 3단계 준비 스테퍼(`IosSetupGuide`) + 미준비 시 3초 자동 폴링 |

---

## 6. 좌표 및 기준선 주의사항

- **Retina `px ↔ pt` 자동 변환**: WDA `/screenshot`은 물리 픽셀(예: `@3x` `1179×2556`)을 반환하고, 터치/스와이프 W3C 포인터 액션은 논리 포인트(`393×852`)를 기대합니다. `IosWdaBlackBoxAdapter`가 스크린샷 방향에 맞춰 논리 화면 크기를 자동 정렬해 변환합니다.
- **가로형 게임 화면 회전 가드**: 시나리오에 `expected_orientation: landscape`와 `ignore_regions`(상단 상태바 4% · 하단 홈바 3.5%)를 지정하면 회전 불일치 시 `ORIENTATION_MISMATCH`로 안전 실패하며, 동적 OS 바 노이즈를 Diff에서 제외합니다.
- **플랫폼별 Baseline 격리**: Android와 iOS 기준선은 `scenario_filename:platform` 단위로 분리 저장되며, `[📌 기준선 고정]`과 `[⤴ 현재 결과를 새 기준선으로 승격]`을 독립적으로 관리할 수 있습니다.
