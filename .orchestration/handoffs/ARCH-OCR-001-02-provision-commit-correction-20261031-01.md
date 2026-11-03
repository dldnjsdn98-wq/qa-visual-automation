# ARCH-OCR-001/02 — provision commit S1 correction

2026-10-31 Asia/Seoul. Root C:/Dev/qa-visual-automation.
기존 ARCH-OCR-001 /02→PM01a06f36-8c18-7e01-8783-34f726415b9b→08 S1 한정 확인→03 fresh body 합류.
상/requested gpt-6.1-sol/high; actual unverified. Branch/commit null/null.
**S1 수정 제안 / 제품·실행·시험 활성화0.**

입력08 REVIEW-provision-seed-contract-20261031-01.md 전체 읽기:8938bytes/SHA256 be9287a6199ed3f92c5094dd5670673a23812460bda1e7da67c1886c098d5029, PM pin 일치.
대상02 seed 계약12378/e2d04cc6fd0b4ee22ae020a40d0aeea231c26ebc712c17a6bbbba1e07d10680e의 §3 마지막 시각 확인과 §5.5–6 완료 의미만 아래로 보완한다. 원본은 수정하지 않는다. 다른 trust/schema/04/lifetime/E7/D1 검토를 재개하지 않는다.

## 1. authoritative commit의 의미

기존 **control/root-registration.json을 유일한 provision commit record**로 사용한다. schema는 기존 {v:1,root_id,identities:{root,control,trust,installation}} 그대로다. 별도 done/confirmed marker·새 source path·anchor·floor·권한을 추가하지 않는다.

단, 파일 존재·parse 성공·전체 record 일치·epoch0/CLOSED만으로 commit을 판정하지 않는다. 이 계약에서 commit은 다음을 모두 갖춘 **현재 record 집합의 durable state**다.

- 선택된 sealed B/검증된 seed·component·설치 정책에 결합된 정확 root UUID/실FSidentity와 모든 생성 record/원 metadata가 완전하고 일관됨.
- 최종 의미 검사를 통과한 commit 시도만 registration을 공개할 수 있음.
- 같은 root 소유권·file/parent 보호 아래에서, 해당 실제 bytes와 namespace에 대해 **qualified native durability barrier와 readback/identity 확인이 positive**임.

완료 시점은 위 barrier 및 그 결과 확인이 positive가 된 시점이다. 결과 보고가 도착한 시점이 아니다. native adapter가 그 보장을 현재 허용 권한/지원 filesystem에서 제공하지 못하면 commit 확인 불가/HOLD다. 단순 FlushFileBuffers 한 호출·JSON의 durable=true·일반 path 재open만으로 namespace 내구성까지 증명했다고 쓰지 않는다.

이 조건은 S1 계약의 sealed producer/reader가 결합된 미래 fresh root에만 적용한다. producer/artifact 계약 귀속이 불명확한 기존 root를 이 해석으로 자동 승격하지 않는다. signed component/host identity binding은 기존 검증 경계를 사용한다.

## 2. 최종 사전 검사→공개→commit 순서

03 기존 native/verifier/provision/windows_owner가 같은 provision lock/creation lease로 다음을 수행한다.

1. registration은 아직 공개하지 않은 채 나머지 current/active/high-water/metadata/epoch0 등 기존 생성물을 완성한다. 원 bytes·hash·identity 대응, 각 필요한 flush/readback 및 준비된 record 집합의 내구성 조건을 확인한다.
2. **모든 최종 의미 검사를 공개 직전에 끝낸다.** 현재 UTC/freshness·clock 후퇴, 같은 operator/token/Known Folder·parent/root identity, lease/권한·generation, seed/record 대응을 재확인한다. 실패하면 registration 공개0/기존 생성분 보존이다.
3. 이 허가점에서 고정한 완전한 registration bytes를 같은 보호된 root에 exclusive publish한다. 이 시점부터는 COMMIT_ATTEMPTED이며 아직 durability 성공이라고 보고하지 않는다. 부분/truncated publication은 완전한 commit record가 아니다.
4. 같은 record/parent handles와 보호를 유지해 **최종 native durability barrier→registration 및 전체 대응의 readback/identity 확인**을 완료한다. 불명확하면 history COMMIT_UNKNOWN이다. marker를 더 쓰거나 자동 재publish하지 않는다.
5. positive 확인이면 COMMITTED다. 이후에는 status/result 전달과 소유 I/O/handle 종료만 남는다. 더 늦은 시간·lease 검사를 거쳐 provision의 의미상 완료 여부를 소급 결정하는 단계를 두지 않는다.

즉 이전 “provision 성공 확정 전 최종 freshness 확인”은 **registration 공개 직전의 마지막 허가 검사**다. publication 뒤 별도 최종 의미 검사 실패가 나와 이미 공개한 root를 무조건 incomplete로 되돌리는 해석을 폐기한다. 공개 중 clock/lease/IO 문제가 감지돼 barrier/일관성을 확정하지 못하면 UNKNOWN이며, 현재 reader gate를 다시 통과해야 한다.

commit이 성립했다고 이후 launch를 영구 허가하는 것은 아니다. 이후 expiry/operator/설정 변경은 normal-current의 현재 검증에서 별도로 HOLD할 이유이며, 과거 commit을 취소하거나 당시 report를 성공으로 고쳐 쓰는 이유가 아니다.

## 3. normal-current reader의 완료 판별

normal-current의 preflight는 읽기만 하며 launch eligibility를 만들지 않는다. **root exclusive owner를 얻은 뒤** 다음 gate를 통과해야 한다. 판별 책임은03 기존 windows_owner/native 및 installed_verifier의 locked-current 경계다.

