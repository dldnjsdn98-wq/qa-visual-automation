# Definitions only. Public pinning and bounded evidence publication; no tests at import.
$script:DiagRoot='C:/Dev/qa-visual-automation'
$script:DiagSource=$script:DiagRoot+'/backend/dev/isolated-db/api-ready-observation-20261025-01'
$script:DiagEvidence=$script:DiagRoot+'/.orchestration/reports/BACKEND-OCR-001-03-api-ready-observation-20261025-01'
$script:DiagExecutor='C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/powershell/pwsh.exe'
function Get-DiagCleanEnvironment {
param([ValidateSet('python','powershell')][string]$Kind)
$names=if($Kind -eq 'python'){@('SystemRoot','WINDIR','PATH','TEMP','TMP','USERPROFILE','LOCALAPPDATA','APPDATA','PROGRAMDATA')}else{@('SystemRoot','WINDIR','TEMP','TMP')}
$envValues=[ordered]@{}
foreach($name in $names){$value=[Environment]::GetEnvironmentVariable($name);if($null -ne $value){$envValues[$name]=$value}}
foreach($name in @('SystemRoot','WINDIR','TEMP','TMP')){if(-not $envValues.Contains($name) -or [string]::IsNullOrWhiteSpace($envValues[$name])){throw 'DIAG_ENVIRONMENT'}}
if($Kind -eq 'python'){$envValues['PYTEST_DISABLE_PLUGIN_AUTOLOAD']='1';$envValues['PYTHONDONTWRITEBYTECODE']='1';$envValues['PYTEST_ADDOPTS']='';$envValues['PYTEST_PLUGINS']=''}
return $envValues
}
function Get-DiagEnvironmentHash {
param([object]$Values)
$sha=[Security.Cryptography.SHA256]::Create()
try{return [Convert]::ToHexString($sha.ComputeHash([Text.UTF8Encoding]::new($false).GetBytes(($Values|ConvertTo-Json -Compress)))).ToLowerInvariant()}finally{$sha.Dispose()}
}
function Assert-DiagPublicFile {
param([string]$Path)
if($Path.EndsWith('.dpapi',[StringComparison]::OrdinalIgnoreCase) -or [IO.Path]::GetFullPath($Path).Replace('\','/') -cne $Path -or (-not $Path.StartsWith($script:DiagRoot+'/',[StringComparison]::OrdinalIgnoreCase) -and $Path -ine $script:DiagExecutor)){throw 'DIAG_PUBLIC_BOUNDARY'}
$walk=$Path
while(-not [string]::IsNullOrEmpty($walk)){$item=Get-Item -LiteralPath $walk -Force -ErrorAction Stop;if(($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0){throw 'DIAG_PUBLIC_REPARSE'};$next=[IO.Path]::GetDirectoryName($walk);if($next -eq $walk){break};$walk=$next}
if((Get-Item -LiteralPath $Path).PSIsContainer){throw 'DIAG_FILE_REQUIRED'}
}
function Assert-DiagValidationPins {
param([string]$PinsSha256)
if([Environment]::ProcessPath.Replace('\','/') -ine $script:DiagExecutor -or (Get-Location).Path.Replace('\','/') -ine $script:DiagRoot -or $PinsSha256 -cnotmatch '\A[0-9a-f]{64}\z'){throw 'DIAG_FIXED_CONTEXT'}
$path=$script:DiagSource+'/public-pins.json';Assert-DiagPublicFile $path
if((Get-FileHash -LiteralPath $path).Hash.ToLowerInvariant() -cne $PinsSha256){throw 'DIAG_MANIFEST_CHANGED'}
$pins=Get-Content -LiteralPath $path -Raw|ConvertFrom-Json
foreach($pin in $pins.files){Assert-DiagPublicFile $pin.path;if((Get-Item -LiteralPath $pin.path).Length -ne $pin.bytes -or (Get-FileHash -LiteralPath $pin.path).Hash.ToLowerInvariant() -cne $pin.sha256){throw 'DIAG_PUBLIC_PIN_CHANGED'}}
foreach($kind in @('python','powershell')){if((Get-DiagEnvironmentHash (Get-DiagCleanEnvironment $kind)) -cne $pins.environment_hashes.$kind){throw 'DIAG_ENVIRONMENT_CHANGED'}}
$missing=$script:DiagRoot+'/tests/backend/fixtures/ready_exit_missing_target.ps1'
Assert-DiagPublicFile ($script:DiagRoot+'/tests/backend/fixtures/ready_exit_stub.ps1')
if(Test-Path -LiteralPath $missing -ErrorAction Stop){throw 'DIAG_FIXED_MISSING_PRESENT'}
return $pins
}
function Write-DiagNewEvidence {
param([string]$Name,[object]$Value)
if($Name -cnotmatch '\A(?:python|ps)-01\.(?:claim|result\.json)\z'){throw 'DIAG_EVIDENCE_NAME'}
$path=$script:DiagEvidence+'/'+$Name
$s=[IO.File]::Open($path,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None)
try{$bytes=[Text.UTF8Encoding]::new($false).GetBytes(($Value|ConvertTo-Json -Depth 15 -Compress));$s.Write($bytes,0,$bytes.Length);$s.Flush($true)}finally{$s.Dispose()}
}
