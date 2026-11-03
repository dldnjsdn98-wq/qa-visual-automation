# 다음 세팅 단계 — Hyper-V 준비 확인 1회 제안

2026-10-03 KST. PM01, C:/Dev/qa-visual-automation. **PROPOSED_WAITING_EXACT_USER_DECISION / NOT_AUTHORIZED / NOT_RUN**. Branch/commit null. 상 난이도: 실행 정책과 환경·단계 경계 연결; requested gpt-6.1-sol/high, actual unverified.

근거: 조율 「지시」의 직접 사용자 메시지 `01a101e9-e153-70a0-acaf-1645ad2ca4e7`, “뭔가 세팅 필요한거 있으면 알려주고 계속 진행해줘 제발”. PM이 원문을 직접 읽었다. 세팅 안내·준비물·구체적 다음 선택을 요청한 것이며 새 호스트 조회, VM 생성, 기능 활성화, 보안 변경이나 전체 자원 정책 완화의 포괄 승인으로 해석하지 않는다.

## 세팅과 정책 문제를 분리

| 구분 | 필요한 실제 준비 | 담당·현재 상태 |
| --- | --- | --- |
| 일반 환경 N2 | 현재 사용할 PC에서 지원되는 Hyper-V 기능과 로컬 관리 접근 가능 여부 확인 | 기존 vmms 등록/Start2는 이 확인을 대신하지 않음. 아래 새 제한적 선택 후 우리가 담당 |
| 일반 환경 N2 | 사용할 정식 Windows 이미지와 사용 권한, VM/결과 전용 저장 위치 지정 | 사용자가 이미지 사용 권한을 확인. VM·이미지 존재를 추정하지 않음. 제안 저장 위치 C:/QA-Guest/는 아직 승인·존재·권한 확인·생성되지 않음 |
| 일반 환경 N2 | 새 전용 guest 계획의 CPU/RAM/디스크, 공유·네트워크·클립보드 등 차단 구성 | 이미 검토된 제안 상한은 2vCPU/고정4GiB RAM/OS+tool32GiB+fixture4GiB. 필요한 host 여유분은 미확인. VM 생성·공유 변경·guest 계정/ACL 작업은 지금 실행하지 않음 |
| 우리가 만들 준비 N3 | 명시적 대상만 읽는 실행기, 입력 검증, 실패/중단/미확인 기록, 증빙 크기 제한 | 검토된 실행기가 있다는 증거 없음. 아래 정확한 예외 선택 후 기존02/03/08로 좁은 구현 준비를 열 수 있음 |
| 정책 장애 N4 | 전체 launcher/runtime/provider까지 모든 순간32 handles, aggregate64MiB,30초 완전 종료 사전 보증 | 일반 Hyper-V 세팅과 별개. 기능 활성화나 숫자 증가만으로 해결되지 않음. 기존 fullQ0 NO_GO 유지 |

사용자에게 기존 전문 보증자료를 찾아오도록 다시 요청하지 않는다. 이미 조건부로 선택한 isolated Windows guest 방향 D1-D5를 다시 선택시키지 않는다. 지금 가장 먼저 필요한 정보는 **로컬 Hyper-V 관리 기능이 지원되고 접근 가능한지**다. 이미지와 guest의 effective configuration은 실제 생성 전 NOT_CREATED_UNOBSERVED다.

## 권장하는 한 가지 결정

**현재 PC의 읽기 전용 Hyper-V 준비 확인 1회에 한해, 관리 계층의 사전 hard32/aggregate64MiB/30초 전체 종료 보증을 관측·취소 요청 계약으로 대체하는 예외를 선택한다.** 이는 원래 Q0를 약화해 PASS 처리하는 결정이 아니라, 별도의 INFORMATION_ONLY 준비 단계만 여는 제안이다. 기존 단일 registry 조회 권한은 소진됐으며 이 제안에 재사용하지 않는다.

정확한 제안 범위:

- 대상은 사용자가 이 결정으로 지정하는 현재 열린 로컬 PC 한 곳. 이미 얻은 OS/환경 라벨을 반복 조회하거나 기대값/호스트 신원 보증으로 승격하지 않는다.
- 필요한 읽기는 Hyper-V 로컬 관리 기능의 설치/지원 여부와 vmms의 실제 서비스 상태·관리 접근 가능 여부에 한정. exact command/API는 기존02의 좁은 변경과08 검토 후 동결한다. VM 목록 검색, 디스크/이미지 탐색, 재귀 조사, 원격 provider/credential, 대체 hypervisor 탐색은 포함하지 않는다.
- launcher/controller/runtime/명시된 로컬 provider의 자원은 별도 관리 영역으로 이름을 남긴다. 이 1회에 대해 기존 whole-domain32·aggregate64MiB 사전 hard 보증은 요구하지 않지만 각 영역을 숨기거나 무관한 프로세스로 분류하지 않는다. 안전하게 관측 가능한 값만 기록하고 provider/kernel 또는 peak가 관측 불가능하면 UNKNOWN. 숫자와 sampling 주기는02/08이 구현 근거로 정하며 추정 상한을 보증값으로 쓰지 않는다.
- 시도 시작 후30초에 도구가 지원하는 해당 상호작용의 취소를 요청하는 목표. 이는 전체 provider 완전 종료 보증이 아니다. 반환된 exit/세션/취소/미확인 상태를 구분한다. 공유 서비스/PID를 종료하지 않으며 STOP_UNCONFIRMED이면 추가 호출·결과 회수·정리·후속 실행을 멈춘다. 재시도·대체 런타임·권한 상승 금지.
- 전체 실행 증빙 목표는 기존1MiB 이내이며 바이트 계산에 메타데이터/직렬화 포함. 오류·출력이 넘치거나 누락되면 명시적으로 EVIDENCE_INCOMPLETE/NOT_ESTABLISHED. 로그 자르기나 예산 준수만으로 완전성 PASS를 만들지 않는다. stdout 발생량 자체의 hard bound를 주장하지 않는다.
- 결과는 OBSERVED/NOT_ESTABLISHED/ERROR 등 INFORMATION_ONLY. 기능 부재·권한 부족·명령 미지원이면 그 사실로 종료. 자동 기능 enable, 서비스 start, 설치, VM 생성/구성, guest account/ACL, 네트워크 변경, fixture/copy/build/export 없음.

