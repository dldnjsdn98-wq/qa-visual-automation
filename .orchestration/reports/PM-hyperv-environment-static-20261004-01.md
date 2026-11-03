# ENV-PREP-HYPERV-STATIC-20261004-01 — 정적 환경 진단

- 작업자: PM sidecar. 날짜: 2026-10-04 Asia/Seoul.
- 난이도: 중 — 환경 증거의 불확실성, 실행 없는 한정 진단.
- requested: gpt-6.1-sol / medium. actual: unverified (애플리케이션 적용 증거 없음).
- 프로젝트 root: C:\Dev\qa-visual-automation. branch/commit: null/null (조회하지 않음).
- 산출물: .orchestration/reports/PM-hyperv-environment-static-20261004-01.md, 신규 파일 1개만.
- 성격: 정적 진단 및 조건부 복구 제안. 08 구현 리뷰, owner fake 재시도, 실행 승인 또는 readiness 판정이 아니다.

## 결론

기존 단일 receipt `d1c637`은 exit 1 / `Unable to create process`이며 설정된 기반 Python312를 통한 프로세스 생성에 실패했다. suite는 시작되지 않았다. 현재 증거만으로 파일 부재, pytest 결함, fake 실패, 권한 거부, Hyper-V 문제 중 어느 것도 확정할 수 없다. PM은 configured home python, configured executable, 프로젝트 launcher의 존재 및 pytest package 가시성을 이미 확인했다. 해당 확인을 재사용하며 파일이 없다고 결론 내리지 않는다.

최소 다음 단계는 원래 설정된 설치의 제한된 파일 메타데이터/인접 DLL 존재 증거를 추가하는 것이다. 그것만으로 실행 가능성을 증명할 수 없으므로, 원인 구분이 여전히 필요하면 환경 담당자가 별도 승인된 프로젝트 launcher 단일 진단을 수행하도록 제안한다. 지금은 모든 제안 명령 NOT_RUN이다. 기존 pytest 실패를 반복하지 않으며 다른 런타임으로 우회하지 않는다.

## 입력 및 증거 출처

| 출처 | 확인한 사실 | 한계 |
| --- | --- | --- |
| live AGENTS.md 직접 읽기 | 2026-10-03 복귀 규칙, 역할 소유권/독립 리뷰, 차단 무재시도 및 금지사항 유지 | 이 sidecar의 좁은 직접 지시가 추가 읽기·실행·메시징을 제한함 |
| .venv/pyvenv.cfg 직접 읽기, 경로 필드는 출력 전 가림 | version = 3.12.10; include-system-site-packages = false; home/executable/command 키 있음 | 경로 유효성, 바이너리 건강도 또는 실제 실행 버전을 증명하지 않음 |
| .orchestration/handoffs/PREP-HYPERV-READINESS-001-r3-01.md 직접 읽기 | 승인된 owner 검증은 프로젝트 .venv의 지정 pytest; 환경 실패 시 NOT_RUN, 설치/대체 런타임/parser 재시도 금지 | 해당 owner 활성화는 이 sidecar 실행 권한이 아님 |
| docs/prompts/03_backend.md 직접 읽기 | 소유권, PM 승격, 08 독립 검토, 시스템 Python 절대 경로 기록 금지 | 일반 py fallback 규칙은 이번 좁은 지시 및 r3 금지사항으로 적용하지 않음 |
| 이번 사용자 메시지의 PM 확인 | 기반 python/configured executable/프로젝트 launcher 존재; pytest package 가시성; receipt d1c637 exit 1, suite 미시작 | receipt 원문을 새로 읽거나 독립 재현하지 않았음 |

fake-results.json은 추가로 읽지 않았다. 이번 원인 가설과 제안에는 사용자 제공 실행 증거와 지정 텍스트 입력으로 충분하다. 보고서에 시스템 Python의 전체 절대 경로를 복사하지 않았으며, 필요한 경로는 아래 비공개 자리표시자로만 표현한다. 경로 필드 가림은 텍스트 출력 처리이며 Python/프로젝트 parser 실행이 아니다.

## 가설과 반증에 필요한 증거

