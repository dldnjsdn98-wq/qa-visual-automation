# 변경 소비자·기대 목록 연결 독립 정적 검토

## 판정과 범위

Task: REVIEW-DESKTOP-ISOLATION-PREPARATION-001. Revision: management-static-case-binding-20261009-01. Owner/reviewer: 기존08, 01a06d9e-1f60-74e0-b8f2-c5af626c0f32. Root: C:/Dev/qa-visual-automation. Branch/commit: null/null. 난이도 상, 요청 gpt-6.1-sol/high, 실제 적용 모델 unverified.

Disposition: **ACCEPTED_STATIC_CHANGED_CONSUMER_BINDING_ONLY_WITH_BEHAVIOR_NOT_RUN**.

변경된 preflight.py와 wrapper.ps1의 외부 기대 목록 소비, manifest/adoption/역사 source lineage/봉인 연결 및 B01–B20 설계에 한정한 수용이다. 이 범위의 수정 요청 finding은 없다. 원본16개, 기존 architecture/privacy001002, 828 기대 목록 자체의 의미론적 승인, 기존101 선언/16wire 및 완료된 지원 검토는 다시 열지 않았다. 실제 828개 등록·출력, 동작·실행 준비·containment를 수용한 것이 아니다.

전송 성공, 착수, 검토 완료, PM 채택은 별개다. 본 검토는 로컬 pair와 own-chat final로만 제출한다. Outgoing message: NOT_SENT. PM의 이 새 검토 채택: NOT_OBSERVED. 기존 inventory에 대한 PM receipt만 입력으로 확인했다. 새 TaskID/chat/support/subagent, 공유 상태 수정, 원본 수정, 설정/보안/권한 변경, Git/commit/push/배포/DB 초기화/삭제는 없다.

## 활성화와 정확한 입력

현재 reviewer activation: .orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-case-binding-20261009-01.md, 3592 bytes, SHA256 c0d22ecbd72500dd4b43136a525de21a961ff316cbbc816ff40d1b0f5002e312. 현재 owner activation: .orchestration/handoffs/PREP-DESKTOP-ISOLATION-CAPABILITY-001-case-binding-20261009-01.md, 9407 bytes, SHA256 9b653379955394e664420605204c695c01636de9c00637698e3c9014717bfd1b.

입력 index: .orchestration/reports/PM-first-execution-route-20261009-01/review-inputs.json, 23579 bytes, SHA256 3fb449b5972937ef3bd8b5bab6bd39d0a043d2750e625d0d86af72763252f2b2. 그 index.inputs의 121개 고유 경로/2599186 bytes만 검토 입력이다. 각 파일의 정확한 bytes/SHA256은 이 봉인된 index에 있다. 역할 prompt와 handoff TEMPLATE는 지침으로 사용했다. 현재 shared4는 index 밖이므로 더 좁은 활성화 범위에 따라 읽거나 수정하지 않았다.

live AGENTS: 11071 bytes, SHA256 7435c8025eff810c1278d24081cdb87a1d700d2971e16160d9109b7ef2e3ed3a. 역사 AGENTS는 역사 입력으로 유지했다. 현재 삭제 정책도 유지하며 삭제 필요가 없어 아무것도 삭제하지 않았다.

다음 표의 첫 8개 상대 leaf는 .orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-case-binding-20261009-01/ 아래다.

| 검토 입력 | bytes | SHA256 |
| --- | ---: | --- |
| preflight.py | 23017 | 937119a93c12a86f61be0aca407cddd2734d9c68a367d85f9c77e1e2bbc676bd |
| wrapper.ps1 | 49560 | f5320e664c5624a72787327e3d11c6b9adbf550658e188ecca3054adb66a8e63 |
| wrapper-inputs.json | 24567 | 3ef5d4036d9344ec1957ae6d58d8452fcd0ed286db7124cf0b52dc8c263b8172 |
| publication-integrity.json | 32217 | fe4514511dc41af4aec5b5baf899a6be608745b7770545e4c70e6dab4fc66a4d |
| expected-case-inventory.json | 111470 | 485df78fd03f7674ffc58a74ea1b1b616c59e5c951e69264680591f94499cd96 |
| static-cases.json | 33512 | ec106e393e097af51c9a84cdc49faa0326db95beb8a8ecc8ad3e0b8f54937118 |
| coverage.json | 9193 | 326cffb9b78e98cae63e0e7b620332a4e04efb336d6b53eb597c586764de144c |
| README.md | 6101 | bbab2ffda4c62f6d586ecac240742900fef1bc599233da4a5714c07e98e19a35 |
| owner report, matching case-binding stem in reports | 12586 | aac933dbee29074c2aa51af391c53cb52cf967895478753ae35c9b6d5e29d423 |
| owner handoff, matching case-binding stem in handoffs | 5557 | 5f7289d8dff92566772a59f2d2c60b6f4669db9ef3e4d9e841fc9a4c58fcdef9 |

