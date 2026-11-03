# DRAFT source only. NOT_RUN. No executable activation is published.
param(
    [switch]$ExplicitReviewedActivation,
    [string]$SealedManifestSha256 = '',
    [string]$SealedWrapperSha256 = '',
    [string]$SealedIntegritySha256 = ''
)
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
$Root = 'C:\Dev\qa-visual-automation'
$Package = Join-Path $Root '.orchestration\reports\PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-case-binding-20261009-01'
$Evidence = Join-Path $Root '.orchestration\reports\PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-case-binding-20261009-01-evidence'
$StrictUTF8 = [Text.UTF8Encoding]::new($false, $true)
$StdoutCap = 196608
$StderrCap = 16384
$ReceiptCap = 32768

function Demand($ok, [string]$code) {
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
            (EqualValue @($manifest.currentAuthority[0..3]) $old.currentAuthority)) 'BINDING_LINEAGE'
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
            @($manifest.currentAuthority | Where-Object { EqualValue $_ $adoptionPin }).Count -eq 1) 'BINDING_ADOPTION_PIN'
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
function WriteNewBounded([string]$name, [byte[]]$bytes, [int]$cap) {
    Demand ($bytes.Length -le $cap) 'PUBLICATION_CAP'
    Plain $Evidence $true
    Demand ($name -cin @('stdout.json','stderr.utf8','receipt.json')) 'PUBLICATION_LEAF'
    $path = Join-Path $Evidence $name
    Demand (-not (Test-Path -LiteralPath $path)) 'PUBLICATION_PREEXISTS'
    $file = [IO.FileStream]::new($path,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None,
                                 4096,([IO.FileOptions]::Asynchronous -bor [IO.FileOptions]::WriteThrough))
    $task = $file.WriteAsync($bytes,0,$bytes.Length)
    if (-not $task.Wait(1000)) {
        # Never flush/dispose/wait on an incomplete operation; leave partial evidence.
        throw 'PUBLICATION_WRITE_UNCONFIRMED'
    }
    [void]$task.GetAwaiter().GetResult()
    $close = $file.DisposeAsync().AsTask()
    if (-not $close.Wait(1000)) { throw 'PUBLICATION_CLOSE_UNCONFIRMED' }
    [void]$close.GetAwaiter().GetResult() # only after bounded wait completion
}
try {
# Every default invocation stops before reads of runtime, process launch or writes.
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
$manifestRaw = [IO.File]::ReadAllBytes($manifestPath)
Demand ($manifestRaw.Length -le 27000 -and (Get-FileHash -LiteralPath $manifestPath).Hash.ToLowerInvariant() -ceq $SealedManifestSha256) 'MANIFEST_SEAL'
$manifest = ReadJSON $manifestRaw
Demand ($manifest.schema -ceq 'management-wrapper-inputs/1' -and $manifest.revision -ceq 'management-static-case-binding-20261009-01') 'MANIFEST_SCOPE'
Demand ($manifest.executionStatus -ceq 'EXPLICITLY_AUTHORIZED_REVIEWED_REVISION') 'STATIC_PREPARATION_ONLY'
Demand ($manifest.fixedLaunch.userCommandActivated -is [bool] -and $manifest.fixedLaunch.userCommandActivated -eq $true) 'USER_COMMAND_NOT_ACTIVATED'
Demand ($manifest.runtime.status -ceq 'VERIFIED_PINNED' -and $manifest.runtime.transitiveClosureComplete -eq $true -and
        $manifest.runtime.files.Count -gt 0 -and $manifest.runtime.modules.Count -gt 0) 'RUNTIME_UNVERIFIED'
Demand ($PSVersionTable.PSVersion.ToString() -ceq $manifest.runtime.powerShellVersion) 'CONTROLLER_RUNTIME_UNVERIFIED'
Demand ($manifest.completeness.status -ceq 'UNVERIFIED' -and $manifest.completeness.caseIds -is [array] -and $manifest.completeness.caseIds.Count -eq 0) 'ACTUAL_PLACEHOLDER_DRIFT'
$seen = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
$inputBytes = 0
foreach ($pin in $manifest.inputs) {
    Demand ($seen.Add($pin.path)) 'INPUT_DUPLICATE'
    Pin (RootFile $pin.path) $pin $true
    $inputBytes += $pin.bytes
}
Demand ($manifest.inputs.Count -eq 60 -and $manifest.historicalInputCount -eq 59 -and $inputBytes -eq 1021613 -and
        ($inputBytes+$manifestRaw.Length) -le 1048576) 'INPUT_PACKET_CAP'
Demand ($manifest.currentAuthority.Count -eq 6 -and $manifest.authorityPacketStatus -ceq 'PM_ACCEPTED_SEPARATE_PACKET') 'AUTHORITY_PACKET_UNAPPROVED'
$authorityBytes = 0
$authorityPaths = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
foreach ($pin in $manifest.currentAuthority) {
    Demand ($authorityPaths.Add($pin.path)) 'AUTHORITY_DUPLICATE'
    Pin (RootFile $pin.path) $pin $true
    $authorityBytes += $pin.bytes
}
Demand ($authorityBytes -eq 39464 -and ($authorityBytes+$manifestRaw.Length) -le 65536) 'AUTHORITY_PACKET_CAP'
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
        (Get-FileHash -LiteralPath $integrityPath).Hash.ToLowerInvariant() -ceq $SealedIntegritySha256) 'INTEGRITY_SEAL'
