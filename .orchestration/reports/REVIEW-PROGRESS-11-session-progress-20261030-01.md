# 역할11 session-progress source + recorded pure13 독립 묶음 리뷰

2026-10-30 / Reviewer08 / **CHANGES_REQUESTED — 필수 수정 1건, 현 입력 발행 보류**.
Requested gpt-6.1-sol/medium, actual unverified. 중: 명시된 로컬 기능의 source·저장 pure 결과·발행 입력 계약 검토. Branch/commit null/null.
Root C:/Dev/qa-visual-automation; 원본08 01a06d9e-1f60-74e0-b8f2-c5af626c0f32 → PM 01a06f36-8c18-7e01-8783-34f726415b9b.
사용자 요구: 각 세션의 진행 정도/%와 어디서 막히는지 확인. DB 정책 검토는 종료 상태로 재개하지 않음.

## F1 [P2] JSON Schema 정규식의 이중 이스케이프

대상: docs/progress-tracker-11/tracker-input.schema.json:397,441 및 tracker-state.schema.json:448,492.
신규 sessions의 verifiedAt.pattern과 sources.items.properties.path.pattern에 JSON 직렬화 단계의 역슬래시가 한 번 더 들어갔다.

파일의 실제 JSON 텍스트에서 timestamp 시작은 `^\\\\d{4}-`이며 필요한 것은 `^\\d{4}-`이다. JSON 파싱 뒤 전자는 regex의 숫자 문자클래스 대신 literal 역슬래시와 d의 반복을 요구한다. 따라서 입력의 정상 ISO 값 2026-10-30T11:18:05.093Z를 schema pattern이 거부한다. path.pattern도 파일에서 `^(docs|\\\\.orchestration)/`이고 필요한 것은 `^(docs|\\.orchestration)/`이다. 현재 표현식은 정상 .orchestration/handoffs/...를 허용하지 않는다.

이것은 실제 schema validator를 새로 실행해 얻은 실패가 아니라 저장 JSON과 정규식 의미의 정적 반례다. JS model/session validator의 올바른 regex와 선언 schema가 서로 다르다. publish-tracker는 JSON Schema를 실행하지 않고 JS validator를 사용하므로, 이 지적을 publisher가 이미 실패했다는 뜻으로 해석하지 않는다. 그러나 이 입력/상태를 공식 schema로 검증하는 소비자는 유효 입력을 거부하며, 제출된 schema 호환성 주장은 성립하지 않는다.

최소 수정: 11이 두 schema의 해당 escape를 바로잡고 같은 파일의 기존 timestamp pattern도 같은 원인인지 함께 정정한다. 역사 백업/schema 및 기존 발행 HTML/state를 수정하지 않는다. 기존 timestamp 필드에도 같은 표기가 보이지만 이번 변경의 신규 sessions 필드에서 직접 재현 가능한 선언 결함이 있어 필수 수정으로 분류했다. 신규 timestamp만 고쳐 상위 projectSnapshotAt/approvalEvidenceCutoffAt가 계속 정상 입력을 거부하게 두지 않는다.

기존 schema 관련 pure check는 required/minItems/additionalProperties/필수 필드 포함 여부만 확인하며 정규식의 정상·비정상 값 매칭이나 전체 payload의 schema 적합성을 확인하지 않는다. 기존13 PASS를 취소하지 않되 보증 범위를 구조 검사로 한정한다. 최소 회귀는 두 선언 schema에서 실제 입력의 정상 ISO 시각과 docs/... 및 .orchestration/...를 허용하고 malformed 시각/잘못된 prefix를 거부하는 확인이다. 기존 도구 범위의 짧은 pure 검사를 보완할 수 있으며 설치/브라우저가 필요하다고 가정하지 않는다. 재실행은 수정·repin 후 PM의 별도 정확 활성화 범위에서만; reviewer 실행0.

## 정상 확인한 기능 경계

