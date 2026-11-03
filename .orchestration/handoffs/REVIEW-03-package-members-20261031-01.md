# 03 package member mapping — 구현·실패/보정44PASS 한정 독립 검토

2026-10-31 Asia/Seoul. Root C:/Dev/qa-visual-automation.
Reviewer08 → PM 01a06f36-8c18-7e01-8783-34f726415b9b.
상/requested gpt-6.1-sol/high; actual unverified.

**ACCEPTED_PACKAGE_MEMBER_MAPPING_SOURCE_AND_RECORDED_44PASS_ONLY / 필수 finding0.**

Package mapping 소스와 같은 검증 사이클의 최초 실패·보정44PASS를 함께 한정 수락한다. 기존17/67 및 capture guard 리뷰를 재사용했으며 실제 build/native 승인은 아니다.

## 고정 입력

폴더 C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-package-members-20261031-01/.

| 입력 | bytes | SHA256 |
| --- | ---: | --- |
| handoff.md | 5042 | 31fa831c703cd4b32693f7de8caf7ab9a53852a1eb9abbe989aaefe0dfc587aa |
| submission-manifest.json | 7367 | 354e183f93b32b0791a960a8d60b07515cd274c2ba5a4a43280a9c14acd48a0f |
| result.json | 6889 | ad22459a0f04bef52be8bd94b17be729f09c32b249f222690c6d5505657b9ef6 |
| desktop/bootstrap/build_bootstrap.py (root 기준) | 41747 | 49687dc08dbc2e863571838931f8dcf3891b493b6e167ca1e6d7841b42ba8174 |
| tests/backend/test_desktop_builder_binding.py (root 기준) | 12868 | 97320e33aacfd8e2e83bed26a6c05be8bf7d7a70a72931f17792b85d3bfc5f97 |

최종 candidate-verification-lock-r2.json64111/4f19a302894a3c9f4aeed13d5ce9f8979f85bbc7fbaa0953dc1af129b11870a8,
source-binding-r2.json2877/9a7911cfd3db16d5d932715acf777ae3c55bf5532cd0e80a300832b9158b5604,
test-plan-r2.json11679/2d40c4348e3cb2d702384414507e52953e7da2975f20a4fca3b77b1256b932aa도 대조했다.

## 구현·공급 경계

C:/Dev/qa-visual-automation/desktop/bootstrap/build_bootstrap.py:289–354는 정확 payload 집합·wheel SHA/길이를 확인한 뒤 모든 ZIP member를 읽어 실제 길이·SHA로 pure/native 목록을 생성한다. 선언된 두 목록을 완전히 비교하며 directory/symlink/특수파일/encryption, 잘못된 상대 경로, .data relocation, pth/pyc/외국 native 종류 및 범위를 거부한다. Source와 package 간 대소문자·파일/디렉터리 prefix 충돌을 pure 영역에서, package 간 충돌을 native 영역에서 차단한다. 길이0인 정상 member도 member_bytes에서 검증 가능하다.

316행의 orig_filename == filename 요구로 정규화되기 전의 위험한 ZIP 이름이 사라지는 경로를 거부한다. 331행은 native 확장자가 아닌 MZ/ELF payload의 pure 편입을 막는다. Native 관측2개는 별도 runtime/ 경로·declared module name과 null signature_binding/publisher를 유지한다. Module 문자열은 import qualification이 아니다.

357–367행은 각 관측 native에 대해 artifact/member/path/SHA/length/module이 같은 runtime 선택이 정확히 하나이고 명시 서명 방식이 있어야 한다. 실제 collect:371–374가 mapping 재검증과 이 gate를 호출한 뒤 기존 per-member bytes/publisher/signature/runtime closure 조건을 적용한다. runtime_files=null 또는 미선택 서명은 거부된다. Pure 시험은 collect/prepare/output/native 엔트리포인트를 금지하므로 이 연결은 소스 판단이며 실제 collect/build 성공으로 확대하지 않는다.

고정된 wheel7개를 별도 readonly ZIP stream으로 읽어 candidate와 exact entry set/count 및 모든 member length/SHA를 대조했다. 차이0: tuf26, securesystemslib48, cryptography106+native1, cffi29+native1, pycparser23, urllib342, rfc8785 7. 합계 archive281/native2/정상 empty9다. 파일시스템 추출·wheel import·제품 코드는 실행하지 않았다.

expected_build_lock:154–194는 이전 수락 basis9999/ad3554cbde910d1df56512754f976bf65d2a0786c242b7ff01e1f7ae3fa67450와 고정 wheelhouse만 사용한다. Basis↔최종 candidate의 별도 정적 구조 diff에서 package mapping 외 변경은 현재 builder pin/길이, 지정 provenance(builder_binding/basis hash/source_manifest)와 해당 limitation 설명뿐이다. 원래 supply pin·policy·미확정 closure/qualification은 보존된다. 전체 candidate에 대한 canonical(expected)+LF 비교와 fixed path/no CLI-env override/no historical fallback을 유지한다. 현재 candidate hash를 builder에 내장하지 않아 self-hash cycle이 없다.

