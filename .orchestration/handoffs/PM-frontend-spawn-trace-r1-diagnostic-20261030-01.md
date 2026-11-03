# FRONTEND-OCR-001: r1 observation activation

PM adopts REVIEW-FRONTEND-OCR-001-spawn-trace-r1-20261030-01: F1/F2 CLOSED, source and recorded VM11 only. PM read reviewer handoff and matched both live script hashes. Product behavior remains NOT_RUN; cause/enforcer UNKNOWN.

Existing04 receives one new cause-observation invocation, under the user's cause-resolution authorization. This is not an unchanged retry or reset of historical attempts. Owner must match all15 frozen inputs before launching; mismatch stops admission.

- Working directory: C:/Dev/qa-visual-automation/frontend.
- Command: npm.cmd test -- tests/image-recovery.test.tsx.
- Command-process QA_API_BASE_URL empty. Preserve inherited NODE_OPTIONS and append only --require=C:/Dev/qa-visual-automation/frontend/scripts/trace-vitest-net-use.cjs. Do not disclose existing environment values.
- Trace SHA256: 01c84964e9d5269e4d61e692b3b692a8e37f0ea98384fb294e86e287b11e79ec. Mock SHA256: 653d14cfd764a401cbc84f17f9ebb646390f3b2835bdf4b382a85ec74fdab4ad.
- Preserve CLI/runtime/config/pool/shell/dependencies/test. Preload affects inheriting npm/config/Vitest/Node descendants, not just a single function.
- One launch only. If a session is returned, poll that same session to terminal outcome; no overlapping launch. On actual refusal, stop without escalation, alternate execution, or retry.
- Use tool response budget4000 tokens. This limits returned display only. Per-process trace cap6144 bytes is not an aggregate/process-count/disk bound. No hard aggregate guarantee is required or claimed for this scoped frontend observation; native/Q0 policies are not changed. No extra unbounded redirection. Mark truncated/partial capture PARTIAL.
- Record exact invocation, tool/session identity, start/end UTC, exit, available safe output, capture completeness, and15 pre/post pins in new own evidence. Missing trace does not prove absence of spawn or identify the enforcer. Do not rerun for missing output.

No standalone net use, connection enumeration/stream tapping, env dump, privilege/ACL/security/install changes, source edits during invocation, deletion or push. Preserve old failures and VM results. No claim of Phase3 acceptance. Submit result for independent08 review before further implementation decisions.

Owner04 difficulty high: observed blocked child-process call and evidence interpretation. Requested gpt-6.1-sol/high; actual unverified. PM requested gpt-6-astra/medium; actual unverified. This handoff authorizes the one observation, not proof that it has started or completed.
