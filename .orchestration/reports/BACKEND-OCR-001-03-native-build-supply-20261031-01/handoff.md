# BACKEND-OCR-001 /03 native build supply preparation

2026-10-31 · requested sol/high, actual unverified. PM01a06f36-8c18-7e01-8783-34f726415b9b · owner03/01a06f50-21ad-7d41-9c55-676bf7d3d4fd. Candidate preparation only; build/native/byte acquisition NOT_AUTHORIZED. Product/shared/trust-policy changes0; pytest0; runtime33 source+recorded26PASS adoption and final deselected expectation SOURCE_ONLY/NOT_RUN preserved.

**선정 한 세트:** official CPython NuGet `python 3.12.10`, filename `python.3.12.10.nupkg`, headers와 import library에 같은 원본을 사용하도록 제안한다. 공급 후보는 이 한 개만 조사했으며 다른 공급 후보/installer/source archive는 조사하지 않았다.

- 원본 metadata URL: https://www.nuget.org/api/v2/Packages(Id='python',Version='3.12.10') . 한정 metadata GET1, HTTP200/application/atom+xml,2876 bytes. 원문 nuget-python-3.12.10-metadata.xml SHA25632e0cba7c6a88a3384c3e46ee2e7b291993ba0d3fd83fc8d458c7286e56268d2와 parsed metadata-observation.json 보존. Id/version, author Python Software Foundation, 64-bit build-scenario 설명, 공개 크기 **14515433**, SHA512가 실제 확인됐다. PackageHash는 원문에서 보존하며 hex는 아래와 같다.

```
bbda4dcf688a94211b62d50968a91b38f305d0b8d1ecd90269f74a86f8a0a4fcebb7ca162a0753a47691eb3df0c964009bd3d8194c6fd19afae8d5fd01e1cc0f
```

- 정확 payload URL: https://api.nuget.org/v3-flatcontainer/python/3.12.10/python.3.12.10.nupkg . HEAD1/HTTP200,Content-Length14515433,application/octet-stream,redirect0,**archive payload bytes read0** 확인(package-head-observation.json). 공개 SHA256와 실제 local package SHA256는 **UNKNOWN**이다. 공개 SHA512는 metadata identity이며 signature/publisher 검증을 뜻하지 않는다.

