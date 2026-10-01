# Publication18 independent fake matrix

Status: PROPOSED_NOT_RUN / AUTHORED_FOR_STATIC_REVIEW. Requested Sol/high; actual served model unverified. Exclusive files: this matrix and BACKEND-OCR-001-publication-fake-tests-18.py. Galileo authors pure publication policy/API and I/O helper; parent owns integration. No edits to17 or product files. No test execution in this activation.

Read PHASE-3-publication-adapter-design-01.md, root AGENTS.md and docs/prompts/03_backend.md. Galileo supplied the exact pure module path/API, receipt schema and revised bootstrap/dispatch protocol. Tests were independently authored against the saved pure source; no hypothetical production import is introduced.

## Independent oracles

Fixed pure sibling BACKEND-OCR-001-publication-policy-18.py; controller is event-driven (no wait/poll/mutation callbacks). bootstrap defaults to Windows endpoint and explicitly enrolls Linux later, or tests may explicitly enroll both synthetic prequalified endpoints. begin emits PUBLISH; acknowledged PUBLISHED_PROCESS_SCOPE permits CONSUME; exact VALIDATED receipt yields READY. dispatch returns ARMED gate, whose consume_once(actual_now) grants one-use authority at the actual synchronous admission boundary. take_authority is the same-boundary shortcut and its returned Grant must never be queued. Qualification requires externally approved exact bridge/store/volume/rights/source/IPC provenance and PROCESS_INTERRUPTION only. Deadline is min(now+15, phase, absolute); revoke is terminal. Bootstrap validates an already provisioned anchor, not runtime mkdir or self-authorizing receipt.

Tests will report collision/flush/unknown outcomes through fake completions; they will not import the I/O helper to test real files. Responsive-controller claims are restricted to event-state progression with explicit fake timestamps. Parent owns actual nonblocking ports/authenticated framing. Publication authority remains separate from exact DB ownership/lease/fence authority.

Every row is PROPOSED_NOT_RUN; rows are not collected case counts. The test must call the actual proposed pure policy. A fake demonstrating its own behavior is not adapter implementation evidence.

| Case family | In-memory stimulus | Required observable invariant |
| --- | --- | --- |
| Valid participating-process receipt | Exact run/nonce/operation/sequence/byte digest, flush/publication acknowledged, validated consumer and current controller authority | Dependent mutation permission granted only after all required barriers; no host-crash durability claim |
| Collision | Preexisting target holds different or identical bytes; producer reports collision | No overwrite/adoption or dependent permission; old fake target byte snapshot unchanged |
| Partial/foreign receipt | Truncated data or one identity/digest/length/sequence field changed | No dependent authority; explicit failure/quarantine, not missing-as-empty success |
| Unacknowledged publication | File exists or helper returned without consumer validation | Existence/helper completion alone insufficient; preserve uncertain outcome |
| Failed flush | Bytes written but flush/publication failed | No successful receipt or mutation capability despite readable bytes |
| Lost acknowledgement | Fake publication may or may not have taken effect, identical lost reply | Both uncertain, no mutation retry/replay or automatic deletion; physical fake state is not inferred by controller |
| Timeout/late receipt | Fake clock expires before completion; valid receipt arrives later | Revocation dominates late receipt; no resurrection, new productive authority or deadline reset |
| Revocation publication failure | Quarantine journal write fails while running controller is revoked | In-memory revocation still blocks all later receipts/mutation permissions |
| Wrong capability | Request HOST_CRASH/POWER_LOSS or other stronger guarantee | Fail closed; only explicit PROCESS_INTERRUPTION capability is supported |
| Unknown transport | Transport/backend/volume/rights qualification is null, unknown or inconsistent | No inferred capability from OS/drive spelling; no mutation permission |
| Helper capability isolation | Fake helper capability request includes DB/Docker/process-control authority | Reject disallowed authority if pure API expresses it; otherwise report static-only obligation on helper author |
| Responsive controller | Fake pending helper completion and caller-driven time/poll steps | Each exposed poll advances without blocking; finite wait budget and revocation; never use real sleeps or stuck threads |
| Unconfirmed helper stop | Cancellation requested but completion/termination not proven | cleanup remains UNCONFIRMED; cancellation is not rollback or proof of file absence |
| Fresh cleanup ownership missing | Publication or nonce valid but no exact fresh server/name/OID/owner/lease/writer-stop evidence | Publication receipt alone never authorizes delete; preserve distinct database lifecycle authority |
| Bootstrap barrier | Missing initial store/transport readiness or consumer bootstrap validation | No circular proof from a receipt generated on an unqualified bridge |
| Error evidence | Synthetic secret in fake error text | Retained pure result exposes safe typed classification, not raw secret text; no invented raw-log durability |

