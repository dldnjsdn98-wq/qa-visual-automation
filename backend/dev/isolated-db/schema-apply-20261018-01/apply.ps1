# SOURCE/PURE only until independent08 and separate PM exact DDL activation.
$ErrorActionPreference='Stop'
$root='C:/Dev/qa-visual-automation';$source=$root+'/backend/dev/isolated-db/schema-apply-20261018-01'
$old=$root+'/backend/dev/isolated-db/start-20261018-01'
$evidence=$root+'/.orchestration/reports/BACKEND-OCR-001-03-schema-apply-20261018-01'
$python=$root+'/.venv/Scripts/python.exe'
$pwsh='C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/powershell/pwsh.exe'
$result=[ordered]@{stage='isolated-db-schema-apply';status='STOP_NO_START';claim_created=$false;apply_run=$null
    db_run='c85d2ff4075a401a99823b6cd657459e';target='ISOLATED_5434';revision='0004_phase3_ocr_verification'
    baseline_verified=$false;system_integrity='UNVERIFIED';ddl_scope='FRESH_ISOLATED_SCHEMA_ONLY'
    database_outcome='NOT_STARTED';no_retry=$true;process=$null;child=$null;wrapper_exit=4}
$psi=$null;$reply=$null
try{
    if($PSVersionTable.PSVersion.Major -lt 7 -or [Environment]::ProcessPath.Replace('\','/') -ine $pwsh -or
        $PSScriptRoot.Replace('\','/').TrimEnd('/') -ine $source){throw 'FIXED_EXISTING_PS7_REQUIRED'}
    $manifest=$source+'/input-pins.json'
    if((Get-FileHash -LiteralPath $manifest -Algorithm SHA256).Hash.ToLowerInvariant() -cne '4563d612b6c8145009a2121bae1b298ea5a0bfe50b3e9b460cca38e5dd9fd00b'){throw 'INPUT_MANIFEST_CHANGED'}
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
    $entries=@(Get-ChildItem -LiteralPath ($root+'/backend/migrations/versions') -Force | ForEach-Object {
        @{name=$_.Name;is_directory=[bool]$_.PSIsContainer;is_reparse=[bool](($_.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0)}
    })
    if(-not (Test-ApplyRevisionEntries $entries)){throw 'REVISION_DIRECTORY_CHANGED'}
    Assert-IsolatedPlainPath ($source+'/UNUSED-BYTECODE-CACHE')
    if(Test-Path -LiteralPath ($source+'/UNUSED-BYTECODE-CACHE')){throw 'BYTECODE_REDIRECT_MUST_BE_ABSENT'}
    foreach($p in @($manifest,($evidence+'/schema-apply.claim'),($evidence+'/schema-apply-result.json'),($old+'/.env.credentials.dpapi'))){Assert-IsolatedPlainPath $p}
    if((Test-Path -LiteralPath ($evidence+'/schema-apply.claim')) -or (Test-Path -LiteralPath ($evidence+'/schema-apply-result.json'))){throw 'EXISTING_APPLY_PRESERVE'}
    if(-not [IO.Directory]::Exists($evidence)){throw 'EVIDENCE_DIRECTORY_REQUIRED'}
    if((Get-Item -LiteralPath ($old+'/.env.credentials.dpapi')).Length -ne 712){throw 'CREDENTIAL_METADATA_CHANGED'}
    $obs=Get-Content -Raw -LiteralPath ($root+'/.orchestration/reports/BACKEND-OCR-001-03-schema-admission-20261018-01/schema-admission-result.json') | ConvertFrom-Json
    if($obs.status -cne 'NO_APPLICATION_SCHEMA_OBJECTS_OBSERVED' -or $obs.check_run -cne '271db6bce05747e58c41c10b14cd66e3' -or
        $obs.db_run -cne $result.db_run -or $obs.wrapper_exit -ne 0 -or $obs.baseline_verified -ne $false -or
        $obs.system_integrity -cne 'UNVERIFIED' -or $obs.ddl_authorized -ne $false){throw 'ADOPTED_OBSERVATION_MISMATCH'}
    $result.apply_run=[guid]::NewGuid().ToString('N')
    $s=[IO.File]::Open(($evidence+'/schema-apply.claim'),[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None)
    $result.claim_created=$true
    try{$b=[Text.UTF8Encoding]::new($false).GetBytes($result.apply_run+'|ONE_SCHEMA_APPLY_NO_RETRY');$s.Write($b,0,$b.Length);$s.Flush($true)}finally{$s.Dispose()}
    $psi=[Diagnostics.ProcessStartInfo]::new();$psi.FileName=$python;$psi.WorkingDirectory=$root
    $psi.UseShellExecute=$false;$psi.CreateNoWindow=$true;$psi.RedirectStandardOutput=$true;$psi.RedirectStandardError=$true
    foreach($arg in @('-I','-S','-B',($source+'/apply_schema.py'))){$psi.ArgumentList.Add($arg)}
    $null=Set-ApplyChildControls -Environment $psi.Environment -ApplyRun $result.apply_run
    $null=Set-IsolatedBackendEnvironment -StartInfo $psi
    if(-not (Test-ApplyChildTarget $psi.Environment)){throw 'CHILD_TARGET_INVALID'}
    $result.database_outcome='UNKNOWN'
    $reply=Invoke-SchemaApplyChild -StartInfo $psi
    $result.process=$reply.record
    $final=Resolve-ApplyReply -Reply $reply -ApplyRun $result.apply_run
    $result.status=$final.status;$result.database_outcome=$final.database_outcome;$result.child=$final.child
    $result.wrapper_exit=if($final.accepted){0}else{2}
    $reply=$null
}catch{$result.status='STOP_ERROR_PRESERVE';$result.wrapper_exit=2}
finally{if($null -ne $psi){$null=$psi.Environment.Remove('POSTGRES_PASSWORD')};$reply=$null}
$json=$result | ConvertTo-Json -Depth 8 -Compress
if($result.claim_created){
    try{Write-IsolatedNewUtf8 -Path ($evidence+'/schema-apply-result.json') -Text $json}
    catch{$null=Set-ApplyPublicationFailure -Result $result;$json=$result | ConvertTo-Json -Depth 8 -Compress}
}
Write-Output $json
exit $result.wrapper_exit
