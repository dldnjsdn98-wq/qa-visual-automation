# FRONTEND-OCR-001 / source-only coverage correction / PM01

2026-10-05 KST. Current root C:/Dev/qa-visual-automation. 기존04만 사용. Branch/commit null/null.

직접 인간 재개 요청 01a10bea-a2e6-7251-be10-07c22fd1f7bd를 PM이 읽고 승인된 실제 수정 범위를 확인했다. Socrates saved-source 지원에서 기존 계약의 coverage 안내 누락을 발견했고 PM이 named source/계약을 직접 확인했다. 이는 승인된 요구의 작은 보완이며 새로운 제품 기능이나 플랫폼 변경이 아니다.

Task FRONTEND-OCR-001의 새 **coverage-correction-20261005-01** revision만 활성화한다. 기존 owner submission/RFR·37-test 등 과거 증빙은 보존한다. Phase1/2 작업, affected live verification, desktop proof 또는 새 단계는 열지 않는다. 다른 owner는 이 source를 수정하지 않는다.

## 착수 조건과 PM 범위 판단

- docs/architecture/phase-3-ocr-contract.md SHA256478fafdcf7d3876f9437137e382d41872f100dad40206a280da7551283e8dd44의 section10.3 및 docs/prompts/04_frontend.md에 이미 coverage disclosure가 요구돼 있다. 원문: `0/180 text must be qualified; 90/270/vertical Japanese are capability probes, not declared v1 accuracy support` / `Web prominently states this coverage`.
- 현재 frontend/components/screenshots.tsx SHA2562f0dcddbf0be66eb8394219bee0a666d7727dacbf0b388f54f413dea41f203d4의 SuccessfulRunResults에 summary/EXIF notice가 있고 accuracy coverage 안내는 없다. 표시할 static 문구가 source scope이므로 AVAILABLE runtime, DB, Q0나 image가 착수 조건이 아니다.
- CR-DESKTOP-001-01의 impact-only/no-new-web-feature 규칙은 새 기능 확장을 막는다. CR-DESKTOP-001-contract-disposition-09의 `No renderer/API adapter/product source fixes in this task`는 PROOF-DESKTOP-EXPORT-001의 config-only copy/build 범위다. 이 handoff는 그 proof의 수정/빌드를 허용하지 않고, 기존 FRONTEND-OCR-001과04의 claimed source 안에서 기존 계약의 문구 누락만 처리하는 별도 PM disposition이다. 승인된 Electron/current React reuse 방향과 양립한다.
- 현재 root와 source pin을 확인하고 drift가 있으면 다른 변경을 되돌리지 말고 작은 delta와 현 상태를 PM에 보고한다. 실제 cwd가 다르면 현재 root에서 안전한 source 작업 가능 여부를 먼저 확인한다.

## 목표와 exclusive claims

목표: OCR 결과를 보는 사용자에게 검증 범위와 미지원 accuracy를 명확히 알린다. source 변경은 **frontend/components/screenshots.tsx 한 파일에서 눈에 잘 띄는 안내 문구 추가만** 허용한다. 기존 EXIF/overlay notice는 유지하고, API/IPC/schema/프로필/상태/polling/좌표/결과 행동은 변경하지 않는다.

문구는 0°/180°는 해당 profile의 실제 qualification이 전제인 범위이고, 90°/270° 회전 텍스트와 일본어 세로쓰기는 v1 정확도 지원을 선언한 범위가 아닌 capability probe임을 설명한다. 현재 engine/profile이 검증 완료됐다고 표현하지 않는다. 이미지 방향을 자동 검출하거나 경고를 조건부로 숨기는 기능은 만들지 않는다. 원문에 없는 전반적 OCR 정확도 보증이나 결과 오류 판정도 추가하지 않는다.

NEW owner report `.orchestration/reports/FRONTEND-OCR-001-04-coverage-20261005-01.md`와 NEW handoff `.orchestration/handoffs/FRONTEND-OCR-001-04-coverage-20261005-01.md`만 작성한다. 필요 시 NEW before-source snapshot은 `.orchestration/reports/FRONTEND-OCR-001-04-coverage-20261005-01/` 내부의 named 파일 하나만. 기존 보고서/인계/PM3YAML/DECISIONS, tests/deps/config/lock/다른 source 수정 금지.

## 작업 분해·모델·검증

하/gpt-6.1-sol/low requested, actual 확인 증거 없으면 unverified. 근거: 승인 문구와 위치가 정해진 작은 JSX notice 추가로 동작/데이터/API 변경이 없다. 예상 밖 구조/i18n/계약 변경이 필요하면 중으로 재평가하여 남은 범위를 PM과 조율하고 확대 구현하지 않는다. 환경/권한 오류를 모델 역량 문제로 분류하지 않는다.

적합한 기존 support가 없으면 source 편집만 하/sol-low 서브에이전트 한 명에게 맡기고,04 parent는 별도 report/handoff와 delta 검토를 병렬로 한다. 동일 한 파일을 parent/support가 동시에 수정하거나 같은 구현을 중복 위임하지 않는다. 작은 문구 변경을 여러 explorer로 나누지 않는다. support actual도 증거 없으면 unverified.

완료 조건: 위 세 coverage 의미가 결과 패널에 상시 보이고 기존 EXIF 안내와 행동은 보존된 최소 diff; before/after hashes와 changed paths; 전체 source context 검토; scope git diff --check; 새 owner pair 제출. 독립08 최종 승인이나 실제 렌더링 성공은 주장하지 않는다.

이번 의미 없는 구현복제 테스트는 추가하지 않는다. 실제 실행은 named saved-source read/hash와 scoped git diff --check까지다. 일반04 prompt의 typecheck/build는 기존 isolated copy 실행 gate가 미충족이므로 이번 correction에서 NOT_RUN을 명시한다. npm/Node/TypeScript/build/runtime/pytest/browser/DB/OCR/native/fixturecopy/server/hostquery 및 과거37/492 재실행을 허용하지 않는다. source에서 보이는 위치는 UI 실제 관측과 구분한다. 새로운 실제 rendering 검증은 matching runtime과 별도 승인 때 한다.

다음 owner: PM exact source/pair intake -> FRONTEND-OCR-001 새 correction RFR 기록. 기존 REVIEW-OCR-001 최종 gate는 Backend/profile/affectedWeb에 막혀 있으므로 유지한다. source correctness 지원은 최종 독립 approval을 대신하지 않는다. 모든 AC-P3/desktop NOT_RUN, Phase3 IN_PROGRESS, Q0 NO_GO/PROOF BLOCKED 유지. Commit/Push/설치/권한변경/데이터삭제 없음.