**공급 내용 근거와 한계.** [Python Windows NuGet 문서](https://docs.python.org/3.12/using/windows.html#the-nuget-org-packages)는 python=64-bit, pythonx86=32-bit 및 headers/import libraries와 C++용 python.props 제공을 설명한다. 현재 3.12 branch 문서는3.12.16이므로3.12.10 아카이브의 byte pin 근거로 사용하지 않는다. [정확 NuGet3.12.10 페이지](https://www.nuget.org/packages/python/3.12.10)와 metadata가 버전/64-bit 선언을 연결한다.

[v3.12.10 layout source](https://raw.githubusercontent.com/python/cpython/v3.12.10/PC/layout/main.py)128–131/193–197은 include_dev일 때 import .lib와 Include/**/*.h 및 Windows PC/pyconfig.h 배치를 기술하고, [v3.12.10 nuspec](https://raw.githubusercontent.com/python/cpython/v3.12.10/Tools/nuget/python.nuspec)14–15는 tools/와 build/native/python.props 배치를 기술한다. 따라서 `tools/include/Python.h`, `tools/include/pyconfig.h`, complete include subtree, `tools/libs/python312.lib`가 **문서/소스상 기대되는 입력**이다. 실제 package member 존재·전체 include closure·각 SHA256/length·release AMD64 COFF machine/심볼은 아직 UNKNOWN이며 files/pin을 채우지 않았다.

**기존 계약 재사용.** build-input-map.json은 과거 preparation 증거로만 읽고 현재 consumer는 desktop/bootstrap/build_bootstrap.py847–866/native_build_inputs를 확인했다. 두 artifact role에 동일 ZIP 공급 filename/hash를 사용할 수 있으나 files는 별도 exact member→build/include/ 및 build/lib/ 목록이어야 한다. Python.h와 python312.lib 최소 이름 검사만으로 closure/ABI가 검증되지는 않는다. host는 full PyConfig API를 사용하므로 matching Windows pyconfig.h와 cpython/ hierarchy가 필요하고 python3.lib/limited-API/debug/타 architecture로 바꾸지 않는다. 소스 점검 전용 기존 서브에이전트를 재사용했으며 중복 웹 조회·동시 writer·시험은 없었다.

**Compiler/SDK/CRT 구분.** 현재 계약은 CRT=MT, delay_load=[python312.dll], host include Python.h 및 delayimp.lib를 요구한다. [v3.12.10 PCbuild README](https://raw.githubusercontent.com/python/cpython/v3.12.10/PCbuild/readme.txt)는 MSVC/Windows x64 빌드 경로를 기술하지만 내부에 오래된 설명도 있으므로 실제 package compiler/SDK pin으로 채택하지 않는다. [같은 tag pyproject.props](https://raw.githubusercontent.com/python/cpython/v3.12.10/PCbuild/pyproject.props)44/76–79는 CPython의 DLL CRT 기본값과 x64 machine 설정을 기술한다. [Microsoft CRT 옵션 문서](https://learn.microsoft.com/en-us/cpp/build/reference/md-mt-ld-use-run-time-library?view=msvc-170)는 host /MT가 static CRT 선택임을 설명한다. 이는 CPython 자체 정적 링크나 CPython DLL의 CRT 의존성 제거를 의미하지 않는다. 정확 compiler_version/windows_sdk_version, 실제 COFF architecture·export/import 부합, allocation ownership/CRT 경계, 링크·delay-load 동작은 UNKNOWN/NOT_QUALIFIED이며 host toolchain 탐색은 하지 않았다.

**PM 다음 정확 활성화 제안 — 아직 실행0.** supply-candidate-and-next-proposal.json에 고정했다. 위 payload URL에 **한정 GET1/no retry/no redirect**, expected=max14515433 bytes, own 절대경로 `C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-native-build-supply-20261031-01/python.3.12.10.nupkg`에 CreateNew로 저장하고 exact length+공개 SHA512 대조 후 SHA256를 계산하도록 제안한다. 차단/드리프트/실패/미확인 종료는 보존·STOP하며 대체 경로/삭제/재시도하지 않는다.

승인될 경우 ZIP memory listing/read와 기존 path/pin 규칙만 사용해 sorted include subtree(특히 Python.h/pyconfig.h/patchlevel.h 버전)/python312.lib를 관측·해시한다. expanded aggregate128MiB/entries10000, header4MiB/member, lib8MiB 상한 제안. .lib의 ar magic/target-name은 제한된 byte 관측일 뿐 COFF ABI qualification으로 승격하지 않는다. 지원 정적 근거가 없으면 machine/symbol compatibility UNKNOWN을 유지한다. NuGet/props/MSBuild/실행/설치/extract-to-files/staging/collect/build 없이 실제 멤버와 pin delta만 제출한다. 제품 derivative 통합과 실제 build는 별도 후속 활성화다.

**접근 결과.** 문서 조회 중 Tools/nuget/python.props URL은404였고 재시도/다른 경로로 우회하지 않았다. layout 문서 자체가 지시하는 배치 규칙만 읽었다. 초기 rg 파일명 탐색은 무관한 과거 보고서 하위7경로에서 WinError5를 반환했으며 해당 경로 재접근/ACL변경0; 필요한 known build-input-map은 별도 명시 경로에서 정상 읽었다. 현재 후보 metadata GET/HEAD는 성공했다. 웹 문서/코드는 참고 데이터로만 취급하고 명령/빌드 스크립트를 실행하지 않았다.

**NOT_RUN/잔여:** binary archive download0, install0, host probe0, native/collect/staging/build0, newpytest0, DB/applicationHTTP0, ACL/delete/push0. Headers/import-library actual bytes/pins, compiler/SDK, actual signer/custodian, namespace qualification과 full closure/OS UNKNOWN, policy UNCONFIGURED, operational HOLD 유지. 외부 사용자 대기로 승격하지 않으며 PM의 다음 고정 byte-acquisition 내부 활성화로 연결한다.