역사 R3 package: .orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-wrapper-20261009-03/. 역사 manifest는22776 bytes/fb1521c1bdcea2b305e268dc8b3754146f21de0e8ca5c122c331191a7edd8d02, integrity는34924 bytes/d2313e764f1afe98e212eed2c39f2891104693f10957ba50dccf38bd54d7ee43다. 이 둘은 현재 derivative metadata의 별명이 아니다.

기존 inventory PM adoption: .orchestration/reports/PM-exact-cases-acceptance-20261009-01/intake-receipt.json, 1379 bytes/9c0f4e78fc7209ce9da410512d991760dff5fd856ec3bcc737328a1326f59476. scope ACCEPTED_STATIC_EXPECTED_CASE_INVENTORY_ONLY_WITH_BEHAVIOR_NOT_RUN, 828 IDs/78 units/8 groups, findings=[], behavior NOT_RUN, runtime_authorized=false, current_manifest_caseIds_empty=true. 새 소비자 검토의 PM 채택으로 해석하지 않았다.

## 소스상 연결과 변경 영향 검토

1. preflight.py:79–107의 별도 bounded metadata reader와 110–246의 expected_case_binding이 고정 sidecar bytes/hash, 828 기대 ID, ASCII ID 문자/길이, 고유성, global ordinal/withinSite, 78 units/8 groups와 집계, sorted ASCII+LF 26290 bytes/1fe805f7218f2008ee9c004d2285dcedc2d5576833ab3f670d68d47af493318d를 검증한다. 이는 기대 목록 신원용 직렬화이며 결과 encoder/fit estimator를 실행한 것이 아니다.
2. preflight.py:190–229와 wrapper.ps1:245–283은 고정 역사 manifest/integrity, core60/1021613, historical59, policyMapping/lineage/prior authority4, old sourceBindings21 및 현재 preserved16 pin을 연결한다. inventory의 13 sourcePins는 원래 등록 관련11 leaf와 역사 metadata2의 정확한 집합이다. 역사 metadata를 현재 derivative로 치환하지 않는다. 기존 16개 whole leaf와 sidecar의 실제 바이트 보존은 별도 정적 비교에서도 확인했다.
3. preflight.py:230–244와 wrapper.ps1:284–295는 고정 receipt pin과 currentAuthority에서 정확히 한 번의 참조, 정적 승인 scope/count/no-runtime 사실을 확인한다. owner의 count나 출력이 expectation을 정의하지 않는다.
4. preflight.py:368에서 기대값을 로드하며 Guard 설치406, reviewed run_fake module 실행416 이전이다. 별도 기대값은 _WRAPPER_BINDING.expectedCaseBinding으로 전달된다(410–413). wrapper.ps1:616의 로드는 evidence directory/process 생성·Start 이전이다. 실제 Python stdlib/controller startup을 포함한 실행 관측이나 loader containment 증거는 없다.
5. wrapper.ps1:454–464는 같은 봉인 sidecar를 재로드해 wrapper의 prelaunch expectation과 비교하고, Ordinal HashSet으로 결과의 정확한828 ID membership/set equality를 확인한다. 같은 수의 대체나 case-only variant도 허용하지 않는다. 466–481은 정확한 case shape/ID, actual/expected에 맞는 PASS/FAIL, summary/failed IDs와 exit0/1을 유지한다. 정직한 FAIL을 PASS로 바꾸지 않는다. duplicate JSON key는 ReadJSON/UniqueJSON 경계에서 거절된다(54–73,442).
6. BINDING_BOOTSTRAP_READER_MISMATCH라는 이름에도 불구하고 455의 직접 비교 대상은 wrapper-prelaunch와 wrapper-reload이다. Python이 실제 사용한 ID tuple을 결과로 attest하는 새 field는 없으며, unchanged run_fake는 추가 expectation field 자체를 소비해 등록 검증하지 않는다. 두 소비자가 동일 고정 sidecar/hash/manifest와 봉인 소스를 독립 검증하는 소스 연결을 정적으로 확인한 것이지 실행된 bootstrap-versus-reader attestation을 확인한 것이 아니다. 이를 실행 검증으로 확장하지 않는다.
7. 현재 wrapper.ps1:545–564 및 preflight.py:287–293의 명시 활성화/authorized revision/userCommand/runtime/transitive closure 차단은 유지된다. 실제 manifest는 STATIC_PREPARATION_ONLY, userCommandActivated=false, runtime UNVERIFIED/closure=false/빈 files와 modules, legacy completeness UNVERIFIED/caseIds=[]다. accepted static expectation은 actual 등록 목록이나 실행 허가를 대신하지 않는다.

