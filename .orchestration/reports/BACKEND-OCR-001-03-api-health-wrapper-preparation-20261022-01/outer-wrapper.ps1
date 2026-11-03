# SOURCE ONLY. Do not execute, dot-source, parse or behavior-test this preparation.
# Future execution needs independent08 delta review and PM exact disposition.
param([string]$ActivationSha256 = '')
$ErrorActionPreference='Stop'
$root='C:/Dev/qa-visual-automation'
$source=$root+'/backend/dev/isolated-db/api-health-20261018-01'
$own=$root+'/.orchestration/reports/BACKEND-OCR-001-03-api-health-wrapper-preparation-20261022-01'
$destination=$root+'/.orchestration/reports/BACKEND-OCR-001-03-api-health-wrapper-validation-20261022-01'
$activationPath=$root+'/.orchestration/handoffs/PM-api-health-wrapper-exact-activation-20261022-01.json'
$pwsh='C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/powershell/pwsh.exe'
$prior=$root+'/.orchestration/reports/BACKEND-OCR-001-03-api-health-20261018-01'
$stopPath=$root+'/.orchestration/reports/BACKEND-OCR-001-03-api-health-pure-exception-20261020-01/exception-result.json'
$stopHash='194f48260717a99e69a606a712e6d2d82f382600a0699929e995c9b46a57493c'
$r=[ordered]@{scope='CORRECTED_PURE_WRAPPER';status='STOP_PRECHECK';test_status='NOT_RUN';test_invocations=0
    test_returned_normally=$false;synchronous_invocation_ended=$false;test_exit=$null;test_elapsed_ms=$null
    test_exit_kind='IN_PROCESS_LOGICAL_NOT_NATIVE'
    stdout_pipeline_exact=@();result=$null;inputs=@();grant_id=$null;claim_created=$false
    prior_same_purpose_failures=2;prior_cycle='EXHAUSTED_PRESERVED';prior_exception_test_invocations=0
    prior_stop_path=$stopPath;prior_stop_sha256=$stopHash;runtime_activated=$false;hlt01='OPEN'
    requested_model='gpt-6.1-sol';requested_reasoning='medium';actual_model='unverified';wrapper_exit=2}
$reserved=$false;$watch=$null

