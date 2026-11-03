# Q0 specification support — read-api-notes.md

Attributed support evidence, not independent Reviewer08 acceptance. Requested gpt-6-astra/high at2026-10-02T14:48:09Z; difficulty high; actual unverified. No support file writes or host diagnostics. Parent02 owns final interpretation and specified budget choices.

**Sidecar A 완료: Q0의 최소 읽기 후보를 정리했습니다. 현재 실행 가능한 allowlist는 확정하지 않았으며, 호스트 가용성은 모두 UNKNOWN입니다.** 공식 문서 5개를 한 번씩 읽었습니다. D1–D5 조건부 채택은 유지하며 정책 선택을 다시 열지 않습니다.

난이도 **high**, 요청 `gpt-6-astra/high`, actual **unverified**. 파일 변경 없음, `branch=null`, `commit=null`. 아래 API·명령은 모두 **미래 명세 텍스트 / NOT_RUN**입니다.

### 1. 부모 명세에 넣을 최소 후보

| 대상 | 정확한 미래 호출·출력 | 권한·부작용과 현재 판정 |
|---|---|---|
| **로컬 서비스 관리자 연결** | `OpenSCManagerW(NULL, SERVICES_ACTIVE_DATABASE, SC_MANAGER_CONNECT)` → 성공 시 현재 프로세스 전용 `SC_HANDLE`; 실패 시 `NULL`과 즉시 `GetLastError()` | 호출자 토큰과 SCM DACL로 접근 검사. `SC_MANAGER_CONNECT`만 요청하고 생성·열거·변경 권한은 요청하지 않음. **SCM 연결이며 Hyper-V provider 질의가 아님.** 하지만 RPC/SCM 측 자원 사용·로그·전체 시간/handle 상한 또는 부작용 없음까지 보장하는 문서는 아님. bootstrap/domain 계약 전 **BLOCKED**. |
| **정확히 지정된 서비스 상태** | 후보 연결 단계: `OpenServiceW(hSCM, approvedServiceName, SERVICE_QUERY_STATUS)`; 이어서 `QueryServiceStatusEx(hService, SC_STATUS_PROCESS_INFO, buffer, sizeof(SERVICE_STATUS_PROCESS), &bytesNeeded)` | `SERVICE_QUERY_STATUS`가 필요함은 Query 문서에서 확인. `OpenServiceW` 자체 상세 문서는 이번 5개 범위에서 **미열람**이므로 연결 단계의 전체 오류·지원 계약은 미완결. 서비스명은 authority 입력이며 여기서 실제 대상 이름을 확정하지 않음. **조건부 후보/BLOCKED**. |
| **단일 기존 VM 조회** | `Hyper-V\Get-VM -Id <approvedVmGuid> -ComputerName localhost -ErrorAction Stop` → 문서상 `Microsoft.HyperV.PowerShell.VirtualMachine` | `Guid` 단일 대상, wildcard 없음. `-Credential`, `-CimSession`, cluster pipeline, 무인자 `Get-VM` 금지. 명령 문서는 최소 권한의 구체적 ACL·provider 비기동·module import 부작용·자원 상한을 보장하지 않음. **Q0 실행 allowlist에서 BLOCKED**. |
| **현재 observer의 architecture** | `IsWow64Process2(hApprovedObserverProcess, &processMachine, &nativeMachine)` → 성공 BOOL, 두 `USHORT`; 실패 시 즉시 `GetLastError()` | 프로세스 handle에 `PROCESS_QUERY_INFORMATION` 또는 `PROCESS_QUERY_LIMITED_INFORMATION` 필요. 외부 프로세스 열거 없이 승인된 observer 자체만 대상. 이미 적법하게 바인딩된 handle의 확보·수명은 bootstrap 계약에 포함. API 지원과 loader 무결성 미확인으로 **조건부 후보/BLOCKED**. |
| **지정 이미지 파일의 metadata용 open** | `CreateFileW(approvedExactImagePath, 0, FILE_SHARE_READ \| FILE_SHARE_WRITE \| FILE_SHARE_DELETE, NULL, OPEN_EXISTING, FILE_FLAG_OPEN_REPARSE_POINT, NULL)` → 성공 handle 또는 `INVALID_HANDLE_VALUE`와 즉시 오류 | access `0`은 일부 metadata 조회를 허용하며 내용 읽기·해시 권한은 아님. `OPEN_EXISTING`은 파일 생성하지 않음. `NULL` security attributes로 반환 handle 비상속. 공유모드 전체 허용은 다른 프로세스의 쓰기·rename을 막지 않으므로 **불변성 증거가 아님**. 경로 바인딩·후속 metadata API·재분석점/ancestor 검증 미완결로 **BLOCKED**. |

