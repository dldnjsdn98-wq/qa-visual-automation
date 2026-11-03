# Provision commit correction — Reviewer08 S1 한정 확인

2026-10-31 Asia/Seoul. Root C:/Dev/qa-visual-automation.
08 01a06d9e-1f60-74e0-b8f2-c5af626c0f32 → PM01a06f36-8c18-7e01-8783-34f726415b9b.
상/requested gpt-6.1-sol/high; actual unverified. Branch/commit null/null.

**ACCEPTED_S1_PROVISION_COMMIT_CORRECTION_DESIGN_ONLY / 원 S1 CLOSED / 남은 필수 finding0.**

원 seed 계약과 이번 commit delta를 함께 적용하면 마지막 registration 공개·최종 실패·normal-current 완료 판별 사이의 S1 누락이 설계 범위에서 해소된다. 실제 source 구현, 생성 권한, namespace durability 또는 native 지원을 수락한 결과는 아니다. 원 리뷰의 역사적 CHANGES_REQUESTED와 과거 UNKNOWN은 수정하지 않는다.

## 입력과 범위

아래 두 입력을 전체 읽고 strict UTF-8·조상 non-reparse·bytes/SHA256을 확인했다.

| 입력(.orchestration/handoffs/ 기준) | bytes / SHA256 |
| --- | --- |
| ARCH-OCR-001-02-provision-commit-correction-20261031-01.md | 10153 / 098e9a48f1c7fc052278e3732dca05a8d2522d65dfbb381b99c3922eeda7c0f6 |
| REVIEW-provision-seed-contract-20261031-01.md | 8938 / be9287a6199ed3f92c5094dd5670673a23812460bda1e7da67c1886c098d5029 |

원 seed 계약12378/e2d04cc6fd0b4ee22ae020a40d0aeea231c26ebc712c17a6bbbba1e07d10680e의 앞선 전체 검토를 재사용했다. 이번에는 S1 delta만 검토했고 전체 schema/trust/current14 소스를 재감사하지 않았다.03 addon R1과04 소스 수락은 별개다.

## S1을 닫는 근거

**단일 commit record와 완료 시점.** 기존 control/root-registration.json의 schema를 유지하고 별도 done/confirmed marker를 추가하지 않는다. 파일 존재·parse 성공·완전한 record 집합·epoch0/CLOSED만으로 commit을 판정하지 않는다. 같은 root 보호 아래 실제 bytes/namespace에 대한 qualified native barrier와 readback/identity가 positive인 현재 durable state를 완료 기준으로 정했다. 보고 도착은 commit 조건이 아니다.

**공개 전 의미 검사.** 나머지 생성물을 준비한 뒤 registration 공개 직전에 UTC/freshness·clock·operator/token/Known Folder·parent/root identity·lease/권한/generation·seed 대응을 마지막으로 확인한다. 실패하면 publish0이다. 허가점에서 고정한 bytes의 exclusive publication은 COMMIT_ATTEMPTED이며, barrier/readback positive 뒤 COMMITTED로 나눈다. 공개 뒤 별도 의미 검사로 이미 공개한 root의 완료를 소급 뒤집는 단계를 없앴다. 이후 expiry/operator/설정 변경은 현재 normal launch gate의 HOLD 사유로 분리한다.

**완전해 보이는 UNKNOWN root의 reader gate.** Preflight는 읽기만 하며 eligibility를 만들지 않는다. Exclusive root owner가 완전성·현재 의미/권한·동일 record 집합의 native durability를 확인한 뒤에만 in-memory CurrentCommitEvidence를 발행한다. 그 증거는 UUID/file set/content hash와 owner lease/generation에 결합되고 bool/dict로 대체할 수 없다. 증거 및 나머지 정상 gate 이전에는 epoch 발행/launch0이다. 부적격 producer·누락/truncated/불일치·barrier UNKNOWN은 HOLD다.

**역사와 현재 관측.** 과거 commit report 또는 flush 결과가 UNKNOWN이어도 현재 owner가 같은 root의 전체 gate를 positive로 확인한 시점은 새 관측으로 기록할 수 있다. 이전 receipt를 성공으로 고쳐 쓰거나 소진 권한을 되살리는 처분은 아니다. Commit positive 뒤 보고만 유실된 경우도 현재 gate로 판단하며, 추가 영속 marker 없이 매 invocation 같은 gate를 다시 통과한다. 이 구분은 원 S1이 요청한 완료/reader 의미를 충족한다.

## Same-bytes flush·repair 금지·권한의 일관성

이번 delta는 idempotent flush/barrier가 이전에 불명확했던 persistence를 **현재 처음 성립시킬 수 있는 실제 I/O**임을 명시한다. 이를 단순 readonly 검사로 표시하지 않는다. 허용 대상은 완전하고 일관된 동일 bytes/identity 집합이며, 유효한 normal launch 권한을 가진 현재 root owner의 기존 durability I/O 범위에 한정된다.

그 범위에서는 registration/seed/current/epoch 값을 다시 쓰거나 초기화하지 않고, missing/truncated/partial 값을 생성·수복하지 않는다. ABSENT_ONLY fresh provision을 재시도하거나 새 UUID/root/epoch0를 만드는 동작도 아니다. 기존 계약의 partial-root repair 금지는 유지하면서, 완전한 동일 집합의 현재 durability 확인을 normal-current 단계로 명시한 한정 해석으로 수락한다.

