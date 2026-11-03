# 역할11 publication 결합 단일 지적 matching 재검토

2026-10-30 Asia/Seoul. **ACCEPTED_MATCHING_PUBLICATION_BINDING_SOURCE_AND_RECORDED_IO_DOUBLES_ONLY**. **R08-PROGRESS11-REFRESH-001: CLOSED_SOURCE_AND_RECORDED_IO_DOUBLES**. 해당 변경 범위에서 잔여 blocker를 발견하지 않았다. 실제 OS 실패·CLI 발행·브라우저·스케줄러 수락은 아니다.

기존 Reviewer08, 난이도 상/requested gpt-6.1-sol/high, actual unverified. PM Astra/medium. Root C:/Dev/qa-visual-automation. Branch/commit null/null. PM의 이번 R001 matching 재검토 배정이 authority다. Backend03의 세 지적은 별도 owner 수정 중이며 이 재검토에서 다루지 않는다.

## 고정 입력과 실제 검토

Manifest C:/Dev/qa-visual-automation/docs/progress-tracker-11/submission-pins-publication-binding.json SHA256 **e09a0b3809d7492daae3cd76c6ecd9bd400f49aeae1259e3f4115e8145f79d35**, 25 files의 실제 bytes/hash/전체 ancestor nonreparse MATCH. history/submission-refresh-01의 이전24개도 원 manifest52f4a3d…에 모두 MATCH한다.

|root 아래 입력|Bytes|SHA256|
|---|---:|---|
|docs/progress-tracker-11/tracker-model.cjs|11337|375fcf290eed6f2ed32b1ff7d944a4575403f65d89cd2a3b4d49e489f15a0738|
|docs/progress-tracker-11/publish-tracker.cjs|3802|71aa013e6b5f526bfdd3fc086f89740afc58e831f6caf6b51f1054e708a322d4|
|docs/progress-tracker-11/tracker-input.json|2379|048d9f8498b43108961275cf64d40b2be6c3bfe30305a961eb6d6bb9c5b09716|
|docs/progress-tracker-11/verify-publication-binding.cjs|9150|f2adb5586adeb036b0ec6db1b723c67855210dd32276cfb64af99dd83ced41e0|
|docs/progress-tracker-11/COORDINATOR_CONTRACT.md|9798|4ded3d411dc456b47e54ecda260f04df31724579083aef0a2ab34ca56d83bae5|
|docs/progress-tracker-11/verification-publication-binding.md|4967|aa19b10bec79db4dda7aeef5d72ac9193d36fe912ae49985da8547bff39b1b76|

발행된 index.html57914/`1284adf3c0790d0bd5758d42c734cb5e2afb81e175fd18238e0018e07eb7ec48`, state2664/`f2ef9ad8e5a9d0006b6a47b6eef08b806b6c41687c24be820886310e74cdfa9e`는 이전 제출과 동일하다. template57914도 같은 HTML hash다. 내장 publication revision1/lastSuccessfulContentUpdateAt **2026-10-30T00:04:19.632Z**를 읽어 확인했다. 재검토를 근거로 성공 시각을 새로 쓰지 않았다.

model/publisher/새 input schema와 focused harness, verification·감시계약 전체, 최신 HANDOFF checkpoint를 읽었다. 원 UI 전체나 이전14/6/9 suite는 재검토·실행하지 않았다. 보존본과의 텍스트 비교에서 event/queue/validation prefix 및 기존 preparePublication 함수는 그대로이고, 이번 변경은 결합 검증·draft 분리·발행 제어와 delimiter escape다.

Reviewer 실제 작업은 named static reads, JSON 저장자료 읽기, bytes/hash/nonreparse/보존 대조, 연결11 원 도구 출력 대조 및 own NEW pair 작성이다. import/Node/모듈/inspect/publisher/시험/browser/preview/HTTP/DB/host 실행0. 제품·11·shared 파일 수정0. 설치/ACL/삭제/push/설정 변경0. 원 로그 차단 재시도나 다른 채팅 수집 없음.

## R001 closure 근거

