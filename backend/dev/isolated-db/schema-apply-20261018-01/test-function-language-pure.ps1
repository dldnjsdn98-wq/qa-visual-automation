# APL-01 focused PS/source regression. No Python/SQL/driver/process/DB execution.
param([switch]$AsPartOfSuite)

function Get-APLOriginalFunctions {
    param([string]$Text)
    $ddl=[regex]::Match($Text,'(?s)\bDDL\s*=\s*r"""(?<ddl>.*?)"""')
    if(-not $ddl.Success){throw 'APL_ORIGINAL_DDL_NOT_FOUND'}
    # Deliberately supports the pinned declaration grammar, not arbitrary SQL.
    # Consume each entire $$ body so body text/semicolons are not headers.
    $pattern='(?ms)^CREATE FUNCTION (?<name>phase3_[a-z0-9_]+)\((?<args>[^)]*)\)\s+RETURNS (?<returns>boolean|numeric|trigger)\s+LANGUAGE (?<language>SQL|plpgsql)(?:\s+(?:IMMUTABLE|STRICT))*\s+AS\s+\$\$.*?\$\$;'
    $matches=[regex]::Matches($ddl.Groups['ddl'].Value,$pattern)
    if($matches.Count -ne 8){throw 'APL_UNSUPPORTED_ORIGINAL_DECLARATIONS'}
    foreach($m in $matches){
        $types=@()
        if($m.Groups['args'].Value.Trim().Length -gt 0){
            foreach($arg in $m.Groups['args'].Value.Split(',')){
                $parameter=[regex]::Match($arg.Trim(),'\A[a-z_]+\s+(?<type>jsonb|integer|numeric)\z')
                if(-not $parameter.Success){throw 'APL_UNSUPPORTED_PARAMETER'}
                $types+=$parameter.Groups['type'].Value
            }
        }
        [pscustomobject]@{signature=('public.'+$m.Groups['name'].Value+'('+($types -join ',')+')');return_type=$m.Groups['returns'].Value;language=$m.Groups['language'].Value.ToLowerInvariant()}
    }
}

function Get-APLExpectedFunctions {
    param([string]$Sql)
    $block=[regex]::Match($Sql,'(?s)\bexpected_functions\(signature,return_type,language_name\)\s+AS\s*\(\s*VALUES\s*(?<rows>.*?)\s*\),\s*expected_fks\(')
    if(-not $block.Success){throw 'APL_EXPECTED_LANGUAGE_COLUMN_REQUIRED'}
    $pattern="\('(?<signature>public\.phase3_[a-z0-9_]+\([^']*\))','(?<returns>[a-z]+)','(?<language>[a-z0-9_]+)'\)"
    $rows=$block.Groups['rows'].Value;$matches=[regex]::Matches($rows,$pattern)
    if($matches.Count -ne 8 -or [regex]::Replace([regex]::Replace($rows,$pattern,''),'[\s,]','').Length -ne 0){throw 'APL_UNSUPPORTED_EXPECTED_ROWS'}
    foreach($m in $matches){[pscustomobject]@{signature=$m.Groups['signature'].Value;return_type=$m.Groups['returns'].Value;language=$m.Groups['language'].Value}}
}

