# R16 report: spending fewer tokens with MCP (T-179)

Sources: relay results 373, 381, 384, 385, 386; `plan/telemetry/mcp-baseline-before.json` (branch r1/pkg-381), `plan/telemetry/mcp-after-comparison.json` (r1/pkg-385), `plan/telemetry/mcp-battery-2026-11-26/` (r1/pkg-386). Live editor, project root_example_lab. Tokens = characters / 4, an estimate; the token console is shared by all sessions of the PC, so it is not a per-set number.

## Numbers and decision per change

| Change (task) | Measured | Number | Decision |
|---|---|---|---|
| Safe set (T-171, pkg 373) | 30 recipes, offline runner, 252/252 tests; golden shapes are inferred, not recorded answers | n/a | Keep (yardstick) |
| Baseline (T-172, pkg 381) | run 2026-11-25 23:57; 60 calls answered, none lost | as written 30 calls, 13 rejected, 3,071,000 chars (about 767,750 tokens); names fixed 10 rejected, 3,070,008 chars; one tag list 2,871,529 chars (94%); console delta 934,210 (shared) | Reference |
| Pre-flight and retry brake (T-173, pkg 346) | not measured: merged after the live run | not measured | Keep, pending its own A/B and the planner approval of the protected files |
| Script library (T-174) | A/B on 5 scripts, 0 rejected | 52 calls / 185,086 chars to 5 calls / 9,658 chars (-94.8%); real task, 15 actors: 46 calls / 96,062 chars to 1 call / 4,095 | Keep |
| Recipe search (T-175) | 10 sample questions return at most 10 lines | no token number | Keep |
| Filter and script rules (T-176) | not measured as a rule; the filtered tag list is the proof | tag list 2,871,529 to 8,056 chars (-99.7%) | Keep |
| Golden set after (T-178, pkg 385) | live, same 30 calls, 10 known rejects kept both sides | 3,070,008 to 33,574 chars (-98.9%), 30 to 27 calls (about 767,502 to 8,393 tokens) | Keep: acceptance of at least 30% is met and answered calls still pass |
| Script live check (T-177) | not done as its own task | not measured | Open |
| Read-only battery (pkg 386) | 358 tools tried with {}: 69 ok, 253 need arguments, 10 error, 20 skipped, 6 not in the live list; golden set rerun identical to the baseline | no token number | Info |

Note: the filtered tag list is 8,016 characters in the result of pkg 385 and 8,056 in the comparison table; both are quoted from their source and the 40-character gap is not explained.

## Not measured, with the reason
- Pre-flight hook and agent rules: they were not merged when the live run was made.
- Tokens per set from the console: shared by every session of the PC.
- 10 golden calls still rejected: need fixture assets (Assets_X, DT_X) in the lab and bCaseSensitive for Grep.
- 253 read tools that need arguments: the server cuts its schema at about 200 characters (follow-up 386a); write tools on a scratch level (386b).

## Protected-file approval
The pre-flight work changed protected hook files. No planner approval is recorded in `docs/DECISIONS.md` or `plan/FEEDBACK-FROM-COD.md`; this report does not invent one. The planner records it as a dated line in `docs/DECISIONS.md` when it integrates.