1. **metadata와 content를 발행 artifact에 결합.** model49 publicationBinding은 유효한 양의 publication revision·nonnull 성공시각/hash/digest를 요구하고 actual HTML hash를 확인한다. 유일한 marker 안의 const TRACKER_STATE JSON만 데이터로 추출하며 eval하지 않는다. 외부 상태의 artifactSha256만 제외한 전체 상태와 내장 상태를 canonical 비교하므로 publication 시각/revision/sourceDigest도 포함된다. semanticDigest를 다시 대조한다. 정상 ISO 시각-only/revision-only 변조는 더 이상 NO_CHANGE의 신뢰 근거가 될 수 없다. 내장 self-hash 제외는 자기참조를 피하는 단 하나의 명시적 예외다.
2. **불명 baseline 거부.** publisher6–10은 readPublished/publicationBinding을 초안 읽기보다 먼저 수행한다. 손상·metadata/content/hash/marker 불일치면 throw하고 CLI는 UNKNOWN을 보고한다. 새 시각을 채우거나 repair 발행으로 baseline을 덮어쓰지 않는다. inspect도 같은 검증을 쓰며 쓰기·clock 경로가 없다. reviewer는 CLI를 호출하지 않았다.
3. **발행 기록과 초안을 분리.** tracker-input은 publication을 허용하지 않는 정확7개 필드이고 input schema도 additionalProperties=false다. tracker-template은 다음 UI 초안이다. 유효한 기존 publication은 검증된 baseline에서만 가져온다. 조율자의 merge/queue는 후보에 적용한 후 contentInput으로 publication을 빼고 초안에 저장한다. 감시자가 published marker를 queue처럼 편집하던 안내는 새 계약으로 대체됐다.
4. **NO_CHANGE는 새 성공을 만들지 않음.** 유효한 baseline, 유효한 input의 전체 내용과 marker 외 template body가 같을 때만 clock 호출 전 반환한다. 기록된 actual publisher 함수의 Map I/O 시험에서 write0/clock0/정확 기존 시각·revision 보존을 확인했다. template의 내장 slot은 최종 발행 시 input으로 다시 구성된다.
5. **변경 발행과 실패 경계.** 실제 draft 변경 때만 clock/prepare/compile로 진행하고 역행 시각을 거부한다. HTML write/readback → normalized input write/readback → state marker write/readback 및 전체 publicationBinding → 새 result CreateNew 기록 순서다. 각 주입 write/readback 실패는 SUCCESS를 반환하지 않았다. 일부 write가 된 대역 상태를 rollback으로 꾸미지 않았으며 불일치 baseline 재호출도 쓰기 없이 거부했다. result write 실패 시에도 함수의 SUCCESS 반환은 없다. 여러 파일의 crash-safe transaction을 보장하지 않는다는 계약과 정합하다.
6. **구분자와 설명 정합.** inlineJson은 slash도 escape해 데이터가 marker/script 종료 모양을 포함해도 단일 marker 구조를 유지한다. 새 계약은 전체 내용·metadata·digest 결합, 초안 경로, NO_CHANGE 의미, 부분 실패 UNKNOWN/자동수리 없음, 성공시각과 브라우저 수신의 차이를 설명한다. source와 기록된 focused 대역은 이 설명 범위에 맞는다.

이로써 원 지적의 정상 형식 시각/revision-only 정적 반례가 차단됐고, 그 반례를 피하려고 정상 상태를 자동 재발행하는 우회도 도입하지 않았다. 이전 UI/이력·scheduler 정책을 다시 수락하는 판정은 아니다.

## 원 시험 기록·수정 내용·소진 확인

연결 원본은 기존11 thread01a189f4-f527-7280-b1c6-ced6e8798be1, turn01a189f4-f64d-7761-92ff-7577cbddf722다. read_thread에서 두 command를 확인하고, 그 연결 rollout C:/Users/dldnj/.codex/sessions/2026/10/30/rollout-2026-10-30T08-18-14-01a189f4-f527-7280-b1c6-ced6e8798be1.jsonl의 해당 CommandExecution 완료/output만 결과와 대조했다.

|attempt|원 도구 항목|원 결과와 저장파일|
|---|---|---|
|1/2|exec-def24a79-0e45-4be5-8d2b-a330c7181a2c|00:25:48.433Z, exit1,2PASS5FAIL. verification-publication-binding-attempt-01.json 원 전체 출력과 문자열 정확 MATCH|
|2/2|exec-147f0944-6161-46a8-b744-104e758e4dae|00:26:45.729Z, exit0,7PASS0FAIL. verification-publication-binding-results.json 원 전체 출력과 문자열 정확 MATCH|

dispatch1은00:25:47.9051180Z, dispatch2는00:26:45.1790445Z로 각각 실행 앞에 있다. 두 dispatch8개 중 HTML/state/template/model/publisher/input-schema는 같은 pins다. draft는 c0f07357…→048d9f84…로 바뀌고 harness는5210d18b…→f2adb558…로 바뀌었다.

