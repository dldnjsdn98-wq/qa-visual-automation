# 사용자 콘솔 class 메타데이터 1회 실행 인계

상태: ACTIVE_EXACT_HUMAN_ONE_RUN_AWAITING_USER_EXECUTION

현재 루트 C:/Dev/qa-visual-automation. 사용자의 직접 ㄱㄱ 승인 범위와 기존 역할 독립 검토를 유지한다. PM이 최종 독립 pair를 접수하고 정확한 한정 실행을 활성화했다. 2026-10-05T11:23:05Z clock 관측, 실제 사용자 실행은 아직 NOT_RUN이다. 이 인계는 같은 승인된 범위의 구체적 실행 안내이며 다시 승인을 묻는 요청이 아니다.

독립08 turn01a10bc6-3bb3-7882-9f8a-fdd461845afe completed/errornull/idle cursor45. 결과 ACCEPTED/EXECUTABLE_HUMAN_ONLY_ONE_RUN, R08-USERCLASS-001 P2 CLOSED/필수finding0. Final report74f0fd411d06650abaf2a61b2da29aeac4102522c3e54a6c2bb211c8a731ea0c/12587 +handoff4b4a1bf4603e67462a5bee04f147f33dc1307731982ebe54080682a9a4d7c37b/5715, 합18302<=24576, 전체readff73fb 및 finalpair+12입력 no-link/hash-size b6fd90/exit0PASS. Manifestec61cc9cfd59c5ed9fb8dac9c0ac4faf0eb981da32a5e6fc744dc6c6b79ee8d7/2701, frozenpacket92410<=1MiB. Admissionb41cab/exit0PASS: 양쪽r1/r2 예약·증거 없음/정확source핀확인, 연속감시나 경쟁조건보증아님. PMmetadataef23b2/exit0PASS:3YAMLwhole-record/readback/66IDs/과거r1negative-native결과-다른task/Phase-Q0-AC-PROOFgates보존. 최종정적계획승인과 실제실행성공은 다르다.

대상 후보는 .orchestration/reports/PM-hyperv-user-class-probe-20261005-02/probe-user-context.ps1, SHA2562b215d776f591bc9168e5f067294e69f27a74689dfdf61938d19e979f64bd017/10982 bytes. PREPARATION4eccffa5effe5ce90666271a14c0c89aee4712d0ed5e62fed355fe1c531ac19a/12753. 같은 미사용 logical identity PM-USER-CLASS-METADATA-20261005/one의 최종 후보이며 r1을 실행하거나 다른 identity/디렉터리로 대체하지 않는다. 기존 native consumed grant는 초기화·재사용하지 않는다.

활성화 후 사용자 행동: 이미 열려 있는 **일반 PowerShell 콘솔**, wonwoo\dldnj 계정, Administrator 역할 비활성 상태에서 아래 명령을 **딱 한 번** 실행한다. call operator &를 그대로 사용하며 dot-source하지 않는다. 후보·환경·profile·권한을 변경하거나 다른 계정/관리자/대체 런타임으로 재실행하지 않는다. Agent는 이 사용자 실행을 대신하지 않는다.

```powershell
& 'C:\Dev\qa-visual-automation\.orchestration\reports\PM-hyperv-user-class-probe-20261005-02\probe-user-context.ps1' -Run
```

지정 로컬 class 메타데이터 한 번의 의도, 현재 account/admin-role guard, named local reservation/evidence 처리만 포함한다. 원래 내장 모듈/.NET 유형의 일반 콘솔을 가정하며 악의적 모듈/세션 검증은 하지 않는다. 약30초가 지나도 실행 중이면 **같은 콘솔에서 Ctrl+C 취소를 요청**하고 관측 결과만 보고한다. 이는 provider 완전종료나 자원 상한 보증이 아니다. 오류·거절·취소·부분 파일·증거 없음에서도 재실행·삭제·예약 초기화·권한 복구를 하지 않는다.

콘솔에 출력된 고정 상태와 아래 evidence.json 경로를 PM에 알려준다. 파일이 없거나 부분 기록이면 그 사실/상태만 알려주며 원본 파일을 보존한다. 예약이 있고 유효 evidence가 없으면 RESERVED_NO_EVIDENCE/UNKNOWN으로 접수한다. EVIDENCE_WRITTEN도 class 성공/Hyper-V 준비 완료/Phase 승인으로 해석하지 않는다.

`C:\Dev\qa-visual-automation\.orchestration\reports\PM-hyperv-user-class-probe-20261005-02\evidence.json`

결과 접수는 저장된 TEXT/DATA hash/상태/불완전성 확인과 별도 독립 결과 검토로 제한한다. 새 조회나 permission/security 변경은 포함하지 않는다. Phase1-2 ACCEPTED/3IN_PROGRESS/fullQ0NO_GO/12ACNOT_RUN/PROOFBLOCKED 유지. 이번 후보 runtime/parser/pytest/token/CIM은 실제 사용자 실행 전 NOT_RUN이며 과거492PASS를 이번 실행 결과로 쓰지 않는다. Commit/Push 없음.
