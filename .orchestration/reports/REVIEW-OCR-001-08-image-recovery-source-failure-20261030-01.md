# Image recovery 시험 소스·실패 증거 독립 검토

2026-10-30 Asia/Seoul. **ACCEPTED_TEST_SOURCE_AND_FAILURE_EVIDENCE_ONLY**. 계획의 네 조건을 반영한 새 시험 소스와 기록된 실패 증거를 범위 한정 수락한다. 새 수정 요구사항0. 행동 PASS·제품 수락·최종 타입 검사 통과는 부여하지 않는다. Current status는 IMPLEMENTED_VALIDATION_BLOCKED / 사례 NOT_RUN이다.

기존 REVIEW-OCR-001/08, 원본 thread 01a06d9e-1f60-74e0-b8f2-c5af626c0f32. 난이도 중, requested gpt-6.1-sol/medium, actual unverified. PM Astra/medium. Root C:/Dev/qa-visual-automation, branch/commit null/null. PM-image-recovery-review-resume-20261030-01.md 전체를 읽고 미완료 검토만 재개했다. 이전 compaction 이후의 과거 전송 조사는 이 검토 완료 증거가 아니며 이번에는 재개하지 않았다. live AGENTS 전체, exact04 report/handoff, PM activation, 기존08 계획 pair, current test와 지정 evidence를 읽었다.

## 소스 판정

frontend/tests/image-recovery.test.tsx의 단일 it(31–141행)를 기존 계획과 대조했다.

1. Pending/effect 순서: BlobA 다음 BlobB를 deferred로 유지한다. 99–108행은 이미지 alert 내 retry 1click 뒤 waitFor로 request2/A revoke1/이미지 없음/loading을 관측하고, pending 중 decode alert와 expectations가 유지되는지 확인한다. 동기 클릭 순간 해제를 요구하지 않는다. 110–117행은 B resolve를 act로 처리하고 URLB/alert·loading 제거/A만 해제 상태를 확인한다. 현재 useRequest identity와 ScreenshotImage data effect 계약에 맞는다.
2. 선택·baseline: 이미지 section의 alert에서 정확 오류 문구를 확인한 후 anchored button name으로 선택한다. 전역 중복 버튼 선택이 없다. 최초 screenshot/expectations/profiles 각1, history all+succeeded 정확2 query가 settle한 뒤 baseline을 잡는다. retry pending/B 표시/unmount 후 다른 조회 증가0, content 정확1→2, 세 번째 요청 trap을 유지한다. current expectations도 오류/pending/B 상태에서 확인한다.
3. 격리·trap·cleanup: content URL/binary/live AbortSignal을 검사하고 A/B 외 요청을 기록 후 throw한다. CRUD/upload/OCR/result 등 예상외 메서드와 실제 fetch를 막고 finally에서 호출0을 검사한다. UI가 catch한 rejection만으로 통과시키는 구조가 아니다. synthetic sessionStorage만 사용하고 write/remove0을 검사한다. URL constructor를 상속해 생성자를 유지하며 create/revoke만 격리한다. 성공 경로의 revoke 배열은 A1/B1/총2다. 실패 경로도 cleanup→deferred settle under act→trap 검증→nested finally에서 mocks/globals 복원 순서다. 복원 전에 unmount하므로 pending completion이 실제 함수에 닿는 위험을 제한한다. 실패 시 finally assertion이 원 오류 표시를 바꿀 수는 있으나 실패를 PASS로 바꾸지는 않는다. 실제 실패경로 동작을 실행해 입증한 것은 아니다.
4. 실행 분기: config는 QA_API_BASE_URL truthy일 때 integration만 선택한다. 원04의 두 명령은 각각 PowerShell child process에서 이 값을 empty로 지정했다. 영구 설정 변경 없이 unit 분기를 선택하려는 명령과 package scripts가 일치한다. Vitest config load 자체가 실패했으므로 분기 실행 성공이나 child 환경의 독립 관측까지 주장하지 않는다.

원본 snapshot과 current test의 유일한 줄 차이는 getByRole의 unsupported exact:true 제거 및 name을 /^다시 불러오기$/로 바꾼 것이다. 정확 버튼명 선택 의도를 보존하는 타입 옵션 수정이며 요구 약화가 아니다. 제품 screenshots/common/API/types 및 runner/config/setup/package는 실행 전 핀과 현재 bytes/hash가 일치한다. 이번 검토에서 제품·04 소스를 수정하지 않았다. 실제 decoder/브라우저/HTTP·DB·native OCR 증거는 없다.

