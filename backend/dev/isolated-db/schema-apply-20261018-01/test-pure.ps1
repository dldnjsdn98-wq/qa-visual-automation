# In-process PS7 only: never executes runtime entries/Python/DB/DPAPI/owned child.
$ErrorActionPreference='Stop'
$root='C:/Dev/qa-visual-automation';$source=$root+'/backend/dev/isolated-db/schema-apply-20261018-01'
. ($root+'/backend/dev/isolated-db/start-20261018-01/policy.ps1')
. ($source+'/policy.ps1')
$script:passed=0
function Assert-Pure {param([bool]$Ok,[string]$Label) if(-not $Ok){throw ('PURE_FAILED_'+$Label)};$script:passed++}
function New-Guard {
    $e=[ordered]@{};$keys=@(Get-ApplyGuardKeys);for($i=0;$i -lt $keys.Count;$i++){$e[$keys[$i]]=($i -lt 11)};return $e
}
function New-Verification {$e=[ordered]@{};foreach($k in (Get-ApplyVerifyKeys)){$e[$k]=$true};return $e}
function New-Child {
    $c=[ordered]@{protocol_version=1;apply_run=('a'*32);db_run='c85d2ff4075a401a99823b6cd657459e';target='ISOLATED_5434';revision='0004_phase3_ocr_verification';stage='COMPLETE';connect_attempts=1;execute_attempts=80;upgrade_attempts=1;commit_attempts=1;rollback_attempts=0}
    foreach($k in (Get-ApplyBoolKeys)){$c[$k]=($k -cnotin @('rollback_confirmed','close_failed','contract_violation'))}
    $c['guard']=New-Guard;$c['verification']=New-Verification;return $c
}
function New-Reply {param([string]$Text,[int]$Exit=0)
    [ordered]@{record=[ordered]@{attempted=1;started=$true;native_exit=$Exit;parent_exit_confirmed=$true;streams_drained=$true;failed=$false;timed_out=$false;output_limit=$false;cleanup_failed=$false;cancel_requests=0;stdout_chars_capped=$Text.Length;stderr_chars_capped=0;elapsed_ms=10;descendant_termination='UNKNOWN'};stdout=$Text;stderr=''}
}
function Resolve-Child {param([object]$Child,[int]$Exit=0) Resolve-ApplyReply (New-Reply ($Child | ConvertTo-Json -Depth 8 -Compress) $Exit) ('a'*32)}
function New-Precommit {
    $c=New-Child;$c.stage='VERIFY';$c.commit_attempts=0;$c.commit_confirmed=$false;$c.verification_passed=$false;$c.verification.revision_ok=$false;$c.rollback_attempts=1;$c.rollback_confirmed=$true;return $c
}

