# BACKEND-OCR-001 — toolchain 확보 선택안 최소 독립 검토

2026-10-31 Asia/Seoul. Root C:/Dev/qa-visual-automation.
Reviewer08 → PM 01a06f36-8c18-7e01-8783-34f726415b9b.
상/requested gpt-6.1-sol/high; actual unverified. Branch/commit null/null.

**ACCEPTED_TOOLCHAIN_ACQUISITION_DIRECTION_OPTIONS_ONLY / 필수 finding 0.** A 기존 기록 우선, 기록이 없을 때 B 최소 설치 계획 준비 여부를 판단하는 단일 조율 패킷에 사용할 수 있다. 이 문서는 설치 승인용 완성 실행계획이 아니다. 실제 설치·다운로드·새 host 조회 또는 소진 caller 재시도를 활성화하지 않는다.

검토 대상 C:/Dev/qa-visual-automation/.orchestration/handoffs/BACKEND-OCR-001-03-toolchain-acquisition-options-20261031-01.md는 11456 bytes / SHA256 5da2769a1f7aac63e96c225e66aa762aa7700fbea1a05e7522ec550e0d9ac956로 일치한다. 전체를 읽고 대상/조상 nonreparse를 확인했다. Current AGENTS hash는 a628402ec1550d7526e38929342842b93f160e4fa28da77d60d5eaf5e7a17696이다. 기존 실패 증거·담당 상태는 재조사하지 않았다.

## 사실관계·실용성 확인

