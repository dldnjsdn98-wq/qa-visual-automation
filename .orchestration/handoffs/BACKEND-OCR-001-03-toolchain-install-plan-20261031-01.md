# BACKEND-OCR-001 /03 — B 최소 설치계획 delta

**PREPARATION_SUBMITTED / EXECUTION_HOLD / NOT_EXECUTABLE.** 담당03, 상, requested `gpt-6.1-sol/high`, actual **unverified**. 추가 공식 문서 확인: 2026-10-31 20:39:05 KST. host 관측 시각이 아니다.

10/18·10/30 자율정책과 이번 PM 정정에 따라 **B 문서 준비는 이미 승인된 내부 작업**이다. A 기존 기록은 선택 입력이며 B 준비의 선행조건이 아니다. 계획 준비 동의 질문·직접 사용자 질문·WAIT_USER 전환을 하지 않는다. 이전 선택안의 B 준비 동의 요청 부분은 이번 정정으로 대체하며 원본은 보존한다.

기존 [선택안](BACKEND-OCR-001-03-toolchain-acquisition-options-20261031-01.md) SHA256 `5da2769a1f7aac63e96c225e66aa762aa7700fbea1a05e7522ec550e0d9ac956` 및 08 방향 검토 SHA256 `3a2f528f591abdbebebedd394646fb2538fd1c30e3197a14fd7ac8781fb4d311`의 구성·요구·영향 표는 재사용한다. 아래는 실행 구체화에 필요한 남은 delta다. Windows x64/CPython3.12.10/host MT·delay-load 요구와 compiler/SDK 실제값 null은 변하지 않는다.

## 공개 근거로 고정한 범위

- 제품: **Visual Studio Build Tools 2022 / Current / 17.14.44 / build 17.14.37827.9**, 공식 release-history의 **2026-10-29 행, Fixed-version Bootstrappers의 Build Tools 링크**를 취득 출처로 지정한다. Evergreen/VS2026/다른 edition으로 치환하지 않는다. 해당 바이너리 링크를 열거나 다운로드하지 않았다. 이 공개 행의 제품 버전은 실제 host 설치값이 아니다.[1]
- 요청 component IDs는 기존 두 개로 고정한다: `Microsoft.VisualStudio.Component.VC.14.44.17.14.x86.x64`, `Microsoft.VisualStudio.Component.Windows11SDK.26100`. x64 host/target, 추가 언어 후보는 `en-US` 하나다. 전체 workload/recommended/optional/ARM 등 추가는 하지 않는다. MSVC/SDK exact servicing payload는 이 ID만으로 고정되지 않는다.
- 추천 취득 방식은 **선택 component만 담은 로컬 layout → 그 layout으로 설치**다. layout을 두는 이유는 설치 전에 실제 catalog·필수 종속·payload 목록/크기를 동결하기 위해서다. 전체 offline layout은 만들지 않는다.[3]
- **고정 제품 bootstrapper ≠ 고정 Installer 엔진.** 공식 문서상 최근 bootstrapper는 최신 Installer를 사용한다. Installer 자체 artifact/version과 기존 shared Installer 영향도 취득 단계에서 확인·고정해야 한다. `--noweb`도 모든 update 확인 통신을 차단한다고 보장하지 않는다.[2]

## 대상과 artifact 확정 방식

경로 후보는 `${STAGE_ROOT}` = `C:\DevTools\VS2022-17.14.44-staging`, `${LAYOUT_ROOT}` = `C:\DevTools\VS2022-17.14.44-layout`, `${BT_ROOT}` = `C:\DevTools\VS2022-BT-17.14`다. **모두 제안값이며 존재/비어 있음/쓰기 권한/여유 용량/사용 허용은 UNKNOWN**이다. 지금 생성·조회하지 않는다. 소스·spool·DB·운영 데이터 위치를 설치 대상으로 쓰지 않는다. 기존 instance 경로를 재사용하도록 추측하지 않는다.

