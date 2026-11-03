# Phase 3 재개: 다음 결정 한 가지

2026-10-05 KST. PM01. Root C:/Dev/qa-visual-automation. Branch/commit null/null.
상태 **DIRECT_HUMAN_PREPARATION_AUTHORIZED / ARCHITECT_AMENDMENT_READY**. 제품의 독립적인 coverage source 보완을 완료하고 정확한 source/pair를 접수한 뒤 제시한 단일 결정안에 사용자가 call_vlYYLm5m4mqU0T375BTFFwMr 응답으로 **관리 계약 변경·구현 준비 진행 (추천)**을 직접 선택했다. 승인된 것은 계약 수정/독립 리뷰/실행기 구현·fake 검증 준비다. 실제 조회·VM·보안/관리자·복사빌드 권한이나 새 독립 승인으로 확대하지 않는다. source 보완 중 DEFERRED와 질문 PENDING은 역사적 시점이다. 새 current record는 q0_management_preparation_20261005다.

직접 재개 요청: 조율 「지시」 user message 01a10bea-a2e6-7251-be10-07c22fd1f7bd, `재개 부탁할겡`. PM이 원문과 기존 PM 전달을 직접 확인했다. 일반 재개로 완료된 진단이나 소진된 실행 권한을 다시 열지 않는다.

현재 Phase1/2 ACCEPTED, Phase3 IN_PROGRESS. 사용자 class 관측은 기록 충실성에 한해 독립 ACCEPTED이며 readiness NOT_ESTABLISHED다. 먼저 EVIDENCE_WRITTEN을 봤다는 사용자 회상과 저장 결과는 기존 evidence guard에 의한 후속 거절과 일치한다. 이를 파일 권한 오류나 Hyper-V 전체 준비 완료로 해석하지 않는다. source/reservation/evidence와 두 소진된 실행 권한을 유지한다.

## 현재 막힌 조건

Q0는 실행 환경을 읽기 전용으로 점검하는 관문이다. 독립 승인된 현재 명세는 launcher/runtime/provider까지 모든 순간 합계 32 handles, 전체 메모리와 30초 완전 종료의 사전 보증을 요구한다. 현재 제공된 자료에서 그 전체 보증은 확인되지 않았다. class 메타데이터 관측과 이전 한정 조회 예외는 이 Q0 보증을 충족하거나 대체하지 않는다.

현재는 N2의 정확한 환경/이미지 사용권한/root 입력, N3의 검토된 실행기와 실행 전 binding, N4의 전체 자원/종료 보증이 남아 있다. 기존 보증자료 유무를 다시 묻거나 완료된 Q0 명세를 그대로 반복해도 이 조건은 바뀌지 않는다. 저장 자료 기준 제품 작업의 별도 착수 가능성은 paired PM report와 Socrates 지원 결과에 기록한다.

## 추천하는 최소 결정

**Q0의 관리 계층에 한정해 사전 hard 자원·완전 종료 보증을 관측/취소/UNKNOWN을 명시하는 계약으로 변경하는 준비와 실제 실행기 구현·fake 검증을 허용한다.** 지금 실제 조회를 추가 실행하는 결정은 아니다. 이미 선택된 D1-D5 방향을 다시 선택하는 요청도 아니다.

정확한 변경안:

- 관리 계층은 Q0 launcher/controller/runtime/loader와 명시된 로컬 관리 provider 및 kernel/hypervisor 활동을 모두 이름과 귀속으로 남긴다. controller만 계수하여 전체 보증을 주장하지 않는다.
- 이 관리 계층의 전 구간 hard32 handles와 aggregate64MiB 사전 보증을 execution admission 조건에서 제외한다. 안전하게 관측 가능한 count/메모리/측정 구간을 기록하고 미관측 peak·provider 귀속은 UNKNOWN으로 둔다. 32/64 이하의 샘플도 hard bound PASS로 승격하지 않는다. 근거 없는 새 숫자나 충분성 주장은 만들지 않는다.
- 25초 이후 신규 요청을 금지하고 30초에 검토된 소유 상호작용에 취소/종료 요청을 한다. 30초 안에 모든 provider의 종료가 보장된다는 조건은 제외한다. 종료를 확인하지 못하면 STOP_UNCONFIRMED, 추가 요청·후속 실행 중단. 공유 서비스나 무관한 프로세스 종료는 허용하지 않는다.
- 관리 요청은 향후 정확히 지정·검토한 대상의 읽기 전용 metadata만 허용한다. 명령/대상/권한/부작용은 02 계약과 08 리뷰에서 동결한다. 현재 고정 R1-R3 또는 사용자 class 명령의 반복 실행은 이 제안 범위에 없다.
- 증거 합계 1MiB와 bounded writer, 누락/overflow의 EVIDENCE_INCOMPLETE 표시는 유지한다. 수신된 증거의 상한과 생성된 전체 출력의 hard 보증은 구분한다. UNKNOWN이나 잘린 자료를 준비 완료/격리 PASS로 처리하지 않는다.
- D1-D5의 guest/workload 예산, 원본 보존, no-link, 실시간 host 공유 금지, Q1 이후 native/자식 격리와 별도 검증 관문은 유지한다. 관리 자원 UNKNOWN 허용은 실제 guest의 필수 구성/권한/격리가 UNKNOWN이어도 통과한다는 뜻이 아니다.