위험: 샘플 사이 handle·메모리 상한 초과와 provider/kernel의 미측정 활동이 가능하고, 취소 뒤 provider 활동이 남을 수 있다. 이 예외에서는 기존 강한 자원·종료 보장을 제공하지 않는다. 이미지/VM 가용성·guest 격리·실제 Q0 자격·제품 Acceptance도 입증하지 않는다. 이 위험을 허용하지 않으면 현재 차단을 유지한다. 자동 승인 검토가 거절한 조치는 아니며, 기존 독립 검토된 자원 계약과 live AGENTS의 승인 범위 때문에 정확한 별도 결정이 필요하다.

## 선택 후 실제 작업 전달 계획 — 아직 전달·활성화하지 않음

새 사용자 채팅은 만들지 않는다. 아래는 기존 역할의 **미배정 계획**이며 완료된 Q0 명세/호스트조회 Task를 다시 열지 않는다. 결정 후 좁은 후속 ID와 공유 파일 소유권은 PM이 기록한다.

| 순서·담당 | 목표·범위·파일 소유권 | 의존성·완료 조건·검증 | 난이도·요청 모델 |
| --- | --- | --- | --- |
| 02 Architect | 이미 검토된 정책의 이 한정 예외만 contract amendment로 작성. 전면 Q0 명세 재작성 금지. 별도 own NEW report/handoff | 정확한 사용자 결정 후. 관측/취소/미확인/1회 경계와 named read로 닫기. source/tool contract 검토, 호스트 실행 없음 | 상: 자원 보장 의미·provider 경계. gpt-6.1-sol/high |
| 08「리뷰」 | 위 좁은 amendment 독립 검토. own NEW review 파일 | 02 제출과 PM pin 접수 후. ACCEPTED 또는 구체 수정 결과. fullQ0/VM 준비 승인으로 확대 금지 | 상: 의미적 완화와 안전 경계. gpt-6.1-sol/high |
| 03 Backend | 승인된 amendment에 따른 새 읽기 전용 실행기 구현. fixture/native/호스트 호출 없이 fake transport로 검증. own NEW readiness package만, 제품/core20 수정 없음 | amendment 독립 승인과 PM 정확한 파일 claim 후. launch1,30초 취소목표,UNKNOWN/ERROR/STOP_UNCONFIRMED,증빙 overflow 경로 실제 fake 테스트 및 제출 | 상: 타임아웃·종료 관측·증거 손실. gpt-6.1-sol/high |
| 08「리뷰」 |03 코드/고정 명령/실제fake결과 독립 검토 | 구현 제출과 PM pin 접수 후. 실행 가능한 범위 또는 거절 근거, 권한·추가 호출 검토 | 상: 오판 시 관리 provider 실행. gpt-6.1-sol/high |
| 03 Backend | 고정된1회 읽기 실행 및 최종 정보 인계 | 독립 실행 가능 판정 및 PM 별도 활성화 후. 실제exit/취소/관측/UNKNOWN/byte/pin 기록. 후속 설정 자동 실행 없음 | 중: 검토된 고정 시도. gpt-6.1-sol/medium |
| PM01 | 의존성·파일claim·상태·모델·증빙 접수, 사용자가 할 실제 다음 세팅 안내 | 각 전달·실제착수·완료를 분리. 모델 actual 증거없으면 unverified. 일반 YAML/pin 확인은 중, 정책 판단은 상 | gpt-6.1-sol/medium 또는high |

04/05/06/07/09/10은 이번 읽기 전용 준비에 배정할 독립 범위가 없어 WAITING 유지. 반복 동일 작업과 과거 테스트 재표시는 금지한다. Phase1/2 ACCEPTED,Phase3 IN_PROGRESS,12AC NOT_RUN,PROOF BLOCKED/fullQ0 NO_GO를 유지한다.

## 실제 이번 진척과 미실행

PM: 직접 사용자 원문 읽기, 기존 독립 검토와 최종 호스트조회 증빙 재사용, 일반 세팅과 N4의 차이 정리, 이 구체적 결정·전달 계획 작성 및 공유 상태 정합성 갱신. 별도 런타임/권한 우회 없음. Task 수61 유지, owner dispatch 없음.

Kant 지원은 중/gpt-6.1-sol-medium requested,actual unverified; 지정 기존 문서의 사용자 세팅 번역만 수행, 파일 변경 없음. “새 전용 guest 계획” 제안은 일반 방향을 다시 승인시키는 질문으로 채택하지 않고 이미 선택된 방향의 향후 target-mode 후보로만 참고한다.

실제 실행 명령·검사 결과는 paired PM report에 기록한다. 이번 제품/호스트/driver/native/VM/fixture/copy/build/계정ACL/원격push/배포/데이터삭제/DB초기화는 NOT_RUN. 새 정확한 예외 결정 전 실행기 구현/호스트 조회는 활성화하지 않는다.
