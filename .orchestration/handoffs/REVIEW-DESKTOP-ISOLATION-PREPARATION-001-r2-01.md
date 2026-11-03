# 격리 준비 r2 독립 재검토 — PM 활성화

2026-10-02 KST. PM01, 현재 루트 C:/Dev/qa-visual-automation. 기존 Task REVIEW-DESKTOP-ISOLATION-PREPARATION-001, 담당08 「리뷰」. Branch/commit null/null.

**READY / PM ACTIVATED**. Backend03과 Frontend04의 최종 r2 제출을 접수하고 정확한 해시·입력 보존·준비 상태를 확인했다. 기존08은 정책 통지 턴을 마치고 idle이며 PM이 이 문서로 r2 정적 재검토를 활성화한다. 전달 성공·실제 착수는 도구 기록으로 별도 확인한다. 세 finding은 모두 OPEN이다. 이 문서는 native·fixture·빌드 실행 권한이 아니다.

난이도는 상이다. nested cleanup 정책과 candidate 연결, schema/path 검증의 변경 영향과 증거 귀속을 독립 판단해야 한다. 요청 모델은 배정 도구 호출 시각으로 정한다. 2026-10-03 01:50:00 KST(2026-10-02T16:50:00Z) 미만이면 gpt-6-astra/high, 그 시각부터는 기존 상 규칙 gpt-6.1-sol/high를 요청한다. actual은 적용 증거가 없으면 unverified다. 이전 요청 모델과 실행 결과는 보존한다.

## 고정03 r2 입력

| 현재 루트 기준 경로 | SHA256 |
| --- | --- |
| .orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-r2.md | 48448eb750004aa58f964db891e4d4510fcd9097f478d563f36c52a6f5086f11 |
| .orchestration/handoffs/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-r2.md | 7773f33daf36bf6e91f51e558b310874465768ac03dbfc5d8519df1965594a45 |
| own03-r2/output-manifest.json | c2e7b0a95b27949276f1c9a1e1678a35209f12e3a29e1bedd07b4eb70e40d416 |
| own03-r2/readonly_handle_probe.py | d3764daf6f70e850ec2633dbf896a189b7326861e05f4d1e45b008ef3c9d8006 |
| own03-r2/cleanup_policy.py | f3ea71cd812a0e342ec807f8f84936891c477e30ac3d0d6114b45ec914bfffe7 |
| own03-r2/test_cleanup_policy.py | 1c366c6bd9faf7f0c54a1b64f5ec104c5fd9e99c16c402275caec85245063977 |

own03-r2는 .orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-r2/다. PM은 primary6개, 명시된 새 산출물15개, 입력16개(기존 파일9개 포함)의 크기·해시·경로와 저장된 raw summary의 일치를 확인했다. 후보나 owner 검증 코드는 실행하지 않았다. Owner의 AST/JSON 검사와 fake policy21개 PASS/0FAIL, publication PASS는 저장된 owner 실행 증거다. Native14개 사례는 NOT_RUN이다. Raw log의 줄바꿈 정규화 설명을 보존하고 독립 재실행·native PASS로 바꾸지 않는다. PM 접수는10월2일이며 owner 문서의10월1일 귀속은 수정하지 않는다.

## 운영 지침 변경과 역사적 입력

현재 AGENTS.md의 임시 모델 정책과 .orchestration/handoffs/PM-temporary-model-policy-20261002-01.md를 적용한다. 기존03 r2 input-pins가 기록한 AGENTS.md 원문4986bytes는 .orchestration/reports/PM-temporary-model-policy-20261002-01/AGENTS-before.md에 보존했다. SHA2568bfd85f93dccae1efb8a8aac5ff4ef810ab1045df179d5426133057be6ce761e가 기존 pin과 일치한다.

이 한 입력만 명시적 역사적 스냅샷으로 검증하고 현재 지침은 live AGENTS에서 읽는다. 현재 파일이 예전 hash와 같다고 주장하지 않으며 다른 입력 차이는 허용하지 않는다. Owner의 published manifest, 보고서, 과거 모델·테스트 결과를 덮어쓰지 않는다. 새 정책은 준비물의 내용 변경이나 테스트 재실행 사유가 아니다.

## 고정04 r2 입력

| 현재 루트 기준 경로 | SHA256 |
| --- | --- |
| .orchestration/reports/PREP-DESKTOP-ISOLATION-MANIFEST-001-04-r2.md | 9518ec0e526da3ce05ab53f0e7151c586a5b70d70b601b46d20e02cb90e3194c |
| .orchestration/handoffs/PREP-DESKTOP-ISOLATION-MANIFEST-001-04-r2.md | a7b676bc99eeacea5044fac812e55eadfa10183a8b102d0003915bcaf47e4926 |
| own04-r2/package-index.json | 09ffa65c2e4da9c0190a2ee8462b68271df208b644685f070334d9efa15c0e44 |
| own04-r2/manifest.json | 61b811f293973c3d52de6c1960fa6a7011b93e41c2af1530d60a7acc21c3b9ad |
| own04-r2/schema.json | c0c941c0b10f8f90458686f54c1d69e230a7ddce4c35903b0bc926bf2a35706d |
| own04-r2/validation.json | 087211c99f5822b8207feeab1def60029db882468bc548741d23b9f43de22d99 |
| own04-r2/model.mjs | 86596f5b3fa914fd7695a873e9f5138dc4175a3c8b28d065173259f0e238793e |
| own04-r2/generate.mjs | 2e31ea267123c4791350507c3544bebfa16080cec6ed68d8a1d589307e2d8454 |
| own04-r2/validate.mjs | b716b8ddd00ba84918879ca422afe6441fa06f89764011ecd98ee324c81439a0 |
| own04-r2/final-preservation-and-anchors.json | f6db3794c9108d4648b2af6f8439a08363e560536186769223658b192282af1a |

