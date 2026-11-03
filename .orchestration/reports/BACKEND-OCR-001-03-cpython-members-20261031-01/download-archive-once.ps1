Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$qaPrep='C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-cpython-members-20261031-01'
$qaUrl='https://www.python.org/ftp/python/3.12.10/python-3.12.10-embed-amd64.zip'
$qaOutput=Join-Path $qaPrep 'python-3.12.10-embed-amd64.zip'
$qaExpected=11133606
$qaDigest='4acbed6dd1c744b0376e3b1cf57ce906f9dc9e95e68824584c8099a63025a3c3'
$qaIntent=Join-Path $qaPrep 'download-intent.json'
$qaResult=Join-Path $qaPrep 'download-result.json'
$qaEncoding=[Text.UTF8Encoding]::new($false)
function Write-Exclusive($Path,$Value){
    $qaBytes=$qaEncoding.GetBytes(($Value|ConvertTo-Json -Depth 12)+[Environment]::NewLine)
    $qaFile=[IO.File]::Open($Path,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
    try{$qaFile.Write($qaBytes,0,$qaBytes.Length);$qaFile.Flush($true)}finally{$qaFile.Dispose()}
}
$qaCursor=[IO.Path]::GetFullPath($qaPrep)
while($qaCursor){$qaItem=Get-Item -LiteralPath $qaCursor -Force;if(($qaItem.Attributes -band [IO.FileAttributes]::ReparsePoint)-ne 0){throw 'REPARSE_PATH'};$qaCursor=[IO.Path]::GetDirectoryName($qaCursor)}
if([IO.Path]::GetFullPath($PSScriptRoot) -ne [IO.Path]::GetFullPath($qaPrep)){throw 'WRONG_LOCATION'}
if((Test-Path -LiteralPath $qaIntent)-or(Test-Path -LiteralPath $qaOutput)-or(Test-Path -LiteralPath $qaResult)){throw 'ATTEMPT_ALREADY_CONSUMED_NO_RETRY'}
Write-Exclusive $qaIntent ([ordered]@{task='BACKEND-OCR-001';purpose='Archive bytes only; no installation/extraction/execution';method='GET';url=$qaUrl;output=$qaOutput;expected_length=$qaExpected;body_hard_limit=$qaExpected;expected_sha256=$qaDigest;timeout_seconds=90;redirects=$false;automatic_retry=$false;maximum_attempts=1;pid=$PID;started_utc=[DateTimeOffset]::UtcNow.ToString('o')})
$qaHandler=$null;$qaClient=$null;$qaResponse=$null;$qaInput=$null;$qaFile=$null;$qaCancel=$null;$qaCode=1;$qaTotal=0;$qaStatus=$null;$qaError=$null
try{
    $qaHandler=[Net.Http.HttpClientHandler]::new();$qaHandler.AllowAutoRedirect=$false
    $qaClient=[Net.Http.HttpClient]::new($qaHandler);$qaClient.Timeout=[TimeSpan]::FromSeconds(90)
    $qaCancel=[Threading.CancellationTokenSource]::new([TimeSpan]::FromSeconds(90))
    $qaFile=[IO.File]::Open($qaOutput,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
    $qaResponse=$qaClient.GetAsync($qaUrl,[Net.Http.HttpCompletionOption]::ResponseHeadersRead,$qaCancel.Token).GetAwaiter().GetResult()
    $qaStatus=[int]$qaResponse.StatusCode
    if($qaStatus -ne 200){throw ('HTTP_STATUS_'+$qaStatus)}
    if($null -ne $qaResponse.Content.Headers.ContentLength -and $qaResponse.Content.Headers.ContentLength -ne $qaExpected){throw 'HEADER_LENGTH_MISMATCH'}
    $qaInput=$qaResponse.Content.ReadAsStreamAsync($qaCancel.Token).GetAwaiter().GetResult()
    $qaBuffer=[byte[]]::new(65536)
    while($true){
        $qaRead=$qaInput.ReadAsync($qaBuffer,0,$qaBuffer.Length,$qaCancel.Token).GetAwaiter().GetResult()
        if($qaRead -eq 0){break}
        if($qaTotal+$qaRead -gt $qaExpected){throw 'BODY_LIMIT_EXCEEDED'}
        $qaFile.Write($qaBuffer,0,$qaRead);$qaTotal+=$qaRead
    }
    $qaFile.Flush($true);$qaFile.Dispose();$qaFile=$null
    if($qaTotal -ne $qaExpected -or (Get-FileHash -LiteralPath $qaOutput -Algorithm SHA256).Hash.ToLowerInvariant() -cne $qaDigest){throw 'BODY_LENGTH_OR_HASH_MISMATCH'}
    $qaCode=0
}catch{
    $qaError=$_.Exception.Message;[Console]::Error.WriteLine('STOP_NO_RETRY: '+$qaError)
}finally{
    if($null -ne $qaFile){$qaFile.Dispose()};if($null -ne $qaInput){$qaInput.Dispose()};if($null -ne $qaResponse){$qaResponse.Dispose()};if($null -ne $qaClient){$qaClient.Dispose()};if($null -ne $qaHandler){$qaHandler.Dispose()};if($null -ne $qaCancel){$qaCancel.Dispose()}
}
Write-Exclusive $qaResult ([ordered]@{status=$(if($qaCode -eq 0){'EXACT_BYTES_COLLECTED_NOT_SUPPLY_QUALIFICATION'}else{'FAILED_STOP_PRESERVE_NO_RETRY'});url=$qaUrl;http_status=$qaStatus;exit_code=$qaCode;bytes_read=$qaTotal;file_length=$(if(Test-Path -LiteralPath $qaOutput){(Get-Item -LiteralPath $qaOutput).Length}else{$null});sha256=$(if(Test-Path -LiteralPath $qaOutput){(Get-FileHash -LiteralPath $qaOutput -Algorithm SHA256).Hash.ToLowerInvariant()}else{$null});error=$qaError;pid=$PID;completed_utc=[DateTimeOffset]::UtcNow.ToString('o');attempts=1;sigstore_identity='NOT_VERIFIED';publisher='UNKNOWN';install_extract_execute=0})
exit $qaCode