원 수정 call_95c5ba4acf2540c0bc51771a13144216은 첫 결과/초안을 별도 보존하고 unchanged published state를 Node JSON.parse/stringify로 읽어 publication을 뺀 초안을 다시 작성했다. 변경 전 projectSnapshotAt 2026-10-29T23:24:00Z / approvalEvidenceCutoffAt 2026-10-30T00:00:39Z가 변경 후 .000Z canonical string으로 보존됨을 저장자료에서 확인했다. model/publisher/실제 발행물은 이 교정에서 바뀌지 않았다.

최종 harness의 attempt:2를1로 되돌린 **메모리 텍스트 해시**가 정확히5210d18be57e18ba66a38387069841c33197f51e1d3a0f7b748813c61f9c1a0d다. 따라서 harness의 시험 의미를 바꾼 수정은 없고 attempt 기록만 바뀌었다. 이 대조는 제품 코드 실행이 아니다. 첫5FAIL은 canonical draft가 STATE_TIMES에서 차단돼 정상발행·후속 failure 기대 경로에 도달하지 못한 결과를 포함한다. 최종7PASS를 최초 시도에 소급하지 않는다.

**새 수정 cycle2/2 CONSUMED**, 추가 실행0. 이전 refresh2/2와 native start1CONSUMED를 재사용하지 않았다. 이7개는 실제 publisher 제어 흐름을 주입 Map I/O로 호출한 기록이며, 실제 OS 파일 실패·부분쓰기/전원차단 시험이 아니다. reviewer는 test/import/CLI를 추가 실행하지 않았다.

## 제안된 read-only layout 계획 판정

**PLAN_SUITABLE_FOR_SEPARATE_PM_EXACT_ACTIVATION_ON_CURRENT_PINNED_HTML**. 현재는 **NOT_ACTIVATED / NOT_RUN**이다. 현재 HTML1284adf3…와 preview736/266cc6db3e1dc7c2f6a6b832e881fb738865e17c07ea186d715947f64f02672e를 고정한 별도 새 화면 관측 범위로만 적합하다.

- 새 preview start1, 기존 소유 tab1을 식별하고 origin=http://127.0.0.1:8761 및 pathname=/를 확인한다. fragment는 별도로 관측 기록하며 전체 URL slash-only 비교로 오판하지 않는다. 식별/대상 mismatch면 중단한다.
- reload1 후 상단 사용자 승인/내부review/freshness를 읽고 capture한다. native 저장/메모 편집/save/download/newtab/file URL/동시 publish는 없다. 관측 중 source가 바뀌면 현재 검토 pin의 결과로 주장하지 않는다.
- UI 관측 최대30s, 정확히 소유한 preview의 stop1 및 종료 관측30s. 종료 불명 시 중첩 start/재시도 없이 UNKNOWN을 남긴다. 전역 process 탐색/임의 kill로 대체하지 않는다.
- old native start1은 계속 CONSUMED이며 이 계획은 그 save 시험의 재시도·reset이 아니다. 실행되더라도 보여지는 UI와 소유 preview 종료 증거까지만 결과로 쓴다.

현재 HTML의 내장 internal native-stop UNKNOWN은 역사 cutoff 자료이며 이전에 확인한 그 후 PM수락은 별도 maintenance다. 화면 확인을 위해 기준시각이나 기록을 임의 변경할 필요는 없다. 실제2h scheduler/app detector/global instant subscription/noCatchup 보장과 DB/native 저장 수락은 이 계획으로 성립하지 않는다.

## 완료·인계

변경은 own NEW report와 matching handoff뿐이다. 원 25개/이전24개/고정 정상발행/이전 실패결과/중단3파일을 보존한다. actual01 CONSUMED/readinessFAIL/closureUNKNOWN/check49, actual02 NOT_AUTHORIZED, Phase3 BLOCKED 유지. 요청 모델·실제 unverified 기록도 그대로다.

Next PM01a06f36-8c18-7e01-8783-34f726415b9b: 이 pair/hash를 접수해 R001 scoped closure를 채택하고 필요하면 위 고정 HTML의 별도 read-only layout 정확 실행을 기존11에 활성화한다. 전달/채택/실제 실행·완료는 구분한다. Backend03수정 검토나 새로운 chat/agent를 여기서 시작하지 않는다.

MD-first checkpoint: matching C:/Dev/qa-visual-automation/.orchestration/handoffs/REVIEW-PROGRESS-11-publication-binding-20261030-01.md와 최신 owner MD를 전체 읽는다. 현재 matching review 완료/화면실행미활성화/실제 scheduler 검증미완료, 진행 process나 approval wait 이전 없음. 필요할 때만 원본안전중지·PMregistry·singlewriter 정책으로 인계한다.
