# PM — R2 권한 오류의 최소 진단안

2026-10-05 Asia/Seoul, `C:/Dev/qa-visual-automation`. 기존 PM의 저장자료 분석이다. 기존 66 Task, 승인된 구현·독립 리뷰·492 PASS를 재실행하거나 다시 승인하지 않는다. 난이도 상: 원인 불확실성과 실행 계정·보안 경계의 영향. 요청 `gpt-6.1-sol/high`, 실제 모델 `unverified`. Branch/commit null/null.

추천은 **샌드박스 계정의 관리자 권한을 변경하지 않고, 별도 사용자 계정의 비관리자 콘솔에서 지정 클래스 메타데이터만 1회 확인하는 좁은 진단을 결정안으로 제출**하는 것이다. 현재 실행 승인이나 실행 안내가 아니다. 관리자 재실행이 반드시 필요하다는 근거는 없다. 실패하면 관리자 콘솔·다른 계정·다른 런타임으로 자동 재시도하지 않는다.

## 승인 원문과 현재 게이트

조율 「지시」 `01a0d49d-f040-7e93-954c-25fcebdae0a8`의 바로 앞 추천은 저장된 오류·코드 분석으로 필요한 추가 조회/관리자 권한을 구분하고 설정 변경·권한 상승·조회 재시도를 결정 전에 하지 않는다는 내용이다. Human `01a10b98-0fd7-70f3-ac38-385d601b769b`가 “ㄱㄱ 내가 해야될거 있으면 언제든 알려주고”라고 답한 원문을 PM이 직접 읽었다. 이 승인은 저장자료 진단안 작성이며 새 live 진단이나 권한 변경은 포함하지 않는다. 원문은 `PM-hyperv-minimal-diagnosis-authority-20261005-01.json`에 보존했다.

현재 Phase1·2 ACCEPTED, Phase3 IN_PROGRESS, fullQ0 NO_GO, 12 AC NOT_RUN, PROOF BLOCKED. HYPERV-READINESS-001과 native-result 독립 리뷰는 종료된 정보조회 시도/충실한 오류 기록에 한해 DONE이다. 결과 ERROR, readiness NOT_ESTABLISHED, grant CONSUMED_NO_RESET_NO_RETRY를 유지한다.

## 사실과 가설

| 항목 | 저장자료로 확인되는 사실 | 확인되지 않은 것 |
| --- | --- | --- |
| 이전 조회 | R1 vmms Running/count1; R2 PermissionDenied/countnull/entryUNKNOWN; R3 NOT_RUN/count0; 전체 실제 read 수 null | 이전 실행 토큰, 구체적 거절 지점, namespace ACL/effective rights, provider 진입 |
| 오류 식별자 | FullyQualifiedErrorId에 `HRESULT 0x80041003,...GetCimClassCommand` | 이를 유발한 유일한 계정·보안 원인 |
| 별도 오류 코드 | 코드가 `Exception.HResult`를 기록해 `-2146233088`이 남음; 이는 `0x80131500`이며 식별자의 `0x80041003`과 다른 필드 | 내부 예외 체인/실제 exception type; 이 값만으로 토큰·ACL 상태를 판단할 수 없음 |
| 증거 손실 | PTY primary_error_id 줄바꿈으로 EVIDENCE_INCOMPLETE; 앞선 완전한 R2_error_id 유지 | 숨은 출력·정확한 provider/native 진입 수; 복구하거나 추정하지 않음 |
| 현재 shell | 조율 스레드의 이미 실행된 whoami 결과는 `wonwoo\codexsandboxonline`, Medium Mandatory Level, Administrators SID `S-1-5-32-544` 없음 | 이 토큰과 이전 native03 토큰의 동일성 |
| 현재 관리자 그룹 등록 | 기존 조회 결과 `wonwoo\Administrator`(Local), `wonwoo\dldnj`(MicrosoftAccount) 등록 | 언제 바뀌었는지, 이전 등록 상태, dldnj 콘솔의 현재 유효 토큰, CIM 접근 성공 |

`0x80041003`은 WMI 접근 거부 분류를 뒷받침한다. `-2146233088`은 generic .NET 예외 HResult이며 WMI 코드로 재라벨링하지 않는다. 코드가 기록하는 세 필드의 의미는 고정 코드/증빙을 읽은 지원 보고서에 정리했다.

현재 실행 계정과 관리자 등록 계정이 다르다는 새 관측은 현재 sandbox의 권한 조건을 설명한다. 이전 실패의 유일한 원인이 입증됐거나, 관리자 그룹 추가가 오류를 해결했다고 결론 내리지 않는다. 관리자 등록 계정도 비상승 토큰에서 권한이 제한될 수 있고, 상승 토큰도 다른 접근 검사에서 거절될 수 있다. Namespace ACL·provider 권한·등록 상태 문제는 여전히 가설이다. vmms Running만으로 Hyper-V 기능/클래스/관리 endpoint/guest/격리 환경이 준비됐다고 판단하지 않는다.