## 원04 실행과 저장 receipt 대조

원04 thread **01a070d8-d6fd-7773-bb3b-64813e89e1d8**, 최신 image-recovery turn의 명령/출력만 읽었다. Backend03 기록은 사용하지 않았다. read_thread 원 commandExecution 출력 문자열과 두 저장 JSON의 output을 각각 비교해 정확히 같음을 확인했다. exit도 각각 일치한다.

|실행|원04 item / receipt chunk|명령(cwd C:/Dev/qa-visual-automation/frontend)|실제 결과|
|---|---|---|---|
|typecheck1|exec-fbe6eb9c-02ff-4820-9cec-b1184f67fbae / bfdd80|$env:QA_API_BASE_URL = ''; npm.cmd run typecheck -- --incremental false|exit1, 7.6881387s; 원 item duration7688ms. TS2769 test(99,74), 'exact' does not exist in type 'ByRoleOptions'.|
|Vitest1|exec-823b549e-40f5-4337-b81f-407ec4bf3d08 / c37ff3|$env:QA_API_BASE_URL = ''; npm.cmd test -- tests/image-recovery.test.tsx|exit1, 2.4631178s; 원 item duration2463ms. failed to load config / [plugin externalize-deps] / Error: spawn EPERM.|

두 원 item은 terminal failed/exit1이며 receipt에 ongoing session_id가 없다. 장기 실행을 반환한 기록은 아니다. 이것을 전체 host의 잔존 process tree 부재 보장으로 확대하지 않는다. 시작·종료 달력 시각은 owner receipt에서 **NOT_CAPTURED**이며 이번 대조도 이를 보충하지 않는다. wall duration과 순서는 보존하고 시각을 꾸미거나 재실행하지 않았다.

원 typecheck는 원본8240바이트/cb4c87…에서 FAIL, 허용1/1 소진이다. 이후의 정적 수정본8229/69d332…는 typecheck NOT_RUN이다. Vitest는 config startup 실패로 **사례 NOT_RUN**, assertion failure나 test PASS가 아니다. OS spawn EPERM 원문이며 자동 승인 검토의 실행·rejection 원문은 관측되지 않았다. 소스 제품 결함도 입증하지 않는다. owner의 실패 분류와 증거 한계 표시는 적절하다.

## 입력 무결성

inputs-before12개와 pins-after7개를 독립 bytes/SHA256 대조했다. 과거 test pin은 보존 snapshot에 대응시키고 current test는 새 pin으로 비교해 전부 MATCH. 이 19개 참조의 파일 및 모든 상위 경로는 nonreparse였다. owner pair/추가 evidence 핀도 아래와 같다. 경로 기준은 C:/Dev/qa-visual-automation, evidence/는 .orchestration/reports/FRONTEND-OCR-001-04-image-recovery-20261030-01/이다.

