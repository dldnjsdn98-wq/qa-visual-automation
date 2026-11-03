# Provision seed contract — Reviewer08 국소 설계 검토

2026-10-31 Asia/Seoul. Root C:/Dev/qa-visual-automation.
08 01a06d9e-1f60-74e0-b8f2-c5af626c0f32 → PM01a06f36-8c18-7e01-8783-34f726415b9b.
상/requested gpt-6.1-sol/high; actual unverified. Branch/commit null/null.

**CHANGES_REQUESTED_PROVISION_SEED_COMMIT_BOUNDARY_ONLY / 필수 S1 한 건.**

동일 embedded TUF anchor의 별도 seed 검증으로 fresh-current 순환을 끊는 방향과17keys schema는 수락 가능하다. 마지막 registration 공개와 최종 실패 처분을 연결하는 완료 경계가 아직 불명확하다. 이 한 곳의 계약 보완 후 기존03 보류 body에 합류할 수 있으며 진행03 전체 검토나 새로운 신뢰 체계 조사를 요구하지 않는다.

## 입력과 범위

전체 읽은 입력은 C:/Dev/qa-visual-automation/.orchestration/handoffs/ARCH-OCR-001-02-provision-seed-contract-20261031-01.md — 12378 bytes / SHA256 e2d04cc6fd0b4ee22ae020a40d0aeea231c26ebc712c17a6bbbba1e07d10680e. PM pin과 일치하고 strict UTF-8·전체 조상 non-reparse를 확인했다. 아래 행 번호는 이 고정 입력 기준이다.

03 초안09677888…와 진행 source는 이번에 읽지 않았다. 해당 초안과 native 함수 현황은02 문서의 연결 설명으로만 취급하며 구현 완료 증거로 사용하지 않는다. 04의 hash 서술 정정/소스 한정 수락과 이 seed 계약 판정을 분리한다. Live AGENTS는 같은 작업 경계에서 확인한38308/c8c5e9e9ef27f19090c6e206dbcc14eaf7e0d73f111f5af30b2cb0b219c3f739를 유지한다.

## S1 — 마지막 공개 record와 최종 실패를 normal-current가 구분할 수 있게 할 것

**P1 / owner02 계약의 국소 보완 →03 기존 verifier/provision/native body에 반영.**

52행은 provision 성공 확정 전 UTC/freshness 재확인을 요구한다. 82–84행은 epoch0/CLOSED/children빈 journal과 installed-current/active-current/high-water를 만들고, registration을 마지막 공개 record로 flush/readback하도록 한다. 그런데85행은 중간 clock/operator/lease/IO/durability 실패를 PROVISION_INCOMPLETE/UNKNOWN으로 처리해 정상 launch를 금지한다. 현재 제시된 registration schema에는 완료 상태가 없고, normal-current에 명시된 판별은 전체 record/epoch 재검증뿐이다.

예를 들어 모든 생성 record와 registration이 읽을 수 있게 된 뒤 성공 확정 전 최종 시간/lease 확인이 실패하거나, 마지막 flush/readback 결과가 UNKNOWN인 경우다. 완전한 record 집합과 epoch0/CLOSED가 남을 수 있다. 단순한 record 일치 검증만으로는 이것을 최종 provision을 완료한 root와 구분할 수 없다. Provision entry가 기존/partial root의 복구를 거부한다는 규칙도 별도 normal-current entry의 launch 금지를 자동으로 구현하지는 않는다. 또한 exclusive provision lock의 명시 보유 시점은 최종 flush/readback까지여서 UNKNOWN 이후의 처리도 확정되지 않았다.

이는03 현 소스의 실제 오동작이나 실제 재launch를 관측했다는 finding이 아니다. **최종 실패 시 정상launch0이라는 계약과 reader가 관측할 완료 증거 사이의 설계 누락**이다. Native qualification을 나중에 한다는 사실만으로 두 의미를 연결할 수는 없다.

필수 보완은 기존 owner/생성 record·상태·lease 범위 안에서 다음을 명시하는 것이다.

- Provision의 authoritative commit 증거와 정확한 완료 시점을 정한다. 최종 시간/operator/parent/lease 확인, 필요한 flush/readback, registration 공개 중 무엇이 어떤 순서로 완료돼야 하는지와 그 후 실패할 수 있는 단계를 고정한다. Registration을 commit record로 쓴다면 그 의미를 명시해야 한다.
- 공개된 완전한 record가 남는 UNKNOWN/실패에서도 normal-current가 어떤 확인 가능한 상태/증거로 HOLD하는지 정의한다. 파일 존재·전체 record 일치·epoch0/CLOSED만으로 미확인 provision을 정상 완료로 승격하지 않는다. B 생존 중 provision lock 보유와 B 사망 후 entry의 판별 한계도 이 처분과 맞춘다.
- Commit은 성립했으나 보고만 유실된 경우를 별도로 허용하려면 그 판별 증거와 historical UNKNOWN 유지, 현재 launch eligibility를 분리해 계약에 쓴다. 기록상 UNKNOWN을 사후 성공으로 고쳐 쓰거나, 존재하는 partial root를 읽어 자동 repair/retry하는 방식으로 해결하지 않는다.