사용자의 “추가했는데 확인 한번만” 원문 human `01a10b99-f798-7b10-8908-acc39fbe165d`에 따른 조율 스레드의 기존 조회 두 건을 PM이 저장된 tool output으로 직접 확인했다:

- `whoami /user; whoami /groups`, item `exec-be341ccf-9c8e-4cd2-bcf4-4207a7bfbc95`, exit0; 전달된 chunk1a87ca.
- `Get-LocalGroup -SID 'S-1-5-32-544' | Get-LocalGroupMember | Select-Object Name,ObjectClass,PrincipalSource`, item `exec-845592ff-f274-41a2-ba2c-aa31834d99b9`, exit0; 전달된 chunkcf90fb.

이는 PM의 새 실행이 아니다. 전체 사용자 SID·그룹 덤프는 재게시하지 않고 필요한 현재 관측과 provenance만 `PM-hyperv-minimal-diagnosis-current-context-20261005-01.json`에 보존했다. “샌드박스 계정에 관리자 권한은 어떻게줘야대?”라는 이후 질문은 보안 변경·상승 실행·CIM 조회 승인으로 확대하지 않는다.

## 최소 다음 결정 한 가지

**별도 dldnj 사용자 계정의 비관리자 PowerShell에서 로컬 `root/virtualization/v2`의 `Msvm_VirtualSystemManagementService` 클래스 이름만 1회 읽는 진단을 승인할지 결정한다.** 실행 전에 아래 정확한 명령/컨텍스트/취소·증거 경계를 독립 검토하고 PM이 새 한정 범위를 활성화해야 한다. 기존 r3 one-shot identity나 reservation은 재사용·초기화하지 않는다. 현재 후보는 NOT_AUTHORIZED / NOT_RUN이다.

목적은 사용자 컨텍스트에서 지정 메타데이터가 읽히는지 구분하는 것이다. 비관리자 콘솔을 먼저 제안하는 이유는 관리자 실행이 필수인지 아직 증명되지 않았기 때문이다. 성공하더라도 이전 sandbox 실패의 원인이나 앱의 접근 가능성, fullQ0를 입증하지 않는다. 실패하더라도 관리자 권한 필요/ACL 결함을 확정하지 않으며 추가 동작 없이 결과를 접수한다.

앞선 support의 현재 sandbox token boolean 후보는 새 whoami 관측으로 대체됐으므로 실행하지 않는다. 아래 context guards는 미래 사용자 콘솔을 잘못된 계정/상승 콘솔에서 실행하는 것을 방지하는 별도 계획이며, 현재 sandbox token 재조회가 아니다.

정확한 후보 명령 — **문서 텍스트만, 현재 실행 금지**:

```powershell
$diagnosisIdentity = $null
$diagnosisResult = [ordered]@{ status = 'NOT_STARTED'; query_intent_count = 0 }
try {
    $diagnosisIdentity = [System.Security.Principal.WindowsIdentity]::GetCurrent()
    $diagnosisPrincipal = [System.Security.Principal.WindowsPrincipal]::new($diagnosisIdentity)
    if ($diagnosisIdentity.Name -ine 'wonwoo\dldnj') {
        $diagnosisResult.status = 'USER_CONTEXT_MISMATCH'
    } elseif ($diagnosisPrincipal.IsInRole([System.Security.Principal.WindowsBuiltInRole]::Administrator)) {
        $diagnosisResult.status = 'ADMIN_ROLE_ENABLED_CONTEXT_NOT_APPROVED'
    } else {
        $diagnosisResult.query_intent_count = 1
        $diagnosisClass = Get-CimClass -Namespace 'root/virtualization/v2' -ClassName 'Msvm_VirtualSystemManagementService' -ErrorAction Stop
        $diagnosisResult.status = 'CLASS_NAME_OBSERVED'
        $diagnosisResult.class_name_matches = ($diagnosisClass.CimClassName -ceq 'Msvm_VirtualSystemManagementService')
    }
} catch {
    $diagnosisResult.status = 'ERROR'
    $diagnosisId = [string]$_.FullyQualifiedErrorId
    $diagnosisCategory = [string]$_.CategoryInfo.Category
    $diagnosisResult.error_id = $diagnosisId.Substring(0, [Math]::Min(160, $diagnosisId.Length))
    $diagnosisResult.error_category = $diagnosisCategory.Substring(0, [Math]::Min(32, $diagnosisCategory.Length))
    $diagnosisResult.error_id_truncated = ($diagnosisId.Length -gt 160)
    $diagnosisResult.error_category_truncated = ($diagnosisCategory.Length -gt 32)
    $diagnosisResult.exception_hresult = [string]$_.Exception.HResult
} finally {
    if ($null -ne $diagnosisIdentity) { $diagnosisIdentity.Dispose() }
}
$diagnosisResult | ConvertTo-Json -Compress
```

