# DIAG-EXIT-01: inert, fixed script-only topology. No native commands or output.
param(
    [Parameter(Mandatory)]
    [ValidateSet('Explicit0', 'Explicit2', 'Explicit4', 'Explicit7',
        'Stale7Explicit2', 'UnsetReturn', 'Stale0Return', 'Stale0Missing', 'Stale0Throw')]
    [string] $Mode
)
switch -Exact ($Mode) {
    'Explicit0'      { exit 0 }
    'Explicit2'      { exit 2 }
    'Explicit4'      { exit 4 }
    'Explicit7'      { exit 7 }
    'Stale7Explicit2' { exit 2 }
    'UnsetReturn'    { return }
    'Stale0Return'   { return }
    'Stale0Missing'  { return }
    'Stale0Throw'    { throw 'DIAG_EXIT_FIXED_THROW' }
}
