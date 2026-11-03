# SOURCE/PURE only until independent08 review and separate PM exact activation.
$ErrorActionPreference='Stop'
$root='C:/Dev/qa-visual-automation';$source=$root+'/backend/dev/isolated-db/api-health-20261018-01'
$evidence=$root+'/.orchestration/reports/BACKEND-OCR-001-03-api-health-20261018-01'
$old=$root+'/backend/dev/isolated-db/start-20261018-01'
$python=$root+'/.venv/Scripts/python.exe'
$pwsh='C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/powershell/pwsh.exe'
$result=[ordered]@{stage='isolated-api-health';status='STOP_NO_START';claim_created=$false;health_run=$null
    target='ISOLATED_5434';endpoint='LOOPBACK_HEALTH_8003';credential_mode='NONSECRET_SENTINEL';database_readiness='NOT_TESTED'
    health_observation='UNKNOWN';lifecycle_complete=$false;no_retry=$true;process=$null;child=$null;wrapper_exit=4}
$reply=$null;$psi=$null
try{
    if($PSVersionTable.PSVersion.Major -lt 7 -or [Environment]::ProcessPath.Replace('\','/') -ine $pwsh -or
        $PSScriptRoot.Replace('\','/').TrimEnd('/') -ine $source){throw 'FIXED_PS7_REQUIRED'}
    $manifest=$source+'/input-pins.json'
    if((Get-FileHash -LiteralPath $manifest -Algorithm SHA256).Hash.ToLowerInvariant() -cne '64a158516c998440d6afb42c096735c9e021e79429267c2bd6ffddbb78c098ed'){throw 'MANIFEST_CHANGED'}
    $pins=Get-Content -Raw -LiteralPath $manifest|ConvertFrom-Json
    foreach($pin in $pins.files){
        $p=[IO.Path]::GetFullPath($pin.path).Replace('\','/')
        if($p.EndsWith('.dpapi',[StringComparison]::OrdinalIgnoreCase) -or (-not $p.StartsWith($root+'/',[StringComparison]::OrdinalIgnoreCase) -and $p -ine $pwsh)){throw 'PIN_BOUNDARY'}
        $walk=$p
        while(-not [string]::IsNullOrEmpty($walk)){
            if(([IO.File]::GetAttributes($walk) -band [IO.FileAttributes]::ReparsePoint) -ne 0){throw 'PIN_REPARSE'}
            $walk=[IO.Path]::GetDirectoryName($walk)
        }
        if((Get-Item -LiteralPath $p).Length -ne $pin.bytes -or (Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLowerInvariant() -cne $pin.sha256){throw 'PIN_CHANGED'}
    }
    . ($old+'/policy.ps1');. ($old+'/local-files.ps1')
    . ($source+'/policy.ps1')
    . ($root+'/backend/dev/isolated-db/host-auth-20261018-01/owned-child.ps1')
    foreach($p in @(($evidence+'/api-health.claim'),($evidence+'/api-health-result.json'),($source+'/UNUSED-BYTECODE-CACHE'),($root+'/storage/prototype-api-health-20261018-01'))){
        Assert-IsolatedPlainPath $p
        if(Test-Path -LiteralPath $p){throw 'EXISTING_TARGET_PRESERVE'}
    }
    if(-not [IO.Directory]::Exists($evidence)){throw 'EVIDENCE_DIRECTORY_REQUIRED'}
    $applied=Get-Content -Raw -LiteralPath ($root+'/.orchestration/reports/BACKEND-OCR-001-03-schema-apply-20261018-01/schema-apply-result.json')|ConvertFrom-Json
    if($applied.database_outcome -cne 'COMMITTED' -or $applied.apply_run -cne 'c9e2416d56084c0e9fb2428c7d67eeac' -or
        $applied.status -cne 'COMMIT_CONFIRMED_PRECOMMIT_SCHEMA_VERIFIED' -or $applied.no_retry -ne $true){throw 'ADOPTED_APPLY_MISMATCH'}
    $result.health_run=[guid]::NewGuid().ToString('N')
    $stream=[IO.File]::Open(($evidence+'/api-health.claim'),[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None)
    $result.claim_created=$true
    try{$bytes=[Text.UTF8Encoding]::new($false).GetBytes($result.health_run+'|ONE_HEALTH_NO_RETRY');$stream.Write($bytes,0,$bytes.Length);$stream.Flush($true)}finally{$stream.Dispose()}
    $psi=[Diagnostics.ProcessStartInfo]::new();$psi.FileName=$python;$psi.WorkingDirectory=$root
    $psi.UseShellExecute=$false;$psi.CreateNoWindow=$true;$psi.RedirectStandardOutput=$true;$psi.RedirectStandardError=$true
    foreach($arg in @('-I','-S','-B',($source+'/health.py'))){$psi.ArgumentList.Add($arg)}
    $null=Set-HealthChildEnvironment $psi.Environment $result.health_run
    if(-not (Test-HealthChildEnvironment $psi.Environment $result.health_run)){throw 'CHILD_ENV_INVALID'}
    # Exact sealed process monitor reused unchanged; no new runner/process design.
    $reply=Invoke-HostAuthChild -StartInfo $psi
    $result.process=$reply.record
    $final=Resolve-HealthReply $reply $result.health_run
    $result.status=$final.status;$result.health_observation=$final.health_observation
    $result.lifecycle_complete=$final.lifecycle_complete;$result.child=$final.child
    $result.wrapper_exit=if($final.accepted){0}else{2};$reply=$null
}catch{$result.status='STOP_ERROR_PRESERVE';$result.wrapper_exit=2}
finally{if($null -ne $psi){$null=$psi.Environment.Remove('POSTGRES_PASSWORD')};$reply=$null}
$json=$result|ConvertTo-Json -Depth 7 -Compress
if($result.claim_created){
    try{Write-IsolatedNewUtf8 -Path ($evidence+'/api-health-result.json') -Text $json}
    catch{$null=Set-HealthPublicationFailure $result;$json=$result|ConvertTo-Json -Depth 7 -Compress}
}
Write-Output $json
exit $result.wrapper_exit
