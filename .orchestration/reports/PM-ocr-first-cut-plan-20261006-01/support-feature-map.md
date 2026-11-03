# CR-DESKTOP-001: OCR-first Windows map (support A)
2026-10-06 | PM sidecar planning only.
Difficulty medium (cross-owner mapping); requested gpt-6.1-sol/medium; actual unverified.
Human instruction supplied as directly verified: “페이즈3 완료되면 ocr 포함 초기형 만들고 그 뒤로 다음거 구현해서 추가하는 방식으로 진행해줘” (human01a10ca7-20f9-75d3-9ad3-5df50780f9ee).

After Phase3 completion, deliver an OCR-first Windows initial program using current React and each PC's independent local PostgreSQL/API/OCR/uploader. No SQLite/shared-server substitution. Add later capabilities incrementally. This is a future feature plan, not delivery evidence, owner activation or an exact deadline/guarantee.

## Exact source anchors
Paths relative to project root; D = docs/architecture/desktop-local-contract-r3.md.
- D:23-27 product ownership; :31-49 durable roots; :90-108 UI registry; :113-127 result paging/preservation.
- P3 = docs/phases/phase-3-ocr.md:5,8-11 (OCR/matching/view); :26-36 (role products/NOT_RUN).
- P4 = docs/phases/phase-4-automation.md:5,8-11.
- P5 = docs/phases/phase-5-record-replay.md:5,8-10.
- P6 = docs/phases/phase-6-state-graph.md:5,8-10.
- P7 = docs/phases/phase-7-integration.md:5,8-11.
- B = docs/prompts/03_backend.md:3-5,16-21,41-45.
- F = docs/prompts/04_frontend.md:3-5,16-21.
- Exact docs/prompts/05_ocr.md and docs/prompts/06_screenshot.md are missing: detailed prompt scope UNKNOWN. No alternate-name inventory; attribution below uses D/P3.

## Initial program: future observable completion
These are connections to existing products, not assignments. 03 owns backend; 04 frontend; 03/05 OCR integration; 06 uploader. Desktop packaging implementation ownership is not established by the permitted prompts.

| Feature | Existing product/owner | Completion to demonstrate later |
|---|---|---|
| Catalog/expected strings | 03 FastAPI/PostgreSQL + 04 React review UI (B:3-5,17; F:3-5,17); D:96-97 catalog.list/create/patch, mapping.get/set, expected.get | Register project/build/locale/category/situation/string-key/translation; map expected keys to situation; inspect expected text for selected build/locale and reopen persisted records. No deletion exercise proposed. |
| Screenshot registration/view | 03 upload/storage + 04 UI + 06 uploader (D:25,98,103; B:45) | Select approved PNG/JPEG with file.selectImage; uploadManual with existing metadata; list/filter/get and inspect original with screenshots.content/image.openInternal. Show project/build/locale/situation and expected-string association. Spool-delivered images use this same review flow. |
| Qualified OCR | Existing OCR-001/BACKEND-OCR-001 (05/03), FRONTEND-OCR-001 (04); P3:26-36; D:99-101 | Select existing profile, create run and display actual qualified multilingual inference text, bounding boxes and confidence via ocrSummary/ocrRegions, linked to screenshot/run/profile. Preparation/fixture output alone is insufficient; pending/failed work stays distinct from completed inference. |
| Verification/results | 03 stored verification + 05 OCR + 04 run view; P3:5,8-11; D:100-101,117-127 | Show expected/observed text, exact/normalized/fuzzy method and score: >=95 PASS, >=85 and <95 REVIEW, <85 FAIL. Preserve raw/normalized values, reasons and numeric score fields; retrieve completed summaries/items. All items remain reachable through effective 16-row paging with correct run scope and no text truncation. Result labels are not current AC status. |
| Restart/original/metadata compatibility | 03 PG/API/originals, 03/05 profiles, 06 spool, 04 durable UI intents (D:23-27,39-44,49,104) | Normal close/reopen shows same catalog, screenshot IDs/metadata/original bytes and stored run results. Preserve pending/uploaded/failed/ACK identities and counters. Inspect/retry a durable operation using its existing identity, avoiding duplicate creation. Retain compatible profile/model references. No migration, metadata rewrite or restore proposed. |

Logical postgres/, originals/, models/, spool/, settings/ remain outside replaceable payloads (D:36,39-44). Preserve existing absolute backend/spool paths (D:49): logical names do not authorize moving files or provisioning a host. Future evidence identifies screenshot/run, persisted associations and original-byte identity before/after restart.

## Later increments
- Phase4: device screenshots, anchors/state/action and bounded next-state validation; checkpoints enter captures/pending and existing uploader (P4:5,8-11). Reuse 06 uploader and 03/04 review flow; capture07 attribution from D:26. Automation implementation owner UNKNOWN in permitted sources.
- Phase5: input/timestamp/before-after/state recording, validated replay/failure view, reviewable transition/template/scenario candidates (P5:5,8-10). Reuse originals and review; detailed recording owner UNKNOWN.
- Phase6: cost-aware paths/goto_state, actual-state checks and bounded recovery diagnostics (P6:5,8-10). Detailed graph owner UNKNOWN.
- Phase7: Android-to-Web multilingual flow, reproducible fresh setup/migration and outage/duplicate/uncertain-screen/worker recovery evidence (P7:5,8-11). Reuse existing role products; detailed integration ownership remains for PM coordination.
This sequencing does not activate any later phase.

## Status/limits
Only this new report is written. AC-P3-01..04 remain NOT_RUN; no other AC/state record changed. Tests/imports/application or native runtime/DB or API queries/installation/host probes: NOT_RUN (planning-only). No messages, agents, new chat/task, owner activation or commit/push.
No Phase3 AC/gate audit, conditional Git/update-safety audit or PM authority/state update. Missing prompts, later detailed owners, packaging ownership and actual runtime/restart evidence remain unresolved. No implementation or acceptance claim.
