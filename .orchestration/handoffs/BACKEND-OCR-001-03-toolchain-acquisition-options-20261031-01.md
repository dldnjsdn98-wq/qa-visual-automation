# BACKEND-OCR-001 /03 — toolchain 확보 선택안

상태: **PREPARATION_SUBMITTED / 08 정확성 검토 전**. 담당03, 난이도 상, requested `gpt-6.1-sol/high`, actual **unverified**. 공식 문서 확인 기준: **2026-10-31 20:30:56 KST (11:30:56 UTC)**. 이 시각은 문서 확인 시각이며 host 관측 시각이 아니다.

**추천은 A(기존 기록 제공) 우선이다.** 기록을 확보할 수 없으면 B의 최소 설치 계획을 별도로 검토한다. B 선택은 다운로드·설치 승인이 아니다. 이번 제출은 문서 한 개이며 host 조회·실행·다운로드·설치·시험을 추가하지 않았다.

## 현재 근거와 경계

- 기존 소스 `desktop/bootstrap/b_host_win.cc`와 native supply binding은 Windows x64, CPython 3.12.10 계열의 `Python.h`, `windows.h`, resource compilation, host `/MT`, `delayimp.lib`, `/DELAYLOAD:python312.dll` 요구를 갖는다. `/MT`는 host CRT 설정이며 CPython 정적 링크나 DLL 의존성 제거를 뜻하지 않는다.
- `candidate-verification-lock.json`의 compiler/Windows SDK version은 **null**이다. 아래 공개 버전표로 실제 설치값·ABI·native qualification을 채우지 않는다. 이미 준비된 Python headers/lib를 다시 다운로드하거나 CPython을 재빌드할 필요를 이 문서에서 만들지 않는다.[8]
- 기존 metadata caller는 `VSWHERE_FILE / HOST_PATH_ABSENT_UNKNOWN`, caller exit1, **child Start0**에서 종료됐다. 고정 경로 또는 조상 부재 범위이며 **미설치·권한거부의 증거가 아니다**. 실패 증거 검토 SHA256 `e5e68bafc0dec2c243b68d60d523770e94bec9727f76cad5fbbdd9ef49aa092c`의 PM 채택 범위를 보존한다. 소진 caller의 noRetry/noReset/noFallback은 그대로다.
- 저장 근거: `.orchestration/reports/BACKEND-OCR-001-03-toolchain-metadata-20261031-01/run-handoff.md`, `run-result.json`, `run-submission.json`; `.orchestration/reports/BACKEND-OCR-001-03-native-supply-binding-20261031-01/candidate-verification-lock.json`.

## A — 이미 보유한 설치 기록 제공

설치 관리자·자산 담당자가 **이미 보유한 영수증/인벤토리/과거 승인 기록**을 제공한다. 기록이 없는 항목은 UNKNOWN으로 남긴다. 이 요청은 새 명령 실행·파일 탐색·registry 조회를 요구하지 않는다.

| 필요한 기록 | 구분하여 제공할 내용 |
| --- | --- |
| 정확 경로 | 기존 `vswhere.exe`, VS Build Tools instance root, MSVC default version metadata 파일, 선택된 MSVC tools root와 x64용 `cl.exe`/`link.exe`, Windows SDK root 및 versioned Include/Lib/bin 위치. 기존 기록에 없다면 추측하지 않는다. |
| 버전 | VS 제품/instance 버전, MSVC tools/default 버전, cl/link FileVersion, SDK 제품·디렉터리 버전을 각각 명시한다. 서로 같은 버전 체계로 취급하지 않는다. |
| 출처 | 원래 설치/자산 기록의 보관 위치·기록 종류·공식 배포 출처 또는 승인 기록 식별자. 원문이 없으면 그 한계를 표시한다. |
| 시점·책임 | 익명 host label, 기록의 관측 시각/시간대, 제공 담당 역할과 PM이 확인할 연락·접근 경로. 지금 host와의 일치 여부는 확인 근거가 없으면 UNKNOWN이다. |

공유 채팅에는 `${BT_ROOT}`/`${SDK_ROOT}` 같은 토큰과 상대경로·버전·익명 host label을 사용한다. **정확 절대경로 매핑은 제공자 소유의 승인된 로컬 기록에 보관**하고, PM에는 그 파일 위치·owner·승인된 접근 경로를 전달한다. 사용자명 포함 경로, 전체 환경변수/raw JSON, 계정 ID·라이선스 키는 채팅에 붙이지 않는다. 별도 비공개 채널을 임의 생성하지 않는다.