## 최초 실패와 보정 실행

첫 raw793/58e1b2456396298cf452177963ed2fbfbc04a974a1870564c20c5ba03a369796은 **43PASS/1FAIL/0SKIP,13.65s**다. Raw-backslash case의 “DID NOT RAISE BuildBlocked”를 확인했다. First child55252 EXITED/exit1, terminal ff8e0ec23cc529d68788b4503a376bcd8ffdadad2958b853fbb0437adec16af2 및 FAILED_STOP을 보존했다. Session17229/최종1fccc0/wrapper exit1은 pinned first-result의 기록이다.

보정 diff는 raw-name reader guard와 synthetic_wheel의 ZipInfo.filename 원문 지정 및 별도 R2 입력 binding이다. 같은 거부 assertion을 유지하고 실제 악성 raw 이름을 쓰도록 고쳤다. 최초 candidate/plan/runner/result 및 첫 실행 소스 snapshot을 덮어쓰지 않았다. 따라서 단순 assertion 삭제·명칭 변경·예산 reset이 아니다.

Final raw102/572121e6e18ed287a94acda6019cb4cd7b77f3005331420a01ff0809bfad7541은 점44개와 “44 passed in 13.58s”, stderr0/e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855다. **44PASS/0FAIL/0SKIP, attempt2/max2**를 수락한다. Child11764 EXITED/exit0, terminal fa5400e4607934f81634c316cda831e7e039ebf906ea24ff58f0e75dc71942ef, post-check INPUT_AND_TARGET_PINS_UNCHANGED다. Wrapper62748/exit0·session80055/최종25e3c0는 pinned result의 실행 기록에 근거하며 reviewer가 해당 세션을 재연하지 않았다. 충분 PASS로 동일 사이클2회 종료, 세 번째 실행은 없다.

두 실행의 terminal/raw와 R2 intent/process/post-check를 읽고 연결했다. R2 runner는 첫 known EXITED/exit1 및 고정 history/raw 핀을 선행 확인하고 exclusive lease/CreateNew/WaitForExit/drained raw/child-only 환경을 유지한다. 시험은 process/network/native library와 prepare/pin_host/output/collect/native-input/authenticode를 금지하고 memory-only ZIP fixture와 intake validation만 다룬다.

결과 *_utc의 +09:00 표기는 terminal UTC와 동일 instant다. 첫 child 완료는 2026-10-31T05:23:28.3060690+00:00. R2 intent05:27:23.4554296, process05:27:23.5015932, child완료05:27:37.8108109, post-check05:27:44.3320151은 모두 같은 날짜 +00:00 값이며 KST14시대와 대응한다. post_check_completed_kst14:27:44.0000000+09:00은 초 절삭이므로 정확값14:27:44.3320151+09:00을 사용한다. 원본 재작성·재시험 사유가 아니다.

## 사후 핀·범위·후속

독립 대조에서 submission artifacts29, R2 plan artifacts33, source12 및 두 실행 raw4 핀이 일치했다. 원본 실패/첫 입력·snapshot/이전 basis·history lock·policy/기존67 source 보존을 확인했다. 기존 overlay target297개의 exact path/length/SHA 및 파일 집합 차이0, 검사 대상 조상 non-reparse다. 새 unused cache/R2 stop/제3 execution은 absent다. 선택 base RECORD closure는 실행기의 기존 guard 구현과 실행 기록에 한정하며 reviewer가 재실행하지 않았다.

기존 Helmholtz01a19007-cd07-7742-8418-7b49b28d2ca0를 새 mapping/원문 ZIP/path/collect/native 경계의 readonly 부분에 재사용했고 필수 finding0 완료 후 close했다. Parent08은 rebase/history/실패·성공 전체 cycle/raw/terminal/사후 핀 및 ZIP stream bytes를 대조했다. 별도 품질 finding은 없다. 실제 CPython/import/runtime/native 서명·toolchain·namespace UNKNOWN은 기존 잔여로 유지한다.

이번 변경은 own NEW 리뷰1개뿐이다. Reviewer/worker의 제품 수정·Python/import/pytest/runner/native/build/compiler/download/install/DB/ACL/delete0, 제품 시험 재실행 NOT_RUN. 수행한 ZIP stream 정적 관측은 기존 wheel bytes 읽기이며 설치·추출·실행이 아니다. 기존17/67 완료 시험은 재실행하지 않았다.

PM은 mapping 소스+동일cycle44PASS 한정 결과를 채택하고 다음 실제 미완료 구현으로 연결할 수 있다. 전체 runtime/CPython/toolchain/namespace qualification을 이번 소스·시험 수락의 추가 선행조건으로 만들지 않는다. 실제 prepare/build/native/서명 권한은 별도이며 제품 readiness HOLD, Phase3 BLOCKED, E7 UNKNOWN, actual02 NOT_AUTHORIZED 및 역사 소진 권한은 보존한다.

