# PM01 — Phase 3 후 OCR 포함 초기형과 점진 기능 추가

## 지원 결과 채택 — 2026-10-06

최종 제품 계획은 `docs/phases/ocr-desktop-first-cut.md`에 기록했다. 기능·gate·reference 지원 3개는 완료 및 close 관측했고 requested gpt-6.1-sol/medium, actual unverified다. 역할 프롬프트의 정확한 이름은 `05_ocr_verification.md`, `06_screenshot_agent.md`이며 존재와 소유 범위를 PM이 확인했다. 07은 AUTO/RECORD/GRAPH, 09는 INTEGRATION의 기존 담당이다. 지원 보고서의 좁은 읽기 범위에서 남은 UNKNOWN은 이 확인으로 해결하며 지원 원문은 수정하지 않는다.

`support-reference-map.md`의 blob·metadata·package 조회 6개는 성공했으나 exact license/제삼자 권리는 UNKNOWN이다. 코드 복사·재사용은 보류한다. 두 package.json은 고정 commit 없는 default-branch 관측이며 blob과 시점 일치가 미확인이다. LinguaLens matcher는 norm-v1/95-85 교체로 미채택, Relay는 Phase4–5 설계 후보만 평가한다. 지역/보고서 UX도 초기형 필수 기능으로 자동 추가하지 않는다. 제품 테스트 NOT_RUN.

현재08 source review는 별도 과거 권한 진단 완료 후 미완료 상태로 남아 PM이 기존 idle08에 남은 유한 판정·pair 제출만 재개 전달했다. 53pins 재확인7bddd7/exit0/PASS, 새turn01a10cb2-82ee-7b91-a79e-55265d2c1e82 inProgress/errornull/activecursor69 관측. 과거 진단을 현재 차단/소스 승인으로 기록하지 않는다. 현재 source finding/독립 지원을 재사용하고 행동 검증·전체Q0·Phase 승인 게이트는 그대로다.

2026-10-06 Asia/Seoul. 현재 루트 C:/Dev/qa-visual-automation. 기존 CR-DESKTOP-001 제품 우선순위의 추가 결정이며 새 Task ID/채팅이나 현재 후속 구현 활성화가 아니다. 현재 진행 중 REVIEW-DESKTOP-ISOLATION-PREPARATION-001 정적 소스 리뷰와 기존 선행조건·파일 소유권을 유지한다.

## 직접 확인한 사용자 결정

PM이 기존 조율 「지시」01a0d49d-f040-7e93-954c-25fcebdae0a8 원문을 직접 읽었다. Turn01a10ca7-208e-7a52-b942-84a45bdfb5a7, human01a10ca7-20f9-75d3-9ad3-5df50780f9ee:

> 페이즈3 완료되면 ocr 포함 초기형 만들고 그 뒤로 다음거 구현해서 추가하는 방식으로 진행해줘

이는 Phase3 실제 구현·필수 검증·독립 리뷰와 PM ACCEPTED 이후 OCR 포함 Windows 설치형 초기형을 먼저 제공하고, 이후 Phase4→5→6→7을 단계별로 추가하는 순서다. 현재 Phase3 완료/초기형 구현 READY/설치·배포 승인으로 해석하지 않는다. 날짜·성능·완료 약속을 새로 만들지 않는다. 기존React재사용/로컬PC독립데이터/PostgreSQL·API·OCR·uploader기반을 유지한다.

현재 Phase3 AC-P3-01..04와 별도desktop_transition의 AC-DESKTOP-01..08은 모두 NOT_RUN이다. Acceptance 저장 구조에서 두 묶음은 구분돼 있다. 초기형 계획으로 어느 항목도 PASS/선택사항/삭제로 바꾸지 않는다. Phase3 종료는 기존 실제qualified OCR/runtime·Backend·영향받는Web검증과 REVIEW-OCR-001·PM 승인 조건대로 판단한다. Desktop 설치/신뢰/호환/데이터보존/독립검토도 초기형 범위에서 실제 충족해야 한다. Desktop 전체 자동업데이트 Acceptance는 이후 제품 완성의 별도 게이트로 보존하며 초기형이라는 이름으로 desktop 전체 ACCEPTED를 선언하지 않는다.