다운로드 승인이 구체화되면 위 공식 release-history 행에서 취득할 URL·redirect 종착지·파일명/bytes/서명/제품 버전/SHA256을 기록한다. **현재 다운로드 URL 전문·bytes·hash·signature는 UNKNOWN**이다. URL 경로의 임의 문자열을 hash로 취급하지 않는다. 승인된 취득 후 Microsoft 서명·공식 출처·17.14.44 제품 대응을 확인하고 취득 bytes의 SHA256을 고정한다. 독립적으로 제공되는 vendor digest가 있으면 대조하되 있다고 가정하지 않는다. 자체 계산 hash만으로 진위를 증명하지 않는다.

layout 취득 후 catalog/channel manifest/response 설정과 Installer·compiler/linker·SDK payload 각각의 identity/version/bytes/hash, 선택 두 component의 **vendor-required dependency closure**, download 합계와 drive별 install/cache/temp 요구를 기록한다. layout verify와 출처 검증이 별개임을 유지한다. 정확 dependency closure는 공개 component 표만으로 알 수 없어 **UNKNOWN**이며 bootstrapper 실행 전에 이미 확보됐다고 주장하지 않는다. 취득된 payload에 필요한 core/MSBuild/UCRT/redist 등이 포함되면 그 근거를 남기고, unrelated workload·optional 항목·제품 version drift가 있으면 설치로 진행하지 않는다.

`${SDK_ROOT}`, shared Installer/tools, package cache, `%TEMP%`의 실제 위치·변경량도 UNKNOWN이다. 기존 shared/cache 위치를 강제 재배치하지 않는다. `--path shared/cache`나 cache 삭제 옵션은 초안에 넣지 않는다. 표준 system/shared 위치에도 쓰기가 발생할 수 있어 `${BT_ROOT}`만의 격리 설치라고 승인받을 수 없다. 정확 위치와 영향은 관리 담당 기존 기록 또는 **별도로 범위를 고정한 후속 preflight**에서 해결해야 하며 지금 host 조회를 허용하는 문장이 아니다.

## 단계별 행동·목적·영향·중단 조건

| 단계 | 준비된 정확 행동과 목적 | 실행 전 조건 / 중단 조건 |
| --- | --- | --- |
| 0. 입력 결합 | 아래 한 번의 입력 패킷에서 실제 허용 host/경로·관리 책임·권리·예산 범위를 받는다. 공개 문서 작업은 완료했으며 A 기록을 기다리지 않는다. | 관리자 실행 가능성, OS 지원, 기존 instance 충돌, drive별 용량은 아직 UNKNOWN. 검증 방법/정확 대상이 정해지기 전 포괄 host 조사 금지. |
| 1. bootstrapper 취득 | 해당 fixed-release Build Tools 파일 **하나**를 승인된 staging에 취득하고 identity/signature/hash를 확인한다. 이 단계는 다운로드이며 아직 bootstrapper를 실행하지 않는다. | URL/허용 목적지/용량 상한·시간·owner가 확정되어야 활성화 가능. 출처·서명·제품 불일치, 승인 밖 redirect/쓰기/권한 차단이면 중단. 대체 mirror/패키지관리자로 fallback하지 않는다. |
| 2. 선택 layout 취득 | 아래 D 초안으로 선택 두 component와 vendor 필수 종속을 취득한다. 이것은 **bootstrapper 실행**이며 단순 문서 준비·단순 파일 다운로드가 아니다. 별도 실행 범위에 Installer 초기화/자체 업데이트·system/cache 영향이 포함되어야 한다. | 관리자·라이선스·공유 Installer 영향·예산 확인 전 실행 불가. 제품/선택 drift, 추가 권한/인증서/보안 변경 요구, 기존 install 변경 요구, 부족 용량, 검증 실패면 후속 설치 중단. layout 생성이 host에 무영향이라고 가정하지 않는다. |
| 3. 설치 경계 확인 | 취득 manifest/closure/크기/실제 경로를 고정하고 D 결과 종료를 확인한 뒤 PM 최소 독립 검토로 I 명령의 정확 bytes·인수를 확정한다. 새 대형 문서/helper/task는 만들지 않는다. | 필수 payload 미확정·예산 초과·기존 shared 설치 보존 불명·권리 미확정이면 HOLD. A 기록 부재만으로 HOLD하지 않는다. D 승인만으로 I를 활성화하지 않는다. |
| 4. 설치 I | 동결 layout의 동일 component를 `${BT_ROOT}`에 설치하는 아래 I 초안을 사용한다. 목적은 compiler/linker/SDK 공급이며 Python 재설치·native build는 포함하지 않는다. | 별도의 정확 설치 승인 및 조건 충족 후 1회만 활성화 후보. 기존 instance modify/update/uninstall/repair/rollback·강제 종료·자동 재시작은 포함하지 않는다. 기존 instance와 충돌하거나 공유 구성 변경을 승인 범위로 설명할 수 없으면 실행 전 HOLD. |
| 5. 종료 인계 | 실행 담당이 owned invocation·종료 code·설치 로그의 안전한 요약·실제 설치 identity를 기록한다. 필요 후속 metadata는 새로운 정확 범위로 준비한다. | `--wait`가 있어도 확인되지 않은 잔존 실행에 겹치지 않는다. exit0은 설치 명령 완료 범위만, 3010은 재시작 전 사용 HOLD, 1641은 예상 밖 reboot 사건으로 보고한다. 실패/UNKNOWN은 재시도·정리·수리·빌드로 이어가지 않는다.[2] |

