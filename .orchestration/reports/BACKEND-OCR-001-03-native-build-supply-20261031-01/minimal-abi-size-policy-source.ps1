throw 'SOURCE_ONLY_SIZE_POLICY_PREPARATION_CYCLE_2_OF_2_EXHAUSTED_NO_EXECUTION'
# SOURCE SPECIMEN ONLY. The guard above is unconditional; no invocation is approved.
# Unreachable historical plan/output/attempt2 names below are NOT a new execution candidate.
# PS7 required; do not invoke this file to check its syntax.
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$qaRoot='C:/Dev/qa-visual-automation'
$qaOwn=Join-Path $qaRoot '.orchestration/reports/BACKEND-OCR-001-03-native-build-supply-20261031-01'
$qaPlanPath=Join-Path $qaOwn 'minimal-abi-diagnostic-plan.json'
$qaRun=Join-Path $qaOwn 'compile-link-14-51-execution-2'
$qaEncoding=[Text.UTF8Encoding]::new($false)
$qaLocks=[Collections.Generic.Dictionary[string,object]]::new([StringComparer]::OrdinalIgnoreCase)
$qaClock=[Diagnostics.Stopwatch]::StartNew()
$qaUnknown=$false
$qaLifetimeSafe=$false
$qaSizeBoundFailure=$null
$qaReleaseLibraries=@()
$qaRunCreated=$false
$qaChildren=[Collections.Generic.List[object]]::new()
function Budget {
    if($qaClock.Elapsed.TotalMilliseconds -gt 300000){throw 'TOTAL_OBSERVATION_BUDGET_EXPIRED'}
}
function Local-ToolRoot([object]$Value,[string]$Kind) {
    # Pure string checks only. Never touch an untrusted raw path to validate it.
    if($Value -isnot [string] -or $Value.Length -le 3 -or $Value.Length -gt 240 -or $Value -cnotmatch '^[cC]:\\'){throw 'LOCAL_C_TOOL_ROOT_REQUIRED'}
    $raw=$Value
    if($raw.Contains('/')){throw 'NONCANONICAL_TOOL_ROOT'}
    # SDK registry roots commonly have ONE trailing separator. No arbitrary trim.
    if($raw.EndsWith('\')){
        if($Kind -cne 'SDK' -or $raw.EndsWith('\\')){throw 'NONCANONICAL_TOOL_ROOT'}
        $raw=$raw.Substring(0,$raw.Length-1)
    }
    if($raw.Substring(2) -match '[:\x00-\x1f\x7f*?"<>|]' -or $raw -match '\\\\'){throw 'TOOL_ROOT_SYNTAX'}
    foreach($part in $raw.Substring(3).Split('\')){
        if(-not $part -or $part -in @('.','..') -or $part.EndsWith('.') -or $part.EndsWith(' ') -or $part -match '^(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\.|$)'){throw 'NONCANONICAL_TOOL_ROOT'}
    }
    $full=[IO.Path]::GetFullPath($raw)
    if(-not [string]::Equals($raw,$full,[StringComparison]::OrdinalIgnoreCase)){throw 'NONCANONICAL_TOOL_ROOT'}
    $allowed=if($Kind -ceq 'VS'){
        $full -match '^C:\\Program Files(?: \(x86\))?\\Microsoft Visual Studio\\[^\\]+(?:\\[^\\]+)*$'
    }elseif($Kind -ceq 'SDK'){
        $full -match '^C:\\Program Files(?: \(x86\))?\\Windows Kits\\10$'
    }else{$false}
    if(-not $allowed){throw 'TOOL_ROOT_OUTSIDE_FIXED_LOCAL_PREFIX'}
    return $full
}
function Safe-Path([string]$Path) {
    $full=[IO.Path]::GetFullPath($Path)
    # Ancestor-first; no resolving/traversing a reparse point to inspect children.
    $parts=[Collections.Generic.List[string]]::new()
    for($cur=$full;$cur;$cur=[IO.Path]::GetDirectoryName($cur)){$parts.Add($cur)}
    for($i=$parts.Count-1;$i -ge 0;$i--){
        Budget
        $item=Get-Item -LiteralPath $parts[$i] -Force
        if(($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0){throw 'REPARSE_STOP'}
    }
    return $full
}
function Digest([IO.Stream]$Stream) {
    $Stream.Position=0
    $sha=[Security.Cryptography.SHA256]::Create()
    try{return [Convert]::ToHexString($sha.ComputeHash($Stream)).ToLowerInvariant()}finally{$sha.Dispose();$Stream.Position=0}
}
function Release-LibraryRoles([string]$ValidatedSdkRoot,[string]$ValidatedMsvcRoot) {
    # Pure path construction; SDK root passes the unchanged lexical P2 gate.
    # The real owner calls this only after both roots' existing Safe-Path checks.
    $sdkRoot=Local-ToolRoot $ValidatedSdkRoot 'SDK'
    $rows=@(
        @{role='RELEASE_MSVC_LIBCMT';path=[IO.Path]::Combine($ValidatedMsvcRoot,'lib/x64/libcmt.lib');fixed_cap=33554432L;expected_length=$null},
        @{role='RELEASE_MSVC_LIBVCRUNTIME';path=[IO.Path]::Combine($ValidatedMsvcRoot,'lib/x64/libvcruntime.lib');fixed_cap=33554432L;expected_length=$null},
        @{role='RELEASE_MSVC_OLDNAMES';path=[IO.Path]::Combine($ValidatedMsvcRoot,'lib/x64/oldnames.lib');fixed_cap=33554432L;expected_length=$null},
        @{role='RELEASE_MSVC_DELAYIMP';path=[IO.Path]::Combine($ValidatedMsvcRoot,'lib/x64/delayimp.lib');fixed_cap=33554432L;expected_length=$null},
        @{role='RELEASE_SDK_UCRT';path=[IO.Path]::Combine($sdkRoot,'Lib/10.0.26100.0/ucrt/x64/libucrt.lib');fixed_cap=43370172L;expected_length=43370172L},
        @{role='RELEASE_SDK_KERNEL32';path=[IO.Path]::Combine($sdkRoot,'Lib/10.0.26100.0/um/x64/kernel32.lib');fixed_cap=33554432L;expected_length=$null}
    )
    $paths=[Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
    foreach($row in $rows){$row.path=[IO.Path]::GetFullPath($row.path);if(-not $paths.Add($row.path)){throw 'RELEASE_LIBRARY_PATH_NOT_DISTINCT'}}
    return $rows
}
function Resolve-FileSizePolicy([string]$FullPath,[string]$Role,[long]$RequestedMax,[bool]$HasRequestedMax) {
    $fixedCap=33554432L;$expected=$null
    if($Role -cne 'GENERAL'){
        $rows=@($qaReleaseLibraries | Where-Object { $_.role -ceq $Role })
        if($rows.Count -ne 1 -or -not [string]::Equals($rows[0].path,$FullPath,[StringComparison]::OrdinalIgnoreCase)){throw 'FILE_ROLE_EXACT_PATH_MISMATCH'}
        $fixedCap=[long]$rows[0].fixed_cap;$expected=$rows[0].expected_length
    }
    # A caller Max can only restrict. Omitted Max does not erase the fixed role cap.
    $cap=$fixedCap
    if($HasRequestedMax){$cap=[Math]::Min($cap,$RequestedMax)}
    if($cap -le 0){throw 'INVALID_REQUESTED_FILE_CAP'}
    return @{role=$Role;path=$FullPath;fixed_cap=$fixedCap;expected_length=$expected;maximum_inclusive=$cap}
}
function Assert-HeldFilePolicy($Row,$Policy,[long]$MeasuredLength) {
    if($null -ne $Row){
        if($Row.role -cne $Policy.role -or $Row.fixed_cap -ne $Policy.fixed_cap -or $Row.expected_length -ne $Policy.expected_length -or
           -not [string]::Equals($Row.path,$Policy.path,[StringComparison]::OrdinalIgnoreCase)){throw 'CACHED_FILE_POLICY_BINDING_MISMATCH'}
        # Reuse ownership/hash/unique registration; never widen an earlier cap.
        $Policy.maximum_inclusive=[Math]::Min($Policy.maximum_inclusive,$Row.applied_cap)
    }
    if($MeasuredLength -le 0 -or $MeasuredLength -gt $Policy.maximum_inclusive -or
       ($null -ne $Policy.expected_length -and $MeasuredLength -ne $Policy.expected_length)){
        $full=$Policy.path
        $recordable=($full.Length -le 4096 -and $full -cmatch '^[cC]:\\' -and $full.Substring(2) -notmatch '[:\x00-\x1f\x7f]')
        $cause=if($MeasuredLength -eq 0){'zero'}elseif($MeasuredLength -lt 0){'negative_length_unexpected'}elseif($MeasuredLength -gt $Policy.maximum_inclusive){'oversize'}else{'expected_length_mismatch'}
        $script:qaSizeBoundFailure=[ordered]@{code='FILE_SIZE_BOUND';path=$(if($recordable){$full}else{$null});path_recorded_exactly=$recordable;path_chars=$full.Length;path_chars_max=4096;path_omission=$(if($recordable){$null}else{'NOT_BOUNDED_VERIFIED_LOCAL_PATH'});role=$Policy.role;expected_length=$Policy.expected_length;measured_length=$MeasuredLength;minimum_exclusive=0;maximum_inclusive=$Policy.maximum_inclusive;fixed_role_cap=$Policy.fixed_cap;cause=$cause;measurement='SAME_OPEN_READ_ONLY_FILE_HANDLE_LENGTH';extra_path_queries=0;file_content_dumped=$false}
        throw 'FILE_SIZE_BOUND'
    }
    if($null -ne $Row){
        if($MeasuredLength -ne $Row.length){throw 'CACHED_HELD_FILE_LENGTH_DRIFT'}
        $Row.applied_cap=$Policy.maximum_inclusive
    }
}
function Hold-File([string]$Path,[long]$Max=33554432,[string]$Role='GENERAL') {
    $full=[IO.Path]::GetFullPath($Path)
    $policy=Resolve-FileSizePolicy $full $Role $Max ($PSBoundParameters.ContainsKey('Max'))
    $full=Safe-Path $full
    if($qaLocks.ContainsKey($full)){
        $row=$qaLocks[$full]
        Assert-HeldFilePolicy $row $policy ([long]$row.stream.Length)
        return $row
    }
    if((Get-Item -LiteralPath $full -Force).PSIsContainer){throw 'REGULAR_FILE_REQUIRED'}
    # Read-only sharing denies new writers/deleters; an existing conflicting writer also stops.
    $s=[IO.File]::Open($full,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read)
    try{
        $qaMeasuredLength=[long]$s.Length
        Assert-HeldFilePolicy $null $policy $qaMeasuredLength
        $row=[ordered]@{path=$full;length=$qaMeasuredLength;sha256=(Digest $s);stream=$s;role=$policy.role;fixed_cap=$policy.fixed_cap;expected_length=$policy.expected_length;applied_cap=$policy.maximum_inclusive}
        $qaLocks.Add($full,$row)
        return $row
    }catch{$s.Dispose();throw}
}
function Assert-Pin($Pin) {
    $row=Hold-File (Join-Path $qaRoot $Pin.path) 33554432
    if($row.length -ne $Pin.length -or $row.sha256 -cne $Pin.sha256){throw ('PIN_DRIFT '+$Pin.path)}
}
function New-Json([string]$Path,$Value,[bool]$Recovery=$false) {
    # Failure/lifetime evidence must still be attempted after the work budget.
    if(-not $Recovery){Budget}
    $b=$qaEncoding.GetBytes(($Value|ConvertTo-Json -Depth 16)+[Environment]::NewLine)
    $s=[IO.File]::Open($Path,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
    try{$s.Write($b,0,$b.Length);$s.Flush($true)}finally{$s.Dispose()}
}
function New-Directory([string]$Path) {
    if(Test-Path -LiteralPath $Path){throw 'CREATE_NEW_DIRECTORY_REQUIRED'}
    [void](Safe-Path ([IO.Path]::GetDirectoryName($Path)))
    [void][IO.Directory]::CreateDirectory($Path)
    [void](Safe-Path $Path)
}
function Hold-Tree([string]$Path,[string[]]$Extensions=@()) {
    $queue=[Collections.Generic.Queue[string]]::new();$queue.Enqueue((Safe-Path $Path))
    $dirs=0;$files=0;$bytes=0L
    while($queue.Count){
        Budget;$dir=$queue.Dequeue();$dirs++
        if($dirs -gt 1024){throw 'TREE_DIRECTORY_BOUND'}
        # Enumerate each directory nonrecursively, check before descent; stop >4096 entries.
        $items=[Collections.Generic.List[object]]::new()
        foreach($entry in [IO.Directory]::EnumerateFileSystemEntries($dir)){
            if($items.Count -ge 4096){throw 'DIRECTORY_ENTRY_BOUND'}
            [void](Safe-Path $entry);$items.Add((Get-Item -LiteralPath $entry -Force))
        }
        foreach($entry in $items){
            if($entry.PSIsContainer){$queue.Enqueue($entry.FullName)}
            elseif($Extensions.Count -eq 0 -or $Extensions -contains $entry.Extension.ToLowerInvariant()){
                $files++;$bytes+=$entry.Length
                if($files -gt 10000 -or $bytes -gt 1073741824){throw 'TREE_BYTE_OR_FILE_BOUND'}
                [void](Hold-File $entry.FullName)
            }
        }
    }
    if($files -eq 0){throw 'EMPTY_INPUT_TREE'}
    return [ordered]@{path=$Path;files=$files;bytes=$bytes;directories=$dirs}
}
function Confirm-Stability {
    foreach($row in $qaLocks.Values){
        Budget;[void](Safe-Path $row.path)
        if($row.stream.Length -ne $row.length -or (Digest $row.stream) -cne $row.sha256){throw 'HELD_FILE_DRIFT'}
        # Reopen by exact name too. File locks do not seal parent-directory namespaces.
        $s=[IO.File]::Open($row.path,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read)
        try{if($s.Length -ne $row.length -or (Digest $s) -cne $row.sha256){throw 'NAMED_FILE_DRIFT'}}finally{$s.Dispose()}
    }
}
function Capture-Phase($Owned,[string]$Phase) {
    if($Owned.phase_tasks.ContainsKey($Phase)){return $Owned.phase_tasks[$Phase]}
    if($Owned.phase_attempted.ContainsKey($Phase)){throw 'CAPTURE_PHASE_CREATION_UNCONFIRMED_NO_REPEAT'}
    $Owned.phase_attempted[$Phase]=$true
    $parts=[Collections.Generic.List[Threading.Tasks.Task]]::new()
    $Owned.phase_parts[$Phase]=$parts
    # Retain each returned task immediately even if the second creation throws.
    switch($Phase){
        'COPY' {$parts.Add($Owned.copy_out);$parts.Add($Owned.copy_err)}
        'FLUSH' {$parts.Add($Owned.out.FlushAsync());$parts.Add($Owned.err.FlushAsync())}
        'DISPOSE' {$parts.Add($Owned.out.DisposeAsync().AsTask());$parts.Add($Owned.err.DisposeAsync().AsTask())}
        default {throw 'UNKNOWN_CAPTURE_PHASE'}
    }
    $all=[Threading.Tasks.Task]::WhenAll($parts.ToArray())
    $Owned.phase_tasks[$Phase]=$all
    return $all
}
function Invoke-Owned([string]$Label,[string]$Exe,[string[]]$Argv,$Environment) {
    Budget
    $info=[Diagnostics.ProcessStartInfo]::new()
    $info.FileName=$Exe;$info.WorkingDirectory=$qaRun;$info.UseShellExecute=$false;$info.CreateNoWindow=$true
    $info.RedirectStandardOutput=$true;$info.RedirectStandardError=$true;$info.RedirectStandardInput=$true
    $info.Environment.Clear()
    foreach($key in $Environment.Keys){$info.Environment.Add($key,$Environment[$key])}
    foreach($arg in $Argv){$info.ArgumentList.Add($arg)}
    New-Json (Join-Path $qaRun ($Label+'-intent.json')) ([ordered]@{exe=$Exe;argv=$Argv;environment=$Environment;wait_ms=60000;drain_ms=10000;kill_permitted=$false})
    $p=[Diagnostics.Process]::new();$p.StartInfo=$info
    $out=[IO.FileStream]::new((Join-Path $qaRun ($Label+'-stdout.bin')),[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read,65536,[IO.FileOptions]::Asynchronous)
    $err=[IO.FileStream]::new((Join-Path $qaRun ($Label+'-stderr.bin')),[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read,65536,[IO.FileOptions]::Asynchronous)
    $owned=[ordered]@{label=$Label;process=$p;out=$out;err=$err;start_attempted=$false;started=$false;exit_confirmed=$false;exit_code_confirmed=$false;drained=$false;copy_out=$null;copy_err=$null;phase_tasks=@{};phase_attempted=@{};phase_parts=@{};phase_completed=@{};capture_fault=$null;handle=$null}
    $qaChildren.Add($owned)
    try{
        # A throwing/false Start is not evidence that no child was created.
        $owned.start_attempted=$true
        if(-not $p.Start()){throw 'START_UNCONFIRMED'};$owned.started=$true
        $clock=[Diagnostics.Stopwatch]::StartNew();$owned.handle=$p.SafeHandle
        $owned.copy_out=$p.StandardOutput.BaseStream.CopyToAsync($out)
        $owned.copy_err=$p.StandardError.BaseStream.CopyToAsync($err)
        $identity=[ordered]@{pid=$p.Id;start_utc=$p.StartTime.ToUniversalTime().ToString('o');handle=$owned.handle.DangerousGetHandle().ToInt64().ToString('x')}
        $p.StandardInput.Close()
        New-Json (Join-Path $qaRun ($Label+'-process.json')) $identity
        $left=[int][Math]::Max(0,[Math]::Floor(60000-$clock.Elapsed.TotalMilliseconds))
        $owned.exit_confirmed=$p.WaitForExit($left)
        if(-not $owned.exit_confirmed -or $clock.Elapsed.TotalMilliseconds -gt 60000){throw 'CHILD_DEADLINE_UNKNOWN_NO_OVERLAP'}
        $drain=[Diagnostics.Stopwatch]::StartNew()
        foreach($phase in @('COPY','FLUSH','DISPOSE')){
            $all=Capture-Phase $owned $phase
            $left=[int][Math]::Max(0,[Math]::Floor(10000-$drain.Elapsed.TotalMilliseconds))
            if($left -eq 0 -or (-not $all.IsCompleted -and -not $all.Wait($left))){throw ('DRAIN_UNKNOWN_'+$phase)}
            [void]$all.GetAwaiter().GetResult()
            $owned.phase_completed[$phase]=$true
            if($drain.Elapsed.TotalMilliseconds -gt 10000){throw ('DRAIN_UNKNOWN_'+$phase)}
        }
        $owned.drained=$true
        $code=$p.ExitCode
        $owned.exit_code_confirmed=$true
        if((Get-Item -LiteralPath (Join-Path $qaRun ($Label+'-stdout.bin'))).Length -gt 33554432 -or (Get-Item -LiteralPath (Join-Path $qaRun ($Label+'-stderr.bin'))).Length -gt 33554432){throw 'CAPTURE_TOO_LARGE_NO_ACCEPTANCE'}
        New-Json (Join-Path $qaRun ($Label+'-terminal.json')) ([ordered]@{identity=$identity;exit_code=$code;owned_exit=$true;copy_flush_dispose_completed=$true;termination_requests=0;stdout_sha256=(Get-FileHash -LiteralPath (Join-Path $qaRun ($Label+'-stdout.bin'))).Hash.ToLowerInvariant();stderr_sha256=(Get-FileHash -LiteralPath (Join-Path $qaRun ($Label+'-stderr.bin'))).Hash.ToLowerInvariant();descendant_quiescence='NOT_GLOBALLY_OBSERVED';completed_utc=[DateTimeOffset]::UtcNow.ToString('o')})
        if($code -ne 0){throw ('CHILD_NONZERO_'+$Label)}
    }catch{
        if($owned.start_attempted -and (-not $owned.exit_confirmed -or -not $owned.exit_code_confirmed -or -not $owned.drained)){$script:qaUnknown=$true}
        throw
    }
}

function Wait-UncertainOwned {
    # Continue INSIDE this still-live pwsh -File caller. Never return to build,
    # start another child, repeat Start/copy, or release input handles here.
    # No total lifetime timeout: uncertainty cannot safely be converted to exit.
    $tick=0
    while($true){
        $safe=$true
        foreach($owned in $qaChildren){
            if(-not $owned.start_attempted){continue}
            $p=$owned.process
            try{
                # Only the same Process object from the original Start attempt;
                # never reacquire a PID/name or infer absence from a failed getter.
                if($null -eq $owned.handle){$owned.handle=$p.SafeHandle}
                if($owned.handle.IsInvalid -or $owned.handle.IsClosed){throw 'OWNED_ASSOCIATION_UNKNOWN'}
                if($p.WaitForExit(0)){
                    [void]$p.ExitCode
                    $owned.exit_confirmed=$true;$owned.exit_code_confirmed=$true
                }
            }catch{$safe=$false}
            if($null -eq $owned.copy_out -or $null -eq $owned.copy_err -or $null -ne $owned.capture_fault){$safe=$false;continue}
            foreach($phase in @('COPY','FLUSH','DISPOSE')){
                try{
                    # Observe a retained pending task, or create a not-yet-started
                    # next phase once. Partial creation/fault is never retried.
                    $task=Capture-Phase $owned $phase
                    if(-not $task.IsCompleted){$safe=$false;break}
                    [void]$task.GetAwaiter().GetResult();$owned.phase_completed[$phase]=$true
                }catch{$owned.capture_fault='CAPTURE_PHASE_FAULT_'+$phase;$safe=$false;break}
            }
            $owned.drained=($owned.phase_completed.ContainsKey('DISPOSE') -and $null -eq $owned.capture_fault)
            if(-not $owned.exit_confirmed -or -not $owned.exit_code_confirmed -or -not $owned.drained){$safe=$false}
        }
        if($safe){
            try{New-Json (Join-Path $qaRun 'unknown-resolved-stop.json') ([ordered]@{status='LIFETIME_RESOLVED_AFTER_UNKNOWN_BUILD_REMAINS_FAILED';owned_exit_and_code=$true;copy_flush_dispose_completed=$true;new_child_starts=0;retry=$false;completed_utc=[DateTimeOffset]::UtcNow.ToString('o')}) -Recovery $true}catch{
                try{[Console]::Error.WriteLine('LIFETIME_RESOLVED_EVIDENCE_WRITE_FAILED_BUILD_STILL_FAILED')}catch{}
            }
            return $true
        }
        if($tick % 30 -eq 0){
            try{
                $state=@($qaChildren | ForEach-Object {[ordered]@{label=$_.label;start_attempted=$_.start_attempted;start_returned_true=$_.started;owned_exit=$_.exit_confirmed;exit_code_confirmed=$_.exit_code_confirmed;copy_tasks_present=($null -ne $_.copy_out -and $null -ne $_.copy_err);completed_phases=@($_.phase_completed.Keys);capture_fault=$_.capture_fault}})
                [Console]::Error.WriteLine('UNKNOWN_NO_OVERLAP_CALLER_STILL_ALIVE '+($state|ConvertTo-Json -Depth 5 -Compress))
            }catch{}
        }
        $tick++;[Threading.Thread]::Sleep(1000)
    }
}

$qaExit=1
try{
    if($PSVersionTable.PSVersion.Major -lt 7 -or [IO.Path]::GetFullPath($PSScriptRoot) -ne [IO.Path]::GetFullPath($qaOwn)){throw 'FIXED_PS7_LOCATION'}
    $planRow=Hold-File $qaPlanPath 1048576
    if($planRow.sha256 -cne $PlanSha256){throw 'PLAN_DRIFT'}
    $qaPlan=Get-Content -LiteralPath $qaPlanPath -Raw|ConvertFrom-Json
    foreach($pin in $qaPlan.pins){Assert-Pin $pin}
    # Existing attempt directory is consumed or UNKNOWN. Never delete/reset/reuse it.
    New-Directory $qaRun
    $qaRunCreated=$true
    New-Json (Join-Path $qaRun 'intent.json') ([ordered]@{plan_sha256=$PlanSha256;wrapper_pid=$PID;wrapper_start_utc=([Diagnostics.Process]::GetCurrentProcess()).StartTime.ToUniversalTime().ToString('o');attempt=2;scope='MINIMAL_ABI_COMPILE_LINK_ONLY';historical_grants='UNCHANGED';no_retry=$true})

    # Bounded tool-path binding needed for THIS test; not another metadata collector.
    $instances=Safe-Path 'C:/ProgramData/Microsoft/VisualStudio/Packages/_Instances'
    $states=[Collections.Generic.List[object]]::new()
    foreach($dir in [IO.Directory]::EnumerateDirectories($instances)){
        if($states.Count -ge 4){throw 'INSTANCE_BOUND'}
        [void](Safe-Path $dir)
        $state=Hold-File (Join-Path $dir 'state.json') 8388608
        $json=Get-Content -LiteralPath $state.path -Raw|ConvertFrom-Json
        $states.Add($json)
    }
    $roots=@($states | Where-Object { $_.PSObject.Properties.Name -contains 'installationPath' } | ForEach-Object { $_.installationPath })
    if($roots.Count -ne 1 -or $roots[0] -isnot [string]){throw 'SINGLE_INSTALLED_ROOT_REQUIRED'}
    $vsString=Local-ToolRoot $roots[0] 'VS'
    $vs=Safe-Path $vsString
    $msvc=Safe-Path (Join-Path $vs 'VC/Tools/MSVC/14.51.36231')
    $bin=Safe-Path (Join-Path $msvc 'bin/Hostx64/x64')
    $cl=(Hold-File (Join-Path $bin 'cl.exe')).path
    $link=(Hold-File (Join-Path $bin 'link.exe')).path
    $versions=[ordered]@{}
    foreach($tool in @($cl,$link)){
        $v=[Diagnostics.FileVersionInfo]::GetVersionInfo($tool)
        $expected=if($tool -eq $cl){'19.51.36260.0'}else{'14.51.36260.0'}
        if($v.FileVersion -cne $expected -or $v.ProductVersion -cne '14.51.36260.0'){throw 'TOOL_VERSION_DRIFT'}
        $versions[$tool]=[ordered]@{file_version=$v.FileVersion;product_version=$v.ProductVersion}
        # Minimal PE header check of the executable file; never run it for metadata.
        $s=$qaLocks[$tool].stream;$buf=[byte[]]::new(4096);$n=$s.Read($buf,0,$buf.Length);$s.Position=0
        if($n -lt 256 -or [BitConverter]::ToUInt16($buf,0) -ne 0x5a4d){throw 'TOOL_PE'}
        $pe=[BitConverter]::ToUInt32($buf,60)
        if($pe -gt ($n-26) -or [BitConverter]::ToUInt32($buf,$pe) -ne 0x4550 -or [BitConverter]::ToUInt16($buf,($pe+4)) -ne 0x8664){throw 'TOOL_AMD64_REQUIRED'}
    }
    $reg=[Microsoft.Win32.RegistryKey]::OpenBaseKey([Microsoft.Win32.RegistryHive]::LocalMachine,[Microsoft.Win32.RegistryView]::Registry32)
    try{
        $key=$reg.OpenSubKey('SOFTWARE\Microsoft\Windows Kits\Installed Roots',$false)
        if($null -eq $key){throw 'SDK_REGISTRY_ABSENT'}
        try{$sdkValue=$key.GetValue('KitsRoot10',$null,[Microsoft.Win32.RegistryValueOptions]::DoNotExpandEnvironmentNames)}finally{$key.Dispose()}
    }finally{$reg.Dispose()}
    if($sdkValue -isnot [string]){throw 'SDK_ROOT_REQUIRED'}
    $sdkString=Local-ToolRoot $sdkValue 'SDK'
    $sdk=Safe-Path $sdkString
    $sdkInc=Safe-Path (Join-Path $sdk 'Include/10.0.26100.0')
    $sdkLib=Safe-Path (Join-Path $sdk 'Lib/10.0.26100.0')
    $trees=[Collections.Generic.List[object]]::new()
    $trees.Add((Hold-Tree $bin @('.exe','.dll')))
    $includeDirs=@((Join-Path $msvc 'include'),(Join-Path $sdkInc 'ucrt'),(Join-Path $sdkInc 'shared'),(Join-Path $sdkInc 'um'))
    foreach($dir in $includeDirs){$trees.Add((Hold-Tree $dir @()))}
    # Close the library set explicitly instead of inventorying unrelated debug/platform libraries.
    # /NODEFAULTLIB below prevents unpinned default-library search from widening it.
    $qaReleaseLibraries=@(Release-LibraryRoles $sdk $msvc)
    $nativeLibs=@($qaReleaseLibraries | ForEach-Object { $_.path })
    foreach($required in @((Join-Path $msvc 'include/vcruntime.h'),(Join-Path $sdkInc 'um/Windows.h'),(Join-Path $sdkInc 'ucrt/stdio.h'))){[void](Hold-File $required)}
    foreach($library in $qaReleaseLibraries){[void](Hold-File $library.path -Role $library.role)}

    # Stage only the accepted214+1 mapping into this new test output, no vendor/build gate changes.
    $receipt=Get-Content -LiteralPath (Join-Path $qaOwn 'static-member-observations-isolated-bounded.json') -Raw|ConvertFrom-Json
    if($receipt.headers_artifact.files.Count -ne 214 -or $receipt.import_library_artifact.files.Count -ne 1){throw 'SUPPLY_COUNT'}
    $package=(Hold-File (Join-Path $qaOwn 'python.3.12.10.nupkg')).stream
    $zip=[IO.Compression.ZipArchive]::new($package,[IO.Compression.ZipArchiveMode]::Read,$true)
    try{
        if($zip.Entries.Count -gt 10000){throw 'ZIP_COUNT'}
        $selected=@($receipt.headers_artifact.files)+@($receipt.import_library_artifact.files)
        $seen=[Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
        foreach($pin in $selected){
            Budget
            if($pin.path -cnotmatch '^build/(include/[a-zA-Z0-9_./-]+|lib/python312\.lib)$' -or $pin.path -match '(^|/)\.\.?(/|$)' -or -not $seen.Add($pin.path)){throw 'SUPPLY_PATH'}
            $expectedMember=if($pin.path.StartsWith('build/include/')){'tools/include/'+$pin.path.Substring(14)}else{'tools/libs/python312.lib'}
            if($pin.member -cne $expectedMember){throw 'SUPPLY_MAPPING'}
            $matches=@($zip.Entries | Where-Object FullName -CEQ $pin.member)
            if($matches.Count -ne 1 -or $matches[0].Length -ne $pin.length -or $pin.length -gt 8388608){throw 'MEMBER_IDENTITY'}
            $target=Join-Path $qaRun $pin.path
            [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($target));[void](Safe-Path ([IO.Path]::GetDirectoryName($target)))
            $input=$matches[0].Open();$output=[IO.File]::Open($target,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None)
            try{
                $buf=[byte[]]::new(65536);$total=0L
                while(($n=$input.Read($buf,0,$buf.Length)) -gt 0){Budget;$total+=$n;if($total -gt $pin.length){throw 'EXPANDED_BOUND'};$output.Write($buf,0,$n)}
                $output.Flush($true)
            }finally{$output.Dispose();$input.Dispose()}
            $row=Hold-File $target 8388608
            if($row.length -ne $pin.length -or $row.sha256 -cne $pin.sha256){throw 'STAGED_PIN_DRIFT'}
        }
    }finally{$zip.Dispose()}
    New-Directory (Join-Path $qaRun 'temp')
    $win=Safe-Path ([Environment]::GetFolderPath([Environment+SpecialFolder]::Windows))
    $envChild=[ordered]@{SystemRoot=$win;WINDIR=$win;PATH=($bin+';'+(Join-Path $win 'System32'));TEMP=(Join-Path $qaRun 'temp');TMP=(Join-Path $qaRun 'temp');VSLANG='1033';INCLUDE=(([string[]]@((Join-Path $qaRun 'build/include'))+$includeDirs)-join ';');LIB=''}
    $src=Join-Path $qaOwn 'minimal-abi.cc';$obj=Join-Path $qaRun 'minimal-abi.obj';$exe=Join-Path $qaRun 'minimal-abi.exe'
    $compile=@('/nologo','/c','/O2','/MT','/EHsc','/std:c++17','/W4','/Z7','/Brepro','/showIncludes',('/Fo'+$obj),$src)
    $linkArgs=@('/NOLOGO','/MACHINE:X64','/SUBSYSTEM:CONSOLE','/INCREMENTAL:NO','/DYNAMICBASE','/NXCOMPAT','/Brepro','/NODEFAULTLIB','/DELAYLOAD:python312.dll','/DEPENDENTLOADFLAG:0x800',('/OUT:'+$exe),$obj,(Join-Path $qaRun 'build/lib/python312.lib'))+$nativeLibs
    Confirm-Stability
    $manifest=@($qaLocks.Values | Sort-Object path | ForEach-Object { [ordered]@{path=$_.path;length=$_.length;sha256=$_.sha256} })
    New-Json (Join-Path $qaRun 'preflight.json') ([ordered]@{scope='SAME_TEST_INPUT_BINDING_NOT_QUALIFICATION';msvc_directory='14.51.36231';sdk_directory='10.0.26100.0';versions=$versions;files=$manifest;trees=$trees;compile=$compile;link=$linkArgs;environment=$envChild;installer_exit='UNKNOWN';reboot='UNKNOWN';namespace_stability='PRE_POST_OBSERVATIONS_ONLY_NOT_ATOMIC_DIRECTORY_SEAL';known_prior_execution=$qaPlan.no_overlap_evidence})
    Invoke-Owned 'compile' $cl $compile $envChild
    Confirm-Stability
    [void](Hold-File $obj)
    Invoke-Owned 'link' $link $linkArgs $envChild
    Confirm-Stability
    [void](Hold-File $exe)
    . (Join-Path $qaOwn 'assert-minimal-abi-pe.ps1')
    $peResult=Assert-MinimalAbiPe $exe
    New-Json (Join-Path $qaRun 'pe-static.json') $peResult
    Confirm-Stability
    New-Json (Join-Path $qaRun 'result.json') ([ordered]@{status='MINIMAL_ABI_COMPILE_LINK_AND_STATIC_PE_PASS_ONLY';attempt=2;child_invocations=2;produced_image_executions=0;qualification='NOT_ESTABLISHED';full_host='NOT_COMPILED';plan_sha256=$PlanSha256;completed_utc=[DateTimeOffset]::UtcNow.ToString('o')})
    $qaExit=0
}catch{
    if($qaRunCreated){
        try{New-Json (Join-Path $qaRun 'stop.json') ([ordered]@{status=$(if($qaUnknown){'UNKNOWN_STOP_NO_OVERLAP_CALLER_REMAINS_ALIVE'}else{'FAILED_STOP'});reason=$_.Exception.Message;file_size_bound=$qaSizeBoundFailure;no_retry=$true;no_overlap=$true;termination_requests=0;preserve_outputs=$true;observation=$(if($qaUnknown){'LIVE_CALLER_OBSERVATION_BEFORE_RELEASE_OR_EXIT'}else{'NO_PENDING_OWNED_LIFETIME'})}) -Recovery $true}catch{[Console]::Error.WriteLine('EVIDENCE_WRITE_FAILED_UNKNOWN_NO_OVERLAP')}
    }
    [Console]::Error.WriteLine('STOP: '+$_.Exception.Message)
    if($null -ne $qaSizeBoundFailure){[Console]::Error.WriteLine('FILE_SIZE_BOUND_CONTEXT '+($qaSizeBoundFailure|ConvertTo-Json -Depth 3 -Compress))}
}finally{
    if($qaUnknown){$qaLifetimeSafe=Wait-UncertainOwned}
    if(-not $qaUnknown -or $qaLifetimeSafe){foreach($row in $qaLocks.Values){$row.stream.Dispose()}}
    # Unknown keeps this caller executing above; globals cannot outlive pwsh exit.
    # External caller/OS termination destroys this protection and remains UNKNOWN.
}
exit $qaExit