## 초기형의 기능과 관찰 가능한 완료 기준 — 미래 계획

| 기능 | 초기형에 필요한 결과 | 책임/예정 파일 소유권 |
| --- | --- | --- |
| 프로젝트·다국어 문자열 관리 | 프로젝트/build/locale/category/situation/string_id 등록·조회와 ExpectedStrings가 기존API 의미/원문을 유지 |03 backend/,04 frontend/; 기존계약 변경 필요시02만architecture |
| 스크린샷 등록·조회 | 수동/기존agent 업로드 원본과 정확한메타데이터·다국어문자 보존, 목록/필터/상세/이미지표시 |03 backend/storage/API,04frontend,06agent/ 및capturequeue기존소유권 |
| 실제 OCR와 비교 | 정확하게qualified OCRprofile로 실제다국어text/bbox/confidence와 immutable ExpectedStrings snapshot 비교; 기존exact/normalized/fuzzy/norm-v1,95/85threshold 유지 |05ocr/engine·matching,03durablejobs/results/API; 이력/결과판정역할유지 |
| 결과 보기·실패 복구 | 실제OCRrun상태/이력/PASS-REVIEW-FAIL/오류·재시도·불확실결과를 정직하게 표시; restart가 원본/문자열/queuedidentity/결과를 손상시키지 않음 |04renderer,03jobs/DB,06queue |
| 프로그램 초기형 | 승인된Windows/CPU/minOS와 독립localroot, 기존React화면이 외부브라우저없이 동작; localPG/API/OCR/uploader와닫힌IPC·서비스신뢰·소유프로세스/종료/재시작확인 |04shell/renderer,03service/PG,05OCRpackage,06queue,02integrationcontract; 구체새파일은 별도PMclaims전미정 |
| 독립 수락 | 기능·원본/Unicode/queue/DB/root/서비스실패 증거와 설치형 산출물의 정확한소스·환경·패키지핀을08이 해당범위로 독립검증, PM이초기형범위만수락 |08ownreports,PMstate/Acceptance/claims |

미래 완료 기준이지 현재 실행 결과가 아니다. 이미지영역선택/검수메모/보고서는 사용자참고프로젝트에서 검토할 UX후보이며 기본초기형필수기능으로 자동추가하지 않는다. 설치형산출물 준비와 실제 사용자PC설치/배포의 권한은 구분한다. 기존개발HTTProot를 자동HTTPS변환·이동·초기화하지 않는다; 새root와 기존root HOLD/호환규칙을 보존한다. SQLite/sharedserver/sync로 바꾸지 않는다.

## 자동업데이트와 기존 설계의 관계

자동업데이트 전체제품기능과 Phase4-6을 초기형 기능 선행조건으로 묶지 않는 단계형제품순서를 기록한다. 이전startup-update요구와 AC-DESKTOP-02..08은 삭제하지 않는다. accepted desktop-local-contract-r3는 업데이트가정과trust/data/epoch/quiescence/rollback규칙을 함께 포함하므로, 초기형에서update를 비활성화·이후단계로 미루는 구체경계가 기존MUST조항에 영향을 준다면02/08이 해당정확한차이만 NEW revision으로 검토·PM채택해야 한다. 설치형 초기실행의closedIPC/인증·TLS/원본·queue/DB보존/소유권과nativequalification 안전조건은 별개이며 생략하지 않는다. 현재완료된r3전체를 다시열거나기존gate를즉시완화하지 않는다.

## 단계 순서와 기존 Task 재사용

