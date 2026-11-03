# ARCH-HYPERV-READINESS-001 /02 r3 local-policy notes

2026-10-04 KST. Narrow source/advisory and integrity notes, not executable implementation or independent08 review. Parent requested gpt-6.1-sol/high (high complexity: cross-boundary policy, local gates and partial evidence), actual unverified. No host/runtime/parser/behavioral tests.

## Authorized delta and concrete binding

Direct PM policy f2fcf62244007cd25d9038387e5c303a5842f053293b6d0b0f615501cf252cf7/4305 and02 activation cac6b5171fd66a1ccfbf2fd277f968f679ee90c45e79bf5c57857d5f8534cc22/3748 authorize fixed already-started same-attempt R1-R3 continuation after controller deadline/receiver-only loss with unconfirmed input effect. No cross-process stop latch is now required. Existing independent08/PM implementation/exact once-only execution gates remain. Prior r2 accepted static closure and negative admission remain preserved historical evidence.

Local same-attempt identity HYPERV-READINESS-001/r3/one, sequential attempted-call counts, prior selected outcomes, writer acceptance and DateTime UTC wall-tick checks govern each next read. p0 is sampled after payload initialization begins, before header/queries; local30s=300000000 ticks. Controller arms separate relative setTimeout30000 before exec_command. Origin mapping/startup delay and unmeasured real elapsed are UNKNOWN; neither clock is certified by pure fakes. Exact local equality expires, backward/invalid/range/exception stops; forward adjustment can expire early and between-sample excursions can be missed. A valid last sample cannot prevent dispatch delay across the deadline. In-flight reads/provider activity can overrun. No replacement clock/runtime/probe.

Core scalar writer: ConvertTo-Json of selected string only; normalize non-ASCII UTF-16 units to ASCII JSON escapes (one literal backslash, u, four hex digits) with core char/int operations; Write-Output with ErrorAction Stop. Fixed labels64, strings256 units, rows64; projected ASCII application-row bound102720 bytes includes up to two line-ending bytes per row. This does not cap runtime/stderr/provider/PTY transformations or prove downstream delivery. Required oversize observations deny; selected oversized errors retain explicit prefix/omission with primary ERROR. Actual writer fault denies later local reads, whereas receiver-only loss does not. No Console.OutputEncoding mutation or provider/ErrorRecord graph serializer.

An admission/pre-call marker proves intent only. Local count increment immediately before sole cmdlet invocation is not atomic actual-start proof. A returned/caught record must distinguish invocation from runtime dispatch failure. Missing actual entry evidence leaves execution/count UNKNOWN; modeled entry in a pure fake cannot populate receiver truth. Source/branch review must compare actual03 payload to these requirements.

03 must freeze agent-binding.js.txt containing complete actual functions.exec routing to tools.exec_command/tools.write_stdin, relative timer, retained owned session, one input at most, no polls, awaited lifetime and disarm settlement. Python is a pure model/serializer, not assumed able to invoke agent tools. PM must use the exact reviewed source/pins. This02 package supplies no implementation or actual runtime support proof.

## Official sources: parent reads

Parent used the computer-use skill's dedicated read-only IAB browser, observed the Microsoft page accessibility text, and closed its temporary tab. No native application automation or page sample-code execution.

