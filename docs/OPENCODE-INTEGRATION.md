# OpenCode integration

OpenCode is a first-class relay worker: it takes commands with `worker: opencode` from the same mailbox as Cod, works on branch main only and reports through `Claude/relay/outbox/HEARTBEAT-opencode.md`.

## Where OpenCode keeps its messages

On this machine the storage is `%USERPROFILE%\.local\share\opencode\opencode.db` (path anonymized; the real user folder is never written to docs, logs or telemetry). It is a SQLite database with `message` and `session` tables. The telemetry reader opens it read-only and reads only `providerID`, `modelID` and token counters: `tokens.input`, `tokens.output`, `tokens.reasoning`, `tokens.cache.read`, `tokens.cache.write`. Prompt text, token values and personal paths are never printed or stored.

## Commands

1. `python tools/opencode_telemetry.py read` — print the provider, model and token totals of the newest session; safe for a quick probe.
2. `python tools/opencode_telemetry.py watch --cmd NNN-name --interval 30` — write a `worker_heartbeat` every 30 seconds while the session runs, then a `worker_end` with the token sums and one `runs.jsonl` row.
3. `python tools/opencode_telemetry.py probe --cmd NNN-name --events <temp>\events.jsonl --runs <temp>\runs.jsonl` — one heartbeat, one end and one run row for acceptance tests; use a temp folder, never a real telemetry file.

`plan/telemetry/events.jsonl` keeps `worker_heartbeat` and `worker_end` rows. `plan/telemetry/runs.jsonl` gets one row per command with `worker`, `provider`, `model`, `tokens_in`, `tokens_out` and `tokens_cache` (cache read plus cache write).

## Solo mode

`relay_plan.py --worker opencode` normally lists only OpenCode commands. When the planner creates `Claude/relay/OPENCODE-SOLO` and Cod's heartbeat is older than 10 minutes, it also starts Cod's commands marked `parallel: yes`. Commands marked `parallel: no` stay with their own worker, and the marker never lets either worker take the other's serial lane.

## One worker on main

Work happens on branch main only: one package at a time, no branches and no worktrees. `tools/check_edges.py <lab>/Claude/relay` reports the `after:` waits that name no artifact crossing between two packages.
