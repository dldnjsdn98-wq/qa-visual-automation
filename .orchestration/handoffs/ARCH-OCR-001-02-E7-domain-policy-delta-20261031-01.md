# Handoff — ARCH-OCR-001/02 E7 domain 정책 통합 delta

2026-10-31 Asia/Seoul. Root C:/Dev/qa-visual-automation.
02 Architecture / 기존 ARCH-OCR-001. 원본01a06f38-6916-7d00-998d-649ed5482d43 → PM01a06f36-8c18-7e01-8783-34f726415b9b → 별도08 E7 검토.
최상/requested gpt-6.1-sol/xhigh; actual unverified. Branch/commit null/null.
**POLICY_CHOICE_READY_FOR_REVIEW / NOT_ADOPTED / NO_EXECUTION.** actual02 NOT_AUTHORIZED.

## 1. 이번 통합으로 바뀐 결정

**A(옛 container 정지·동일 domain 세대 전환)는 현재 NOT_READY다. 추천은 B 한 가지: 옛 자원을 그대로 두고, 별도 trusted controller가 관리하는 독립 host의 전용 private VM에 미래 writer domain을 만든다.**

03은 actual01 당시의 config target이127.0.0.1:5434였음을 확인했지만, 그 연결이 기록 container에 도달했다는 server identity/routing attestation은 없다고 확정했다. 따라서 기록 container를 지금 정지하더라도 actual01의 서버 작업 전체가 끝났다고 선언할 수 없다. 이 결론을 old client 종료 관측이나 새 SELECT1로 메우지 않는다.

이 delta는 기존02 퇴역안의 §1 추천, §3의 host5435 후보, §5의 old-stop 필수 진입, §6–8의 그에 의존한 eligibility/사용자 결정문을 **미채택 이전 제안으로 대체**한다. 원 파일과 hash는 역사로 보존한다. A와 B를 함께 승인받는 메뉴가 아니며, B의 선행조건으로 old stop을 요구하지 않는다. old5434의 stop/update/restart/권한 회수는 이번 선택에 없다.

B는 원 도달지를 복원하지 않고도 미래 endpoint/data/capability에 간섭할 통로를 제거하는 선택이다. **과거 작업과 새 작업의 시간상 동시 존재가 없다는 보장으로 바꾸어 말하지 않는다.** 실제 분리가 수락된 새 domain에 한하여 actual01의 과거 서버 종료 미확인 때문에 적용하던 전역 금지의 범위를 바꾸는, 명시적이고 좁은 미래 E7 정책이다. 이 범위 변경 자체를 일반 개발 승인으로 대신하지 않는다.

## 2. 읽은 입력과 사실의 한계

| 입력 | bytes / SHA256 |
| --- | --- |
| .orchestration/handoffs/BACKEND-OCR-001-03-E7-server-generation-choice-20261031-01.md |20441 /65b0957081a726d415891b5ac8329febba09e9c52d2c252918a6b98ca0bce49f |
| .orchestration/handoffs/ARCH-OCR-001-02-E7-server-retirement-choice-20261031-01.md |17334 /1be9bba1b1e01e6f36a9e055eaa627422a36b6bd8d4922d76f61497dc77949e2 |
| live AGENTS.md 현재 읽기 |38308 /c8c5e9e9ef27f19090c6e206dbcc14eaf7e0d73f111f5af30b2cb0b219c3f739 |

03 및 기존02 문서는 전체 읽기/bytes/hash 확인했다.03의 receipt·runtime 원자료를 다시 감사하지 않고03 최종 해석을 재사용한다. live AGENTS는 현 hash와 관련 tail을 읽었다. 이전02의01209977... 지침 pin은 당시 입력으로 보존하며 현 pin으로 소급 수정하지 않는다. 만료된10/30 일일 확대는 이어받지 않는다.

재사용하는03 사실: 원 outer terminal exit1, owned Python/app 종료 관측과 no_automatic_retry 소스는 있다. HTTP client_closed를 DB close로 바꾸지 않는다. DB handle 미반환, server 귀속·작업/commit 종료 및 descendant_termination은 UNKNOWN이다. 현재 다른 client/controller·volume writer 부재도 입증하지 않았다.

보존 대상으로 식별된 container는3f93f17d465f8d4ea54f31a9e49a297e7304f3173c20504da7df54e6dab7b506, nonce c85d2ff4075a401a99823b6cd657459e, DB volume qa-visual-proto-isolated-20261014_isolated_pgdata다. **이 식별이 actual01 실제 서버 귀속의 증거라는 뜻은 아니다.** B는 이 container를 제어할 권한을 필요로 하지 않는다.

