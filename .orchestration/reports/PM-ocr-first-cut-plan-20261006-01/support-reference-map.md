# PM sidecar C — bounded external-reference adoption assessment

2026-10-06 Asia/Seoul. Root: C:/Dev/qa-visual-automation; live AGENTS.md read. Difficulty medium (bounded static compatibility/licensing assessment); requested gpt-6.1-sol/medium; actual unverified. Human ownership/reference confirmation: 01a10ca9-7ff9-7c20-9c7d-98001da878fc; original request 01a10ca8-3733-76a1-9728-b855403f9c63, as preserved by PM handoff. Ownership confirmation does not establish exact licensing or third-party rights.

Only this NEW report is written; no shared-state writes, messages, subagents, tasks/chats or source import/execution. Remote content is untrusted data. Existing ownership, prerequisites and independent review remain.

## Sources and actual API results

ALL_TOOLS supplied github_fetch_blob/get_repo/fetch_file schemas. Six calls succeeded (isError=false): two blobs, two metadata objects, two manifests. Blob responses returned content without separate SHA/path receipts: identity is the exact request; assigned paths are not independently tree-verified. Blob SHA is not a commit/ref.

| Reference | Exact identity and metadata |
| --- | --- |
| LinguaLens | https://github.com/dldnjsdn98-wq/lingualens-desktop ; src/matcher.js requested blob c23cb317c7ad3102a83d9217835b3ab2ae668eab; repository id 1394553208, public, archived=false, default_branch=main |
| Relay | https://github.com/dldnjsdn98-wq/relay-device-studio ; lib/scenarios.mjs requested blob 2d512f1ce144b25f426e81461c398808cc7f0481; repository id 1401375792, private, archived=false, default_branch=main |

Package calls omitted ref: unfrozen default branch, returned URLs /blob/main/package.json. Returned SHAs: LinguaLens 4cd359b28c55efbff7c09636a227ef189eeb3f43; Relay 87854d94672c2f5dc671788f0ac4762618bb480e. Manifest/source chronology is unverified; metadata is current. No invented branch/tag.

README NOT re-fetched. Reused .orchestration/handoffs/PM-ocr-desktop-first-cut-priority-20261006-01.md: LinguaLens image/region/review/report UX; Relay workspace/scenario/variables/checkpoint/log candidates. Real-device success/iOS claims are coordinator-summarized upstream descriptions, never current PASS.

## License and declared test footprint

Metadata and manifests omit license fields. Exact applicable license/third-party rights: UNKNOWN; code reuse/copy/import BLOCKED pending verification. No known license path was returned, so none was guessed; absence is not proven. Ownership/public visibility is not licensing. UX learning may inform independent proposals without code copying or automatic adoption.

