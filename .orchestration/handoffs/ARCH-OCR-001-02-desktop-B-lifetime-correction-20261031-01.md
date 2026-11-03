# ARCH-OCR-001/02 — Desktop B lifetime F1 correction

2026-10-31 Asia/Seoul. Root C:/Dev/qa-visual-automation.
기존 ARCH-OCR-001 /02→PM01a06f36-8c18-7e01-8783-34f726415b9b→08 F1 한정 확인.
상/requested gpt-6.1-sol/high; actual unverified. Branch/commit null/null.
**F1_CORRECTION_SUBMITTED / 제품·시험·실행 활성화0.**

## 적용 입력·범위

08 REVIEW-desktop-B-boundary-20261031-01.md 전체 읽기:11151bytes/SHA256 92db9af9ada425b0c0fe815a98eca7dda2e0a5a58a3ab782d649718f17340350, PM pin 일치.
대상 원안 ARCH-OCR-001-02-desktop-B-boundary-20261031-01.md:29459bytes/SHA256 a1664f39d60071ca2065ed8d4ceee1e5e461485b6d8a26a835cd9cb325539f97.

원안 §§5/8의 “검증부터 ACK까지”는 아래 **관련 실행·접근 수명 전체**로 대체한다. 원본은 수정하지 않는다. 다른 trust/wire/추가6경로·D1/E7/완료 suite는 재조사하지 않는다.

## 1. owner와 보호 대상

03 소유 B/windows_owner의 lease keeper가 runtime/DLL/stdlib/archive/main/addon, 검증된 slot 및 필요한 ancestor의 파일 identity·write/delete/rename/reparse 보호와 고정 module search 제한을 보유한다. A/M에 임의 보호 해제 권한을 주지 않는다.04는 binding revoke/자기 종료를 수행하지만 B 보호 lease의 owner가 아니다.

보호 수명은 최초 검증에서 시작해 관련 코드가 실행·지연 load/import·cleanup callback 또는 파일 접근을 할 수 있는 전 기간이다. ACK 성공, admission revoke, pipe close, cancel 요청, GC는 해제 조건이 아니다.

두 수명을 구분한다.

- **child closure lease**: A/M 및 관련 descendant·관련 B 감독 callback/작업자가 접근할 수 있는 slot/main/addon/runtime/archive와 ancestor 보호. 관련 실행·접근과 I/O가 모두 끝날 때까지 보유한다.
- **B self closure lease**: 실행 중인 B 자신의 native host/embedded runtime/DLL/stdlib/archive/verifier 및 그 ancestor 보호. B의 Python/native 종료 tail과 finalizer도 실행이므로 child exit나 journal CLOSED를 B 자신의 종료로 취급해 해제하지 않는다.03 native host keeper가 self 보호를 Python 객체/with/GC 수명보다 길게 유지하고, 실제 B process 종료 때 OS가 handle을 정리할 때까지 보유하는 계약이다.

하나의 파일/ancestor가 두 closure에 공통이면 child 참조만 제거할 수 있고 B self 참조가 남는 동안 실제 보호 handle을 닫지 않는다. B가 이후 child 영역에 접근할 가능성이 남으면 그 보호도 self keeper로 남기며, “child가 끝났다”만으로 닫지 않는다.

## 2. 정상 해제 call graph의 정확 순서

03 coordinator/windows_owner 및 기존 제안 native B host의 종료 tail은 다음 순서를 지킨다.