실행시간 상한 후보는 단계1 취득 15분, D 60분, I 60분이며 실제 예산·환경에 맞춰 **활성화 전 고정**해야 한다. 각각 1회 제안, 자동 retry 없음. 시간 만료는 스케줄링/후속 진행 중단 조건이며 진행 중 vendor installer를 강제 kill하는 허가가 아니다. 잔존 여부·종료를 확인하지 못하면 UNKNOWN/NO_OVERLAP으로 인계하고 기존 소진 호출이나 새 ID로 재시작하지 않는다. Installer in-use/다른 설치 진행/권한 필요 결과도 owner 조치 대상으로 남기며 force·계정/ACL 변경으로 해결하지 않는다.

## 명령 초안 — NOT_EXECUTABLE

아래는 **문법 검토용**이다. 모든 `<...>`는 미확정 치환값이며, 파일도 아직 없다. 그대로 실행하지 않는다. 정확 shell quoting·프로세스 관찰·한정 로그/시간 제어는 activation 시 기존 실행 절차에 결합하며 helper를 새로 만들지 않는다.

```text
D — 승인된 fixed bootstrapper로 선택 layout 생성
"<VERIFIED_FIXED_17.14.44_BOOTSTRAPPER_ABS>" --layout "<APPROVED_LAYOUT_ROOT>" --add Microsoft.VisualStudio.Component.VC.14.44.17.14.x86.x64 --add Microsoft.VisualStudio.Component.Windows11SDK.26100 --lang en-US --wait

I — 승인된 동결 layout에서 설치
"<VERIFIED_LAYOUT_BOOTSTRAPPER_ABS>" --installPath "<APPROVED_BT_ROOT>" --add Microsoft.VisualStudio.Component.VC.14.44.17.14.x86.x64 --add Microsoft.VisualStudio.Component.Windows11SDK.26100 --addProductLang en-US --quiet --norestart --noUpdateInstaller --noweb --wait
```

D의 artifact version은 official fixed-release 대상으로, I의 channel/catalog/response는 D에서 동결된 정확 파일과 대조한다. floating update source를 임의 삽입하지 않는다. `--quiet --noUpdateInstaller`는 자체 Installer update가 필요하면 실패하는 방식이며 보안 설정을 끄는 대안이 아니다. `--norestart`는 재시작을 보류하며 필요 자체를 없애지 않는다. payload 부재·self-update 필요는 보존 후 HOLD하고 online 설치/수리로 전환하지 않는다.[2][3]

