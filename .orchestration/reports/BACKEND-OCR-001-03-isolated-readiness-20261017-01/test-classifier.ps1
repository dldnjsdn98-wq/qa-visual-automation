# Pure in-process synthetic checks ONLY; never dot-source/execute readiness/R5.
$ErrorActionPreference='Stop'
foreach ($file in @('classify.ps1','readiness.ps1','read-port5434.ps1')) {
    $tokens=$null; $errors=$null
    $ast=[Management.Automation.Language.Parser]::ParseFile((Join-Path $PSScriptRoot $file),[ref]$tokens,[ref]$errors)
    if (@($errors).Count -ne 0) { throw ('STATIC_PARSE_FAILED:'+ $file) }
    if ($file -eq 'classify.ps1') {
        $function=$ast.Find({param($n) $n -is [Management.Automation.Language.FunctionDefinitionAst] -and $n.Name -eq 'ConvertFrom-FixedReadinessReply'},$true)
        $pureSource=$function.Extent.Text
    }
}
& ([scriptblock]::Create($pureSource + @'
$secret='UNTRUSTED_SECRET_SENTINEL'
$cases=@(
 @{name='daemon';id='R1';exit=0;out='28.0.1|linux';err='';want='PRESENT'},
 @{name='daemon_type';id='R1';exit=0;out='28.0.1|other';err='';want='UNKNOWN_STOP'},
 @{name='daemon_error';id='R1';exit=1;out='';err=$secret;want='UNKNOWN_STOP'},
 @{name='image_id';id='R2';exit=0;out=('sha256:'+('a'*64));err='';want='PRESENT'},
 @{name='image_absent';id='R2';exit=1;out='';err='Error response from daemon: No such image: postgres:17-alpine';want='ABSENT'},
 @{name='image_other_name';id='R2';exit=1;out='';err='Error response from daemon: No such image: other';want='UNKNOWN_STOP'},
 @{name='empty_success';id='R2';exit=0;out='';err='';want='UNKNOWN_STOP'},
 @{name='arbitrary_nonzero';id='R2';exit=1;out='';err='';want='UNKNOWN_STOP'},
 @{name='volume_present';id='R3';exit=0;out='qa-visual-proto-isolated-20261014_isolated_pgdata';err='';want='PRESENT'},
 @{name='volume_absent';id='R3';exit=1;out='';err='Error response from daemon: get qa-visual-proto-isolated-20261014_isolated_pgdata: no such volume';want='ABSENT'},
 @{name='denied_not_absent';id='R3';exit=1;out='';err=('Access denied '+$secret);want='UNKNOWN_STOP'},
 @{name='network_present';id='R4';exit=0;out='qa-visual-proto-isolated-20261014_isolated_db';err='';want='PRESENT'},
 @{name='network_absent';id='R4';exit=1;out='';err='Error response from daemon: network qa-visual-proto-isolated-20261014_isolated_db not found';want='ABSENT'},
 @{name='transport_not_absent';id='R4';exit=1;out='';err=('Cannot connect '+$secret);want='UNKNOWN_STOP'},
 @{name='mixed_not_absent';id='R4';exit=1;out='unexpected';err='Error response from daemon: network qa-visual-proto-isolated-20261014_isolated_db not found';want='UNKNOWN_STOP'},
 @{name='port_absent';id='R5';exit=0;out='{"outcome":"ABSENT","rows":[]}';err='';want='ABSENT'},
 @{name='port_present';id='R5';exit=0;out='{"outcome":"PRESENT","rows":[{"LocalAddress":"127.0.0.1","LocalPort":5434,"State":"Listen"}]}';err='';want='PRESENT'},
 @{name='port_ipv6';id='R5';exit=0;out='{"outcome":"PRESENT","rows":[{"LocalAddress":"::","LocalPort":5434,"State":"Listen"}]}';err='';want='PRESENT'},
 @{name='port_wrong_filter';id='R5';exit=0;out='{"outcome":"PRESENT","rows":[{"LocalAddress":"127.0.0.1","LocalPort":5433,"State":"Listen"}]}';err='';want='UNKNOWN_STOP'},
 @{name='port_extra_field';id='R5';exit=0;out='{"outcome":"PRESENT","rows":[{"LocalAddress":"127.0.0.1","LocalPort":5434,"State":"Listen","OwningProcess":1}]}';err='';want='UNKNOWN_STOP'},
 @{name='port_provider_error';id='R5';exit=3;out='{"outcome":"UNKNOWN","rows":[]}';err='';want='UNKNOWN_STOP'},
 @{name='malformed';id='R5';exit=0;out=$secret;err='';want='UNKNOWN_STOP'},
 @{name='absent_cannot_have_rows';id='R5';exit=0;out='{"outcome":"ABSENT","rows":[{}]}';err='';want='UNKNOWN_STOP'},
 @{name='warning_not_success';id='R1';exit=0;out='28.0.1|linux';err=$secret;want='UNKNOWN_STOP'}
)
$results=@(foreach ($case in $cases) {
    $r=ConvertFrom-FixedReadinessReply -Id $case.id -ExitCode $case.exit -Stdout $case.out -Stderr $case.err
    $j=$r | ConvertTo-Json -Depth 6 -Compress
    if ($r.status -cne $case.want -or $j.Contains($secret)) { throw ('SYNTHETIC_CASE_FAILED:'+ $case.name) }
    [ordered]@{case=$case.name;status=$r.status;result='PASS'}
})
[ordered]@{scope='PURE_CLASSIFIER_ONLY';cases=$results;count=$results.Count;cycle=1;external_processes=0;actual_requests=0} | ConvertTo-Json -Depth 6 -Compress
'@))
