# PM01 — Hyper-V binding blocker brief

2026-10-04 KST. 독립 sidecar 초안만 작성. 난이도 중; requested gpt-6.1-sol/medium, actual unverified. 계약 재검토·기제 설계 아님.

Status: FINITE_INDEPENDENT_EXECUTION_BLOCKER_RECORDED / NO_ACTIVATION / NO_DECISION_REQUESTED / NO_NEW_POLICY_ADOPTED.
PM이 08 최종 문서 ACCEPTED_EXACT_R2_STATIC_DOCUMENT_CORRECTION, HYR08-001 CLOSED_FOR_STATIC_DOCUMENT_CORRECTION과 실제 NOT_EXECUTABLE/PAYLOAD_ADMISSION_UNBOUND를 별도로 접수했다. 보고서6a6f23ede0a8e7908e9af1a0f58469389dae45926c3483089c19ba084d00aaa1/13293bytes, 인계03f8acac98a4dbd147931d966f9cd7f82a7fb416cf07f905320b4677947a8796/5923bytes는 PM 실제 hash-size MATCH/19216bytes. Reviewer turn01a10276-aa85-7ed1-bf87-352ab30b93a9 completed/errornull/idle 확인.

근거: live AGENTS.md; 정확한 02 r2 고정5산출물(67338bytes)과 08 r2 고정2산출물(19216bytes), PM r2 활성 인계. 소유자 수정과 독립 문서 수락, 실제 실행 진입 판정을 분리한다. 본문 아래 정책 후보는 독립 검토된 새 실행 경로가 아니며 현재 승인되지 않았다.

PM 현재 운영 결정: 기존03 executor Task와 하위 구현리뷰·조회는 BLOCKED 유지. 08의 순수 데이터 serializer/provenance/UNBOUND 거절·trace slice 권고는 별도 범위·파일 소유권·PM 활성화로 준비할 수 있다는 권고이며, 현재 배정하지 않았다. 순수 fake 작업은 이 실제 정보조회 blocker를 해결하거나 기존 executor 완료 조건을 충족하지 못한다. 이 인계 접수 범위에서는 새 준비 작업 대신 유한 결과를 기록한다. 이는 순수 데이터 slice에 사람의 추가 허락이 반드시 필요하다는 판정이 아니다.

유한한 필수 blocker는 하나: PAYLOAD_ADMISSION_UNBOUND. 외부 controller의 deadline/receiver evidence-loss 상태를 같은 시도의 다음 R1–R3 내부 read 입장 경계에서 확인할 구체적인 범위 내 binding이 없다. 외부 호출 중단이나 U+0003 전달 성공은 내부 다음 read 미실행을 증명하지 않는다. 권한·모델 실패가 아닌 계약상 admission 차단이다. 기존 full-stop/hard32/64MiB/cancel acknowledgement 보장은 이미 면제됐으며 다시 요구하지 않는다.

현재 prelaunch 거절: launch0/input0/read0, R1–R3 NOT_RUN. 가상 postlaunch 사례에서 입력 효과가 미확인이고 내부 진행 증거가 없으면 execution/count UNKNOWN; 시작만 관측하면 START_OBSERVED/outcome UNKNOWN이다. NOT_RUN은 실제 prelaunch 거절 또는 완전한 local deny/no-start 증거에만 쓴다. exit·출력 유실·fake BOUND로 실제 binding이나 미실행을 만들지 않는다.

향후 실제 조회를 진행하려면 다뤄야 할 정책 선택은 하나다. 현재는 선택을 요청하거나 어느 쪽을 새로 승인한 상태가 아니다.

- 현재 내부 read admission 조건 유지: 구체적 범위 내 binding 검증 전 executor 활성화 금지.
- 좁은 NEW 정책 개정의 검토 가능한 초안을 요청하는 선택: 이미 시작한 고정 R1–R3 payload가 외부 deadline 또는 evidence-loss 이후에도 입력 효과가 미확인일 때 내부 진행을 계속할 수 있음을 명시적으로 허용. 외부 호출은 중단하고 관측 불가 read 진행은 UNKNOWN으로 기록하며, 고정 read 범위와 local outcome/writer 조건을 유지한다.

두 번째는 일반적인 작업 계속 지시나 원래 full-stop 면제로 이미 승인된 변경이 아니다. 새 구현/runtime/IPC/probe 제안도 아니며 현재 권한은 없다. 검토 전 경로를 추천하지 않고 사람 승인·certificate를 지금 요청하지 않는다. AGENTS의 “요구사항을 크게 바꾸거나 담당 범위를 넘어야 한다면 확인한다”가 향후 개정 선택에 적용된다.

새 정책 후보를 추진하는 경우, 정확한 범위·영향 검토와 사람의 해당 변경 확인을 먼저 받아야 한다. 그 뒤 좁은02/08 contract gate → exact03 package/fake →08 → PM one-attempt 활성화가 필요하다. 현재 조건을 유지하는 경우에도 구체적 범위 내 binding 증빙과 별도 게이트가 필요하다. 구체적 새 입력이나 정책 결정 없이 같은 명세·실험·승인 질문을 반복하지 않는다.

보존: 12AC NOT_RUN, read0, PROOF BLOCKED, fullQ0 NO_GO/NOT_RUN. 지원은 지정 문서 읽기와 초안 작성·정적 확인만 수행했다. Ramanujan 원 제출3862bytes/SHA2562740c712728cc82d93fa11ef17a42aeea864f2c952de08a272d3b081bf3ecd3c는 PM이 전체 읽기·해시 대조했고 지원은 완료·종료했다. PM이 최종08 접수 후 이 PM 소유 문서와 공유 상태를 갱신했다. 실제 검사와 미실행 결과는 누적 PM 보고서에 별도로 기록한다.