- session-progress.calculate는 done===true 항목 수를 분자로, 확정된 비어 있지 않은 item 목록만 분모로 사용한다. 분모 UNKNOWN/빈 목록은 null·미산정이며 0%나 NaN을 만들지 않는다. 서로 다른 역할 평균/프로젝트 전체%는 없다.
- 04는 최근 image/preview/child-page 회귀3묶음3/3 100%이고 제품 전체 완료가 아니다. 05는 준비4slice4/4 100%와 dependency_wait/실제 qualification 미확정·Phase3 BLOCKED를 동시에 표시한다. 개별 test case 수를 가중치로 합산하지 않는다.
- 코드/실행 검증/수락의 세 축, workflow와 delivered/active/completed 관측이 분리된다. 06은0/3과 전달 확인, 실제 착수 미확인·이전 approval UI의 대상/지속 UNKNOWN을 표시한다. 저장 제안 handoff와 PM 배정 근거 종류가 다르고, source 존재를 구현 승인/실제 착수로 바꾸지 않는다.
- user_action은 최신 id:revision의 검증된 user_approval awaiting 및 action/target/risk/responsePath를 요구한다. internal_review·환경차단·미확정대기·dependency는 별개다. 현재 입력의 user_approval는0개이며 DB read-only 기각을 새 사용자 승인 대기로 만들지 않는다.
- 역할01/08/11은 페이지 개선 scope이며 전체 업무 진행률을 발명하지 않는다. 11의2/5 40%·시험 미실행 문구는 cutoff11:18:05.093Z의 초안이다. 실제13PASS는11:23 이후이므로 원 snapshot에 소급 가산하지 않는 것이 타당하다. 이 리뷰 시점의 후속 진행을 단순 시간 경과 때문에 새 source 결함으로 만들지 않는다.
- 각 카드의 scope·완료목록·blocker·다음 단계/담당·근거종류·확인시각과 마지막 확인 이후 비실시간 문구를 제공한다. 전체 snapshot은 순차 읽기/비원자적 자료이며 publication 성공 시각과 구별한다. appRunning UNKNOWN/3 UNVERIFIED/scheduled hold는 유지한다.

## 링크·XSS·공유 코드·binding

safeEvidenceHref는 docs/ 또는 .orchestration/만 허용하고 절대URL/protocol/역슬래시/콜론/질의/fragment/control/빈 segment/dot traversal를 거부한다. segment별 encodeURIComponent로 encoded pseudo-protocol/traversal을 다시 인코딩한다. href는 안전한 상대경로로만 설정하고 텍스트는 textContent/createTextNode로 생성한다. inlineJson은 HTML script 종료·특수문자를 escape한다. 신규 카드에 innerHTML 사용은 없다. 링크의 경로 안전성은 파일 존재·미래 내용 무결성 보증이 아니며 자동 네트워크 조회도 하지 않는다.

template SESSION_PROGRESS_SHARED 구간은 pure 파일과 TrimEnd 후 정확히 같았다. 구간 말미의 delimiter 앞 추가 개행 때문에 원문 문자열 전체 비교는 false이며, 엄격한 동일 bytes 주장에는 이 경계 개행을 제외한다. 실행 소스 내용 차이는 없고 수정 요구로 올리지 않는다.

sessions는 input/state에서 optional이라 기존 발행 v1 state에 없어도 JS model이 허용한다. 있을 경우 full input/state 검증에 포함하고 semanticDigest·전체 inline binding에 들어간다. test의 old baseline binding, prepared 새11sessions, state 변조시 inline mismatch 확인은 의미 있다. publisher는 변경되지 않았고 현재sha71aa013e6b5f526bfdd3fc086f89740afc58e831f6caf6b51f1054e708a322d4이며 history와 일치한다.
기존 노트저장/import/export/기록filter 코드의 동작을 바꾸는 새 수정은 확인하지 않았다. native Web Locks/다중탭/실브라우저·반응형 레이아웃의 새 검증으로 승격하지 않는다.

## 실제 pure13 결과 대조

원본11 thread01a189f4-f527-7280-b1c6-ced6e8798be1, turn01a18c83-9f72-7462-a647-26f41df7c69f, 원 command item exec-ef73e11a-c6c2-4304-af4c-2f047680d0de를 직접 읽었다. command node docs/progress-tracker-11/verify-session-progress.cjs, cwd project root, completed exit0, output truncated=false. 원 output은 저장 execution.result.output과 정확히 일치했다.
기록 chunk a370e7, UTC2026-10-30T11:23:16.991Z→11:23:17.458Z, tool wall0.2872672s. UTC 구간과 tool wall을 같은 시간으로 취급하지 않는다. ongoing session 없음, 첫 실행13PASS0FAIL/1ofmax2/첫PASS stop. reviewer 재실행 없음.