- B의 VS Build Tools2022 / 17.14 Current 방향과 MSVC v143 v14.44 명시 ID `Microsoft.VisualStudio.Component.VC.14.44.17.14.x86.x64`, SDK ID `Microsoft.VisualStudio.Component.Windows11SDK.26100`는 공식 VS2022 component 표에 있다. 같은 페이지의18.0 표나 generic Latest ID와 구분하는 설명은 적절하다. Windows10SDK 무버전 ID가 UCRT 항목이라는 구분도 맞다. 명시 ID는 설치된 FileVersion, 정확 payload/servicing patch 또는 ABI 인증이 아니다. 필수 의존성은 유지하면서 불필요 workload/recommended/optional을 일괄 선택하지 않는 계획 방향은 실용적이다. 실제 resolved dependency 목록·크기는 아직 미확정이다. .NET 개발 workload 제외를 vendor가 요구할 수 있는 runtime 의존성까지 전혀 설치되지 않는 보장으로 해석하지 않는다. [Microsoft component directory](https://learn.microsoft.com/en-us/visualstudio/install/workload-component-id-vs-build-tools?view=vs-2022)
- 17.14는 별도 LTSC 없이 Current에서2032-01-13까지 지원되며 최신 servicing release 유지 조건을 분리해야 한다. VS 전체 수명으로 모든 개별 구성의 수명을 보장하지 않는 원문의 후보 표현은 적절하다. [Microsoft servicing policy](https://learn.microsoft.com/en-us/visualstudio/releases/2022/servicing-vs2022)
- SDK26100+는 공식 지원 표의 supported 계열이고22621 EOS는2025-11-12다. 이것은 실제 host의 SDK 존재·patch·적합성 증거가 아니다. 설치 대상 정확 patch는 원문처럼 UNKNOWN으로 남긴다. [Windows SDK support](https://learn.microsoft.com/en-us/windows/apps/windows-sdk/)
- Build Tools2.3–60GB는 선택 기능에 따른 전체 제품의 available disk 범위다. 원문은 이 수치를 최소 구성의 download/install 견적으로 쓰지 않으며 별도 drive/cache/temp 요구를 UNKNOWN으로 둔다. 관리자 권한 요구 역시 공개 설치 요건이며 현재 사용자 권한·OS 적합성을 확인했다는 주장이 아니다. [System requirements](https://learn.microsoft.com/en-us/visualstudio/releases/2022/system-requirements)
- 제품/cache/shared tools·SDK 위치는 서로 다르고 일부 파일은 system drive에 남거나 기존 instance와 공유될 수 있다. 기존 설치 때문에 shared 위치 변경이 제한될 수 있다는 설명도 맞다. 따라서 완전 격리·기존 설치 무영향을 약속하지 않는 것이 적절하다. [Installation locations](https://learn.microsoft.com/en-us/visualstudio/install/change-installation-locations?view=vs-2022)
- `--norestart`는 필요한 재시작을 미루는 옵션이다. 재시작 불필요·무영향 보장이 아니다. 현재 문서는 실제 명령을 제시하지 않으므로 뒤에 quiet/passive 조합을 포함한 정확 실행조건을 검토해야 한다. 필수 구성과 recommended/optional 선택의 구분도 공식 parameter 설명과 일치한다. [Installer parameter reference](https://learn.microsoft.com/en-us/visualstudio/install/use-command-line-parameters-to-install-visual-studio?view=vs-2022)
- 공식2022 블로그의 무상 범위는 third-party OSS C++ dependencies 컴파일 조건을 설명하며 기존 OSS 권리와도 구분한다. 이 안내만으로 자체 b_host_win.cc 개발의 사용권이 확정된다고 볼 수 없다. 원문은 프로젝트 OSS 상태/조직 entitlement/SDK 조건/현행 EULA 적용을 UNKNOWN으로 명시하므로 과도한 허용 또는 불허 단정이 없다. 이번에도 현행 약관 전문을 확인한 것으로 표시하지 않았으며, 앞서 실패한 viewer 접근을 재시도하거나 약관 파일을 받지 않았다. 블로그를 현행 EULA 대체물로 사용하지 않는다. [Microsoft C++ license explanation](https://devblogs.microsoft.com/cppblog/updates-to-visual-studio-build-tools-license-for-c-and-cpp-open-source-projects/)

## A 입력 부담과 단일 질문 문구

A는 이미 가진 기록을 제공하는 방향이며 새 명령/registry/파일 탐색을 요구하지 않는다. 원문이 누락값 UNKNOWN을 허용하므로 표의 모든 상세 경로·버전·출처·담당 정보를 즉시 갖추어야만 A를 택할 수 있는 게이트는 아니다. 상세 표는 제공 가능한 원본 기록을 받은 뒤의 대조 항목으로 사용하면 된다. 현재 host와 일치 여부도 기록만으로 확정하지 않는다. private 절대경로를 승인된 provider 소유 로컬 매핑에 두고 채팅에는 토큰을 쓰는 경계도 유지한다.

원문 수정이나 새 보고서 체인 없이, PM/조율자가 실제 단일 패킷을 보낼 때 아래처럼 줄여 쓸 것을 권고한다. 이는 현재 reviewer가 사용자에게 질문을 전송했다는 뜻이 아니다.

> 기존 VS Build Tools/MSVC/Windows SDK 설치 기록을 제공할 수 있나요? 있으면 담당자 또는 기록 보관 위치만 알려주세요. 기록이 없다면 위 최소 구성의 별도 설치 계획을 준비하는 방향으로 진행해도 될지 알려주세요. 이 선택은 다운로드·설치 승인이 아닙니다.

알려진 내용만 먼저 받고 상세 누락값은 UNKNOWN으로 둔다. 사용자가 기록을 갖고 있지 않다는 답만 했을 때 설치 실행 승인으로 해석하지 않는다. B 계획 준비 선택을 받더라도 정확 patch/payload identity, 실제 경로·기존 instance, dependencies/drive별 용량, 권한·OS, 라이선스 및 재시작 조건을 별도 계획에서 구체화해야 한다. 실제 설치·다운로드의 구체 승인과 native qualification은 이후 별도 단계다.

## 잔여와 변경 범위

실제 host 설치 여부·경로/버전/용량/권한, 정확 patch·payload hashes, license 전문과 적용 자격, 호환성은 이번 문서 검토로 확정하지 않았다. 기존 실패 범위/소진 grant/noRetry/noReset/noFallback 및 compilerSDK null/UNKNOWN/HOLD를 유지한다. 완성 설치계획의 미확정 항목을 다음 방향 선택의 진입조건으로 앞당겨 요구하지 않는다.

Reviewer의 실제 작업은 대상 MD/AGENTS identity 확인과 위 공식 HTML reference 문서 읽기뿐이다. 호스트·실패 증거·담당 재조회, installer/약관/payload 파일 다운로드, 제품/shared 수정·시험·artifact GET·설치·native/build·권한 확대0 / NOT_RUN. 웹 문서 읽기를 artifact 취득이나 실행 성공으로 표시하지 않는다. 새 subagent0. 유일한 변경은 이 NEW 리뷰 파일이며, 필수 정정 delta는 없다. PM은 한정 수락과 위 짧은 질문을 단일 조율 패킷에 사용할 수 있다.