새 경로·기록 제출은 입력 제공일 뿐이다. 후속 읽기/실행이 필요하면 PM이 목적·정확 대상·명령·횟수·종료 조건을 분리하고 필요한 독립 검토를 연결한다. 기존 caller의 재실행 권한으로 사용하지 않는다.

## B — 기록 확보 불가 시 별도 검토할 최소 공식 구성

아래는 **설치 계획 후보**다. 이 host의 OS 지원·용량·관리자 권한·기존 instance·설치 적합성은 UNKNOWN이다.

| 구성 | 후보와 공식 근거 | 아직 확정하지 않은 값 |
| --- | --- | --- |
| 제품/채널 | **Visual Studio Build Tools 2022 / 17.14 Current**, 지원되는 최신 servicing patch를 별도 고정. 17.14 Current 지원 종료는 2032-01-13이며 별도 17.14 LTSC는 없다.[2] | 정확 patch, bootstrapper/manifest/payload identity와 hash, host 적합성 |
| C++ compiler/linker | **MSVC v143, v14.44 / VS2022 17.14, x64/x86** component ID `Microsoft.VisualStudio.Component.VC.14.44.17.14.x86.x64`; 본 목적은 x64 host/target이다.[1] | 실제 설치 cl/link FileVersion과 선택된 default toolset |
| SDK 한 계열 | **Windows SDK 10.0.26100 계열**, component ID `Microsoft.VisualStudio.Component.Windows11SDK.26100`. 공개 SDK 문서는 26100 계열을 지원 대상으로 표시한다.[1][3] | 실제 제공되는 servicing patch, payload bytes, rc.exe 및 headers/libs의 설치 경로 |
| 필수 종속 구성 | 위 선택이 요구하는 vendor core/MSBuild/UCRT 등 필수 종속성을 유지한다. `Microsoft.VisualStudio.Workload.VCTools`는 UI/카탈로그 분류 참고값이다.[1] | installer가 확정할 실제 종속 목록과 총 크기 |

전체 workload와 recommended/optional 항목을 일괄 선택하지 않는다. 현재 요구에 없는 CMake/ASAN/vcpkg/ATL/MFC/ARM/.NET/Python 개발 workload를 추가하지 않는다. `Microsoft.VisualStudio.Component.Windows10SDK`는 UCRT 구성 항목이며 선택한 전체 SDK를 대신하지 않는다.[1]

카탈로그의 generic ID `Microsoft.VisualStudio.Component.VC.Tools.x86.x64`는 제품/채널에 따라 내용이 달라질 수 있다. 공개 페이지의 VS2022/17.14와 VS2026/18.0 표를 섞거나 floating bootstrapper 명령을 만들지 않는다. SDK 26100 ID도 정확 patch 고정은 아니다. 22621은 공식 SDK 문서상 2025-11-12 지원 종료이므로 오래된 표에 있다는 이유로 선택하지 않는다.[1][3]

### 설치 영향과 UNKNOWN

| 항목 | 공식 확인값과 이번 판단의 한계 |
| --- | --- |
| 대상/경로 | 제품, download cache, shared tools/SDK 위치는 구분된다. 일부 구성은 system drive를 사용하고 shared 구성은 기존 instance와 공유될 수 있다. `${BT_ROOT}`/`${SDK_ROOT}`/`${CACHE_ROOT}`의 실제 경로는 **UNKNOWN**이며 전부 격리되거나 기존 설치에 영향 없다고 보장하지 않는다.[5] |
| 용량 | 공식 Build Tools 전체 제품 범위는 선택 기능에 따라 **2.3–60GB available disk**다. 이는 위 최소 선택의 예상 설치량·다운로드량이 아니다. 정확 download/install/cache/temp 및 drive별 여유 요구는 **UNKNOWN**이다. 전체 IDE 수치나 다른 workload 예시를 이 구성의 견적으로 사용하지 않는다.[4] |
| 권한/시스템 | 설치·업데이트에는 관리자 권한이 필요하다. 현재 권한/OS 지원 여부는 **UNKNOWN**이다. 설치는 시스템 파일·registry·cache/shared 구성에 영향을 줄 수 있다. 계정/ACL/Defender/UAC 약화 변경을 제안하지 않으며 실제 installer 세부 영향은 아직 미확정이다.[4][5] |
| 재시작/기존 작업 | 재시작 필요 여부는 **UNKNOWN**이다. `--norestart`는 필요한 재시작을 미룰 뿐 제거하지 않는다. 강제 종료·자동 재시작·기존 설치 제거/재배치는 제안하지 않는다. 공유 위치는 기존 설치 때문에 변경이 제한될 수 있다.[5][6] |
| 라이선스 | Microsoft 공식 안내의 무상 허용 설명은 **third-party OSS C++ dependencies 컴파일** 조건에 관한 것이다. 자체 `b_host_win.cc` 개발까지 자동 허용된다고 판단하지 않는다. 프로젝트 OSS 상태·사용자/조직 entitlement·SDK 조건 수락·현행 적용 EULA 판단은 **UNKNOWN**, 라이선스/관리 책임자가 확인해야 한다. 키·계정 비밀 제출은 필요 없다.[7] |
| 정확 실행 명령 | **UNKNOWN / 실행 제안 미완성**. 제품/channel/patch, payload identity, 실제 경로·기존 instance, 용량·권한·license·재시작 조건을 고정한 별도 계획 검토가 먼저다. 이 문서에는 다운로드/설치 명령이 없다. |

