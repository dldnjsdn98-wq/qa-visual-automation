# Handoff — ARCH-OCR-001/02 E7 F1·F2 correction

2026-10-31 Asia/Seoul. Root C:/Dev/qa-visual-automation.
02 Architecture / 기존 ARCH-OCR-001 / 원본01a06f38-6916-7d00-998d-649ed5482d43 → PM01a06f36-8c18-7e01-8783-34f726415b9b →08 한정 재검토.
상/requested gpt-6.1-sol/high; actual unverified. Branch/commit null/null.
**F1·F2 수정 제출 / B 조건부 설계 후보 / 현재 추천·인간 결정 준비 미완료 / NO_WRITER.**

## 1. 적용 범위와 최종 처분

이번은08 CHANGES_REQUESTED의 F1/F2만 고친 own NEW delta다. 별도 host를 찾거나 플랫폼·제공 owner·비용을 새로 가정하지 않는다.

B를 현재 단일 추천 또는 다음 인간 결정에 바로 올릴 수 있는 완성 선택이라고 한 기존02의 상태를 철회한다. **B는 지원 자료가 없는 조건부 설계 후보**로 보존한다. A NOT_READY, B 실행 NOT_READY, actual02 NOT_AUTHORIZED다. 이번 준비는 이 correction과08 재검토 인계에서 한정 종료하며, 무기한 외부 담당자 입력 대기나 계속 진행 중인 자원 준비 작업으로 남기지 않는다.

이 delta는 기존02 domain안의 추천/인간 결정 준비 상태(§1·§6·§9)와 모호했던 승인 순서(§6–8)에 우선한다. 원안·03 최종·08 검토 원문은 수정하지 않는다. endpoint/storage/capability의 조건부 비간섭 논리와 trusted controller 위협모델은 설계 조건으로만 보존하며 현재 이행/PASS로 올리지 않는다. 운영구조08 수락은 E7 정책 수락이 아니다.

## 2. 고정 입력

| 입력(.orchestration/handoffs/ 기준) | bytes / SHA256 / 읽기 |
| --- | --- |
| REVIEW-E7-domain-policy-20261031-01.md |10190 /fb752610d9da3bbcea236a0724c2ee893342a5c6c8cf8359e9fcb086e3b6988b /이번 whole-read, PM pin 일치 |
| ARCH-OCR-001-02-E7-domain-policy-delta-20261031-01.md |19744 /8fee8f626632cf8f43693c1e497e188c3b2d1c2f8ce409fffc8d9663a3100c1d /이번 whole-read |
| BACKEND-OCR-001-03-E7-server-generation-choice-20261031-01.md |20441 /65b0957081a726d415891b5ac8329febba09e9c52d2c252918a6b98ca0bce49f /앞선 whole-read 재사용, 이번 hash 일치 확인 |

live AGENTS 현재 hash c8c5e9e9ef27f19090c6e206dbcc14eaf7e0d73f111f5af30b2cb0b219c3f739 유지.03 원 receipt 재감사·새 조사·새03 배정은 필요하지 않다.

## 3. F1 수정 — packet·owner·권한·실패 전이표

아래는 향후 자료가 실제 생겼을 때 적용할 **순서 규칙**이다. 현재는 S0에서 준비한정 종료이며 뒤 단계를 활성화하지 않는다.