이 표는 실행 driver가 아닙니다. 현재 조회를 허용하는 명령으로 해석하면 안 됩니다.

### 2. 상태·출력 계약의 정확한 한계

**서비스 상태**

- `QueryServiceStatusEx`는 SCM에 **가장 최근 보고된 상태**를 반환합니다. 서비스의 실제 변화가 아직 반영되지 않았을 수 있습니다.
- 성공 결과의 계약 후보 필드: `dwServiceType`, `dwCurrentState`, `dwControlsAccepted`, `dwWin32ExitCode`, `dwServiceSpecificExitCode`, `dwCheckPoint`, `dwWaitHint`, `dwProcessId`, `dwServiceFlags`. 구조체 전체 필드 정의 문서는 이번에 별도로 읽지 않았으므로, **03의 ABI/구조체 계약 검토가 필요**합니다.
- `SERVICE_STOPPED`이면 PID는 유효하지 않습니다. `START_PENDING`/`STOP_PENDING`에서도 PID가 유효하지 않을 수 있습니다. 이를 PID 기반 provider 추적으로 확대하지 않습니다.
- `RUNNING` 관측은 Hyper-V 기능·가상화 사용 가능·VM 경계 또는 effective isolation의 PASS가 아닙니다.
- `STOPPED` 관측은 해당 시점의 SCM 보고값입니다. 자동 시작·재조회·provider 질의로 보정하지 않습니다.
- Query 실패의 문서상 오류: `ERROR_INVALID_HANDLE`, `ERROR_ACCESS_DENIED`, `ERROR_INSUFFICIENT_BUFFER`, `ERROR_INVALID_PARAMETER`, `ERROR_INVALID_LEVEL`, `ERROR_SHUTDOWN_IN_PROGRESS`.
- 상태 구조체용 고정 크기 호출이 실패하면 이번 단회 계약에서는 확장 재시도하지 않고 원문 오류와 `bytesNeeded`를 기록합니다. 문서에 나온 `NULL/0` 크기 탐색을 필수 첫 호출로 추가할 필요가 없습니다.
- **서비스 부재는 Query 실패로 확정할 수 없습니다.** 서비스 open의 정확한 부재 오류·권한 계약이 승인된 버전에 바인딩되기 전에는 `UNKNOWN`입니다.

**Get-VM**

- VM GUID 미제공: `MISSING_INPUT`; 이름 검색·전체 VM 열거로 대체하지 않습니다.
- 예외 없음과 객체 1개만으로 isolation PASS를 내리지 않습니다.
- 향후 제안 필드는 `Id`, `State`, `Version`, `Generation`이나, 이번 Get-VM 문서는 반환 **타입**만 명시하고 전체 property 계약을 제공하지 않습니다. 필드 존재·형식·getter의 추가 질의 여부는 **UNVERIFIED**입니다.
- 출력 0개 또는 예외는 이 문서만으로 `VM_ABSENT`로 정규화하지 않습니다. 원문 오류 ID/category와 함께 `UNKNOWN`으로 보존합니다.
- cmdlet에는 이 작업용 고정 exit-code 계약이 없습니다. future driver가 정상 결과와 PowerShell 오류를 별도 필드로 보존해야 하며 `$LASTEXITCODE=0`을 성공 증거로 사용하면 안 됩니다.
- SCM에서 대상 서비스가 RUNNING이었다는 사실은 **Get-VM이 다른 provider/process를 기동하지 않는다는 보장으로 사용할 수 없습니다**.

