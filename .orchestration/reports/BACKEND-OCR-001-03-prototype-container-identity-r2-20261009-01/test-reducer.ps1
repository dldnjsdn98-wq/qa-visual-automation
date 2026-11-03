# Pure synthetic verification only; never execute/dot-source the provider packet.
$ErrorActionPreference='Stop'
$packetPath=Join-Path $PSScriptRoot 'container-identity.ps1'
if ((Get-FileHash -LiteralPath $packetPath -Algorithm SHA256).Hash.ToLowerInvariant() -ne 'a2211eb97e8d9dcd8520d81ad425354a0fee0141f28a473316af96de8e725d50') {throw 'PACKET_PIN_CHANGED'}
$tokens=$null
$errors=$null
$ast=[System.Management.Automation.Language.Parser]::ParseFile($packetPath,[ref]$tokens,[ref]$errors)
if (@($errors).Count -ne 0) {throw 'STATIC_PARSE_FAILED'}
$functionAst=$ast.Find({param($node) $node -is [System.Management.Automation.Language.FunctionDefinitionAst] -and $node.Name -eq 'ConvertTo-ContainerIdentityResult'},$true)
if ($null -eq $functionAst) {throw 'PURE_FUNCTION_MISSING'}
$pureSource=$functionAst.Extent.Text
if ($pureSource -match 'Process|Get-Command|GetEnvironmentVariable|docker.exe|Set-Location') {throw 'PURE_BOUNDARY_FAILED'}
$oldPath='C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-prototype-container-identity-20261009-01/container-identity.ps1'
if ((Get-FileHash -LiteralPath $oldPath -Algorithm SHA256).Hash.ToLowerInvariant() -ne 'e38950df36530258eaec0c7cac07eed160a1d2374eced12fcc4e0b2b905e447c') {throw 'OLD_PIN_CHANGED'}
$oldText=[IO.File]::ReadAllText($oldPath)
$newText=[IO.File]::ReadAllText($packetPath)
$marker='$identityProcess = $null'
if ($oldText.Substring($oldText.IndexOf($marker)) -cne $newText.Substring($newText.IndexOf($marker))) {throw 'PROVIDER_DELTA_FORBIDDEN'}

$caseResults = & ([scriptblock]::Create($pureSource + @'
$name='"/qa-visual-automation-postgres-1"'
$path='"C:/Dev/qa-visual-automation"'
$port='[{"HostIp":"127.0.0.1","HostPort":"5433"}]'
$good=$name+[char]10+$path+[char]10+$port
$sentinel='UNTRUSTED_SECRET_SENTINEL'
$cases=@(
    @{id='match_lf';data=$good;native=0;code=0;reason='EXPECTED_FIELDS_MATCH'},
    @{id='match_windows_crlf';data=($name+[char]13+[char]10+'"C:\\Dev\\qa-visual-automation"'+[char]13+[char]10+$port+[char]13+[char]10);native=0;code=0;reason='EXPECTED_FIELDS_MATCH'},
    @{id='length_4096';data=($good+(' '*(4096-$good.Length)));native=0;code=0;reason='EXPECTED_FIELDS_MATCH'},
    @{id='length_4097';data=($good+(' '*(4097-$good.Length)));native=0;code=4;reason='OUTPUT_TOO_LONG'},
    @{id='empty';data='';native=0;code=4;reason='EXPECTED_THREE_LINES'},
    @{id='two_lines';data=($name+[char]10+$path);native=0;code=4;reason='EXPECTED_THREE_LINES'},
    @{id='four_lines';data=($good+[char]10+$sentinel);native=0;code=4;reason='EXPECTED_THREE_LINES'},
    @{id='name_invalid_json';data=($sentinel+[char]10+$path+[char]10+$port);native=0;code=4;reason='NAME_JSON_INVALID'},
    @{id='path_invalid_json';data=($name+[char]10+$sentinel+[char]10+$port);native=0;code=4;reason='WORKING_DIR_JSON_INVALID'},
    @{id='port_invalid_json';data=($name+[char]10+$path+[char]10+('["'+$sentinel));native=0;code=4;reason='PORT_JSON_INVALID'},
    @{id='port_null';data=($name+[char]10+$path+[char]10+'null');native=0;code=4;reason='PORT_NULL'},
    @{id='port_object';data=($name+[char]10+$path+[char]10+'{}');native=0;code=4;reason='PORT_NOT_ARRAY'},
    @{id='port_string';data=($name+[char]10+$path+[char]10+('"'+$sentinel+'"'));native=0;code=4;reason='PORT_NOT_ARRAY'},
    @{id='empty_array';data=($name+[char]10+$path+[char]10+'[]');native=0;code=2;reason='METADATA_MISMATCH'},
    @{id='name_mismatch_secret';data=(('"'+$sentinel+'"')+[char]10+$path+[char]10+$port);native=0;code=2;reason='METADATA_MISMATCH'},
    @{id='path_mismatch_secret';data=($name+[char]10+('"'+$sentinel+'"')+[char]10+$port);native=0;code=2;reason='METADATA_MISMATCH'},
    @{id='missing_path';data=($name+[char]10+'null'+[char]10+$port);native=0;code=2;reason='METADATA_MISMATCH'},
    @{id='nonloopback';data=$good.Replace('127.0.0.1','0.0.0.0');native=0;code=2;reason='METADATA_MISMATCH'},
    @{id='wrong_port';data=$good.Replace('5433','5434');native=0;code=2;reason='METADATA_MISMATCH'},
    @{id='cli_nonzero';data=$sentinel;native=1;code=3;reason='CLI_FAILED'}
)
foreach ($case in $cases) {
    $result=ConvertTo-ContainerIdentityResult -Metadata $case.data -NativeExit $case.native
    $json=$result | ConvertTo-Json -Depth 5 -Compress
    if ($result.exit_code -ne $case.code -or $result.reason -cne $case.reason -or $json.Contains($sentinel)) {throw ('CASE_FAILED:'+ $case.id)}
    [ordered]@{case=$case.id;result='PASS';reason=$result.reason;exit_code=$result.exit_code}
}
'@))
# Fault-injected pure derivative exercises the otherwise unexpected catch, not main/provider.
$faultSource=$pureSource.Replace("        "+'$nameMatches =', "        throw 'UNTRUSTED_SECRET_SENTINEL'"+[char]10+"        "+'$nameMatches =')
$fault = & ([scriptblock]::Create($faultSource + @'
$result=ConvertTo-ContainerIdentityResult -Metadata ('"/qa-visual-automation-postgres-1"'+[char]10+'"C:/Dev/qa-visual-automation"'+[char]10+'[]') -NativeExit 0
$json=$result | ConvertTo-Json -Depth 5 -Compress
if ($result.reason -cne 'REDUCER_EXCEPTION' -or $result.exit_code -ne 4 -or $json.Contains('UNTRUSTED_SECRET_SENTINEL')) {throw 'FAULT_CASE_FAILED'}
[ordered]@{case='injected_unexpected_exception';result='PASS';reason=$result.reason;exit_code=$result.exit_code}
'@))
[ordered]@{
    scope='STATIC_AND_PURE_SYNTHETIC_ONLY'
    engine=$PSVersionTable.PSVersion.ToString()
    packet_sha256='a2211eb97e8d9dcd8520d81ad425354a0fee0141f28a473316af96de8e725d50'
    parse_errors=@($errors).Count
    provider_suffix_unchanged=$true
    pure_cycle=1
    cases=@($caseResults)+@($fault)
    full_packet_invocations=0
    live_queries=0
} | ConvertTo-Json -Depth 6 -Compress
