# Core20 checkpoint — PARTIAL / NOT_RUN / expansion held

2026-09-29. Galileo requested highest Astra/medium; actual served model unverified. This is a preserved implementation checkpoint, NOT a final API freeze, runnable model, independent review submission or completed core20 task.

CR-DESKTOP-001 steering read completely; handoff SHA25630c7524fd0fe1db3ea6a4ab68d7e111371fb0090b4ef064b51de08bb017e8be3 matched. Parent is preparing IMPACT-DESKTOP-BACKEND-001-03.md. No new topology-bound transitions or dependent slices will be authored pending its saved classification and bounded resumption disposition. No work was discarded or another owner's files changed.

## Saved source

`.orchestration/reports/BACKEND-OCR-001-publication-core-policy-20.py`

Raw SHA256: bbfd10584d6dc343769de1ce78a60a458b6f01b4db8863ce8f630be103375b63.

Future claimed path backend/tools/ocr_publication_policy.py remains unapplied. Its absence is inherited from parent's declared core20 claims; no fresh inventory or historical preservation check performed. Existing PM PASS for17/18/19 reused.

## Present implementation and provisional API

- Enums Role, Phase, DBState, MigrationState, RetirementState, Kind, EffectKind; PolicyError.code.
- Frozen data types Qualification(certificate,predicates,synthetic), Binding, Container, Identity, Owned, Peer, Ref, Approval, Authority, Quiescence, PublicationProof, ProcessProof, Activity, Event(kind,actor,channel,data), Effect(kind,operation,ticket,deadline_ns,payload).
- Model(qualification,approval,now_ns=0): explicit mandatory qualification predicate set, approved identity validation, fixed600s outer/120s initial budget, state/ledger initialization; synthetic qualifications labeled without claiming physical proof.
- snapshot() reports inert state and physical_proof=False.
- Helpers validate closed observation field sets, positive modeled authority/quiescence, phase scopes, canonical host-generated bounded intent bytes/digest and fixed pending deadline.
- step(event,now_ns) front end validates monotonic integer host time, expected actor channel, requested/effective revocation separation, sticky gating, active deadlines and post-ACK remote denial.

**Known incomplete call:** step ends by calling self._step(k,actor,d); `_step` has NOT been implemented. Ordinary valid input therefore does not yet have a working transition dispatcher. The checkpoint must not be imported/tested or represented as a completed concrete lifecycle implementation. No AST or runtime validation is claimed.

## Pending work at steering

Ordinary role/message/phase handlers, DB setup and per-operation one-use gate completion, positive migration B/token/child/result/direct-reap/G/C/server conjunction, engine-before-migrated denial, fence/zero-session/prepared teardown, retirement prerequisites/frozen bundle, offer/accept/ACK/ordered shutdown/natural-stop proof, local terminal plan/one rm/absence/complete/CLOSED handlers. These were planned but not saved as implementations. No positive full trace exists yet. API may change only under later bounded resumption; Fermat was told not to build hypothetical success tests against this partial source.

Wire codec remains Fermat's separate ownership. Its proposed pure validation/framing/capacity API was received; policy currently imports no wire or product modules. Pure source imports are dataclasses, enum, base64, hashlib, json, re only. Effect payloads are canonical inert bytes; there are no callback, SQL, filesystem, socket, process, native, thread or clock APIs in the saved source. This is a source-reading observation, not executed import-boundary proof.

## Read evidence and actual work

Read AGENTS,03 role, core20 activation d8f125d06e61f8cee43add3fda3ff2ce9a21b39401ab98e438d995dcd3203db5, declared claims, r2 and r3 normative requirements in successive source slices, accepted08r3, and desktop steering. Matched activation/r2/r3 hashes by named-file reads only. The initial combined output was truncated; focused slices supplied the normative migration, role, budgets and retirement clauses used for planning. No repeat17/18/19 inventory.

Only this policy source and checkpoint notes authored. No product/17/18/19 edits, candidate imports, tests, fake execution, native/environment/permission probes, DB/model/Docker/build/security actions. No independent acceptance, deployment availability or desktop-platform decision. Existing Windows3/cleanup2 and all runtime/admission holds preserved. Branch/commit null/null.