**OS·version·architecture**

- `IsWow64Process2`의 `processMachine=IMAGE_FILE_MACHINE_UNKNOWN`은 비-WOW64 상태를 뜻합니다. API 실패나 “호스트 architecture 미상”과 혼동하지 않습니다.
- `nativeMachine`은 호스트 architecture 정보이며 **Windows edition/build, hypervisor availability 또는 guest architecture 증거가 아닙니다**.
- OS version 후보인 `RtlGetVersion`/`GetVersionExW`의 상세 계약은 이번에 읽지 않았습니다. 따라서 정확한 OS/build/edition 조회는 **BLOCKED / documentation-and-runtime-binding missing**으로 남깁니다.
- PowerShell `$PSVersionTable`, interpreter bitness, 파일명, 이미지 label로 OS/build를 추정하거나 대체하지 않습니다.

**이미지 metadata**

- 정확한 local ordinary-file 경로만 후보입니다. UNC, device/volume/pipe 경로, alternate data stream, wildcard, 디스크 탐색은 허용 목록에 포함하지 않습니다.
- `FILE_FLAG_OPEN_REPARSE_POINT`를 넣었다고 **전체 ancestor의 no-link·경로 confinement·TOCTOU 방지**가 입증되는 것은 아닙니다.
- `CreateFileW`는 open 계약입니다. size/file ID/link count/reparse tag 같은 필드를 얻는 후속 `GetFileInformationByHandleEx` 등의 계약은 이번에 읽지 않았으므로 완성된 metadata 검사로 주장하지 않습니다.
- 파일 open은 handle·공유 상태·filesystem/filter 경로에 영향을 줍니다. 이미지 mount는 하지 않지만 **무부작용이나 hard deadline을 보장하지 않습니다**.
- 파일 존재·크기·mtime은 이미지 provenance/license/guest OS/runtime pin 검증이 아닙니다. 이 값들은 authoritative manifest 및 이후 별도 승인된 검증과 결합해야 합니다.
- 이미지 전체 hash 읽기를 슬쩍 추가하지 않습니다. metadata-only 호출에는 내용 읽기 권한도 없고, 큰 이미지의 30초 내 완료도 입증되지 않았습니다.

### 3. 공통 판정·중단 요구

| 관측 | 제안 판정 |
|---|---|
| 필수 target/GUID/path 또는 승인된 expected value 미제공 | `MISSING_INPUT`, 해당 호출 **NOT_RUN** |
| 지원 버전·권한·provider 부작용·bootstrap 상한 미입증 | `BLOCKED` 또는 `NOT_ESTABLISHED`, 실행하지 않음 |
| 권한 거부 | `ACCESS_DENIED`; 부재로 해석 금지, 승격·권한변경·재시도 없음 |
| 문서화된 정확한 not-found + 대상 바인딩·완전성 확보 | 그 **단일 대상**에 한해 `ABSENT`; 다른 기능 전체 부재로 확대 금지 |
| deadline 초과 | `TIMEOUT`, 전체 Q0 PASS 금지 |
| 증거 크기 초과·부분 출력·누락된 필드 | `TRUNCATED`/`INCOMPLETE`; 앞부분의 성공값으로 PASS 금지 |
| 예상 외 provider/process/channel 또는 경로 노출 | `NOT_ESTABLISHED` 또는 명시적 계약 위반 `FAIL` |
| 값 일치 | 그 필드만 `MATCH`; effective isolation 판정은 별도 |

최소 결과 필드는 `operationId`, `authorityHash`, 정확한 대상 식별자, `api/cmdlet`, 문서·runtime 버전, 성공값/오류 원문, 관측 범위, 누락 필드, elapsed, 완전성, primary/cleanup 결과입니다. 출력 객체 전체·광범위 host inventory를 직렬화하지 않습니다.

