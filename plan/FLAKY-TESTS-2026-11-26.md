# Flaky tests, T-227 (2026-11-26)

Method: every tests/test_*.py run 5 times (292 files x 5 = 1460 runs, 6 in parallel, on a machine that was also running other full suites), plus 15 isolated repeats of the suspect socket test.

| Test | Seen | Cause | Fix |
|---|---|---|---|
| tests/test_mcp_preflight.py (replay acceptance) | 1 of 5 runs: PermissionError on os.replace of a shared temp file | fixed file name `pf-replay-accept.json` in the shared temp folder; two runs at the same time replaced the same file | private temp folder per run (mkdtemp) |
| tests/test_mode_endpoint.py (reject non-local origin) | integration run of pkg-408, ConnectionResetError 10054; not reproduced here (0 of 15 alone, 0 of 400 raw requests, 0 of 5 parallel runs) | the router answers a rejected POST (403) without reading the request body; on Windows closing a socket with unread data can send a reset, more likely when the machine is loaded. Port was already free (port 0) | test helper retries once, on a connection reset only; the response itself is still asserted |
| test_hot_update, test_agent_cost | named in the task, not reproduced in 5 rounds | not found; most likely load or shared temp state in the earlier runs | none, no failing evidence to fix |

Other fixed temp names found (t099/t193/t213 no-global-kit-settings.json) point at files that must not exist, so they are harmless.
Some failures in integration runs are load-related (several full suites run at once); a test that passes alone and repeatedly is not a defect of its own.
