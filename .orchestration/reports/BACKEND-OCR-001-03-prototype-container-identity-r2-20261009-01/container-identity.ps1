# R2 PREPARATION ONLY: live NOT ACTIVATED; remaining live authority is ZERO.
# One invocation / one named-container inspect; never retry denied or ambiguous runs.
$ErrorActionPreference = 'Stop'

function ConvertTo-ContainerIdentityResult {
    param([string]$Metadata, [int]$NativeExit)
    $result = [ordered]@{stage='container-identity';status='STOP';reason='CLI_FAILED';exit_code=3}
    if ($NativeExit -ne 0) { return $result }
    $reducerReason = 'REDUCER_EXCEPTION'
    try {
        if ($Metadata.Length -gt 4096) { $reducerReason = 'OUTPUT_TOO_LONG'; throw 'STOP_REDUCER' }
        $lines = @($Metadata.TrimEnd([char[]]@(13,10)).Split([char]10))
        if ($lines.Count -ne 3) { $reducerReason = 'EXPECTED_THREE_LINES'; throw 'STOP_REDUCER' }
        $reducerReason = 'NAME_JSON_INVALID'
        $name = ConvertFrom-Json -InputObject $lines[0] -ErrorAction Stop
        $reducerReason = 'WORKING_DIR_JSON_INVALID'
        $workingDir = ConvertFrom-Json -InputObject $lines[1] -ErrorAction Stop
        $reducerReason = 'PORT_JSON_INVALID'
        $bindings = @(ConvertFrom-Json -InputObject $lines[2] -ErrorAction Stop)
        if ($lines[2].Trim() -ceq 'null') { $reducerReason = 'PORT_NULL'; throw 'STOP_REDUCER' }
        if (-not $lines[2].TrimStart().StartsWith('[')) { $reducerReason = 'PORT_NOT_ARRAY'; throw 'STOP_REDUCER' }
        $reducerReason = 'REDUCER_EXCEPTION'
        $nameMatches = ($name -is [string] -and $name -ceq '/qa-visual-automation-postgres-1')
        $pathMatches = ($workingDir -is [string] -and
            $workingDir.Replace('\','/').TrimEnd('/') -ieq 'C:/Dev/qa-visual-automation')
        $portMatches = ($bindings.Count -eq 1 -and
            $bindings[0].HostIp -is [string] -and $bindings[0].HostIp -ceq '127.0.0.1' -and
            $bindings[0].HostPort -is [string] -and $bindings[0].HostPort -ceq '5433')
        $result.reason = 'METADATA_MISMATCH'
        $result.exit_code = 2
        $result['checks'] = [ordered]@{name=$nameMatches;project_working_dir=$pathMatches;loopback_mapping=$portMatches}
        if ($nameMatches -and $pathMatches -and $portMatches) {
            $result.status = 'METADATA_MATCH'
            $result.reason = 'EXPECTED_FIELDS_MATCH'
            $result.exit_code = 0
            $result['metadata'] = [ordered]@{
                name='qa-visual-automation-postgres-1'
                project_working_dir='C:/Dev/qa-visual-automation'
                published='127.0.0.1:5433'
                container_port='5432/tcp'
            }
        }
    }
    catch {
        $result = [ordered]@{stage='container-identity';status='STOP';reason=$reducerReason;exit_code=4}
    }
    return $result
}

$identityProcess = $null
$identityResult = [ordered]@{stage='container-identity';status='STOP';reason='LOCAL_OR_CHILD_FAILURE';exit_code=4}
try {
    Set-Location -LiteralPath 'C:/Dev/qa-visual-automation'
    # Do not print override values or silently mutate the user's Docker configuration.
    $hasOverride = $false
    foreach ($overrideName in @('DOCKER_CONTEXT','DOCKER_HOST','DOCKER_TLS','DOCKER_TLS_VERIFY','DOCKER_CERT_PATH','DOCKER_API_VERSION')) {
        if (-not [string]::IsNullOrEmpty([Environment]::GetEnvironmentVariable($overrideName,'Process'))) {
            $hasOverride = $true
        }
    }
    if ($env:OS -ne 'Windows_NT' -or $hasOverride) {
        $identityResult = [ordered]@{stage='container-identity';status='STOP_NO_QUERY';reason='WINDOWS_LOCAL_TARGET_REQUIRED_OR_OVERRIDE_PRESENT';exit_code=5}
    }
    else {
        $dockerCommand = Get-Command -Name 'docker.exe' -CommandType Application -ErrorAction Stop
        # Fixed Windows command-line quoting, independent of PS5.1 native argument marshalling.
        $identityStart = New-Object System.Diagnostics.ProcessStartInfo
        $identityStart.FileName = $dockerCommand.Source
        $identityStart.WorkingDirectory = 'C:/Dev/qa-visual-automation'
        $identityStart.UseShellExecute = $false
        $identityStart.CreateNoWindow = $true
        $identityStart.RedirectStandardOutput = $true
        $identityStart.RedirectStandardError = $true
        $identityStart.Arguments = '--host npipe:////./pipe/docker_engine container inspect --format "{{json .Name}}{{println}}{{json (index .Config.Labels \"com.docker.compose.project.working_dir\")}}{{println}}{{json (index .NetworkSettings.Ports \"5432/tcp\")}}" qa-visual-automation-postgres-1'
        $identityProcess = New-Object System.Diagnostics.Process
        $identityProcess.StartInfo = $identityStart
        if (-not $identityProcess.Start()) { throw 'CLI_NOT_STARTED' }
        $stdoutTask = $identityProcess.StandardOutput.ReadToEndAsync()
        $stderrTask = $identityProcess.StandardError.ReadToEndAsync()
        $identityProcess.WaitForExit()
        $metadata = $stdoutTask.GetAwaiter().GetResult()
        # Drain stderr without printing/saving raw diagnostics, context endpoints or secrets.
        $null = $stderrTask.GetAwaiter().GetResult()
        $identityResult = ConvertTo-ContainerIdentityResult -Metadata $metadata -NativeExit $identityProcess.ExitCode
    }
}
catch {
    $identityResult = [ordered]@{stage='container-identity';status='STOP';reason='LOCAL_OR_CHILD_FAILURE';exit_code=4}
}
finally {
    if ($null -ne $identityProcess) { $identityProcess.Dispose() }
}
$identityResult | ConvertTo-Json -Depth 5 -Compress
Write-Output ('exit_code=' + $identityResult.exit_code)
exit $identityResult.exit_code
