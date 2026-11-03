# 11 interval60/120 — 변경분 독립 검토

2026-10-31 Asia/Seoul. Root C:/Dev/qa-visual-automation.
Owner08 → PM 01a06f36-8c18-7e01-8783-34f726415b9b.
중/requested gpt-6.1-sol/medium; actual unverified. Branch/commit null/null.

**ACCEPTED_INTERVAL60_LEGACY120_SOURCE_AND_RECORDED_6PASS_ONLY / 필수 finding0.**
현재 draft60·legacy120 호환 소스와 기록6PASS를 한정 수락한다. 별도 node docs/progress-tracker-11/publish-tracker.cjs 로컬 발행에 연결할 수 있으며 이번 발행은 NOT_RUN이다.

## 입력과 소스 판단

Submission C:/Dev/qa-visual-automation/docs/progress-tracker-11/interval-policy-submission-20261031-01.json:
3326 bytes / eab381878cf07793b70db495eb76602cf2ca77476279582addbc7340ca21a161.
Source7/artifact2 및 dispatch source7의 현재 bytes/SHA가 모두 일치했다. 고정 before와 source7 diff를 읽었으며 기존 완료 hourly/pub7·기능 검토는 반복하지 않았다. Live AGENTS hash a628402e…는 앞선 확인값과 동일하다.

- tracker-model.cjs:29는 숫자60/120만 허용하고 heartbeat5·기존 mechanism/owner 및 detector/subscription/noCatchup UNVERIFIED 조건을 유지한다. 두 schema의 dueAfterMinutes도 정확 enum[60,120]으로 일치하며 임의 interval·문자열60·null 등의 허용 확대는 없다.
- enqueueRefresh:38은 검증된 state.policy.dueAfterMinutes×60000보다 경과시간이 작을 때만 NOT_DUE다. 따라서 60정책의59/정확60, legacy120의119/정확120 경계가 소스와 기록 시험에서 일치한다. App 관측이 null/false면 APP_RUNNING_NOT_VERIFIED, 마지막 성공시각 null이면 LAST_SUCCESS_UNKNOWN으로 차단한다.
- 승인 사건은 interval 경과 전에도 기존 verified event 조건으로 연결되고, 기존 request id dedup/completed 차단·한 pending 요청의 coalescing은 바뀌지 않았다. 즉시 구독·실제 앱 실행 탐지를 새로 구현하거나 권한을 발급한 것은 아니다.
- Contract에는 현재60/legacy120 호환 delta를 추가하고 template은 현재60·앱 UNKNOWN·정시/즉시 보장 없음으로 설명한다. Current draft contentRevision9/policy60이며 이벤트·refresh·세션 전체 객체는 before와 같다. 06/10의 역사 범위와 시각도 보존됐다.

## Pure harness·기록 결과

정확 명령은 node docs/progress-tracker-11/verify-refresh.cjs --interval-policy-only, cwd=root다. 새 분기는 legacy HTML/DOM suite 앞에서 순수 fixture와 기존 publication binding 읽기만 수행하고, 전용 interval-policy-test-result-20261031-01.json을 flag wx로 기록한 뒤 process.exit로 종료한다. 성공/실패 모두 아래 legacy 본문과 과거 결과 쓰기에 도달하지 않는다. No-flag legacy 본문은 before와 동일하며 이번 승인 명령이 아니다.

기록은 attempt1/max2·exit0·raw tool chunk055cf2·completed/no session, 결과시각2026-10-31T10:01:26.146Z(KST19:01:26.146)다. Result1023/321b31ca881bcafc2367d8472a2bcef92a6b0016d928ae336e40a1365319dc71와 dispatch1737/ee619879bb2882a5f9289cbc0a58495afb1ab19e09c807e8c132a2aeadcf4a65를 읽고 pin·정확 명령·source7 일치를 확인했다. Raw/exit 귀속은 PM 직접 확인과 submission의 실행 기록에 근거하며 reviewer가 명령을 재실행하지 않았다.

6개 PASS 그룹은 60 경계, legacy120 경계, UNKNOWN/false·baseline gate, 승인/coalescing/dedup, schema/model/invalid policy·기존 publication binding, 이력/발행본 불변성이다. **기록6PASS/0FAIL**을 수락하며 browser·scheduler·app detector·subscription·native PASS로 확대하지 않는다. 첫 충분 PASS로 사이클은 종료됐고 재시험0이다.

## 불변성·발행·후속

Hourly publication7의 index106497/ddb7a35b4f66628c324f82eee230a209a6ffe470c7629497da8335d65000d3b3,
state36056/486ec39ee8737aee365f1ffa5b10a3768a2716a9f498372a7cd9a7571028a28b와 receipt pin이 그대로다. Published 파일은 고정 before와 byte-identical하고 published policy는120, 현재 draft는60으로 구분된다. 기존 pub7/마지막 성공09:59:58.453Z를 새 발행으로 바꾸지 않았다.

다음 정확 발행 대상으로 검토한 draft input35983/a7f551b4ca7a58f9a26e546b1a1855d83ef198b0359e4dedfd58aff2fc9353a0,
template78018/b4ed530377e22c9425665c5a238dd5f58ae9f6bac9b12057e8fe5ba2317b7cbb다. 새 model이 기존120 publication과 새60 input을 모두 허용하므로 기존 publisher의 별도 로컬 발행에 연결 가능하다. 실제 발행 성공·새 marker는 향후 정확 명령의 종료/readback으로 확인해야 하며 이번에 완료됐다고 표시하지 않는다.

Own NEW C:/Dev/qa-visual-automation/.orchestration/handoffs/REVIEW-11-interval-policy-20261031-01.md 하나만 작성했다. 11 owned/shared/제품 수정·실행·시험·발행·브라우저·설치·권한 우회0/NOT_RUN, subagent0이다. Source7와 기록6PASS 외 완료 범위를 재검토하지 않았다.

다음 owner는 PM/11: 이 한정 수락을 채택하고 별도 정확 발행을 판단한다. 실scheduler/app detector/subscription은 여전히 미검증이다. Operational HOLD/Phase3 BLOCKED/E7 UNKNOWN·역사 소진 권한을 유지하며 예고된03 공급/startup 수정 검토에는 착수하지 않았다.