function Test-APLFunctionMapping {
    param([object[]]$Expected,[object[]]$Original)
    if($Expected.Count -ne 8 -or $Original.Count -ne 8){return $false}
    $index=[Collections.Generic.Dictionary[string,object]]::new([StringComparer]::Ordinal)
    foreach($row in $Original){if(-not $index.TryAdd($row.signature,$row)){return $false}}
    $seen=[Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    foreach($row in $Expected){
        if($row.signature -isnot [string] -or $row.return_type -isnot [string] -or $row.language -isnot [string] -or
            -not $seen.Add($row.signature) -or -not $index.ContainsKey($row.signature)){return $false}
        $originalRow=$index[$row.signature]
        if($row.return_type -cne $originalRow.return_type -or $row.language -cne $originalRow.language){return $false}
    };return $true
}

function Get-APLActiveSqlTokens {
    param([string]$Sql)
    # Quoted strings are single tokens; comment/string contents cannot supply predicates.
    $pattern='(?s)--[^\r\n]*|/\*.*?\*/|''(?:''''|[^''])*''|"(?:""|[^"])*"|[A-Za-z_][A-Za-z0-9_]*|[0-9]+|[^\s]'
    foreach($m in [regex]::Matches($Sql,$pattern)){
        if($m.Value.StartsWith('--') -or $m.Value.StartsWith('/*')){continue}
        $m.Value
    }
}
function Test-APLTokenSequence {
    param([string[]]$Tokens,[string[]]$Wanted)
    for($i=0;$i -le $Tokens.Count-$Wanted.Count;$i++){
        $same=$true
        for($j=0;$j -lt $Wanted.Count;$j++){if($Tokens[$i+$j] -cne $Wanted[$j]){$same=$false;break}}
        if($same){return $true}
    };return $false
}
function Test-APLVerifier {
    param([string]$Sql,[object[]]$Original)
    try{
        $expected=@(Get-APLExpectedFunctions $Sql)
        if(-not (Test-APLFunctionMapping $expected $Original)){return $false}
        $tokens=@(Get-APLActiveSqlTokens $Sql)
        foreach($predicate in @(
            'l.lanname=e.language_name','p.oid=pg_catalog.to_regprocedure(e.signature)',
            'p.pronamespace=2200',"p.prokind='f'",'p.prorettype=pg_catalog.to_regtype(e.return_type)',
            '(SELECT count(*) FROM pg_catalog.pg_proc WHERE pronamespace=2200)=8'
        )){
            if(-not (Test-APLTokenSequence $tokens @(Get-APLActiveSqlTokens $predicate))){return $false}
        }
        return $true
    }catch{return $false}
}

function Invoke-APLFunctionLanguageRegression {
    param([scriptblock]$Assert)
    $root='C:/Dev/qa-visual-automation';$source=$root+'/backend/dev/isolated-db/schema-apply-20261018-01'
    $originalPath=$root+'/backend/migrations/versions/0004_phase3_ocr_verification.py'
    & $Assert ((Get-FileHash -LiteralPath $originalPath -Algorithm SHA256).Hash.ToLowerInvariant() -ceq '8132cd7b43aba5a543d3acbdc3be218ceab7f3e303729a4ac9e7f7d0ccb0d024') 'ORIGINAL_PIN'
    $original=@(Get-APLOriginalFunctions ([IO.File]::ReadAllText($originalPath)))
    $sql=[IO.File]::ReadAllText($source+'/verify.sql');$expected=@(Get-APLExpectedFunctions $sql)
    & $Assert ($original.Count -eq 8 -and $expected.Count -eq 8) 'EXACT_EIGHT'
    & $Assert (@($original | Where-Object {$_.language -ceq 'sql'}).Count -eq 1 -and @($original | Where-Object {$_.language -ceq 'plpgsql'}).Count -eq 7) 'ORIGINAL_ONE_SQL_SEVEN_PLPGSQL'
    & $Assert (@($original | Where-Object {$_.signature -ceq 'public.phase3_round_half_even_6(numeric)' -and $_.return_type -ceq 'numeric' -and $_.language -ceq 'sql'}).Count -eq 1) 'ORIGINAL_ROUNDING_SQL'
    & $Assert (Test-APLVerifier $sql $original) 'CORRECTED_SOURCE_CONFORMS'
    & $Assert (Test-APLFunctionMapping @($expected[7..0]) $original) 'ROW_ORDER_IRRELEVANT'
    foreach($row in $expected){
        $oldTuple="('{0}','{1}','{2}')" -f $row.signature,$row.return_type,$row.language
        $wrongLanguage=if($row.language -ceq 'sql'){'plpgsql'}else{'sql'}
        $wrongTuple="('{0}','{1}','{2}')" -f $row.signature,$row.return_type,$wrongLanguage
        & $Assert ($sql.Contains($oldTuple)) ('TUPLE_BOUND_'+$row.signature)
        & $Assert (-not (Test-APLVerifier ($sql.Replace($oldTuple,$wrongTuple)) $original)) ('WRONG_LANGUAGE_'+$row.signature)
    }
    $wrongAll=$sql.Replace("'numeric','sql'","'numeric','plpgsql'")
    & $Assert (-not (Test-APLVerifier $wrongAll $original)) 'GLOBAL_PLPGSQL_REGRESSION'
    $swapped=$sql.Replace("'numeric','sql'","'numeric','plpgsql'").Replace("'boolean','plpgsql'","'boolean','sql'")
    & $Assert (-not (Test-APLVerifier $swapped $original)) 'SWAP_PRESERVES_COUNTS_WRONG_IDENTITIES'
    & $Assert (-not (Test-APLVerifier ($sql.Replace('phase3_round_half_even_6(numeric)','phase3_round_half_even_6(integer)')) $original)) 'WRONG_SIGNATURE_TYPE'
    & $Assert (-not (Test-APLVerifier ($sql.Replace("'numeric','sql'","'trigger','sql'")) $original)) 'WRONG_RETURN'
    $duplicate=$sql.Replace('public.phase3_guard_run()','public.phase3_guard_job()')
    & $Assert (-not (Test-APLVerifier $duplicate $original)) 'DUPLICATE_IDENTITY'
    & $Assert (-not (Test-APLFunctionMapping @($expected[0..6]) $original)) 'MISSING_ROW'
    & $Assert (-not (Test-APLFunctionMapping @($expected+$expected[0]) $original)) 'EXTRA_ROW'
    foreach($predicate in @('l.lanname=e.language_name','p.oid=pg_catalog.to_regprocedure(e.signature)',
        'p.pronamespace=2200',"p.prokind='f'",'p.prorettype=pg_catalog.to_regtype(e.return_type)',
        '(SELECT count(*) FROM pg_catalog.pg_proc WHERE pronamespace=2200)=8')){
        & $Assert ($sql.Contains($predicate)) 'ACTIVE_PREDICATE_PRESENT'
        $removed=$sql.Replace($predicate,'true')
        & $Assert (-not (Test-APLVerifier $removed $original)) 'REMOVED_PREDICATE'
        & $Assert (-not (Test-APLVerifier ($removed+([Environment]::NewLine)+'-- '+$predicate) $original)) 'COMMENT_CANNOT_RESTORE_PREDICATE'
        $quoted=$predicate.Replace("'","''")
        & $Assert (-not (Test-APLVerifier ($removed+([Environment]::NewLine)+"SELECT '"+$quoted+"';") $original)) 'STRING_CANNOT_RESTORE_PREDICATE'
    }
    foreach($leaf in @('test-function-language-pure.ps1','test-pure.ps1')){
        $tokens=$null;$errors=$null;$null=[Management.Automation.Language.Parser]::ParseFile(($source+'/'+$leaf),[ref]$tokens,[ref]$errors)
        & $Assert ($errors.Count -eq 0) ('PS_PARSE_'+$leaf)
    }
    $cleanTokens=@(Get-APLActiveSqlTokens $sql)
    & $Assert (@($cleanTokens | Where-Object {$_ -ceq ';'}).Count -eq 1) 'ONE_VERIFICATION_STATEMENT_TEXT'
    [ordered]@{original_functions=$original.Count;expected_functions=$expected.Count;sql=1;plpgsql=7}
}

if(-not $AsPartOfSuite){
    $script:aplPassed=0
    $coverage=Invoke-APLFunctionLanguageRegression -Assert {
        param([bool]$Ok,[string]$Label)
        if(-not $Ok){throw ('APL_PURE_FAILED_'+$Label)};$script:aplPassed++
    }
    [ordered]@{scope='APL01_FOCUSED_SOURCE_PURE_ONLY';passed=$script:aplPassed;failed=0;coverage=$coverage;runtime='NOT_RUN';python_import='NOT_RUN';sql_execution='NOT_RUN';driver_dpapi_child_database_migration='NOT_RUN'} | ConvertTo-Json -Depth 4 -Compress
}
