# Preparation only; requested gpt-6.1-sol/high, actual unverified.
# PowerShell 7. Dot-source to define the function; this file has no main.
# No image loading, execution, dependency resolution, or host qualification.

function Assert-MinimalAbiPe {
    <#
    .SYNOPSIS
    Check one minimal ABI probe's AMD64 PE32+ bytes without loading the image.
    .DESCRIPTION
    Opens only the supplied .exe, reads at most 32 MiB, then parses and hashes
    that same byte array. Throws on malformed, unsupported, or disallowed input.
    Returns one JSON-able ordered map: path, length (exact byte count), sha256,
    machine, machine_name, optional_header_magic, image_base, import name arrays,
    and normal_imports/delay_imports rows containing DLL names and symbol maps.
    Python is permitted only as the sole delay DLL, with four required named
    symbols. Windows DLL names are an explicit policy, not resolved identities.
    This is bounded static evidence only: it does not prove /MT compiler flags,
    exports, loader behavior, ABI compatibility, or whole-host qualification.
    #>
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [ValidateNotNullOrEmpty()]
        [string]$path
    )

    Set-StrictMode -Version Latest
    $ErrorActionPreference = 'Stop'
    $limits = [ordered]@{
        file_bytes = 33554432
        pe_header_offset = 1048576
        sections = 96
        directory_bytes = 1048576
        dlls_per_kind = 512
        symbols_per_dll = 8192
        symbols_total = 65536
        dll_name_bytes = 240
        symbol_name_bytes = 4096
        image_bytes = 1073741824
    }

    # All helpers are function-local. Dot-sourcing does not install helper names
    # or perform I/O. Mutable counters live in a map, not caller/global scope.
    function Require-Pe([bool]$condition, [string]$code) {
        if (-not $condition) {
            throw [System.IO.InvalidDataException]::new("Minimal ABI PE: $code")
        }
    }

    $fullPath = [System.IO.Path]::GetFullPath($path)
    Require-Pe ([System.IO.Path]::GetExtension($fullPath) -ieq '.exe') 'EXE_EXTENSION'
    $stream = $null
    try {
        # FileShare.Read excludes concurrent write/delete opens on Windows.
        # No sidecars, process inspection, compiler, or dependency files are read.
        $stream = [System.IO.FileStream]::new(
            $fullPath, [System.IO.FileMode]::Open, [System.IO.FileAccess]::Read,
            [System.IO.FileShare]::Read, 65536, [System.IO.FileOptions]::SequentialScan)
        [long]$length = $stream.Length
        Require-Pe ($length -ge 64 -and $length -le $limits.file_bytes) 'FILE_BOUND'
        [byte[]]$data = [byte[]]::new([int]$length)
        [int]$read = 0
        while ($read -lt $data.Length) {
            [int]$received = $stream.Read($data, $read, $data.Length - $read)
            Require-Pe ($received -gt 0) 'FILE_TRUNCATED'
            $read += $received
        }
        Require-Pe ($stream.Length -eq $length) 'FILE_LENGTH_CHANGED'
    }
    finally {
        if ($null -ne $stream) { $stream.Dispose() }
    }

    function Require-PeRange([long]$offset, [long]$size) {
        Require-Pe ($offset -ge 0 -and $size -gt 0 -and
            $size -le $data.LongLength -and $offset -le $data.LongLength - $size) 'FILE_RANGE'
    }

    # Explicit little-endian arithmetic avoids host-endian assumptions. All
    # offsets/RVA arithmetic uses Int64 before checking against file/image caps.
    function Get-PeU16([long]$offset) {
        Require-PeRange $offset 2
        return [uint16]([uint32]$data[[int]$offset] +
            [uint32]$data[[int]($offset + 1)] * 256)
    }

    function Get-PeU32([long]$offset) {
        Require-PeRange $offset 4
        [uint64]$value = [uint64]$data[[int]$offset] +
            [uint64]$data[[int]($offset + 1)] * 256 +
            [uint64]$data[[int]($offset + 2)] * 65536 +
            [uint64]$data[[int]($offset + 3)] * 16777216
        return [uint32]$value
    }

    function Get-PeU64([long]$offset) {
        Require-PeRange $offset 8
        [uint64]$low = Get-PeU32 $offset
        [uint64]$high = Get-PeU32 ($offset + 4)
        return [uint64]($low + $high * [uint64]4294967296)
    }

    Require-Pe ($data[0] -eq 0x4d -and $data[1] -eq 0x5a) 'DOS_SIGNATURE'
    [long]$pe = Get-PeU32 60
    Require-Pe ($pe -ge 64 -and $pe -le $limits.pe_header_offset) 'PE_HEADER_BOUND'
    Require-PeRange $pe 24
    Require-Pe ((Get-PeU32 $pe) -eq 0x00004550) 'PE_SIGNATURE'
    [int]$machine = Get-PeU16 ($pe + 4)
    [int]$sectionCount = Get-PeU16 ($pe + 6)
    [int]$optionalSize = Get-PeU16 ($pe + 20)
    [int]$characteristics = Get-PeU16 ($pe + 22)
    Require-Pe ($machine -eq 0x8664) 'MACHINE_NOT_AMD64'
    Require-Pe (($characteristics -band 2) -ne 0 -and
        ($characteristics -band 0x2000) -eq 0 -and
        ($characteristics -band 0x0100) -eq 0) 'NOT_AMD64_EXECUTABLE'
    Require-Pe ($sectionCount -ge 1 -and $sectionCount -le $limits.sections -and
        $optionalSize -ge 112 -and $optionalSize -le 512) 'HEADER_BOUND'
    [long]$optional = $pe + 24
    Require-PeRange $optional $optionalSize
    [int]$magic = Get-PeU16 $optional
    Require-Pe ($magic -eq 0x020b) 'OPTIONAL_HEADER_NOT_PE32PLUS'
    [uint64]$imageBase = Get-PeU64 ($optional + 24)
    [long]$imageSize = Get-PeU32 ($optional + 56)
    [long]$headers = Get-PeU32 ($optional + 60)
    [long]$directoryCount = Get-PeU32 ($optional + 108)
    Require-Pe ($directoryCount -ge 14 -and $directoryCount -le 16 -and
        112 + $directoryCount * 8 -le $optionalSize) 'DIRECTORY_HEADER_BOUND'
    [long]$sectionTable = $optional + $optionalSize
    Require-Pe ($sectionTable + $sectionCount * 40 -le $headers -and
        $headers -le $length -and $headers -lt $imageSize -and
        $imageSize -le $limits.image_bytes) 'IMAGE_HEADER_BOUND'
    Require-PeRange $sectionTable ($sectionCount * 40)
    $sections = [System.Collections.Generic.List[object]]::new()
    for ($index = 0; $index -lt $sectionCount; $index++) {
        [long]$row = $sectionTable + $index * 40
        [long]$virtualSize = Get-PeU32 ($row + 8)
        [long]$va = Get-PeU32 ($row + 12)
        [long]$rawSize = Get-PeU32 ($row + 16)
        [long]$raw = Get-PeU32 ($row + 20)
        [long]$span = [Math]::Max($virtualSize, $rawSize)
        Require-Pe ($va -ge $headers -and $va + $span -le $imageSize) 'SECTION_VIRTUAL_RANGE'
        if ($rawSize -gt 0) {
            Require-Pe ($raw -ge $headers) 'SECTION_RAW_HEADERS_OVERLAP'
            Require-PeRange $raw $rawSize
        }
        foreach ($previous in $sections) {
            Require-Pe (-not ($span -gt 0 -and $previous.span -gt 0 -and
                $va -lt $previous.va + $previous.span -and
                $previous.va -lt $va + $span)) 'SECTION_VIRTUAL_OVERLAP'
            Require-Pe (-not ($rawSize -gt 0 -and $previous.raw_size -gt 0 -and
                $raw -lt $previous.raw + $previous.raw_size -and
                $previous.raw -lt $raw + $rawSize)) 'SECTION_RAW_OVERLAP'
        }
        $sections.Add(@{ va = $va; span = $span; raw = $raw; raw_size = $rawSize })
    }

    function Get-PeLocation([long]$rva, [long]$size, [bool]$backed = $true) {
        Require-Pe ($rva -gt 0 -and $size -gt 0 -and $size -le $limits.file_bytes -and
            $rva -le $imageSize - $size) 'RVA_RANGE'
        if ($rva -lt $headers) {
            Require-Pe ($rva + $size -le $headers) 'RVA_HEADER_CROSSING'
            return @{ offset = $rva; available = $headers - $rva }
        }
        $selected = $null
        foreach ($section in $sections) {
            if ($rva -ge $section.va -and $rva + $size -le $section.va + $section.span) {
                Require-Pe ($null -eq $selected) 'RVA_AMBIGUOUS'
                $selected = $section
            }
        }
        Require-Pe ($null -ne $selected) 'RVA_UNMAPPED'
        [long]$delta = $rva - $selected.va
        if ($backed) {
            Require-Pe ($delta + $size -le $selected.raw_size) 'RVA_NOT_FILE_BACKED'
            Require-PeRange ($selected.raw + $delta) $size
        }
        # For an unbacked handle slot this offset must never be dereferenced.
        return @{ offset = $selected.raw + $delta
            available = [Math]::Max([long]0, [long]($selected.raw_size - $delta)) }
    }

    function Get-PeAscii([long]$rva, [int]$maximum, [bool]$dll = $false) {
        $location = Get-PeLocation $rva 1
        [int]$bound = [Math]::Min([long]($maximum + 1), [long]$location.available)
        [int]$count = 0
        $terminated = $false
        for ($i = 0; $i -lt $bound; $i++) {
            [int]$value = $data[[int]($location.offset + $i)]
            if ($value -eq 0) { $terminated = $true; break }
            Require-Pe ($value -ge 33 -and $value -le 126) 'STRING_NOT_VISIBLE_ASCII'
            $count++
        }
        Require-Pe ($terminated -and $count -gt 0 -and $count -le $maximum) 'STRING_BOUND_OR_TERMINATOR'
        [string]$name = [System.Text.Encoding]::ASCII.GetString($data, [int]$location.offset, $count)
        if ($dll) {
            Require-Pe ([regex]::IsMatch($name,
                '\A[A-Za-z0-9_][A-Za-z0-9_.-]*\.[dD][lL][lL]\z',
                [System.Text.RegularExpressions.RegexOptions]::CultureInvariant) -and
                -not $name.Contains('..')) 'DLL_NOT_BASENAME'
        }
        return $name
    }

    $state = @{ total_symbols = 0; directory_spans = [System.Collections.Generic.List[object]]::new() }

    function Read-PeThunks([long]$lookup, [long]$iat, [bool]$delayed, [bool]$python) {
        Require-Pe ($lookup -gt 0 -and $iat -gt 0 -and
            $lookup % 8 -eq 0 -and $iat % 8 -eq 0) 'THUNK_RVA_ALIGNMENT'
        $intLocation = Get-PeLocation $lookup 8
        $iatLocation = Get-PeLocation $iat 8
        [int]$slots = [Math]::Min([long]($limits.symbols_per_dll + 1),
            [long][Math]::Floor([Math]::Min([long]$intLocation.available, [long]$iatLocation.available) / 8))
        $symbols = [System.Collections.Generic.List[object]]::new()
        $seen = [System.Collections.Generic.HashSet[string]]::new([System.StringComparer]::Ordinal)
        $ended = $false
        for ($i = 0; $i -lt $slots; $i++) {
            [long]$offset = $intLocation.offset + $i * 8
            [uint64]$value = Get-PeU64 $offset
            [uint64]$iatValue = Get-PeU64 ($iatLocation.offset + $i * 8)
            if ($value -eq 0) {
                Require-Pe ($iatValue -eq 0) 'IAT_TERMINATOR'
                $ended = $true
                break
            }
            Require-Pe ($i -lt $limits.symbols_per_dll) 'THUNK_COUNT_BOUND'
            Require-Pe ($iatValue -ne 0) 'IAT_EARLY_TERMINATOR'
            if (-not $delayed) {
                Require-Pe ($iatValue -eq $value) 'BOUND_OR_MISMATCHED_NORMAL_IAT'
            }
            $state.total_symbols++
            Require-Pe ($state.total_symbols -le $limits.symbols_total) 'TOTAL_SYMBOL_BOUND'
            [uint32]$high = Get-PeU32 ($offset + 4)
            [uint32]$low = Get-PeU32 $offset
            if ($high -ge [uint32]2147483648) {
                Require-Pe (-not $python) 'PYTHON_ORDINAL_IMPORT'
                Require-Pe ($high -eq [uint32]2147483648 -and $low -le 65535 -and
                    $low -gt 0) 'ORDINAL_RESERVED_BITS_OR_ZERO'
                $symbol = [ordered]@{ ordinal = [int]$low }
                $key = "ordinal:$low"
            }
            else {
                Require-Pe ($high -eq 0 -and $low -gt 0) 'NAME_THUNK_NOT_RVA'
                $nameLocation = Get-PeLocation ([long]$low) 3
                [int]$hint = Get-PeU16 $nameLocation.offset
                [string]$symbolName = Get-PeAscii ([long]$low + 2) $limits.symbol_name_bytes
                $symbol = [ordered]@{ name = $symbolName; hint = $hint }
                $key = "name:$symbolName"
            }
            Require-Pe ($seen.Add($key)) 'DUPLICATE_SYMBOL'
            $symbols.Add($symbol)
        }
        Require-Pe ($ended -and $symbols.Count -gt 0) 'THUNK_TERMINATOR_OR_EMPTY_IMPORTS'
        return @{ symbols = $symbols.ToArray(); slots = $symbols.Count + 1 }
    }

    function Check-PeAuxiliaryTable([long]$rva, [int]$slots, [bool]$zeroOnly) {
        Require-Pe ($rva % 8 -eq 0) 'AUXILIARY_THUNK_ALIGNMENT'
        $location = Get-PeLocation $rva ([long]$slots * 8)
        for ($i = 0; $i -lt $slots; $i++) {
            [uint64]$value = Get-PeU64 ($location.offset + $i * 8)
            if ($zeroOnly -or $i -eq $slots - 1) {
                Require-Pe ($value -eq 0) 'AUXILIARY_TABLE_ZERO_OR_TERMINATOR'
            }
            else {
                Require-Pe ($value -ne 0) 'AUXILIARY_TABLE_EARLY_TERMINATOR'
            }
        }
    }

    function Check-PeNormalDll([string]$name) {
        # These names are the narrow Windows-system exception. This new probe
        # also rejects legacy msvcrt: its fixed six-library input needs no CRT DLL.
        # API-set names are checked syntactically; no OS resolution is claimed.
        Require-Pe (-not $name.StartsWith('python', [System.StringComparison]::Ordinal)) 'PYTHON_NORMAL_IMPORT'
        Require-Pe (-not ($name -match '\A(vcruntime|msvcp|msvcr|ucrtbase|api-ms-win-crt)')) 'DYNAMIC_CRT_IMPORT'
        $systemNames = @('kernel32.dll', 'kernelbase.dll', 'ntdll.dll')
        $apiSet = [regex]::IsMatch($name,
            '\Aapi-ms-win-core-[a-z0-9]+(?:-[a-z0-9]+)*-l[0-9]+-[0-9]+-[0-9]+\.dll\z',
            [System.Text.RegularExpressions.RegexOptions]::CultureInvariant)
        Require-Pe ($systemNames -ccontains $name -or $apiSet) 'UNEXPECTED_NONWINDOWS_IMPORT'
    }

    function Read-PeDescriptors([int]$directory, [bool]$delayed) {
        [long]$entry = $optional + 112 + $directory * 8
        [long]$rva = Get-PeU32 $entry
        [long]$size = Get-PeU32 ($entry + 4)
        $result = [System.Collections.Generic.List[object]]::new()
        if ($rva -eq 0 -and $size -eq 0) {
            return @{ rows = $result.ToArray() }
        }
        [int]$width = 20
        if ($delayed) { $width = 32 }
        Require-Pe ($rva -gt 0 -and $rva % 4 -eq 0 -and
            $size -ge $width -and $size -le $limits.directory_bytes) 'IMPORT_DIRECTORY_BOUND'
        $location = Get-PeLocation $rva $size
        foreach ($previous in $state.directory_spans) {
            Require-Pe (-not ($rva -lt $previous.end -and $previous.start -lt $rva + $size)) 'IMPORT_DIRECTORY_OVERLAP'
        }
        $state.directory_spans.Add(@{ start = $rva; end = $rva + $size })
        $seen = [System.Collections.Generic.HashSet[string]]::new([System.StringComparer]::Ordinal)
        [int]$slots = [Math]::Min([long]($limits.dlls_per_kind + 1), [long][Math]::Floor($size / $width))
        $ended = $false
        for ($i = 0; $i -lt $slots; $i++) {
            [long]$offset = $location.offset + $i * $width
            [uint32[]]$fields = [uint32[]]::new([int]($width / 4))
            $allZero = $true
            for ($j = 0; $j -lt $fields.Length; $j++) {
                $fields[$j] = Get-PeU32 ($offset + $j * 4)
                if ($fields[$j] -ne 0) { $allZero = $false }
            }
            if ($allZero) { $ended = $true; break }
            Require-Pe ($i -lt $limits.dlls_per_kind) 'DESCRIPTOR_COUNT_BOUND'
            [long]$bound = 0
            [long]$unload = 0
            [long]$stamp = 0
            if ($delayed) {
                Require-Pe ($fields[0] -eq 1) 'DELAY_REQUIRES_ATTRIBUTES_ONE_RVAS'
                [long]$nameRva = $fields[1]
                [long]$handle = $fields[2]
                [long]$iat = $fields[3]
                [long]$lookup = $fields[4]
                $bound = $fields[5]
                $unload = $fields[6]
                $stamp = $fields[7]
                Require-Pe ($handle -gt 0 -and $handle % 8 -eq 0 -and
                    $lookup -gt 0 -and $lookup -ne $iat) 'DELAY_REQUIRED_FIELDS'
                # MSVC may place the handle slot in virtual zero-fill (.bss).
                # Validate its image range only; never read virtual memory.
                $null = Get-PeLocation $handle 8 $false
                Require-Pe ($stamp -eq 0 -or $bound -gt 0) 'DELAY_BOUND_TIMESTAMP_WITHOUT_TABLE'
            }
            else {
                [long]$lookup = $fields[0]
                Require-Pe ($fields[1] -eq 0 -and $fields[2] -eq 0) 'BOUND_NORMAL_IMPORT_UNSUPPORTED'
                [long]$nameRva = $fields[3]
                [long]$iat = $fields[4]
                if ($lookup -eq 0) { $lookup = $iat }
            }
            Require-Pe ($nameRva -gt 0 -and $iat -gt 0 -and $lookup -gt 0) 'IMPORT_REQUIRED_FIELDS'
            [string]$originalName = Get-PeAscii $nameRva $limits.dll_name_bytes $true
            [string]$name = $originalName.ToLowerInvariant()
            Require-Pe ($seen.Add($name)) 'DUPLICATE_DLL'
            if ($delayed) {
                # This also rejects python3.dll, python312_d.dll/debug Python,
                # CRT delay imports, and every other unexpected delay DLL.
                Require-Pe ($name -ceq 'python312.dll') 'UNEXPECTED_DELAY_DLL'
            }
            else {
                Check-PeNormalDll $name
            }
            $thunks = Read-PeThunks $lookup $iat $delayed ($name -ceq 'python312.dll')
            if ($delayed) {
                if ($bound -gt 0) {
                    Check-PeAuxiliaryTable $bound $thunks.slots ($stamp -eq 0)
                }
                if ($unload -gt 0) {
                    Check-PeAuxiliaryTable $unload $thunks.slots $false
                    # An unload copy must describe the original delay IAT.
                    $copyLocation = Get-PeLocation $unload ([long]$thunks.slots * 8)
                    $iatLocation = Get-PeLocation $iat ([long]$thunks.slots * 8)
                    for ($j = 0; $j -lt $thunks.slots; $j++) {
                        Require-Pe ((Get-PeU64 ($copyLocation.offset + $j * 8)) -eq
                            (Get-PeU64 ($iatLocation.offset + $j * 8))) 'DELAY_UNLOAD_IAT_MISMATCH'
                    }
                }
            }
            $result.Add([ordered]@{
                dll = $name; original_dll_name = $originalName
                symbols = $thunks.symbols
                lookup_rva = $lookup; iat_rva = $iat
                resolution = 'UNKNOWN'
            })
        }
        Require-Pe $ended 'DESCRIPTOR_TERMINATOR'
        return @{ rows = $result.ToArray() }
    }

    # A fresh minimal probe must not carry an alternate bound-import directory.
    [long]$boundEntry = $optional + 112 + 11 * 8
    Require-Pe ((Get-PeU32 $boundEntry) -eq 0 -and
        (Get-PeU32 ($boundEntry + 4)) -eq 0) 'BOUND_IMPORT_DIRECTORY_UNSUPPORTED'
    $normal = Read-PeDescriptors 1 $false
    $delay = Read-PeDescriptors 13 $true
    [string[]]$normalNames = @($normal.rows | ForEach-Object { $_.dll })
    [string[]]$delayNames = @($delay.rows | ForEach-Object { $_.dll })
    Require-Pe ($normalNames -ccontains 'kernel32.dll') 'KERNEL32_IMPORT_REQUIRED'
    Require-Pe ($delayNames.Count -eq 1 -and $delayNames[0] -ceq 'python312.dll') 'DELAY_DLL_SET'
    $pythonNames = [System.Collections.Generic.HashSet[string]]::new([System.StringComparer]::Ordinal)
    foreach ($symbol in $delay.rows[0].symbols) {
        Require-Pe ($symbol.Contains('name')) 'PYTHON_NAMED_IMPORT_REQUIRED'
        $null = $pythonNames.Add([string]$symbol.name)
    }
    [string[]]$requiredPythonNames = @(
        'PyConfig_InitIsolatedConfig', 'Py_InitializeFromConfig',
        'PyConfig_Clear', 'PyStatus_Exception'
    )
    foreach ($required in $requiredPythonNames) {
        Require-Pe ($pythonNames.Contains($required)) "PYTHON_SYMBOL_REQUIRED:$required"
    }

    $hasher = [System.Security.Cryptography.SHA256]::Create()
    try {
        [string]$sha256 = [System.BitConverter]::ToString($hasher.ComputeHash($data)).Replace('-', '').ToLowerInvariant()
    }
    finally { $hasher.Dispose() }

    return [ordered]@{
        reader_profile = 'minimal-abi-amd64-pe32plus-static/v1'
        path = $fullPath
        length = [long]$data.LongLength
        sha256 = $sha256
        machine = $machine
        machine_name = 'AMD64'
        optional_header_magic = $magic
        image_base = $imageBase
        normal_import_names = $normalNames
        delay_import_names = $delayNames
        normal_imports = $normal.rows
        delay_imports = $delay.rows
        required_python_symbols = $requiredPythonNames
        limits = $limits
        evidence_scope = 'EXACT_FILE_BYTES_STATIC_IMPORT_POLICY_ONLY'
        dynamic_crt_policy = 'VC_UCRT_AND_LEGACY_MSVCRT_DYNAMIC_IMPORTS_REJECTED'
        compiler_mt_flag = 'UNKNOWN'
        dynamic_load_library = 'UNKNOWN'
        api_set_mapping = 'UNKNOWN'
        forwarded_exports = 'UNKNOWN'
        loader_or_abi_qualification = 'NOT_RUN'
        host_qualification = 'NOT_RUN'
    }
}
