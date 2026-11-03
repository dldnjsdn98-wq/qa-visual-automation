# E7 F1/F2 correction — 독립08 한정 재검토

2026-10-31 Asia/Seoul. Root C:/Dev/qa-visual-automation.
08 01a06d9e-1f60-74e0-b8f2-c5af626c0f32 → PM01a06f36-8c18-7e01-8783-34f726415b9b.
상/requested gpt-6.1-sol/high / actual unverified / branch·commit null/null.

**ACCEPTED_F1_F2_CORRECTION_AND_CANDIDATE_DISPOSITION_ONLY / F1·F2 문서 범위 CLOSED / 남은 필수 finding 0.**
이 판정은 보완 문서와 후보 처분만의 수락이다. E7 해결·정책 채택·실분리·자원 실재·실행 승인·Phase3 수락은 아니다.

입력 .orchestration/handoffs/ARCH-OCR-001-02-E7-F1-F2-correction-20261031-01.md를 전체 읽었다. **12575 bytes / SHA256 ba1e52161f8bbbc05d70d42b44d813cfcd3ebdcfccfe29cf62fbc0ffb0419526**, PM pin 일치. 이전08 REVIEW-E7-domain-policy-20261031-01.md의 두 finding만 대응 검토했으며 원 설계·03 receipt/효용을 재감사하지 않았다.

## F1 CLOSED — 단계·권한·식별의 순환 제거

- 현재 S0는 제공 가능성·효용·비용의 문서 준비에 한정하고, 자료 부재로 준비를 종료한다. host 조사/생성/계정 변경 권한이 생기지 않는다.
- S1은 생성 전 prospective 계획이다. 미래 VM/disk 실ID·attestation을 선행 요구하지 않고 UNASSIGNED/NOT_PRODUCED로 둔다. POLICY_ACCEPTED와 PROVISION_AUTHORIZED를 별도 효과로 기록하므로 정책 선택만으로 자원 생성·보안 변경을 허용하지 않는다.
- S2는 명시된 provisioning 권한 안에서만 생성/제공하고 planned→actual ID·구성·attestation을 결합한다. DB schema/fixture·SQL·실제 caller는 별도이며 부분생성/불일치/증거 UNKNOWN은 보존·격리/추가생성·자동삭제·다른ID 대체0이다.
- S3의 실제 분리/source 독립 검토 및 정확 writer packet과 S4의 별도 단일 실행 활성화를 구분한다. 생성 권한은 writer 권한이 아니며, actual tuple 없이 writer를 허용하지 않는다. 이미 제공된 VM도 제공·관리 권한과 실ID binding 검토를 생략하지 않는다.

따라서 생성 후에만 얻을 실ID를 생성 전 승인 조건으로 요구하는 순환과 정책 선택이 자원 권한까지 확대되는 해석을 닫았다. 단계별 owner·권한·성공/실패 전이가 문서에 있다. 실제 어떤 권한이 발급됐다는 판정은 아니다.

## F2 CLOSED — 추천 철회와 유한 종료 선택 적용

지원 자료 없는 B 단일 추천을 철회하고 **조건부 설계 후보 / 현재 추천·인간 결정 준비 미완료 / NO_WRITER**로 낮췄다. 이번 준비의 상한을 이 문서 보완 한 사이클·correction 하나 제출로 정하고, 존재하지 않는 provider 작업·owner·비용·deadline·WAIT_USER를 만들지 않는다. 별도 host의 비례성·실현 가능성을 입증했다고 주장하지 않은 처분이 원 finding의 허용된 해결 경로에 해당한다.

재개는 한 후보의 실제 제공자·관리 권한/방법, 격리 증빙 생산자·수단, 산출물/준비 책임자/유한 기간·노력·비용 상한/미확보 종료 조건과 생성 전 S1 계획의 대응이 담긴 **새 검증 가능한 자료**가 실제 들어왔을 때 PM이 한정 판단한다. 자료 도착 자체는 조사·생성·실행 권한이 아니다. 새 자료 없는 같은 설계 반복, 무기한 외부 이관, 옛 probe 또는 같은 host 새 port/ID 축소를 금지한다.

03 기존 효용은 재사용한다. fresh synthetic caller/API/driver/schema 검증은 그 새 목적의 제한된 근거일 수 있지만 현재 NOT_RUN이며, 옛 DB 연속성·actual01 closure·현 서비스·native OCR·actual02/Phase3 수락을 대체하지 않는다. 추가03 감사나 새 효용 자료 요청은 필요하지 않다.

## 남는 경계와 다음 단계

현재 A NOT_READY/B 실행 NOT_READY/NO_WRITER다. endpoint/storage/capability·trusted controller·실행 구간의 분리 유지/revoke는 미이행 설계 조건이다. F1/F2 문서 CLOSED를 E7 CLOSED 또는 B 정책 채택으로 표시하지 않는다. 실제 분리 및 실행 packet 검토는 현재 활성화되지 않는다.

다음은 PM이 이 문서 한정 verdict를 반영하고 이번 준비를 종료하는 것이다. 현재 사용자 질문·승인 대기·provider 작업을 새로 만들 이유가 없다. 재개는 문서의 새 근거 trigger에만 따른다.

작성은 이 own NEW handoff 한 파일만. 기존02/03 원안·이전08 리뷰·제품/shared/config 변경0. runtime/host/network/DB/query/native/설치/ACL/삭제/시험/Git/push0, 제품 시험 **NOT_RUN**. 원 guard/check49/소진·역사UNKNOWN·Phase3 BLOCKED/E7 UNKNOWN/actual02 NOT_AUTHORIZED를 보존한다.

최종 입력 hash 재대조 및 own handoff whole-read/strict UTF-8/전체 조상 non-reparse/bytes/SHA256 확인 후 PM에 전달한다. PM 반영은 작성 시 미확인이다.
