# Trial SOURCE CANDIDATE only. NOT_RUN; external PM source-command adoption is mandatory.
param(
    [switch]$ExplicitReviewedActivation,
    [string]$SealedManifestSha256 = '',
    [string]$SealedWrapperSha256 = '',
    [string]$SealedIntegritySha256 = ''
)
# PREPARATION ONLY: historical flags/seals/grant cannot bypass this veto.
# No file/host/capability/process operation or helper declaration is reached.
try { [Console]::Out.Write("PREPARATION_ONLY_EXECUTION_DISABLED`n") } catch {}
return

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
$Root = 'C:\Dev\qa-visual-automation'
$Package = Join-Path $Root '.orchestration\reports\PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-host-errors-bound-source-20261009-01'
$Evidence = Join-Path $Root '.orchestration\reports\PM-pure-fake-trial-execution-20261009-01'
$StrictUTF8 = [Text.UTF8Encoding]::new($false, $true)
$StdoutCap = 196608
$StderrCap = 16384
$ReceiptCap = 32768

function Demand($ok, [string]$code) {
    if ($TrialProgressOpen -and $null -ne $TrialClock -and $TrialClock.IsRunning -and $TrialClock.ElapsedMilliseconds -ge 30000) { throw 'TIMEOUT' }
    if (-not $ok) { throw $code }
}
function Plain([string]$path, [bool]$directory = $false) {
    $absolute = [IO.Path]::GetFullPath($path)
    $item = Get-Item -LiteralPath $absolute -Force
    Demand (-not ($item.Attributes -band [IO.FileAttributes]::ReparsePoint)) 'LINK_LEAF'
    Demand ($item.PSIsContainer -eq $directory) 'PATH_KIND'
    $ancestor = if ($directory) { $item.Parent } else { $item.Directory }
    while ($null -ne $ancestor) {
        Demand (-not ($ancestor.Attributes -band [IO.FileAttributes]::ReparsePoint)) 'LINK_ANCESTOR'
        $ancestor = $ancestor.Parent
    }
}
function RootFile([string]$relative) {
    Demand ($relative -cmatch '^[^\\:]+$') 'RELATIVE_PATH'
    $parts = $relative.Split('/')
    foreach ($part in $parts) { Demand ($part -ne '' -and $part -ne '.' -and $part -ne '..') 'PATH_COMPONENT' }
    $path = [IO.Path]::GetFullPath((Join-Path $Root $relative))
    Demand ($path.StartsWith($Root + '\', [StringComparison]::OrdinalIgnoreCase)) 'ROOT_ESCAPE'
    Plain $path
    return $path
}
function Pin([string]$path, $pin, [bool]$text = $false) {
    Plain $path
    Demand ((Get-Item -LiteralPath $path).Length -eq $pin.bytes) 'PIN_SIZE'
    $before = (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant()
    Demand ($before -ceq $pin.sha256) 'PIN_HASH'
    if ($text) {
        Demand ($pin.bytes -le 1048576) 'TEXT_CAP'
        $raw = [IO.File]::ReadAllBytes($path)
        [void]$StrictUTF8.GetString($raw)
    }
    $after = (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant()
    Demand ($after -ceq $before) 'READ_DRIFT'
}
function UniqueJSON($element, [int]$depth = 0) {
    Demand ($depth -le 100) 'JSON_DEPTH'
    switch ($element.ValueKind.ToString()) {
        'Object' {
            $keys = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
            foreach ($property in $element.EnumerateObject()) {
                Demand ($keys.Add($property.Name)) 'JSON_DUPLICATE_KEY'
                UniqueJSON $property.Value ($depth + 1)
            }
        }
        'Array' { foreach ($child in $element.EnumerateArray()) { UniqueJSON $child ($depth + 1) } }
        'Number' { Demand (-not [double]::IsInfinity($element.GetDouble())) 'JSON_NUMBER_RANGE' }
    }
}
function ReadJSON([byte[]]$raw) {
    $text = $StrictUTF8.GetString($raw)
    $document = [System.Text.Json.JsonDocument]::Parse($text)
    try { UniqueJSON $document.RootElement } finally { $document.Dispose() }
    return ConvertFrom-Json -InputObject $text -AsHashtable -Depth 100 -DateKind String
}
function EqualValue($left, $right) {
    if ($null -eq $left -or $null -eq $right) { return ($null -eq $left -and $null -eq $right) }
    if ($left -is [Collections.IDictionary]) {
        if ($right -isnot [Collections.IDictionary] -or $left.Count -ne $right.Count) { return $false }
        foreach ($key in $left.Keys) {
            if (-not $right.Contains($key) -or -not (EqualValue $left[$key] $right[$key])) { return $false }
        }
        return $true
    }
    if ($left -is [array]) {
        if ($right -isnot [array] -or $left.Count -ne $right.Count) { return $false }
        for ($i=0; $i -lt $left.Count; $i++) { if (-not (EqualValue $left[$i] $right[$i])) { return $false } }
        return $true
    }
    if ($left -is [string] -or $right -is [string]) { return ($left -is [string] -and $right -is [string] -and $left -ceq $right) }
    if ($left -is [bool] -or $right -is [bool]) { return ($left -is [bool] -and $right -is [bool] -and $left -eq $right) }
    return ($left -eq $right)
}
function ExactKeys($value, [string[]]$keys, [string]$code) {
    Demand ($value -is [Collections.IDictionary] -and $value.Count -eq $keys.Count) $code
    foreach ($key in $keys) { Demand (@($value.Keys) -ccontains $key) $code }
}
function ExactJSON($left, $right) {
    # Independently sealed JSON data, including exact keys and scalar types.
    if ($null -eq $left -or $null -eq $right) { return ($null -eq $left -and $null -eq $right) }
    if ($left -is [Collections.IDictionary]) {
        if ($right -isnot [Collections.IDictionary] -or $left.Count -ne $right.Count) { return $false }
        foreach ($key in $left.Keys) {
            if (-not (@($right.Keys) -ccontains ([string]$key)) -or
                -not (ExactJSON $left[$key] $right[$key])) { return $false }
        }
        return $true
    }
    if ($left -is [array]) {
        if ($right -isnot [array] -or $left.Count -ne $right.Count) { return $false }
        for ($index=0; $index -lt $left.Count; $index++) {
            if (-not (ExactJSON $left[$index] $right[$index])) { return $false }
        }
        return $true
    }
    if ($left.GetType() -ne $right.GetType()) { return $false }
    if ($left -is [string]) { return ($left -ceq $right) }
    return ($left -eq $right)
}

# Dedicated sidecar bounds; these do not broaden result/privacy traversal.
function BindingBounds($value, [int]$depth = 0, $budget = $null) {
    if ($null -eq $budget) { $budget = @{nodes=0;characters=0} }
    $budget.nodes++
    Demand ($depth -le 32 -and $budget.nodes -le 20000) 'BINDING_METADATA_CAP'
    if ($value -is [Collections.IDictionary]) {
        Demand ($value.Count -le 64) 'BINDING_METADATA_CAP'
        foreach ($key in $value.Keys) {
            BindingBounds $key ($depth+1) $budget
            BindingBounds $value[$key] ($depth+1) $budget
        }
    } elseif ($value -is [array]) {
        Demand ($value.Count -le 828) 'BINDING_METADATA_CAP'
        foreach ($child in $value) { BindingBounds $child ($depth+1) $budget }
    } elseif ($value -is [string]) {
        $budget.characters += $value.Length
        Demand ($value.Length -le 8192 -and $budget.characters -le 131072) 'BINDING_METADATA_CAP'
    } else {
        Demand ($null -eq $value -or $value -is [bool] -or $value -is [int] -or
                $value -is [long] -or $value -is [double] -or $value -is [decimal]) 'BINDING_VALUE_TYPE'
    }
}
function BindingInteger($value) { return ($value -is [int] -or $value -is [long]) }
function BindingJSON([string]$path, $pin, [int]$cap) {
    Demand ((BindingInteger $pin.bytes) -and $pin.bytes -gt 0 -and $pin.bytes -le $cap) 'BINDING_METADATA_CAP'
    Plain $path
    Demand ((Get-Item -LiteralPath $path).Length -eq $pin.bytes) 'BINDING_BYTE_PIN'
    $before = (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant()
    Demand ($before -ceq $pin.sha256) 'BINDING_BYTE_PIN'
    $raw = [IO.File]::ReadAllBytes($path)
    $rawHash = [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($raw)).ToLowerInvariant()
    Demand ($raw.Length -eq $pin.bytes -and $rawHash -ceq $pin.sha256 -and
            (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant() -ceq $before) 'BINDING_READ_DRIFT'
    Demand (-not ($raw.Length -ge 3 -and $raw[0] -eq 239 -and $raw[1] -eq 187 -and $raw[2] -eq 191)) 'BINDING_UTF8_BOM'
    return ReadJSON $raw
}
function ReadExpectedCaseBinding($manifest) {
    $ref = $manifest.expectedCaseBinding
    $oldPackage = '.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-wrapper-20261009-03'
    Demand ($ref.status -ceq 'INDEPENDENT_STATIC_EXPECTATION_BOUND_BEHAVIOR_NOT_RUN' -and
            $ref.artifact -ceq 'expected-case-inventory.json' -and
            (BindingInteger $ref.count) -and $ref.count -eq 828 -and $ref.bytes -eq 111470 -and
            $ref.sha256 -ceq '485df78fd03f7674ffc58a74ea1b1b616c59e5c951e69264680591f94499cd96' -and
            $ref.sortedBytes -eq 26290 -and
            $ref.sortedSha256 -ceq '1fe805f7218f2008ee9c004d2285dcedc2d5576833ab3f670d68d47af493318d' -and
            $ref.sourcePackage -ceq $oldPackage -and
            $ref.sourceRevision -ceq 'management-wrapper-preparation-20261009-03' -and
            $ref.readinessRevision -ceq 'management-exact-case-readiness-20261009-01') 'BINDING_REFERENCE'
    $names = [Collections.Generic.Dictionary[string,object]]::new([StringComparer]::Ordinal)
    foreach ($pin in $manifest.artifacts) {
        Demand (-not $names.ContainsKey($pin.name)) 'ARTIFACT_SET'
        $names.Add($pin.name,$pin)
    }
    Demand ($names.Count -eq 22 -and $manifest.artifacts.Count -eq 22) 'ARTIFACT_SET'
    $inventoryPin = $names[$ref.artifact]
    Demand ($inventoryPin.bytes -eq $ref.bytes -and $inventoryPin.sha256 -ceq $ref.sha256) 'BINDING_ARTIFACT_PIN'
    $inv = BindingJSON (Join-Path $Package $ref.artifact) $inventoryPin 131072
    BindingBounds $inv
    Demand ($inv.schema -ceq 'expected-runner-case-inventory/1' -and
            $inv.task -ceq 'PREP-DESKTOP-ISOLATION-CAPABILITY-001' -and
            $inv.root -ceq 'C:/Dev/qa-visual-automation' -and $inv.sourcePackage -ceq $oldPackage -and
            $inv.acceptedSourceRevision -ceq $ref.sourceRevision -and
            $inv.readinessRevision -ceq $ref.readinessRevision -and
            $inv.executionStatus -ceq 'NOT_RUN' -and $null -eq $inv.actual -and
            (EqualValue $inv.behavior @{attempts=0;tests=0;passed=0;failed=0})) 'BINDING_SCHEMA'
    foreach ($value in $inv.behavior.Values) { Demand (BindingInteger $value) 'BINDING_SCHEMA' }
    ExactKeys $inv.counts @('expected','unique','duplicates','registrationUnits','unresolved') 'BINDING_COUNTS'
    foreach ($key in $inv.counts.Keys) { Demand (BindingInteger $inv.counts[$key]) 'BINDING_COUNTS' }
    Demand ($inv.counts.expected -eq 828 -and $inv.counts.unique -eq 828 -and
            $inv.counts.duplicates -eq 0 -and $inv.counts.registrationUnits -eq 78 -and
            $inv.counts.unresolved -eq 0 -and $inv.unresolved -is [array] -and $inv.unresolved.Count -eq 0 -and
            $inv.groups -is [array] -and $inv.groups.Count -eq 8 -and
            $inv.registrationUnits -is [array] -and $inv.registrationUnits.Count -eq 78 -and
            $inv.cases -is [array] -and $inv.cases.Count -eq 828) 'BINDING_COUNTS'
    $registrationLeaves = @('run_fake.py','test_validation.py','test_ledger.py','test_control.py',
                            'test_core.py','test_observation.py','contract-fixtures.json',
                            'retained-input-goldens.json','shared.py','fixtures.py','observation.py')
    $preservedLeaves = @('shared.py','validation.py','ledger.py','control.py','core.py','observation.py','fixtures.py',
                         'test_validation.py','test_ledger.py','test_control.py','test_core.py','test_observation.py',
                         'run_fake.py','contract-fixtures.json','interfaces.md','retained-input-goldens.json')
    $groups = [Collections.Generic.Dictionary[string,long]]::new([StringComparer]::Ordinal)
    $perGroup = [Collections.Generic.Dictionary[string,long]]::new([StringComparer]::Ordinal)
    $order = 0
    foreach ($group in $inv.groups) {
        $order++
        Demand ($group.name -is [string] -and -not $groups.ContainsKey($group.name) -and
                (BindingInteger $group.registrationGroupOrder) -and $group.registrationGroupOrder -eq $order -and
                (BindingInteger $group.count) -and $group.count -gt 0 -and $group.count -le 828) 'BINDING_GROUP'
        $groups.Add($group.name,$group.count); $perGroup.Add($group.name,0)
    }
    $units = [Collections.Generic.Dictionary[string,object]]::new([StringComparer]::Ordinal)
    $perUnit = [Collections.Generic.Dictionary[string,long]]::new([StringComparer]::Ordinal)
    foreach ($unit in $inv.registrationUnits) {
        Demand ($unit.key -is [string] -and -not $units.ContainsKey($unit.key) -and
                $groups.ContainsKey($unit.group) -and $unit.file -cin $registrationLeaves -and
                (BindingInteger $unit.declaredCount) -and $unit.declaredCount -gt 0 -and
                $unit.declaredCount -le 828) 'BINDING_UNIT'
        $units.Add($unit.key,$unit); $perUnit.Add($unit.key,0)
    }
    $ids = [Collections.Generic.List[string]]::new()
    $seenIds = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    $ordinal = 0
    foreach ($row in $inv.cases) {
        $ordinal++
        ExactKeys $row @('id','ordinal','site','withinSite') 'BINDING_CASE_SHAPE'
        Demand ($row.id -is [string] -and $row.id.Length -gt 0 -and $row.id.Length -le 128) 'BINDING_CASE_ID'
        foreach ($ch in $row.id.ToCharArray()) {
            Demand ('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_.'.IndexOf($ch) -ge 0) 'BINDING_CASE_ID'
        }
        Demand ($seenIds.Add($row.id)) 'BINDING_DUPLICATE_ID'
        Demand ((BindingInteger $row.ordinal) -and $row.ordinal -eq $ordinal -and
                $units.ContainsKey($row.site) -and (BindingInteger $row.withinSite)) 'BINDING_ORDINAL'
        $perUnit[$row.site]++
        Demand ($row.withinSite -eq $perUnit[$row.site]) 'BINDING_WITHIN_SITE'
        $perGroup[$units[$row.site].group]++
        $ids.Add($row.id)
    }
    foreach ($key in $units.Keys) { Demand ($perUnit[$key] -eq $units[$key].declaredCount) 'BINDING_COUNTS' }
    foreach ($key in $groups.Keys) { Demand ($perGroup[$key] -eq $groups[$key]) 'BINDING_COUNTS' }
    [string[]]$sortedIds = $ids.ToArray()
    [Array]::Sort($sortedIds,[StringComparer]::Ordinal)
    $setBytes = $StrictUTF8.GetBytes(([string]::Join("`n",$sortedIds) + "`n"))
    $setHash = [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($setBytes)).ToLowerInvariant()
    Demand ($setBytes.Length -eq $ref.sortedBytes -and $setHash -ceq $ref.sortedSha256 -and
            $inv.sortedSetDigest.count -eq 828 -and $inv.sortedSetDigest.bytes -eq $ref.sortedBytes -and
            $inv.sortedSetDigest.sha256 -ceq $ref.sortedSha256) 'BINDING_SET_DIGEST'
    $manifestPin = @{path=$oldPackage+'/wrapper-inputs.json';bytes=22776;sha256='fb1521c1bdcea2b305e268dc8b3754146f21de0e8ca5c122c331191a7edd8d02'}
    $integrityPin = @{path=$oldPackage+'/publication-integrity.json';bytes=34924;sha256='d2313e764f1afe98e212eed2c39f2891104693f10957ba50dccf38bd54d7ee43'}
    Demand ((EqualValue $ref.sourceManifest $manifestPin) -and
            (EqualValue $ref.sourceIntegrity $integrityPin)) 'BINDING_LINEAGE_PIN'
    $old = BindingJSON (RootFile $manifestPin.path) $manifestPin 65536
    $seal = BindingJSON (RootFile $integrityPin.path) $integrityPin 65536
    Demand ($old.schema -ceq 'management-wrapper-inputs/1' -and $old.package -ceq $oldPackage -and
            $old.revision -ceq $ref.sourceRevision -and $seal.revision -ceq $ref.sourceRevision -and
            (EqualValue $manifest.inputs $old.inputs) -and $old.inputs.Count -eq 60 -and
            $manifest.inputBytes -eq 1021613 -and $old.inputBytes -eq 1021613 -and
            $manifest.historicalInputCount -eq 59 -and $old.historicalInputCount -eq 59 -and
            (EqualValue $manifest.policyMapping $old.policyMapping) -and (EqualValue $manifest.lineage $old.lineage) -and
            $old.currentAuthority.Count -eq 4 -and
            (EqualValue @($manifest.historicalAuthority[0..3]) $old.currentAuthority)) 'BINDING_LINEAGE'
    $oldNames = [Collections.Generic.Dictionary[string,object]]::new([StringComparer]::Ordinal)
    foreach ($pin in $seal.sourceBindings) {
        Demand (-not $oldNames.ContainsKey($pin.name)) 'BINDING_SOURCE_SEAL'
        $oldNames.Add($pin.name,$pin)
    }
    Demand ($oldNames.Count -eq 21 -and $seal.sourceBindings.Count -eq 21 -and
            (EqualValue $seal.sourceBindings $old.artifacts)) 'BINDING_SOURCE_SEAL'
    foreach ($leaf in $preservedLeaves) {
        Demand ($names.ContainsKey($leaf) -and (EqualValue $names[$leaf] $oldNames[$leaf])) 'BINDING_SOURCE_DRIFT'
    }
    $sourceNames = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    Demand ($inv.sourcePins -is [array] -and $inv.sourcePins.Count -eq 13) 'BINDING_SOURCE_SET'
    foreach ($pin in $inv.sourcePins) {
        Demand ($pin.path -is [string] -and $pin.path.StartsWith($oldPackage+'/',[StringComparison]::Ordinal)) 'BINDING_SOURCE_SET'
        $leaf = $pin.path.Substring($oldPackage.Length+1)
        Demand ($leaf -cin ($registrationLeaves + @('wrapper-inputs.json','publication-integrity.json')) -and
                $sourceNames.Add($leaf)) 'BINDING_SOURCE_SET'
        if ($leaf -ceq 'wrapper-inputs.json') { $expected = $manifestPin }
        elseif ($leaf -ceq 'publication-integrity.json') { $expected = $integrityPin }
        else {
            $expected = @{path=$oldPackage+'/'+$leaf;bytes=$names[$leaf].bytes;sha256=$names[$leaf].sha256}
            Pin (RootFile $pin.path) $pin $true
        }
        Demand (EqualValue $pin $expected) 'BINDING_SOURCE_DRIFT'
    }
    $adoptionPin = @{path='.orchestration/reports/PM-exact-cases-acceptance-20261009-01/intake-receipt.json';
                     bytes=1379;sha256='9c0f4e78fc7209ce9da410512d991760dff5fd856ec3bcc737328a1326f59476'}
    Demand ((EqualValue $ref.adoption $adoptionPin) -and
            @($manifest.historicalAuthority | Where-Object { EqualValue $_ $adoptionPin }).Count -eq 1) 'BINDING_ADOPTION_PIN'
    $adoption = BindingJSON (RootFile $adoptionPin.path) $adoptionPin 32768
    Demand ($adoption.status -ceq 'PASS_PM_EXACT_FINAL_INVENTORY_REVIEW_INTAKE_ONLY' -and
            $adoption.accepted_scope -ceq 'ACCEPTED_STATIC_EXPECTED_CASE_INVENTORY_ONLY_WITH_BEHAVIOR_NOT_RUN' -and
            (BindingInteger $adoption.independent_expected_ids) -and $adoption.independent_expected_ids -eq 828 -and
            $adoption.registration_units -eq 78 -and $adoption.groups -eq 8 -and
            $adoption.findings -is [array] -and $adoption.findings.Count -eq 0 -and $adoption.behavior -ceq 'NOT_RUN' -and
            $adoption.runtime_authorized -is [bool] -and $adoption.runtime_authorized -eq $false -and
            $adoption.current_manifest_caseIds_empty -is [bool] -and $adoption.current_manifest_caseIds_empty -eq $true) 'BINDING_ADOPTION'
    return @{ids=$ids.ToArray();sortedSha256=$ref.sortedSha256;inventorySha256=$ref.sha256;count=828}
}

$TrialMode = 'PURE_FAKE_ONE_SHOT_PARTIAL_RUNTIME'
$TrialGrant = 'PM-PURE-FAKE-TRIAL-20261009-01'
$TrialRevision = 'pure-fake-trial-admission-20261009-01-r2'
$ActivePins = @(@{path='.orchestration/reports/PM-first-execution-route-20261009-01/user-conditional-trial-authority.json';bytes=1567;sha256='0c7cffc67f29261e07751800a57fb32a7663fee996fd3415aac8df32e2331ba1'},@{path='.orchestration/handoffs/PM-first-execution-route-20261009-01.md';bytes=9344;sha256='d99fccd47188081d4dbc3ab9ec9eedc597a6e83bed35bf8d1d975cd6e5b8e648'},@{path='docs/architecture/pure-fake-trial-admission-20261009-01.md';bytes=8161;sha256='78daff199a30ca83ff07961c8a85f1aa83d9ab1161c9bd4a7f6367a13f990a6b'},@{path='AGENTS.md';bytes=11071;sha256='7435c8025eff810c1278d24081cdb87a1d700d2971e16160d9109b7ef2e3ed3a'},@{path='.orchestration/reports/PM-first-execution-route-20261009-01/conditional-trial-activation-intent-r2.json';bytes=2972;sha256='1c89f47f10664e9b501b6deb56b52f7933f60ac84aa2dabf12a5e3275650e951'})
$FinalAdoptionPath = '.orchestration/reports/PM-first-execution-route-20261009-01/trial-final-adoption-receipt.json'
$TrialNonce = $null
$TrialClock = $null
$TrialProgressOpen = $false
$Ledger = $null

$TrialStage = 'HOST'
$ConsolePublished = $false
$primary = $null

function PublishTrialConsole([string]$token) {
    if ($script:ConsolePublished) { return }
    # Charge the one possible attempted publication even if its sink fails.
    $script:ConsolePublished = $true
    $allowed = @(
        'TRIAL_STAGE_HOST_NO_RETRY',
        'TRIAL_STAGE_INITIAL_GATE_NO_RETRY',
        'TRIAL_STAGE_MANIFEST_HASH_NO_RETRY',
        'TRIAL_STAGE_MANIFEST_JSON_NO_RETRY',
        'TRIAL_STAGE_BINDINGS_NO_RETRY',
        'TRIAL_STAGE_ADMISSION_NO_RETRY',
        'TRIAL_STAGE_EVIDENCE_SETUP_NO_RETRY',
        'TRIAL_STAGE_RESERVATION_NO_RETRY',
        'TRIAL_STAGE_PRESTART_NO_RETRY',
        'TRIAL_STAGE_START_INTENT_NO_RETRY',
        'TRIAL_STAGE_CAPTURE_NO_RETRY',
        'TRIAL_STAGE_FINALIZATION_NO_RETRY',
        'TRIAL_STAGE_UNKNOWN_NO_RETRY',
        'HOST_PREREQUISITE_UNSUPPORTED_NO_RETRY',
        'TRIAL_PRIMARY_TIMEOUT_NO_RETRY',
        'TRIAL_PRIMARY_LAUNCH_FAILURE_NO_RETRY',
        'TRIAL_PRIMARY_PRIVACY_NO_RETRY',
        'TRIAL_PRIMARY_PUBLICATION_NO_RETRY',
        'TRIAL_PRIMARY_RETAINED_NO_RETRY',
        'COMPLETE_EXACT_RESULT_CANDIDATE_PASS',
        'COMPLETE_EXACT_RESULT_CANDIDATE_FAIL',
        'INCOMPLETE_NO_RETRY',
        'PARTIAL_PUBLICATION_UNKNOWN_NO_RETRY',
        'RECEIPT_WITHHELD_CAP_UNKNOWN_NO_RETRY',
        'PUBLICATION_PARTIAL_UNKNOWN_NO_RETRY',
        'TRIAL_STATUS_WITHHELD_NO_RETRY')
    if ($token -cnotin $allowed) { $token = 'TRIAL_STATUS_WITHHELD_NO_RETRY' }
    # Fixed ASCII token + one LF; no encoder, ledger, raw exception or fallback.
    try { [Console]::Out.Write($token + "`n") } catch {}
}
function PublishTrialRejection($primaryCode) {
    $stageTokens = @{
        HOST='TRIAL_STAGE_HOST_NO_RETRY'
        INITIAL_GATE='TRIAL_STAGE_INITIAL_GATE_NO_RETRY'
        MANIFEST_HASH='TRIAL_STAGE_MANIFEST_HASH_NO_RETRY'
        MANIFEST_JSON='TRIAL_STAGE_MANIFEST_JSON_NO_RETRY'
        BINDINGS='TRIAL_STAGE_BINDINGS_NO_RETRY'
        ADMISSION='TRIAL_STAGE_ADMISSION_NO_RETRY'
        EVIDENCE_SETUP='TRIAL_STAGE_EVIDENCE_SETUP_NO_RETRY'
        RESERVATION='TRIAL_STAGE_RESERVATION_NO_RETRY'
        PRESTART='TRIAL_STAGE_PRESTART_NO_RETRY'
        START_INTENT='TRIAL_STAGE_START_INTENT_NO_RETRY'
        CAPTURE='TRIAL_STAGE_CAPTURE_NO_RETRY'
        FINALIZATION='TRIAL_STAGE_FINALIZATION_NO_RETRY'
        UNKNOWN='TRIAL_STAGE_UNKNOWN_NO_RETRY'
    }
    $token = 'TRIAL_STAGE_UNKNOWN_NO_RETRY'
    if ($stageTokens.ContainsKey($script:TrialStage)) {
        $token = $stageTokens[$script:TrialStage]
    }
    if ($null -ne $primaryCode) {
        # A prior primary wins over any later stage/publication failure.
        # This mapping never changes the stored primary or prints its raw value.
        switch -CaseSensitive ($primaryCode) {
            'HOST_PREREQUISITE_UNSUPPORTED' { $token='HOST_PREREQUISITE_UNSUPPORTED_NO_RETRY'; break }
            'TIMEOUT' { $token='TRIAL_PRIMARY_TIMEOUT_NO_RETRY'; break }
            'LAUNCH_FAILURE' { $token='TRIAL_PRIMARY_LAUNCH_FAILURE_NO_RETRY'; break }
            'DECODED_PRIVATE_PATH' { $token='TRIAL_PRIMARY_PRIVACY_NO_RETRY'; break }
            'DECODED_PRIVACY_ENCODING' { $token='TRIAL_PRIMARY_PRIVACY_NO_RETRY'; break }
            'DECODED_PRIVACY_BUDGET' { $token='TRIAL_PRIMARY_PRIVACY_NO_RETRY'; break }
            'PUBLICATION_PARTIAL_UNCONFIRMED' { $token='TRIAL_PRIMARY_PUBLICATION_NO_RETRY'; break }
            default { $token='TRIAL_PRIMARY_RETAINED_NO_RETRY' }
        }
    }
    PublishTrialConsole $token
}

function TrialCommand([string]$wrapperDigest, [string]$manifestDigest) {
    $path = 'C:/Dev/qa-visual-automation/.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-pure-fake-trial-20261009-01-r2'
    return ("& { Set-Location -LiteralPath 'C:/Dev/qa-visual-automation' -ErrorAction Stop; & '" + $path + "/wrapper.ps1' -ExplicitReviewedActivation -SealedWrapperSha256 '" +
            $wrapperDigest + "' -SealedManifestSha256 '" + $manifestDigest +
            "' -SealedIntegritySha256 (Get-FileHash -LiteralPath '" + $path +
            "/publication-integrity.json' -Algorithm SHA256).Hash.ToLowerInvariant() }")
}
function ShaForm($value) {
    return ($value -is [string] -and $value.Length -eq 64 -and $value -cmatch '^[a-f0-9]{64}$')
}
function TrialKnownStartup($manifest) {
    $pins = $manifest.trialAdmission.knownStartupPins
    Demand ($pins -is [array] -and $pins.Count -eq 3) 'TRIAL_KNOWN_SET'
    $roles = [Collections.Generic.Dictionary[string,object]]::new([StringComparer]::Ordinal)
    [long]$total = 0
    foreach ($pin in $pins) {
        ExactKeys $pin @('role','bytes','sha256') 'TRIAL_KNOWN_PIN'
        Demand ($pin.role -cin @('VENV_LAUNCHER','VENV_CONFIG','CONFIGURED_BASE') -and
                -not $roles.ContainsKey($pin.role) -and (BindingInteger $pin.bytes) -and
                $pin.bytes -gt 0 -and $pin.bytes -le 33554432 -and (ShaForm $pin.sha256)) 'TRIAL_KNOWN_PIN'
        $roles.Add($pin.role,$pin); $total += $pin.bytes
    }
    Demand ($total -le 33554432) 'TRIAL_KNOWN_CAP'
    Pin (RootFile '.venv/Scripts/python.exe') $roles['VENV_LAUNCHER']
    $config = RootFile '.venv/pyvenv.cfg'
    Pin $config $roles['VENV_CONFIG'] $true
    $raw = [IO.File]::ReadAllBytes($config)
    Demand ($raw.Length -eq $roles['VENV_CONFIG'].bytes -and
            [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($raw)).ToLowerInvariant() -ceq
            $roles['VENV_CONFIG'].sha256) 'TRIAL_KNOWN_PIN'
    Pin $config $roles['VENV_CONFIG'] $true
    $locators = @()
    foreach ($line in $StrictUTF8.GetString($raw).Split([char]10)) {
        $at = $line.IndexOf('=')
        if ($at -ge 0 -and $line.Substring(0,$at).Trim() -ceq 'executable') {
            $locators += $line.Substring($at+1).Trim()
        }
    }
    Demand ($locators.Count -eq 1 -and [IO.Path]::IsPathFullyQualified($locators[0])) 'TRIAL_BASE_LOCATOR'
    # No configured private locator/config is ever returned or logged.
    Pin $locators[0] $roles['CONFIGURED_BASE']
}
function TrialExternal([string]$relative, [int]$cap) {
    $path = RootFile $relative
    Demand ((Get-Item -LiteralPath $path).Length -gt 0 -and
            (Get-Item -LiteralPath $path).Length -le $cap) 'TRIAL_EXTERNAL_CAP'
    $before = (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant()
    $raw = [IO.File]::ReadAllBytes($path)
    $digest = [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($raw)).ToLowerInvariant()
    Demand ($raw.Length -le $cap -and $digest -ceq $before -and
            (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant() -ceq $before) 'TRIAL_EXTERNAL_DRIFT'
    Demand (-not ($raw.Length -ge 3 -and $raw[0] -eq 239 -and $raw[1] -eq 187 -and $raw[2] -eq 191)) 'TRIAL_EXTERNAL_UTF8'
    return @{data=(ReadJSON $raw);sha256=$digest;bytes=$raw.Length}
}
function ReadTrialAdmission($manifest, [bool]$requireReservation = $false) {
    $t = $manifest.trialAdmission
    ExactKeys $t @('mode','grantId','activationPin','reservationPath','knownStartupPins') 'TRIAL_KEYS'
    Demand ($t.mode -ceq $TrialMode -and $t.grantId -ceq $TrialGrant -and
            $StrictUTF8.GetByteCount($t.grantId) -le 128 -and
            (EqualValue $t.activationPin $ActivePins[4]) -and
            $t.reservationPath -ceq '.orchestration/reports/PM-pure-fake-trial-execution-20261009-01/attempt-reservation.json' -and
            $manifest.revision -ceq $TrialRevision -and $manifest.package -ceq '.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-pure-fake-trial-20261009-01-r2' -and
            $manifest.executionStatus -ceq 'CONDITIONAL_PURE_FAKE_ONE_SHOT') 'TRIAL_SCOPE'
    Demand ((EqualValue $manifest.currentAuthority $ActivePins) -and $manifest.authorityBytes -eq 33115) 'TRIAL_ACTIVE_AUTHORITY'
    $runtime = $manifest.runtime
    Demand ($runtime.status -ceq 'PARTIAL_KNOWN_STARTUP_TRANSITIVE_UNKNOWN' -and
            $runtime.transitiveClosureComplete -is [bool] -and $runtime.transitiveClosureComplete -eq $false -and
            $runtime.files.Count -eq 0 -and $runtime.modules.Count -eq 0 -and
            $null -eq $runtime.sysVersion -and $null -eq $runtime.sysPrefix -and
            $null -eq $runtime.sysBasePrefix -and $null -eq $runtime.powerShellVersion) 'TRIAL_UNKNOWN_NOT_VERIFIED'
    $intent = BindingJSON (RootFile $t.activationPin.path) $t.activationPin 4096
    $intentLimits = @{deadlineMs=30000;terminationRequestMax=1;evidenceBytes=1048576;
                      ordinaryBytes=1032192;terminalBytes=16384;stdoutIncludingLF=196608;stderrBytes=16384;receiptBytes=32768}
    Demand ($intent.schema -ceq 'pm-conditional-pure-fake-activation-intent/1' -and
            $intent.revision -ceq 'pure-fake-trial-admission-20261009-01' -and $intent.grantId -ceq $TrialGrant -and
            $intent.mode -ceq $TrialMode -and $intent.derivative -ceq $manifest.package -and
            $intent.evidencePath -ceq '.orchestration/reports/PM-pure-fake-trial-execution-20261009-01' -and $intent.reservationPath -ceq $t.reservationPath -and
            (BindingInteger $intent.maxAttempts) -and $intent.maxAttempts -eq 1 -and
            $intent.retryAllowed -is [bool] -and $intent.retryAllowed -eq $false -and
            $intent.agentExecutionAuthorized -is [bool] -and $intent.agentExecutionAuthorized -eq $false -and
            $intent.actualQ0Authorized -is [bool] -and $intent.actualQ0Authorized -eq $false -and
            (EqualValue $intent.knownStartupPins $t.knownStartupPins) -and
            (EqualValue $intent.limits $intentLimits)) 'TRIAL_INTENT'
    $expectedArgv = @('-I','-S','-B',($manifest.package+'/preflight.py'),'--sealed-manifest',
                      '<PM-adopted manifest SHA256>','--sealed-integrity','<PM-adopted integrity SHA256>')
    Demand ($intent.fixedLaunchTemplate.interpreterRef -ceq '.venv/Scripts/python.exe' -and
            (EqualValue $intent.fixedLaunchTemplate.argv $expectedArgv) -and
            $intent.fixedLaunchTemplate.arbitraryCommandAllowed -eq $false -and
            $intent.fixedLaunchTemplate.ordinaryPowerShellUserExecutionOnly -eq $true) 'TRIAL_ARGV'
    foreach ($entry in @(
        @('contractReviewAdoptionPin','ACCEPTED_CONDITIONAL_PURE_FAKE_TRIAL_CONTRACT_ONLY_WITH_BEHAVIOR_NOT_RUN'),
        @('changedConsumerReviewAdoptionPin','ACCEPTED_STATIC_CHANGED_CONSUMER_BINDING_ONLY_WITH_BEHAVIOR_NOT_RUN'))) {
        $pin = $intent[$entry[0]]
        $adoption = BindingJSON (RootFile $pin.path) $pin 32768
        Demand ($adoption.accepted_scope -ceq $entry[1] -and $adoption.findings.Count -eq 0 -and
                $adoption.current_command_activated -eq $false -and
                $adoption.actual_q0_authorized -eq $false) 'TRIAL_PREPARATION_ADOPTION'
    }
    Demand (EqualValue $intent.sourceIndexPin $manifest.sourcePreparation.sourceIndexPin) 'TRIAL_SOURCE_INDEX'
    Pin (RootFile $intent.sourceIndexPin.path) $intent.sourceIndexPin $true
    TrialKnownStartup $manifest
    Demand ($manifest.externalFinalAdoption.path -ceq $FinalAdoptionPath -and
            $manifest.externalFinalAdoption.maxBytes -eq 4096) 'TRIAL_FINAL_ADOPTION_SCOPE'
    $external = TrialExternal $FinalAdoptionPath 4096
    $final = $external.data
    $seals = @{wrapperSha256=$SealedWrapperSha256;manifestSha256=$SealedManifestSha256;integritySha256=$SealedIntegritySha256}
    Demand ($final.schema -ceq 'pm-conditional-pure-fake-final-adoption/1' -and
            $final.revision -ceq $TrialRevision -and
            $final.status -ceq 'ADOPTED_CONDITIONAL_ONE_SHOT_SOURCE_AND_EXACT_COMMAND' -and
            $final.grantId -ceq $TrialGrant -and $final.mode -ceq $TrialMode -and
            $final.derivative -ceq $manifest.package -and $final.intentSha256 -ceq $t.activationPin.sha256 -and
            (EqualValue $final.seals $seals) -and
            $final.fixedLaunch.userCommandActivated -is [bool] -and $final.fixedLaunch.userCommandActivated -eq $true -and
            $final.fixedLaunch.command -ceq (TrialCommand $SealedWrapperSha256 $SealedManifestSha256) -and
            $final.independentReview.verdict -ceq 'ACCEPTED_CONDITIONAL_TRIAL_SOURCE_AND_COMMAND_ONLY_WITH_BEHAVIOR_NOT_RUN' -and
            $final.independentReview.findings -is [array] -and
            $final.independentReview.findings.Count -eq 0 -and (BindingInteger $final.maxAttempts) -and $final.maxAttempts -eq 1 -and
            $final.retryAllowed -is [bool] -and $final.retryAllowed -eq $false -and
            $final.agentExecutionAuthorized -is [bool] -and $final.agentExecutionAuthorized -eq $false -and
            $final.actualQ0Authorized -is [bool] -and $final.actualQ0Authorized -eq $false -and
            $final.transitiveClosureComplete -is [bool] -and $final.transitiveClosureComplete -eq $false) 'TRIAL_FINAL_ADOPTION'
    [long]$pairBytes = 0
    foreach ($key in @('report','handoff')) {
        $pin = $final.independentReview[$key]
        Demand ((BindingInteger $pin.bytes) -and $pin.bytes -gt 0 -and $pin.bytes -le 32768 -and
                (ShaForm $pin.sha256)) 'TRIAL_REVIEW_PIN'
        $pairBytes += $pin.bytes
        Pin (RootFile $pin.path) $pin $true
    }
    Demand ($pairBytes -le 32768) 'TRIAL_REVIEW_PAIR_CAP'
    if ($requireReservation) {
        $reserved = TrialExternal $t.reservationPath 4096
        $r = $reserved.data
        Demand ($r.schema -ceq 'pure-fake-trial-reservation/1' -and $r.grantId -ceq $TrialGrant -and
                $r.mode -ceq $TrialMode -and (EqualValue $r.seals $seals) -and
                $r.adoptionSha256 -ceq $external.sha256 -and $r.nonce -ceq $TrialNonce -and
                $r.consumed -is [bool] -and $r.consumed -eq $true -and $r.maxAttempts -eq 1 -and
                $r.retryAllowed -is [bool] -and $r.retryAllowed -eq $false) 'TRIAL_RESERVATION'
    }
    return @{mode=$TrialMode;grantId=$TrialGrant;adoptionSha256=$external.sha256;
             knownStartupPins=$t.knownStartupPins;runtimeClosure='UNKNOWN';finalFixedLaunchActivated=$true}
}
function RecheckTrialPublication($manifest) {
    $wrapperPin = @($manifest.artifacts | Where-Object {$_.name -ceq 'wrapper.ps1'})[0]
    Pin (Join-Path $Package 'wrapper.ps1') @{bytes=$wrapperPin.bytes;sha256=$SealedWrapperSha256} $true
    Pin (Join-Path $Package 'wrapper-inputs.json') @{bytes=$manifest._wireBytes;sha256=$SealedManifestSha256} $true
    Pin (Join-Path $Package 'publication-integrity.json') @{bytes=$IntegrityBytes;sha256=$SealedIntegritySha256} $true
    foreach ($pin in $manifest.inputs) { Pin (RootFile $pin.path) $pin $true }
    foreach ($pin in $manifest.currentAuthority) { Pin (RootFile $pin.path) $pin $true }
    foreach ($pin in $manifest.artifacts) { Pin (Join-Path $Package $pin.name) $pin $true }
    $read = ReadTrialAdmission $manifest $true
    Demand (EqualValue $read $Admission) 'TRIAL_READER_DISAGREEMENT'
    $expected = ReadExpectedCaseBinding $manifest
    Demand (EqualValue $expected $expectation) 'BINDING_BOOTSTRAP_READER_MISMATCH'
}
function StringPrivacy([string]$value, $goldens, $budget) {
    $budget.characters += $value.Length
    Demand ($value.Length -le 196608 -and $budget.characters -le 262144) 'DECODED_PRIVACY_BUDGET'
    # JSON escapes have already been decoded. NFKC handles compatibility forms.
    # Inspect secondary literal Unicode markers before replacing separators.
    $normal = $value.Normalize([Text.NormalizationForm]::FormKC).ToLowerInvariant()
    $hadEncoding = $normal -match '%[0-9a-f]{2}|\\u[0-9a-f]{4}|&#(?:x[0-9a-f]+|[0-9]+);'
    # Reject secondary escaped encodings rather than accepting an encoded
    # synthetic prefix. No URI/file access or output of the rejected text.
    Demand (-not $hadEncoding) 'DECODED_PRIVACY_ENCODING'
    $normal = $normal.Replace('\','/')
    Demand ($normal -notmatch '[\u0000-\u001f\u007f-\u009f\u200b-\u200f\u202a-\u202e\u2060-\u2069]') 'DECODED_PRIVATE_PATH'
    $rawWindows = $value.Replace('\','/').ToLowerInvariant()
    $synthetic = $false
    foreach ($identity in $goldens.syntheticPathIdentities) {
        # These are exact FULL pinned identities from P01.subjects, not prefixes.
        if ($rawWindows -ceq $identity.Replace('\','/').ToLowerInvariant() -and
            $normal -ceq $identity.Replace('\','/').ToLowerInvariant()) { $synthetic = $true; break }
    }
    if ($synthetic) { return }
    $privateRoot = $Root.Replace('\','/').ToLowerInvariant()
    Demand (-not $normal.Contains($privateRoot)) 'DECODED_PRIVATE_PATH'
    Demand ($normal -notmatch '[a-z]:/|//[^ /]+/|/(?:home|users|root|private)(?:/|$)|traceback \(most recent call last\)') 'DECODED_PRIVATE_PATH'
}
function WalkPrivacy($value, $goldens, $budget, [int]$depth = 0) {
    $budget.nodes++
    Demand ($depth -le 100 -and $budget.nodes -le 65536) 'DECODED_PRIVACY_BUDGET'
    if ($value -is [Collections.IDictionary]) {
        foreach ($key in $value.Keys) {
            Demand ($key -is [string]) 'DECODED_PRIVACY_KEY'
            StringPrivacy $key $goldens $budget
            WalkPrivacy $value[$key] $goldens $budget ($depth + 1)
        }
    } elseif ($value -is [array]) {
        foreach ($item in $value) { WalkPrivacy $item $goldens $budget ($depth + 1) }
    } elseif ($value -is [string]) {
        StringPrivacy $value $goldens $budget
    }
}
function ReadBoundGoldens($manifest) {
    $pins = @($manifest.artifacts | Where-Object { $_.name -ceq 'retained-input-goldens.json' })
    Demand ($pins.Count -eq 1 -and $pins[0].bytes -le 131072) 'GOLDEN_PIN_REQUIRED'
    $path = Join-Path $Package 'retained-input-goldens.json'
    Pin $path $pins[0] $true
    $raw = [IO.File]::ReadAllBytes($path)
    Demand ($raw.Length -le 131072) 'GOLDEN_CAP'
    $goldens = ReadJSON $raw
    Demand ($goldens.schema -ceq 'management-retained-input-goldens/1' -and
            $goldens.revision -ceq 'management-wrapper-preparation-20261008-02' -and
            $goldens.canonicalRule.id -ceq 'FIXED_LITERAL_ASCII_INPUT_NO_BOM_NO_LF_INSERTION_ORDER') 'GOLDEN_SCHEMA'
    Demand ($goldens.retained -is [array] -and $goldens.retained.Count -eq 3 -and
            $goldens.scoped -is [array] -and $goldens.scoped.Count -eq 2) 'GOLDEN_COUNT'
    $ids = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    foreach ($row in $goldens.retained) {
        Demand ($row.caseId -is [string] -and $ids.Add($row.caseId) -and
                $row.canonicalText -is [string] -and $row.canonicalText.Length -le 65536 -and
                $row.canonicalText -notmatch '[^\x20-\x7e]') 'GOLDEN_CANONICAL_FORM'
        $bytes = $StrictUTF8.GetBytes($row.canonicalText)
        $digest = [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($bytes)).ToLowerInvariant()
        Demand ($bytes.Length -eq $row.canonicalUTF8Bytes -and $digest -ceq $row.canonicalSha256) 'GOLDEN_CANONICAL_PIN'
        $decoded = ReadJSON $bytes
        Demand (ExactJSON $decoded $row.expectedEnvelope) 'GOLDEN_CANONICAL_CONTENT'
    }
    foreach ($row in $goldens.scoped) {
        Demand ($row.caseId -is [string] -and $ids.Add($row.caseId)) 'GOLDEN_SCOPED_ID'
    }
    Demand (ExactJSON $goldens.syntheticPathIdentities @('C:\','C:\q0','C:\other','C:\q0\out.json')) 'GOLDEN_SYNTHETIC_IDENTITIES'
    return $goldens
}
function BoundObservation($observation, $row, $goldens) {
    $template = $goldens.observationTemplate
    ExactKeys $observation ([string[]]@($template.Keys)) 'RETAINED_OBSERVATION_SHAPE'
    $pins = [ordered]@{}
    foreach ($key in $row.expectedEnvelope.authority.Keys) { $pins[$key] = $row.expectedEnvelope.authority[$key] }
    $pins['inputEnvelopeSha256'] = $row.canonicalSha256
    $pins['implementationSha256'] = $null
    foreach ($key in $template.Keys) {
        if ($key -ceq 'pins') {
            Demand (ExactJSON $observation[$key] $pins) 'RETAINED_OBSERVATION_PINS'
        } elseif ($key -ceq 'operations') {
            Demand ($observation.operations -is [array] -and $observation.operations.Count -eq 1 -and
                    (ExactJSON $observation.operations[0] $row.expectedOperation)) 'RETAINED_OBSERVATION_OPERATION'
        } else {
            Demand (ExactJSON $observation[$key] $template[$key]) 'RETAINED_OBSERVATION_GOLDEN'
        }
    }
}
function BoundRetained($result, $goldens) {
    Demand ($result.retainedInvocations -is [array] -and $result.retainedInvocations.Count -eq 3 -and
            $result.scopedOperationInputs -is [array] -and $result.scopedOperationInputs.Count -eq 2) 'RETAINED_COUNT'
    $seen = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    for ($index=0; $index -lt 3; $index++) {
        $expected = $goldens.retained[$index]
        $retained = $result.retainedInvocations[$index]
        ExactKeys $retained @('inputEnvelope','inputEnvelopeSha256','observation') 'RETAINED_ROW_SHAPE'
        Demand ($seen.Add($expected.caseId) -and $expected.kind -cin
                @('OBSERVER_ARCH_RESULT','GUEST_EFFECTIVE_RESULT','MANAGEMENT_DOMAIN_RESULT')) 'RETAINED_ROW_ID'
        Demand (ExactJSON $retained.inputEnvelope $expected.expectedEnvelope) 'RETAINED_INPUT_MISMATCH'
        Demand ($retained.inputEnvelopeSha256 -is [string] -and
                $retained.inputEnvelopeSha256 -ceq $expected.canonicalSha256) 'RETAINED_DIGEST_MISMATCH'
        BoundObservation $retained.observation $expected $goldens
        Demand (@($result.caseResults.Keys) -ccontains $expected.caseId) 'RETAINED_CASE_MISSING'
        $case = $result.caseResults[$expected.caseId]
        # Expected is sealed independently; matching producer copies alone is insufficient.
        BoundObservation $case.expected $expected $goldens
        Demand (ExactJSON $case.actual $retained.observation) 'RETAINED_CASE_RESULT_BINDING'
    }
    $seen.Clear()
    foreach ($inputRow in $result.scopedOperationInputs) {
        ExactKeys $inputRow @('caseId','retainedInput','suppliedOperationResult') 'SCOPED_ROW_SHAPE'
        Demand ($inputRow.caseId -is [string] -and $seen.Add($inputRow.caseId)) 'SCOPED_ROW_ID'
        $matches = @($goldens.scoped | Where-Object { $_.caseId -ceq $inputRow.caseId })
        Demand ($matches.Count -eq 1) 'SCOPED_ROW_ID'
        $expected = $matches[0]
        Demand ((ExactJSON $inputRow.retainedInput $expected.retainedInput) -and
                (ExactJSON $inputRow.suppliedOperationResult $expected.suppliedOperationResult)) 'SCOPED_INPUT_MISMATCH'
        Demand (@($result.caseResults.Keys) -ccontains $expected.caseId) 'SCOPED_CASE_MISSING'
        $case = $result.caseResults[$expected.caseId]
        Demand (ExactJSON $case.expected $expected.expectedCaseResult) 'SCOPED_CASE_EXPECTED_GOLDEN'
        # Honest comparison regressions remain full FAIL evidence when the
        # independently supplied input, facts/provenance/errors/IDs are retained.
        ExactKeys $case.actual ([string[]]@($expected.expectedCaseResult.Keys)) 'SCOPED_CASE_RESULT_SHAPE'
        foreach ($key in $expected.expectedCaseResult.Keys) {
            if ($key -cne 'comparisons') {
                Demand (ExactJSON $case.actual[$key] $expected.expectedCaseResult[$key]) 'SCOPED_CASE_FACT_BINDING'
            }
        }
        Demand ($case.actual.comparisons -is [array] -and
                $case.actual.comparisons.Count -eq $expected.expectedCaseResult.comparisons.Count) 'SCOPED_COMPARISON_SHAPE'
        for ($index=0; $index -lt $case.actual.comparisons.Count; $index++) {
            $comparison = $case.actual.comparisons[$index]
            ExactKeys $comparison @('key','outcome') 'SCOPED_COMPARISON_SHAPE'
            Demand ($comparison.key -ceq $expected.expectedCaseResult.comparisons[$index].key -and
                    $comparison.outcome -is [string] -and
                    $comparison.outcome -cin @('MATCH','MISMATCH','UNESTABLISHED')) 'SCOPED_COMPARISON_BINDING'
        }
    }
}
function ValidateResult([byte[]]$raw, $manifest, [string]$digest, [int]$exitCode, $goldens, $expectation) {
    Demand ($raw.Length -gt 1 -and $raw.Length -le $StdoutCap) 'STDOUT_MISSING_OR_CAP'
    Demand ($raw[$raw.Length-1] -eq 10) 'STDOUT_FINAL_LF'
    for ($i=0; $i -lt $raw.Length-1; $i++) { Demand ($raw[$i] -ne 10 -and $raw[$i] -ne 13) 'STDOUT_NEWLINE' }
    try { $text = $StrictUTF8.GetString($raw) } catch { throw 'STDOUT_INVALID_UTF8' }
    # Privacy is enforced on strict-decoded values AND keys below.
    try { $result = ReadJSON $raw } catch { throw 'OUTPUT_JSON_INVALID' }
    WalkPrivacy $result $goldens @{nodes=0;characters=0}
    $keys = @('schema','scope','caseResults','summary','retainedInvocations','scopedOperationInputs',
              'sourcePins','staticInputCheck','realNativeStatus','realDispatch','realCancel','executionGo',
              'actualQ0','independentReview','sourceFixtureSha256')
    Demand ($result.Count -eq $keys.Count) 'RESULT_KEYS'
    foreach ($key in $keys) { Demand ($result.Contains($key)) 'RESULT_MISSING_FIELD' }
    Demand ($result.schema -ceq 'management-fake-results/1' -and $result.scope -ceq 'PURE_SAME_CODE_SYNTHETIC_ONLY') 'RESULT_SCHEMA'
    Demand ($result.realNativeStatus -ceq 'NOT_RUN' -and $result.realDispatch -eq 0 -and $result.realCancel -eq 0 -and
            $result.executionGo -is [bool] -and $result.executionGo -eq $false -and
            $result.actualQ0 -ceq 'NO_GO_NOT_RUN' -and $result.independentReview -ceq 'PENDING') 'NATIVE_GATE_DRIFT'
    # Reload the same sealed sidecar; no output or owner count defines expectation.
    $readerExpectation = ReadExpectedCaseBinding $manifest
    Demand (EqualValue $readerExpectation $expectation) 'BINDING_BOOTSTRAP_READER_MISMATCH'
    Demand ($result.caseResults -is [Collections.IDictionary] -and
            $result.caseResults.Count -eq $expectation.count) 'CASE_COUNT'
    $expectedIds = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    foreach ($cid in $expectation.ids) { Demand ($expectedIds.Add($cid)) 'BINDING_DUPLICATE_ID' }
    $observedIds = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    foreach ($cid in $result.caseResults.Keys) {
        Demand ($cid -is [string] -and $expectedIds.Contains($cid) -and $observedIds.Add($cid)) 'UNEXPECTED_CASE'
    }
    Demand ($observedIds.SetEquals($expectedIds)) 'MISSING_CASE'
    $failed = @()
    foreach ($cid in $expectation.ids) {
        Demand ($observedIds.Contains($cid)) 'MISSING_CASE'
        $case = $result.caseResults[$cid]
        ExactKeys $case @('caseId','actual','expected','status') 'CASE_SHAPE'
        Demand ($case.Count -eq 4 -and $case.caseId -ceq $cid -and
                $case.Contains('actual') -and $case.Contains('expected') -and $case.Contains('status')) 'CASE_SHAPE'
        if ($case.actual -is [Collections.IDictionary] -and $case.actual.Contains('exception')) { throw 'CASE_EXCEPTION_WITHHELD' }
        $matches = EqualValue $case.expected $case.actual
        Demand ($case.status -ceq $(if ($matches) {'PASS'} else {'FAIL'})) 'CASE_STATUS_FORGED'
        if (-not $matches) { $failed += $cid }
    }
    Demand ($result.summary.Count -eq 4 -and $result.summary.total -eq $result.caseResults.Count -and
            $result.summary.failed -eq $failed.Count -and
            $result.summary.passed -eq ($result.caseResults.Count-$failed.Count)) 'SUMMARY_MISMATCH'
    Demand (EqualValue (@($result.summary.failedIds | Sort-Object)) (@($failed | Sort-Object))) 'FAILED_IDS'
    Demand ($exitCode -eq $(if ($failed.Count -gt 0) {1} else {0})) 'EXIT_RESULT_MISMATCH'
    BoundRetained $result $goldens
    Demand ($result.sourcePins.Count -eq 20) 'SOURCE_PIN_COUNT'
    $expectedSources = @('shared.py','validation.py','ledger.py','control.py','core.py','observation.py','fixtures.py',
                         'test_validation.py','test_ledger.py','test_control.py','test_core.py','test_observation.py',
                         'run_fake.py','interfaces.md','contract-fixtures.json','README.md','wrapper.ps1','preflight.py','wrapper-inputs.json','retained-input-goldens.json')
    $sourceNames = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    foreach ($pin in $result.sourcePins) {
        Demand ($pin.path -cin $expectedSources -and $sourceNames.Add($pin.path)) 'SOURCE_PIN_DUPLICATE_OR_UNEXPECTED'
        if ($pin.path -ceq 'wrapper-inputs.json') {
            Demand ($pin.bytes -eq $manifest._wireBytes -and $pin.sha256 -ceq $digest) 'RESULT_MANIFEST_PIN'
        } else {
            $bound = @($manifest.artifacts | Where-Object { $_.name -ceq $pin.path })
            Demand ($bound.Count -eq 1 -and $pin.bytes -eq $bound[0].bytes -and $pin.sha256 -ceq $bound[0].sha256) 'RESULT_SOURCE_PIN'
        }
    }
    $check = $result.staticInputCheck
    Demand ($check.status -ceq 'PASS_RECHECK_AFTER_PREIMPORT' -and $check.historicalFiles -eq 59 -and
            $check.files -eq 60 -and $check.inputBytes -eq 1021613 -and $check.manifestBytes -eq $manifest._wireBytes -and
            $check.packetBytes -eq (1021613+$manifest._wireBytes) -and $check.manifestSha256 -ceq $digest -and
            $check.preImportBinding -ceq 'SEQUENTIAL_NOT_ATOMIC' -and $check.strictUTF8 -eq $true -and
            $check.sequentialReadConsistency -eq $true -and (EqualValue $check.policyMapping $manifest.policyMapping)) 'RESULT_BINDING'
    $fixture = @($manifest.artifacts | Where-Object { $_.name -ceq 'contract-fixtures.json' })
    Demand ($result.sourceFixtureSha256 -ceq $fixture[0].sha256) 'RESULT_FIXTURE_PIN'
    return $result
}
function NewCapture($stream, [int]$cap) {
    return @{ stream=$stream; cap=$cap; memory=[IO.MemoryStream]::new(); buffer=[byte[]]::new(4096);
              task=$null; eof=$false; overflow=$false }
}
function StepCapture($capture, $token) {
    if ($capture.eof -or $capture.overflow) { return }
    if ($null -eq $capture.task) {
        $remaining = $capture.cap + 1 - [int]$capture.memory.Length
        $capture.task = $capture.stream.ReadAsync($capture.buffer,0,[Math]::Min(4096,$remaining),$token)
    }
    if ($capture.task.IsCompleted) {
        $count = $capture.task.GetAwaiter().GetResult() # only after IsCompleted
        $capture.task = $null
        if ($count -eq 0) { $capture.eof = $true; return }
        $capture.memory.Write($capture.buffer,0,$count)
        if ($capture.memory.Length -gt $capture.cap) { $capture.overflow = $true }
    }
}

function NewEvidenceLedger {
    $entries = [ordered]@{}
    foreach ($spec in @(
        @('stdout-capture',196609,'N'),@('stderr-capture',16385,'N'),
        @('stdout.json',196608,'N'),@('stderr.utf8',1024,'N'),
        @('attempt-reservation.json',4096,'N'),@('prestart-receipt.json',4096,'N'),
        @('console-status',128,'N'),@('receipt.json',16384,'R'))) {
        $entries[$spec[0]] = @{allocation=[long]$spec[1];domain=$spec[2];charged=0L;state='UNUSED'}
    }
    return @{B=1048576;N=1032192;R=16384;ordinaryAllocated=418946L;terminalAllocated=16384L;
             totalAllocated=435330L;partialReuseAllowed=$false;entries=$entries}
}
function ChargeEvidence([string]$name, [long]$bytes, [bool]$uncertain = $false) {
    Demand ($Ledger.entries.Contains($name)) 'EVIDENCE_LEAF'
    $entry = $Ledger.entries[$name]
    Demand ($bytes -ge 0 -and $bytes -le $entry.allocation) 'EVIDENCE_CHARGE_CAP'
    $charged = if ($uncertain) {$entry.allocation} else {$bytes}
    # Never shrink/reuse partial or uncertain charges.
    $entry.charged = [Math]::Max([long]$entry.charged,[long]$charged)
    $entry.state = if ($uncertain) {'UNCERTAIN_FULL_ALLOCATION_CHARGED'} else {'CHARGED_NO_REUSE'}
    Demand ($Ledger.ordinaryAllocated -le $Ledger.N -and $Ledger.terminalAllocated -le $Ledger.R -and
            $Ledger.totalAllocated -le $Ledger.B) 'EVIDENCE_ALLOCATION_CAP'
}
function WriteNewBounded([string]$name, [byte[]]$bytes, [int]$cap) {
    Demand ($bytes.Length -le $cap -and $Ledger.entries.Contains($name)) 'PUBLICATION_CAP'
    Plain $Evidence $true
    Demand ($name -cin @('stdout.json','stderr.utf8','receipt.json','prestart-receipt.json')) 'PUBLICATION_LEAF'
    $path = Join-Path $Evidence $name
    # Charge before CREATE_NEW. On any uncertainty retain the full allocation.
    ChargeEvidence $name $bytes.Length
    try {
        $file = [IO.FileStream]::new($path,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None,
                                     4096,([IO.FileOptions]::Asynchronous -bor [IO.FileOptions]::WriteThrough))
        $task = $file.WriteAsync($bytes,0,$bytes.Length)
        if (-not $task.Wait(1000)) { throw 'PUBLICATION_WRITE_UNCONFIRMED' }
        [void]$task.GetAwaiter().GetResult()
        $close = $file.DisposeAsync().AsTask()
        if (-not $close.Wait(1000)) { throw 'PUBLICATION_CLOSE_UNCONFIRMED' }
        [void]$close.GetAwaiter().GetResult()
    } catch {
        ChargeEvidence $name $bytes.Length $true
        throw 'PUBLICATION_PARTIAL_UNCONFIRMED'
    }
}
function ReserveTrial([byte[]]$raw) {
    Demand ($raw.Length -le 4096) 'RESERVATION_CAP'
    ChargeEvidence 'attempt-reservation.json' $raw.Length
    $script:ReservationState = 'CREATION_REQUESTED_USABILITY_UNKNOWN'
    try {
        $path = Join-Path $Evidence 'attempt-reservation.json'
        Plain $Evidence $true
        $file = [IO.FileStream]::new($path,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None,
                                     4096,([IO.FileOptions]::Asynchronous -bor [IO.FileOptions]::WriteThrough))
        $script:ReservationState = 'CONSUMED_EXCLUSIVE_CREATOR'
        $script:ReservationConsumed = $true
        $task = $file.WriteAsync($raw,0,$raw.Length)
        if (-not $task.Wait(1000)) { throw 'RESERVATION_WRITE_UNCONFIRMED' }
        [void]$task.GetAwaiter().GetResult()
        $close = $file.DisposeAsync().AsTask()
        if (-not $close.Wait(1000)) { throw 'RESERVATION_CLOSE_UNCONFIRMED' }
        [void]$close.GetAwaiter().GetResult()
        $script:ReservationCreated = $true
    } catch {
        ChargeEvidence 'attempt-reservation.json' $raw.Length $true
        if ($script:ReservationConsumed -ne $true) { $script:ReservationConsumed = $null }
        $script:ReservationState = 'BLOCKED_OR_UNKNOWN_NO_START_NO_RETRY'
        throw 'RESERVATION_UNCONFIRMED'
    }
}
function FinishTrial($primary, [bool]$complete, $result, $out, $err, $process,
                     [bool]$directExit, $exitCode, [bool]$cancelRequested, $cancelError,
                     [string]$ownership) {
    $TrialProgressOpen = $false
    foreach ($capture in @($out,$err)) {
        if ($null -ne $capture) {
            ChargeEvidence $capture.ledgerLeaf $capture.memory.Length (-not $capture.eof)
        }
    }
    # Include the final receipt's entire terminal allocation before encoding itself.
    ChargeEvidence 'receipt.json' 16384 $true
    ChargeEvidence 'console-status' 128
    $outcome = if ($complete) {
        if ($exitCode -eq 0) {'COMPLETE_EXACT_RESULT_CANDIDATE_PASS'} else {'COMPLETE_EXACT_RESULT_CANDIDATE_FAIL'}
    } else {'INCOMPLETE_NO_RETRY'}
    $receipt = [ordered]@{
        schema='pure-fake-trial-receipt/1';mode=$TrialMode;grantId=$TrialGrant;
        seals=@{wrapperSha256=$SealedWrapperSha256;manifestSha256=$SealedManifestSha256;integritySha256=$SealedIntegritySha256};
        activationIntentSha256=$AdmissionIntentHash;finalAdoptionSha256=$AdmissionHash;
        reservationPath='.orchestration/reports/PM-pure-fake-trial-execution-20261009-01/attempt-reservation.json';
        reservationState=$ReservationState;reservationNonce=$TrialNonce;reservationCreated=$ReservationCreated;
        attemptConsumed=$ReservationConsumed;attemptUsability=$(if ($ReservationConsumed -eq $true) {'CONSUMED'} elseif ($null -eq $ReservationConsumed) {'BLOCKED_OR_UNKNOWN'} else {'NOT_RESERVED'});
        startCalls=$StartCalls;childStartObserved=$ChildStartObserved;startOutcome=$StartOutcome;
        maxAttempts=1;retryAllowed=$false;primaryError=$primary;publicationError=$null;secondaryError=$null;outcome=$outcome;
        result=$(if ($complete) {'EXACT_PRIVACY_SAFE_COMPLETE_CANDIDATE_PENDING_REVIEW'} else {'WITHHELD_OR_UNESTABLISHED'});
        captureComplete=$complete;expectedStaticIDs=828;actualCaseCount=$(if ($null -eq $result) {$null} else {$result.caseResults.Count});
        casePassed=$(if ($null -eq $result) {$null} else {$result.summary.passed});
        caseFailed=$(if ($null -eq $result) {$null} else {$result.summary.failed});
        exitCode=$exitCode;directChildExitObserved=$directExit;fullStop='UNKNOWN';resources='UNKNOWN';
        lifetime=$(if ($directExit) {'DIRECT_CHILD_EXIT_ONLY_FULL_STOP_UNKNOWN'} else {'UNKNOWN_STOP_UNCONFIRMED'});
        ownership=$ownership;terminationRequests=[int]$cancelRequested;terminationError=$cancelError;
        runtimeTransitiveClosure='UNKNOWN';transitiveClosureComplete=$false;controllerLoaderIdentity='UNKNOWN';
        elapsedObservedMs=$(if ($null -eq $TrialClock) {$null} else {$TrialClock.ElapsedMilliseconds});
        clockOrigin='CONTROLLER_BEFORE_SINGLE_START_CALL_CONSERVATIVE_NOT_PHYSICAL_START_PROOF';
        startReturnObservedMs=$StartReturnMs;deadlineMs=30000;deadlineGuarantee='UNKNOWN_CONFIGURED_TARGET_ONLY';
        stdoutCapturedBytes=$(if ($null -eq $out) {$null} else {$out.memory.Length});
        stderrCapturedBytes=$(if ($null -eq $err) {$null} else {$err.memory.Length});
        stdoutOverflow=$(if ($null -eq $out) {$null} else {$out.overflow});
        stderrOverflow=$(if ($null -eq $err) {$null} else {$err.overflow});
        stdoutPrefixSha256=$(if ($null -eq $out) {$null} else {[Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($out.memory.ToArray())).ToLowerInvariant()});
        stderrPrefixSha256=$(if ($null -eq $err) {$null} else {[Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($err.memory.ToArray())).ToLowerInvariant()});
        evidenceLedger=$Ledger;receiptCap=32768;terminalReceiptCap=16384;publication='CREATE_NEW_CANDIDATE_NO_ATOMIC_COMPLETENESS_PROOF';
        actualQ0='NO_GO_NOT_RUN';realNativeStatus='NOT_RUN';executionGo=$false;independentActualEvidenceReview='PENDING';
        actualPhaseAcceptance=$false
    }
    $notice = $StrictUTF8.GetBytes("STDERR_WITHHELD_OR_EMPTY; see bounded receipt counts`n")
    try {
        if ($complete) { WriteNewBounded 'stdout.json' $stdout 196608 }
        WriteNewBounded 'stderr.utf8' $notice 1024
        # Capture any uncertain side-publication charges in the final receipt.
    } catch {
        $outcome = 'PARTIAL_PUBLICATION_UNKNOWN_NO_RETRY'
        $receipt.outcome = $outcome
        $receipt.publicationError = 'PUBLICATION_PARTIAL_UNCONFIRMED'
        if ($null -eq $receipt.primaryError) {
            # Publication is the first observed failure only when no primary exists.
            $receipt.primaryError = 'PUBLICATION_PARTIAL_UNCONFIRMED'
        } else {
            # One bounded fixed marker; never replace the trusted first failure.
            $receipt.secondaryError = 'PUBLICATION_PARTIAL_UNCONFIRMED'
        }
        $receipt.result = 'PARTIAL_PUBLICATION_UNKNOWN_NO_RETRY'
    }
    $receipt.evidenceLedger = $Ledger
    try {
        $raw = $StrictUTF8.GetBytes((ConvertTo-Json -InputObject $receipt -Depth 16 -Compress) + "`n")
    } catch {
        # Retain receipt-local first primary; no encoding/IO fallback.
        try { PublishTrialRejection $receipt.primaryError } catch {}
        return
    }
    if ($raw.Length -gt 16384 -or $raw.Length -gt 32768) {
        if ($null -ne $receipt.primaryError) { PublishTrialRejection $receipt.primaryError }
        else { PublishTrialConsole 'RECEIPT_WITHHELD_CAP_UNKNOWN_NO_RETRY' }
        return
    }
    try { WriteNewBounded 'receipt.json' $raw 16384 }
    catch {
        if ($null -ne $receipt.primaryError) { PublishTrialRejection $receipt.primaryError }
        else { PublishTrialConsole 'PUBLICATION_PARTIAL_UNKNOWN_NO_RETRY' }
        return
    }
    if ($null -ne $receipt.primaryError) { PublishTrialRejection $receipt.primaryError }
    else { PublishTrialConsole $outcome }
}
try {
# Baseline-compatible prerequisite check; passing is not runtime attestation.
if (-not ($PSVersionTable.ContainsKey('PSEdition') -and
          $PSVersionTable.PSEdition -ceq 'Core' -and
          $PSVersionTable.PSVersion -ge [version]'7.5')) {
    $primary = 'HOST_PREREQUISITE_UNSUPPORTED'
    PublishTrialRejection $primary
    return
}
$Ledger = NewEvidenceLedger
$ReservationCreated = $false; $ReservationConsumed = $false
$ReservationState = 'NOT_REQUESTED'; $StartCalls = 0; $ChildStartObserved = $false
$StartOutcome = 'NOT_RUN'; $StartReturnMs = $null
# Every default invocation stops before reads of runtime, process launch or writes.
$TrialStage = 'INITIAL_GATE'
Demand $ExplicitReviewedActivation 'EXPLICIT_ACTIVATION_REQUIRED'
Demand ($SealedManifestSha256 -cmatch '^[a-f0-9]{64}$' -and
        $SealedWrapperSha256 -cmatch '^[a-f0-9]{64}$' -and
        $SealedIntegritySha256 -cmatch '^[a-f0-9]{64}$') 'EXTERNAL_SEALS_REQUIRED'
Demand ((Get-FileHash -LiteralPath $PSCommandPath).Hash.ToLowerInvariant() -ceq $SealedWrapperSha256) 'WRAPPER_SEAL'
Demand ((Get-Location).Path -ceq $Root) 'WRONG_CWD'
Plain $Root $true; Plain $Package $true
Demand ([IO.Path]::GetFullPath($PSCommandPath) -ceq (Join-Path $Package 'wrapper.ps1')) 'WRAPPER_PATH'
$manifestPath = Join-Path $Package 'wrapper-inputs.json'
Plain $manifestPath
$TrialStage = 'MANIFEST_HASH'
$manifestRaw = [IO.File]::ReadAllBytes($manifestPath)
Demand ($manifestRaw.Length -le 27000 -and
        [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($manifestRaw)).ToLowerInvariant() -ceq $SealedManifestSha256 -and
        (Get-FileHash -LiteralPath $manifestPath).Hash.ToLowerInvariant() -ceq $SealedManifestSha256) 'MANIFEST_SEAL'
$TrialStage = 'MANIFEST_JSON'
$manifest = ReadJSON $manifestRaw
Demand ($manifest.schema -ceq 'management-wrapper-inputs/1' -and $manifest.revision -ceq 'pure-fake-trial-admission-20261009-01-r2') 'MANIFEST_SCOPE'
Demand ($manifest.executionStatus -ceq 'CONDITIONAL_PURE_FAKE_ONE_SHOT') 'STATIC_PREPARATION_ONLY'
# External PM exact-command activation is required; flags alone deny.
# The original legacy preparation branch remains immutable and closed.
Demand ($manifest.completeness.status -ceq 'UNVERIFIED' -and $manifest.completeness.caseIds -is [array] -and $manifest.completeness.caseIds.Count -eq 0) 'ACTUAL_PLACEHOLDER_DRIFT'
$TrialStage = 'BINDINGS'
$seen = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
$inputBytes = 0
foreach ($pin in $manifest.inputs) {
    Demand ($seen.Add($pin.path)) 'INPUT_DUPLICATE'
    Pin (RootFile $pin.path) $pin $true
    $inputBytes += $pin.bytes
}
Demand ($manifest.inputs.Count -eq 60 -and $manifest.historicalInputCount -eq 59 -and $inputBytes -eq 1021613 -and
        ($inputBytes+$manifestRaw.Length) -le 1048576) 'INPUT_PACKET_CAP'
Demand ($manifest.currentAuthority.Count -eq 5 -and $manifest.authorityPacketStatus -ceq 'PM_ACCEPTED_SEPARATE_PACKET') 'AUTHORITY_PACKET_UNAPPROVED'
$authorityBytes = 0
$authorityPaths = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
foreach ($pin in $manifest.currentAuthority) {
    Demand ($authorityPaths.Add($pin.path)) 'AUTHORITY_DUPLICATE'
    Pin (RootFile $pin.path) $pin $true
    $authorityBytes += $pin.bytes
}
Demand ($authorityBytes -eq 33115 -and ($authorityBytes+$manifestRaw.Length) -le 65536) 'AUTHORITY_PACKET_CAP'
$leaves = @('shared.py','validation.py','ledger.py','control.py','core.py','observation.py','fixtures.py',
            'test_validation.py','test_ledger.py','test_control.py','test_core.py','test_observation.py','run_fake.py',
            'contract-fixtures.json','interfaces.md','preflight.py','wrapper.ps1','README.md','static-cases.json','coverage.json','retained-input-goldens.json','expected-case-inventory.json')
Demand ($manifest.artifacts.Count -eq 22) 'ARTIFACT_COUNT'
$actualLeaves = @(Get-ChildItem -LiteralPath $Package -Force | ForEach-Object { $_.Name })
Demand (EqualValue (@($actualLeaves | Sort-Object)) (@(($leaves + @('wrapper-inputs.json','publication-integrity.json')) | Sort-Object))) 'PACKAGE_EXTRA'
$seen.Clear()
foreach ($pin in $manifest.artifacts) {
    Demand ($pin.name -cin $leaves -and $seen.Add($pin.name)) 'ARTIFACT_UNEXPECTED'
    Pin (Join-Path $Package $pin.name) $pin $true
}
$integrityPath = Join-Path $Package 'publication-integrity.json'
Plain $integrityPath
$integrityRaw = [IO.File]::ReadAllBytes($integrityPath)
Demand ($integrityRaw.Length -le 65536 -and
        [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($integrityRaw)).ToLowerInvariant() -ceq $SealedIntegritySha256 -and
        (Get-FileHash -LiteralPath $integrityPath).Hash.ToLowerInvariant() -ceq $SealedIntegritySha256) 'INTEGRITY_SEAL'
$integrity = ReadJSON $integrityRaw
$IntegrityBytes = $integrityRaw.Length
$pairPaths = @('.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-pure-fake-trial-20261009-01-r2.md',
               '.orchestration/handoffs/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-pure-fake-trial-20261009-01-r2.md')
$expectedPaths = @($leaves + @('wrapper-inputs.json') | ForEach-Object {
    '.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-pure-fake-trial-20261009-01-r2/' + $_
}) + $pairPaths
Demand ($integrity.outputs.Count -eq 25 -and
        (EqualValue (@($integrity.outputs.path | Sort-Object)) (@($expectedPaths | Sort-Object)))) 'INTEGRITY_OUTPUT_SET'
$packagePairBytes = $integrityRaw.Length; $pairBytes = 0
foreach ($pin in $integrity.outputs) {
    Pin (RootFile $pin.path) $pin $true
    $packagePairBytes += $pin.bytes
    if ($pin.path -cin $pairPaths) { $pairBytes += $pin.bytes }
}
Demand ($pairBytes -le 32768 -and $packagePairBytes -le 1048576) 'PACKAGE_PAIR_CAP'
$expectation = ReadExpectedCaseBinding $manifest
$goldens = ReadBoundGoldens $manifest

$TrialStage = 'ADMISSION'
$Admission = ReadTrialAdmission $manifest
$AdmissionHash = $Admission.adoptionSha256
$AdmissionIntentHash = $manifest.trialAdmission.activationPin.sha256
Demand ($manifest.runtime.interpreter -ceq (Join-Path $Root '.venv\Scripts\python.exe')) 'RUNTIME_INTERPRETER'
$TrialStage = 'EVIDENCE_SETUP'
if (Test-Path -LiteralPath $Evidence) {
    $ReservationState = 'EXISTING_EVIDENCE_BLOCKED_OR_UNKNOWN'
    $ReservationConsumed = $null
    throw 'EVIDENCE_PREEXISTS_NO_START_NO_RETRY'
}
Plain (Split-Path -Parent $Evidence) $true
New-Item -ItemType Directory -Path $Evidence -ErrorAction Stop | Out-Null
Plain $Evidence $true
Demand (@(Get-ChildItem -LiteralPath $Evidence -Force).Count -eq 0) 'EVIDENCE_NOT_EMPTY'
$manifest._wireBytes = $manifestRaw.Length
$TrialClock = [Diagnostics.Stopwatch]::new()
$primary = $null; $cancelError = $null; $cancelRequested = $false
$directExit = $false; $ownership = 'UNVERIFIED'; $exitCode = $null
$out = $null; $err = $null; $complete = $false; $result = $null; $stdout = $null
$process = $null; $tokens = $null
$TrialStage = 'RESERVATION'
try {
    $TrialNonce = [Guid]::NewGuid().ToString('N')
    $seals = @{wrapperSha256=$SealedWrapperSha256;manifestSha256=$SealedManifestSha256;integritySha256=$SealedIntegritySha256}
    $reservation = [ordered]@{schema='pure-fake-trial-reservation/1';mode=$TrialMode;grantId=$TrialGrant;
        seals=$seals;adoptionSha256=$AdmissionHash;nonce=$TrialNonce;consumed=$true;maxAttempts=1;retryAllowed=$false}
    $reservationRaw = $StrictUTF8.GetBytes((ConvertTo-Json -InputObject $reservation -Depth 8 -Compress)+"`n")
    ReserveTrial $reservationRaw
$TrialStage = 'PRESTART'
    $prestart = [ordered]@{schema='pure-fake-trial-prestart/1';mode=$TrialMode;grantId=$TrialGrant;
        seals=$seals;adoptionSha256=$AdmissionHash;reservationNonce=$TrialNonce;
        attemptConsumed=$true;startCalls=0;actual=$null;behavior='NOT_RUN';
        expectedStaticIDs=828;transitiveClosure='UNKNOWN';transitiveClosureComplete=$false;
        controllerLoaderIdentity='UNKNOWN';sourcePrecheck='PASSED_SAVED_IDENTITY_ONLY';retryAllowed=$false}
    $prestartRaw = $StrictUTF8.GetBytes((ConvertTo-Json -InputObject $prestart -Depth 8 -Compress)+"`n")
    WriteNewBounded 'prestart-receipt.json' $prestartRaw 4096
    RecheckTrialPublication $manifest
$TrialStage = 'START_INTENT'
    $info = [Diagnostics.ProcessStartInfo]::new()
    $info.FileName = Join-Path $Root '.venv\Scripts\python.exe'
    $info.WorkingDirectory = $Root
    $info.UseShellExecute = $false; $info.CreateNoWindow = $true
    $info.RedirectStandardOutput = $true; $info.RedirectStandardError = $true
    $info.RedirectStandardInput = $true
    foreach ($arg in @('-I','-S','-B',(Join-Path $Package 'preflight.py'),'--sealed-manifest',$SealedManifestSha256,'--sealed-integrity',$SealedIntegritySha256)) {
        [void]$info.ArgumentList.Add($arg)
    }
    $info.Environment.Remove('PYTHONPATH') | Out-Null
    $info.Environment.Remove('PYTHONHOME') | Out-Null
    $info.Environment['QA_TRIAL_RESERVATION_NONCE'] = $TrialNonce
    $info.Environment['QA_TRIAL_ADOPTION_SHA256'] = $AdmissionHash
    $process = [Diagnostics.Process]::new(); $process.StartInfo = $info
    $tokens = [Threading.CancellationTokenSource]::new()
    Demand ($ReservationCreated -and $ReservationConsumed -eq $true -and $StartCalls -eq 0) 'RESERVATION_CREATOR_REQUIRED'
    # Exactly one Start call. Start-call uncertainty never restores the reservation.
    $TrialClock.Start(); $TrialProgressOpen = $true
    $StartCalls = 1; $StartOutcome = 'CALL_REQUESTED_USABILITY_UNKNOWN'
    Demand ($process.Start()) 'LAUNCH_FAILURE'
    $ChildStartObserved = $true; $StartOutcome = 'START_RETURNED_TRUE'; $StartReturnMs = $TrialClock.ElapsedMilliseconds
    $ownedId = $process.Id; $ownedHandle = $process.Handle
    $ownedStart = $process.StartTime.ToUniversalTime().Ticks
    Demand ($ownedHandle -ne [IntPtr]::Zero -and $ownedId -gt 0) 'OWNERSHIP_UNVERIFIED'
    $ownership = 'OWN_PROCESS_OBJECT_HANDLE_AND_STARTTIME'
    $process.StandardInput.Close()
$TrialStage = 'CAPTURE'
    $out = NewCapture $process.StandardOutput.BaseStream 196608; $out.ledgerLeaf = 'stdout-capture'
    $err = NewCapture $process.StandardError.BaseStream 16384; $err.ledgerLeaf = 'stderr-capture'
    while ($true) {
        if ($TrialClock.ElapsedMilliseconds -ge 30000) { $primary = 'TIMEOUT'; break }
        StepCapture $out $tokens.Token
        StepCapture $err $tokens.Token
        ChargeEvidence 'stdout-capture' $out.memory.Length
        ChargeEvidence 'stderr-capture' $err.memory.Length
        if ($out.overflow -or $err.overflow) {
            $primary = if ($out.overflow) {'STDOUT_OVERFLOW'} else {'STDERR_OVERFLOW'}
            break
        }
        $directExit = $process.HasExited
        if ($directExit -and $out.eof -and $err.eof) {
            $exitCode = $process.ExitCode
            $stdout = $out.memory.ToArray(); $stderr = $err.memory.ToArray()
            try { [void]$StrictUTF8.GetString($stderr) } catch { throw 'STDERR_INVALID_UTF8' }
            $stderrLines = 0
            foreach ($byte in $stderr) {
                if ($byte -eq 13) { throw 'STDERR_NEWLINE_CAP' }
                if ($byte -eq 10) { $stderrLines++ }
            }
            if ($stderrLines -gt 64) { throw 'STDERR_NEWLINE_CAP' }
            if ($stderr.Length -gt 0) { throw 'STDERR_NONEMPTY' }
            Demand ($exitCode -cin @(0,1)) 'PROCESS_EXIT_ERROR'
            RecheckTrialPublication $manifest
            $result = ValidateResult $stdout $manifest $SealedManifestSha256 $exitCode $goldens $expectation
            Demand ($TrialClock.ElapsedMilliseconds -lt 30000) 'TIMEOUT'
            $complete = $true
            break
        }
        [Threading.Thread]::Sleep(5)
    }
} catch {
    $allowed = @('TIMEOUT','LAUNCH_FAILURE','OWNERSHIP_UNVERIFIED','STDERR_NONEMPTY','PROCESS_EXIT_ERROR',
        'STDOUT_MISSING_OR_CAP','STDOUT_FINAL_LF','STDOUT_NEWLINE','CASE_EXCEPTION_WITHHELD','MISSING_CASE','CASE_COUNT',
        'SUMMARY_MISMATCH','STDOUT_INVALID_UTF8','STDERR_INVALID_UTF8','STDERR_NEWLINE_CAP','OUTPUT_JSON_INVALID',
        'DECODED_PRIVATE_PATH','DECODED_PRIVACY_ENCODING','DECODED_PRIVACY_BUDGET','UNEXPECTED_CASE',
        'BINDING_BOOTSTRAP_READER_MISMATCH','TRIAL_READER_DISAGREEMENT','TRIAL_KNOWN_PIN',
        'TRIAL_FINAL_ADOPTION','TRIAL_RESERVATION','RESERVATION_UNCONFIRMED','PUBLICATION_PARTIAL_UNCONFIRMED')
    $primary = if ($_.Exception.Message -cin $allowed) {$_.Exception.Message} else {'TRIAL_REJECTED_OR_START_UNCONFIRMED'}
}
$TrialStage = 'FINALIZATION'
$TrialProgressOpen = $false
if (-not $complete -and $StartCalls -eq 1) {
    $observationEnd = $TrialClock.ElapsedMilliseconds + 5000
    try {
        if ($ownership -ceq 'OWN_PROCESS_OBJECT_HANDLE_AND_STARTTIME' -and
            $process.Id -eq $ownedId -and $process.Handle -eq $ownedHandle -and
            $process.StartTime.ToUniversalTime().Ticks -eq $ownedStart -and -not $process.HasExited) {
            $cancelRequested = $true
            $process.Kill() # one retained-object request; no PID/name/tree/shared-service lookup
        } elseif ($ownership -cne 'OWN_PROCESS_OBJECT_HANDLE_AND_STARTTIME') {
            $cancelError = 'OWNERSHIP_UNVERIFIED_NO_KILL'
        }
    } catch { $cancelError = 'OWN_CANCEL_ERROR_NO_RETRY' }
    if ($null -ne $tokens) { try { $tokens.Cancel() } catch { $cancelError = 'STREAM_CANCEL_ERROR' } }
    while ($TrialClock.ElapsedMilliseconds -lt $observationEnd) {
        try { $directExit = $process.HasExited } catch { $directExit = $false; break }
        if ($directExit) { break }
        [Threading.Thread]::Sleep(5)
    }
}
if ($directExit -and $null -eq $exitCode) {
    try { $exitCode = $process.ExitCode } catch { $exitCode = $null }
}
FinishTrial $primary $complete $result $out $err $process $directExit $exitCode $cancelRequested $cancelError $ownership
# No unbounded wait/dispose of process or unfinished IO, no reset/delete/retry.
} catch {
    $TrialProgressOpen = $false
    if ($null -ne $Ledger) { try { ChargeEvidence 'console-status' 128 } catch {} }
    try { PublishTrialRejection $primary } catch {}
}
