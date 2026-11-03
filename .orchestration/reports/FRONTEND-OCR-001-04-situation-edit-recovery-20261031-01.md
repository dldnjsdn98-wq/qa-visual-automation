# FRONTEND-OCR-001 /04 Situation translation pending-save recovery

2026-10-31 KST. READY_FOR_INDEPENDENT_SOURCE_RESULT_REVIEW, not acceptance.
Root C:/Dev/qa-visual-automation.04thread01a070d8-d6fd-7773-bb3b-64813e89e1d8;PM01a06f36-8c18-7e01-8783-34f726415b9b. Requestedgpt-6.1-sol/high,actualunverified;branch/commitnull. Explicit new Oct31 PM activation, not reuse of expired Oct30 day autonomy or consumed test cycles.

## Confirmed source gap and minimal delta

SituationTranslations is a distinct caller of shared Editor. Before this change it did not connect the accepted onBusyChange callback and its row Edit/Register Translation button was always enabled. setEdit changes the editor key; a prior pending PATCH/POST can therefore be replaced, then its onSaved calls setEdit(null) against the same parent. This source path was whole-read and confirmed before editing; the original version was not executed in this cycle. The accepted Catalog-specific fix did not cover it and was not reopened.

Only three connections changed in frontend/components/strings.tsx: local editorBusy state, Editor onBusyChange={setEditorBusy}, and disabled={editorBusy} on the existing per-row Edit/Register Translation button. Existing success callback, definitive-failure input/error state and changed/revision readback remain. No modification to Catalog/shared Editor, MappingEditor, useRequest, workspace, API or existing tests. No deletion action, unknown-mutation automatic retry, global tab/navigation lock or new product/API requirement.

| File/version | Bytes | SHA256 |
| --- | ---: | --- |
| strings.tsx original, preserved before edit |8578|7eb5e71719d4ed101f85c4ae47f458e5b73538e3d8feeb7cc18addccbebad12a|
| frontend/components/strings.tsx final/executed |8684|ba03df0a5f8b2772c9138b06e3c82343b88af239ab399fed6d5c78587fe47b09|
| NEW frontend/tests/situation-edit-recovery.test.tsx final/executed |7996|179715b0faa945f434153eec9d32533ed2dbbbe6489bb17d4df30cf2e79c8eb4|
| frontend/components/catalog.tsx accepted/read-only dependency |9531|68171ba591441c47503026429f7ea1f22afef21642b0345af589460aa5f22eb5|

Original strings bytes copied with non-overwriting File.Copy before modification.18 protected inputs retain exact lengths/hashes, including accepted Catalog and old string-edit-recovery test/config/API. Executed product/test/dependency pins match afterward. No source/test edit after either check, so final source/test versions are the versions actually checked and executed.

## Public-path behavioral evidence

The NEW jsdom test renders exported Strings with a selected project/build/locale/situation and default Translations tab, not Catalog or an exported private matcher. Exactly two declared cases:
- keeps the patch editor across pending row switches, definitive rejection and explicit retry;
- keeps the create editor across pending row switches, definitive rejection and explicit retry.

Three expected rows provide existing, other existing and missing translation states. Deferred PATCH or POST keeps the public Situation editor pending; both existing-row Edit and missing-row Register controls are disabled and attempted clicks retain the target editor. After typed422 rejection the editor retains the exact combining/Korean/emoji/RTL/space/newline/tab draft and displays the field error/request ID; controls unlock, no automatic retry/readback occurs. Only explicit save retries with exactly the same approved body/identity. Success invokes changed once and existing api.expected revision readback twice total, preserves row order/other text and updates the missing count appropriately. Catalog api.list, mapping/setMapping, remove and fetch tripwires are unused. This verifies the previously unwired Situation caller, not a replay of accepted Catalog coverage. The pending API-double promise is settled in finally before unmount/cleanup/mock restoration.

## Actual execution / closed counts

Both commands cwd C:/Dev/qa-visual-automation/frontend. Typecheck ran first to freeze one type-correct test version, then the new behavior file only. Necessary first invocation PASS for each, sufficientPASSstop; no second invocation, no overlapping/known owned pending session. Both returned terminal exit0 with no session_id.

| Command | UTC2026-10-30 start → end (KST Oct31) | Actual result |
| --- | --- | --- |
|npm.cmd run typecheck -- --incremental false|15:05:27.0159313Z →15:05:30.5541889Z|firstPASS,exit0,raw3a536e|
|npm.cmd test -- tests/situation-edit-recovery.test.tsx|15:05:38.1218882Z →15:05:42.0723951Z|first2PASS/1file,exit0,raw40605f;Vitest5.0.1/3.05s|

QA_API_BASE_URL empty, inherited NODE_OPTIONS privately preserved plus only approved trace-r1 --require; both environment values restored in finally, originals never logged. Same accepted trace hash01c84964...; sanitized spawn-attempt only, no historical EPERM resolution claim. Current developer permission context danger-full-access/never vs repo requested workspace-write/never; sandbox_permissions omitted, no settings change or bypass. No failure/permission block occurred in this cycle. Historical Catalog/source/type failures and consumed rights remain separate and unchanged.

Sibling evidence: before-strings.tsx.txt; baseline-before.json,source-before-execution.json,input-after.json,comparison.json,typecheck-attempt-1.json,test-attempt-1.json. Complete raw returned outputs/UTC/commands/exit/no-session evidence retained, no truncation in execution results. Initial source read raw a3f387 confirmed AGENTS35926/01209977bbbaa5bf2ad4e9b0f1890695b9d1e384e593be996aa46fe5794ae0a4,04prompt,new test absent and exact remaining caller gap. Concrete start notification delivered to PM before source edits.

## Review / limitations

PM->current08 minimal source/result review pending;04 stops further code/tests pending findings. Scope is only row Edit/Register transitions inside the same SituationTranslations during an active editor save. Global tab/navigation and delete races are not qualified. Mock422 establishes definitive failure recovery, not real DB/HTTP durability or unknown-write resolution. Existing Catalog/old tests/codec/sender/image/full suite/build/native/DB/OCR/HTTP/browser NOT_RUN here. Only strings.tsx,new test and own evidence/report/handoff written; shared4/other role/API/config/ACL/delete/install/Git/push0. E7UNKNOWN/actual02NOT_AUTHORIZED/Phase3BLOCKED and historical failures/UNKNOWN/consumed grants preserved.
