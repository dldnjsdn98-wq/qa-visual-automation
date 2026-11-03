# PM r4 JUnit/map correspondence (DATA ONLY)
Requested gpt-6.1-sol/medium; difficulty medium (structured name mapping uncertainty); actual model unverified. Supporting review-entry evidence, not independent08 implementation review.

Inputs (report paths relative to .orchestration/reports/):
- PREP-HYPERV-READINESS-001-03-r4-01/test-case-map-r4.json
- PM-hyperv-r4-pure-verification-20261004-01/run-20261004T134532716Z-cc838af614dd48bd91bd4f471fadd220/pytest.xml (task-designated HUMAN_EXTERNAL evidence)
Live AGENTS read. Bounded binary reads: map 64211 <=65536 bytes; original XML 111362 <=393216 bytes. DTD/entity declarations absent and rejected before XML parse. JSON/ElementTree stdlib DATA parsing only, bundled metadata Python -I -S -B; no owner imports or evaluation.

## XML observations
Root testsuites name="pytest tests"; 1 testsuite name="pytest"; 480 testcase nodes. Declared tests=480, failures=0, errors=0, skipped=0 agree with node counts. Observed pass-shaped=480, failure=0, error=0, skip=0; no testcase child elements or mixed outcome nodes. Pass-shaped means absence of failure/error/skipped only. Suite time=2.044, timestamp=2026-10-04T22:45:33.255445+09:00 (reported metadata only).

## Exact correspondence strategy
Require exact classname `.orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy` (root_target minus .py, slash to dot). Match each case name to literal root_alias, or root_alias followed immediately by '[' and ending ']'. Treat suffix as opaque parameter ID; no substring/fuzzy matching, label-based inference, case folding or original-module name fallback. Require exactly one authored ref per node. Main 64 aliases use their unchanged name; P23/E17/A33 use explicit root_alias exports.
Exact bare-name nodes=72; parameter-suffix nodes=408. All 137/137 aliases represented; all 480/480 nodes assigned. Duplicate refs, aliases, full (classname,name) identities: 0. Missing aliases, ambiguous matches, unmatched nodes, dangling requirement refs, label/ref mismatches in either direction: none.

| Inventory group | Aliases | XML nodes |
| --- | ---: | ---: |
| M | 64 | 186 |
| P | 23 | 62 |
| E | 17 | 114 |
| A | 33 | 118 |

## Eighteen requirement maps
Each referenced alias has matched XML nodes, all pass-shaped. These counts overlap across requirements and must not be summed as distinct tests.

| Requirement | Authored refs | Matched nodes |
| --- | ---: | ---: |
| F01 | 10 | 34 |
| F02 | 4 | 10 |
| F03 | 4 | 7 |
| F04 | 4 | 4 |
| F05 | 3 | 30 |
| F06 | 3 | 14 |
| F07 | 13 | 71 |
| F08 | 5 | 25 |
| F09 | 10 | 62 |
| F10 | 33 | 106 |
| F11 | 13 | 19 |
| F12 | 13 | 49 |
| F13 | 24 | 58 |
| T1 | 3 | 8 |
| T2 | 3 | 3 |
| T3 | 1 | 1 |
| T4 | 4 | 13 |
| T5 | 6 | 13 |

Requirement union: 118 aliases / 415 nodes. Outside all eighteen maps: M010, P004, P005, P006, P007, P008, P009, P011, P016, P017, P018, P019, P020, P021, P022, P023, A009, A010, A033 (65 nodes). These 19 aliases have empty requirement_labels; no requirement mapping is invented.

## Limits / NOT_RUN
Actual checks: bounded DATA reads, declaration rejection, JSON/XML parsing, suite/node/outcome counts, unique export correspondence and bidirectional requirement-label/ref consistency. No project tests or collection executed here (NOT_RUN); no source inventory read. XML name correspondence does not establish adequate assertions, behavioral fidelity, native/tool routing, runtime qualification, source/hash binding or verified execution provenance. Frozen map AUTHORED_NOT_RUN / NOT_RUN_CURRENT_CANDIDATE and its historical NOT_RUN attribution remain unchanged. Parent owns receipt/argv/input/output hash validation, live state and08 activation. Implementation review, findings closure and phase acceptance are NOT_RUN/out of scope; no08 findings closed. Only this new report created; owner/report manifests unchanged.