## Fake boundary and limitations

Saved policy was read as text and independent tests contain39 unittest methods (source count, not collection; subtests expand cases). Synthetic Qualification/Endpoint/Record fixtures bind exact declared fields; tests feed Completion values and caller timestamps. Reviewed policy raw SHA256565fc684c03501786d0e1634e9ff8ca9ffbd7f0401c8e5b2113aceb357f26b3b. Test raw SHA2563ab7c2270b8c441710011aff017a226223c052839bc785985d0f3cbdc149a6e7. These bindings are for independent static review only, not execution approval. Subsequent policy changes require explicit compatibility review.

Latest malformed-Request refinement incorporated: foreign capabilities containing Docker authority require ProtocolError plus terminal revocation. Other well-typed but foreign retained Request fields require None plus terminal revocation. This is an API-specific assertion adaptation, not relaxed authority checks. No execution or I/O-helper import occurred.

Dispatch additions: deferred Linux enrollment; unenrolled consumer rejection; local publish/read remains two separate tasks; ARMED queue versus actual consumption; revocation/expiry between queue and syscall admission; duplicate consumption; previously used gate against next operation; retained record-object identity mismatch; uncertain dispatch; malformed Completion/request/status; success carrying an error classification. No actual syscall is dispatched. Fake tests cannot prove that parent ports serialize gate consumption with OS admission/revocation; that remains a parent integration obligation.

Implemented method families: bootstrap barriers; publish-consume-authority ordering; one-use grant; collision and flush/lost-ack policy reactions; all retained Request bindings; partial/foreign consumer receipt; timeout/late revocation; local revocation; event responsiveness; control/phase/absolute bounds; invalid clocks; declarative helper capability restriction; helper completion versus positive exit; mutation settlement/replay; unknown qualification and unsupported capability; anchor exactness; record envelope/bounds. Pure controller has no store callbacks, so collision test's old-target snapshot is illustrative untouched data plus no follow-up request, not filesystem no-overwrite proof. No fake bootstrap is substituted for the policy implementation.

Use stdlib unittest and in-memory fake clock, byte store, receipt provider and operation traces only. No real helper construction, filesystem/temp writes, fsync, locks, threads, subprocess, sockets, DB, Docker, model, permission or process-kill operations. Do not mutate os.environ. The sole proposal code read/import will be one fixed sibling pure policy module via importlib after its actual path is supplied and inspected. No fixture, I/O helper, runtime wrapper or product module imports, including indirect imports. Test data must not read real host paths or credentials.

Pure tests can establish policy decisions and responsiveness at an explicit nonblocking fake seam. They cannot prove real exclusive-file creation, preservation under OS collision, flush semantics, Windows/Linux transport interoperability, bounded blocking-I/O termination, scheduling responsiveness, surviving controller/watchdog behavior, server ownership or cleanup. Fake-store collision preservation demonstrates the controller's commanded behavior only; the I/O helper requires independent static review and later separately approved qualification. No test will replace missing implementation guarantees with success assertions on fake behavior alone.

## Proposed safe command and gate

After exact pure API implementation and separate parent+Mill static approval, proposed command from C:/Dev/qa-visual-automation:

```text
.pytest_cache/agent-clean-win/Scripts/python.exe -I -S -B .orchestration/reports/BACKEND-OCR-001-publication-fake-tests-18.py -v
```

This is PROPOSED_NOT_RUN, not permission or an executed command. Parent explicitly selected -I -S -B: fixed sibling loader because -I omits script-directory import search, -S excludes site initialization, and -B suppresses bytecode writes. No pytest/plugin/conftest discovery. Parent owns later fresh stdout/stderr/argv/hash/result capture; no capture17 rerun. Final command remains subject to exact module import boundary and interpreter review, with no PYTHONPATH/site injection.

Before any future execution: bind exact test/policy hashes; inspect policy imports/module-level expressions and all fake call paths; reject any runtime adapter reachability. Current activation permits authorship and static review only. Keep status PROPOSED_NOT_RUN even if authored/static review succeeds. Parent prepares integration concurrently; no source application, runtime or qualification acceptance follows automatically.