## 남은 확인값과 한 번의 입력 패킷 초안

확인값: 위 제품 patch/build·두 component ID·선택 layout 방식·추가 workload 제외. **실제 host 지원·설치 존재·관리자 상태·사용권 적합성·경로·여유 용량·bytes/hash/필수 종속·재시작 필요는 UNKNOWN**이다. 기존 선택안의 Build Tools 2.3–60GB는 제품 전체 범위이며 이 구성의 견적/공간 예산으로 전용하지 않는다. 사용권은 자체 host C++ 개발과 SDK까지 관리 책임자가 판단해야 한다. 기존 약관 viewer 전문 미확인 한계도 보존한다.

아래는 **PM/조율자가 필요한 검토 후 취합할 입력 내용**이며 현재 사용자 질문이 아니다. B 준비 동의를 묻는 항목은 없다.

> 실제 설치의 허용 범위를 정하기 위해 한 번에 받을 입력: **(1)** 설치 허용 host의 익명 label와 관리 담당 역할, 위 staging/layout/제품 경로 후보의 허용 여부 또는 대체 절대경로를 승인된 로컬 매핑으로 제공, **(2)** 해당 담당의 관리자 실행 가능 여부 및 자체 C++/SDK 사용권 판단 담당·결론, **(3)** download 총량 및 drive별 사용 상한·허용 유지보수 시간, 표준 system/shared Installer·SDK/cache 변경을 검토할 책임자. 기존 설치는 제거·강제 변경하지 않으며 reboot는 보류한다. 정보가 없으면 UNKNOWN과 관리 담당만 적어도 된다. 기존 기록은 선택 첨부이며 새 probe를 요청하지 않는다.

이 패킷은 **입력 취합**이다. 취득 payload를 아직 고정하지 못했으므로 현재 I 설치 승인 요청을 완성했다고 주장하지 않는다. 자료가 부족하면 PM이 정확한 후속 preflight/취득 범위만 검토 가능하게 고정한다. **문서 준비 승인 / bootstrapper·layout 취득 및 실행 승인 / 실제 제품 설치 승인 / metadata·native build·qualification 승인**을 분리한다. 최종 설치 승인에는 동결 artifact·정확 명령·실제 대상/영향/용량·중단/종료 조건이 필요하다.

이번 실제 수행은 기존 workspace 근거 읽기, 추가 공식 문서 읽기, 이 MD 작성·전체 읽기/hash 확인뿐이다. host/registry/fallback 조회·artifact download·installer 실행·설치·pytest/native/build **NOT_RUN**. 소진 caller의 noRetry/noReset/noFallback 및 UNKNOWN을 보존했다. 기존 선택안·08 evidence·공유 source·보드·정책은 수정하지 않았다. 다음은 PM의 필요 최소 검토 연결이다.

## 추가 공식 근거

1. [VS2022 release history — 17.14.44 fixed Build Tools 행](https://learn.microsoft.com/en-us/visualstudio/releases/2022/release-history) — 공개 제품 pin과 취득 출처만 확인, binary 미접근.
2. [공식 installer parameters/exit codes](https://learn.microsoft.com/en-us/visualstudio/install/use-command-line-parameters-to-install-visual-studio?view=vs-2022) — 선택 component 필수 종속, wait/quiet/noUpdateInstaller/noweb/restart 의미.
3. [선택 local layout 생성·설치](https://learn.microsoft.com/en-us/visualstudio/install/create-an-offline-installation-of-visual-studio?view=vs-2022) — 별도 취득과 설치 분리 근거. layout은 향후 유지보수에도 경로가 필요하므로 설치 후 임의 이동·삭제하지 않는다.