$integrity = ReadJSON $integrityRaw
$pairPaths = @('.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-case-binding-20261009-01.md',
               '.orchestration/handoffs/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-case-binding-20261009-01.md')
$expectedPaths = @($leaves + @('wrapper-inputs.json') | ForEach-Object {
    '.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-case-binding-20261009-01/' + $_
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
Demand (@($manifest.runtime.files | Where-Object { $_.path -ceq (Join-Path $Root '.venv\Scripts\python.exe') }).Count -eq 1 -and
        @($manifest.runtime.files | Where-Object { $_.path -ceq (Join-Path $Root '.venv\pyvenv.cfg') }).Count -eq 1) 'RUNTIME_EXE_CONFIG_REQUIRED'
$expectation = ReadExpectedCaseBinding $manifest
$goldens = ReadBoundGoldens $manifest
$runtimeBytes = 0
foreach ($pin in $manifest.runtime.files) {
    Demand ($pin.path -cin $manifest.runtime.authorizedAbsoluteFiles) 'RUNTIME_FILE_SCOPE'
    Pin $pin.path $pin
    $runtimeBytes += $pin.bytes
}
Demand ($runtimeBytes -le $manifest.runtime.maxIdentityBytes) 'RUNTIME_IDENTITY_CAP'
Demand ($manifest.runtime.interpreter -ceq (Join-Path $Root '.venv\Scripts\python.exe')) 'RUNTIME_INTERPRETER'
Demand (-not (Test-Path -LiteralPath $Evidence)) 'EVIDENCE_PREEXISTS'
Plain (Split-Path -Parent $Evidence) $true
# Directory creation is not an atomic no-clobber ownership claim. Files use CREATE_NEW.
New-Item -ItemType Directory -Path $Evidence -ErrorAction Stop | Out-Null
Plain $Evidence $true
Demand (@(Get-ChildItem -LiteralPath $Evidence -Force).Count -eq 0) 'EVIDENCE_NOT_EMPTY'
$manifest._wireBytes = $manifestRaw.Length
$info = [Diagnostics.ProcessStartInfo]::new()
$info.FileName = Join-Path $Root '.venv\Scripts\python.exe'
$info.WorkingDirectory = $Root
$info.UseShellExecute = $false; $info.CreateNoWindow = $true
$info.RedirectStandardOutput = $true; $info.RedirectStandardError = $true
$info.RedirectStandardInput = $true
foreach ($arg in @('-I','-S','-B',(Join-Path $Package 'preflight.py'),'--sealed-manifest',$SealedManifestSha256,'--sealed-integrity',$SealedIntegritySha256)) {
    [void]$info.ArgumentList.Add($arg)
}
# No arbitrary executable/argv/provider/environment overrides and no retry.
$info.Environment.Remove('PYTHONPATH') | Out-Null
$info.Environment.Remove('PYTHONHOME') | Out-Null
$process = [Diagnostics.Process]::new(); $process.StartInfo = $info
$timer = [Diagnostics.Stopwatch]::new()
$primary = $null; $cancelError = $null; $cancelRequested = $false
$directExit = $false; $ownership = 'UNVERIFIED'; $exitCode = $null
$out = $null; $err = $null; $complete = $false; $result = $null
$tokens = [Threading.CancellationTokenSource]::new()
try {
    Demand ($process.Start()) 'LAUNCH_FAILURE'
    $timer.Start()
    $ownedId = $process.Id
    $ownedHandle = $process.Handle
    $ownedStart = $process.StartTime.ToUniversalTime().Ticks
    Demand ($ownedHandle -ne [IntPtr]::Zero -and $ownedId -gt 0) 'OWNERSHIP_UNVERIFIED'
    $ownership = 'OWN_PROCESS_OBJECT_HANDLE_AND_STARTTIME'
    $process.StandardInput.Close()
    $out = NewCapture $process.StandardOutput.BaseStream $StdoutCap
    $err = NewCapture $process.StandardError.BaseStream $StderrCap
    while ($true) {
        if ($timer.ElapsedMilliseconds -ge 30000) { $primary = 'TIMEOUT'; break }
        StepCapture $out $tokens.Token
        StepCapture $err $tokens.Token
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
            $result = ValidateResult $stdout $manifest $SealedManifestSha256 $exitCode $goldens $expectation
            $complete = $true
            break
        }
        [Threading.Thread]::Sleep(5)
    }
} catch {
    # Publish fixed safe codes only. The original exception remains unexposed.
    $allowed = @('LAUNCH_FAILURE','OWNERSHIP_UNVERIFIED','STDERR_NONEMPTY','PROCESS_EXIT_ERROR',
                 'STDOUT_MISSING_OR_CAP','STDOUT_FINAL_LF','STDOUT_NEWLINE','PRIVATE_ROOT','PRIVATE_OUTPUT',
                 'JSON_DUPLICATE_KEY','CASE_EXCEPTION_WITHHELD','MISSING_CASE','CASE_COUNT','SUMMARY_MISMATCH',
                 'STDOUT_INVALID_UTF8','STDERR_INVALID_UTF8','STDERR_NEWLINE_CAP','OUTPUT_JSON_INVALID',
                 'DECODED_PRIVATE_PATH','DECODED_PRIVACY_ENCODING','DECODED_PRIVACY_BUDGET',
                 'RETAINED_INPUT_MISMATCH','RETAINED_DIGEST_MISMATCH','SCOPED_INPUT_MISMATCH',
                 'RETAINED_ROW_SHAPE','SCOPED_ROW_SHAPE','SCOPED_ROW_ID','UNEXPECTED_CASE',
                 'BINDING_BOOTSTRAP_READER_MISMATCH','BINDING_BYTE_PIN','BINDING_READ_DRIFT',
                 'BINDING_SET_DIGEST','BINDING_SOURCE_DRIFT','BINDING_ADOPTION','BINDING_METADATA_CAP')
    $primary = if ($_.Exception.Message -cin $allowed) { $_.Exception.Message } else {'OUTPUT_OR_LAUNCH_ERROR'}
}
if (-not $complete -and $timer.IsRunning) {
    $observationEnd = $timer.ElapsedMilliseconds + 5000
    try {
        if ($ownership -ceq 'OWN_PROCESS_OBJECT_HANDLE_AND_STARTTIME' -and
            $process.Id -eq $ownedId -and $process.Handle -eq $ownedHandle -and
            $process.StartTime.ToUniversalTime().Ticks -eq $ownedStart -and -not $process.HasExited) {
            $cancelRequested = $true
            $process.Kill() # one total request, exact owned object, no entireProcessTree
        } elseif ($ownership -cne 'OWN_PROCESS_OBJECT_HANDLE_AND_STARTTIME') {
            $cancelError = 'OWNERSHIP_UNVERIFIED_NO_KILL'
        }
    } catch { $cancelError = 'OWN_CANCEL_ERROR_NO_RETRY' }
    try { $tokens.Cancel() } catch { if ($null -eq $cancelError) { $cancelError = 'STREAM_CANCEL_ERROR' } }
    while ($timer.ElapsedMilliseconds -lt $observationEnd) {
        try { $directExit = $process.HasExited } catch { $directExit = $false; break }
        if ($directExit) { break }
        [Threading.Thread]::Sleep(5)
    }
}
if ($directExit -and $timer.IsRunning -and $null -eq $exitCode) {
    try { $exitCode = $process.ExitCode } catch { $exitCode = $null }
}
$outcome = if ($complete) { if ($exitCode -eq 0) {'COMPLETE_PURE_FAKE_PASS'} else {'COMPLETE_PURE_FAKE_FAIL'} } else {'STOP_UNCONFIRMED_INCOMPLETE'}
$ordinaryReservation = $(if ($complete) {$stdout.Length} else {0}) + 1024 + 128
Demand ($ordinaryReservation -le 1032192 -and ($ordinaryReservation+16384) -le 1048576) 'EVIDENCE_RESERVATION'
$receipt = [ordered]@{
    schema='management-wrapper-receipt/1'; outcome=$outcome; primaryError=$primary;
    cancelRequested=$cancelRequested; cancelError=$cancelError; cancelCount=[int]$cancelRequested;
    directChildExitObserved=$directExit; fullStop='UNVERIFIED'; ownership=$ownership;
    exitCode=$exitCode; captureComplete=$complete; manifestSha256=$SealedManifestSha256;
    wrapperSha256=$SealedWrapperSha256; integritySha256=$SealedIntegritySha256; elapsedObservedMs=$timer.ElapsedMilliseconds;
    stdoutCapturedBytes=$(if ($null -eq $out) {0} else {[int]$out.memory.Length});
    stderrCapturedBytes=$(if ($null -eq $err) {0} else {[int]$err.memory.Length});
    stdoutOverflow=$(if ($null -eq $out) {$false} else {$out.overflow});
    stderrOverflow=$(if ($null -eq $err) {$false} else {$err.overflow});
    retainedCaseCount=$(if ($null -eq $result) {0} else {$result.caseResults.Count});
    stdoutCapturedPrefixSha256=$(if ($null -eq $out) {$null} else {
        [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($out.memory.ToArray())).ToLowerInvariant()
    });
    stderrCapturedPrefixSha256=$(if ($null -eq $err) {$null} else {
        [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($err.memory.ToArray())).ToLowerInvariant()
    });
    ordinaryReserved=$ordinaryReservation; terminalReserved=16384; consoleStatusReserved=128;
    partialReservationReuseAllowed=$false;
    stdoutCapIncludingLF=196608; stderrCap=16384; receiptCap=32768; evidenceCap=1048576;
    resultPublication=$(if ($complete) {'COMPLETE_CAPTURE_CANDIDATE'} else {'WITHHELD_INCOMPLETE_OR_PRIVATE'});
    actualQ0='NO_GO_NOT_RUN'; executionGo=$false; realNativeStatus='NOT_RUN';
    independentReview='PENDING'; publication='RECEIPT_LAST_CREATE_NEW_CANDIDATE'
}
$stderrNotice = $StrictUTF8.GetBytes("STDERR_WITHHELD_OR_EMPTY; see bounded receipt counts`n")
$receiptRaw = $StrictUTF8.GetBytes((ConvertTo-Json -InputObject $receipt -Depth 12 -Compress) + "`n")
Demand ($receiptRaw.Length -le $ReceiptCap) 'RECEIPT_CAP'
Demand ($receiptRaw.Length -le 16384) 'TERMINAL_RESERVE_CAP'
$evidenceBytes = 128 + $receiptRaw.Length + $stderrNotice.Length + $(if ($complete) {$stdout.Length} else {0})
Demand ($evidenceBytes -le 1048576) 'EVIDENCE_TOTAL_CAP'
try {
    if ($complete) { WriteNewBounded 'stdout.json' $stdout $StdoutCap }
    WriteNewBounded 'stderr.utf8' $stderrNotice 1024
    WriteNewBounded 'receipt.json' $receiptRaw $ReceiptCap
} catch {
    # Existing/partial leaves are preserved; no delete/rewrite/retry. No success.
    Write-Output 'PUBLICATION_PARTIAL_UNVERIFIED'
    return
}
# Do not wait for pending IO or dispose Process/unfinished read tasks.
Write-Output $outcome
} catch {
    # One fixed <=128-byte status; suppress paths/tracebacks/host error details.
    Write-Output 'WRAPPER_REJECTED_INCOMPLETE'
}