| 단계 / 산출물 | owner와 허용 권한 | 다음 단계 성공 조건 / 실패·UNKNOWN 처분 |
| --- | --- | --- |
| **S0 내부 정책·제공 가능성/비용 준비**: 이용 가능한 한 자원·관리 방식의 근거, 준비 책임자, 효용, 기간·노력·비용 상한 및 prospective 계획 | PM 조율/02 정책. 기존 제공 자료의 문서 준비만. 관리 owner는 문서에 실명·권한 근거가 있어야 하며 현재 미확정. host 조사/생성/계정 변경 권한 없음 | 근거로 계획을 닫을 수 있을 때만 S1 검토 가능. 현재 자료가 없으므로 **조건부 후보로 낮추고 이번 준비 종료**, provisioning0/writer0. 외부 담당자가 존재한다고 채워 넣지 않음 |
| **S1 생성 전 정책·prospective provisioning 검토 및 필요한 인간 결정**: 자원 제공 근거에 결합한 정책 범위, planned 자원 사양/제약, 생성·구성할 정확 행위·권한, 비용/기한 상한·실패 처리 | PM/02가 packet 작성,08 독립 검토. 실제 자원 owner의 제공·관리 권한과 사용자의 실질 정책 선택/자원 생성·보안·secret 설정 권한을 각각 명시적으로 기록 | **POLICY_ACCEPTED만으로 생성 권한 없음. PROVISION_AUTHORIZED가 별도로 명시돼야 S2 가능.** 한 결정에 함께 담더라도 두 효과를 독립 표기. 정책만 선택/생성 범위 미승인/기간·비용 부적합이면 mutation0/writer0 |
| **S2 승인 범위의 provisioning와 실제 식별 결합**: 승인된 VM/disk/관리 설정 생성·제공 후 actual IDs, configuration/신뢰 root·세대 attestation, planned→actual 매핑 | S1에 명시된 실재 자원 owner/controller만 exact provisioning 수행. PM 단일 조율. 생성·설정 허가는 앱 caller/DB writer 실행 허가가 아님. DB 초기 schema/fixture·SQL/실제 caller는 이 권한으로 실행하지 않음 | 실제 ID·구성이 planned 제약/권한 범위와 일치하고 증거가 있어야 S3 검토. 실패·부분생성·불일치·증거 UNKNOWN이면 보존/격리·생성재시도/자동삭제/다른ID 대체0, DBcontact/writer0 |
| **S3 생성 후 분리·source 독립 검토와 writer packet 준비**: actual endpoint/storage/capability·관리/반입출 경계·freshness/세대/불변 유지 또는 revoke, caller/driver/source qualification 및 exact writer 명령·횟수·종료·증거 | 자원 owner가 실제 분리 증거 생산,03/05는 PM의 별도 source claim 내 준비만,02 정책 binding/08 독립 검토/PM 이행 수락. 현재 source claim 없음. fake는 소비자 검사만 입증 | 분리/source 검토 수락과 정확 실행 packet·유효 권한이 모두 있어야 S4 활성화 검토. actual tuple 누락/stale/경계 변경/필수 source 미충족이면 writer0. S1 생성 권한을 writer 권한으로 확대하지 않음 |
| **S4 미래 writer 별도 정확 활성화·수행·종료**: 승인된 새 목적/actual generation에 bound된 한 실행 결과 | 적용되는 기록된 인간 권한과08 검토를 충족한 뒤 PM이03/05 단일 owned 실행을 정확 활성화. DB 서비스 초기 준비/새 schema/fixture를 포함한다면 각 행위를 이 packet에 명시. actual02 기존 권한 대체0 | 성공도 새 fresh 검증 결과만 수락 후보. FAIL/종료 UNKNOWN/분리 유실이면 admission·capability 재사용 닫음, 후속 contact/writer0, 원 owned 종료/격리 계약 적용. old fallback·새 VM/ID reset0 |

S1은 생성 **전에** 판단할 수 있어야 한다. 미래 VM/disk의 실제 ID나 생성 후 attestation을 S1의 선행조건으로 요구하지 않는다. S2의 권한이 있어야 생성 후 값을 얻을 수 있고, S3/S4는 그 실제 값 없이는 writer를 허용하지 않는다. 이 구분으로 생성 승인과 실제 분리 입증의 순환을 없앤다.

이미 제공된 VM을 쓰는 경우도 동일하다. S1에서 제공자·관리 권한/사용·설정 변경 범위를 확인하고, S2에서 해당 실ID와 현재 권한·구성을 결합한다. “이미 있음”만으로 S1/S3를 생략하지 않는다.

### planned / actual 식별의 구분

- **생성 전 prospective 계획**: 계획 문서 ID, 제공 가능한 기존 host의 근거/관리 owner, platform과 생성 방법, 자원 spec·quota·경로 제약, guest 내부 endpoint 제약, vNIC/공유disk/관리proxy 금지 조건, 새 principal/secret-reference 발급 계획, 명령·횟수·비용·기한 상한. 아직 생성되지 않은 VM/disk의 actual ID와 attestation은 **UNASSIGNED/NOT_PRODUCED**로 명시한다. 계획 ID는 실분리·권한 증거가 아니다.
- **생성 후 실제 binding**: trusted controller가 반환한 host/VM/disk instance·boot generation·실제 구성/parent·attach·share·관리 도달 경계와 attestation 출처/신뢰 root·freshness. planned 제약과의 대응 및 생성 권한 기록에 연결한다. fake ID로 칸을 채우지 않는다.
- **writer binding**: 수락된 actual tuple과 실행 시점까지 유지된 경계 또는 revoke/containment, exact source/image/caller/driver·role/DB/secret-reference·실행/종료 계약에 결합한다. snapshot 한 번/서명된 자기주장만으로 이후 전체 실행의 분리를 주장하지 않는다.

정책 채택·자원 생성·writer 수행은 서로 다른 권한이다. 현재 어느 권한도 새로 발급·활성화하지 않았다.

## 4. F2 수정 — 후보로 낮추고 이번 준비를 유한 종료

제공 자료에는 별도 host/실재 관리 owner/지원 platform·attestation 방법/용량·비용·기간 상한을 뒷받침하는 증거가 없다. 존재하지 않는 후보명·owner·플랫폼 기능·금액·소요일을 발명하지 않는다. 따라서 **B를 현재 추천으로 정당화하거나 인간에게 결정 가능한 provisioning 계획으로 제시할 준비는 미완료**다.