새 trust anchor·외부 floor·생성 권한을 발명하라는 요구가 아니다. 마지막 공개/완료 순서와 reader gate의 짧은 delta가 필요하다. 후속 관련 source 시험은 최종 registration 공개 전후의 시간/lease 실패·flush/readback UNKNOWN을 주입해 incomplete root가 normal-current launch로 이어지지 않는지 확인하면 된다. 지금 시험 실행이나 새 시험 family 활성화는 아니다.

## 그 밖의 국소 판단

**비순환 authority.** Sealed PROVISION evidence→같은 embedded TUF anchor→동일 trusted targets snapshot의 seed/component 원 bytes 검증→ABSENT_ONLY 생성의 경로는 기존 root_id/registration/current/high-water를 먼저 요구하지 않는다. 전용 native validate_provision_evidence와 verifier verify_installed_for_provision/ProvisionFacts를 분리하고 가짜UUID·unsigned Python packet을 배제한 점이 순환 해소에 적합하다. Producer는 향후 동일하게 선택될 custodian이며 현재 실재를 주장하지 않는다. UNCONFIGURED 거절을 유지한다.

**Closed schema/bounds.** Exact17 seed keys, platform4keys, seed custom의 profile/purpose2keys, canonical lexical 정수와 u63·UTF-8/decoded duplicate/BOM/depth/bytes 제한이 구체적이다. product/channel/policy, version/component, target/digest/sequence/bootstrap/platform/location/operator/ABSENT_ONLY/epoch0의 교차 결합도 명시됐다. TUF 자체 schema와 서명 canonicalization은 실제 표준 구현에 맡기고 location mapping의 RFC8785 해시와 분리한다. 기존 path 규칙을 줄이지 않는 canonical relative selector와 top-level target2개, delegation/탐색0·casefold alias 거절도 유지한다.

**Fresh rollback 한계.** Embedded anchor와 표준chain/current expiry/build constraint로 제한하고, fresh root가 전역 최신 release나 다른 root의 high-water를 증명하지 않는 점을 명시했다. 초기 high-water는 이번 검증chain에서만 도출한다. 외부에서 과거 root를 지운 사실을 absence만으로 알 수 없다는 한계와 추가 보장 필요 시 HOLD도 정확하다. 이 리뷰는 rollback floor나 과거 UNKNOWN 해소를 새로 승인하지 않는다.

**실 operator와 부모 경계.** 실제 token SID/Known Folder/embedded suffix, retained parent·ancestor identity/보호 lease를 native evidence와 일회용 검증 결과에 결합한다. 원등록/current/epoch 읽기0과 보호된 installation artifact 읽기를 분리한다. Approved suffix의 필요한 parent만 exclusive create하고 handle을 유지하며, 최종 root는 retained parent 아래 새 directory identity/handle을 반환하는 원자적 create여야 한다. Race 후 비구속 path open을 허용하지 않는다. 이 조건의 Windows 실현/qualification은 미검증이다.

**생성과 부분 보존.** Local UUID/실 FileIdentity는 exclusive create 후 생산한다. seed가 root/operator/credential/path를 발행하지 않으며, 기존/partial root의 overwrite/repair/삭제/재생성을 금지하고 incomplete/UNKNOWN 생성분의 정상 launch를 막는 목표는 타당하다. 다만 그 launch 금지의 완료 판별은 S1 보완이 필요하다. 정확 생성 실행·ACL 권한은 별도로 남고 schema/서명/--provision 자체는 권한이 아니다. 추가 path/owner·trust/다운로더/updater를 요구하지 않는다.

## 수행·다음 owner

변경은 이 own NEW handoff 한 파일이다. 지정02 계약 전체 읽기/hash 및 해당 조항의 행 번호 대조, 신규 인계 작성·strict UTF-8 전체 재독/조상 non-reparse/최종 hash 확인만 수행했다. 제품/shared/03·04 source 수정·실행·native/build/DB/설치/ACL/삭제/시험0. 실제 실행시험은 **NOT_RUN**이다. 실제 signer/custodian/생성/Win32 자격 PASS는 없다. 전체 trust/wire·진행03 source 재감사·중단0이다.

다음은 PM→02의 S1 완료/reader 경계 국소 delta→08 해당 항목 확인→PM이03 보류 provision body에 합류할 범위를 결정하는 순서다. 다른 병렬03 구현은 계속할 수 있다. 04 소스 한정 수락과 원 lifetime F1 CLOSED는 이 finding으로 다시 열지 않는다. Phase3 BLOCKED/E7 UNKNOWN/D1 terminal/actual02 NOT_AUTHORIZED/역사 UNKNOWN·소진 권한을 보존한다. 전달/수정 착수/설계 수락/실제 생성 성공은 구분한다.
