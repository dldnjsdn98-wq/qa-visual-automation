# SOURCE ONLY until independent08 source/command review and exact PM activation.
param([string]$ActivationSha256='')
$ErrorActionPreference='Stop'
$root='C:/Dev/qa-visual-automation';$source=$root+'/backend/dev/isolated-db/api-ready-20261023-01'
$evidence=$root+'/.orchestration/reports/BACKEND-OCR-001-03-api-ready-20261023-01'
$pwsh='C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/powershell/pwsh.exe'
$python=$root+'/.venv/Scripts/python.exe';$old=$root+'/backend/dev/isolated-db/start-20261018-01'
$result=[ordered]@{scope='API_READY';status='STOP_NO_START';cycle=$null;attempt=$null;grant_id=$null;claim_created=$false;no_automatic_retry=$true;max_purpose_attempts=2;manifest_sha256='a1658704874abdbc3e6efbe04c1d240ff72b178b40ffb3c83de8b67d5849865d';health_observation='UNKNOWN';lifecycle_complete=$false;process=$null;child=$null;wrapper_exit=2}
$psi=$null;$reply=$null;$receiptPath=$null
function Assert-ReadyPublicPath {
param([string]$Path)
if($Path.EndsWith('.dpapi',[StringComparison]::OrdinalIgnoreCase)){throw 'SECRET_PIN_FORBIDDEN'}
$full=[IO.Path]::GetFullPath($Path).Replace('\','/')
if($full -ine $Path -or (-not $full.StartsWith($root+'/',[StringComparison]::OrdinalIgnoreCase) -and $full -ine $pwsh)){throw 'PUBLIC_PATH_BOUNDARY'}
$walk=$full
while(-not [string]::IsNullOrWhiteSpace($walk)){if(([IO.File]::GetAttributes($walk) -band [IO.FileAttributes]::ReparsePoint) -ne 0){throw 'PUBLIC_REPARSE'};$walk=[IO.Path]::GetDirectoryName($walk)}
}
try{
if([Environment]::ProcessPath.Replace('\','/') -ine $pwsh -or (Get-Location).Path.Replace('\','/') -ine $root -or $PSScriptRoot.Replace('\','/') -ine $source){throw 'FIXED_CONTEXT'}
if($ActivationSha256 -cnotmatch '\A[0-9a-f]{64}\z'){throw 'ACTIVATION_REQUIRED'}
$activation=$root+'/.orchestration/handoffs/PM-api-ready-exact-activation-20261023-01.json'
Assert-ReadyPublicPath $activation;Assert-ReadyPublicPath ($source+'/check.ps1');Assert-ReadyPublicPath ($source+'/input-pins.json')
if((Get-FileHash -LiteralPath $activation -Algorithm SHA256).Hash.ToLowerInvariant() -cne $ActivationSha256){throw 'ACTIVATION_CHANGED'}
$a=Get-Content -Raw -LiteralPath $activation|ConvertFrom-Json
if($a.scope -cne 'API_READY_EXACT_ONE_ATTEMPT' -or $a.execution_authorized -isnot [bool] -or -not $a.execution_authorized -or $a.cycle -cnotmatch '\A[0-9a-f]{32}\z' -or $a.grant_id -cnotmatch '\A[0-9a-f]{32}\z' -or ($a.attempt -isnot [int] -and $a.attempt -isnot [long]) -or $a.attempt -notin @(1,2) -or $a.manifest_sha256 -cne $result.manifest_sha256 -or $a.entry_sha256 -cne (Get-FileHash -LiteralPath ($source+'/check.ps1') -Algorithm SHA256).Hash.ToLowerInvariant()){throw 'ACTIVATION_SCOPE'}
$manifest=$source+'/input-pins.json'
if((Get-FileHash -LiteralPath $manifest -Algorithm SHA256).Hash.ToLowerInvariant() -cne $result.manifest_sha256){throw 'MANIFEST_CHANGED'}
$pins=Get-Content -Raw -LiteralPath $manifest|ConvertFrom-Json
foreach($pin in $pins.files){
$p=[IO.Path]::GetFullPath($pin.path).Replace('\','/')
if($p.EndsWith('.dpapi',[StringComparison]::OrdinalIgnoreCase) -or (-not $p.StartsWith($root+'/',[StringComparison]::OrdinalIgnoreCase) -and $p -ine $pwsh)){throw 'PIN_BOUNDARY'}
$walk=$p
while(-not [string]::IsNullOrEmpty($walk)){if(([IO.File]::GetAttributes($walk) -band [IO.FileAttributes]::ReparsePoint) -ne 0){throw 'PIN_REPARSE'};$walk=[IO.Path]::GetDirectoryName($walk)}
if((Get-Item -LiteralPath $p).Length -ne $pin.bytes -or (Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLowerInvariant() -cne $pin.sha256){throw 'PIN_CHANGED'}
}
. ($old+'/policy.ps1');. ($old+'/local-files.ps1');. ($source+'/policy.ps1')
. ($root+'/backend/dev/isolated-db/host-auth-20261018-01/owned-child.ps1')
$result.cycle=$a.cycle;$result.attempt=$a.attempt;$result.grant_id=$a.grant_id
$suffix=if($a.attempt -eq 1){'01'}else{'02'}
$claim=$evidence+'/actual-'+$suffix+'.claim';$receiptPath=$evidence+'/actual-'+$suffix+'-result.json'
$reply=Invoke-ReadyOrderedPreparation -PublicCheck {
foreach($p in @($claim,$receiptPath,($source+'/UNUSED-BYTECODE-CACHE'),($root+'/storage/prototype-api-ready-20261023-01'))){Assert-IsolatedPlainPath $p;if(Test-Path -LiteralPath $p){throw 'EXISTING_TARGET_PRESERVE'}}
Assert-IsolatedPlainPath $evidence
if(-not [IO.Directory]::Exists($evidence)){throw 'EVIDENCE_PARENT_REQUIRED'}
if($a.attempt -eq 2){
$previousPath=$evidence+'/actual-01-result.json';Assert-ReadyPublicPath $previousPath
if($a.previous_result_sha256 -cnotmatch '\A[0-9a-f]{64}\z' -or (Get-FileHash -LiteralPath $previousPath -Algorithm SHA256).Hash.ToLowerInvariant() -cne $a.previous_result_sha256){throw 'PREVIOUS_RESULT_CHANGED'}
$previous=Get-Content -Raw -LiteralPath ($evidence+'/actual-01-result.json')|ConvertFrom-Json
if($a.remaining_attempt_disposition -isnot [string] -or [string]::IsNullOrWhiteSpace($a.remaining_attempt_disposition) -or $previous.cycle -cne $a.cycle -or $previous.manifest_sha256 -cne $result.manifest_sha256 -or $previous.wrapper_exit -eq 0 -or $previous.process.parent_exit_confirmed -ne $true -or $previous.process.streams_drained -ne $true -or $null -eq $previous.child -or ($previous.child.connect_attempts -gt 0 -and $previous.child.connection_closed -ne $true)){throw 'NO_SAFE_REMAINING_ATTEMPT'}
}elseif((Test-Path -LiteralPath ($evidence+'/actual-02.claim')) -or (Test-Path -LiteralPath ($evidence+'/actual-02-result.json'))){throw 'OLD_SECOND_ATTEMPT_PRESERVE'}
return $true
} -Secret {
$s=[IO.File]::Open($claim,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None);$result.claim_created=$true
try{$b=[Text.UTF8Encoding]::new($false).GetBytes($a.cycle+'|API_READY_ATTEMPT_'+$suffix);$s.Write($b,0,$b.Length);$s.Flush($true)}finally{$s.Dispose()}
$script:psi=[Diagnostics.ProcessStartInfo]::new();$psi.FileName=$python;$psi.WorkingDirectory=$root;$psi.UseShellExecute=$false;$psi.CreateNoWindow=$true;$psi.RedirectStandardOutput=$true;$psi.RedirectStandardError=$true
foreach($arg in @('-I','-S','-B',($source+'/ready.py'))){$psi.ArgumentList.Add($arg)}
. ($old+'/credentials.ps1')
$null=Set-IsolatedBackendEnvironment -StartInfo $psi
} -Prepare {
$null=Complete-ReadyEnvironment $psi.Environment $a.cycle
return (Test-ReadyEnvironment $psi.Environment $a.cycle)
} -Start {Invoke-HostAuthChild -StartInfo $psi}
$result.process=$reply.record
$final=Resolve-ReadyReply $reply $a.cycle
$result.status=$final.status;$result.health_observation=$final.health_observation;$result.lifecycle_complete=$final.lifecycle_complete;$result.child=$final.child
$result.wrapper_exit=if($final.accepted){0}else{2};$reply=$null
}catch{$result.status='STOP_ERROR_PRESERVE';$result.wrapper_exit=2}
finally{if($null -ne $psi){$null=$psi.Environment.Remove('POSTGRES_PASSWORD')};$reply=$null}
$json=$result|ConvertTo-Json -Depth 7 -Compress
if($result.claim_created){
try{Write-IsolatedNewUtf8 -Path $receiptPath -Text $json}
catch{$null=Set-ReadyPublicationFailure $result;$json=$result|ConvertTo-Json -Depth 7 -Compress}
}
Write-Output $json
exit $result.wrapper_exit
