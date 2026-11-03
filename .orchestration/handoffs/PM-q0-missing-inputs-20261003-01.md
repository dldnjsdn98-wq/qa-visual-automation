# PM01 지원 — Q0 입력 수집 / 결정 준비물

2026-10-03 KST. 난이도 중: 명명된 입력 추출 및 사용자 선택 명료화. Requested `gpt-6.1-sol/medium`; actual `unverified`(적용 증거 없음).

**현재 실제 Q0: NOT_RUN / NO_GO_CURRENT_ADMISSION.** D1-D5는 이미 조건부 방향 채택되어 재질문하지 않습니다. 08 최종 접수와 현재 모델 정책 수정은 부모 담당입니다. 이 양식은 독립 review나 승인 결과가 아닙니다.

사용자께서는 아래 빈칸에 **이미 보유한 입력·보증자료의 정확한 값과 문서 위치**만 제공해 주세요. 각 항목은 `제공 / 보유하나 미제출 / 보유 여부 미확인 / 보유하지 않음` 중 상태를 함께 적어 주세요. 미제공은 자원·자료 부재를 뜻하지 않습니다.

| 필요한 입력 | 사용자 기입란 |
| --- | --- |
| 지정 host | 단일 host 식별자: ___ / 해당 실행 대상과의 결합을 보증하는 기존 자료·소유자: ___ |
| expected OS / hypervisor version | 기대 OS 제품·에디션·정확한 버전/build·아키텍처: ___ / hypervisor 제품·정확한 버전·management API·명시 서비스명 및 기대 상태: ___ / 기대값의 권위 출처: ___ |
| target mode | 새 guest 계획 또는 단일 기존 stopped guest: ___ / 기존 guest이면 정확한 VM ID와 기존 stopped 상태 자료: ___ |
| image / provenance / license | 단일 image 절대경로·크기·기존 SHA256·형식·OS/아키텍처: ___ / 출처·무결성·불변성 보증자료: ___ / 라이선스 권한 문서·발행자·사용 범위·유효기간: ___ (키·비밀정보 제외) |
| 단일 infrastructure / evidence root | 승인할 단일 절대경로: ___ / 소유 권위·기존 접근 및 root/parent 결합 자료: ___ / 그 아래 정확한 새 evidence 파일 경로: ___ (repository 경로로 대체 추정하지 않음) |
| 명시 configuration 입력 | 기존 manifest 경로·hash·기대값 출처: ___ / host project·store·userdata mapping, network·clipboard·drive·device·socket·broker 노출, stopped evidence disk 보존과 채택된 자원 tuple의 명시 값: ___ / 기존 guest의 각 필드 effective config 자료·시각·provider version: ___ |

새 guest 계획에서는 effective config가 `NOT_CREATED_UNOBSERVED`입니다. 이를 모든 채널 비활성 또는 전체 precheck PASS로 기입하지 마세요.

이미 검토된 다음 자료가 **있는지와 정확한 문서 위치·기존 pin·검토 주체·적용 버전/범위**도 적어 주세요. 새 검증이나 자료 생성 요청은 아닙니다.

- driver/runtime/supervisor: ___ / 정확한 바이너리·load closure·argv/environment·서명/출처 및 시작 전 불변 결합 자료: ___
- **32 whole-domain hard bound** certificate: ___ / bootstrap·launcher/controller·supervisor·runtime·worker·provider와 참여하는 기존 프로세스, cleanup까지 포함하여 모든 순간 handle 33을 예방한다는 기존 보증: ___
- **30s 전체 lifecycle / 64MiB / 총 1MiB evidence** certificate: ___ / 시간·메모리의 적용 domain/의미, provider 포함 여부, positive stop, 완전한 오류·종료 evidence의 상한 및 동일 driver 버전 적용을 다루는 기존 독립 검토: ___

64MiB aggregate committed-memory 해석의 승인 여부는 부모의 08 접수에서 확인할 사항이며 이 양식으로 채택하지 않습니다. sampled monitoring과 사후 abort는 strict hard bound를 충족하는 보증으로 기입할 수 없습니다.

**추천:** 현재 정책과 실행 중단을 유지하고 이미 보유한 자료만 제출합니다. 적격 자료가 없으면 실행 중단을 유지합니다. 별도 execution grant나 문서 승인만으로 driver·bootstrap·whole-domain 자원 제약을 닫을 수 없습니다. monitoring/abort 예외를 원한다면 strict 규칙을 대체할 정확한 범위, 제외/shared domain, sampling overshoot 및 종료 위험을 명시한 **사용자의 별도 명시적 완화 결정**이 필요합니다. 부모가 대신 승인하지 않으며, 여기서는 근거 없는 대체 수치나 완화를 제안하지 않습니다. host 검색/probe, 새 specification loop 또는 후속 단계 자동 활성화는 없습니다.

작업 기록: 지정 AGENTS.md와 두 handoff 읽기 exit 0. 최초 report 전체 출력은 요청한 §1/§8 읽기 범위를 초과했고 출력도 잘렸습니다. 이후 동일 report §1/§8만 추출한 읽기 exit 0; 양식 근거는 해당 절과 지정 handoff입니다. 타 파일 읽기·해시 검사·실질 독립 review 없음. 쓰기 대상은 이 NEW 파일 하나뿐입니다.

**NOT_RUN:** 실제 Q0, 제품 테스트, host 검색/probe, driver/runtime/API/native 실행, 자료 보증 재검증, 새 spec loop, 네트워크, 채팅/메시지, ACL 변경 및 후속 단계 실행. 문서 읽기·작성은 이 NOT_RUN 상태를 변경하지 않습니다.