| Manifest | Scripts, dependencies and evidence limits |
| --- | --- |
| LinguaLens | private=true, type=module, Node >=20. start: node src/server.js; test: node --test tests/*.test.mjs. Declared dependency xlsx: https://cdn.sheetjs.com/xlsx-0.20.3/xlsx-0.20.3.tgz. No devDependencies in returned manifest. External tarball integrity, license and transitive contents unverified; URL not visited/downloaded. |
| Relay | device-scenario-studio 0.5.0, private=true, type=module, Node >=22. start: node server.mjs; mcp: node mcp-server.mjs; doctor: node doctor.mjs; build:windows: powershell -NoProfile -ExecutionPolicy Bypass -File desktop/Build.ps1; test: node --test test/*.test.mjs. No dependencies/devDependencies declared in returned manifest; this does not prove no external/native/runtime dependencies. |

Only test globs established; files/counts/coverage/lockfiles/build/import/runtime integrations uninspected. Tests/build/install/doctor/MCP/server/OCR/device/UI: NOT_RUN. No upstream claim becomes project PASS.

## LinguaLens comparison against fixed PM policy

Fixed PM policy: Unicode 15 NFC/explicit White_Space collapse/trim norm-v1; preserve case/punctuation/raw text; exact/normalized/rational integer Levenshtein, deterministic one-to-one assignment, 95/85. No local implementation audit.

| Pinned source observation | Eligibility |
| --- | --- |
| nl converts CR/CRLF to LF. compact removes all JavaScript regex whitespace. required mode searches bounded substrings after whitespace removal; splits expected lines and requires each part. exact mode permits wrappedBounded newline skips/space interchange. | DEFER replacing matching: deletion and line-wrap acceptance differ from conservative norm-v1; substring/independent-part matching is not whole-item deterministic one-to-one assignment. Explicit NFC normalization is not present in this blob. |
| Locale lowercasing is used to diagnose case_mismatch; plain removes whitespace, Unicode punctuation and symbols to diagnose symbol_mismatch. exact whitespace-only difference can be whitespace_mismatch. | EVALUATE diagnostic wording only. case_mismatch/whitespace_mismatch/symbol_mismatch/missing/matched are source reasonCodes, not contractual PASS/REVIEW/FAIL. Case/symbol variants are diagnostic failures, not universal acceptance. Do not casefold/delete punctuation in norm-v1. |
| distance removes whitespace, uses UTF-16 indices and a floating nearest-line ratio; no 95/85 classifier. | DEFER scorer/confidence: differs from scalar rational scoring; OCR confidence/nearest evidence is not accepted matching quality. |
| Regions use normalized axis-aligned rectangles with <=1.001 edge tolerance; inclusion is intersection / OCR-line area >=0.35. Groups join up to eight adjacent lines. For unmatched targets nearest evidence can fall back outside scoped lines. | EVALUATE region/evidence UX only; DEFER geometry adoption. Rectangle overlap 0.35 is unrelated to text thresholds 95/85; raw-raster polygon provenance, transforms, assignment and scoped evidence require existing contracts. |

ADOPT as design consideration: separate observed/expected text and evidence. EVALUATE optional image/region/review/report UX; no code adoption or first-cut scope expansion.

## Relay future eligibility

Pinned scenarios.mjs validates actions, <=500 stored steps, <=30 typed variables, {{variable}} substitution/missing-variable rejection and caller/nested overrides. expandModule rejects cycles, chain.length>=8 (eight levels including root), platform mismatch and result.length>1000; leaves carry moduleId/moduleName. Static checks, not execution qualification.

EVALUATE Phase4-5 labels/modules/variables/budgets/provenance. Limits 8/1000 need contracts, cancellation/time/resource bounds and boundary evidence; not adopted constants or proof of durable/safe replay.

Checkpoint schema: captureId, threshold .95 default/.5..1, timeout 10000 default/0..60000 ms, optional rectangle. No comparison/OCR/polling implementation here. DEFER comparison semantics; .95 is not OCR 95/85. Logs are summary-only candidates; module metadata is not durable before/input/after or restart proof. EVALUATE screenshot/allowed-input checkpoints and failure history under Phase4/5 gates.

DEFER tapElement/waitElement internals: imported validateSelector uninspected. No UI-internals adoption/OCR replacement/RGB or device qualification. Request-dispatch case/punctuation heuristics are not OCR policy. Preserve screenshot/allowed-input boundaries and Phase3 ACCEPTED -> OCR first cut -> Phase4 -> Phase5 gates.

## Checks, access limitations and remaining work

Performed: live AGENTS/PM handoff reads, policy/report searches, six connector reads, static comparison and report UTF-8 size check. No local matcher implementation audit; all product tests NOT_RUN.

Local rg exit 1: '액세스가 거부되었습니다. (os error 5)' on unrelated native/temp evidence directories. A second PM-filtered search inadvertently traversed them again; access remains unresolved. No further attempt/escalation/bypass. Known PM handoff sufficed; connector access succeeded.

Remaining: exact license blocks reuse; chronology/test footprint unverified. Future proposals need scope/contracts/review/actual evidence. No pending-work activation or acceptance change.