어느 공식 페이지도 **30초/64MiB/전체 32 live handles/1MiB 증거**를 이 호출들에 자동 강제해 주지 않습니다. SCM/provider/loader의 작업을 controller 밖이라고 임의 제외하면 안 됩니다. B/부모의 강제 상한과 종료 검증이 먼저 성립해야 합니다. API별 timeout 인자가 없으므로 없는 인자를 명령에 꾸며 넣지 않습니다.

정리 순서는 신규 호출 중지 → 획득한 service handle을 `CloseServiceHandle`, file/process의 실제 소유 handle을 승인된 수명 규칙으로 해제 → supervisor가 observer 종료 확인 → primary와 cleanup 오류를 분리 기록입니다. 종료 확인 수단은 아직 확보되지 않았으며, 위 함수 이름만으로 안전 종료가 구현됐다고 볼 수 없습니다.

### 4. 실제 읽은 공식 문서 — 정확히 5개

| 제목·URL | 읽어서 확인한 지원 범위 |
|---|---|
| [Get-VM — Hyper-V](https://learn.microsoft.com/en-us/powershell/module/hyper-v/get-vm?view=windowsserver2025-ps) | `windowsserver2025-ps` 문서의 Id parameter set, local 대상, 권한 있는 credential 설명, 출력 타입. 현재 host/module 지원 증거 아님. |
| [QueryServiceStatusEx function](https://learn.microsoft.com/en-us/windows/win32/api/winsvc/nf-winsvc-queryservicestatusex) | 최소 Windows XP / Server 2003, desktop; Advapi32. 상태 지연·PID 유효 조건·권한·오류 확인. |
| [OpenSCManagerW function](https://learn.microsoft.com/en-us/windows/win32/api/winsvc/nf-winsvc-openscmanagerw) | 최소 Windows XP / Server 2003, desktop; Advapi32. local/null 인자·접근 검사·SCM 연결·종료 handle 확인. |
| [IsWow64Process2 function](https://learn.microsoft.com/en-us/windows/win32/api/wow64apiset/nf-wow64apiset-iswow64process2) | 최소 Windows 10 version 1709 / Windows Server 2016 version 1709; Kernel32. process 권한과 두 machine 출력 확인. |
| [CreateFileW function](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-createfilew) | 최소 Windows XP / Server 2003, desktop; Kernel32. access0, OPEN_EXISTING, share mode, 비상속, reparse flag·반환/종료 계약 확인. |

`OpenServiceW`, `SERVICE_STATUS_PROCESS`, OS version, metadata query 구조체, Hyper-V 반환 객체의 상세 property 문서는 **미열람**입니다. 이번 유한 조사에서는 이 미확인을 차단 항목으로 남기고 추가 API 탐색을 종료했습니다.

### 5. 실제 작업 기록

실제 수행은 `Get-Location`, 지정 문서의 `rg -n --no-heading "."`, 두 문서의 `Get-FileHash -Algorithm SHA256`, 위 공식 페이지 읽기뿐입니다.

- 실제 cwd: `C:\Dev\qa-visual-automation`
- live `AGENTS.md`: `dcc6fd7f63c2d1532454abbba7dd6350e6a29937fccb3d1f13fa22de1a08e55d`
- activation: `67d049dfa0f7cf48a30f842fb87236b8822a269e094002e14fef24509ddbba0f` — 요청 pin과 일치
- `docs/prompts/02_architect.md` 읽음.
- 첫 도구의 통합 출력에 truncation 경고가 있었으므로 완전한 원문 archive로 주장하지 않습니다.
- 현 host inventory, Get-VM, native/API 호출, 설정 진단, 파일 쓰기, installer/driver 작성, PM 메시지: **수행 없음**.

**권고:** 부모 명세에는 이 후보들의 차단 사유를 명시하고, 승인된 bootstrap/resource 증거와 부족한 API 바인딩이 없는 현재 Q0 실행을 **NO_GO**로 끝내는 것이 타당합니다. 이는 D1–D5 방향의 재결정 요청이 아닙니다. `NOT_MATERIALIZED`, `executionGo=false`, `PROOF BLOCKED`, `12AC NOT_RUN`을 유지합니다.