변경 외 경계는 의미론적 재검토 없이 plain text 지정 block 동일성으로 확인했다. wrapper StringPrivacy부터 ValidateResult 직전까지8830 chars와 NewCapture부터 외부 try 직전까지1895 chars, preflight runtime_module부터 launch 직전까지609 chars, Guard부터 sys.meta_path 교체 직전까지1485 chars가 각각 old/new 동일했다. 개인정보·retained goldens/관측 경계, capture/publication, runtime identity/import guard를 새로 수용한 것이 아니라 기존 경계 불변을 확인한 것이다.

runtime/evidence 전체 metadata 비교의 두 차이는 허용된 derivative 변경으로 해소했다: potentialFileRoles 마지막 설명만 기존22 package leaves에서23 nonself leaves로 갱신됐고, evidence.root만 새 revision의 경로로 바뀌었다. 실행 사실/허가/보안 cap은 변경되지 않았다. 오래된 coverage finding002 PENDING/OPEN 문구는 보존 역사이며 현재 scopePreserved/history.R3와 구분했다. 완료된002 검토를 다시 열지 않는다.

## B01–B20 설계와 소스 대응

모든 행의 actual=null/status=NOT_RUN이다. 다음 표는 실행 성공/거부 결과가 아닌 정적 oracle 대응이다. post-pin structural oracle는 고립된 내부 분기 설계이며 변조/reseal/실행 허가가 아니다. 실제 변경 파일은 전체 byte seal에서 먼저 거절될 수 있다.

| ID | 설계·소스 대응 | 상태 |
| --- | --- | --- |
| B01 | 두 binding reader의 고정 sidecar 로드; 별도 게이트 유지 | NOT_RUN |
| B02 | 부재 파일: bounded reader/outer guard, safe generic/bootstrap rejection | NOT_RUN |
| B03 | 827 rows: BINDING_COUNTS, preflight145–148 및 wrapper count checks | NOT_RUN |
| B04 | 829 rows: dedicated list bound828, BINDING_METADATA_CAP | NOT_RUN |
| B05 | 중복 ID: preflight172, wrapper Ordinal uniqueness, BINDING_DUPLICATE_ID | NOT_RUN |
| B06 | ordinal/withinSite drift: preflight173–177 및 대응 wrapper row checks | NOT_RUN |
| B07 | 동일828 고유 수라도 대체: sorted set digest, preflight183–188/wrapper238–244 | NOT_RUN |
| B08 | preserved16 pin drift: preflight214–215/wrapper266–268 | NOT_RUN |
| B09 | 역사 metadata 치환: fixed lineage pin, preflight190–198/wrapper245–250 | NOT_RUN |
| B10 | core60/priorauthority4 drift: preflight201–210/wrapper251–258 | NOT_RUN |
| B11 | adoption reference/pin/부재: preflight230–236/wrapper284–288 | NOT_RUN |
| B12 | adoption scope/count/no-runtime drift: preflight237–244/wrapper289–295 | NOT_RUN |
| B13 | 별도 depth32/nodes20000/string8192/chars131072 bounds; result/privacy cap 불변 | NOT_RUN |
| B14 | wrapper prelaunch/reload 비교455, BINDING_BOOTSTRAP_READER_MISMATCH; 직접 Python attestation 아님 | NOT_RUN |
| B15 | result827/829: wrapper456–457 CASE_COUNT | NOT_RUN |
| B16 | 동일828 ID 대체·case-only: wrapper458–464 UNEXPECTED_CASE | NOT_RUN |
| B17 | wire duplicate key: wrapper54–73/442 OUTPUT_JSON_INVALID | NOT_RUN |
| B18 | 정직한 FAIL+summary+exit1: wrapper473–481, no forged PASS | NOT_RUN |
| B19 | 현재 명시 활성화/preparation/usercommand/runtime 차단 | NOT_RUN |
| B20 | raw bytes/strict UTF8/sequential identity drift: binding/outer pin checks | NOT_RUN |