1. [DateTime.Ticks, .NET Framework4.8 view](https://learn.microsoft.com/en-us/dotnet/api/system.datetime.ticks?view=netframework-4.8): public long getter, Int64, one tick100ns/10million per second, origin0001-01-01, leap seconds excluded; DateTime.Kind affects interpretation. Supports the proposed unit/arithmetic, not monotonic elapsed or actual host support.
2. [DateTime.UtcNow, .NET Framework4.8 view](https://learn.microsoft.com/en-us/dotnet/api/system.datetime.utcnow?view=netframework-4.8): static DateTime getter, current computer UTC; .NET Framework2+ KindUtc. Resolution depends on system timer, typically0.5-15ms. Does not promise monotonic clock,100ns accuracy, timer-to-payload mapping or management lifetime.

These are the two fresh parent clock-source reads. They are documentation evidence only; current configured PowerShell/.NET version and primitive access were not probed.

## Disjoint completed support

Mill01a10295-d4e1-78d2-b2de-bf307aae1267, medium/gpt-6.1-sol/medium requested, actual unverified, supplied three official PowerShell7.5 source reads:

- [about_Language_Modes](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_language_modes?view=powershell-7.5): ConstrainedLanguage includes core DateTime/string/Int64 and allows properties/methods of allowed types; RestrictedLanguage forbids property access and NoLanguage disables script. Endpoint mode is unknown; this is not permission to test or change it.
- [ConvertTo-Json](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.utility/convertto-json?view=powershell-7.5): InputObject/Compress, string output, common ErrorAction;7.2+ simple string serialization without ETS additions. Does not establish installed version, normalization implementation, failure behavior for every source value or byte bound of arbitrary objects.
- [Write-Output](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.utility/write-output?view=powershell-7.5): pipeline string output/common ErrorAction, no receiver delivery/flush/complete-capture guarantee. These pages list ErrorAction, but did not enumerate its Stop semantics; no stronger source claim is made. Actual exception branches require later code/fake review.

No writes/tests/host probes by Mill; completed and closed. The7.5 views are explicitly advisory across the existing configured runtime; management signatures retain the earlier5.1 source binding. Unsupported local operations fail closed without runtime substitution or qualification call.

Arendt01a10294-d3d4-75a2-8374-502d1c4c8128, medium/gpt-6.1-sol/medium requested, actual unverified, supplied only disjoint F04/F11/F13/T1-T5 C/P/E trace advice. Integrated: controller terminal prohibits external successors, local healthy continuation is allowed, actual local expiry/outcome/writer error denies, lost evidence becomes UNKNOWN, late exit does not invent per-read NOT_RUN. No writes/tests/runtime probes; an inventory search encountered denied directories, recorded without retry. Completed and closed. Advisory is not08 independent acceptance.

## Fake requirements and honest evidence

F01/T1 rejects genuinely missing artifact/attempt/routing, not latch absence. F04/T2 permits delayed-origin continuation after external30; F11/T3 permits continuation after receiver loss but denies on actual local writer fault; F12 tests separate clocks/equality/backward/error/range/forward/startup cases; F13/T4/T5 distinguishes actual local denial, hidden entry/no-start, late explicit exit and settled disarm. F10 requires scalar256/257, labels/rows64, ASCII escaping/BMP/surrogate units, faults and final UTF-8 aggregate boundary. All F01-F13/T1-T5 NOT_RUN by02; these are future pure-model traces, not observed management events. No synthetic BOUND certification.

## Snapshot and actual static operations

Before any live amendment change, exact accepted r2 snapshot was saved at amendment-before.md and verified b924489c166b60386b360733fcee3db5c61afa4920f797980b2ed1d72a469977/29589. Initial Get-Content -Raw through ConvertTo-Json transfer lost seven em dashes in shell output encoding, giving29575 bytes/d880b4e4588c2719c6999b90a240736d55d3f00089a407abdfb5ab3162223446. The mismatch was caught before live editing; native rg UTF-8 source read and apply_patch corrected only the new, unaccepted snapshot. Its exact final hash/size matched before the live edit. This is an observed publication-transfer correction, not a parser/runtime or permission retry; Console.OutputEncoding was never changed.

Named rg source reads, Get-FileHash/Get-Item and apply_patch document saves are the only project operations. Scoped PM state reads were context only; an earlier broad search was truncated and does not count as a full state audit. Final saved content readback and named preservation hashes are recorded in the paired report. No changed shared YAML/DECISIONS, prior02/08 artifacts,03 implementation or product files.

Historical Parser.ParseInput error `Cannot create type. Only core types are supported in this language mode.` and null AST are retained, not retried or relabeled success. No alternate parser/runtime, IPC/clock/native qualification probe, PTY/input experiment, pytest, R1-R3, VM/security/fixture/copy/build/commit/push/deploy/DB/data operation. Current02 actual management launch/input/read counts0; one execution grant remains unconsumed. FullQ0 NO_GO/NOT_RUN,12AC NOT_RUN,PROOF BLOCKED,Phase3 IN_PROGRESS; downstream scopes await their own PM gates.