function Get-RecordField {
    param([object]$Record,[string]$Name)
    if($Record -is [Collections.IDictionary]){
        $present=$Record.Contains($Name)
        $value=if($present){$Record[$Name]}else{$null}
    }elseif($Record -is [System.Management.Automation.PSCustomObject]){
        $properties=@($Record.PSObject.Properties|Where-Object Name -CEQ $Name)
        if($properties.Count -gt 1){throw 'RECORD_DUPLICATE_FIELD'}
        $present=$properties.Count -eq 1
        if($present -and $properties[0].MemberType -ne [Management.Automation.PSMemberTypes]::NoteProperty){throw 'RECORD_FIELD_KIND'}
        $value=if($present){$properties[0].Value}else{$null}
    }else{throw 'RECORD_TYPE'}
    return [pscustomobject]@{present=$present;value=$value}
}
function Convert-PinRecord {
    param([object]$Pin,[bool]$RequireBytes)
    $p=Get-RecordField $Pin 'path';$h=Get-RecordField $Pin 'sha256';$b=Get-RecordField $Pin 'bytes'
    if(-not $p.present -or $p.value -isnot [string] -or [string]::IsNullOrWhiteSpace($p.value) -or
       -not $h.present -or $h.value -isnot [string] -or $h.value -cnotmatch '\A[0-9a-f]{64}\z'){throw 'PIN_FIELDS'}
    if(($RequireBytes -and -not $b.present) -or ($b.present -and
       (($b.value -isnot [int] -and $b.value -isnot [long]) -or $b.value -lt 0))){throw 'PIN_SIZE'}
    return [ordered]@{path=$p.value;sha256=$h.value;has_bytes=$b.present;bytes=$b.value}
}
function Assert-PlainPath {
    param([string]$Path)
    # Reject credential names and out-of-bound paths BEFORE any metadata/hash.
    if($Path.EndsWith('.dpapi',[StringComparison]::OrdinalIgnoreCase)){throw 'CREDENTIAL_PATH'}
    $full=[IO.Path]::GetFullPath($Path).Replace('\','/')
    if($full -ine $Path -or (-not $full.StartsWith($root+'/',[StringComparison]::OrdinalIgnoreCase) -and $full -ine $pwsh)){throw 'PATH_BOUNDARY'}
    $walk=$full
    while(-not [string]::IsNullOrEmpty($walk)){
        if([IO.File]::Exists($walk) -or [IO.Directory]::Exists($walk)){
            if(([IO.File]::GetAttributes($walk) -band [IO.FileAttributes]::ReparsePoint) -ne 0){throw 'PATH_REPARSE'}
        }
        $walk=[IO.Path]::GetDirectoryName($walk)
    }
}
function Measure-PinnedFile {
    param([object]$Pin)
    Assert-PlainPath $Pin.path
    $item=Get-Item -LiteralPath $Pin.path
    if($item.PSIsContainer -or ($Pin.has_bytes -and $item.Length -ne $Pin.bytes)){throw 'PIN_SIZE_CHANGED'}
    $hash=(Get-FileHash -LiteralPath $Pin.path -Algorithm SHA256).Hash.ToLowerInvariant()
    if($hash -cne $Pin.sha256){throw 'PIN_HASH_CHANGED'}
    return [ordered]@{path=$Pin.path;bytes=$item.Length;sha256=$hash}
}
function Write-NewJson {
    param([string]$Path,[object]$Value)
    Assert-PlainPath $Path
    $stream=[IO.File]::Open($Path,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None)
    try{$bytes=[Text.UTF8Encoding]::new($false).GetBytes(($Value|ConvertTo-Json -Depth 8 -Compress));$stream.Write($bytes,0,$bytes.Length);$stream.Flush($true)}finally{$stream.Dispose()}
}
try{
    if((Get-Location).Path.Replace('\','/') -ine $root -or $PSScriptRoot.Replace('\','/') -ine $own -or
       $PSVersionTable.PSVersion.Major -lt 7 -or [Environment]::ProcessPath.Replace('\','/') -ine $pwsh){throw 'EXACT_EXECUTOR'}
    if($ActivationSha256 -cnotmatch '\A[0-9a-f]{64}\z'){throw 'ACTIVATION_REQUIRED'}
    $null=Measure-PinnedFile (Convert-PinRecord @{path=$activationPath;sha256=$ActivationSha256} $false)
    $a=Get-Content -Raw -LiteralPath $activationPath|ConvertFrom-Json
    if($a -isnot [System.Management.Automation.PSCustomObject] -or $a.scope -cne 'CORRECTED_PURE_WRAPPER_EXACT_ONE' -or
       $a.execution_authorized -isnot [bool] -or -not $a.execution_authorized -or
       ($a.max_test_invocations -isnot [int] -and $a.max_test_invocations -isnot [long]) -or $a.max_test_invocations -ne 1 -or
       $a.grant_id -isnot [string] -or $a.grant_id -cnotmatch '\A[0-9a-f]{32}\z' -or
       $a.wrapper_sha256 -isnot [string] -or $a.wrapper_sha256 -cnotmatch '\A[0-9a-f]{64}\z' -or
       $a.result_directory -cne $destination -or $a.prior_stop_sha256 -cne $stopHash){throw 'ACTIVATION_FIELDS'}
    $null=Measure-PinnedFile (Convert-PinRecord @{path=$own+'/outer-wrapper.ps1';sha256=$a.wrapper_sha256} $false)
    $r.grant_id=$a.grant_id
    Assert-PlainPath $destination
    if(Test-Path -LiteralPath $destination){throw 'EXISTING_RESULT_PRESERVE'}
    $null=[IO.Directory]::CreateDirectory($destination)
    Write-NewJson ($destination+'/wrapper.claim') ([ordered]@{grant_id=$a.grant_id;max_test_invocations=1;prior_stop_sha256=$stopHash;utc=[DateTimeOffset]::UtcNow.ToString('o')})
    $reserved=$true;$r.claim_created=$true
    $r.activation_path=$activationPath;$r.activation_sha256=$ActivationSha256
    $r.executor=$pwsh;$r.ps_version=$PSVersionTable.PSVersion.ToString();$r.cwd=$root
    $fixed=@(
        @{path=$source+'/test-pure.ps1';bytes=11453;sha256='30ba1207ffac846fb244f3db16cbd8b77c60795c2d74a798396a73f409eb5da4'},
        @{path=$source+'/check.ps1';bytes=4878;sha256='63d1a4d71333280b0f021ba6431d9694703a285d57e0282ef07675bf84bf870d'},
        @{path=$source+'/health.py';bytes=13876;sha256='2c0eec3de8c0c031d354de7b23b510939b49a74515a440a0cfbec1d76bd18dd2'},
        @{path=$source+'/policy.ps1';bytes=7487;sha256='13f7373a1c9d74ee12c83877bf9da5fd39baefc8fb7a0c1376761f9494b6937f'},
        @{path=$source+'/input-pins.json';bytes=24543;sha256='64a158516c998440d6afb42c096735c9e021e79429267c2bd6ffddbb78c098ed'},
        @{path=$root+'/.orchestration/reports/REVIEW-OCR-001-08-api-health-source-20261020-01.md';bytes=21509;sha256='7f1a01c6a54a77b3e6f023385ac25382201ef6c2997a95269fcc9e6e2df3158e'},
        @{path=$root+'/.orchestration/handoffs/REVIEW-OCR-001-08-api-health-source-20261020-01.md';bytes=6409;sha256='c474cf7d1fc3aefa07c10da94645db02fc61290c85283c66bdf67a13691f8bdb'})
    $supplemental=@(
        @{path=$prior+'/source-seal.json';bytes=3486;sha256='a8b6de0752bc080a12da79ff90bccbe11ef5970857a6b249f609bffc6bc019dd'},
        @{path=$root+'/.orchestration/reports/BACKEND-OCR-001-03-api-health-preparation-20261018-01.md';bytes=11037;sha256='b7acc03ca2f9526448009673d81734db0bcfffe6d5aa5a35c4df1307e625d427'},
        @{path=$root+'/.orchestration/handoffs/BACKEND-OCR-001-03-api-health-preparation-20261018-01.md';bytes=5584;sha256='85647e6d4c73586c909c866465744bd4a61f6f07f8c0d21cb0e3194785a65177'},
        @{path=$stopPath;bytes=2496;sha256=$stopHash})
    $inputs=@(foreach($pin in ($fixed+$supplemental)){Measure-PinnedFile (Convert-PinRecord $pin $true)})
    $stop=Get-Content -Raw -LiteralPath $stopPath|ConvertFrom-Json
    if($stop.status -cne 'STOP_PRECHECK_ERROR' -or $stop.exception_invocations -ne 0 -or $stop.test_started -ne $false){throw 'PRIOR_STOP_MISMATCH'}
    $manifest=Get-Content -Raw -LiteralPath ($source+'/input-pins.json')|ConvertFrom-Json
    $seal=Get-Content -Raw -LiteralPath ($prior+'/source-seal.json')|ConvertFrom-Json
    if($manifest.files -isnot [array] -or $manifest.files.Count -ne 142 -or $seal.files -isnot [array] -or $seal.files.Count -ne 15){throw 'BOUND_SET_SHAPE'}
    # Both record types are normalized before the shared size/hash/path guard.
    $inputs+=@(foreach($pin in (@($manifest.files)+@($seal.files))){Measure-PinnedFile (Convert-PinRecord $pin $true)})
    $r.inputs=$inputs
    $r.command="& 'C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-health-20261018-01/test-pure.ps1'"
    $r.test_start_utc=[DateTimeOffset]::UtcNow.ToString('o');$watch=[Diagnostics.Stopwatch]::StartNew()
    $r.test_status='UNKNOWN';$r.test_invocations=1
    try{
        # SINGLE test-call site. No retries, hidden targeted calls or runtime launch.
        $output=@(& ($source+'/test-pure.ps1'))
        $r.test_returned_normally=$true;$r.stdout_pipeline_exact=$output
        if($output.Count -ne 1 -or $output[0] -isnot [string]){throw 'PURE_OUTPUT_INVALID'}
        $result=$output[0]|ConvertFrom-Json
        if($result.scope -cne 'PS_PURE_AND_STATIC_ONLY' -or ($result.failed -isnot [int] -and $result.failed -isnot [long]) -or $result.failed -ne 0 -or
           ($result.passed -isnot [int] -and $result.passed -isnot [long]) -or $result.passed -lt 1){throw 'PURE_RESULT_INVALID'}
        $r.result=$result;$r.test_status='PASS';$r.test_exit=0;$r.status='PURE_COMPLETE_PENDING_08';$r.wrapper_exit=0
    }catch{
        $r.status='STOP_TEST_FAILURE_OR_UNKNOWN';$r.wrapper_exit=1
        if($_.Exception.Message -match '\AHEALTH_PURE_FAILED_[A-Za-z0-9_.]+\z'){
            $r.test_status='FAIL';$r.test_exit=1;$r.failure=$_.Exception.Message
        }else{$r.test_status='UNKNOWN';$r.test_exit=$null;$r.failure='PURE_EXCEPTION_OR_INVALID_OUTPUT'}
    }finally{
        $watch.Stop();$r.test_elapsed_ms=$watch.ElapsedMilliseconds
        $r.test_end_utc=[DateTimeOffset]::UtcNow.ToString('o');$r.synchronous_invocation_ended=$true
    }
}catch{
    if($r.test_invocations -eq 0){
        $r.status='STOP_PRECHECK';$r.test_status='NOT_RUN';$r.failure='PRECHECK_ERROR_PRESERVE_NO_RETRY'
    }else{
        $r.status='STOP_POSTCALL_UNKNOWN';$r.test_status='UNKNOWN';$r.test_exit=$null;$r.failure='POSTCALL_ERROR_PRESERVE_NO_RETRY'
    }
    $r.wrapper_exit=2
}finally{
    if($reserved){
        try{Write-NewJson ($destination+'/wrapper-result.json') $r}
        catch{$r.status='STOP_PUBLICATION_UNCERTAIN';$r.wrapper_exit=4}
    }
}
# Before reservation, invalid executor/activation/existing-path errors emit only
# this sanitized STOP/NOT_RUN JSON. Caller must retain it; no unauthorized writes.
Write-Output ($r|ConvertTo-Json -Depth 8 -Compress)
exit $r.wrapper_exit