$c=New-Child;$d=Get-ApplyDecision $c
Assert-Pure ($d.accepted -and $d.database_outcome -ceq 'COMMITTED') 'SYNTHETIC_SUCCESS'
Assert-Pure (Resolve-Child $c).accepted 'BOUND_PROTOCOL_SUCCESS'
foreach($k in (Get-ApplyGuardKeys)){
    $c=New-Child;$c.guard[$k]=-not $c.guard[$k];$d=Get-ApplyDecision $c
    Assert-Pure (-not $d.accepted -and $d.database_outcome -ceq 'COMMITTED') ('FRESH_GUARD_'+$k)
    $c=New-Child;$c.guard.Remove($k)
    Assert-Pure (-not (Resolve-Child $c).accepted) ('MISSING_GUARD_'+$k)
    foreach($bad in @($null,0,'true',@())){
        $e=New-Guard;$e[$k]=$bad
        Assert-Pure (-not (Test-ApplyGuard $e)) ('TYPED_GUARD_'+$k)
    }
}
foreach($k in (Get-ApplyVerifyKeys)){
    $c=New-Child;$c.verification[$k]=$false;$d=Get-ApplyDecision $c
    Assert-Pure (-not $d.accepted -and $d.database_outcome -ceq 'COMMITTED') ('COMMITTED_FAILED_VERIFY_'+$k)
    $c=New-Child;$c.verification[$k]='true'
    Assert-Pure (-not (Resolve-Child $c).accepted) ('VERIFY_STRING_'+$k)
}
foreach($k in (Get-ApplyBoolKeys)){
    $c=New-Child;$c[$k]=1
    Assert-Pure (-not (Resolve-Child $c).accepted) ('BOOLTYPE_'+$k)
}
foreach($k in (Get-ApplyCountKeys)){
    foreach($bad in @(-1,513,1.0,'1',$null)){
        $c=New-Child;$c[$k]=$bad
        Assert-Pure (-not (Resolve-Child $c).accepted) ('COUNTTYPE_'+$k)
    }
}
$c=New-Precommit;$d=Get-ApplyDecision $c
Assert-Pure ($d.database_outcome -ceq 'ROLLED_BACK' -and $d.status -ceq 'STOP_PRECOMMIT_ROLLED_BACK' -and -not $d.accepted) 'PRECOMMIT_OWNED_ROLLBACK'
$c.rollback_confirmed=$false;$d=Get-ApplyDecision $c
Assert-Pure ($d.database_outcome -ceq 'UNKNOWN' -and $d.status -ceq 'STOP_TRANSACTION_UNKNOWN') 'ROLLBACK_UNKNOWN'
$c=New-Precommit;$c.commit_attempts=1;$c.verification_passed=$true;$c.verification=New-Verification;$d=Get-ApplyDecision $c
Assert-Pure ($d.database_outcome -ceq 'UNKNOWN' -and $d.status -ceq 'STOP_COMMIT_UNKNOWN') 'FAILED_COMMIT_THEN_ROLLBACK_NEVER_UNDOES_COMMIT'
$c=New-Child;$c.commit_confirmed=$false;$c.commit_attempts=0;$d=Get-ApplyDecision $c
Assert-Pure (-not $d.accepted -and $d.database_outcome -ceq 'UNKNOWN') 'VERIFIED_BUT_UNCOMMITTED'
$c=New-Child;$c.connection_closed=$false;$c.close_failed=$true;$d=Get-ApplyDecision $c
Assert-Pure ($d.database_outcome -ceq 'COMMITTED' -and $d.status -ceq 'STOP_CLOSE_UNCERTAIN') 'COMMIT_KNOWN_CLOSE_UNKNOWN'
$c.connection_closed=$true;$d=Get-ApplyDecision $c
Assert-Pure ($d.database_outcome -ceq 'COMMITTED' -and -not $d.accepted) 'RAW_CLOSED_OTHER_CLOSE_ERROR'
$c=New-Child;$c.rollback_confirmed=$true;$c.rollback_attempts=1;$d=Get-ApplyDecision $c
Assert-Pure ($d.database_outcome -ceq 'COMMITTED' -and -not $d.accepted) 'COMMIT_FACT_MONOTONE'
foreach($outcome in @('COMMITTED','UNKNOWN','ROLLED_BACK','NO_APPLY_DDL_ISSUED')){
    $publication=[ordered]@{status='TERMINAL';database_outcome=$outcome;wrapper_exit=0;child=(New-Child)}
    $null=Set-ApplyPublicationFailure $publication
    Assert-Pure ($publication.status -ceq 'STOP_RECEIPT_UNCERTAIN' -and $publication.wrapper_exit -eq 4 -and
        $publication.database_outcome -ceq $outcome -and $publication.child.commit_confirmed) 'PUBLICATION_FACT_PRESERVED'
}
$c=New-Precommit;$c.upgrade_attempts=0;$c.upgrade_completed=$false;$c.guard_confirmed=$false;$c.guard.version_present=$true;$c.verification=$null;$d=Get-ApplyDecision $c
Assert-Pure (-not $d.accepted -and $d.database_outcome -ceq 'ROLLED_BACK') 'NONEMPTY_NO_UPGRADE'
$c.upgrade_attempts=1;$d=Get-ApplyDecision $c
Assert-Pure (-not $d.accepted -and $d.status -ceq 'STOP_CONTRACT_VIOLATION' -and $d.database_outcome -ceq 'UNKNOWN') 'NONEMPTY_THEN_UPGRADE_CONTRACT'
$c=New-Child;$r=Resolve-Child $c 2
Assert-Pure (-not $r.accepted -and $r.database_outcome -ceq 'COMMITTED' -and $r.status -ceq 'STOP_EXIT_INCONSISTENT') 'NATIVE_EXIT_MISMATCH_KEEP_COMMIT'