|경로|Bytes|SHA256|
|---|---:|---|
|frontend/tests/image-recovery.test.tsx|8229|69d332bdbb780cb2b6f7167db5dd1f58658fa7597c3532018998313b5d82fda6|
|frontend/components/screenshots.tsx|30062|2e60f2acf3fec9278296435f606f1befcf0ab9113c818217f75f0126f9a7d079|
|frontend/components/common.tsx|6098|c92d73a68150297da8e74b10358f6887eb00bc839a44178d911d3aa1c4de4d16|
|frontend/lib/api.ts|11838|d6ef85996af23b93736d4fbfd09117ef24a6e3f2011edfbe17a80d65b0d356e5|
|frontend/lib/types.ts|9859|9b2168f035a08edaacb82dd6c47b1127eadac565249b4cbc08735b5bcc052757|
|frontend/vitest.config.mts|265|bf3d742a3447fdb1cb11d3864801a52bb0bb1bb95f2257e020ec414d10f8e6b9|
|frontend/tests/setup.ts|241|1cf89837ad34176d1b92154f69be7cdcbdc2b9cb12e5b1480f4fbf9c18fc5513|
|frontend/package.json|793|d0fc3711f372c21581a66757133f2171f34c05d5f6331f1b39db0a17956198bd|
|AGENTS.md|28005|eaf4e7dac8c8517a87c58433c9722176a6cde8081822d4794050599a92506f34|
|.orchestration/handoffs/PM-image-recovery-test-activation-20261030-01.md|2524|666365d92ed7aa51eab1c076ea727c1a28c76fe515f5810f3c8c250b2df0e8a8|
|.orchestration/reports/REVIEW-OCR-001-08-image-recovery-plan-20261030-01.md|6215|0f3e7dad86809a2daf72718e18488b5b50481b2b7c8b4c1e76b50a58f386473d|
|.orchestration/handoffs/REVIEW-OCR-001-08-image-recovery-plan-20261030-01.md|2721|8fd78d35681db6f12c97faf41ce197eb7688ed3c92567cdd82f65b2b7be838e9|
|.orchestration/reports/FRONTEND-OCR-001-04-image-recovery-20261030-01.md|6872|de63abbf5e91fbb5923c45d7a088c9c2bb281b7643a73e9187e41b14ed70265c|
|.orchestration/handoffs/FRONTEND-OCR-001-04-image-recovery-20261030-01.md|2279|31f4207f443c65a2f424bac0b7c40b80605608f32b0dfbb880d680f7903a5255|
|evidence/image-recovery.before-type-correction.test.tsx|8240|cb4c87f44e271bc71e416dece58fa9d3f3c8cabea7e9c4582491e7c9b40e5273|
|evidence/inputs-before.json|1948|6abc200641d513c00f18032813eeab5ed1256270189d2c2830b7f3af16fb9554|
|evidence/typecheck-attempt1.json|760|44d0135c4d1e79f74d4c4ed95e311355e5da60eebddc36de14e9f22342b15eeb|
|evidence/vitest-attempt1.json|3619|434447ef6030484730bc04f37ac0fd8a5d71461c6ca17c51ce1bb1c58d6322fa|
|evidence/pins-after.json|1504|65a43ca2a7bc3bf3766b744b7a6f0c37334dba73de44afcc54faa5795a5d487a|
|.orchestration/handoffs/PM-image-recovery-review-resume-20261030-01.md|3128|63e214d631d8b5233b1d019f0659b7242979cf6d68f1220fed235a3f1a8066c9|

## 남은 검증과 다음 조율

수정본69d332…에 대한 **별도 typecheck1회 활성화는 적정**하다. 실제로 발견된 unsupported selector option의 최소 수정이 타입 오류를 해소했는지 확인할 필요가 있으며 원 typecheck는 정상 기동해 타입 오류를 반환한 실행이다. PM이 정확 source pin/cwd/명령/횟수/종료·증거 조건을 지정해 별도 판단할 수 있다. 이 의견 자체는 실행 승인이 아니며 이번에는 수행하지 않았다. 기존 typecheck FAIL/1회 소진을 reset하지 않는다.

Vitest 재실행은 이 의견에 포함되지 않는다. 수치상 max2 중 잔여1, 일반 자율 승인, source-only 수락만으로 spawn EPERM 동작을 재활성화하지 않는다. 다른 runtime·권한 확대·ACL·설정 실험도 허용하지 않는다. 정확한 applicable disposition 없이는 차단 상태를 유지한다. 최종 동작 검증은 여전히 미완료다.

Reviewer 실제 작업은 한정 정적 읽기·hash/비재분석점 확인·원04 기록/receipt 대조와 own NEW report/handoff 작성뿐이다. typecheck/Vitest/시험/import/브라우저/HTTP/DB/native/host/설치/삭제/ACL/push0. 04·11·PM shared/history 수정0, 과거 denied tempdir 재접근0, 완료 suite 재실행0. actual01 CONSUMED/readinessFAIL/closureUNKNOWN/check49, actual02 NOT_AUTHORIZED, Phase3 BLOCKED를 유지한다. PM 단일writer/독립 검토·기존 기록을 보존한다.

Next PM01a06f36-8c18-7e01-8783-34f726415b9b가 이 source/failure-only 결과를 접수하고 corrected typecheck의 별도 최소 활성화 여부를 판단한다. matching handoff는 C:/Dev/qa-visual-automation/.orchestration/handoffs/REVIEW-OCR-001-08-image-recovery-source-failure-20261030-01.md. 검토 완료와 후속 실행·제품 완료를 구분한다. 새 helper/chat 없음, 필요시 live AGENTS MD-first 안전 인계 유지.
