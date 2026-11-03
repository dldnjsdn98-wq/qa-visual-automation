# D-only source. NOT ACTIVATED: independent delta review and PM exact decision required.
# No installPath, installation I, signature requery, security weakening, kill, or retry.
param(
    [ValidateSet('UNKNOWN', 'D_ONLY_CONFIRMED')]
    [string]$DUseRightsDecision = 'UNKNOWN',
    [long]$DispatchUnixMs = 0,
    [long]$CutoffUnixMs = 0
)
$ErrorActionPreference = 'Stop'
$repo = 'C:\Dev\qa-visual-automation'
$reports = $repo + '\.orchestration\reports'
$source = $reports + '\BACKEND-OCR-001-03-vs_BuildTools-17.14.44.exe.download'
$image = $reports + '\BACKEND-OCR-001-03-vs_BuildTools-17.14.44-run.exe'
$layoutParent = 'C:\DevTools'
$layout = 'C:\DevTools\VS2022-17.14.44-layout'
$pin = '5dc747350fb0589f908915c7b5fa52ec22d22b37ae2e5f4964d83519667498b2'
$expectedLength = [long]4474816
# Operational policy, NOT a product-size estimate, reservation, user budget, or hard cap.
$entryFreeFloor = [long](24GB)
$warningFreeFloor = [long](8GB)
$warningFreeDrop = [long](12GB)
$rawLogWarningBytes = [long](2MB)
$observationMs = [long]3600000
$callerPid = $PID
$callerUtc = [DateTimeOffset]::UtcNow.ToString('o')
$clock = [Diagnostics.Stopwatch]::StartNew()
$entryUnixMs = [DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds()
$remainingAtEntryMs = $CutoffUnixMs - $entryUnixMs
$cutoffBindingValid = $DispatchUnixMs -gt 0 -and
    ($CutoffUnixMs - $DispatchUnixMs) -eq $observationMs -and
    $entryUnixMs -ge $DispatchUnixMs -and $remainingAtEntryMs -gt 0
$stage = 'INITIALIZE'; $firstCode = $null; $firstStage = $null
$regBase = $null; $osKey = $null; $identity = $null
$sourceLock = $null; $imageLock = $null; $hasher = $null; $child = $null
$launchAttempted = $false; $childStarted = $false; $childExited = $false
$startReturnedTrue = $false; $confirmedNotStarted = $false; $launchUncertain = $false
$launchEvidence = 'NOT_ATTEMPTED'; $waitAvailable = $false
$resourceObservationAvailable = $true; $drainGraceExpired = $false
$childPid = $null; $childExit = $null; $childLaunchUtc = $null; $childLaunchMs = $null
$observationExpired = $false; $softWarning = $false; $drainConfirmed = $false
$parentCreationRequested = $false; $layoutCreationRequested = $false; $copyRequested = $false
$os = [ordered]@{}; $driveSamples = @(); $conflicts = [ordered]@{}; $pipes = @()
$cleanup = [ordered]@{}

function Write-DRecord($data) { [Console]::Out.WriteLine(($data | ConvertTo-Json -Depth 6 -Compress)) }
function Set-DFailure([string]$code,[string]$where) {
    if ($null -eq $script:firstCode) { $script:firstCode=$code; $script:firstStage=$where }
}
function Test-DCutoff {
    return (-not $script:cutoffBindingValid -or
        $script:clock.ElapsedMilliseconds -ge $script:remainingAtEntryMs -or
        [DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds() -ge $script:CutoffUnixMs)
}
function Assert-DWorkBudget {
    if (Test-DCutoff) {
        $script:observationExpired=$true
        Set-DFailure 'DISPATCH_CUTOFF_EXPIRED_HOLD' $script:stage
        throw 'CONTROLLED_HOLD'
    }
}
function Assert-DDirectoryChain([string]$path) {
    $cursor = $path
    while ($null -ne $cursor -and $cursor.Length -gt 0) {
        Assert-DWorkBudget
        $attr = [IO.File]::GetAttributes($cursor)
        if (($attr -band [IO.FileAttributes]::Directory) -eq 0 -or
            ($attr -band [IO.FileAttributes]::ReparsePoint) -ne 0) { throw 'DIRECTORY_SHAPE' }
        Assert-DWorkBudget
        $parent = [IO.Directory]::GetParent($cursor)
        $cursor = if ($null -eq $parent) { $null } else { $parent.FullName }
    }
}
function Test-DAbsent([string]$path) {
    Assert-DDirectoryChain ([IO.Path]::GetDirectoryName($path))
    Assert-DWorkBudget
    try { $null = [IO.File]::GetAttributes($path); return $false }
    catch [IO.FileNotFoundException] { return $true }
    catch [IO.DirectoryNotFoundException] { return $true }
    # Exact parent was checked above. Access denial and other errors propagate.
}
function Update-DCutoffState {
    if (-not $script:observationExpired -and (Test-DCutoff)) {
        $script:observationExpired=$true
        Set-DFailure 'DISPATCH_CUTOFF_EXPIRED_NO_OVERLAP' 'OWNED_OBSERVATION'
        Write-DRecord ([ordered]@{kind='D_UNKNOWN_NO_OVERLAP';reason='DISPATCH_CUTOFF';cutoffUnixMs=$script:CutoffUnixMs;callerPid=$script:callerPid;childPid=$script:childPid;killRequested=$false})
    }
}
function Observe-DOwnedChild {
    # A broken API is not retried. Other existing observable channels continue.
    foreach ($name in @('stdout','stderr')) {
        $pipe=[pscustomobject]@{name=$name;stream=$null;buffer=[byte[]]::new(8192);task=$null;bytes=[long]0;eof=$false;fault=$null}
        try {
            $pipe.stream=if ($name -ceq 'stdout') {$script:child.StandardOutput.BaseStream} else {$script:child.StandardError.BaseStream}
            $pipe.task=$pipe.stream.ReadAsync($pipe.buffer,0,$pipe.buffer.Length)
        }
        catch {
            $pipe.fault='INITIALIZATION_UNKNOWN'
            Set-DFailure 'PIPE_INITIALIZATION_UNKNOWN' ('PIPE_'+$name)
            Write-DRecord ([ordered]@{kind='D_CHANNEL_UNKNOWN';channel=$name;reason=$pipe.fault;noOverlap=$true})
        }
        $script:pipes += $pipe
    }
    $nextResource=$script:clock.ElapsedMilliseconds+30000
    $drainDeadline=$null
    while ($true) {
        Update-DCutoffState
        $waited=$false
        if ($script:waitAvailable -and -not $script:childExited) {
            try {
                $waited=$true
                if ($script:child.WaitForExit(100)) {
                    $script:childExited=$true
                    $drainDeadline=$script:clock.ElapsedMilliseconds+10000
                    $script:childExit=$script:child.ExitCode
                }
            }
            catch {
                $script:waitAvailable=$false
                Set-DFailure 'OWNED_EXIT_API_UNKNOWN' 'OWNED_EXIT_OBSERVATION'
                Write-DRecord ([ordered]@{kind='D_CHANNEL_UNKNOWN';channel='ownedProcess';reason='EXIT_API_UNKNOWN';childExitObserved=$script:childExited;noOverlap=$true})
            }
        }
        foreach ($pipe in $script:pipes) {
            if ($null -eq $pipe.fault -and -not $pipe.eof) {
                try {
                    if ($pipe.task.IsCompleted) {
                        $read=$pipe.task.GetAwaiter().GetResult()
                        if ($read -eq 0) {$pipe.eof=$true}
                        else {
                            $pipe.bytes+=$read
                            $pipe.task=$pipe.stream.ReadAsync($pipe.buffer,0,$pipe.buffer.Length)
                        }
                    }
                }
                catch {
                    $pipe.fault='READ_UNKNOWN'
                    Set-DFailure 'PIPE_READ_UNKNOWN' ('PIPE_'+$pipe.name)
                    Write-DRecord ([ordered]@{kind='D_CHANNEL_UNKNOWN';channel=$pipe.name;reason=$pipe.fault;eof=$false;noOverlap=$true})
                }
            }
        }
        Update-DCutoffState
        $healthyPending=@($script:pipes | Where-Object {$null -eq $_.fault -and -not $_.eof}).Count
        $script:drainConfirmed=@($script:pipes | Where-Object {-not $_.eof}).Count -eq 0
        if ($script:childExited -and $healthyPending -eq 0) {break}
        if ($script:childExited -and -not $script:drainGraceExpired -and $script:clock.ElapsedMilliseconds -ge $drainDeadline) {
            $script:drainGraceExpired=$true
            Set-DFailure 'OWNED_EXIT_PIPE_DRAIN_UNKNOWN' 'PIPE_DRAIN_GRACE'
            Write-DRecord ([ordered]@{kind='D_UNKNOWN_NO_OVERLAP';reason='PIPE_DRAIN_GRACE';childExitObserved=$true;childExit=$script:childExit;healthyPending=$healthyPending})
            # Grace expiry is sticky failure, not an instruction to stop healthy drain.
        }
        if (-not $script:waitAvailable -and -not $script:childExited -and $healthyPending -eq 0) {
            Write-DRecord ([ordered]@{kind='D_UNKNOWN_NO_OVERLAP';reason='NO_REMAINING_OBSERVABLE_CHANNEL';callerPid=$script:callerPid;childPid=$script:childPid;launchEvidence=$script:launchEvidence;handlesPreserved=$true})
            # Only failed/unavailable APIs remain; no claim of life or exit and no retries.
            while ($true) {[Threading.Thread]::Sleep(1000)}
        }
        if ($script:resourceObservationAvailable -and $null -eq $script:firstCode -and
            -not $script:observationExpired -and $script:clock.ElapsedMilliseconds -ge $nextResource) {
            foreach ($sample in $script:driveSamples) {
                Update-DCutoffState
                if ($script:observationExpired) {break}
                try {
                    $sampleDrive=[IO.DriveInfo]::new($sample.root)
                    Update-DCutoffState
                    if ($script:observationExpired) {break}
                    $free=[long]$sampleDrive.AvailableFreeSpace
                    if ($free -lt $script:warningFreeFloor -or $sample.initialFree-$free -ge $script:warningFreeDrop) {$script:softWarning=$true}
                }
                catch {
                    $script:resourceObservationAvailable=$false
                    Set-DFailure 'RESOURCE_OBSERVATION_UNKNOWN' 'RESOURCE_OBSERVATION'
                    Write-DRecord ([ordered]@{kind='D_CHANNEL_UNKNOWN';channel='resource';reason='QUERY_FAILED_NO_RETRY';noOverlap=$true})
                    break
                }
            }
            Write-DRecord ([ordered]@{kind='D_HEARTBEAT';callerPid=$script:callerPid;childPid=$script:childPid;elapsedMs=$script:clock.ElapsedMilliseconds;cutoffUnixMs=$script:CutoffUnixMs;softResourceWarning=$script:softWarning;stdoutBytesRead=$script:pipes[0].bytes;stderrBytesRead=$script:pipes[1].bytes;rawRetainedBytes=0})
            $nextResource=$script:clock.ElapsedMilliseconds+30000
        }
        if (-not $waited -or $script:childExited) {[Threading.Thread]::Sleep(10)}
    }
    # The owned process actually exited. Failed pipes remain EOF UNKNOWN, never EOF=true.
    # Their handles may be disposed after owned exit; this is not provider quiescence.
    if (-not $script:drainConfirmed) {Set-DFailure 'PIPE_EOF_UNKNOWN_AFTER_OWNED_EXIT' 'PIPE_DRAIN'}
    if ($script:childExit -ne 0) {
        $code=switch ($script:childExit) {3010 {'D_REBOOT_REQUIRED_HOLD'};1641 {'D_UNEXPECTED_REBOOT_HOLD'};default {'D_CHILD_NONZERO_HOLD'}}
        Set-DFailure $code 'OWNED_CHILD_EXIT'
    }
    if ($script:softWarning) {Set-DFailure 'SOFT_RESOURCE_WARNING_HOLD' 'RESOURCE_OBSERVATION'}
}
Write-DRecord ([ordered]@{kind='D_CALLER_STARTED';callerPid=$callerPid;inlineUtc=$callerUtc;rights=$DUseRightsDecision;dispatchUnixMs=$DispatchUnixMs;cutoffUnixMs=$CutoffUnixMs;remainingAtEntryMs=$remainingAtEntryMs;userNumericBudget='UNKNOWN';managerIdentity='UNKNOWN'})
try {
    $stage='DISPATCH_CUTOFF_BINDING'
    if (-not $cutoffBindingValid) { $firstCode='DISPATCH_CUTOFF_BINDING_HOLD'; throw 'CONTROLLED_HOLD' }
    $stage = 'LITERAL_BINDING'
    foreach ($path in @($repo,$reports,$source,$image,$layoutParent,$layout)) {
        if (-not [string]::Equals([IO.Path]::GetFullPath($path),$path,[StringComparison]::OrdinalIgnoreCase)) { throw 'LITERAL_BINDING' }
    }
    if ([IO.Path]::GetDirectoryName($source) -ine $reports -or
        [IO.Path]::GetDirectoryName($image) -ine $reports -or
        [IO.Path]::GetDirectoryName($layout) -ine $layoutParent -or $layout.Length -ge 80) { throw 'LITERAL_BINDING' }
    Assert-DDirectoryChain $reports
    Assert-DDirectoryChain 'C:\'

    $stage = 'OS_NATIVE_ARCHITECTURE'
    Assert-DWorkBudget
    $is64BitOS=[Environment]::Is64BitOperatingSystem
    Assert-DWorkBudget
    if ('Qa03.LayoutNativeArchitecture20261031' -as [type]) {
        $firstCode='NATIVE_ARCH_TYPE_ALREADY_PRESENT_HOLD'; throw 'CONTROLLED_HOLD'
    }
    $nativeDefinition=@'
using System;
using System.Runtime.InteropServices;
namespace Qa03 {
    public static class LayoutNativeArchitecture20261031 {
        [DefaultDllImportSearchPaths(DllImportSearchPath.System32)]
        [DllImport("kernel32.dll", ExactSpelling=true)]
        public static extern IntPtr GetCurrentProcess();
        [DefaultDllImportSearchPaths(DllImportSearchPath.System32)]
        [DllImport("kernel32.dll", ExactSpelling=true, SetLastError=true)]
        [return: MarshalAs(UnmanagedType.Bool)]
        public static extern bool IsWow64Process2(
            IntPtr process, out ushort processMachine, out ushort nativeMachine);
    }
}
'@
    Assert-DWorkBudget
    $nativeBridge=Add-Type -TypeDefinition $nativeDefinition -Language CSharp -PassThru -ErrorAction Stop -WarningAction Stop
    Assert-DWorkBudget
    $selfHandle=$nativeBridge::GetCurrentProcess()
    Assert-DWorkBudget
    [UInt16]$processMachine=0
    [UInt16]$nativeMachine=0
    $nativeQuerySucceeded=$nativeBridge::IsWow64Process2($selfHandle,[ref]$processMachine,[ref]$nativeMachine)
    if (-not $nativeQuerySucceeded) {
        $nativeError=[Runtime.InteropServices.Marshal]::GetLastWin32Error()
        $firstCode='NATIVE_MACHINE_QUERY_FAILED_HOLD'
        Write-DRecord ([ordered]@{kind='D_NATIVE_ARCHITECTURE_HOLD';querySucceeded=$false;nativeMachine=$null;processMachine=$null;lastWin32Error=$nativeError})
        throw 'CONTROLLED_HOLD'
    }
    Assert-DWorkBudget
    Write-DRecord ([ordered]@{kind='D_NATIVE_ARCHITECTURE_EVIDENCE';querySucceeded=$true;nativeMachine=[int]$nativeMachine;processMachine=[int]$processMachine;is64BitOperatingSystem=$is64BitOS;interopCompiled=$true;compilerProviderQuiescence='UNKNOWN'})
    if (-not $is64BitOS -or $nativeMachine -ne [UInt16]0x8664) {
        $firstCode='NATIVE_OS_NOT_CONFIRMED_AMD64_HOLD'; throw 'CONTROLLED_HOLD'
    }
    $stage = 'OS_REGISTRY64'
    Assert-DWorkBudget
    $regBase = [Microsoft.Win32.RegistryKey]::OpenBaseKey([Microsoft.Win32.RegistryHive]::LocalMachine,[Microsoft.Win32.RegistryView]::Registry64)
    Assert-DWorkBudget
    $osKey = $regBase.OpenSubKey('SOFTWARE\Microsoft\Windows NT\CurrentVersion',$false)
    if ($null -eq $osKey) { throw 'OS_KEY_ABSENT' }
    foreach ($name in @('EditionID','InstallationType','CurrentBuildNumber','DisplayVersion')) {
        Assert-DWorkBudget
        $valueKind=$osKey.GetValueKind($name)
        if ($valueKind -ne [Microsoft.Win32.RegistryValueKind]::String) { throw 'OS_VALUE_KIND' }
        Assert-DWorkBudget
        $value = $osKey.GetValue($name,$null,[Microsoft.Win32.RegistryValueOptions]::DoNotExpandEnvironmentNames)
        if ($value -isnot [string] -or $value.Length -gt 48 -or $value -cnotmatch '^[A-Za-z0-9 ]+$') { throw 'OS_VALUE_SHAPE' }
        $os[$name] = $value
    }
    Assert-DWorkBudget
    $ubrKind=$osKey.GetValueKind('UBR')
    if ($ubrKind -ne [Microsoft.Win32.RegistryValueKind]::DWord) { throw 'OS_UBR_KIND' }
    Assert-DWorkBudget
    $ubr = $osKey.GetValue('UBR')
    if ($ubr -isnot [int] -or $ubr -lt 0 -or $os.CurrentBuildNumber -cnotmatch '^\d{4,6}$') { throw 'OS_BUILD_SHAPE' }
    $os['UBR'] = $ubr
    $stage = 'OS_SUPPORT'
    # Conservative listed client subset. Other/ESU/Home-S-mode/server cases stay UNKNOWN,
    # not globally unsupported. Dates from official lifecycle pages checked 2026-10-31.
    $pro = @('Professional','ProfessionalEducation','ProfessionalWorkstation')
    $enterprise = @('Enterprise','Education')
    $proEnds = @{'25H2'='2027-10-13';'26H1'='2028-03-15';'26H2'='2028-10-10'}
    $enterpriseEnds = @{'23H2'='2026-11-11';'24H2'='2027-10-13';'25H2'='2028-10-11';'26H1'='2029-03-14';'26H2'='2029-10-09'}
    $end = $null
    if ($os.InstallationType -ceq 'Client' -and [int]$os.CurrentBuildNumber -ge 22000) {
        if ($os.EditionID -cin $pro) { $end = $proEnds[$os.DisplayVersion] }
        elseif ($os.EditionID -cin $enterprise) { $end = $enterpriseEnds[$os.DisplayVersion] }
    }
    Write-DRecord ([ordered]@{kind='D_OS_EVIDENCE';registryView='Registry64';os=$os;matchedLifecycleEnd=$end})
    if ($null -eq $end -or [DateTime]::UtcNow.Date -ge [DateTime]::ParseExact($end,'yyyy-MM-dd',[Globalization.CultureInfo]::InvariantCulture)) {
        $firstCode='OS_SUPPORT_UNKNOWN_OR_EXPIRED_HOLD'; throw 'CONTROLLED_HOLD'
    }
    $stage = 'ADMIN_TOKEN'
    Assert-DWorkBudget
    $identity = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = [Security.Principal.WindowsPrincipal]::new($identity)
    Assert-DWorkBudget
    $elevated = $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
    Write-DRecord ([ordered]@{kind='D_ADMIN_EVIDENCE';elevated=$elevated})
    if (-not $elevated) { $firstCode='CURRENT_TOKEN_NOT_ELEVATED_HOLD'; throw 'CONTROLLED_HOLD' }

    $stage = 'TARGET_PREFLIGHT'
    $parentAbsent = Test-DAbsent $layoutParent
    if (-not $parentAbsent) { Assert-DDirectoryChain $layoutParent }
    if (-not $parentAbsent -and -not (Test-DAbsent $layout)) { throw 'LAYOUT_ALREADY_EXISTS' }
    if (-not (Test-DAbsent $image)) { throw 'RUN_IMAGE_ALREADY_EXISTS' }
    Assert-DWorkBudget
    $leaf = [IO.File]::GetAttributes($source)
    if (($leaf -band [IO.FileAttributes]::Directory) -ne 0 -or ($leaf -band [IO.FileAttributes]::ReparsePoint) -ne 0) { throw 'SOURCE_SHAPE' }

    $stage = 'RESOURCE_PREFLIGHT'
    $roots = @('C:\')
    foreach ($name in @('TEMP','SystemRoot','ProgramData')) {
        Assert-DWorkBudget
        $value = [Environment]::GetEnvironmentVariable($name,[EnvironmentVariableTarget]::Process)
        if ([string]::IsNullOrWhiteSpace($value) -or $value -cnotmatch '^[A-Za-z]:\\' -or
            -not [string]::Equals([IO.Path]::GetFullPath($value).TrimEnd('\'),$value.TrimEnd('\'),[StringComparison]::OrdinalIgnoreCase)) { throw 'ENV_PATH_SHAPE' }
        Assert-DDirectoryChain $value
        $root = [IO.Path]::GetPathRoot($value).ToUpperInvariant()
        if ($root -notin $roots) { $roots += $root }
    }
    foreach ($root in $roots) {
        Assert-DWorkBudget
        $drive = [IO.DriveInfo]::new($root)
        Assert-DWorkBudget
        $driveReady=$drive.IsReady
        if (-not $driveReady) { throw 'LOCAL_FIXED_DRIVE_REQUIRED' }
        Assert-DWorkBudget
        $driveType=$drive.DriveType
        if ($driveType -ne [IO.DriveType]::Fixed) { throw 'LOCAL_FIXED_DRIVE_REQUIRED' }
        Assert-DWorkBudget
        $driveFree=[long]$drive.AvailableFreeSpace
        Assert-DWorkBudget
        $driveTotal=[long]$drive.TotalSize
        $driveSamples += [pscustomobject]@{root=$root;initialFree=$driveFree;total=$driveTotal}
    }
    Write-DRecord ([ordered]@{kind='D_RESOURCE_EVIDENCE';drives=$driveSamples;entryFloor=$entryFreeFloor;warningFloor=$warningFreeFloor;warningDrop=$warningFreeDrop;policy='SOFT_OPERATIONAL_NOT_SIZE_ESTIMATE';userNumericBudget='UNKNOWN';downloadBytes='UNKNOWN'})
    foreach ($sample in $driveSamples) {
        if ($sample.initialFree -lt $entryFreeFloor) { $firstCode='OPERATING_FREE_FLOOR_NOT_MET_HOLD'; throw 'CONTROLLED_HOLD' }
    }
    $stage = 'INSTALLER_CONFLICT_CANDIDATES'
    foreach ($name in @('vs_installer','vs_BuildTools','setup','msiexec')) {
        Assert-DWorkBudget
        $found = [Diagnostics.Process]::GetProcessesByName($name)
        try { $conflicts[$name] = $found.Length }
        finally { foreach ($item in $found) { $item.Dispose() } }
    }
    Write-DRecord ([ordered]@{kind='D_CONFLICT_EVIDENCE';counts=$conflicts;globalQuiescence='UNKNOWN'})
    foreach ($count in $conflicts.Values) { if ($count -gt 0) { $firstCode='INSTALLER_CONFLICT_CANDIDATE_HOLD'; throw 'CONTROLLED_HOLD' } }
    $stage = 'D_USE_RIGHTS'
    # User execution permission is not an organization entitlement or license finding.
    if ($DUseRightsDecision -cne 'D_ONLY_CONFIRMED') { $firstCode='D_USE_RIGHTS_UNKNOWN_HOLD'; throw 'CONTROLLED_HOLD' }

    $stage = 'D_SOURCE_PIN'
    Assert-DDirectoryChain $reports
    Assert-DWorkBudget
    $leaf = [IO.File]::GetAttributes($source)
    if (($leaf -band [IO.FileAttributes]::Directory) -ne 0 -or ($leaf -band [IO.FileAttributes]::ReparsePoint) -ne 0) {
        $firstCode='D_SOURCE_LEAF_SHAPE_HOLD'; throw 'CONTROLLED_HOLD'
    }
    Assert-DWorkBudget
    $sourceLock = [IO.FileStream]::new($source,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read)
    Assert-DWorkBudget
    $sourceLength=$sourceLock.Length
    if ($sourceLength -ne $expectedLength) { $firstCode='D_SOURCE_LENGTH_HOLD'; throw 'CONTROLLED_HOLD' }
    Assert-DWorkBudget
    $hasher = [Security.Cryptography.SHA256]::Create()
    Assert-DWorkBudget
    $hash = [BitConverter]::ToString($hasher.ComputeHash($sourceLock)).Replace('-','').ToLowerInvariant()
    if ($hash -cne $pin) { $firstCode='D_SOURCE_HASH_HOLD'; throw 'CONTROLLED_HOLD' }
    $stage = 'RUN_IMAGE_COPY'
    Assert-DWorkBudget
    $copyRequested = $true
    [IO.File]::Copy($source,$image,$false)
    Assert-DDirectoryChain $reports
    Assert-DWorkBudget
    $leaf = [IO.File]::GetAttributes($image)
    if (($leaf -band [IO.FileAttributes]::Directory) -ne 0 -or ($leaf -band [IO.FileAttributes]::ReparsePoint) -ne 0) { throw 'IMAGE_SHAPE' }
    Assert-DWorkBudget
    $imageLock = [IO.FileStream]::new($image,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read)
    Assert-DWorkBudget
    $imageLength=$imageLock.Length
    if ($imageLength -ne $expectedLength) { $firstCode='D_IMAGE_LENGTH_HOLD'; throw 'CONTROLLED_HOLD' }
    Assert-DWorkBudget
    $hash = [BitConverter]::ToString($hasher.ComputeHash($imageLock)).Replace('-','').ToLowerInvariant()
    if ($hash -cne $pin) { $firstCode='D_IMAGE_HASH_HOLD'; throw 'CONTROLLED_HOLD' }
    $stage = 'APPROVED_PARENT_AND_FRESH_LAYOUT'
    Assert-DWorkBudget
    if ($parentAbsent) {
        Assert-DDirectoryChain 'C:\'
        $parentCreationRequested = $true
        Assert-DWorkBudget
        $null = New-Item -Path $layoutParent -ItemType Directory -ErrorAction Stop
    }
    Assert-DDirectoryChain $layoutParent
    if (-not (Test-DAbsent $layout)) { throw 'LAYOUT_ALREADY_EXISTS' }
    $layoutCreationRequested = $true
    Assert-DWorkBudget
    $null = New-Item -Path $layout -ItemType Directory -ErrorAction Stop
    Assert-DDirectoryChain $layout
    # Empty fresh directory, not update of an existing layout. Concurrent writers unsupported.
    $stage = 'CHILD_PREPARE'
    $psi = [Diagnostics.ProcessStartInfo]::new()
    $psi.FileName = $image
    $psi.WorkingDirectory = $repo
    $psi.UseShellExecute = $false
    $psi.CreateNoWindow = $true
    $psi.RedirectStandardOutput = $true
    $psi.RedirectStandardError = $true
    foreach ($arg in @('--layout',$layout,'--add','Microsoft.VisualStudio.Component.VC.14.44.17.14.x86.x64','--add','Microsoft.VisualStudio.Component.Windows11SDK.26100','--lang','en-US','--quiet','--norestart','--wait')) {
        $psi.ArgumentList.Add($arg)
    }
    $child = [Diagnostics.Process]::new()
    $child.StartInfo = $psi
    $stage = 'CHILD_START'
    Assert-DWorkBudget
    $launchAttempted = $true
    $childLaunchMs = $clock.ElapsedMilliseconds
    $childLaunchUtc = [DateTimeOffset]::UtcNow.ToString('o')
    try {$startResult=$child.Start()}
    catch {
        $launchUncertain=$true
        $launchEvidence='START_EXCEPTION_UNCERTAIN'
        Set-DFailure 'CHILD_START_EXCEPTION_UNCERTAIN' $stage
        # One association check on the same owned object, never a PID/name lookup.
        try {
            $childPid=$child.Id
            $childStarted=$true
            $waitAvailable=$true
            $launchEvidence='START_EXCEPTION_OWNED_ASSOCIATION'
        }
        catch { $childPid=$null }
        throw 'CONTROLLED_HOLD'
    }
    if (-not $startResult) {
        $confirmedNotStarted=$true
        $launchEvidence='START_RETURNED_FALSE_NO_NEW_PROCESS'
        Set-DFailure 'CHILD_START_FALSE_HOLD' $stage
        throw 'CONTROLLED_HOLD'
    }
    $startReturnedTrue=$true
    $childStarted=$true
    $waitAvailable=$true
    $launchEvidence='START_RETURNED_TRUE'
    $childPid=$child.Id
    Write-DRecord ([ordered]@{kind='D_CHILD_STARTED';callerPid=$callerPid;childPid=$childPid;launchUtc=$childLaunchUtc;sha256=$pin;globalProviderLifetime='UNKNOWN'})
}
catch {
    if ($null -eq $firstCode) {$firstCode=$stage+'_FAILED'}
    if ($null -eq $firstStage) {$firstStage=$stage}
    if ($launchAttempted -and -not $confirmedNotStarted) {
        Write-DRecord ([ordered]@{kind='D_UNKNOWN_NO_OVERLAP';reason=$firstCode;failureStage=$firstStage;callerPid=$callerPid;childPid=$childPid;launchEvidence=$launchEvidence;startReturnedTrue=$startReturnedTrue;killRequested=$false})
    }
}
finally {
    if ($childStarted -or $launchUncertain) {Observe-DOwnedChild}
    # Start=false reaches cleanup without sleep. Start exceptions require observed owned
    # exit; unavailable observations retain UNKNOWN rather than assuming life or death.
    for ($index=0; $index -lt $pipes.Length; $index++) {
        $cleanupName='pipe'+$index
        try {
            if ($null -eq $pipes[$index].stream) {$cleanup[$cleanupName]='NOT_CREATED'}
            else {
                $pipes[$index].stream.Dispose()
                $cleanup[$cleanupName]=if ($pipes[$index].eof) {'DISPOSED_EOF_CONFIRMED'} else {'DISPOSED_AFTER_OWNED_EXIT_EOF_UNKNOWN'}
            }
        }
        catch {
            $cleanup[$cleanupName]='DISPOSE_FAILED'
            if ($null -eq $firstCode) {$firstStage='CLEANUP_PIPE';$firstCode='CLEANUP_PIPE_FAILED'}
        }
    }
    foreach ($resource in @(
        @{name='child';value=$child},@{name='imageLock';value=$imageLock},@{name='sourceLock';value=$sourceLock},
        @{name='hasher';value=$hasher},@{name='identity';value=$identity},@{name='osKey';value=$osKey},@{name='regBase';value=$regBase}
    )) {
        $cleanup[$resource.name] = 'NOT_CREATED'
        if ($null -ne $resource.value) {
            try {$resource.value.Dispose();$cleanup[$resource.name]='DISPOSED'}
            catch {
                $cleanup[$resource.name]='DISPOSE_FAILED'
                if ($null -eq $firstCode) {$firstStage='CLEANUP_'+$resource.name;$firstCode=$firstStage+'_FAILED'}
            }
        }
    }
    $clock.Stop()
}
$result = if ($null -eq $firstCode) {'D_OWNED_EXIT0_RECORDED_I_NOT_AUTHORIZED'} else {'D_HOLD'}
$logCounts = @(); foreach ($pipe in $pipes) {$logCounts += [ordered]@{name=$pipe.name;bytesRead=$pipe.bytes;eof=$pipe.eof;fault=$pipe.fault;rawRetainedBytes=0;overWarning=($pipe.bytes -gt $rawLogWarningBytes)}}
Write-DRecord ([ordered]@{
    kind='D_TERMINAL';result=$result;callerPid=$callerPid;inlineUtc=$callerUtc;childPid=$childPid;childLaunchUtc=$childLaunchUtc
    firstFailureCode=$firstCode;failureStage=$firstStage;elapsedMs=$clock.ElapsedMilliseconds
    childStarted=$childStarted;childExitObserved=$childExited;childExit=$childExit;pipeEofConfirmed=$drainConfirmed
    startReturnedTrue=$startReturnedTrue;confirmedNotStarted=$confirmedNotStarted;launchUncertain=$launchUncertain;launchEvidence=$launchEvidence;ownedWaitAvailable=$waitAvailable
    dispatchUnixMs=$DispatchUnixMs;cutoffUnixMs=$CutoffUnixMs;remainingAtEntryMs=$remainingAtEntryMs;drainGraceExpired=$drainGraceExpired
    observationExpired=$observationExpired;softResourceWarning=$softWarning;logs=$logCounts;cleanup=$cleanup
    parentCreationRequested=$parentCreationRequested;layoutCreationRequested=$layoutCreationRequested;copyRequested=$copyRequested
    sourceAndPartialFiles='PRESERVED';userNumericBudget='UNKNOWN';downloadTotal='UNKNOWN';managerIdentity='UNKNOWN';dUseRights=$DUseRightsDecision
    globalProviderQuiescence='UNKNOWN';historicalReleaseBinding='UNKNOWN';installerI='NOT_AUTHORIZED';native='NOT_AUTHORIZED'
})
if ($null -eq $firstCode) {exit 0}
exit 1