## 3. B의 구체 topology와 경계

선택할 한 topology는 **현재 프로젝트 host와 다른 관리 host에 있는 전용 VM, guest vNIC 없음, DB·03/05 실행기 모두 guest 내부**다. VM/host 존재·가용성은 현재 관측하지 않았다. 아래는 review할 설계이며 배치·생성 완료 주장이 아니다.

| 영역 | 고정할 정책 |
| --- | --- |
| 관리 영역 | 기존 프로젝트 사용자·Docker daemon·DB 계정과 관리 권한을 공유하지 않는 별도 trusted host/controller. 기존 host의 Docker 권한으로 VM/그 storage/secret을 제어할 수 없어야 함 |
| 실행 영역 | 새 전용 VM의 fresh guest OS와 private writable disk. 같은 기존 host의 container/새port로 대체하지 않음. VM label은 식별용이며 보안 증거가 아님 |
| endpoint | guest 내부127.0.0.1:5432만. host port5435/5434 publication, bridged/NAT/vNIC, old network 연결, tunnel/port-forward/proxy/자동fallback 없음 |
| storage | VM 전용 새 virtual disk/DB data. old PGDATA/WAL/tablespace/volume/hostfolder·SMB/NFS/cloud sync/공유 writable backup 경로를 mount·clone·copy하지 않음 |
| code/image 입력 | trusted controller가 검토된 고정 image와 secret 없는 source bundle만 제한된 읽기 전용 매체/관리 경로로 반입. source/image digest를 receipt에 결합. old DB dump/실제 QA data/credential/환경 파일 반입 금지 |
| capability | 새 관리 principal과 새 guest 실행 principal, guest DB 전용 role/secret. old OS user DPAPI/기존 password/기존 secret-provider 접근권을 상속하지 않음. secret은 guest의 단일 승인 실행 범위에만 공급 |
| caller 경로 |03 API/DB driver와05 실제 caller/worker가 이 VM 내부에서만 새 DB를 사용. oldhost API나 기존03/05 상주 process가 guest DB에 직접 접속하지 않음 |
| 출력 경로 | trusted controller가 종료 증거와 bounded secret-free 결과만 export. DB directory·비밀·임의 host 명령을 반환하지 않음. 새 공유 writable 저장소를 만들지 않음 |

독립 host를 선택한 이유는 현재 자료가 기존 host 사용자/Docker 관리자·잔존 client의 능력을 제한하지 못하기 때문이다. 기존 host와 VM 관리 권한을 공유한 채 가짜 관리 principal명만 붙이는 대체는 불허한다. 새 host/VM 확보가 불가능하면 B는 실행 불가/NO_WRITER이며 같은host 새ID로 자동 축소하지 않는다.

B는 기존5434·5433·storage/local을 변경하지 않는다. 옛 자원을 “보존”한다는 것은 우리 작업에서 mutate/delete/stop하지 않는다는 뜻이다. 미확인 옛 작업이 옛 데이터를 계속 바꿀 가능성까지 없애거나 byte-frozen snapshot을 확보했다는 뜻은 아니다.

## 4. trusted controller 위협모델과 독립 분리 논리

**신뢰하는 기반:** 새 관리 host/하이퍼바이저/guest kernel, 명시된 운영 controller와 그 관리 principal, 검토된 image와 source 전달 경로. 그 관리자가 악의적으로 경계를 해제하거나 kernel/hypervisor가 탈취된 경우까지 격리했다고 주장하지 않는다.

**경계 밖으로 두는 주체:** actual01의 미확인 DB server 작업·commit 결과, 옛 domain에 남았을 수 있는 client/descendant/retry, 기존 프로젝트 사용자·Docker/DB 계정, 기존5434 endpoint를 사용하는 다른 process. 이들이 새 domain의 controller credential·management 권한·disk·매체 쓰기권을 가져서는 안 된다. 해당 권한을 가진 잔존 process를 “trusted controller”로 이름만 바꿔 허용하지 않는다.

필요한 세 가지 분리 증명:

1. **endpoint 분리:** 실제 옛 서버가 어디였든 guest DB에는 기존 host/old DB endpoint에서 들어오는 network 또는 관리 proxy가 없다. guest vNIC/host publication 부재와 management route의 독립 권한을 controller가 실제 configuration으로 attest한다. loopback 문자열/port 번호만 비교하지 않는다.
2. **storage 분리:** 새 writable DB/guest disk는 옛 서버와 attach·공유·복제된 자원이 아니다. 새 storage의 실식별자/parent chain/mount와 old resource share 부재를 신뢰하는 관리 영역에서 확인한다. 경로명·새volume label 하나로 대신하지 않는다.
3. **capability 분리:** old principal·credential·secret-provider 권한으로 새 controller/guest job/DB secret에 접근할 수 없다. 새 principal/secret 발급·배포/접근 경계와 trusted controller의 배타 admission을 실제로 확인한다. 다른 승인되지 않은 guest process/VM 관리자가 권한을 받으면 분리가 깨진 것으로 취급한다.

원 실제 서버를 찾아 정지했다는 증명은 이 논리에 필요하지 않다. 대신 “옛 실행이 가진 어떤 기존 접속·저장·관리 능력도 새 domain을 바꿀 수 없음”이 필요하다. 미확인 옛 대상이 새 관리 영역의 권한도 갖는지 배제하지 못하면 B 역시 통과하지 못한다. 고정 image/신규 storage는 과거에 존재하지 않은 data 영역을 만들고, 통로 없는 topology와 독립 능력 부여가 그 영역을 지킨다. 세대 nonce/문서 lock은 그 사실의 대체물이 아니다.

별도 host를 쓰므로 기존 host의 CPU/I/O 경쟁을 경계 증거로 끌고 오지 않는다. 새 관리 host의 용량/guest quota·disk budget은 운영 계획에 고정하고, 그 host의 다른 workload까지 무한 자원 가용성을 보장하지 않는다. 자원 부족/증거 소실도 아래 fail-closed 처분을 따른다. 외부 시스템 쓰기는 허용하지 않으므로 old/new domain이 동일 외부 서비스를 변경하는 간접 경쟁도 만들지 않는다.

## 5. 정확한 정책 delta와 허용 한계

원 E7/guard는 그대로다. 새로운 명시 정책은 다음 경우에 한한다:

**사용자가 B의 domain 한정 eligibility를 채택하고, 위 endpoint+storage+capability 분리가 trusted controller의 세대 결합 attestation으로 실제 입증되어08/PM이 수락한 새 domain에만 미래 통합 검증 진입을 허용할 수 있다.**

actual01 DBclosure/work UNKNOWN 및 descendant UNKNOWN은 CLOSED로 바꾸지 않는다. 이 예외는 actual01에 연관된 잔여 작업이 옛 domain에 남아 있을 가능성의 **새 domain에 대한 비간섭**을 조건으로 한다. 다른 known active 실행의 소유 종료, 새 domain 내부 단일 writer·직렬화, 새 시도의 종료·횟수·증거 조건까지 면제하지 않는다. host 관리 권한 불명을 격리로 덮지 않는다.

별도 실행 목적은 새 fresh DB의 실제 caller→API/driver→DB 연결과 승인된 새 schema/fixture의 작동 검증이다. 옛 live DB 연속성, 옛 data 복구/정합, actual01 closure, 실제 OCR 전체 제품 수락이나 전체 Phase3 PASS를 대신하지 않는다. 새 목적을 옛 actual02/O17의 기존 권한으로 실행시키지 않는다.

원 receipt/check.ps1 49행 NO_SAFE_REMAINING_ATTEMPT/guard/소진 권한은 수정·우회·재발급하지 않는다. 새 정책의 명시적 권한과 실분리 receipt가 없는 경우, 같은 새 실행ID라도 NO_WRITER다. 새 계약/게이트를 만들 때 그 근거·목적·target을 드러내야 하며 기존 guard가 supplemental evidence를 받는다고 가정하지 않는다.

## 6. 필요한 권한과 사용자 영향 — 한 결정에 포함할 내용

이 단계에서는 정책을08이 판단할 수 있게 완성한다. 실행 승인 요청은 아래 정확 자원 tuple·제어 구현이 review된 뒤 마지막 단계다. 지금 일반적 “허가 필요” 질문을 보내거나 승인 대기를 새로 등록하지 않는다.

