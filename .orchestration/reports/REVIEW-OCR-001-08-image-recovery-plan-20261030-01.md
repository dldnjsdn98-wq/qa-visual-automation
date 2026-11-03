# REVIEW-OCR-001 /08 — 이미지 decode 오류 후 재시도 계획

2026-10-30 Asia/Seoul. **ACCEPTED_SINGLE_SYNTHETIC_CASE_PLAN_WITH_CONDITIONS**. 아래 관측·격리 조건을 시험 소스에 반영하는 범위에서 계획을 수락한다. 실행·제품 결함·기능 PASS 판정은 아니다. 난이도 중/requested gpt-6.1-sol/medium/actual unverified. PM Astra/medium, branch/commit null/null.

읽은04 audit report9795/SHA256 eddcd0549342518ecc1c1349cae79edbee6e48688b3be9ab432f6d586a76d527, handoff2247/aade7ed43d43771b9fc2367852fd3b52ca5545b2db3f571555b132ddd1a3eed2는 MATCH다. named pins16개 전부 bytes/hash MATCH. 핵심 source screenshots30062/2e60f2acf3fec9278296435f606f1befcf0ab9113c818217f75f0126f9a7d079, common6098/c92d73a68150297da8e74b10358f6887eb00bc839a44178d911d3aa1c4de4d16. live AGENTS28005/eaf4e7dac8c8517a87c58433c9722176a6cde8081822d4794050599a92506f34의10/30 운영·MD-first 규칙을 읽었다.

04의 ‘충분히 입증된 NEW 결함 없음’은 한정된 audit 결론으로만 유지한다. 전체 source/기존 poll 수락을 다시 검토하거나 결함 없음으로 일반화하지 않았다. components.test.tsx104–106은 content retrieval 거부 후 expectations 표시이며, 이번 Blob 성공→수동 image error→단일 재시도 URL 교체·해제 순서를 대체하지 않는다. 기존 수락을 반복할 이유 없이 NEW frontend/tests/image-recovery.test.tsx 1case는 유효한 미검증 경계다. 현재 파일은 없다.

## 시험 소스에 반영할 최소 조건

1. **pending 시점**: common.useRequest6–22의 reload는 identity를 바꾸고 즉시 반환값에서 이전 data를 숨긴다. ScreenshotImage50–60의 data 의존 effect cleanup이 이전 object URL을 revoke하고, data가 없으면 url을 비운다. 따라서 BlobB를 pending으로 유지한 뒤 React effect를 act/waitFor로 관측하면 URL A revoke1/이미지 없음/이미지 영역 loading이 맞다. 클릭 동기 반환 순간에 이미 revoke돼야 한다고 기대하지 않는다. decodeError는 이 pending 경로에서 초기화되지 않아 이미지 오류 alert가 남는다. 오류 해소와 URL B 표시/reset은 BlobB resolve 후다. 이 순서는 제품 결함이 아니라 현재 source 계약이다.
2. **사용자 선택·횟수**: 정확 문구 ‘이미지를 표시할 수 없습니다.’가 속한 role=alert로 범위를 잡고 그 안의 정확 ‘다시 불러오기’ 버튼만 한 번 누른다. ErrorBox에는 accessible name을 주는 aria-label이 없으므로 global 버튼/alert 이름 가정으로 선택하지 않는다. no-run/empty history와 정상 profiles/expectations를 먼저 settle한다. verificationRuns는 초기 all/succeeded 두 query가 있으므로 baseline을 분리한다. content request는1→2, 자동/세 번째 요청0, 나머지 screenshot/expectations/profiles/history는 retry 전 baseline 대비 증가0이다. pending/새 URL 상태에서 current expectations가 계속 보이는지 검사한다.
3. **trap·해제**: content GET만 허용된 순서의 BlobA/deferred BlobB로 mock하고 URL/binary/signal을 확인한다. 예기치 않은 API/fetch/create/upload는 호출을 기록해 최종0을 검사한다. 거부 promise만 반환하면 UI가 catch해 시험이 통과할 수 있으므로 rejection trap만으로 충분하다고 보지 않는다. URL 함수와 synthetic storage를 격리하되 실제 저장소 clear는 하지 않는다. BlobB 전 create/revoke는 A 생성1/해제1·B0, B resolve 후 A1/B해제0, 명시 unmount 후 B해제1/전체2를 확인한다. 실패 경로도 React unmount/cleanup을 먼저 하고 그 뒤 URL/fetch/API/storage mocks·globals를 복원한다. pending deferred·effect의 후속 동작이 복원된 실제 함수에 닿지 않게 정리한다.
4. **실행 조건**: vitest.config.mts는 QA_API_BASE_URL이 truthy면 integration 파일만 선택한다. 후속 정확 시험 환경에서 이 변수가 absent/empty인 단위시험 분기임을 보장해야 한다. reviewer는 현재 값을 읽거나 변경하지 않았다. 영구 설정 변경/실제 API 연결로 해결하지 않는다. package.test=vitest run이므로 계획 명령 npm.cmd test -- tests/image-recovery.test.tsx, cwd C:/Dev/qa-visual-automation/frontend는 해당 분기에서 적합하다. 필요 typecheck는 npm.cmd run typecheck -- --incremental false다. 둘 다 NOT_RUN이다.

## 경계·인계

이 계획은 jsdom의 fireEvent.error와 mock Blob/URL 수명주기 하나다. 통과해도 실제 browser image decoder·실제 HTTP/API·스토리지/DB/제품 OCR qualification은 아니다. 시험 때문에 screenshots.tsx/common.tsx를 바꾸지 않는다. 실제 새 실패가 결함을 입증하면 그때 최소 source delta를 식별해 별도 검토한다.

PM의 후속 정확 활성화→04의 NEW test1case 작성/고정 소스→필요1/max2 관련 시험·종료/실패 보존→최소 결과 검토로 진행 가능하다. 충분한 첫 PASS에서 멈추고 기존 수락 suite/소진 EPERM 권한을 재사용하지 않는다. 실제 권한 거부는 반복·대체 runtime 없이 해당 동작을 중단한다. 일반 사용자 재승인 질문은 필요 없다.

실제 reviewer 작업은 지정 MD/pins와 ScreenshotImage/useRequest/ErrorBox/Detail 연결·관련 기존 시험/runner config/setup의 한정 정적 읽기·hash·파일부재 확인, own NEW pair 작성뿐이다. 실행/Vitest/typecheck/import/DBHTTP/host/browser/설치삭제ACLpush0,04·shared·11 변경0. 역사 denied tempdir는 검색·재접근하지 않았다. actual01 CONSUMED/closureUNKNOWN/check49/actual02 NOT_AUTHORIZED/Phase3 BLOCKED 유지.

Next PM01a06f36-8c18-7e01-8783-34f726415b9b가 조건을 기존04에 전달하고 필요시 후속 활성화한다. matching handoff C:/Dev/qa-visual-automation/.orchestration/handoffs/REVIEW-OCR-001-08-image-recovery-plan-20261030-01.md 전체읽기. 현재 계획검토 완료/test미작성·실행미활성화·NOT_RUN/process·approvalwait이전없음. 새 helper/chat 불필요, 필요시 MD-first/원본안전중지/PMregistry·singlewriter를 유지하고 전달·채택·실제 작성/실행·완료를 구분한다.
