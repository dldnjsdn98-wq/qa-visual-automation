# String-edit pending-save recovery — 독립 소스·버전별 결과 검토

2026-10-30 Asia/Seoul. Root C:/Dev/qa-visual-automation.
Reviewer08 01a06d9e-1f60-74e0-b8f2-c5af626c0f32 → PM01a06f36-8c18-7e01-8783-34f726415b9b.
Requested gpt-6.1-sol/high / actual unverified / branch·commit null/null.

**ACCEPTED_CATALOG_PENDING_SAVE_FIX_AND_VERSIONED_RECORDED_RESULTS / 필수 수정 0.**
수락하는 것은 Catalog 내부 New/Edit 전환에 의한 pending editor 교체 방지 제품 변경, 보존된 실행 테스트 버전의 기록된 동작 결과, 최종 selector delta의 정적 검토 및 별도 타입 결과다. 최종 테스트 파일을 runtime PASS로 표시하지 않는다. 전체 문자열 편집·전역 navigation·concurrency·unknown mutation을 해결했다는 판정이 아니다.

## 제출 입력과 정확 버전

04 report/handoff를 whole-read하고 PM pin과 일치함을 확인했다. 최종 catalog/test 전체, before/final delta, preserved runtime test, raw4, source-before/green/final pin 및 protected 비교 자료를 검토했다. AGENTS/08prompt는 직전 읽기와 같은 pin으로 확인했으며 기존 tracker/D1/codec/image 검토는 재개하지 않았다.

| 입력/버전 | bytes | SHA256 |
| --- | ---: | --- |
| .orchestration/reports/FRONTEND-OCR-001-04-string-edit-recovery-20261030-01.md | 7224 | 8cb7efe7023ab582f87d71865f8c395b8811575c64c16f18f5dae7e5234a1ccb |
| .orchestration/handoffs/FRONTEND-OCR-001-04-string-edit-recovery-20261030-01.md | 3019 | ccd3b1e0fddb2d5a1dc86ff2eb829aadc997d90e0030b96554db847dbe1c2da1 |
| catalog original / preserved before-catalog.tsx.txt | 9304 | 4244738643e78aa74a119770c8eeffcd31edf661d8cb2b2c929cddf8c14020bc |
| frontend/components/catalog.tsx — 최종 제품 | 9531 | 68171ba591441c47503026429f7ea1f22afef21642b0345af589460aa5f22eb5 |
| 실행한 test / preserved test-before-type-correction.tsx.txt | 5775 | b5b2eaabd06bf2f7f14256312a515acd4119efb8f0c27f7f4a69b77cdf97ca63 |
| frontend/tests/string-edit-recovery.test.tsx — 최종 selector 수정본 | 5753 | 6a30fb94dfc6174c066d5ed789ee5d468796e6985fa04a0414eb42bd15c82c4f |
| strings.tsx / preserved before-strings.tsx.txt — 불변 | 8578 | 7eb5e71719d4ed101f85c4ae47f458e5b73538e3d8feeb7cc18addccbebad12a |

사본/raw/pins의 공통 evidence directory는 .orchestration/reports/FRONTEND-OCR-001-04-string-edit-recovery-20261030-01/이다. 해당13파일과 제품/보호 파일의 조상 non-reparse를 확인했다. 원본 catalog 및 strings 사본의 bytes/hash는 source 기록과 같다. 제품 catalog는 GREEN 전에 찍힌 pin, 최종 타입 수정 후 pin 및 현재 pin이 일치한다.

## 제품 변경 판정

기존 요구의 Unicode 입력 보존·확정 실패 이후 명시 재저장·현재 값 확인에 해당하는 실제 작은 변경이다. source-first 운영과 PM의 좁은 활성화 범위에 맞으며 새 API 계약을 만들지 않았다.

변경 전 Editor의 fieldset은 busy 동안 비활성화되지만 부모 Catalog의 새 항목 및 row 수정 버튼은 열려 있었다. 이 버튼들이 editing/key를 바꾸면 다른 Editor가 생기고, 먼저 시작한 요청의 무조건 onSaved가 부모의 현재 editing을 null로 만드는 수명 경로가 존재했다. 원 RED는 그중 **pending write 동안 새 항목 버튼이 enabled인 첫 guard assertion 실패만 직접 관측**했다. 뒤의 late-close 전체를 runtime에서 재현한 결과로 승격하지 않는다. 후속 영향은 기존 key/setEditing/onSaved source 경로에 따른 분석이다.

수정은 optional onBusyChange callback을 Editor에 추가하고 요청 시작 전에 true, finally에서 false를 보고하여 Catalog의 editorBusy로 New 및 row Edit를 비활성화하는 것이다. fieldset의 기존 save/cancel 잠금과 함께 이 Catalog 내부 전환 경로에서 같은 editor/draft를 유지한다. 기존 Editor 소비자는 callback 생략이 가능하고 문자열/매핑 component에는 변경이 없다.