13개 검사는 실제 assertion을 포함한다: 반올림/UNKNOWN분모/blocked100scope/분류/최신승인/중복·미래시각·완료근거/enum coercion/link/old-newbinding/schema구조/전체VM DOM double/text XSS/failclosed UNKNOWN. 전체UI boot가 저장 없음·예상치 못한 timer/URL/note mutation을 trap하며 카드 표시도 확인한다. DOM double은 브라우저 parser/layout/상호작용·실file origin이 아니며 schema 검사는 F1을 덮지 않는다. r0는 실행 전 정정 자료이며 실패 실행/grant reset으로 기록하지 않는다.

## 핀과 발행 제한

submission manifest의 현재12행과 history9행, recorded postInputs9행 총30 pin records가 bytes/SHA256 모두 MATCH했다(중복 행 포함). 현 index/state도 테스트 고정 baseline d528d047.../663f22b4...와 일치한다. 기존 발행 publication3/content4·index71583/state11377 보존, 이번 content5 입력은 미발행이다.
핵심 입력:
- session-progress.cjs4714/b6002516d18a92a6e57ed4e769b8637b296d0b036fc577610b5a6435b8ba0268
- tracker-model.cjs11610/b482cafcebd40333ba3e88362e6f0babad1062928b608b532a3a17bbd1b8f5ea
- input schema12444/d22fc186b94d39ca1b9cf482788391b3119fecf57aa163827a53b6212c1a3b9d
- state schema13588/6acfd9ab3b8e6caff9c43b46993532b849b6bda5ae684c647573114daaa9c6eb
- tracker-input.json26771/a9cfbc3dc0a0acbac88a3b56380f7f3eeff0b5fed1edd87e9f14d1b4441ed1a4
- template74128/1cacc79017fa23a656ce738bbdd664f1e2eedac38d2a6b42e7908b25aa6fa03d
- verify script9786/46b3261ca0e05696f12908051a53e3e7f75d3acf0b351020de110cb9ddd6feb2
- r1 dispatch3001/d4726a0ef593380a037ac6799e27e0d18b557d20dc3cf26df8dea93e725f60ad
- result6939/1cc36595f291b36a703370d441745529d09503917f885bb1514804f6c3b64677
- evidence16696/1ffee20aa29485336b4fa6e0488fae3d4a1beb9efb87e7f3342119c303a27996

현재 세트는 F1 때문에 publish activation 추천 없음. 발행 가능한 corrected exact 입력은 아직 고정되지 않았다. F1 수정 후 변경 schema/test 및 제출 manifest/result를 새로 정확히 pin하고, model/pure/template/input/evidence와 기존 HTML/state baseline을 묶어 affected delta 독립 확인·PM 별도 local publish1회 활성화가 필요하다. 새 snapshot으로 바꾸지 않는 한 기존 cutoff와 04·05scope/06UNKNOWN/11draft40%를 보존한다. source 수락·발행 활성화·publisher 실행·실제 페이지 제공은 각각 구분한다. publisher가 HTML/input/state 및 새 publication receipt를 쓰는 범위를 PM이 명시해야 하며 reviewer가 실행하지 않았다.

## 수행과 보존

지정 handoff 전체, submission JSON, source/model/test/publisher, input, schema sessions 선언, template의 변경 UI/공유/렌더·안전처리 경계, evidence metadata/PM 배정·저장 사실과 계약 delta를 읽었다. 일부 묶음 출력은 잘려 필요한 source/test/schema/render 부분을 별도로 좁혀 읽었다. liveAGENTS의 최신 지속 재개 지침을 적용한다. saved evidence 원본 전체를 다시 검증한 새 전역 상태조사는 아니다.

변경은 own NEW report/handoff만. reviewer test/browser/publisher/native/DB/host/runtime 실행0, 소스/11writer/sharedmaster/02·06 변경0, ACL/설치/삭제/push0. 기존 publishedbinding/history/소진/actual01FAIL·DBclosureUNKNOWN/actual02미승인/Phase3BLOCKED 보존. 새 채팅/추가 개발 배정0. PM에 F1 최소 수정으로 제출하며 승인 대기를 새로 만들지 않는다.

