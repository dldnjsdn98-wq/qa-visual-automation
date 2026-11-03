# E7 domain 통합 정책 — 독립08 검토

2026-10-31 Asia/Seoul. Root C:/Dev/qa-visual-automation.
Reviewer08 01a06d9e-1f60-74e0-b8f2-c5af626c0f32 → PM01a06f36-8c18-7e01-8783-34f726415b9b.
최상/requested gpt-6.1-sol/xhigh; actual unverified; branch·commit null/null.

**CHANGES_REQUESTED_POLICY_PREPARATION_ONLY / 필수 수정 2건.**
역사 보존 및 미래 domain 한정 비간섭 논리는 검토 가능하나, B 단일 추천을 다음 인간 결정으로 연결하는 준비는 아직 닫히지 않았다. host 존재·실제 격리·실행 승인에 대한 판정이 아니다. 현재 A NOT_READY, B 실행 NOT_READY/NO_WRITER, actual02 NOT_AUTHORIZED를 유지한다.

## 입력과 수락 가능한 경계

두 문서를 전체 읽고 bytes/SHA256을 확인했다. 첫 긴 표시의 경계에서 잘린 내용은 이미 반환된 원문에서 보완해 읽었으며 추가 host/원 receipt 조사는 하지 않았다.

| 입력 — .orchestration/handoffs/ 기준 | bytes | SHA256 |
| --- | ---: | --- |
| ARCH-OCR-001-02-E7-domain-policy-delta-20261031-01.md | 19744 | 8fee8f626632cf8f43693c1e497e188c3b2d1c2f8ce409fffc8d9663a3100c1d |
| BACKEND-OCR-001-03-E7-server-generation-choice-20261031-01.md | 20441 | 65b0957081a726d415891b5ac8329febba09e9c52d2c252918a6b98ca0bce49f |

- client/outer 종료와 DB/server 작업 종료·귀속·descendant UNKNOWN의 구분은 타당하다. 기록 container 정지가 actual01의 모든 서버 작업 종료를 입증하지 못하므로02가 기존 host5435/old-stop 원안을 대체하고 A를 현재 NOT_READY로 둔 처분을 지지한다.03의 A 초안 operation vectors는 현재 허가가 아니며 이번에 활성화하지 않는다.
- B는 시간상 모든 옛 작업의 소멸을 주장하는 대신, 새 endpoint/storage/capability에 대한 비간섭을 조건으로 미래 eligibility 범위를 바꾸는 **실질 정책 delta**다. 원 UNKNOWN·check49·guard·소진 권한을 그대로 두는 것과 양립하지만, 일반 개발 승인만으로 채택된 정책은 아니다.
- 별도 관리 host/전용 VM/no vNIC/새 private disk/독립 principal·secret/guest 내부 caller는 명시한 trusted computing base 아래에서 검토할 수 있는 topology다. nonce·새 port·새 container ID를 실제 분리 증명으로 대신하지 않은 점도 타당하다. 현재 구현·자원·attestation의 존재를 확인한 것은 아니다.

## F1 — 정책 선택·provisioning·writer 승인 사이의 선행조건을 분리해야 함

근거: [02 §6](C:/Dev/qa-visual-automation/.orchestration/handoffs/ARCH-OCR-001-02-E7-domain-policy-delta-20261031-01.md:81), 같은 문서86/102/116/122행 및 §5의 정책·분리 수락 조건.

문서는 B 미채택이면 provisioning0, 현재 생성 권한 없음, 인간에게 보낼 결정에는 비용·자원 권한을 포함한다고 한다. 동시에 정확 자원 tuple/제어 구현 검토를 실행 승인 요청 앞에 두고, 이후 packet에는 VM/disk **실ID**와 분리 receipt를 요구한다. 그러나 정책 선택만을 묻는 시점과 자원 생성 승인 packet, 생성 후 writer packet이 구분되어 있지 않다.