$valid=(New-Child | ConvertTo-Json -Depth 8 -Compress)
foreach($text in @(
    ('prefix'+$valid),($valid+$valid),($valid.Substring(0,$valid.Length-1)),('x'*4097),
    ($valid.Replace('"stage":"COMPLETE"','"stage":"COMPLETE","stage":"COMPLETE"')),
    ($valid.Replace('"identity_ok":true','"identity_ok":true,"identity_ok":true')),
    ($valid.Replace('"identity_ok":true','"identity_ok":true,"secret":"SYNTHETIC_SECRET_CANARY"')),
    ($valid.Replace('"apply_run":"'+('a'*32)+'"','"apply_run":"SYNTHETIC_SECRET_CANARY"')),
    ($valid.Replace('"revision":"0004_phase3_ocr_verification"','"revision":"head"')),
    ($valid.Replace('"protocol_version":1','"protocol_version":1.0')),
    '{"error":"SYNTHETIC_SECRET_CANARY"}'
)){
    $d=Resolve-ApplyReply (New-Reply $text) ('a'*32)
    Assert-Pure (-not $d.accepted -and $d.database_outcome -ceq 'UNKNOWN') 'MALFORMED_UNKNOWN'
    Assert-Pure (($d | ConvertTo-Json -Depth 8 -Compress) -cnotmatch 'SYNTHETIC_SECRET_CANARY') 'NO_RAW_LEAK'
}
foreach($k in @('timed_out','output_limit','cleanup_failed','failed')){
    $r=New-Reply $valid;$r.record[$k]=$true;$d=Resolve-ApplyReply $r ('a'*32)
    Assert-Pure (-not $d.accepted -and $d.database_outcome -ceq 'UNKNOWN') ('PROCESS_UNKNOWN_'+$k)
}
foreach($k in @('parent_exit_confirmed','streams_drained','started')){
    $r=New-Reply $valid;$r.record[$k]=$false
    Assert-Pure (-not (Resolve-ApplyReply $r ('a'*32)).accepted) ('PROCESS_MISSING_'+$k)
}
$r=New-Reply $valid;$r.stderr='SYNTHETIC_SECRET_CANARY';$r.record.stderr_chars_capped=$r.stderr.Length;$d=Resolve-ApplyReply $r ('a'*32)
Assert-Pure (-not $d.accepted -and $d.database_outcome -ceq 'UNKNOWN') 'STDERR_UNKNOWN'
Assert-Pure (($d | ConvertTo-Json -Depth 8 -Compress) -cnotmatch 'SYNTHETIC_SECRET_CANARY') 'STDERR_NO_LEAK'

$envMap=[Collections.Generic.Dictionary[string,string]]::new([StringComparer]::OrdinalIgnoreCase)
$envMap['PGSERVICE']='bad';$envMap['PYTHONPATH']='bad';$envMap['DATABASE_URL']='bad'
$null=Set-ApplyChildControls $envMap ('a'*32);$null=Set-IsolatedBackendValues $envMap ('A'*43)
Assert-Pure (Test-ApplyChildTarget $envMap) 'TARGET_FIXED'
Assert-Pure (-not $envMap.ContainsKey('PGSERVICE') -and -not $envMap.ContainsKey('PYTHONPATH') -and -not $envMap.ContainsKey('DATABASE_URL')) 'ENV_STRIPPED'
foreach($k in @('DATABASE_PORT','DATABASE_HOST','POSTGRES_DB','POSTGRES_USER','STORAGE_ROOT','QA_APPLY_CHECK','QA_APPLY_DB_RUN','PSYCOPG_IMPL','POSTGRES_PASSWORD')){
    $old=$envMap[$k];$envMap[$k]=if($k -ceq 'DATABASE_PORT'){'5433'}else{'bad'}
    Assert-Pure (-not (Test-ApplyChildTarget $envMap)) ('WRONG_TARGET_'+$k);$envMap[$k]=$old
}
$envMap['pgservice']='bad';Assert-Pure (-not (Test-ApplyChildTarget $envMap)) 'LOWERCASE_LIBPQ';$envMap.Clear()

