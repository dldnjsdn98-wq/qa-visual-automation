# SOURCE PREPARATION ONLY until independent08 review and PM exact activation.
$ErrorActionPreference='Stop'
$root='C:/Dev/qa-visual-automation';$source=$root+'/backend/dev/isolated-db/host-auth-20261018-01'
$old=$root+'/backend/dev/isolated-db/start-20261018-01'
$evidence=$root+'/.orchestration/reports/BACKEND-OCR-001-03-isolated-db-host-auth-20261018-01'
$python=$root+'/.venv/Scripts/python.exe'
$pwsh='C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/powershell/pwsh.exe'
$result=[ordered]@{stage='isolated-db-host-auth';status='STOP_NO_START';claim_created=$false;check_run=$null
    db_run='c85d2ff4075a401a99823b6cd657459e';target='ISOLATED_5434';process=$null;child=$null;wrapper_exit=4}
$psi=$null;$reply=$null
try{
    if($PSVersionTable.PSVersion.Major -lt 7 -or [Environment]::ProcessPath.Replace('\','/') -ine $pwsh -or
        $PSScriptRoot.Replace('\','/').TrimEnd('/') -ine $source){throw 'FIXED_EXISTING_PS7_REQUIRED'}
    # Manifest is pinned separately in this entry point. No credential file hash/content read here.
    $manifest=$source+'/input-pins.json'
    if((Get-FileHash -LiteralPath $manifest -Algorithm SHA256).Hash.ToLowerInvariant() -cne 'c6bf04110baa23ce92768e72aa1ad998ff6d0d484fcf2e2dcaba8cfeba767a02'){throw 'INPUT_MANIFEST_CHANGED'}
    $pins=Get-Content -Raw -LiteralPath $manifest | ConvertFrom-Json
    foreach($pin in $pins.files){
        $path=[IO.Path]::GetFullPath($pin.path).Replace('\','/')
        if(-not ($path.StartsWith($root+'/',[StringComparison]::OrdinalIgnoreCase) -or [string]::Equals($path,$pwsh,[StringComparison]::OrdinalIgnoreCase))){throw 'INPUT_BOUNDARY'}
        $walk=$path
        while(-not [string]::IsNullOrEmpty($walk)){
            if(([IO.File]::GetAttributes($walk) -band [IO.FileAttributes]::ReparsePoint) -ne 0){throw 'INPUT_REPARSE'}
            $walk=[IO.Path]::GetDirectoryName($walk)
        }
        if((Get-Item -LiteralPath $path).Length -ne $pin.bytes -or (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant() -cne $pin.sha256){throw 'INPUT_PIN_CHANGED'}
    }
    . ($old+'/policy.ps1');. ($old+'/local-files.ps1');. ($old+'/credentials.ps1')
    . ($source+'/policy.ps1');. ($source+'/owned-child.ps1')
    foreach($p in @($manifest,($evidence+'/host-auth.claim'),($evidence+'/host-auth-result.json'),($old+'/.env.credentials.dpapi'))){Assert-IsolatedPlainPath $p}
    if((Test-Path -LiteralPath ($evidence+'/host-auth.claim')) -or (Test-Path -LiteralPath ($evidence+'/host-auth-result.json'))){throw 'EXISTING_CHECK_PRESERVE'}
    $credential=Get-Item -LiteralPath ($old+'/.env.credentials.dpapi')
    if($credential.Length -ne 712){throw 'ADOPTED_CREDENTIAL_METADATA_CHANGED'}
    $startReceipt=Get-Content -Raw -LiteralPath ($root+'/.orchestration/reports/BACKEND-OCR-001-03-isolated-db-start-20261018-01/start-result.json') | ConvertFrom-Json
    if($startReceipt.status -cne 'STARTED_SELECT1_AND_HOST_TCP_CONFIRMED' -or $startReceipt.run -cne $result.db_run -or
        $startReceipt.container_id -cne '3f93f17d465f8d4ea54f31a9e49a297e7304f3173c20504da7df54e6dab7b506'){throw 'ADOPTED_START_MISMATCH'}
    $result.check_run=[guid]::NewGuid().ToString('N')
    $s=[IO.File]::Open(($evidence+'/host-auth.claim'),[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None)
    $result.claim_created=$true
    try{$b=[Text.UTF8Encoding]::new($false).GetBytes($result.check_run+'|ONE_HOST_AUTH_NO_RETRY');$s.Write($b,0,$b.Length);$s.Flush($true)}finally{$s.Dispose()}
    $psi=[Diagnostics.ProcessStartInfo]::new();$psi.FileName=$python;$psi.WorkingDirectory=$root
    $psi.UseShellExecute=$false;$psi.CreateNoWindow=$true;$psi.RedirectStandardOutput=$true;$psi.RedirectStandardError=$true
    foreach($arg in @('-I','-S','-B',($source+'/check_host_auth.py'))){$psi.ArgumentList.Add($arg)}
    $null=Set-HostAuthChildControls -Environment $psi.Environment -CheckRun $result.check_run
    $null=Set-IsolatedBackendEnvironment -StartInfo $psi
    if(-not (Test-HostAuthChildTarget $psi.Environment)){throw 'CHILD_TARGET_INVALID'}
    $reply=Invoke-HostAuthChild -StartInfo $psi
    $result.process=$reply.record
    $final=Resolve-HostAuthReply -Reply $reply -CheckRun $result.check_run
    $result.status=$final.status;$result.child=$final.child
    $result.wrapper_exit=if($final.accepted){0}else{2}
    $reply=$null
}catch{$result.status='STOP_ERROR_PRESERVE';$result.wrapper_exit=2}
finally{if($null -ne $psi){$null=$psi.Environment.Remove('POSTGRES_PASSWORD')};$reply=$null}
$json=$result | ConvertTo-Json -Depth 7 -Compress
if($result.claim_created){
    try{Write-IsolatedNewUtf8 -Path ($evidence+'/host-auth-result.json') -Text $json}
    catch{$result.status='STOP_RECEIPT_UNCERTAIN';$result.wrapper_exit=4;$json=$result | ConvertTo-Json -Depth 7 -Compress}
}
# OUT-01 prevention: ONE canonical JSON output, no exit marker or task-return echo.
Write-Output $json
exit $result.wrapper_exit