| 가설 | 현재 부합하는 증거 | 현재 없는 증거 / 판별 방향 |
| --- | --- | --- |
| 기반 설치의 DLL/의존 구성 누락·불일치 또는 바이너리 손상 | exe 존재와 process 생성 실패는 양립 가능 | 인접 python312.dll 존재, 대상 exe/DLL 버전·크기, 구체적인 OS 오류가 없음. DLL 존재만으로 모든 의존성의 정상 상태를 증명하지 않음 |
| venv launcher와 기반 설치 연결이 이동/업데이트 이후 불일치 | cfg에 기반 연결과 3.12.10이 기록됨; 파일 존재는 연결 정상의 충분조건이 아님 | 실제 대상 연결, launcher 건강도, 설치 변경 이력이 없음. cfg를 임의 편집하거나 launcher만 교체하지 않음 |
| 실행 환경의 제한 또는 보안 제품/정책이 child process 생성에 영향 | 현재 실패 문구는 정책 영향 가능성을 배제하지 않음 | Access denied, Win32 오류 코드 또는 정책 차단 receipt가 없음. 권한 차단으로 확정하지 않으며 ACL/보안 변경·승격 우회하지 않음 |
| 호출/경로 해석 또는 실행 컨텍스트 문제 | 프로세스 생성 단계 실패라는 PM 증거 | 원래 명령의 전체 stderr·내부 오류 코드와 문맥은 이 sidecar에서 미확인. 정확한 기존 receipt의 승인된 좁은 재열람이 설치 변경보다 우선 |
| pytest package/import 문제 | package 가시성만 알려짐 | suite 미시작으로 pytest 내부 실패의 증거가 없음. Python 시작 성공 전에는 pytest 재설치나 fake 코드 수정을 권고하지 않음 |

cfg의 3.12.10은 기록된 버전이다. executable의 실제 버전/아키텍처와 동작 여부는 미검증이다. 환경 실패는 모델 역량 실패 또는 구현 실패가 아니다.

## 최소 제안 명령 — 전부 미실행

명령의 cwd는 프로젝트 root다. `<BASE_EXE_FROM_CFG>`와 `<APPROVED_ORIGINAL_3_12_10_INSTALLER>`는 실행 가능한 문자 그대로의 경로가 아니다. 승인된 환경 담당자가 비공개로 정확한 대상에 바인딩해야 한다. 경로 자체를 증거 출력에 노출하지 않는다. 아래 단계는 자동 순차 실행 계획이 아니라 증거에 따른 조건부 선택이다.

### D0: 먼저 기존 receipt만 재사용

PM이 보유한 d1c637의 정확한 원래 명령, 전체 오류 텍스트에서 가린 경로와 오류 코드, 실행 컨텍스트를 제공하거나 해당 단일 receipt의 좁은 읽기를 추가 승인한다. receipt 파일 경로는 이 sidecar 입력에 없어 파일명을 추측하거나 검색하지 않는다. 새 실패 재현 없이 원인 구분에 필요한 상세 오류가 있는지 확인한다. 정책 차단을 입증하는 원문이 있으면 이후 실행/복구 제안을 중지하고 대상·명령·원문 이유·위험을 모아 승인 절차로 넘긴다.

### D1: 원래 기반 설치의 좁은 파일 증거 추가

```powershell
$baseExeForDiagnosis = '<BASE_EXE_FROM_CFG>'
$baseFileForDiagnosis = Get-Item -LiteralPath $baseExeForDiagnosis
$baseDllForDiagnosis = Join-Path $baseFileForDiagnosis.DirectoryName 'python312.dll'
[pscustomobject]@{
    ExeBytes = $baseFileForDiagnosis.Length
    ExeFileVersion = $baseFileForDiagnosis.VersionInfo.FileVersion
    ExeProductVersion = $baseFileForDiagnosis.VersionInfo.ProductVersion
    Python312DllExists = (Test-Path -LiteralPath $baseDllForDiagnosis -PathType Leaf)
}
```

- 목적/범위: 이미 존재가 확인된 configured exe의 메타데이터와 그 폴더의 특정 DLL 1개. 디렉터리 목록, 호스트/Hyper-V 조회, Python 실행 없음.
- 필요한 범위 확대: 현재 지정 텍스트 파일 읽기만 허용된 범위에서, 정확한 시스템 exe 1개 메타데이터 및 인접 DLL 1개의 존재 확인을 환경 담당자에게 허용해야 함.
- 위험/한계: 읽기 전용이지만 사용자 시스템 설치 위치에 접근함. 출력은 경로를 포함하지 않음. 실패 시 exception 메시지의 경로도 가림. 버전 자원이 비어 있거나 DLL이 존재해도 원인 미확정. 파일 존재 확인을 PASS 또는 정상 실행으로 해석하지 않음.

### D2: 필요할 때 프로젝트 launcher 단일 격리 시작 진단

```powershell
& '.\.venv\Scripts\python.exe' -I -S -c 'import sys; print(sys.version_info[:3])'
```

