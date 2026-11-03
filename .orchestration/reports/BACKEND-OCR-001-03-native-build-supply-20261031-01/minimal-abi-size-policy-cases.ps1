throw 'PREPARED_CASE_SOURCE_ONLY_NOT_AUTHORIZED_FOR_EXECUTION'
# No test or target function has been run. A separate exact decision is required.
# Synthetic metadata only; no 43MB allocation, host file, or native/compiler work.
function Invoke-PreparedSizePolicyCases {
    param([Parameter(Mandatory)][string]$SourcePath,
          [Parameter(Mandatory)][ValidatePattern('^[a-f0-9]{64}$')][string]$SourceSha256)
    Set-StrictMode -Version Latest
    $ErrorActionPreference='Stop'
    $text=[IO.File]::ReadAllText($SourcePath)
    $sha=[Security.Cryptography.SHA256]::Create()
    try{$actual=[Convert]::ToHexString($sha.ComputeHash([Text.Encoding]::UTF8.GetBytes($text))).ToLowerInvariant()}finally{$sha.Dispose()}
    if($actual -cne $SourceSha256){throw 'CASE_SOURCE_PIN_MISMATCH'}
    $tokens=$null;$errors=$null
    $ast=[Management.Automation.Language.Parser]::ParseInput($text,[ref]$tokens,[ref]$errors)
    if($errors.Count){throw 'CASE_SOURCE_SYNTAX'}
    foreach($name in @('Local-ToolRoot','Release-LibraryRoles','Resolve-FileSizePolicy','Assert-HeldFilePolicy','Hold-File')){
        $nodes=@($ast.FindAll({param($node) $node -is [Management.Automation.Language.FunctionDefinitionAst] -and $node.Name -ceq $name},$true))
        if($nodes.Count -ne 1){throw 'CASE_FUNCTION_NOT_UNIQUE'}
        # Only the selected actual function definitions, never the guarded runner.
        . ([ScriptBlock]::Create($nodes[0].Extent.Text))
    }
    # Cached Hold-File cases isolate role/cap/ownership reuse. This lexical stub
    # performs no filesystem lookup and is NOT a P2/reparse qualification test.
    function Safe-Path([string]$Path){return [IO.Path]::GetFullPath($Path)}
    function Get-Item {throw 'UNEXPECTED_TARGET_FILE_IO_IN_PREPARED_CACHE_CASE'}
    $qaReleaseLibraries=@(Release-LibraryRoles 'C:\Program Files (x86)\Windows Kits\10' 'C:\Program Files\Microsoft Visual Studio\18\Example\VC\Tools\MSVC\14.51.36231')
    $qaLocks=[Collections.Generic.Dictionary[string,object]]::new([StringComparer]::OrdinalIgnoreCase)
    $script:qaSizeBoundFailure=$null
    $completed=[Collections.Generic.List[string]]::new()
    function Check([bool]$Condition,[string]$Name){if(-not $Condition){throw ('CASE_FAILED '+$Name)}}
    function Reject([ScriptBlock]$Action,[string]$Expected,[string]$Name){
        $caught=$null
        try{& $Action}catch{$caught=$_.Exception.Message}
        Check ($caught -ceq $Expected) $Name
        $completed.Add($Name)
    }
    function Make-Row($Policy,[long]$Length){
        return [ordered]@{path=$Policy.path;length=$Length;sha256='SYNTHETIC_NOT_IDENTITY';stream=[pscustomobject]@{Length=$Length};role=$Policy.role;fixed_cap=$Policy.fixed_cap;expected_length=$Policy.expected_length;applied_cap=$Policy.maximum_inclusive}
    }
    $ucrt=@($qaReleaseLibraries|Where-Object role -ceq 'RELEASE_SDK_UCRT')[0]
    $exact=Resolve-FileSizePolicy $ucrt.path $ucrt.role 33554432 $false
    Check ($exact.maximum_inclusive -eq 43370172 -and $exact.expected_length -eq 43370172) 'exact-role-policy'
    Assert-HeldFilePolicy $null $exact 43370172
    $completed.Add('exact-role-path-expected-length')
    foreach($length in @(0L,43370171L,43370173L)){
        Reject {Assert-HeldFilePolicy $null (Resolve-FileSizePolicy $ucrt.path $ucrt.role 33554432 $false) $length} 'FILE_SIZE_BOUND' ('expected-reject-'+$length)
    }
    Check ($script:qaSizeBoundFailure.measured_length -eq 43370173 -and $script:qaSizeBoundFailure.maximum_inclusive -eq 43370172) 'bound-evidence-metadata'
    Reject {Resolve-FileSizePolicy 'C:\Elsewhere\libucrt.lib' $ucrt.role 33554432 $false} 'FILE_ROLE_EXACT_PATH_MISMATCH' 'same-basename-other-path'
    $general=Resolve-FileSizePolicy $ucrt.path 'GENERAL' 33554432 $false
    Reject {Assert-HeldFilePolicy $null $general 43370172} 'FILE_SIZE_BOUND' 'same-path-general-no-special-promotion'
    $kernel=@($qaReleaseLibraries|Where-Object role -ceq 'RELEASE_SDK_KERNEL32')[0]
    Reject {Resolve-FileSizePolicy $ucrt.path $kernel.role 33554432 $false} 'FILE_ROLE_EXACT_PATH_MISMATCH' 'other-release-role'
    Reject {Resolve-FileSizePolicy $ucrt.path 'NOT_A_FIXED_ROLE' 33554432 $false} 'FILE_ROLE_EXACT_PATH_MISMATCH' 'unknown-role'
    $wide=Resolve-FileSizePolicy $ucrt.path $ucrt.role 100000000 $true
    Check ($wide.maximum_inclusive -eq 43370172) 'caller-cannot-expand-role-cap'
    Reject {Assert-HeldFilePolicy $null $wide 43370173} 'FILE_SIZE_BOUND' 'caller-max-no-ucrt-expansion'
    foreach($library in @($qaReleaseLibraries|Where-Object role -cne 'RELEASE_SDK_UCRT')){
        $policy=Resolve-FileSizePolicy $library.path $library.role 100000000 $true
        Check ($policy.maximum_inclusive -eq 33554432 -and $null -eq $policy.expected_length) ('other-lib-policy-'+$library.role)
        Assert-HeldFilePolicy $null $policy 33554432
        Reject {Assert-HeldFilePolicy $null $policy 33554433} 'FILE_SIZE_BOUND' ('other-lib-cap-'+$library.role)
    }
    $smallPath=[IO.Path]::GetFullPath('C:\Synthetic\small.bin')
    foreach($cap in @(33554432L,8388608L)){
        $policy=Resolve-FileSizePolicy $smallPath 'GENERAL' $cap $true
        Assert-HeldFilePolicy $null $policy $cap
        Reject {Assert-HeldFilePolicy $null $policy ($cap+1)} 'FILE_SIZE_BOUND' ('general-bound-'+$cap)
    }
    Reject {Assert-HeldFilePolicy $null (Resolve-FileSizePolicy $smallPath 'GENERAL' 100000000 $true) 33554433} 'FILE_SIZE_BOUND' 'caller-max-no-general-expansion'
    Reject {Resolve-FileSizePolicy $smallPath 'GENERAL' 0 $true} 'INVALID_REQUESTED_FILE_CAP' 'nonpositive-request-cap'
    $row=Make-Row $exact 43370172
    $qaLocks.Add($row.path,$row)
    $originalStream=$row.stream
    [void](Hold-File $row.path -Role $ucrt.role)
    [void](Hold-File $row.path -Role $ucrt.role)
    Check ($qaLocks.Count -eq 1 -and [object]::ReferenceEquals($originalStream,$row.stream) -and $row.sha256 -ceq 'SYNTHETIC_NOT_IDENTITY') 'cache-single-unique-owner-hash-reuse'
    $completed.Add('cache-single-unique-owner-hash-reuse')
    Reject {Hold-File $row.path 33554432 -Role $ucrt.role} 'FILE_SIZE_BOUND' 'cached-smaller-cap'
    Reject {Hold-File $row.path} 'CACHED_FILE_POLICY_BINDING_MISMATCH' 'cached-special-to-general'
    $row.expected_length=43370171
    Reject {Hold-File $row.path -Role $ucrt.role} 'CACHED_FILE_POLICY_BINDING_MISMATCH' 'cached-expected-mismatch'
    $row.expected_length=43370172
    $row.stream.Length=43370171
    Reject {Hold-File $row.path -Role $ucrt.role} 'FILE_SIZE_BOUND' 'cached-current-length-rechecked'
    $row.stream.Length=43370172
    $qaLocks.Clear()
    $g=Resolve-FileSizePolicy $ucrt.path 'GENERAL' 33554432 $false
    $genericRow=Make-Row $g 32
    $qaLocks.Add($genericRow.path,$genericRow)
    Reject {Hold-File $genericRow.path -Role $ucrt.role} 'CACHED_FILE_POLICY_BINDING_MISMATCH' 'cached-general-to-special-no-promotion'
    $qaLocks.Clear()
    $p=Resolve-FileSizePolicy $smallPath 'GENERAL' 33554432 $false
    $small=Make-Row $p 4
    $qaLocks.Add($small.path,$small)
    [void](Hold-File $small.path 8)
    [void](Hold-File $small.path)
    Check ($qaLocks.Count -eq 1 -and $small.applied_cap -eq 8) 'cached-lower-cap-not-reexpanded'
    Reject {Hold-File $small.path 2} 'FILE_SIZE_BOUND' 'cached-second-smaller-cap'
    Check ($qaLocks.Count -eq 1) 'rejected-cache-request-no-registration'
    $completed.Add('cached-lower-cap-not-reexpanded')
    # These cases exercise cache unique reuse from one synthetic registration.
    # Fresh File.Open/Digest/registration and real stability are intentionally not
    # simulated as PASS; those integration paths require separate authorization.
    return [ordered]@{scope='PURE_ROLE_SIZE_AND_SYNTHETIC_CACHED_OWNERSHIP_ONLY';case_names=$completed.ToArray();source_read='PINNED_WORKSPACE_TEXT_ONLY';target_host_io=$false;fresh_open_hash_registration='NOT_EXERCISED';execution_authority='SEPARATE_APPROVAL_REQUIRED'}
}