own04-r2는 .orchestration/reports/PREP-DESKTOP-ISOLATION-MANIFEST-001-04-r2/다. PM-manifest-r2-intake-check-20261002-01.py exit0: primary6개, 새21leaf/15,385,013bytes와25inputs, 기존26leaf/25inputs의size/hash/path 일치 및 저장76cases 분류를 확인했다. Owner code는 실행하지 않았다. 03의 AGENTS 역사적 입력 예외 외04의 선언 입력에는 drift 예외가 없다.

저장 보고서·index와76개 정적 사례(69거부+6정상+1synthetic,003부분은39거부+6정상)는 이전 medium/gpt-6.1-sol/medium 실행 결과다. Astra/high 요청으로 재개한 publication은 기존bytes 확인과 누락 인계 작성만 수행했고 generator/validator/publisher를 재실행하지 않았다.04의 새 turn01a0fca3-c5f5-7131-b6e7-bccbb26b84f7 completed/no-error/idle을 확인했다. 지원 Halley/Turing의close 시도는현재세션agent-not-found로종료돼실제shutdown성공으로기록하지않는다. 이것은권한거절이아니며재시도하지않았다.

## 활성화 후 재검토 범위

1. R08-ISOLATION-PREP-001: primary/cleanup operation·type·code·original string 분리, resource별 obtained/attempted/succeeded/count, callback 전 attempted 기록, 최대1회 release와 cleanup 단독 STOP을 확인한다. 새 pure helper와 실행하지 않은 candidate의 정확한 연결, late file load, 예외·입력·부작용 경계를 source로 검토한다. 저장된21개 fake case의 기대·결과·raw log·source pin을 대조한다. Fake policy PASS는 native 통합·강제종료 복구·hard deadline 자격이 아니다.
2. R08-ISOLATION-PREP-002: candidate/matrix/새 claim note의65536 accepted/copied byte limit과 GetSecurityInfo 선행 native allocation UNQUALIFIED가 일치하는지 확인한다. 이전 API note는 역사로 보존하고 r2 설명이 이를 대체하는 범위를 명확히 한다. 새 API나 실제 native probe는 이 검토 범위가 아니다.
3. R08-ISOLATION-PREP-003: 정확한6개 prefix map, schema 필수·type·limit, absolute path/depth, nonnegative safe integer 잔여치와 formula, 정상·거부 사례 및 미열거 generated path UNKNOWN 보존을 확인한다. Fresh04의 source/schema/execution pins와 원래 graph/UI 선언 보존을 대조한다.
4. 세 finding별 OPEN/CLOSED와 준비물 범위의 ACCEPTED/CHANGES_REQUESTED를 제출한다. 정확한 source anchor·해시, 이번 정적 검토, 저장된 owner 실행, NOT_RUN을 구분한다. 새 필수 finding이 있으면 반례·영향·수정 범위를 명시한다.

기존 지원 결과를 먼저 회수하고 필요한 남은 검토만03 policy/candidate/claim과04 schema/prefix/evidence의 겹치지 않는 범위로 배정한다. 새·재개 호출에는 위 만료 규칙을 적용하고 모델 지정 불가능한 재개를 Astra 적용으로 단정하지 않는다. Parent08이 독립 결론을 책임진다. 완료된 원본 graph/r2/design 검토나 설정 진단·역사적 차단을 반복하지 않는다.

## 소유권·완료 조건·실행 경계

08은 NEW .orchestration/reports/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-r2.md와 NEW paired handoff만 작성한다. 정확한 전체 hashes와 판정, 필수 findings, 실행 명령·환경·결과·미실행 이유를 PM에 인계한다. PM state와03/04/product/accepted/raw 산출물은 수정하지 않는다.

이번 검토에서는 candidate/helper/test/owner generator·validator·publisher를 import하거나 실행하지 않는다. 저장 증거와 source를 검토하며 native/selfsample/Win32/child/원본 collector/의존성 재탐색/fixture/copy/junction/compiler/build/export/install/network/ACLsecurity/Git/data 작업도 활성화하지 않는다.

현재 no-link/no-shared-write, junction UNADOPTED, PROOF BLOCKED, Phase1/2 ACCEPTED, Phase3 IN_PROGRESS,12AC NOT_RUN을 유지한다. 세 finding이 닫혀도 현재 전체 route의 NO_ADMISSIBLE_ROUTE,172guard>32,root 비재귀성,child/transitive filesystem confinement,unknown Sharp/full resolver/native/current baseline/generated/supervision 및 별도 PM 실행 게이트는 남는다. 준비 재검토 승인은 실행 GO·fixture 채택·Phase 승인이 아니다.
