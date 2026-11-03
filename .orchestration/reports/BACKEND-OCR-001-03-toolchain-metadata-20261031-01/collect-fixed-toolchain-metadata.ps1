[CmdletBinding()]
param([Parameter(Mandatory)][ValidatePattern('^[a-f0-9]{64}$')][string]$PlanSha256)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$qaRoot='C:/Dev/qa-visual-automation'
$qaOwn=Join-Path $qaRoot '.orchestration/reports/BACKEND-OCR-001-03-toolchain-metadata-20261031-01'
$qaPlanPath=Join-Path $qaOwn 'collector-plan.json'
$qaRun=Join-Path $qaOwn 'execution-1'
$qaReceipt=Join-Path $qaOwn 'toolchain-metadata-candidate.json'
$qaEncoding=[Text.UTF8Encoding]::new($false,$true)
$script:qaFailureCode='PREFLIGHT_UNKNOWN'
function Stop-Safe([string]$Code){$script:qaFailureCode=$Code;throw 'SAFE_COLLECTION_STOP'}
function New-SafeJson($Path,$Value){
    $bytes=$qaEncoding.GetBytes(($Value|ConvertTo-Json -Depth 20)+[Environment]::NewLine)
    if($bytes.Length -gt 32768){Stop-Safe 'SANITIZED_RECEIPT_BOUND'}
    $file=[IO.File]::Open($Path,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
    try{$file.Write($bytes,0,$bytes.Length);$file.Flush($true)}finally{$file.Dispose()}
}
function Assert-NonReparse([string]$Path,[bool]$Directory){
    $script:qaFailureCode='HOST_PATH_IO_UNKNOWN'
    $cursor=$Path;$leaf=$true
    while($cursor){
        try{$attributes=[IO.File]::GetAttributes($cursor)}
        catch [IO.FileNotFoundException]{Stop-Safe 'HOST_PATH_ABSENT_UNKNOWN'}
        catch [IO.DirectoryNotFoundException]{Stop-Safe 'HOST_PATH_ABSENT_UNKNOWN'}
        catch [UnauthorizedAccessException]{Stop-Safe 'HOST_ACCESS_DENIED_UNKNOWN'}
        if(($attributes -band ([IO.FileAttributes]::ReparsePoint -bor [IO.FileAttributes]::Device -bor [IO.FileAttributes]::Offline)) -ne 0){Stop-Safe 'HOST_PATH_KIND_UNKNOWN'}
        $isDirectory=($attributes -band [IO.FileAttributes]::Directory) -ne 0
        if(($leaf -and $isDirectory -ne $Directory) -or (-not $leaf -and -not $isDirectory)){Stop-Safe 'HOST_PATH_KIND_UNKNOWN'}
        $leaf=$false;$cursor=[IO.Path]::GetDirectoryName($cursor)
    }
}
function Canonical-PrivateRoot([object]$Value){
    if($Value -isnot [string] -or $Value.Length -gt 240 -or $Value -notmatch '^[A-Za-z]:\\' -or
       $Value.Substring(2) -match '[:/\x00-\x1f%<>|?*"]'){Stop-Safe 'ROOT_FORMAT_UNKNOWN'}
    $full=[IO.Path]::GetFullPath($Value).TrimEnd('\')
    if($full.Length -le 3 -or -not [string]::Equals($full,$Value.TrimEnd('\'),[StringComparison]::OrdinalIgnoreCase)){Stop-Safe 'ROOT_CANONICAL_UNKNOWN'}
    foreach($part in $full.Substring(3).Split('\')){
        if($part -in @('.','..') -or $part.EndsWith('.') -or $part.EndsWith(' ') -or
           $part.Split('.')[0] -match '^(CON|PRN|AUX|NUL|COM[0-9]|LPT[0-9])$'){Stop-Safe 'ROOT_COMPONENT_UNKNOWN'}
    }
    Assert-NonReparse $full $true
    return $full
}
function Fixed-ChildPath([string]$Root,[string]$Relative){
    $full=[IO.Path]::GetFullPath([IO.Path]::Combine($Root,$Relative))
    if(-not $full.StartsWith($Root+'\',[StringComparison]::OrdinalIgnoreCase) -or
       -not [string]::Equals($full.Substring($Root.Length+1),$Relative,[StringComparison]::OrdinalIgnoreCase)){Stop-Safe 'FIXED_RELATIVE_BOUNDARY_UNKNOWN'}
    return $full
}
function Open-FileSnapshot([string]$Path,[long]$Maximum,[string]$Token,[bool]$Text){
    $script:qaFailureCode='FILE_SNAPSHOT_IO_UNKNOWN'
    Assert-NonReparse $Path $false
    $before=[IO.FileInfo]::new($Path);$before.Refresh()
    if($before.Length -le 0 -or $before.Length -gt $Maximum){Stop-Safe 'FILE_LENGTH_BOUND_UNKNOWN'}
    $file=[IO.FileStream]::new($Path,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read)
    if($file.Length -ne $before.Length){Stop-Safe 'FILE_IDENTITY_DRIFT_UNKNOWN'}
    $hash=[Security.Cryptography.IncrementalHash]::CreateHash([Security.Cryptography.HashAlgorithmName]::SHA256)
    $buffer=[byte[]]::new(32768);$total=0L;$textBytes=if($Text){[IO.MemoryStream]::new()}else{$null}
    while($total -lt $before.Length){
        $count=$file.Read($buffer,0,[int][Math]::Min($buffer.Length,$before.Length-$total))
        if($count -le 0){Stop-Safe 'FILE_SHORT_READ_UNKNOWN'}
        $total+=$count;if($total -gt $Maximum){Stop-Safe 'FILE_READ_BOUND_UNKNOWN'}
        $hash.AppendData($buffer,0,$count)
        if($Text){$textBytes.Write($buffer,0,$count)}
    }
    $digest=[Convert]::ToHexString($hash.GetHashAndReset()).ToLowerInvariant();$hash.Dispose()
    $version=$null
    if(-not $Text){
        $version=[Diagnostics.FileVersionInfo]::GetVersionInfo($Path).FileVersion
        if($version -isnot [string] -or $version -notmatch '^[0-9]{1,8}(\.[0-9]{1,8}){1,3}$'){Stop-Safe 'FILE_VERSION_FORMAT_UNKNOWN'}
    }
    return [pscustomobject]@{PrivatePath=$Path;Maximum=$Maximum;Token=$Token;Stream=$file;Length=$total;Digest=$digest;Version=$version;Creation=$before.CreationTimeUtc.Ticks;Write=$before.LastWriteTimeUtc.Ticks;Attributes=[int]$before.Attributes;TextBytes=$textBytes;IsText=$Text}
}
function Complete-FileSnapshot($Snapshot){
    $script:qaFailureCode='FILE_POST_IDENTITY_UNKNOWN'
    $again=Open-FileSnapshot $Snapshot.PrivatePath $Snapshot.Maximum $Snapshot.Token $Snapshot.IsText
    if($again.Length -ne $Snapshot.Length -or $again.Digest -cne $Snapshot.Digest -or $again.Version -cne $Snapshot.Version -or
       $again.Creation -ne $Snapshot.Creation -or $again.Write -ne $Snapshot.Write -or $again.Attributes -ne $Snapshot.Attributes){Stop-Safe 'FILE_IDENTITY_DRIFT_UNKNOWN'}
    Assert-NonReparse $Snapshot.PrivatePath $false
    # Read-only streams have no async file operation or buffered write to drain.
    $again.Stream.Dispose();$Snapshot.Stream.Dispose()
    return [ordered]@{identity=$Snapshot.Token;length=$Snapshot.Length;sha256=$Snapshot.Digest;file_version=$Snapshot.Version;before_after_match=$true;identity_method='held read/share-read handle + repeated digest/length/creation/write/attributes; not a physical FileID or publisher proof'}
}
function Pump-PrivateStream($State){
    if($State.Eof -or $State.Capped -or $State.Failed){return}
    if(-not $State.Task.IsCompleted){return}
    if($State.Task.IsFaulted -or $State.Task.IsCanceled){$State.Failed=$true;Stop-Safe 'CHILD_STREAM_IO_UNKNOWN'}
    $count=$State.Task.GetAwaiter().GetResult() # IsCompleted was checked above.
    if($count -eq 0){$State.Eof=$true;return}
    $State.Data.Write($State.Buffer,0,$count);$State.Count+=$count
    # Stop at the boundary, not after an unbounded copy or a 65537th-byte probe.
    if($State.Count -ge 65536){$State.Capped=$true;Stop-Safe 'CHILD_STREAM_BYTE_CAP_UNKNOWN'}
    $State.Task=$State.Pipe.ReadAsync($State.Buffer,0,[int][Math]::Min(8192,65536-$State.Count))
}

$qaSelf=$null;$qaWrapper=$null;$qaProc=$null;$qaHandle=$null;$qaChild=$null;$qaStarted=$false;$qaExited=$false;$qaIdentitySafe=$false
$qaStreams=@();$qaFiles=@();$qaRegistryBase=$null;$qaRegistry=$null;$qaTimedOut=$false;$qaKillRequested=$false;$qaKillError=$false;$qaCaptureError=$false;$qaChildCode=$null;$qaExit=1
$qaCaptureComplete=$false;$qaResult=$null;$qaRunCreated=$false;$qaPlan=$null
$qaFirstFailure=$null;$script:qaStage='PREFLIGHT';$qaFirstStage=$null
try{
    if($PSVersionTable.PSVersion.Major -lt 7 -or [IO.Path]::GetFullPath($PSScriptRoot) -ne [IO.Path]::GetFullPath($qaOwn)){Stop-Safe 'FIXED_CALLER_LOCATION_UNKNOWN'}
    Assert-NonReparse ([IO.Path]::GetFullPath($qaOwn)) $true
    $script:qaFailureCode='INPUT_PIN_UNKNOWN'
    if((Get-FileHash -LiteralPath $qaPlanPath).Hash.ToLowerInvariant() -cne $PlanSha256){Stop-Safe 'INPUT_PIN_UNKNOWN'}
    $qaPlan=Get-Content -LiteralPath $qaPlanPath -Raw|ConvertFrom-Json
    foreach($pin in $qaPlan.pins){$path=Join-Path $qaRoot $pin.path;Assert-NonReparse $path $false;if((Get-Item -LiteralPath $path).Length -ne $pin.length -or (Get-FileHash -LiteralPath $path).Hash.ToLowerInvariant() -cne $pin.sha256){Stop-Safe 'INPUT_PIN_UNKNOWN'}}
    if((Test-Path -LiteralPath $qaRun) -or (Test-Path -LiteralPath $qaReceipt)){Stop-Safe 'OUTPUT_EXISTS_CONSUMED_OR_UNKNOWN'}
    [void][IO.Directory]::CreateDirectory($qaRun);$qaRunCreated=$true
    $qaSelf=[Diagnostics.Process]::GetCurrentProcess();$qaWrapper=[ordered]@{pid=$PID;start_utc=$qaSelf.StartTime.ToUniversalTime().ToString('o');invocation=[Guid]::NewGuid().ToString('D')}
    New-SafeJson (Join-Path $qaRun 'intent.json') ([ordered]@{plan_sha256=$PlanSha256;wrapper=$qaWrapper;executable='${VSWHERE_EXE}';argv=@('-latest','-products','*','-requires','Microsoft.VisualStudio.Component.VC.Tools.x86.x64','-format','json','-utf8');attempt=1;maximum_attempts=1;raw_output_policy='Memory only; per-stream65536 hard read boundary; digest/length only on disk'})
    $vswhere='C:\Program Files (x86)\Microsoft Visual Studio\Installer\vswhere.exe'
    $script:qaStage='VSWHERE_FILE'
    $vswhereFile=Open-FileSnapshot $vswhere 16777216 '${VSWHERE_EXE}' $false;$qaFiles+=@($vswhereFile)
    $qaInfo=[Diagnostics.ProcessStartInfo]::new();$qaInfo.FileName=$vswhere;$qaInfo.WorkingDirectory=$qaRoot;$qaInfo.UseShellExecute=$false;$qaInfo.CreateNoWindow=$true
    $qaInfo.RedirectStandardInput=$true;$qaInfo.RedirectStandardOutput=$true;$qaInfo.RedirectStandardError=$true
    foreach($arg in @('-latest','-products','*','-requires','Microsoft.VisualStudio.Component.VC.Tools.x86.x64','-format','json','-utf8')){$qaInfo.ArgumentList.Add($arg)}
    $qaProc=[Diagnostics.Process]::new();$qaProc.StartInfo=$qaInfo
    $script:qaFailureCode='CHILD_START_UNKNOWN'
    $script:qaStage='VSWHERE_CAPTURE'
    if(-not $qaProc.Start()){Stop-Safe 'CHILD_START_UNKNOWN'};$qaStarted=$true;$qaChildClock=[Diagnostics.Stopwatch]::StartNew()
    $qaChild=[ordered]@{pid=$qaProc.Id;start_utc=$null;retained_handle=$null};$qaHandle=$qaProc.SafeHandle
    $qaChild.start_utc=$qaProc.StartTime.ToUniversalTime().ToString('o');$qaChild.retained_handle=$qaHandle.DangerousGetHandle().ToInt64().ToString('x')
    $qaIdentitySafe=-not $qaHandle.IsClosed -and -not $qaHandle.IsInvalid;$qaProc.StandardInput.Close()
    foreach($pipe in @($qaProc.StandardOutput.BaseStream,$qaProc.StandardError.BaseStream)){
        $state=[pscustomobject]@{Pipe=$pipe;Buffer=[byte[]]::new(8192);Data=[IO.MemoryStream]::new(65536);Task=$null;Count=0;Eof=$false;Capped=$false;Failed=$false}
        $state.Task=$pipe.ReadAsync($state.Buffer,0,8192);$qaStreams+=@($state)
    }
    New-SafeJson (Join-Path $qaRun 'process.json') ([ordered]@{child=$qaChild;wrapper=$qaWrapper;identity_safe=$qaIdentitySafe})
    while(-not $qaExited){
        foreach($state in $qaStreams){Pump-PrivateStream $state}
        $remaining=[int][Math]::Max(0,[Math]::Floor(60000-$qaChildClock.Elapsed.TotalMilliseconds))
        if($remaining -eq 0){$qaTimedOut=$true;Stop-Safe 'CHILD_DEADLINE_UNKNOWN'}
        $qaExited=$qaProc.WaitForExit([Math]::Min(25,$remaining))
    }
    if($qaChildClock.Elapsed.TotalMilliseconds -gt 60000){$qaTimedOut=$true;Stop-Safe 'CHILD_DEADLINE_UNKNOWN'}
}catch{$qaCaptureError=$true;$qaFirstFailure=$script:qaFailureCode;$qaFirstStage=$script:qaStage}

if($qaStarted -and -not $qaExited){
    $qaTerminationClock=[Diagnostics.Stopwatch]::StartNew()
    try{
        if(-not $qaIdentitySafe -or $null -eq $qaHandle -or $qaHandle.IsClosed -or $qaHandle.IsInvalid -or
           -not [object]::ReferenceEquals($qaHandle,$qaProc.SafeHandle) -or $qaProc.Id -ne $qaChild.pid -or $qaProc.StartTime.ToUniversalTime().ToString('o') -cne $qaChild.start_utc){$qaKillError=$true}
        else{
            if(-not $qaProc.HasExited){$qaKillRequested=$true;$qaProc.Kill()}
            $remaining=[int][Math]::Max(0,[Math]::Floor(5000-$qaTerminationClock.Elapsed.TotalMilliseconds));$qaExited=$qaProc.WaitForExit($remaining)
            if(-not $qaExited -or $qaTerminationClock.Elapsed.TotalMilliseconds -gt 5000){$qaKillError=$true}
        }
    }catch{$qaKillError=$true}
}
$qaDrainClock=[Diagnostics.Stopwatch]::StartNew()
try{
    $script:qaFailureCode='PRIVATE_DRAIN_IO_UNKNOWN'
    if($qaStreams.Count -ne 2){Stop-Safe 'INCOMPLETE_PRIVATE_CAPTURE_UNKNOWN'}
    while(@($qaStreams|Where-Object {-not $_.Eof -and -not $_.Capped -and -not $_.Failed}).Count){
        foreach($state in $qaStreams){Pump-PrivateStream $state}
        if($qaDrainClock.Elapsed.TotalMilliseconds -gt 10000){$qaTimedOut=$true;Stop-Safe 'PRIVATE_DRAIN_DEADLINE_UNKNOWN'}
        [Threading.Thread]::Sleep(10)
    }
    $qaCaptureComplete=(@($qaStreams|Where-Object {-not $_.Eof -or $_.Capped -or $_.Failed}).Count -eq 0)
}catch{$qaCaptureError=$true;if($null -eq $qaFirstFailure){$qaFirstFailure=$script:qaFailureCode;$qaFirstStage='VSWHERE_DRAIN'}}
if($qaExited){try{$qaChildCode=$qaProc.ExitCode}catch{$qaExited=$false;$qaCaptureError=$true}}

try{
    if($qaCaptureError -or $qaKillError -or $qaTimedOut -or -not $qaCaptureComplete -or -not $qaExited -or $qaChildCode -ne 0){Stop-Safe 'CAPTURE_NON_SUCCESS_UNKNOWN'}
    if($qaStreams[1].Count -ne 0){Stop-Safe 'VSWHERE_STDERR_UNKNOWN'}
    $script:qaStage='VSWHERE_POST_IDENTITY'
    $vswhereRecord=Complete-FileSnapshot $vswhereFile
    $script:qaStage='VSWHERE_JSON'
    $script:qaFailureCode='VSWHERE_JSON_UNKNOWN'
    $text=$qaEncoding.GetString($qaStreams[0].Data.ToArray()).TrimStart([char]0xfeff)
    $options=[Text.Json.JsonDocumentOptions]::new();$options.MaxDepth=8
    $doc=[Text.Json.JsonDocument]::Parse($text,$options)
    if($doc.RootElement.ValueKind -ne [Text.Json.JsonValueKind]::Array -or $doc.RootElement.GetArrayLength() -ne 1){Stop-Safe 'VSWHERE_SINGLE_ROOT_UNKNOWN'}
    $element=$doc.RootElement[0]
    if($element.ValueKind -ne [Text.Json.JsonValueKind]::Object){Stop-Safe 'VSWHERE_JSON_UNKNOWN'}
    $seen=[Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
    foreach($property in $element.EnumerateObject()){if(-not $seen.Add($property.Name)){Stop-Safe 'VSWHERE_DUPLICATE_FIELD_UNKNOWN'}}
    $product=$element.GetProperty('productId').GetString();$vsVersion=$element.GetProperty('installationVersion').GetString()
    if($product -notmatch '^Microsoft\.VisualStudio\.Product\.(BuildTools|Community|Professional|Enterprise)$' -or $vsVersion -notmatch '^[0-9]{1,8}(\.[0-9]{1,8}){1,3}$' -or
       -not $element.GetProperty('isComplete').GetBoolean() -or -not $element.GetProperty('isLaunchable').GetBoolean()){Stop-Safe 'VSWHERE_METADATA_MISMATCH_UNKNOWN'}
    $vsRoot=Canonical-PrivateRoot ($element.GetProperty('installationPath').GetString())
    $script:qaStage='MSVC_DEFAULT_METADATA'
    $versionRelative='VC\Auxiliary\Build\Microsoft.VCToolsVersion.default.txt'
    $versionFile=Open-FileSnapshot (Fixed-ChildPath $vsRoot $versionRelative) 4096 '${VS_ROOT}/VC/Auxiliary/Build/Microsoft.VCToolsVersion.default.txt' $true;$qaFiles+=@($versionFile)
    $msvcVersion=$qaEncoding.GetString($versionFile.TextBytes.ToArray()).TrimStart([char]0xfeff).Trim()
    if($msvcVersion -notmatch '^[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,10}$'){Stop-Safe 'MSVC_DEFAULT_VERSION_UNKNOWN'}
    $versionRecord=Complete-FileSnapshot $versionFile
    $toolRecords=@()
    foreach($leaf in @('cl.exe','link.exe')){
        $script:qaStage=if($leaf -eq 'cl.exe'){'MSVC_CL_METADATA'}else{'MSVC_LINK_METADATA'}
        $relative='VC\Tools\MSVC\'+$msvcVersion+'\bin\Hostx64\x64\'+$leaf
        $file=Open-FileSnapshot (Fixed-ChildPath $vsRoot $relative) 67108864 ('${VS_ROOT}/'+$relative.Replace('\','/')) $false;$qaFiles+=@($file)
        $toolRecords+=@(Complete-FileSnapshot $file)
    }
    $script:qaFailureCode='SDK_REGISTRY_UNKNOWN'
    $script:qaStage='SDK_REGISTRY_METADATA'
    $qaRegistryBase=[Microsoft.Win32.RegistryKey]::OpenBaseKey([Microsoft.Win32.RegistryHive]::LocalMachine,[Microsoft.Win32.RegistryView]::Registry32)
    $qaRegistry=$qaRegistryBase.OpenSubKey('SOFTWARE\Microsoft\Microsoft SDKs\Windows\v10.0',$false)
    if($null -eq $qaRegistry){Stop-Safe 'SDK_KEY_ABSENT_UNKNOWN'}
    $sdkVersion=$qaRegistry.GetValue('ProductVersion',$null,[Microsoft.Win32.RegistryValueOptions]::DoNotExpandEnvironmentNames)
    $sdkFolder=$qaRegistry.GetValue('InstallationFolder',$null,[Microsoft.Win32.RegistryValueOptions]::DoNotExpandEnvironmentNames)
    $sdkVersionKind=$qaRegistry.GetValueKind('ProductVersion');$sdkFolderKind=$qaRegistry.GetValueKind('InstallationFolder')
    if($sdkVersionKind -ne [Microsoft.Win32.RegistryValueKind]::String -or $sdkFolderKind -ne [Microsoft.Win32.RegistryValueKind]::String -or
       $sdkVersion -isnot [string] -or $sdkVersion -notmatch '^[0-9]{1,8}(\.[0-9]{1,8}){1,3}$'){Stop-Safe 'SDK_VALUE_FORMAT_UNKNOWN'}
    $sdkRoot=Canonical-PrivateRoot $sdkFolder
    if($qaRegistry.GetValue('ProductVersion',$null,[Microsoft.Win32.RegistryValueOptions]::DoNotExpandEnvironmentNames) -cne $sdkVersion -or
       $qaRegistry.GetValue('InstallationFolder',$null,[Microsoft.Win32.RegistryValueOptions]::DoNotExpandEnvironmentNames) -cne $sdkFolder -or
       $qaRegistry.GetValueKind('ProductVersion') -ne $sdkVersionKind -or $qaRegistry.GetValueKind('InstallationFolder') -ne $sdkFolderKind){Stop-Safe 'SDK_METADATA_DRIFT_UNKNOWN'}
    Assert-NonReparse $vsRoot $true;Assert-NonReparse $sdkRoot $true
    $script:qaFailureCode='POST_INPUT_PIN_UNKNOWN'
    $script:qaStage='POST_INPUT_PINS'
    if((Get-FileHash -LiteralPath $qaPlanPath).Hash.ToLowerInvariant() -cne $PlanSha256){Stop-Safe 'POST_INPUT_PIN_UNKNOWN'}
    foreach($pin in $qaPlan.pins){$path=Join-Path $qaRoot $pin.path;if((Get-FileHash -LiteralPath $path).Hash.ToLowerInvariant() -cne $pin.sha256){Stop-Safe 'POST_INPUT_PIN_UNKNOWN'}}
    $qaResult=[ordered]@{status='METADATA_CANDIDATE_ONLY';vswhere=$vswhereRecord;vs_product=$product;vs_installation_version=$vsVersion;msvc_default_version=$msvcVersion;msvc_default_file=$versionRecord;tools=$toolRecords;sdk=[ordered]@{registry='Registry32/HKLM/SOFTWARE/Microsoft/Microsoft SDKs/Windows/v10.0';product_version=$sdkVersion;root='${SDK_ROOT}';before_after_match=$true};source_roots='${VS_ROOT} and ${SDK_ROOT}; absolute values omitted';candidate_auto_update=$false;compiler_frontend_ABI_SDK_files_signature_compatibility='UNKNOWN';operational='HOLD'}
    New-SafeJson $qaReceipt $qaResult
    $qaExit=0
}catch{if($null -eq $qaFirstFailure){$qaFirstFailure=$script:qaFailureCode;$qaFirstStage=$script:qaStage};$qaCaptureError=$true}

# No private roots, raw bodies, arbitrary exception text or environment goes on disk.
# Pending pipe/tasks/file references remain rooted; no sync Process/pipe Dispose.
$global:qaToolchainPrivateHold=@($qaSelf,$qaProc,$qaHandle,$qaStreams,$qaFiles,$qaRegistryBase,$qaRegistry)
if($qaRunCreated){
    try{
        $raw=@()
        foreach($state in $qaStreams){$bytes=$state.Data.ToArray();$raw+=@([ordered]@{completed_chunk_bytes=$state.Count;sha256=[Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($bytes)).ToLowerInvariant();eof=$state.Eof;capped=$state.Capped;failed=$state.Failed;complete_body=($state.Eof -and -not $state.Capped -and -not $state.Failed)})}
        $status=if($qaExit -eq 0){'EXITED_METADATA_ONLY'}else{'UNKNOWN_STOP_NO_OVERLAP'}
        New-SafeJson (Join-Path $qaRun 'terminal.json') ([ordered]@{status=$status;plan_sha256=$PlanSha256;child=$qaChild;wrapper=$qaWrapper;exit_code=$qaChildCode;child_exit_confirmed=$qaExited;io_drained=($qaCaptureComplete -and -not $qaTimedOut -and -not $qaKillError);timed_out=$qaTimedOut;termination_requests=[int]$qaKillRequested;termination_error=$qaKillError;collector_exit_code=$qaExit;failure_code=$qaFirstFailure;failure_stage=$qaFirstStage;raw_stream_digests=$raw;raw_body_storage='NONE; incomplete capture hashes cover completed chunks only';post_input_pins=($qaExit -eq 0);no_retry=$true;no_overlap=$true})
    }catch{$qaExit=1;[Console]::Error.WriteLine('SAFE_EVIDENCE_WRITE_UNKNOWN_NO_OVERLAP')}
}
if($qaExit -eq 0){[Console]::WriteLine('TOOLCHAIN_METADATA_CANDIDATE_ONLY')}else{[Console]::Error.WriteLine('TOOLCHAIN_METADATA_UNKNOWN_NO_RETRY')}
exit $qaExit