검토상 source/design mapping은 수용하지만 B01–B20의 실제 테스트 PASS를 기록하지 않는다. safe published code와 내부 marker도 구분한다. 모든 내부 semantic marker가 모든 차단 위치에서 그대로 밖으로 반환된다는 주장은 없다.

## 보존·봉인·독립 도메인 회계

16 preserved whole leaves: shared.py, validation.py, ledger.py, control.py, core.py, observation.py, fixtures.py, test_validation.py, test_ledger.py, test_control.py, test_core.py, test_observation.py, run_fake.py, contract-fixtures.json, interfaces.md, retained-input-goldens.json. 역사 R3와 현재 derivative 바이트가 각각 동일하다. run_fake.py는9953 bytes/09d3464b6cdd94eded6208ddc011e41d2ba89515c74aed41495b115c15ba95bc로 보존된다. accepted inventory도111470 bytes 원본 그대로다. historicalCases/cases/residualCases/wireDeclarations/residualWireDeclarations saved arrays는 그대로다(기존101/16 의미 검토 재실행 없음).

현재 artifact22, package24(artifact22+manifest+integrity), integrity outputs25(package nonself23+ownerpair2), sourceBindings22와 manifest.artifacts, coreInputPins와 inputs, currentAuthorityPins와 currentAuthority, expectedCaseBinding refs가 연결된다. 실제 한정 package directory도24개 regular nonreparse leaves/no extra였다. integrity 자체는 index/external seal 대상이며 자기 hash를 자기 내부에 넣지 않았다.

| 도메인 | 실제 bytes / 조건 | 결과 |
| --- | --- | --- |
| core60 | 1021613 + manifest24567 =1046180 <=1048576 | PASS 정적 회계 |
| authority6 | 39464 + manifest24567 =64031 <=65536 | PASS 정적 회계 |
| manifest | 24567 <=27000 및 effective core headroom26072 | PASS |
| source artifacts22 | 677623 | 봉인 일치 |
| package24+ownerpair2 | 752550 <=1048576 | PASS |
| ownerpair | 18143 <=32768 | PASS |
| integrity | 32217 <=65536 | PASS |
| inventory | 111470 <=131072 | PASS |
| external unique union95 | 1846636 | core60+authority6+context30, adoption 중복1 제외 |
| review input union121 | 2599186 | external95 + package/pair26, exact index 일치 |

history context30의 합은786938 bytes다. 위 입력 도메인은 서로 다른 제한이며 전역1MiB 입력 보장 또는 추가 출력 allowance를 만든 것이 아니다. 자기 reviewer pair는 index의 owner package+pair 도메인에 합치거나 owner 봉인에 넣지 않고 별도 reviewer pair<=32768을 검증한다.

future stdout JSON+LF196608, captured stderr16384, receipt32768, ONE execution evidence1048576, N1032192/R16384는 그대로다. evidence published stderr fixed notice cap1024와 captured stderr cap16384는 별개다. saved evidence leaf caps230400/with status230528는 예측 실행 출력/메모리/시간/원자성 증거가 아니다.

## 실제 수행한 확인과 도구 기록

명령은 후보 함수를 호출하지 않는 Get-Content, Get-Item/Get-ChildItem(정확한 package만), Get-FileHash, IO.ReadAllBytes/ReadAllText, strict UTF8 decode, saved JSON ConvertFrom-Json, 고유 경로/byte 합계 및 IndexOf/Substring의 평문 동일성 비교였다. 실제 실행한 정적 작업은 다음과 같다.