1. registration의 완전한 closed encoding/UUID/실identity와 모든 현재 record·signed component/정책·원 metadata·epoch 대응을 검증한다. 누락/truncated/불일치/부적격 producer/partial root는 HOLD이며 수리/재생성0이다.
2. 같은 operator/parent/root 보호와 유효한 normal launch 권한 아래 현재 semantics/freshness를 검증한다. 다른 live provision owner 때문에 lock을 얻지 못하면 HOLD한다.
3. 현재 기록 bytes/identity를 바꾸지 않는 **동일 집합의 idempotent native durability 확인**을 수행한다. 필요한 경우 기존 보유 handles에 대한 flush/barrier가 현재 persistence를 성립시키는 작업임을 숨기지 않는다. 이는 권한 있는 root owner의 기존 durability IO 범위에만 한정되며, 등록·seed/current/epoch 값을 다시 쓰거나 초기화하는 작업은 아니다.
4. native가 현재 persistence와 namespace/readback/identity를 positive로 확인하고 보호를 유지한 경우에만 in-memory CurrentCommitEvidence를 발행한다. root UUID/file set·내용 hash·owner lease/generation에 결합하며 caller bool/dict로 대체하지 않는다. 그 증거와 나머지 정상 gate가 있어야 이후 epoch 발행/launch를 검토할 수 있다.

**완전한 record가 보이더라도 2–4를 통과하지 못하면 HOLD다.** 현재 native 권한/구현/OS qualification이 barrier를 보장하지 못하면 일반 consistency 검사로 대신하지 않는다. 새 권한을 묵시 요청하거나 volume-wide/admin flush로 우회하지 않는다.

이 gate는 missing/partial 값을 생성하는 repair나 ABSENT_ONLY provision 재시도가 아니다. 완전한 동일 record 집합에 대해서만 현재 durability를 독립 확인한다. 이전 flush가 실패/불명확했어도 이 확인이 현재 persistence를 처음 성립시킬 수 있다. 그 경우 **이전 시도는 UNKNOWN 그대로**, 현재 commit 확인 시점만 새 관측으로 구분한다. 그런 idempotent barrier도 현 normal owner 권한 안에서 보장할 수 없으면 현재 eligibility는0/HOLD다.

추가 영속 확인 marker는 없다. 마지막 marker의 flush 결과를 또 기록하는 무한 계층 대신, 현재 native barrier의 positive 결과를 현재 소유 lease 안의 증거로 소비한다. 다음 invocation도 같은 current gate를 통과해야 한다.

## 4. UNKNOWN lock·B death·보고 유실

| 상황 | 역사 / 현재 처분 |
| --- | --- |
| 공개 전 의미 검사 실패 | registration 공개0, 생성분 보존/INCOMPLETE, launch0 |
| 공개/flush/readback UNKNOWN이며 B 생존 | 필요한 provision lock/parent/file/IO reference 유지, 재publish/repair/provision 재시도/launch0. 명령 종료·취소를 durability 완료로 쓰지 않음 |
| B death 뒤 완전해 보이는 record만 남음 | OS가 B handles/lock을 닫을 수 있음. 존속 주장0. 새 owner는 §3의 완전성·현재 보호·qualified barrier 전까지 HOLD |
| 재진입 root가 missing/truncated/inconsistent 또는 현재 barrier UNKNOWN | 기존분 보존/HOLD. bytes 수정·새 root/UUID·epoch0 reset0 |
| 과거 결과 UNKNOWN이나 현재 §3 전체 positive | 과거 receipt는 수정하지 않음. 현재 same-root commit evidence 및 나머지 정상 gate만 새로 판단. actual02/소진 권한 활성화0 |
| commit positive 뒤 결과 보고만 유실 | commit은 보고에 의존하지 않음. 전달 역사 UNKNOWN 유지 가능, 현재 gate를 통과하면 현재 eligibility 판단 가능. 보고 재작성으로 과거 성공을 소급하지 않음 |
| commit positive 뒤 owned IO/cleanup 종료 UNKNOWN | commit state와 cleanup UNKNOWN을 분리. B 생존 중 필요한 lock/reference 유지·현재 실행 launch0. B death 뒤에는 현재 gate/native recovery 한계로 처리 |

provision 경로는 A/M·DB를 기동하지 않는다. 이후 epoch/child 수명의 미종료를 commit 판별로 덮지 않으며 기존 lifecycle gate는 그대로다. root lock 재획득만으로 과거 작업 전체 종료를 증명하지 않는다.

## 5. 합류와 후속 source 확인

S1 후속 범위만: 공개 전 시간/lease 실패에서 publish0, 공개 후 flush/readback UNKNOWN에서 complete-looking root도 현재 barrier 전 launch0, 현재 barrier 실패/HOLD, positive commit 뒤 report 유실의 역사/현재 구분, marker/record 재작성0을 기존03 연결 시험에 넣는다. 현재 시험은 NOT_RUN이며 새 suite/전체 source 재감사를 요청하지 않는다. fake는 순서/gate 소비만 입증하고 native durability 자격은 별도다.

이번 own NEW MD만 작성한다. 원본/제품/공유 수정·runtime/native/host/DB/설치/ACL/삭제/실행시험0. 새 anchor/floor/생성 권한/source path0,03 병렬 작업 중단/중복0이다.

수정 충족은08 S1 한정 확인 대상이며 자체 ACCEPTED가 아니다. Next PM→08 확인→03 기존 fresh body/locked-current gate 합류. actual02 NOT_AUTHORIZED/역사 UNKNOWN·소진/E7종료/D1 terminal 및 기존 lifecycle 경계를 유지한다.

