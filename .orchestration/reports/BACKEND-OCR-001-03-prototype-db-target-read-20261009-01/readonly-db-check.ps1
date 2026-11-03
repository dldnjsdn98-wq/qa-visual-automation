# Prepared only: reviewer08 + PM activation required before ONE local invocation.
# No retry after failure/uncertain residual process. Timeouts are not a hard total limit.
$ErrorActionPreference = 'Stop'
$prototypePython = 'C:/Dev/qa-visual-automation/.venv/Scripts/python.exe'
$prototypeSecret = $null
$prototypeBstr = [IntPtr]::Zero
$prototypeOwnEnvironment = $false
$prototypeExit = 4
$prototypeResult = '{"stage":"target-read","status":"STOP","error_type":"LOCAL_PREPARATION_FAILED"}'
try {
    Set-Location -LiteralPath 'C:/Dev/qa-visual-automation'
    $prototypeOwner = Read-Host 'Is 127.0.0.1:5433 your intended developer server? Type YES only if confirmed'
    if ($prototypeOwner -cne 'YES') {
        $prototypeResult = '{"stage":"target-read","status":"STOP_NO_QUERY","reason":"SERVER_OWNERSHIP_NOT_CONFIRMED"}'
        $prototypeExit = 5
    }
    elseif (-not (Test-Path -LiteralPath $prototypePython -PathType Leaf)) {
        $prototypeResult = '{"stage":"target-read","status":"STOP_NO_QUERY","reason":"PROJECT_PYTHON_MISSING"}'
        $prototypeExit = 6
    }
    elseif (Test-Path -LiteralPath 'Env:PROTOTYPE_DB_PASSWORD') {
        $prototypeResult = '{"stage":"target-read","status":"STOP_NO_QUERY","reason":"PASSWORD_ENV_ALREADY_SET"}'
        $prototypeExit = 6
    }
    else {
        $prototypeSecret = Read-Host 'Existing qa_visual password (local only; never send or log)' -AsSecureString
        $prototypeBstr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($prototypeSecret)
        $prototypeOwnEnvironment = $true
        $env:PROTOTYPE_DB_PASSWORD = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($prototypeBstr)
        [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($prototypeBstr)
        $prototypeBstr = [IntPtr]::Zero
        $prototypeSecret.Dispose()
        $prototypeSecret = $null
        $prototypeOutput = @(
@'
import json, os, sys
try:
    import psycopg
except Exception as exc:
    print(json.dumps({"stage":"target-read","status":"STOP","error_type":type(exc).__name__}))
    sys.exit(4)
try:
    with psycopg.connect(host="127.0.0.1",port=5433,dbname="postgres",user="qa_visual",password=os.environ["PROTOTYPE_DB_PASSWORD"],connect_timeout=5,options="-c default_transaction_read_only=on -c statement_timeout=5000") as conn:
        identity=conn.execute("SELECT current_database(),current_user,current_setting('server_version_num')::int,current_setting('server_encoding')").fetchone()
        can_create=conn.execute("SELECT rolsuper OR rolcreatedb FROM pg_roles WHERE rolname=current_user").fetchone()[0]
        exists=conn.execute("SELECT EXISTS(SELECT 1 FROM pg_database WHERE datname=%s)",("qa_visual_proto_20261009_03",)).fetchone()[0]
        ok=(identity[0]=="postgres" and identity[1]=="qa_visual" and 170000<=identity[2]<180000 and identity[3]=="UTF8" and can_create and not exists)
        print(json.dumps({"stage":"target-read","endpoint":"127.0.0.1:5433","identity":identity,"can_create":can_create,"new_database_exists":exists,"status":"PASS" if ok else "STOP"}))
        sys.exit(0 if ok else 2)
except psycopg.Error as exc:
    print(json.dumps({"stage":"target-read","status":"STOP","sqlstate":exc.sqlstate}))
    sys.exit(3)
except Exception as exc:
    print(json.dumps({"stage":"target-read","status":"STOP","error_type":type(exc).__name__}))
    sys.exit(4)
'@ | & $prototypePython -B - 2>$null
        )
        $prototypeChildExit = $LASTEXITCODE
        if ($prototypeOutput.Count -ne 1 -or $prototypeChildExit -notin @(0, 2, 3, 4)) {
            throw 'CHILD_RESULT_INVALID'
        }
        $prototypeParsed = $prototypeOutput[0] | ConvertFrom-Json
        if ($prototypeParsed.stage -ne 'target-read' -or
            ($prototypeChildExit -eq 0 -and $prototypeParsed.status -ne 'PASS') -or
            ($prototypeChildExit -ne 0 -and $prototypeParsed.status -ne 'STOP')) {
            throw 'CHILD_RESULT_INVALID'
        }
        $prototypeResult = [string]$prototypeOutput[0]
        $prototypeExit = $prototypeChildExit
    }
}
catch {
    $prototypeResult = '{"stage":"target-read","status":"STOP","error_type":"LOCAL_OR_CHILD_FAILURE"}'
    $prototypeExit = 4
}
finally {
    if ($prototypeOwnEnvironment) { $env:PROTOTYPE_DB_PASSWORD = $null }
    if ($prototypeBstr -ne [IntPtr]::Zero) { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($prototypeBstr) }
    if ($null -ne $prototypeSecret) { $prototypeSecret.Dispose() }
}
Write-Output $prototypeResult
Write-Output ('exit_code=' + $prototypeExit)
exit $prototypeExit