실패 시 기존 catch가 같은 인스턴스의 error만 설정하고 values를 초기화하지 않는다. finally의 잠금 해제 후 사용자가 다시 저장할 수 있다. 성공 시 기존 onSaved→onChanged→revision 변경→useRequest key 갱신→api.list 경로를 사용한다. request 자동 재전송, 취소된 mutation rollback 또는 서버 결과 추측을 추가하지 않았다. 삭제·선택·상위 filter/navigation 경로 전체를 잠그는 변경은 아니다.

현 변경 범위에서 필수 소스 결함은 찾지 못했다. optional callback의 실제 Catalog 연결은 안정된 setEditorBusy이며 저장 직전과 finally의 상태 전파가 맞물린다. 다른 인스턴스/전역 navigation의 수명 보장으로 일반화하지 않는다.

## 테스트가 실제로 통과한 경로와 한계

Catalog와 Editor를 mock하지 않고 Harness가 실제 Catalog(kind=strings)를 렌더링한다. useRequest/Field/ErrorBox/TextValue도 실제 구현이다. api.list/patch/create/remove만 double로 대체하고 global fetch tripwire를 둔다. 컴포넌트의 PATCH 본문 생성과 error 표시/입력 state, revision 기반 조회가 실제 경로를 통과한다. 실제 HTTP error parsing이나 DB 저장을 실행한 것은 아니다.

보존된 테스트에 다음 assertions가 있다.

- 첫 수정의 PATCH를 deferred promise로 보류한다. 실제 first_key를 열고 draft 변경 후 저장하여 strings/project/entry-a 및 정확한 text 본문을 확인한다. Text fieldset/New/Edit B가 disabled이고 user.click 시도 후에도 first_key와 같은 draft가 유지된다.
- typed ApiError422/VALIDATION_ERROR/body.text/request-a로 확정 거부한다. 오류와 request ID, aria-invalid, 정확 draft, 재활성화된 New/Edit를 확인한다. onChanged0/list1/원 persisted 값/추가 PATCH 없음으로 실패 직후의 무조건 성공·자동 retry를 배제한다. source에도 자동 retry 경로가 없다.
- 사용자가 두 번째 save를 명시적으로 누른다. 동일 PATCH 두 번의 정확 본문, onChanged1 및 list2, 닫힌 editor, 첫 행의 갱신 text, 다른 행 불변과 저장 status를 확인한다. 이는 mock persistence를 기존 revision-triggered read 경로로 다시 읽는 동작이다.
- create/remove/fetch는 호출되지 않는다. finally에서 최초 mock promise를 정리하고 unmount/cleanup/global·spy restore를 수행한다. RED에서 중간 실패해도 pending double을 남긴 채 다음 실행에 넘기지 않는 구조다.

draft literal에는 실제 combining U+0301, 한글, emoji, Hebrew RTL, 줄바꿈·tab과 앞뒤 두 공백이 들어 있다. textarea 값/PATCH body/row textContent의 정확 비교를 사용한다. fireEvent.change와 jsdom 기반 검증이며 native IME·실브라우저 렌더·실서버 Unicode roundtrip을 수락하는 것은 아니다. 테스트 한 건 안의 bounded 시나리오이며 모든 조합·concurrency를 검증하지 않는다.

## 원 호출과 저장 raw의 직접 대조

04 원 turn **01a18d3d-3cad-7901-bf60-2b17660f6f14**의 아래 네 command output text/exit와 sibling raw JSON이 각각 EXACT로 일치한다. 모두 cwd C:/Dev/qa-visual-automation/frontend, truncated:false, terminal exit 및 raw session_id 없음이다. 명령의 finally에서 사전에 보존한 NODE_OPTIONS/QA_API_BASE_URL 복구도 확인했다. 상속 값의 실제 비밀 값은 출력하지 않았다.

| 실행/raw | UTC 시작→종료 | 원 item / 결과 |
| --- | --- | --- |
| npm.cmd test -- tests/string-edit-recovery.test.tsx /239728 | 14:42:16.7213653Z→14:42:21.6803750Z | exec-db55bc77-8666-4a7d-850e-c59a4eadc295 / exit1,1FAIL, 원 catalog42447386 + testb5b2ea. New disabled assertion까지만 관측. |
| 같은 behavior 명령 /6d227c | 14:43:12.1721039Z→14:43:15.5060598Z | exec-2ba5ec06-c617-49cf-aefe-8c09d7ce6a95 / exit0,1PASS, catalog68171ba + testb5b2ea. Vitest5.0.1/2.46s. |
| npm.cmd run typecheck -- --incremental false /d5b1ce | 14:43:25.8473583Z→14:43:29.4579542Z | exec-cb5eefcb-86f7-48be-b3fc-8b1a400a57f6 / exit2, TS2769 두곳. |
| 같은 type 명령 /33cc95 | 14:45:30.7930982Z→14:45:33.9866746Z | exec-4390d3cd-c2fd-47e8-a57d-f784abbd2c1c / exit0, 최종 test6a30fb + 동일 catalog68171ba. |

