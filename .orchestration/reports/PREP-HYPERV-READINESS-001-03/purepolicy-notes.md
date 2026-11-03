# Policy-agent integration receipt (text review only)

Task PREP-HYPERV-READINESS-001, r3; requested gpt-6.1-sol/high;
actual model/reasoning unverified. Only readiness_policy.py and this optional
note were written. No fake/results/test/source/PM/Git file was written.
Actual management/native/input/PowerShell-child/runtime/parser counts: 0.
Pytest: NOT_RUN here, parent-only. Implementation is not independent acceptance.

Mandatory live instructions, PM r3 handoff, approved amendment and independent
review were read. PM handoff SHA256
ab2643150888a9cfa629aa80cb17d98a7d875c7d58f4e63affcf8cc08b966c0e;
amendment SHA256
f25122df0d90d03a76c9d64d7df216f8b90de048ea954738ce062864308da0a4.
readiness_policy.py was absent before creation. The parent owns the shared new
directory and other artifacts; this agent did not claim their absence or change
them. Runtime support remains unverified; initial host grant is exhausted.

API (no live routing):

- `PayloadModel(clock, writer, reader, attempt_id=ID).run()` returns self;
  writer receives `(label, rowstring)` including equals/JSON/LF, not raw value.
  Trace dictionaries have `actor='P'`, `event`, optional `step` and `visible`.
  `counts` are intent only; `results` and local errors are not receiver truth.
- `ClockDecision` aliases `clock_decision(now,p0,previous,deadline)`, returning
  ALLOW/LOCAL_CLOCK_ERROR/LOCAL_TARGET_REACHED. `init_deadline` returns ticks or
  raises `PolicyError(code)`. `scalar_row` returns the ASCII LF string and counts
  every row class under the same 64-row limit. BMP, pairs and lone UTF-16 units
  are preserved. `clip_prefix` appends [CLIPPED] within the 256-unit value limit.
- `ReadFailure(error_id,category,code,entry_observed=True/False)` retains exact
  local selected errors. Explicit true means injected usable fake entry. False
  and generic exceptions leave attempted read entry/count UNKNOWN even with a
  CommandNotFound/ParameterBinding marker; later accepted no-start rows can
  establish model-only NOT_RUN. First error survives secondary writer errors.
- `project_reads(events,prelaunch_rejected=False)` returns fixed R1/R2/R3 dicts
  with execution/outcome/count/value/error/reason/provenance. Only supplied
  visible P/E actual_entry/entry, complete/completion, selected_error and
  no_start/denial records contribute. Admission, intent and exit0 do not.
  Hidden local events never fill counts; unknown count is None. Caller filters
  actual receiver visibility; model pipeline acceptance is not capture proof.
- `ControllerModel(admitted=True,pins_ok=True,support_ok=True,attempt_id=ID,
  dispatch=None)` uses injected admission assertions only. Optional pure fake
  dispatch gets `(kind, arguments)`, kind launch/input. launch/response/timer/
  overflow/input_response/disarm return self. response has optional elapsed in
  milliseconds; timer boundary is 30000. input_response accepts response/error.
  Counts keys launch/input/poll; input reservation precedes dispatch and failure
  consumes it. Disarm settles timer state. Exit0 never supplies read history.
- `serialize_evidence(record,raw,summary_bytes=0)` returns JSON UTF-8 bytes.
  raw is str/bytes; valid UTF-8 is preserved, invalid bytes use a reversible
  Latin-1 map. Final escaping is budgeted, metadata is reserved before raw
  admission, omissions cannot become completeness success, ERROR is retained.
  Event provenance is C/P/E; receiver payload counts are projected from visible
  events, not supplied model counts. Missing controller counts remain null.
- `fit_publication(evidence_bytes,summary_bytes)` is inclusive: 983040 evidence
  plus 65536 summary exactly fits 1048576; either limit +1 fails. This is byte
  admission only, never completeness or behavioral PASS.

Read-only source coupling: parent readiness.ps1 was read as text, never parsed
or executed. Model follows p0/range, state-before-clock, admission writer then
clock recheck, intent increment then dispatch, returned-entry before selected
validation, non-Running stop, invalid R3 informational denial, all-row accounting
and primary-error precedence. Conservative source caught-error entry attribution
is modeled by ReadFailure(entry_observed=False). Explicit true is fake evidence
only. Model uses selected dict/list inputs; actual source wraps returned cmdlets
in one-cardinality arrays. Error prefixes use inline [CLIPPED] plus clipping
rows; parent source uses a 256-unit prefix plus clipping rows. Both mark omission.

Text-review finding for parent: the source label pattern ending in `$` may accept
a trailing LF (e.g. `A\n`) while Python fullmatch rejects it. Parent source/test
agent should close or document this exact source boundary before review. This
agent must not edit readiness.ps1 or the test adapter. No source PASS claimed.

Coordination limitation: app send_message_to_thread refused delivery to the
native ancestor and requested native collaboration messaging, which is not
exposed here. No repeat/bypass was attempted. This note/final is the receipt;
delivery is not presumed. A broad file listing encountered access denial on
existing unrelated review temporary folders; those paths were not revisited.
The absent agent-binding.js.txt was observed before parent publication, not a
permission failure or implementation verdict. No host grant was consumed.
