# Same purpose, second and final allowed fake invocation

Attempt01 EXIT_OBSERVED / exit0 /148PASS is preserved byte-exact in its own
inputs, stdout/stderr, XML, saved source/test snapshots and verification.
No attempt history/count or old authority is reset. The first manifest remains
the historical pre-delta manifest; its live source/test entries describe the
first input, not final live files after this substantive change.

Static finalization found that, after partial CloseHandle failure, a later poll
could query a session whose root/Job handles had already closed. It would fail
UNKNOWN, but should be refused before any native call. The fix adds a wrapper
close-attempt guard and concrete owned-session guard after any close attempt.
The pending unresolved handles/history are preserved. Cancellation/query cannot
reuse partly closed sessions. No additional real operation or integration.

One final regression case checks wrapper query refusal and concrete fake
observe/cancel refusal after partial close, with unchanged API call history and
retained failed handle. Source/test genuinely change; same revision/purpose,
attempt02/max2, not a renamed/reset cycle. Attempt01 is known stopped before
attempt02. Parent sole runner, exact same projectvenv/environment/test file.
Only numbered second evidence names are new; no first evidence is overwritten.
No third invocation is permitted in this cycle, even if attempt02 fails.