이를 한 packet/한 최종 인간 결정으로 읽으면, 승인 전 생성은 금지인데 생성 후에 얻는 ID·attestation을 승인 전에 요구하는 순환이 생긴다. 반대로 “정책 선택은 먼저”로 읽어도 그것이 provisioning/계정·network·secret 변경 권한까지 주는지는 정해져 있지 않다. 실행 승인을 마지막에 둔다는 문구만으로 이 사이의 자원 준비 권한을 만들 수 없다. 문서가 무조건 불가능한 topology를 제안했다는 지적이 아니라, 두 해석을 닫을 승인 상태·준비 순서가 없다는 필수 finding이다.

**필수 수정:**02가 packet 종류와 단계별 허용 효과를 한 상태표로 고정한다. 예를 들어 (a) 내부 정책/비용·자원 제공 가능성 준비, (b) 실제 자원 생성 전에 완성·검토한 정책+정확 provisioning 계획 및 필요한 인간 결정, (c) 그 승인 범위에서만 생성하여 실제 IDs/attestation 결합, (d) 독립 분리·caller/source 검토 후 정확 writer packet/별도 활성화로 구분할 수 있다. 생성 전 계획 ID/제약과 생성 후 실ID를 구별하고 각 전이에 owner/권한/실패 처분을 적어야 한다. 이미 제공된 자원을 쓰는 경우에도 해당 제공·관리 권한의 근거가 필요하다.

이는 지금 사용자를 미완성 질문으로 부르거나 provisioning을 먼저 하라는 요구가 아니다. 내부에서 검토 가능한 준비 packet을 먼저 완성하고, 정책 선택·자원 준비·writer 실행의 서로 다른 권한을 조용히 합치지 말라는 요구다. 현재 WAIT_USER 또는 실행 승인 대기를 만들지 않는다.

## F2 — 별도 host 단일 추천의 비례성과 유한한 준비 경로가 부족함

근거: [02 topology](C:/Dev/qa-visual-automation/.orchestration/handoffs/ARCH-OCR-001-02-E7-domain-policy-delta-20261031-01.md:34), 같은 문서75/88/89/116/122행,03 §3의 조건부 B.

현재 별도 host/관리 owner/VM 수용량의 제공 가능성, 비용·기간 상한과 구체 platform/attestation 생산 방법은 모두 뒤의 packet으로 미뤄져 있다. 반면 추천은 B 하나로 확정했고, 얻는 결과는 fresh synthetic DB의 guest 내부 연결 검증으로 제한된다. 이 결과는 신규 source/caller/driver/schema의 작은 통합 검증에 쓸 수 있지만, 기존 DB 연속성·현 host API/UI 서비스·native OCR·현재 actual02/Phase3 수락을 직접 회복하지 않는다.

조건이 성립하지 않으면 NO_WRITER라는 실패 처분은 안전하지만, 그것만으로 현 목적에 비례하는 **실제로 준비 가능한 선택**이나 작업을 진전시키는 유한한 경로가 입증되지는 않는다. 미지정 “trusted controller/관리 owner”에게 모든 실현 조건을 넘긴 채 준비를 계속할 위험이 남는다. 별도 host가 실제로 없거나 비싸다고 이 리뷰가 판정한 것은 아니다.

**필수 수정:** PM/02가 기존 제공 자료로 검토할 한 자원·관리 방식 후보, 준비 책임자, 얻을 정확 산출물, 준비 기간/노력·비용 상한과 미확보 시 종료 처분을 고정해야 한다.03은 그 검증 결과를 소비할 기존 미완료 구현/검증 목적과 대체하지 못하는 항목을 짧게 대응시킨다. 후보 platform에서 어떤 관리 주체가 아래 격리 사실을 어떤 허용된 configuration/receipt로 생산할 수 있는지 구체화하되, 실제 관측하지 않은 지원 기능을 있다고 쓰지 않는다.