- 목적/범위: 원래 프로젝트 launcher가 site/pytest 로드 이전에 Python을 시작할 수 있는지 구분. 버전 tuple만 출력. pytest, fake, parser, native/agent binding, 호스트 관리 명령을 실행하지 않음.
- 필요한 범위 확대: 현재 모든 Python 실행 금지를 이 정확한 명령 1회에 한해 명시적으로 해제하고 r3의 환경 실패 후 실행 제한도 PM이 별도 조정해야 함. sidecar 승인으로 해석하지 않음. D0에서 실제 권한 차단이 확인되면 그 차단 대상의 승인 해결 전 실행하지 않음.
- 위험/한계: 실제 프로세스 생성이며 기존과 같은 환경 실패가 날 수 있음. 새로운 단일 진단이므로 무승인 재시도가 아님. 승인 후에도 실패하면 추가 호출·대체 런타임 없이 원문과 exit를 기록하고 중단. 성공해도 package/site 정상, pytest PASS, 실제 readiness 또는 08 acceptance를 증명하지 않음.

## 조건부 최소 복구 제안

현재 원인 미확정이므로 즉시 복구 명령을 실행할 근거가 없다. D0/D1로 설치 손상 또는 필수 DLL 누락이 뒷받침될 때만 원래 설치를 같은 대상으로 repair하는 방안을 권고한다.

```powershell
& '<APPROVED_ORIGINAL_3_12_10_INSTALLER>' /repair /passive
```

- 범위: 환경 담당자가 신뢰성과 대상 설치를 확인한 기존 Python 3.12.10 설치의 repair만. 다운로드/다른 런타임/신규 버전 설치를 포함하지 않음. 실제 installer가 이 repair 옵션을 지원하는지 먼저 확인해야 하며, 지원 여부는 여기서 미검증.
- 필요한 범위 확대: 현재 install/시스템 설치 변경 금지의 명시적 변경, 정확한 installer 및 영향 설치의 승인, 환경 소유자 조율. installer가 추가 권한이나 보안/계정 변경을 요구하면 별도 승인 없이 진행하지 않음.
- 위험: 같은 기반 설치를 사용하는 다른 프로젝트 영향, 설치 파일 변경, 별도 권한 요구 또는 재시작 가능성. venv 연결/정책 원인에는 효과 없을 수 있음. 근거 없이 repair를 수행하지 않음.

기반 설치 건강도가 확인되고 venv 연결/launcher 문제라는 증거가 모인 경우의 별도 대안은 다음과 같다.

```powershell
& '<BASE_EXE_FROM_CFG>' -I -S -m venv --upgrade --without-pip '.venv'
```

- 범위: 원래 configured 기반 Python으로 기존 .venv의 연결/launcher를 갱신하는 환경 담당자 작업. 다른 런타임으로 테스트를 우회하는 명령이 아님. package 문제의 복구나 동일 버전 launcher 손상의 확정 해결을 보장하지 않음.
- 필요한 범위 확대: configured Python 실행 및 기존 .venv 수정 금지의 명시적 변경, 공유 환경 소유권/동시 사용 중지 조율, 기존 환경 복구 가능한 보존 방법 승인. 이 sidecar에는 그 권한이 없음.
- 위험: shared .venv 파일 변경, 동시에 사용하는 작업 영향, 부분 갱신 가능성. 실패하면 반복/삭제/재생성 없이 중단. cfg 수동 편집, .venv 삭제, py fallback, runtime substitute, PATH/ACL/보안 설정 변경은 제안하지 않음.

복구가 실제 수행되어 별도 검증 증거가 확보된 후에만 PM이 owner의 정확한 pytest 1회 실행 허용 여부를 판단한다. 이 보고서는 owner 재시도를 활성화하지 않는다. owner fake 증거, 08 독립 구현 리뷰, 실제 실행의 별도 승인 순서를 유지한다.

## 실제 수행 및 상태

- 수행: live AGENTS, 경로 가림 처리된 .venv/pyvenv.cfg, 지정 r3 handoff, 지정 backend prompt의 텍스트 읽기; 이 보고서 신규 작성 및 해당 보고서만 정적 확인.
- 테스트: NOT_RUN. Python executable, pytest, parser, host query, install, runtime substitute를 실행하지 않음. 보안/ACL 변경, external thread messaging, broad search/디렉터리 inventory 없음.
- 기존 receipt: d1c637 / exit 1은 역사적 launcher 환경 실패 증거로 보존. suite NOT_RUN. 이번 테스트 실패/성공으로 재분류하지 않음.
- 공유 상태 및 owner 산출물: 수정 없음. 08 review 및 owner fake retry: 수행 없음.
- 미해결: 구체적인 process 생성 원인, 기반 exe/DLL 건강도, 실행 정책 영향, launcher 연결 상태. actual 모델도 unverified.
- 다음 담당: PM이 조건부 진단 범위와 환경 담당자를 정하고 기존 receipt 상세를 재사용. 현재 권한 차단을 새로 관측한 것은 없으며, 제안 실행을 위한 범위 확대와 실제 권한 승인 문제를 구분함.