| 권한/영향 | 포함 범위와 제외 |
| --- | --- |
| 실제 정책 선택 | 역사 UNKNOWN을 보존하고, 새 분리 domain만에 한해 actual01 잔여 작업과 시간상 병존할 수 있음을 허용. 전역 무중첩이 입증됐다고 주장하지 않음 |
| 자원 권한 | 지정될 별도 관리 host의 운영 owner가 전용 VM1대/private disk/반입매체/정확 guest 자원을 제공·관리할 권한. 계정·보안/network/secret provision이 필요하면 대상 principal/설정 delta를 packet에 열거해 별도 exact 승인에 포함. 현재 생성 권한 없음 |
| 제외 | 기존 project host의 ACL/보안 변경, 다른 사용자 권한 회수·process 종료, old DB/Docker stop/start/query, 기존 데이터 이동/초기화, 인터넷 서비스·원격prod배포·git push, 자동 Hyper-V/도구 설치·구매 |
| 새 데이터/서비스 | fresh schema/명시 synthetic fixture만 준비. 기존5434 DB를 계속 제공하거나 데이터를 옮기지 않음. 새 VM에 network가 없어 기존 API/UI 연속 서비스·외부업로드/서비스 통합은 검증하지 못함 |
| 비용/운영 | 별도 host/VM 수용량·guest image 준비/수동 trusted 반입·결과 회수·실행 소유 관리가 필요. 예산/기간은 exact packet에서 상한을 고정하며 현재 자원 존재·무료 이용·기존 설치를 가정하지 않음 |
| 보존/종료 | old 자원 무변경. 새 domain도 실행 종료 후 증거·데이터 보존을 기본값으로 하고 자동 VM/disk 삭제 없음. exact 정책 밖 종료·재시작·폐기는 별도 결정 |

최종 사용자 결정문 초안은 하나다:

> actual01의 과거 DB/descendant 종료 UNKNOWN을 그대로 두고, 옛 접속·storage·관리 권한과 실제 분리된 별도 관리 host의 전용 private VM에서만 미래 통합 검증을 진행하는 B 정책을 선택한다. old container 정지로 과거 작업 종료를 선언하지 않는다. guest 내부 DB/03·05 실행과 fresh synthetic data에 범위를 제한하고, 독립08 검토 및 PM 수락된 분리·실행 증거와 정확 자원/권한 packet이 갖춰진 경우에만 해당 새 목적의 실행을 별도 활성화한다. 기존 DB/데이터/권한을 변경하거나 actual02를 자동 실행하지 않으며 분리를 입증하지 못하면 NO_WRITER로 둔다.

이는 구체적인 서비스 연속성 제한과 추가 관리 domain 비용을 포함한 선택이다. 별도 host를 제공할 수 없거나 이 영향 범위를 선택하지 않는 경우의 처분도 NO_WRITER로 확정한다. 다른ID/probe/더 넓은 위험 수용을 자동 대안으로 제시하지 않는다.

## 7. 성공·실패·UNKNOWN별 미래 writer 처분

| 분기 | 처분 |
| --- | --- |
| B 미채택, 관리 owner/권한 부적합, old principal이 새 control plane에 도달 가능 | 새 provisioning/DB접촉/writer0. 현재 E7 유지. 같은host 새port로 대체0 |
| topology/storage/capability attestation 불일치·서명/출처/세대 stale·증거저장 실패 | capability를 발급/노출하지 않음. 새 client/DB contact0. 이미 만든 자원은 보존·격리, 자동삭제/재생성0 |
| B 정책 채택 + 분리 증거 수락, caller/source/driver 또는 exact grant 미준비 | future domain E7 조건만 충족. writer0. 내부 코드/검증 packet의 정확 준비 단계로 진행 |
| 분리·source·실행 검토/사용자 exact 권한/PM 단일 활성화 모두 충족 | 해당 VM generation의 bounded real 검증1개만 시작 가능. old attempt2/actual02 권한을 대신 쓰지 않음 |
| 새 실제 검증 성공 + native/DB/owned-child 종료·증거 모두 positive | 새 목적 결과만 수락 후보. 다음 writer도 별도 정확 범위 승인 및 같은 domain의 직렬화. 역사 UNKNOWN은 유지 |
| 새 client/DB/control 실행 FAIL/종료 UNKNOWN, controller 유실·경계변경·외부연결 발견 | 새 admission/capability 재사용 닫음. 후속 writer/contact0, 해당 실행의 원 owned 종료/격리 계약 적용. old target fallback·새 VM/ID 발급으로 초기화0 |
| 관리 기반 신뢰/용량/권한이 확보되지 않음 | B 실행 부적격/최종 NO_WRITER. read-only 관측 재개로 되돌리지 않음 |