- 1d7d42 exit0: index121 모든 size/hash/strictUTF8/root containment/finite ancestor nonreparse/two sequential byte reads, failures=[].
- 4de85f,36f3f3,b3ec1d,f7449c,6ed187: preflight 전체436줄 및 wrapper 전체771줄의 분할 평문 읽기. owner report/handoff/README whole read41dfe1, active owner/adoption read235769. B01–B20/coverage binding의 한정 전체 출력5aea00.
- a0e789 exit0: saved metadata/old16 byte equality, inventory exact reproduction, unchanged old arrays, seals/refs/core/priorauthority, domain union/caps. runtime/evidence 비교 차이는 후속0c7fda exit0에서 허용된 설명·경로 변경으로 해소.
- 0c7fda exit0: runtime/evidence old/new projection 및 지정 plaintext block4개 exact equality PASS.
- b6597c exit0: 현재 reviewer/owner activation whole reread. 344ab2 exit0: 핵심 binding/실행 전 순서/result 소비자 및 모든 B01–B20 디자인의 한정 출력. d5c622 exit0: exact package24 leaves와 integrity outputs25 projection. 9f7010 exit0: TEMPLATE와 지정 gate/source rows 읽기.
- 1babe9: 최종 쓰기 전 index identity와121 pin/strictUTF8/전체 ancestor/two-read PASS, count121/bytes2599186, package24/outputs25 및 NEW pair absent/parent nonreparse 출력. shell session75430은 그 출력 후 종료 상태가 아직 관측되지 않아 exit0로 기록하지 않는다. 후속 결과는 own-chat final에서 구분한다.
- bf3dca exit1: reviewer prompt는 읽었으나 TEMPLATE를 reports 아래 잘못 지정하여 file-not-found. 이는 권한/자동 검토 거부가 아니다. prompt에 명시된 정확한 handoffs/TEMPLATE.md는9f7010에서 정상 읽었다. 후보 실행이나 차단 재시도는 없다.
- 6ed187의 소스607–771 출력은 완전했으나 뒤따른 광범위 metadata 출력과9b760c projection은 일부 truncated였다. 그 truncated 출력을 완전한 metadata 검토 증거로 사용하지 않았고 필요한 한정 정보는5aea00/a0e789로 확보했다.

파일 게시에는 apply_patch만 사용한다. 게시 직전 fresh targets 부재와 parent ancestry를 재확인한다. 게시 후 own pair 전체 strictUTF8/finite nonreparse/two reads/full readback/size/hash/pair cap 및 frozen121 불변을 확인하며 결과와 정확한 pair bytes/SHA256은 own-chat final에서 외부 봉인으로 제시한다. self hash는 자기 파일 안에 넣지 않는다.

NOT_RUN: candidate parser/AST/regex/import/compile/execute/helper/model/fixturebuilder/harness/pytest/fake/runtime/encoder/output-fit/probe/query. 코드 문법 또는 실제 기능 테스트를 통과로 표시하지 않는다. 동작 attempts/tests/passed/failed 모두0, behavior NOT_RUN이다. 제한된 정적 읽기·saved data bookkeeping은 실제 수행했으며 그 PASS는 동작 PASS가 아니다.

## 미해결 게이트와 다음 소유자

runtime/controller/transitive closure UNVERIFIED, actual828registration UNKNOWN, completeness.caseIds=[], fullbehavior CLOSED, usercommand NO_GO, trial policy PENDING/no execution permission, fullQ0 NO_GO, 12AC NOT_RUN, PROOF BLOCKED, grants CONSUMED/noRetry, failedPython395970 UNKNOWN/noRetry, Phase1/2 ACCEPTED 및 Phase3 IN_PROGRESS를 보존한다. atomicity/hardlink/OS-loader containment/hard memory/walltime/resource/output-fit는 입증하지 않았다.

다음 소유자는 PM01이다. PM은 이 로컬 immutable reviewer pair의 정확한 bytes/hash를 직접 수신·검증한 뒤 이 좁은 정적 판정의 채택 여부를 기록한다. 기존 inventory 승인이나 본 source-only 판정을 실행 승인, native/fixture/VM/copy/build 착수 또는 full Q0/phase 완료로 승격하지 않는다. 이번 제출만을 근거로 공유 상태·선행조건을 직접 변경하거나 outgoing message를 보내지 않는다.