필수 추가 권한은 이 **관리 자원·종료 admission 의미 변경 및 새로운 준비 구현 범위**다. 호스트 보안/ACL·관리자/UAC/RunAs·계정·설치·VM 생성/기동·fixture/copy/build/export·원격·데이터 삭제 권한은 포함하지 않는다. 이전 소진된 grant/예약 초기화도 포함하지 않는다.

주요 위험은 관리 runtime/provider의 순간 handle·메모리 증가를 사전에 제한하지 못하고 취소 뒤 provider 활동이 남을 수 있다는 것이다. 이는 실제 보장 완화다. 동의하지 않으면 현재 NO_GO를 유지한다. 이번 분석에서 automatic approval rejection이나 새 파일 권한 차단은 관측하지 않았다.

## 선택 이후의 구체적 전달 계획 — 미전달

새 사용자 채팅이나 Task ID를 만들지 않는다. 기존 task의 완료된 revision은 역사로 보존하고, 승인된 실제 변경 범위만 별도 revision으로 기록한다. 현재 DONE 작업을 미리 다시 열지 않는다.

| 순서/기존 Task | 담당/목표/범위 | 진입·완료·검증 | 난이도/요청 모델 |
| --- | --- | --- | --- |
| ARCH-DESKTOP-Q0-SPEC-001 새 amendment revision |02: 위 관리 admission 변경만 계약에 반영. own NEW report/handoff와 PM claim된 계약 변경 | 직접 선택 후. 명령/영역/UNKNOWN/취소/출력/실행 전 binding을 동결. 기존 명세 재작성·host query 없음 | 최상: provider/완화 의미가 후속 admission에 영향. gpt-6.1-sol/xhigh |
| REVIEW-DESKTOP-Q0-SPEC-001 새 revision |08 기존 「리뷰」: 변경과 위험의 독립 판정 |02 정확 제출과 PM pins 후. ACCEPTED 또는 필수 수정. VM/제품 승인으로 확대 금지 | 상: 위험·범위·admission 검토. gpt-6.1-sol/high |
| PREP-DESKTOP-ISOLATION-CAPABILITY-001 새 Q0 preparation revision |03: 승인 계약에 맞는 실제 입력/binding/관측/취소/증거 adapter 구현. own NEW package만 |08 승인 및 PM exact claims 후. fake transport로 mismatch/timeout/UNKNOWN/overflow/stop/failclosed 검증. 기존 capability를 Q0 driver로 재명명하지 않음 | 상: 시간·증거·오판 방지. gpt-6.1-sol/high |
| REVIEW-DESKTOP-ISOLATION-PREPARATION-001 새 scoped revision |08:03 정확 코드와 실제 fake 증거 독립 검토 | 구현 제출·pins·실행 증거 후. 승인된 코드만 후속 후보. 아직 실제 Q0 실행 grant 없음 | 상: source/입력/종료 검토. gpt-6.1-sol/high |
| PM01 | 파일 claims·revision·3YAML·Acceptance·실제 환경 입력 접수 | 각 전달/착수/완료/승인 구분. N2 입력과 N3 리뷰가 모인 뒤 정확한 새 실행 범위를 별도로 판단 | 상 판단/high, 단순 상태관리 하/low; gpt-6.1-sol |

03의 fake/schema/serializer 구현은 disjoint write scope로 서브에이전트 병렬 분해한다. 02 계약 변경과 08 독립 리뷰는 의존성 순서를 지킨다. 모든 새 요청 actual은 적용 증거 없으면 unverified다. 기존 과거 모델/결과를 소급 수정하지 않는다.

이번 선택만으로 실제 Q0/guest/제품 검증이 READY가 되지 않는다. 이후 정확한 환경/이미지 사용권한/root 입력과 실행기 독립 리뷰, PM의 별도 활성화가 필요하다. 그 전 OCR/Backend/Web/최종 리뷰/desktop proof의 기존 gate를 유지한다. Phase3 최종 승인 전 Commit/Push는 하지 않는다.