새 VM을 만들었다는 사실만으로 표의 성공 분기를 만족하지 않는다. 실제 실행 실패 후 다른 새 domain을 자동 생성하는 것은 이 정책 밖이다.

## 8. 실행 전에 내부 준비할 구체 구현

**지금 활성화된 구현은 없다.**08 정책 검토 후 PM이 소유권과 정확 파일 claim을 정해 다음 작은 단위로 배정할 수 있는 범위다. 기존 완료 helper/fake를 무의미하게 재구현하지 않는다.

1. **controller/attestation producer**: 관리 owner가 고정 host identity/management principal, VM instance+boot generation, parent 없는 새 disk identity/반입image digest, vNIC·port·공유mount 부재, secret provisioning scope, single admission lease를 포함한 secret-free receipt를 생산한다. VM name/nonce만 서명하는 구현은 부적합하다. 구체 hypervisor API/서명·신뢰전달·실행 소유 방법은 이 producer의 exact source packet에서 고정하며 현재 지원 기능이라고 주장하지 않는다.
2. **03 future target gate**: 신뢰 출처·세대·만료/재사용·target 경계를 검증하고 guest loopback/새 DBrole·DBname/새 secret-reference만 허용하는 descriptor를 소비한다. oldhost environment/DSN/credential fallback과 임의 원격 endpoint override를 막는다. original guard를 수정하지 않고 선택된 미래 정책의 명시 권한을 확인한다.
3. **03/05 real caller/driver capsule**: 두 실행을 같은 guest 내부 owned scope로 묶고, 검토된 source/image/driver·finite SQL/행·출력 상한·timeout/close/전체 deadline·DB不확실성 처분을 연결한다. general command runner나 새 외부서비스 호출을 추가하지 않는다. fresh schema/fixture는 별도 exact 새 자원 명령만.
4. **owned execution/evidence**: 단일 활성화, process handle/creation token 또는 동등한 신뢰 수명 binding, child/outer 종료·stream drain, DBclose와 서버작업 한계의 구분, revoke/FAIL/UNKNOWN 후 다음 admission 금지를 구현한다. 자동 power-off/SIGKILL로 성공 종료를 만들지 않는다.
5. **최소 source 검증**: stale/tampered receipt·old secret/DSN fallback·다른 disk/network·중복 admission·종료 UNKNOWN을 fail-closed하는 관련 짧은 시험. fake는 소비 로직만 입증하고 실제 VM/network/storage/capability 분리의 attestation을 대신하지 않는다.

이후 exact 실행 packet에는 host/VM/disk 실ID·새 principal/secret reference·image/source digest·namespace/endpoint·필요 권한·명령/횟수/상한·출력 경로·성공/실패/UNKNOWN containment를 모두 고정한다. 현재 generic missing input 질문을 되풀이하는 것이 아니라 **어떤 정책/구현이 검토돼야 하는지**를 위처럼 닫아 제안한 상태다. 해당 입력을 아직 확보하지 않았으므로 실행은 NOT_READY다.

## 9. 범위·최종 상태·다음 owner

이번 변경은 이 own NEW delta 하나. 기존02 원안·03 최종·원 receipt/guard·공유 master/config/제품 소스는 수정하지 않았다. 실제 수행은 named MD 전체 읽기·bytes/hash, live 지침 tail/hash, 이 delta 작성·whole-read/hash뿐이다.

Docker/DB/query/stop/start/runtime/native/host/process/secret 읽기/계정·network·ACL 변경/설치/삭제/테스트/typecheck/build/commit/push: **NOT_RUN /0건**. 환경·자원·trusted controller가 현재 존재/적격하다는 관측도0. 운영구조08 수락은 이 E7 정책의 수락으로 사용하지 않는다.

정책 실질 선택: **B 단일 추천, A 현재 NOT_READY.** 정책 검토 가능성과 실행 준비 완료는 다르다. actual01 CONSUMED/readiness FAIL/DBclosure UNKNOWN/descendant UNKNOWN, actual02 NOT_AUTHORIZED, Phase3 BLOCKED 및 기존 소진 이력은 불변이다. Next PM:03(65b095...)와 이 delta를 결합해08에 별도 E7 검토 배정. 전달 성공·정책 수락·정확 권한 승인·source 착수·분리 이행·writer 결과를 구분한다.