$graph=@();$files=@('0001_bootstrap.py','0002_phase1_domain_phase1_domain.py','0003_phase2_upload_receipts.py','0004_phase3_ocr_verification.py')
foreach($file in $files){
    $text=[IO.File]::ReadAllText($root+'/backend/migrations/versions/'+$file)
    $revision=[regex]::Match($text,'(?m)^revision\s*=\s*[''"]([^''"]+)[''"]').Groups[1].Value
    $parentMatch=[regex]::Match($text,'(?m)^down_revision\s*=\s*[''"]([^''"]+)[''"]')
    $parent=if($parentMatch.Success){$parentMatch.Groups[1].Value}else{$null}
    Assert-Pure ($text -match '(?m)^branch_labels\s*=\s*None' -and $text -match '(?m)^depends_on\s*=\s*None') ('GRAPH_STATIC_'+$file)
    $graph+=@{revision=$revision;down_revision=$parent;file=$file;branch_labels=$null;depends_on=$null}
}
Assert-Pure (Test-ApplyGraph $graph) 'SOURCE_GRAPH'
Assert-Pure (-not (Test-ApplyGraph ($graph[0..2]))) 'MISSING_REVISION'
Assert-Pure (-not (Test-ApplyGraph ($graph+@{revision='0005'}))) 'UNEXPECTED_REVISION'
$entryFixtures=@($files | ForEach-Object {@{name=$_;is_directory=$false;is_reparse=$false}})
Assert-Pure (Test-ApplyRevisionEntries $entryFixtures) 'REVISION_FOUR_FILES'
$cache=@{name='__pycache__';is_directory=$true;is_reparse=$false}
Assert-Pure (Test-ApplyRevisionEntries ($entryFixtures+$cache)) 'PRESERVED_IGNORED_CACHE'
$cache.is_reparse=$true
Assert-Pure (-not (Test-ApplyRevisionEntries ($entryFixtures+$cache))) 'CACHE_REPARSE_STOP'
$cache.is_reparse=$false;$cache.name='extra'
Assert-Pure (-not (Test-ApplyRevisionEntries ($entryFixtures+$cache))) 'EXTRA_DIRECTORY_STOP'
Assert-Pure (-not (Test-ApplyRevisionEntries ($entryFixtures+@{name='0005.py';is_directory=$false;is_reparse=$false}))) 'EXTRA_SOURCE_STOP'
Assert-Pure (-not (Test-ApplyRevisionEntries ($entryFixtures+@{name='cached.pyc';is_directory=$false;is_reparse=$false}))) 'UNEXPECTED_BYTECODE_SOURCE_STOP'
$actualEntries=@(Get-ChildItem -LiteralPath ($root+'/backend/migrations/versions') -Force | ForEach-Object {@{name=$_.Name;is_directory=[bool]$_.PSIsContainer;is_reparse=[bool](($_.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0)}})
Assert-Pure (Test-ApplyRevisionEntries $actualEntries) 'ACTUAL_DIRECTORY_METADATA_ONLY'
foreach($k in @('revision','down_revision','file','branch_labels','depends_on')){
    $old=$graph[3][$k];$graph[3][$k]='unexpected'
    Assert-Pure (-not (Test-ApplyGraph $graph)) ('GRAPH_CHANGED_'+$k);$graph[3][$k]=$old
}

foreach($leaf in @('apply.ps1','policy.ps1','owned-child.ps1','test-pure.ps1')){
    $tokens=$null;$errors=$null;$null=[Management.Automation.Language.Parser]::ParseFile(($source+'/'+$leaf),[ref]$tokens,[ref]$errors)
    Assert-Pure ($errors.Count -eq 0) ('PS_PARSE_'+$leaf)
}
$guard=[IO.File]::ReadAllText($source+'/fresh-guard.sql');$verify=[IO.File]::ReadAllText($source+'/verify.sql')
foreach($item in @(@{text=$guard;keys=@(Get-ApplyGuardKeys)},@{text=$verify;keys=@(Get-ApplyVerifyKeys)})){
    $clean=[regex]::Replace($item.text,'(?m)--[^\r\n]*','')
    Assert-Pure (([regex]::Matches($clean,';')).Count -eq 1) 'ONE_SQL_STATEMENT_TEXT'
    $projection=[regex]::Match($clean,'(?s)\)\s*SELECT\s+(.*)\z').Groups[1].Value
    $aliases=@([regex]::Matches($projection,'\bAS\s+([a-z_]+)\s*[,;]') | ForEach-Object {$_.Groups[1].Value})
    Assert-Pure (($aliases -join '|') -ceq ($item.keys -join '|')) 'SQL_FLAG_ORDER_TEXT'
}
Assert-Pure ($guard.Contains("search_path') = 'public,pg_catalog'") -and $guard.Contains("transaction_read_only') = 'off'") -and $guard.Contains(' AS write_mode_ok,')) 'EXPLICIT_WRITE_PUBLIC_PROFILE_TEXT'
Assert-Pure ($verify.Contains('=18') -and $verify.Contains('=8') -and $verify.Contains('public.alembic_version') -and $verify.Contains('COLLATE "C"')) 'VERIFY_IDENTITIES_COUNTS_TEXT'
Assert-Pure (([regex]::Matches($verify,"\('(?:trg|ctr)_phase3_")).Count -eq 18) 'EXPECTED_TRIGGER_SPECS_TEXT'
Assert-Pure (([regex]::Matches($verify,"'public\.phase3_[a-z0-9_]+\(")).Count -eq 8) 'EXPECTED_FUNCTION_SIGNATURES_TEXT'
. ($source+'/test-function-language-pure.ps1') -AsPartOfSuite
$null=Invoke-APLFunctionLanguageRegression -Assert {param([bool]$Ok,[string]$Label) Assert-Pure $Ok $Label}
$py=[IO.File]::ReadAllText($source+'/apply_schema.py');$env=[IO.File]::ReadAllText($source+'/env.py');$entry=[IO.File]::ReadAllText($source+'/apply.ps1')
Assert-Pure (([regex]::Matches($py,'command\.upgrade\(')).Count -eq 1 -and $py.Contains("command.upgrade(cfg, '0004_phase3_ocr_verification')")) 'EXACT_ONE_UPGRADE_SITE_TEXT'
Assert-Pure ($py.IndexOf("r['guard_confirmed'] = True") -lt $py.IndexOf('command.upgrade(') -and $py.IndexOf("r['verification_passed'] = True") -lt $py.IndexOf('transaction.commit()')) 'GUARD_VERIFY_COMMIT_ORDER_TEXT'
Assert-Pure ($py.IndexOf("r['commit_attempts'] = 1") -lt $py.IndexOf('transaction.commit()') -and $py.Contains("r['commit_attempts'] == 0")) 'MARK_BEFORE_COMMIT_NO_ROLLBACK_AFTER_TEXT'
Assert-Pure ($py.Contains('rollback_owned and') -and $py.Contains('connection.get_transaction() is transaction and transaction.is_active')) 'NO_INACTIVE_ROLLBACK_CERTAINTY_TEXT'
Assert-Pure ($py.Contains('sys.pycache_prefix = str(cache_prefix)') -and $py.IndexOf('sys.pycache_prefix = str(cache_prefix)') -lt $py.IndexOf('spec.loader.exec_module(module)') -and $entry.Contains('BYTECODE_REDIRECT_MUST_BE_ABSENT')) 'NO_EXISTING_BYTECODE_LOAD_TEXT'
Assert-Pure ($env.Contains('target_metadata = None') -and $env.Contains('transactional_ddl=True, transaction_per_migration=False') -and $env.Contains('version_table_schema="public"')) 'ENV_CONFIG_TEXT'
Assert-Pure ($env -notmatch '(?m)^\s*(from|import)\s+(backend|sqlalchemy)' -and $env -notmatch '\.(rollback|commit|connect|close)\(') 'ENV_NO_ENGINE_TX_CONTROL_TEXT'
Assert-Pure ($py.Contains("pool_reset_on_return=None") -and $py.Contains("phase not in ('CONNECT', 'ROLLBACK')") -and $py.Contains('NO_EARLY_COMMIT')) 'SINGLE_CONN_TX_FENCE_TEXT'
Assert-Pure ($py.Contains('pg_try_advisory_xact_lock(1610185434001)') -and $py.Contains("r['execute_attempts'] >= 512")) 'ADVISORY_LOCK_AND_STATEMENT_BUDGET_TEXT'
Assert-Pure ($entry.IndexOf('[IO.FileMode]::CreateNew') -lt $entry.IndexOf('$null=Set-IsolatedBackendEnvironment')) 'CLAIM_BEFORE_DECRYPT_TEXT'
Assert-Pure ($entry.Contains('catch{$null=Set-ApplyPublicationFailure -Result $result;')) 'PUBLICATION_POLICY_CALL_TEXT'
$runner=[IO.File]::ReadAllText($source+'/owned-child.ps1')
Assert-Pure ($runner.Contains('-ge 90000') -and $runner.Contains('WaitForExit(3000)') -and -not $runner.Contains('$p.Kill($true)')) 'FINITE_PARENT_ONLY_TEXT'
$summary=[ordered]@{scope='PS_IN_PROCESS_PURE_AND_STATIC_TEXT_ONLY';passed=$script:passed;failed=0;runtime='NOT_RUN';python_syntax_import='NOT_RUN';sql_compatibility='NOT_RUN';driver_dpapi_child_database_migration='NOT_RUN'}
Write-Output ($summary | ConvertTo-Json -Compress)