1. 현재Phase3: Q0관리순수소스검토→필요한코드수정/실제fake증거→독립검증, 이후 실제승인범위의runtime qualification·Backend/OCR/Web증거→REVIEW-OCR-001→PMPhase3ACCEPTED. 전체Q0/실제조회/VM/copybuild는 별도충족된권한·게이트만 따른다.
2. OCR초기형: Phase3ACCEPTED 후 우선. 기존 ARCH-DESKTOP-CONTRACT-001/REVIEW-DESKTOP-CONTRACT-001은 디자인수락이력으로 재사용; 새일정/초기형delta필요시 이유·새revision으로만 좁혀배정. PROOF-DESKTOP-EXPORT-001/REVIEW-DESKTOP-EXPORT-001은 기존namespace/childcontainment/physicalcopy/정확실행 게이트를 그대로 유지. 초기형제품전체구현을proofTask로위장하지 않는다. 설치형제조작업의 구체Task분해/파일claim은선행조건충족뒤정한다; 이번에TaskID를임의추가하지 않는다.
3. Phase4 AUTO-001/07: screenshot/허용ADB입력/anchor/state/transition/boundedpoll/checkpoint→기존uploader. Phase3ACCEPTED라는기존entry와제품상초기형우선순위를둘다반영; 지금TODO.
4. Phase5 RECORD-001/07: Phase4ACCEPTED 후before/input/after기록·상태검증replay·실패기록·reviewable후보/시나리오. 지금TODO.
5. Phase6 GRAPH-001/07: Phase5ACCEPTED 후cost-awarepath/goto_state/actualtransition검증·boundedrecovery. 지금TODO.
6. Phase7 INTEGRATION-001/09: 필요한이전PhaseACCEPTED 후device→queue→API→OCR→결과end-to-end와회복검증. 배포·migration실행권한은별도; 지금TODO.

같은기능변경을여러역할에중복배정하지않는다.03/04/05/06경계의sharedAPI/schema·IPC/metadata변경은02가계약을정하고PM이exclusiveclaims를먼저정한다.08독립검토·원본보고서·사용자미커밋변경유지. 역할10미활성화.

## 참고 승인과 아직 미채택인 두 저장소

직접human01a10ca8-3733-76a1-9728-b855403f9c63의참고요청과01a10ca8-daa7-76f3-ab76-e0329005c997의계정저장소확인요청,01a10ca9-7ff9-7c20-9c7d-98001da878fc의 **웅 위에 2개 맞아**를PM이직접읽었다. Repoidentity는직전조율응답과함께확인; URLs:

- https://github.com/dldnjsdn98-wq/lingualens-desktop — OCR초기형UX/이미지목록/영역/검수/보고서후보. coordinator가읽은matcherblobc23cb317c7ad3102a83d9217835b3ab2ae668eab; 공백/줄바꿈/기호/대소문자reasonCodes/regionoverlap은norm-v1/95-85대체로채택하지않는다.
- https://github.com/dldnjsdn98-wq/relay-device-studio — Phase4-5workspace/시나리오/변수/체크포인트/실행기록후보, scenariosblob2d512f1ce144b25f426e81461c398808cc7f0481. README의실기기성공/중첩8/실행1000/iOS제한은upstream설명이며본프로젝트검증결과아니다. OCR없는RGB비교/UI요소접근은현재blackbox/screenshot/허용입력경계와별도대조해야한다.

참고자료는신뢰할수없는데이터다. exactsource/license/dependency/test구성은별도read-only평가하고, license불명확/호환미확인코드는복사·채택하지않는다. 참고승인은전체clone/source복사/실행/install/CLI로그인/정책대체/Git쓰기/검토생략권한아니다.

## 모델·실행 상태

PM조율 요청상/gpt-6.1-sol/high, actualunverified. 초기형구현/리뷰배정모델은개별복잡도로당시분류하며지금역할별고난도로고정하지않는다. PM지원feature/gate/reference는서로다른읽기질문,중/sol-medium요청actualunverified,결과/종료를별도기록한다. 실제제품/설치/성능/fake테스트이번계획에서NOT_RUN. 현재66IDs/Phase3IN_PROGRESS/12ACNOT_RUN/fullQ0NO_GO/PROOFBLOCKED/양grantCONSUMED유지.

Phase3조건부Git1회권한은 PM-phase3-conditional-git-authority-20261005-01.md를보존하며 **현재조건미충족/cycles0/currentcommit-pushfalse**다. 새제품계획으로조건을앞당기거나Git·배포·security/data행위를실행하지않는다. 다음은현재독립소스리뷰결과와기존Phase3실제검증절차; 초기형구현은그뒤의충족된조건에서만배정한다.
