param([string]$PinsSha256)
$ErrorActionPreference='Stop'
. 'C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-observation-20261025-01/validation-common.ps1'
$r=[ordered]@{scope='NEW_OBSERVATION_PS_FAKE_ONLY';status='STOP';harness_invocations=1;parser_cases=0;transport_cases=0;predecessor_rejected=$false;exit_cases=$null;error=$null;start_utc=[DateTimeOffset]::UtcNow.ToString('o')}
$claimed=$false
try {
 $pins=Assert-DiagValidationPins $PinsSha256
 Write-DiagNewEvidence 'ps-01.claim' ([ordered]@{scope=$r.scope;pins_sha256=$PinsSha256;maximum_this_dispatch=1;planned_fresh_PS7_starts=9;before_start_utc=$r.start_utc});$claimed=$true
 . ($script:DiagSource+'/policy.ps1')
 . ($script:DiagSource+'/exit-cases.ps1')
 $bundle=Get-Content -LiteralPath ($script:DiagSource+'/parser-cases.json') -Raw|ConvertFrom-Json
 if($bundle.cases.Count -ne 172){throw 'DIAG_CASE_COUNT'}
 foreach($case in $bundle.cases){
  $result=Resolve-DiagReply -Text $case.text -Cycle $bundle.cycle
  if(($null -ne $result.child) -ne $case.child -or $result.accepted -ne $case.accepted -or (-not $case.child -and ($result.health_observation -cne 'UNKNOWN' -or $result.lifecycle_complete))){throw 'DIAG_PARSER_MISMATCH'}
  $r.parser_cases++
 }
 $previous=@{wrapper_exit=2;process=@{parent_exit_confirmed=$true;streams_drained=$true};child=@{connect_attempts=1;connection_closed=$false;physical_connections=0;db_completion='NO_CALLBACK_ENTERED'}}
 if(Test-DiagPreviousSafe $previous){throw 'DIAG_UNSAFE_PREDECESSOR'}
 $previous.child=$null;if(Test-DiagPreviousSafe $previous){throw 'DIAG_NULL_PREDECESSOR'};$r.predecessor_rejected=$true
 $p=@{attempted=1;started=$true;parent_exit_confirmed=$true;streams_drained=$true;failed=$false;timed_out=$false;output_limit=$false;cleanup_failed=$false;native_exit=0}
 $reply=@{record=$p;stdout=$bundle.cases[0].text;stderr=''}
 if(-not (Resolve-DiagTransportReply $reply $bundle.cycle).accepted){throw 'DIAG_TRANSPORT'};$r.transport_cases++
 foreach($key in @('parent_exit_confirmed','streams_drained')){$p[$key]=$false;if($null -ne (Resolve-DiagTransportReply $reply $bundle.cycle).child){throw 'DIAG_TRANSPORT'};$r.transport_cases++;$p[$key]=$true}
 foreach($exitCode in @(1,2,$true,$null)){$p.native_exit=$exitCode;if($null -ne (Resolve-DiagTransportReply $reply $bundle.cycle).child){throw 'DIAG_TRANSPORT'};$r.transport_cases++};$p.native_exit=0
 $reply.stdout='';if($null -ne (Resolve-DiagTransportReply $reply $bundle.cycle).child){throw 'DIAG_EMPTY_RECORD'};$r.transport_cases++
 $plan=@(Get-DiagExitPlan -FixtureSha256 $pins.fixture_sha256)
 if($plan.Count -ne 9 -or $pins.exit_plan.Count -ne 9){throw 'DIAG_EXIT_PLAN'}
 for($i=0;$i -lt 9;$i++){if($plan[$i].mode -cne $pins.exit_plan[$i].mode -or $plan[$i].expected_outer -ne $pins.exit_plan[$i].expected_outer -or $plan[$i].argv.Count -ne 9){throw 'DIAG_EXIT_PLAN'};for($j=0;$j -lt 9;$j++){if($plan[$i].argv[$j] -cne $pins.exit_plan[$i].argv[$j]){throw 'DIAG_EXIT_PAYLOAD'}}}
 $r.exit_cases=Invoke-DiagExitCases -FixtureSha256 $pins.fixture_sha256
 if($r.exit_cases.status -eq 'PASS'){$r.status='PASS'}
}catch {$r.error='FAKE_VALIDATION_UNKNOWN'}
$r.end_utc=[DateTimeOffset]::UtcNow.ToString('o')
if($claimed){Write-DiagNewEvidence 'ps-01.result.json' $r}
$r|ConvertTo-Json -Depth 15 -Compress
if($r.status -eq 'PASS'){exit 0}else{exit 2}
