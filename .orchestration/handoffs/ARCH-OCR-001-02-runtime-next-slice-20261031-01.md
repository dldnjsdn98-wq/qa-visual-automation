# ARCH-OCR-001 / 02 — 다음 03 runtime 선택 구현 결정

2026-10-31 Asia/Seoul · Root `C:/Dev/qa-visual-automation` · PM `01a06f36-8c18-7e01-8783-34f726415b9b` · 원본02 `01a06f38-6916-7d00-998d-649ed5482d43`.
상 / requested `gpt-6.1-sol/high`, actual **unverified**. 이 제출은 결정 delta이며 구현·실행 승인이 아니다.

**결정: 기존 B isolated runtime 계약에 따라, 고정 공급 member를 명시적 runtime_files 선택으로 연결하는 한 묶음을 다음 03 구현으로 권고한다.** 추가 관측/parser나 전체 재설계는 필요 없다. 현재 입력의 runtime_files=null을 새 derivative에서 해소하되, 실행 신뢰·closure 수락과 분리한다.

**재사용 입력.** `.orchestration/handoffs/REVIEW-03-native-imports-20261031-01.md` 7851 bytes / SHA256 `f6af8651270d2ab7cfded44eda11ea2d1ba743ec8094a8e00fc08829f1f8e41e`: 소스+기록48PASS만 수락. `.orchestration/reports/BACKEND-OCR-001-03-native-imports-20261031-01/candidate-verification-lock.json` 369630 bytes / SHA256 `8ae5bdb23e5af5c3e5a6fe90cb01fe6063f46e7ce0e6ea9865de3d555aae6b5d`: 현재 선택 전 입력. 둘을 실제 읽고 해시 대조했다. 완료된 공급·mapping·CPython·PE 검토/시험은 재사용한다.

| 남은 선택 | 이번 결정과 허용 경계 |
| --- | --- |
| Runtime 집합 | 기존 CPython 3.12.10 win_amd64 runtime_members **31개 전부**와 7개 wheel 중 native_members **2개**를 정확히 결합한 **33개**. 기존 CPython 선택 gate가 요구하는 집합을 유지한다. native31개, stdlib ZIP·LICENSE 2개이며 중첩 stdlib599개는 ZIP 내부 관측으로 유지한다. 제외된 exe/._pth/catalog, 추가 site-packages·PATH·host Python·미등록 공급 파일은 선택하지 않는다. |
| Module·서명 방식 | CPython PYD는 관측 module_basename, wheel PYD는 기존 정확 module(`cryptography.hazmat.bindings._rust`, `_cffi_backend`)만 사용한다. 모든 native는 기존 허용값 `signed-host-resource-manifest`, publisher_sha256=null로 선택한다. 이는 향후 승인된 signer가 B manifest의 정확 digest를 인증하는 방식의 선택이며 공급 leaf Authenticode 검증 주장이 아니다. 비native의 signature_binding/module/publisher는 null. 실제 host signer·키는 선정하지 않는다. |
| 의존성 경계 | 각 native 선택에 동일 artifact/member/path/length/SHA 및 `static_imports_sha256`를 결합한다. 정확한 app-local 목록·경로/모듈/ DLL basename의 대소문자 충돌과 누락·중복·추가를 거부한다. OS/System32/API-set·forwarded exports·dynamic loading은 계속 UNKNOWN이다. 관측 DLL명이나 기존 loader 검색 flag를 OS 허용목록·전체 closure 증거로 승격하지 않는다. |

**03 구현 범위.** 제품 소유파일은 `desktop/bootstrap/build_bootstrap.py`, `tests/backend/test_desktop_builder_binding.py` 두 개다. 기존 expected_build_lock/load_build_lock 경로 안에서 위 33행을 결정적으로 구성·검증하고, 기존 cpython_runtime_bindings/package_runtime_bindings/native_import_bindings 세 검증에 같은 선택을 연결한다. 필드는 기존 runtime schema에 native의 static_imports_sha256만 명시적으로 확장하며 관측 row 자체는 수정하지 않는다. 현재 고정 candidate를 immutable basis로 핀한 **새 derivative candidate**와 이에 대한 고정 consumer binding을 03 own report 경로에 둔다. 과거 candidate/lock/basis는 덮어쓰지 않고, builder의 현재 source pin을 재계산하며 자기 candidate hash를 builder에 내장하지 않는다. CLI/env override·historical fallback은 추가하지 않는다. 실제 collect/staging/prepare/서명/native load는 호출하지 않는다. b_host_win.cc·installed_verifier.py·04 파일·PM trust-policy/공유 보드는 이번 변경 대상이 아니다. 새 helper 파일/task를 만들지 않는다.

**최소 시험·완료조건.** 새 변경 시험명에 runtime_selection_slice를 포함해, 실제 고정 입력→33행 선택→세 기존 binding 성공의 연결을 검증한다. 누락/중복/추가·alias/모듈/바이트·import digest 변조/가짜 publisher·서명 방식 변경은 거부하고, 원본 관측과 역사 바이트 보존을 확인한다. 기존 null 전제는 역사 관측 입력과 새 선택 candidate를 구분해 갱신한다. 새 candidate도 실제 정책에서 TRUST_POLICY_UNCONFIGURED, closure gate에서 CLOSURE_UNREVIEWED로 출력 전에 차단됨을 확인한다. 테스트 안의 가짜 signer나 OS qualification으로 성공시키지 않는다. 기존 효과 차단 fixture를 재사용한다.

제안 argv(cwd=root): `.venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider --noconftest tests/backend/test_desktop_builder_binding.py -k "runtime_selection_slice or unknown_inputs_still_block_before_supply_or_output or unconfigured_real_policy_is_not_promoted_by_binding" --tb=short`. 03이 수정본/입력·정확 명령을 고정하고 PM 정확 실행 결정 후 **1회, 같은 사이클 최대2회·첫 충분 PASS 종료**, raw/owned process 종료·I/O drain·post-pin 증거와 변경분 독립08 검토를 묶는다. 기존67/44/9/48 전체 재시험은 하지 않는다. 구현 완료는 위 source connection+관련 실제 시험·독립 검토까지이며 buildable/native/product PASS가 아니다.

**별도 미충족 입력.** 이번 소스·순수시험은 외부 입력을 기다릴 필요가 없다. 이후 실제 실행에는 PM 소유 `desktop/bootstrap/trust-policy.json`의 실제 custodian/product/channel·TUF root bytes/pin·허용 publisher certificate·root-location 및 명시 권한, 03 candidate의 실제 signed B identity와 검증된 공급/headers/import-library/compiler/SDK pins·closure 증거, namespace_durability_qualification의 recipe_artifact/evidence_artifact와 해당 build binding이 필요하다. 담당은 PM(정책·실제 signer/custodian 확보), 03(공급·toolchain·closure/namespace 증거 연결), 04(Electron 실제 runtime/ABI 증거)다. 아직 없는 파일명·키·플랫폼 지원을 만들어 채우지 않는다. closure_review_status/native_build.review_status 미수락, 정책 UNCONFIGURED, namespace null·OS UNKNOWN은 그대로 유지한다.

이번02 변경은 이 NEW MD 한 개. 시험·제품 실행·download/install/build/native/host probe/DB/HTTP/ACL/delete **NOT_RUN**. Q0/native/E7·D1 terminal UNKNOWN·소진 grant·공유 WINERROR5_NOT_RETRIED는 보존하며 E7 준비를 재개하지 않는다. PM 채택→기존03 다음 자연스러운 배정으로 바로 연결하고, 진행 작업 중단·중복 배정 없이 한 번의 source+시험 delta로 검토한다.