자료가 없어 이 준비를 닫을 수 없으면 B를 조건부 설계 후보로 낮추고 **현재 추천/인간 결정 준비 미완료·NO_WRITER**로 기록한다. 기한 없는 외부 입력 대기, 옛 readonly probe 재개 또는 같은 host의 새 port/ID로 자동 축소하지 않는다. 이 수정 요구 자체는 host 조사·구매·생성·계정/보안 변경을 허용하지 않는다.

## 위협모델·실분리와 실패 처분의 수락 조건

새 TCB를 신뢰하고 악의적 새 관리자/kernel/hypervisor 침해를 제외한 조건부 모델은 명시돼 있다. 옛 서버 귀속을 복원하지 않는 대신 기존 주체가 새 domain을 바꿀 수 없다는 경계를 입증해야 한다는 방향은 맞다. 향후 packet은 적어도 다음을 각각 식별해야 한다.

- endpoint: no-vNIC뿐 아니라 관리 proxy/port-forward/guest 관리 채널과 반입·반출 경로를 포함한 실제 도달·쓰기 권한.
- storage: fresh disk의 실제 parent/attach/share 경계 및 옛 PGDATA/WAL/backup/data copy를 반입하지 않는 근거.
- capability: attestation 발행 주체·독립 신뢰 root·새 principal/secret 공급 범위. old 권한자가 새 관리 plane에 접근할 수 없다는 조건을 label/서명된 자기주장만으로 대신하지 않음.
- 시도 수명: generation·freshness·단일 admission과 실제 writer 구간까지의 구성 불변 또는 revoke/containment. 한 번의 configuration snapshot만으로 뒤의 모든 실행 상태를 입증하지 않음. fake 소비자 시험은 실제 분리 attestation과 별도.

이들은 실제 격리 PASS가 아니라 향후 검증 가능한 준비의 조건이다. F2의 생산자/방법 구체화와 F1의 승인 단계 구분에서 해소해야 한다.

02 §7의 stale/tampered attestation·관리 신뢰 유실·종료 UNKNOWN·경계 변화 시 admission/capability 재사용 금지, old fallback0, 자동 VM/disk 삭제·새 VM/ID reset0 및 actual02 자동 활성화0을 유지한다. 새 fresh 검증 성공도 그 새 목적의 결과만 수락 후보이며 역사 closure/기존 DB 연속성은 **NOT_PROVEN**이다. “old 자원 보존”은 이번 작업에서 mutate/stop/delete하지 않는다는 뜻이지 옛 미확인 작업까지 정지해 byte-frozen 상태라는 뜻은 아니다.

## 다음 담당과 실시 범위

PM이 두 finding을02/03 기존 문서의 좁은 후속 delta로 정리하도록 조율한다. 필요한 것은 위 단계표와 유한한 비례성/자원 준비 판단이며, 새 조사·실행을 이번 리뷰가 배정하지 않는다. 그 delta를 검토하기 전 B 단일 정책 선택 준비를 최종 수락하지 않는다. 현재 필요한 사용자 질문은 없다.

실제 수행: 지정02/03 MD 전체 읽기·pin 확인, 원문 안의 논리·권한·효용 검토, 이 own NEW handoff 작성/재독/hash만. 원 receipt·거절 probe·D1·완료 운영구조 재감사0. runtime/host/process/DB/query/network/native/model/시험/설치/ACL/삭제/Git/push0, 제품/shared 및02/03 원본 수정0. host 존재·실분리 수행·실행 승인 관측0.

정책 준비 finding이며 제품 시험은 **NOT_RUN**. Phase3 BLOCKED/E7 UNKNOWN/actual02 NOT_AUTHORIZED와 원 guard/소진/과거 결과를 보존한다. PM의 운영구조 수락을 이 정책의 수락으로 사용하지 않는다. 최종 입력2 hash와 own 파일 whole-read/strictUTF8/조상 non-reparse/hash 확인 후 PM 제출.
