# Sidecar A — attributed research result

Captured by Parent02 for this task. Support evidence only, not Reviewer08 acceptance. Parent requested a bounded conclusion and interrupted further research for scope/time control at2026-10-02T14:00:27Z; this was not a model-policy restart or user cancellation of the parent task. The support recommendation is advisory; the final parent report explains its disposition.

**Sidecar A 완료: 현재 제약에서 실행 가능한 격리 경로는 입증하지 못했습니다.** 아래는 확보한 공식 근거에 한정한 비교입니다. 호스트 가용성·실제 격리·제품 동작은 모두 **UNKNOWN / NOT_RUN**이며, graph/loader 설계는 다른 sidecar 범위로 남깁니다.

| 후보 | 실제 읽은 공식 보장 | 실패 반례·미확인 조건 | 필요한 최소 정책 변경 |
|---|---|---|---|
| **AppContainer/LPAC** | 토큰의 사용자 권한과 AppContainer 권한의 교집합으로 접근을 결정합니다. 일반 `CreateProcess` 자식은 보통 부모의 AppContainer 토큰을 상속합니다. Native 코드에도 동일한 OS 접근 검사가 적용됩니다. | 일반 AppContainer는 일부 시스템 리소스에 기본 접근합니다. 프로필에는 별도 쓰기 가능 공간이 생기므로 “지정 clone 안에만 쓰기”와 같지 않습니다. 광범위한 capability/ACL, 권한 있는 브로커, 상속 핸들에 대한 실제 검증은 없음. | 승인된 launcher와 프로필 생성, 정확히 열거한 capability 및 새 격리 리소스의 ACL 설정, 프로필 쓰기 공간의 허용 범위 결정. 원본·공유 트리 ACL 변경은 제외해야 함. |
| **Windows Sandbox** | Microsoft hypervisor와 **별도 커널**로 호스트를 격리합니다. 공유 폴더의 `ReadOnly=true`는 컨테이너 안에서 읽기 전용을 강제합니다. | `ReadOnly` 기본값은 **false**이며, 쓰기 가능한 공유 폴더의 변경은 Sandbox 종료 후에도 남습니다. 네트워크·클립보드도 기본 활성화입니다. 자식/native 코드는 VM 안에 머물러도 노출된 writable share를 수정할 수 있습니다. 읽기 전용 공유도 기밀성·입력 불변성을 보장하지 않습니다. | 이미 사용 가능한 기능에 한해, 별도 승인된 구성·입력 staging·guest 실행 허용. 호스트 원본/공유 트리를 writable mapping하지 않고, 네트워크·클립보드·기기 redirection 제한. 결과 반출은 별도 설계·승인 필요. |
| **전용 Hyper-V VM** | 읽은 개요는 type-1 hypervisor 기반 workload isolation과 Windows guest 지원을 설명합니다. | 상세 partition 경계·drive redirection·강제 종료 문서를 확보하지 못했습니다. 공유 저장소·관리 채널을 통한 호스트 접근의 정확한 보장은 **UNKNOWN**. 현재 VM·이미지·라이선스·가용 자원도 **UNKNOWN**. | 사전 승인된 VM/이미지 및 격리 저장소를 사용하는 유한 실행 허용이 필요합니다. 신규 기능 설치·보안 설정 변경이 필요하면 이번 범위 밖입니다. |

**Restricted token 단독은 추천하지 않습니다.** 공식 문서상 권한 제거만으로 파일 경로 허용 목록이 생기지 않습니다. restricting SID와 DACL의 이중 검사가 필요하며, `WRITE_RESTRICTED`는 읽기를 제한하지 않습니다. 문서는 기본 desktop의 `SendMessage`/`PostMessage` 공격도 경고합니다. 이는 AppContainer 대체안의 간단한 실행 옵션으로 취급할 수 없습니다.

실제로 읽은 공식 문서:

- [AppContainer isolation](https://learn.microsoft.com/en-us/windows/win32/secauthz/appcontainer-isolation) — 파일·네트워크·프로세스 격리와 읽기/쓰기 차이.
- [AppContainer for legacy apps](https://learn.microsoft.com/en-us/windows/win32/secauthz/appcontainer-for-legacy-applications-) — unpackaged launcher, 프로필, 자식 토큰 상속.
- [Launch an AppContainer](https://learn.microsoft.com/en-us/windows/win32/secauthz/implementing-an-appcontainer) — LPAC, 이중 principal 접근 검사, capability, 프로필·TEMP, process attributes.
- [Restricted Tokens](https://learn.microsoft.com/en-us/windows/win32/secauthz/restricted-tokens) 및 [CreateRestrictedToken](https://learn.microsoft.com/en-us/windows/win32/api/securitybaseapi/nf-securitybaseapi-createrestrictedtoken) — 접근 검사·플래그·desktop 경고.
- [Windows Sandbox](https://learn.microsoft.com/en-us/windows/security/application-security/application-isolation/windows-sandbox/windows-sandbox-overview) — 별도 커널, 임시 VM, 에디션 제한.
- [Use and configure Windows Sandbox](https://learn.microsoft.com/en-us/windows/security/application-security/application-isolation/windows-sandbox/windows-sandbox-configure-using-wsb-file) — 공유 폴더, 기본값, 지속되는 호스트 변경, redirection·메모리 설정.
- [Hyper-V virtualization in Windows Server and Windows](https://learn.microsoft.com/en-us/virtualization/hyper-v-on-windows/about/) — 개요 수준의 hardware isolation만 확인.

확보 실패·한계:

- `.../secauthz/implement-an-appcontainer` → **404**. 이후 공식 페이지의 링크로 위 `implementing-an-appcontainer` 문서를 확보했습니다.
- `https://learn.microsoft.com/en-us/windows-server/virtualization/hyper-v/learn-more/hyper-v-architecture` → **404**.
- 후속 Bing 검색 → **사용자 중단**, 검색 결과·추가 문서 미확보.
- 추가 IAB 탭 생성 → `IAB visibility is not supported in a subagent thread`. 기존 탭에서 문서를 읽었습니다.
- 로컬 `Get-Content` 출력은 UTF-8 명시 후에도 한글이 깨져 완전한 원문 판독 증거로 사용할 수 없습니다. 사용자 제공 지침·배정문을 적용했습니다. 활성 인계 SHA256은 실제 확인했고 요청값 `3aa935f9b408b81796be8e0cdb8a4fb2991d94d2486368ee114f036a2ab851a6`와 일치했습니다.

**추천은 Windows Sandbox의 제한된 미래 qualification을 우선 검토하는 것입니다.** 공식 문서에서 호스트 경계와 read-only mapping을 가장 구체적으로 확보했습니다. 다만 이는 실행 승인이나 완성 경로 추천이 아닙니다. no-link graph/loader identity, guest 내 원본 보호, 안전한 결과 반출까지 함께 해결되어야 합니다. 전용 VM은 대안으로 유지하되 문서와 호스트 증거가 부족합니다.

향후 qualification 의무는 다음처럼 한 번으로 제한할 수 있습니다. 모두 **제안이며 실행하지 않았습니다**.

- **Owner:** 부모02가 요구사항·정책 변경을 확정하고, PM이 실행 owner를 별도 지정하며, 08은 별도 활성화 후 독립 검토.
- **Harness:** disposable fixture에 한해 parent→child→grandchild 및 native 직접 파일 접근을 수행. 지정 scratch 쓰기는 성공하고, 보호 대상 쓰기·삭제·rename과 금지된 읽기는 거부되어야 함. 브로커·상속 핸들·공유 폴더·네트워크 경로도 포함.
- **판정:** 보호 영역 접근 성공, 토큰/VM 경계 누락, 예상 밖 host channel, 증거 누락 중 하나라도 있으면 FAIL 또는 UNKNOWN으로 종료. 사후 해시 일치만으로 PASS 판정 금지.
- **제안 예산:** 후보 하나, 총 15분, probe당 30초, Sandbox 메모리 4096MB 설정, fixture 256MiB 이하, 로그 16MiB 이하. 이는 호스트 전체 자원 상한의 보장이 아님. 기존 32-handle 제한의 정의·측정·준수 가능성이 확인되지 않으면 실행하지 않음.
- **종료 순서:** 신규 probe 중지 → 신뢰된 supervisor가 격리 실행 전체 종료 → 자식/VM 종료 확인 → 원본 상태·증거 확인 → 승인된 로그만 보존. 종료 확인 실패 시 export·재시도·정리 삭제 없이 중단 보고.

파일 변경·PM 메시지·native/host probe·제품 테스트는 **없음**. `branch=null`, `commit=null`; 요청 모델 `gpt-6-astra/high`, actual `unverified`. **no-link, junction UNADOPTED, NOT_MATERIALIZED, executionGo=false, PROOF BLOCKED, 12AC NOT_RUN을 유지합니다.**