원 turn에 보존된 PM의 추가 typecheck 정확 활성화도 확인했다. 행동 cycle2/2 CLOSED를 유지하고 selector 수정본 runtime NOT_RUN 및 마지막 typecheck만 허용한 내용과 실제 네 실행이 정합하다. 시간상 겹침·ongoing session은 이 네 실행 기록에서 없다. 세 번째 행동/타입 실행을 새로 허용하지 않는다.

baseline-before/source-original-test/source-green-runtime/input-after-type-correction/final-pins의 다섯 메타데이터 반환도 각각 원 item과 text/exit EXACT, truncated:false로 대조했다. 따라서 GREEN 전에 기록한 product/test 조합과 타입 수정 이후 조합을 구분할 수 있다. broad history나 다른 완료 source 시험의 재감사는 하지 않았다.

raw artifact 자체의 pins:

| evidence 파일 | bytes | SHA256 |
| --- | ---: | --- |
| test-attempt-1.json | 1938 | 8a42d11ecf0d3ead58551b7f5d9a2979228f0e711d9dc4466efbffbccf160b98 |
| test-attempt-2.json | 900 | 65691be1da7ffffbf347101f95ab98ec9bf69ced23c0e2d64afe56471dade2b1 |
| typecheck-attempt-1.json | 1553 | 4e1ad76496de5fdbbb1846c403dd8862c5fa77c9aba2ea0ea8cc4cae14293c67 |
| typecheck-attempt-2.json | 493 | 2f7db193f566fb858571da493f896e0dfe6bb3705f23c77a38e9a5790613b10b |

## 최종 selector delta의 판정

5753-byte 최종 테스트는5775-byte 보존본에서 두 곳의 `{ name: "저장", exact: true }`를 `{ name: /^저장$/ }`로 바꾼 결과와 파일 전체가 정확히 같다. 다른 assertion/fixture/timeout/cleanup 수정은 없다. TS2769의 원인은 ByRoleOptions에 없는 exact 옵션 두 곳이었고 원 실패는 보존된다.

설치된 @testing-library/dom의 role.js/matches.js를 읽어 accessible-name의 문자열 strict matching 및 regex matching 경로를 대조했다. 이 고정 컴포넌트에서 두 쿼리는 저장 전/실패 후 버튼 이름 “저장”을 선택하고 “저장 중…”은 선택하지 않는 같은 목적의 조건이다. 테스트 조건을 부분 문자열 매칭으로 완화한 변경이 아니다. 임의의 모든 accessible-name 문자열에 대한 수학적 동치나 dependency/runtime 재적격성을 주장하지 않는다.

**버전별 결론을 합성하지 않는다.**

- 제품 catalog68171ba + 실행 testb5b2ea: 기록된 jsdom 시나리오1 PASS 수락.
- 제품 catalog68171ba + 최종 test6a30fb: 두 selector delta 정적 수락 및 기록된 별도 typecheck PASS. 최종 test의 동작 runtime은 **NOT_RUN**.
- 초기 behavior FAIL과 타입 FAIL을 보존하고 각2/2 CLOSED 유지. 최종 runtime을 채우기 위한 재실행은 이번 리뷰 범위에 없다.

## 보호 입력과 남은 범위

baseline18개 중 변경 제품 catalog를 제외한17개는 before/post/current bytes/hash가 모두 같다. 대상은 AGENTS,04prompt, first-cut plan, 과거 frontend handoff2, strings/common/workspace, API/types, package/lock/tsconfig/vitest config, 기존 components/prototype tests, approved trace script다. final-pins의 제품·최종 test·strings 및 원 사본3개도 현재 모두 일치한다. callback 밖 validation/changedPatch/error/read request의 기존 의미를 재사용하며 새 API/schema/config 변경은 없다.

수락 범위는 이 Catalog의 New/Edit switching 동안 pending save를 유지하고 확정422 이후 같은 draft로 수동 retry하는 소스와 해당 기록뿐이다. global navigation/filter/project 변경, 동시 삭제·다중 저장, unknown mutation/reconciliation, MappingEditor/SituationTranslations 전체, creation 및 mapping 순서, 실브라우저/실DB/HTTP/OCR/native/Desktop 수락은 새로 검증하지 않았다. 부족한 범위를 이번 제품 변경의 필수 수정으로 임의 확장하지 않는다.

실제 reviewer 변경은 이 own NEW report/handoff 두 파일만이다. 제품·테스트·11tracker·shared4·다른 역할·API/config·ACL·삭제·설치·Git/push 변경0. reviewer behavior/typecheck 재실행0, 기존 suite/codec/sender/image/build 재실행0. reviewer 실행 시험은 전부 **NOT_RUN**이며 위 PASS/FAIL은 버전별 저장 결과의 독립 검토다.

다음 owner는 PM의 정확 한정 채택이다. 최종 own pair strict UTF-8 whole-read/조상 non-reparse/bytes/SHA256 확인 후 제출한다. PM 채택은 작성 시 미확인이다. E7 UNKNOWN/actual02 NOT_AUTHORIZED/Phase3 BLOCKED와 과거 실패·소진 권한을 보존한다.