이 수락은 현재 파일 접근권한이 flush/barrier에 충분하다는 판정이 아니다. Native adapter가 현재 허용 권한과 지원 filesystem에서 file 및 namespace 보장을 실제로 제공할 수 없으면 eligibility0/HOLD다. 추가 write/admin/volume-wide 권한 요청·ACL 변경·다른 runtime 우회로 자동 확장하지 않는다. 정확 fresh 생성·ACL 실행 권한도 계속 별도다.

**추상 barrier를 지원 PASS로 가정하지 않는다.** FlushFileBuffers 한 호출이나 readback/JSON durable=true만으로 namespace persistence를 입증하지 않는다.03의 실제 구현·source/result/native qualification에서 구체 native 연산·보유 handle/parent identity·지원 조건·positive 결과를 확인해야 한다. 지원하지 못하는 경로는 HOLD로 남겨야 하며 consistency 검사나 fixture positive로 대체할 수 없다. 계약 채택만으로 현재 source의 barrier 구현 완료·build 가능·실기동을 주장할 수 없다.

## UNKNOWN과 lifecycle

공개/flush/readback UNKNOWN에서는 B 생존 중 필요한 provision lock/parent/file/I/O 참조를 유지하고 재publish/repair/launch하지 않는다. B 사망 시 OS가 handle을 닫는 한계를 인정하며, 새 owner는 현재 gate 전체가 positive가 되기 전 HOLD한다. Commit positive와 cleanup UNKNOWN은 분리하고, 남은 owned I/O/cleanup을 commit으로 덮지 않는다.

기존 epoch/child 미종료·실제 종료·root release LAST/Bself 보호 규칙도 유지한다. Root lock 재획득이나 현재 commit evidence만으로 과거 작업 종료를 증명하지 않는다. Provision 자체는 A/M·DB를 기동하지 않는다. 추가 필수 finding은 없다.

## 03 합류 가능 범위와 후속

설계 입력은 **고정 seed 계약 + 이번 commit delta**다. 충돌하는 공개/완료/reader 의미에는 delta를 적용하고, 나머지17keys·동일 TUF anchor/cross binding·native PROVISION evidence·ABSENT_ONLY·operator/parent/path/bounds·rollback 한계는 원 seed 계약을 유지한다.

PM은03 기존 소유 범위 안에서 다음 연결 source를 합류시킬 수 있다. 실제 source/test 활성화는 PM 책임이다.

- desktop/bootstrap/b_host_win.cc 및 build_bootstrap.py: sealed PROVISION evidence/selector/bundle/policy, 실제 native creation/durability capability와 CurrentCommitEvidence의 보호·소비 연결. 새 anchor/권한을 만들지 않는다.
- backend/desktop/installed_verifier.py 및 provision_control.py: 전용 verified seed의 fresh 경로와 공개 전 의미 검사→publication→commit 처분, 정상 locked-current의 현재 gate를 결합한다. Fresh 진입에서 기존 등록/current를 authority로 먼저 읽는 순환을 재도입하지 않는다.
- backend/desktop/windows_owner.py 및 기존 bootstrap/coordinator 연결: exclusive creation/provision lock, UNKNOWN 보유와 same-owner durability gate를 구현하고, evidence가 없는 epoch/launch를 막는다. 기존 lifetime/recovery 규칙은 보존한다.
- tests/backend/test_desktop_bootstrap_entry.py의 기존 관련 연결 시험: 공개 전 실패 publish0, 공개 후 UNKNOWN·현재 barrier 전 launch0, barrier 실패/HOLD, 보고 유실의 역사/현재 분리, marker/record 재작성0을 확인한다. Fake는 순서·gate 소비만 입증한다.

새 source path/owner·시험 family를 추가하지 않으며 전체 source/완료 suite 반복을 요구하지 않는다. 실제 signer/custodian/anchor·native namespace barrier 지원/Windows qualification·정확 생성 실행은 미확정 또는 NOT_RUN으로 남는다.03 R1은 별도 수정/확인 대상이며 이번 S1 수락으로 닫지 않는다.

## 수행·처분

변경은 이 own NEW handoff 한 파일이다. 지정 입력 전체 읽기/hash·문서 작성·strict UTF-8 전체 재독/non-reparse/최종 hash 확인만 수행했다. 제품/shared/03source 수정·runtime/import/tests/native/build/DB/설치/ACL/삭제0, 실제 실행 시험은 **NOT_RUN**이다. 전체 schema/trust/current14 재감사0이다.

다음은 PM의03 기존 fresh body/locked-current gate 합류 결정과 구현·관련 시험·위험에 맞는 독립 결과 검토다. 추가 설계 문서 라운드를 목적으로 요구하는 finding은 없다. 실제 생성/namespace qualification 또는 전체 startup 완료 승인은 아니다. Phase3 BLOCKED/E7 UNKNOWN/D1 terminal/actual02 NOT_AUTHORIZED/역사 UNKNOWN·소진 권한을 보존한다. 전달/PM 채택/실제 착수/완료를 구분한다.