라이선스 확인 한계: 공식 VS2022 Diagnostic Build Tools 약관 landing page는 확인했지만 연결된 문서 viewer는 Timeout으로 전문을 읽지 못했다. 아래 공식 블로그는 조건 설명이며 현행 EULA를 대체하지 않는다. 약관 전문 접근을 재시도하거나 파일을 다운로드하지 않았다.[7]

## 검토 후 조율자가 보낼 단일 응답 양식

아래는 **08 검토·PM 채택 후 사용할 요청 초안**이며 현재 직접 사용자 질문이나 WAIT_USER 전환이 아니다.

> A 우선: 기존 기록을 제공할 수 있으면 `A / 제공 담당 역할 / 승인된 원본 기록 위치·접근 경로 / 익명 host label / 관측 시각 / 알려진 제품·MSVC·SDK 버전`을 전달한다. 정확 절대경로는 승인된 로컬 매핑으로 제공하고 채팅에는 토큰을 사용한다. 누락값은 UNKNOWN으로 쓴다. 새 조회를 실행하지 않는다.
>
> 기존 기록 확보가 불가능하면 `B / 기존 기록 확보 불가 / 위 최소 구성의 별도 설치 계획 검토 요청`으로 답한다. **B는 다운로드·설치 승인이나 관리자/보안 변경 승인이 아니다.**

후속: **08 최소 정확성·권한 경계 검토 → PM 채택 → 조율 채팅의 단일 요청 패킷**. 그 다음 기록 입력 또는 설치 계획 선택을 바탕으로 필요한 정확 계획만 준비한다. 설치가 실제로 필요하면 다운로드·설치 대상과 목적·영향·실행 범위를 구체화하고 별도 승인한다. native build/qualification과 제품 수락은 별도 게이트다. 보드·공유 source·역사 evidence는 수정하지 않았다. **pytest/native/build/host probe: NOT_RUN**.

## 공식 공개 근거

1. [VS Build Tools component directory (VS2022 표)](https://learn.microsoft.com/en-us/visualstudio/install/workload-component-id-vs-build-tools?view=vs-2022)
2. [VS2022 servicing/support](https://learn.microsoft.com/en-us/visualstudio/releases/2022/servicing-vs2022)
3. [Windows SDK 지원/배포 정보](https://learn.microsoft.com/en-us/windows/apps/windows-sdk/)
4. [VS2022 system requirements — Build Tools 포함](https://learn.microsoft.com/en-us/visualstudio/releases/2022/system-requirements)
5. [Installation locations와 shared 구성](https://learn.microsoft.com/en-us/visualstudio/install/change-installation-locations?view=vs-2022)
6. [Installer command-line parameters](https://learn.microsoft.com/en-us/visualstudio/install/use-command-line-parameters-to-install-visual-studio?view=vs-2022)
7. [공식 약관 landing page — 전문 확인 불가](https://visualstudio.microsoft.com/license-terms/vs2022-ga-diagnosticbuildtools/), [Microsoft C++ Blog — OSS dependency license 조건 설명](https://devblogs.microsoft.com/cppblog/updates-to-visual-studio-build-tools-license-for-c-and-cpp-open-source-projects/)
8. [CPython v3.12.10 PCbuild README](https://raw.githubusercontent.com/python/cpython/v3.12.10/PCbuild/readme.txt) — CPython 빌드 안내이며 본 host의 호환성 인증이 아니다.