이번 배정의 상한은 **F1/F2 문서 보완 한 사이클과 이 correction 하나 제출**이다. 추가 자원 준비·외부 조사·owner 접촉·생성/구매/배정은0이다. 대기 중 provider 작업·deadline·예산 승인이 있다고 기록하지 않는다. 이 종료는 E7 해결이나 B 폐기/실현 불가 판정이 아니라 **현재 증거로 가능한 준비 범위의 종료**다.

다음 사항을 포함한 **새 검증 가능한 제공 자료**가 실제 들어온 경우에만 PM이 한정 재개를 판단한다:

1. 하나의 자원·관리 방식 후보에 대한 실재 제공자/owner와 제공·관리 권한 근거, 지원 platform/정확 관리 방법 및 사용 가능한 구성/receipt 근거.
2. endpoint와 관리proxy/반입출 경로, fresh storage parent/attach/share, 독립 principal/secret 공급·신뢰 root, 세대/단일 admission/실행 중 유지·revoke를 **누가 어떤 방법으로** 증빙할 수 있는지.
3. 얻을 fresh 통합 산출물, 준비 책임자, 기간/노력/비용의 유한 상한·제공 기간·상한 초과/미확보 시 종료 처분. 무료·즉시 이용을 가정하지 않음.
4. 이 자료로 생성 **전** S1 계획과 인간 결정 범위를 완성할 수 있다는 대응. 새 VM/disk actual ID를 미리 가져오라는 요구가 아님.

자료 도착 자체는 host 조사·생성/계정·network·secret 변경/실행 권한이 아니다. PM이 새로운 근거와 정확 잔여 범위를 확인해 재개할 때만 다음 문서 준비를 한다. 새 자료 없이 같은 B 설계/비용 공란 보고를 반복하거나, 옛 read-only probe/같은host 새port·ID로 축소하지 않는다. 무기한 “외부 이관 중” 상태나 현재 WAIT_USER를 만들지 않는다.

## 5. 03 효용 대응 — 기존 최종으로 충분

03 최종 §3의 B 효과와 제한을 그대로 소비할 수 있으므로 새03 감사/효용 delta는 요청하지 않는다.

| 새 domain에서 향후 얻을 수 있는 결과 | 소비할 목적 / 대체하지 못하는 것 |
| --- | --- |
| fresh synthetic DB의 실제 caller→API/driver 연결 및 새 schema/fixture 작동 결과 | 미완료 real caller/driver/schema 통합 검증의 한정 근거. source/mock 성공만으로 얻지 못한 실제 연결 결과일 수 있으나 현재 NOT_RUN |
| 동일 새 domain의 종료·분리 receipt | 그 새 시도의 수명/다음 admission 판단 입력. actual01의 서버 귀속·DBclosure/descendant 종료를 복원하지 않음 |
| 얻지 못하는 결과 | old DB continuity·옛 data 복구/정합은 **NOT_PROVEN**. 현 host API/UI 연속 서비스, native OCR 전체·actual02/Phase3 수락도 대신하지 않음 |

효용은 존재 가능한 한정 검증 목적이며, 지원 자료 없는 별도 host의 비용 비례성까지 입증하지 않는다. 이 이유로 F2의 후보 하향 처분을 유지한다. 진행 중 Desktop이나 다른 작업의 중단/재배정 요청0이다.

## 6. 불변·실시 범위·재검토 요청

actual01 CONSUMED/readiness FAIL/DBclosure·work·descendant UNKNOWN, 원 check49/receipt/guard·소진 권한, actual02 NOT_AUTHORIZED, Phase3 BLOCKED는 불변이다. 기록 container stop으로 actual01 전체 작업 종료를 선언하지 않는다. trusted controller/격리 조건은 가정/미이행 상태이며 실제 PASS0이다.

실제 수행: 지정08/02 전체 MD 읽기·pin 확인, 기존03 whole-read 재사용/hash 확인, 이 own NEW correction 작성/whole-read/hash만. 원본/제품/공유 파일 수정0. Docker/DB/query/stop/start/runtime/host/network/secret/설치/ACL/삭제/시험/commit/push0, 전부 NOT_RUN.

02는 F1의 승인 단계 순환을 분리하고 F2의 허용된 후보 하향·준비한정 종료 처분을 적용했다. **수정 충족 여부는08 한정 재검토 대상이며 자체 ACCEPTED 주장은 하지 않는다.** PM이 이 correction을08에 연결한 뒤 이번 준비를 닫는다. 현재 추천/인간 결정 준비 미완료·NO_WRITER이며, 자료 없는 provider나 실행 승인 대기를 새로 만들지 않는다.

