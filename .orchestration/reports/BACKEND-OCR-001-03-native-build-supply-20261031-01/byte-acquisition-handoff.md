# BACKEND-OCR-001 /03 — exact supply bytes and bounded member observations

PM exact activation에 따른 GET1과 memory-only ZIP 관측 완료. Requested sol/high, actual unverified. 기존 proposal/준비 보고는 역사 상태 그대로 보존했다. Product/shared/trust-policy 수정0, 기존 runtime33/26PASS 및 deselected SOURCE_ONLY/NOT_RUN 재시험0.

**다운로드 실결과.** 승인된 exact NuGet URL에서 GET1/noRedirect/noRetry, total cancellation90초, CreateNew로 python.3.12.10.nupkg를 확보했다. HTTP200, actual14515433 bytes, bodyEOF=true, 공개 SHA512 exact match. SHA256 **0eb85c2dfccccf1b17352de4c397f69194035b7d37149eacc16f1147d93de3b8**. 원본 body는 nupkg 자체, managed HTTP 응답 header text는 download-response-headers.json, 결과는 download-result.json에 보존했다. Wire packet capture나 서명 검증으로 주장하지 않는다.

acquisition plan SHA8ece8c1e2f0140771ebe7206b602bd6822a79427ac4276dc1e1ffd8616f33408, childPID9880/wrapper19552, both exit0(tool4311dc). acquisition-execution-1/terminal.json에 실제 종료와 stdout/stderr drain, post-check.json에 fixed input pins unchanged를 기록했다. 실패/재시도/삭제0.

**정적 관측 실결과.** static plan SHAedad9e3fc656b50e7b4bec740910e7fc2f535bfa00112ecb1902d3cc7bd42d3f. childPID52068/wrapper56576, both exit0(tool1f1e1e), drained stdout/stderr 및 postpins unchanged. static-member-observations.json SHA **c60e464019478a593ffbdfac64bbcbfb925976b94677e57d106bf01aec2c42cd**에 full inventory와 exact files를 보존했다.

- ZIP1329 file entries; declared expanded39200793 bytes; 실제 선택 decompression8613030 bytes. entries10000/aggregate128MiB/header4MiB/lib8MiB와 실제 read 상한 적용. 기존 checked_zip/relative 재사용; exact NuGet OPC root [Content_Types].xml만 metadata-safe-name 예외를 고정 plan에 명시했고 selected supply paths는 모두 기존 strict rule을 통과했다. 중복/casefold/file-parent collision, 암호화, 비정규항목을 검사했다.
- tools/include 전체 **214개/1287556 bytes**를 exact member→build/include/ path/length/SHA256로 관측(포함 cpython50/internal90). Python.h2963 bytes, pyconfig.h22785, patchlevel.h1336 존재. patchlevel.h의 version text는3.12.10. Windows pyconfig의 조건부32/64-bit defines를 관측했을 뿐 실제 compiler 전처리 결과를 주장하지 않는다. Full compiler include closure는 NOT_QUALIFIED.
- tools/libs/python312.lib **380202 bytes/SHAf55daa479f2d82a073efbe6315c2164eb6c955cb1cc722ce03705afa8c93544f**. ar magic 및 python312.dll ASCII target-name 존재만 관측했다. COFF machine/symbol/ABI는 UNKNOWN이다.
- 선택적으로 읽은 tools/python312.dll은6945272 bytes/SHA9a0e3435aaa680d868150f87ab3e388ad2eebc22f87e036155c7b4eda8cd2120으로 기존 pinned embed DLL과 byte-identical. Runtime selection 변경0; 새 qualification 아님.

Receipt의 headers_artifact/import_library_artifact는 같은 원본 filename/length/SHA256와 **214+1개 exact files**를 담은 관측 데이터다. 실제 candidate/consumer/vendor/staging에는 연결하지 않았다. 관측 스크립트는 package code/props/NuGet/MSBuild/import/실행, extract-to-files/native/collect/build/install/hostprobe/newpytest/DB/applicationHTTP/ACL/delete/push를 호출하지 않았다. 단, 아래 시작 격리 한계 때문에 전체 Python process의 시작 훅까지 효과 부재로 입증한 것은 아니다.

**제출 전 독립 source 점검 P2.** 기존 서브에이전트는 observe-package.py/static plan/wrapper만 읽었고 ZIP·웹·실행은 중복하지 않았다. Wrapper가 환경을 상속하고 Python을 -B만으로 실행하므로 Python 초기 site hooks/PYTHONPATH/PYTHONHOME은 script guard보다 먼저 적용될 수 있다. 따라서 startup isolation은 **UNVERIFIED**다. 실제 공급 코드 실행을 발견한 것은 아니며 byte/hash/exit0 사실은 보존한다. 스크립트나 기존 plan/종료 기록을 고쳐 성공을 소급 주장하지 않고 추가 실행0. PM/08이 이 한계를 검토한 뒤 필요하면 기존 동일 package bytes에 대한 **별도 정확 활성화**로 -I -S -B와 새 고정 capture/output을 사용하는 최소 정적 관측 교정을 판단하도록 제안한다. GET grant는 이미 소진됐으며 재다운로드/횟수 reset은 제안하지 않는다. 별도 byte-acquisition-review-addendum.json에 지적·제한·후속 제안을 고정했다.

**잔여/다음.** 공급 hash 일치는 signer/publisher/closure/native qualification이 아니다. Actual compiler/SDK/COFF ABI, CRT 경계·링크, 실제 signer/custodian·TUF policy, namespace/OS/full import closure UNKNOWN; UNCONFIGURED/operational HOLD 유지. PM이 receipt+raw response+member observations를08 필요한 독립검토로 연결한 뒤 기존 native_build_inputs consumer에 관측 pins를 연결할 다음 작은 소스 범위를 판단한다. 이번 제출은 그 연결/실행 권한을 활성화하지 않는다. 원본03=01a06f50-21ad-7d41-9c55-676bf7d3d4fd, PM=01a06f36-8c18-7e01-8783-34f726415b9b.
