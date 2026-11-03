Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$qaOwn='C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-native-build-supply-20261031-01'
$qaUrl='https://api.nuget.org/v3-flatcontainer/python/3.12.10/python.3.12.10.nupkg'
$qaOutput=Join-Path $qaOwn 'python.3.12.10.nupkg'
$qaExpected=14515433
$qaDigest='bbda4dcf688a94211b62d50968a91b38f305d0b8d1ecd90269f74a86f8a0a4fcebb7ca162a0753a47691eb3df0c964009bd3d8194c6fd19afae8d5fd01e1cc0f'
$qaEncoding=[Text.UTF8Encoding]::new($false)
function Write-Exclusive($Path,$Value){
    $qaBytes=$qaEncoding.GetBytes(($Value|ConvertTo-Json -Depth 16)+[Environment]::NewLine)
    $qaFile=[IO.File]::Open($Path,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
    try{$qaFile.Write($qaBytes,0,$qaBytes.Length);$qaFile.Flush($true)}finally{$qaFile.Dispose()}
}
$qaCursor=[IO.Path]::GetFullPath($qaOwn)
while($qaCursor){$qaItem=Get-Item -LiteralPath $qaCursor -Force;if(($qaItem.Attributes -band [IO.FileAttributes]::ReparsePoint)-ne 0){throw 'REPARSE_PATH'};$qaCursor=[IO.Path]::GetDirectoryName($qaCursor)}
if([IO.Path]::GetFullPath($PSScriptRoot) -ne [IO.Path]::GetFullPath($qaOwn)){throw 'WRONG_LOCATION'}
foreach($qaName in @('download-intent.json','download-result.json','download-response-headers.json','python.3.12.10.nupkg')){if(Test-Path -LiteralPath (Join-Path $qaOwn $qaName)){throw 'ATTEMPT_CONSUMED_OR_UNKNOWN_NO_RETRY'}}
Write-Exclusive (Join-Path $qaOwn 'download-intent.json') ([ordered]@{task='BACKEND-OCR-001';method='GET';url=$qaUrl;output=$qaOutput;expected_and_max_length=$qaExpected;expected_sha512=$qaDigest;timeout_seconds=90;redirects=$false;automatic_retry=$false;maximum_attempts=1;pid=$PID;started_utc=[DateTimeOffset]::UtcNow.ToString('o')})
$qaHandler=$null;$qaClient=$null;$qaResponse=$null;$qaInput=$null;$qaFile=$null;$qaCancel=$null;$qaCode=1;$qaTotal=0;$qaStatus=$null;$qaError=$null;$qaEOF=$false
try{
    $qaHandler=[Net.Http.HttpClientHandler]::new();$qaHandler.AllowAutoRedirect=$false
    $qaClient=[Net.Http.HttpClient]::new($qaHandler);$qaClient.Timeout=[TimeSpan]::FromSeconds(90)
    $qaCancel=[Threading.CancellationTokenSource]::new([TimeSpan]::FromSeconds(90))
    $qaFile=[IO.File]::Open($qaOutput,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
    $qaResponse=$qaClient.GetAsync($qaUrl,[Net.Http.HttpCompletionOption]::ResponseHeadersRead,$qaCancel.Token).GetAwaiter().GetResult()
    $qaStatus=[int]$qaResponse.StatusCode
    Write-Exclusive (Join-Path $qaOwn 'download-response-headers.json') ([ordered]@{url=$qaUrl;status=$qaStatus;reason=$qaResponse.ReasonPhrase;http_version=$qaResponse.Version.ToString();response_headers=$qaResponse.Headers.ToString();content_headers=$qaResponse.Content.Headers.ToString();observed_utc=[DateTimeOffset]::UtcNow.ToString('o')})
    if($qaStatus -ne 200){throw ('HTTP_STATUS_'+$qaStatus)}
    if($null -eq $qaResponse.Content.Headers.ContentLength -or $qaResponse.Content.Headers.ContentLength -ne $qaExpected){throw 'HEADER_LENGTH_MISMATCH'}
    $qaInput=$qaResponse.Content.ReadAsStreamAsync($qaCancel.Token).GetAwaiter().GetResult()
    $qaBuffer=[byte[]]::new(65536)
    while($true){
        $qaRead=$qaInput.ReadAsync($qaBuffer,0,$qaBuffer.Length,$qaCancel.Token).GetAwaiter().GetResult()
        if($qaRead -eq 0){$qaEOF=$true;break}
        if($qaTotal+$qaRead -gt $qaExpected){throw 'BODY_LIMIT_EXCEEDED'}
        $qaFile.Write($qaBuffer,0,$qaRead);$qaTotal+=$qaRead
    }
    $qaFile.Flush($true);$qaFile.Dispose();$qaFile=$null
    if($qaTotal -ne $qaExpected -or (Get-FileHash -LiteralPath $qaOutput -Algorithm SHA512).Hash.ToLowerInvariant() -cne $qaDigest){throw 'BODY_LENGTH_OR_HASH_MISMATCH'}
    $qaCode=0
}catch{
    $qaError=$_.Exception.Message;[Console]::Error.WriteLine('STOP_NO_RETRY: '+$qaError)
}finally{
    if($null -ne $qaFile){$qaFile.Dispose()};if($null -ne $qaInput){$qaInput.Dispose()};if($null -ne $qaResponse){$qaResponse.Dispose()};if($null -ne $qaClient){$qaClient.Dispose()};if($null -ne $qaHandler){$qaHandler.Dispose()};if($null -ne $qaCancel){$qaCancel.Dispose()}
}
Write-Exclusive (Join-Path $qaOwn 'download-result.json') ([ordered]@{status=$(if($qaCode -eq 0){'EXACT_BYTES_COLLECTED_NOT_QUALIFICATION'}else{'FAILED_STOP_PRESERVE_NO_RETRY'});url=$qaUrl;http_status=$qaStatus;exit_code=$qaCode;bytes_read=$qaTotal;body_eof=$qaEOF;file_length=$(if(Test-Path -LiteralPath $qaOutput){(Get-Item -LiteralPath $qaOutput).Length}else{$null});sha512=$(if(Test-Path -LiteralPath $qaOutput){(Get-FileHash -LiteralPath $qaOutput -Algorithm SHA512).Hash.ToLowerInvariant()}else{$null});sha256=$(if(Test-Path -LiteralPath $qaOutput){(Get-FileHash -LiteralPath $qaOutput -Algorithm SHA256).Hash.ToLowerInvariant()}else{$null});error=$qaError;pid=$PID;completed_utc=[DateTimeOffset]::UtcNow.ToString('o');attempts=1;signature_publisher='UNKNOWN';install_extract_execute=0})
exit $qaCode