실행 제안 경계: 사용자 계정의 일반 콘솔에서 한 번만 실행. Context guard 두 가지와 위 특정 class 메타데이터 조회 1개만; R1/R3·VM 목록·인스턴스·ACL·계정 그룹·OS/feature·네트워크 조회 없음. Administrator role enabled guard는 직접 TokenElevation 측정이 아니며 true이면 해당 컨텍스트를 거절한다. 샌드박스 관리자 추가, RunAs/UAC 상승, agent 측 대체 runtime/shell/권한 우회 없음. 의도 횟수1은 native/provider 실제 진입 수가 아니다. Context guard에서 중단되면 CIM은 호출하지 않는다. Error의 실제 진입/횟수는 별도 증거가 없으면 UNKNOWN으로 기록한다. 길이 제한 필드는 truncated flag를 함께 보존하며 잘린 문자열을 완전한 오류 식별자로 취급하지 않는다.

위험/미확정: WMI/provider 호출이 대기할 수 있으며 30초 취소 요청은 완전종료 보장이 아니다. hard32handles/64MiB·full-domain stop 보증을 제안하거나 과거 예외를 자동 이어받지 않는다. 새 한정 정책의 취소/출력/소진 경계는 독립 검토·사용자 결정·PM 별도 활성화 대상이다. 출력은 상태·intent·일치 boolean·길이 제한 error fields 한 JSON이며 계정 이름/SID·그룹·ACL·전체 클래스 덤프/예외 stack은 출력하지 않는다. 실패/컨텍스트 불일치/30초 목표 초과/중단 시 재실행, 관리자 fallback, 숨은 출력 복구 없이 중단·UNKNOWN을 기록한다. 아직 명령을 실행하거나 새 예외를 승인받지 않았다.

이 후보가 기존 실패와 다른 점은 **별도로 승인받을 사용자 컨텍스트와 신규 진단 목적**이다. 대상 클래스는 동일하므로 승인 없는 권한 우회로 실행해서는 안 된다. 소비된 agent session의 재시도로 포장하지 않고 현재 native03 결과/identity/consumed 상태를 그대로 보존한다. 새 진단조차 원하지 않으면 현 관측만으로 원인 미확정/접근 실패 상태를 유지한다.

## 현재 사용자가 할 일 / 실제 검증

지금 실행하거나 추가할 명령·그룹·권한은 없다. 필요한 사용자 조치는 위 **새 한정 진단 범위 결정**이며, 승인·독립 검토·PM 활성화 후에만 정확한 직접 실행 절차를 전달한다. 불필요한 현재 token 재확인, 492개 테스트, 동일 native 조회는 요청하지 않는다.

실제 이번 분석: AGENTS/PM prompt/3개 YAML의 현재 결과, 최신03/08/PM adoption 저장자료, 조율 원문 및 기존 token/group tool output 읽기; support의 고정 코드/오류 필드 해석을 PM이 전체 읽기·통합했다. 지원 Linnaeus는 상/gpt-6.1-sol/high 요청, actual unverified이며 완료 후 종료했다. Support는 새 token 증거 도착 전 작성됐으므로 그 미관측 서술은 이전 분석 경계이고, 현재 관측은 본 보고서가 분리 갱신한다. Support 파일을 소급 수정하지 않았다.

NOT_RUN: PM/지원의 새 host/CIM/token/account/ACL/runtime/probe, 후보 명령, 관리자 재실행, 보안 설정 변경, 설치, pytest·코드 실행기/PSJS parser, grant reset/retry/우회, Commit/Push/배포. 과거 external492 PASS와 완료 리뷰는 이번 실행 결과로 적지 않는다. 이번 변경의 실제 DATA 상태 검사 및 diff 검사 결과는 대응 인계·PM receipt에 기록한다.

별도 미래 Git 요청은 `PM-phase3-conditional-git-authority-20261005-01.md`에 정확한 직접 인간 원문과 조건부 답변을 기록했다. Phase3 전체 독립 검증·최종 승인 전에는 Commit/Push하지 않는다. 다음 담당은 기존 조율 스레드/사용자 결정과 기존 PM이며, 다른 완료 역할을 일반 계속 지시로 재개하지 않는다.