1. **두 closure 보호 유지** → admission/binding inactive-first revoke → A/M orderly close 요청. ACK/revoke/pipe close로 파일 보호를 해제하지 않는다.
2. 원 owned A/M handle과 필요한 descendant containment의 **positive exit**, 관련 overlapped I/O의 **실제 completion/drain**, 감독 callback/worker의 종료를 확인한다. CancelIoEx 요청이나 M의 exit-request ACK만으로 완료 처리하지 않는다.
3. B의 남은 Python/native cleanup·finalizer가 더 이상 root/session/child 영역에 I/O·재import·publication을 할 수 없는 종료 구간까지 quiesce한다. 그 동안 root와 두 closure 보호를 계속 유지한다. 보장할 수 없는 finalizer/지연 작업은 UNKNOWN 분기다.
4. B가 아직 보호된 코드/handle로 session의 **journal CLOSED를 쓰고 flush 완료**를 확인한다. 이 CLOSED는 관련 owned 작업/세션 종료 기록이지 “B 프로세스도 이미 종료됨”이라는 기록이 아니다.
5. 더 이상 관련 접근자가 없는 **child-only 보호 lease/process·slot 참조**를 해제한다. 공유/B self 보호는 남긴다. 보호 해제 시점의 마지막 접근자 조건을 keeper가 확인해야 하며, 한쪽 lease.close가 공통 handle을 닫아서는 안 된다.
6. **root lock을 세션·child 자원 해제 중 마지막에** 놓는다. 이후 B는 root/child 영역 재접근·재발행·새 spawn을 하지 않는 native 종료 tail로만 진행한다.
7. **B self closure 보호는 계속 유지**하고 B process가 실제 종료될 때 OS가 정리한다. root lock LAST를 “실행 중 B의 모든 code/runtime 보호도 먼저 닫는다”로 해석하지 않는다. B 자신이 살아 있는 동안 자기 positive exit를 보고했다고 주장하지 않는다.

journal/cleanup이 Python finalization에 의존한다면 native keeper가 해당 root/file handles를 finalization 너머까지 보유하고, last-access/quiescence 확인 후 CLOSED flush/release를 끝내야 한다. native keeper의 실제 구현/Windows 보장은 별도 source/native 검토 대상이지 현재 존재·동작 관측이 아니다. 새 source 경로/owner 추가 없이 기존03 Windows owner/native host 책임 안의 수명 보완이다.

## 3. UNKNOWN·B death

관련 owned exit, descendant 종료, callback/overlapped drain, finalizer quiescence 또는 CLOSED flush 중 하나라도 UNKNOWN이면 필요한 file/process/slot/ancestor reference와 root lock을 **B가 살아 있는 동안** 유지하고 RECOVERY_REQUIRED/재launch0으로 둔다. deadline 초과를 조기 release나 성공 종료로 바꾸지 않는다.

B가 죽으면 OS가 B 소유 handle을 닫을 수 있다. 이 설계는 보호가 B 사망 뒤에도 존속한다고 주장하지 않는다. Job/nested containment·B death 시 descendant 종료·재획득 후 recovery는 기존 **별도 native qualification**에 남긴다. OS lock 재획득/파일 존재/새 B 시작은 old child 또는 old work 종료 증거가 아니다.

## 4. 후속 source 시험 delta — 지금 NOT_RUN

기존03/04 연결 시험 범위 안에서 다음 수명 순서만 추가한다.

| source 시나리오 | 필수 assertion |
| --- | --- |
| A/M 양쪽 ACK 직후 |child/self 보호·필요 ancestor와 root lock이 여전히 retained |
| 한쪽/양쪽 ACK 뒤 지연 exit·I/O completion |revoke/pipe close 뒤에도 보호 retained; 두 번째 positive exit와 실제 drain 전 해제0 |
| cleanup timeout/exit·drain·finalizer·flush UNKNOWN |필요 reference/lock 조기 release0, relaunch0 |
| 정상 완료 |positive owned completion·last-access quiescence→CLOSED flush→child-only 보호 해제→root lock LAST; 공유/B self 보호는 B 종료까지 남음 |

fake keeper/OS 시험은 production-used call site의 순서·reference 유지 증거만 제공한다. 실제 Windows sharing/ancestor 보호·DLL load·B death containment·native completion 자격은 입증하지 못한다. 기존 suite 재실행·새 시험 family 추가0이다.

## 최종 인계

이번 변경은 이 own NEW 짧은 delta 하나다.08 입력 whole-read/pin 확인과 문서 작성·전체 readback/hash만 수행한다. 원본/제품/공유 수정, runtime/native/DB/host/설치/ACL/삭제/시험0; 모두 NOT_RUN.

F1 충족 여부는08 한정 확인 대상이며 자체 ACCEPTED 주장은 하지 않는다. 다음 PM→08 확인→PM exact03/04 연결 source+짧은 관련 시험 batch 판단이다. signer/deployment 값 미확정을 source 전체 차단으로 확대하지 않되 배포 build/실기동·native 자격과는 구분한다. trust/wire·추가6경로는 이번 수정으로 재설계하지 않는다. E7 종료/D1 terminal/actual02 NOT_AUTHORIZED/과거 UNKNOWN·소진 보존.

