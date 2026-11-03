# Q0 specification support — bootstrap-notes.md

Attributed support evidence, not independent Reviewer08 acceptance. Requested gpt-6-astra/high at2026-10-02T14:48:09Z; difficulty high; actual unverified. No support file writes or host diagnostics. Parent02 owns final interpretation and specified budget choices.

**Sidecar B 완료: 현재 Q0 bootstrap은 `NO_GO / NOT_ESTABLISHED`입니다.** 확인한 Windows API는 **전체 책임 범위의 32 live handles를 실행 전부터 강제하는 수단을 제공한다는 근거가 없습니다.** 승인된 driver·supervisor의 사전 보증도 제공되지 않았으므로, Q0를 먼저 실행하여 이 사전조건을 확인하는 방식은 허용할 수 없습니다.

난이도 high, 요청 `gpt-6-astra/high`, actual `unverified`. D1–D5의 조건부 채택은 유지합니다.

**직접 읽은 공식 근거 — 총 5개**

| 출처 | 확인한 보장 | Q0에 적용할 한계 |
|---|---|---|
| [Job Objects](https://learn.microsoft.com/en-us/windows/win32/procthread/job-objects) | Job에 연결된 프로세스 관리·제한·종료. 일반 `CreateProcess` 자식은 기본 상속. | `Win32_Process.Create`로 생성한 자식은 Job에 연결되지 않는다고 명시. 별도 provider·서비스·broker까지 포괄한다고 주장할 수 없음. 일부 completion-port 알림은 전달을 보장하지 않음. |
| [JOBOBJECT_BASIC_LIMIT_INFORMATION](https://learn.microsoft.com/en-us/windows/desktop/api/WinNT/ns-winnt-jobobject_basic_limit_information) | `JOB_OBJECT_LIMIT_JOB_MEMORY`는 Job 전체 committed memory 한도를 초과하는 commit을 실패시킴. Active-process limit도 제공. | 메모리 한도는 전체 RAM·kernel allocation·외부 서비스 메모리 한도가 아님. Job/process time은 **user-mode CPU time**이며 30초 wall-clock deadline이 아님. 열거된 제한에 전체 process-handle 수량 상한은 없음. |
| [JOBOBJECT_BASIC_UI_RESTRICTIONS](https://learn.microsoft.com/en-us/windows/desktop/api/WinNT/ns-winnt-jobobject_basic_ui_restrictions) | `JOB_OBJECT_UILIMIT_HANDLES`는 같은 Job 밖 프로세스가 소유한 **USER handles 사용**을 제한. | handle 개수를 32개로 제한하는 기능이 아님. 일반 파일·process·event 등의 executive-object handle 총량 상한으로 사용할 수 없음. |
| [GetProcessHandleCount](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-getprocesshandlecount) | 지정 프로세스의 열린 executive-object handle 수를 반환. `PROCESS_QUERY_INFORMATION` 또는 `PROCESS_QUERY_LIMITED_INFORMATION` 필요. 실패 시 0 반환 후 `GetLastError`. | 관측 API이며 admission/enforcement API가 아님. 각 프로세스 관측 사이의 생성·해제, 일시적 peak, 새 프로세스를 막지 못함. USER/GDI 등의 다른 자원까지 포괄하는 총계라고 부르면 안 됨. |
| [TerminateJobObject](https://learn.microsoft.com/en-us/windows/win32/api/jobapi2/nf-jobapi2-terminatejobobject) | 현재 Job 및 하위 Job에 연결된 프로세스를 종료. 대상이 종료를 연기하거나 처리할 수 없음. `JOB_OBJECT_TERMINATE` 및 문서상 process termination 권한 요구. | 외부 provider·서비스의 작업까지 취소한다는 보장이나 5초 내 종료 완료 보장은 없음. 반환 성공만으로 전체 책임 범위의 종료·후속 부작용 소멸을 선언하지 않음. |

이는 읽은 API 범위의 결론입니다. Windows에 어떤 다른 수단도 존재하지 않는다는 보편적 불가능성 주장은 아닙니다. 현 호스트의 API·권한·driver 가용성은 모두 미확인입니다.

**전체 책임 범위와 bootstrap 계약**

전체 상한은 controller가 명시적으로 연 파일 handle만 세는 방식으로 축소하면 안 됩니다. 부모 명세에는 다음 구분이 필요합니다.

| 범위 | 포함·제외 판단 |
|---|---|
| Q0 launcher/controller/supervisor | 기존 프로세스라 해도 Q0를 수행한다면 그 프로세스의 전체 handle 수를 책임 범위에서 임의 공제하지 않음. 시작 시 보유 handle, 출력·로그·timer·Job·process 관측 handle 포함. |
| runtime/loader/native DLL/parser | 같은 프로세스에 존재하면 해당 프로세스 전체 계수에 포함. “driver-owned가 아님”을 제외 사유로 쓰지 않음. |
| worker·child·grandchild·일회용 provider | 전체 프로세스 및 생성·상속·복제된 handle 포함. 부모 종료만으로 이들의 종료를 추정하지 않음. |
| 기존 shared service/provider/broker | Q0가 요청을 보내 자원을 사용하게 한다면 자동 제외 불가. 프로세스 전체 포함인지 요청에 귀속되는 자원만 포함인지 사전 결정·근거가 필요하며, 후자는 실제 귀속과 강제수단이 없으면 `UNKNOWN`. 현재 Job/snapshot 근거로는 해결되지 않음. |
| guest/runtime/hypervisor | Q0에서 guest를 생성·기동하지 않으므로 새 guest workload의 “0”은 명세상 요구다. 실제 host/guest 상태를 관측한 결과는 아님. 기존 hypervisor/VM 관리 프로세스를 호출한다면 provider 책임 범위에 다시 포함해야 함. |
| 관련 없는 host 프로세스·OS 기본 활동 | Q0 책임 범위 밖이라는 설명은 가능하지만, 전체 host 자원 상한을 증명한 것으로 표현하지 않음. Q0가 유발한 활동까지 이 명목으로 제외하지 않음. |

권장 수식은 `H_domain(t) = Σ H_process(t) + 별도 계측이 필요한 승인된 자원 항목`이며, 프로세스별 계수에 이미 포함된 handle을 다시 더하지 않습니다. duplicated/inherited handle은 각 프로세스의 실제 table entry로 계수합니다. **동시에 측정하지 않은 snapshot 합계는 `H_domain(t)`의 hard upper bound가 아닙니다.**

Q0 admission 전에 필요한 증거는 다음과 같습니다.

- exact driver/runtime/loader closure, 버전·hash·파일 identity 및 load 전 binding 계약.
- 전체 domain manifest, 상속·자식·provider 호출 목록, 각 자원 종류와 강제 주체.
- loader 시작과 supervisor 자체 bootstrap부터 포함하는 상한 보증.
- read API가 외부 provider를 기동하거나 지속 작업을 남기지 않는다는 근거.
- deadline·강제 종료·출력 상한이 Q0 시작 전에 성립한다는 기존 승인 증거.

이 증거를 얻기 위해 미승인 driver/self-probe를 먼저 실행해서는 안 됩니다. `create suspended → assign Job → resume` 같은 향후 설계도 supervisor 자신의 초기 자원과 전체 handle 제한을 해결하지 않습니다. 설치된 driver나 검토된 bootstrap이 있다고 가정할 수 없습니다.

**예산과 중단 계약 제안 — 전부 미실행**

| 상한 | 명세에 필요한 정확한 의미 | 현재 판정 |
|---|---|---|
| 30초 | 승인된 실행 admission부터 bootstrap·읽기·파싱·종료 확인·증거 마감까지 단일 wall-clock 구간. 예: 25초에 신규 읽기 중단, 남은 5초는 종료·마감 예약. | 25+5는 제안 배분이며 종료시간 보증 아님. CPU-time limit·동기 API 내부 체크만으로 충족 불가. 강제 완료시간을 보장할 supervisor 근거 없으면 시작 금지. |
| 64MiB | 최소한 Q0 tool domain 전체의 aggregate committed memory로 명시하고 controller·supervisor·runtime·parser·worker를 포함. 기존 “tool memory” 의미 변경 여부는 부모가 구분. | Job memory 제한은 연결된 프로세스에만 적용. Job 밖 supervisor/provider 및 kernel allocation까지 포함하는 보증은 없음. resident/physical memory 상한과 동치 아님. |
| 전체 32 live handles | 실행 전부터 종료까지 전체 승인 책임 범위에 적용. `owned handles ≤32`는 내부 부분 예산일 뿐. | snapshot·UI restriction·active-process limit으로 강제 불가. enforcement 근거 미제공으로 `NO_GO`. |
| 증거 1MiB | stdout/stderr, 결과 JSON, 원문 오류와 cleanup 결과를 합한 **UTF-8 serialized bytes** 상한 1,048,576. 문자 수와 구분. | 제안: 일반 payload 983,040 bytes, 종료/error envelope 65,536 bytes 예약. 출력 전에 byte admission 필요. 무제한 출력을 받아 나중에 자르는 방식은 불가. serializer/receiver 역시 메모리 예산에 포함. |

출력 초과 시 bounded envelope에 `TRUNCATED_OUTPUT`, 버려진 부분의 존재·누락 필드·불완전성을 남기고 전체 `PASS`를 금지합니다. 1MiB를 넘는 원문 오류를 전부 보존하라는 요구와 양립하지 않으므로, 오류의 bounded prefix와 truncation 표시만 허용할지 명세에서 명확히 해야 합니다.

**판정·종료**

- 승인 입력이나 기존 bootstrap 증거 없음: `MISSING_INPUT`, overall `NO_GO`, 실행 `NOT_RUN`.
- snapshot이 32 이하: `OBSERVED_WITHIN_LIMIT`까지만 허용. enforcement나 peak PASS로 승격 금지.
- 상한 초과 관측: `RESOURCE_LIMIT_EXCEEDED`; 그 전에 초과하지 않았다는 보장 없음.
- API 권한 거부: 원문 코드와 `ACCESS_DENIED`. 기능·이미지 부재로 변환하지 않음.
- deadline 도달: `TIMEOUT`; 종료 여부는 별도 `CONFIRMED / UNCONFIRMED`.
- 출력 누락·truncation·provider 범위 미확정: `NOT_ESTABLISHED`; 부분 성공으로 다음 gate를 열지 않음.
- Job 종료 성공 후 외부 provider 작업이 남을 수 있음: `STOP_UNCONFIRMED` 또는 provider-specific unknown. 공유 서비스를 강제 종료하여 해결하지 않음.

종료 순서는 **신규 요청 admission 차단 → 검토된 supervisor의 소유 작업 종료 → 자식·잔여 provider 작업 종료 확인 → 자원별 1회 release → bounded 증거 마감**입니다. primary 오류와 cleanup 오류는 분리하고, 중단 이유를 cleanup 성공으로 덮어쓰지 않습니다. 종료 확인 불가 시 자동 재시도·fallback·권한상승·다음 단계 실행 없이 종료 보고합니다. 30초 내 완료를 확인하지 못하면 deadline 위반을 숨기지 않습니다.

향후 command-text에는 각 API의 exact target, 필요한 권한, 결과 필드, BOOL/오류 처리, timeout 책임 주체와 side effect를 함께 적어야 합니다. `GetProcessHandleCount(hProcess, &count)`나 `TerminateJobObject(hJob, exitCode)`는 **API 계약 표기**이며, 실행 가능한 기존 CLI가 있다는 의미가 아닙니다. 미존재 driver 명령을 만들어 넣지 않습니다.

**유한 평가의 결론과 최소 추가 결정**

추천은 **현재 명세를 구체적 `NO_GO` packet으로 마감**하는 것입니다. 이미 승인된 D1–D5를 다시 묻지 않습니다.

다음 경로는 두 개로 제한할 수 있습니다.

1. **정책 유지:** 환경 담당이 이미 존재하는 승인된 bootstrap/enforcement 증거를 제공한다. 없으면 Q0 중단을 유지하며 새 self-probe/driver 개발 루프로 들어가지 않는다.
2. **향후 별도 결정안:** Q0 한정으로 “전체 32 handles의 사전 강제”를 “전체 책임 범위를 명시한 관측·초과 시 중단”으로 바꾸는 명시적 예외. 이 변경은 **순간 초과와 외부 provider 귀속을 방지하지 못한다는 위험을 수용하는 실제 완화**이며, controller-only 계수로 숨기지 않는다. 새 숫자를 근거 없이 제시하지 않으며, 이 예외만으로 driver·30초 종료·64MiB·실제 실행 승인이 충족되지는 않는다.

현재 근거에서는 1번에 따른 NO_GO 유지가 추천입니다. 부모가 이를 최종 packet에 포함하면 이번 유한 평가를 완료할 수 있습니다.

실제 수행은 `Get-Location`, 지정 문서 `rg` 읽기, 두 입력의 `Get-FileHash`, 공식 문서 5개 읽기뿐입니다. cwd는 `C:\Dev\qa-visual-automation`. 일부 넓은 검색 출력은 잘렸으므로 PM 파일 전체 재검토로 주장하지 않습니다.

- `AGENTS.md`: `dcc6fd7f63c2d1532454abbba7dd6350e6a29937fccb3d1f13fa22de1a08e55d`
- 활성 인계: `67d049dfa0f7cf48a30f842fb87236b8822a269e094002e14fef24509ddbba0f` — 요청 pin 일치.

파일 변경·PM 메시지 없음. `branch=null`, `commit=null`. host diagnostic/native/self-probe/driver 실행과 모든 테스트 **NOT_RUN**. `NOT_MATERIALIZED`, `executionGo=false`, `PROOF BLOCKED`, `12AC NOT_RUN` 유지합니다.

