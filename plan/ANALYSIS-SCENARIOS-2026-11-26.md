# Scenario analysis: Cod master, OpenCode optional (T-284 / pkg-482)

Date: 2026-11-26
Scope: read-only analysis of three worker scenarios in temporary copies. No kit file changed.

## Verdict

- `[measured]` Scenario A (Cod only) works for the Cod queue in paid/plan route; it does not have a clean OpenCode-off path.
- `[measured]` Scenario B (Cod + OpenCode) is the only scenario where every component has a matching lane.
- `[measured]` Scenario C (OpenCode only) can wake OpenCode for `worker: opencode` packages, but setup still requires Cod and orchestration still creates Cod packages.
- `[static]` No sentence in README, INSTALL, SETUP-GUIDE or docs explicitly says “OpenCode is required” or “Cod is optional”. The problem is omission, Claude-only setup wording, and hard-coded defaults in code/console.
- `[measured]` Scenario harness ran in temp labs only; real lab mailbox files were not edited by hand.

## Scenario x component matrix

Legend: PASS = usable in the scenario; WARN = works with a visible false alarm/manual step; FAIL = blocked by a hard-coded assumption.

| Component | A: Cod only, no OpenCode | B: Cod + OpenCode | C: OpenCode only, no Cod |
|---|---|---|---|
| Install script `user-level-hooks/kit_install.py` | PASS for Cod; no OpenCode install path. `[static]` lines 121-145: copies 288 kit files, no worker selection; dry-run still creates `Content/` | WARN: installs Cod/Claude profile files, OpenCode setup stays manual (`docs/OPENCODE-INTEGRATION.md`) | FAIL: no OpenCode-only install path; profile flow is `~/.claude` and `claude` |
| First-run wizard `user-level-hooks/kit-sync-global.py`, `project-template/Claude/SETUP-INSTRUCTIONS.md` | PASS | WARN: wizard is Claude-only; OpenCode starts later | FAIL: wizard asks via Claude-only AskUserQuestion and instructs `claude` from `Content/` |
| `project-template/Claude/hooks/relay_plan.py` | PASS: Cod packages start (`run_now: 001-cod-only.md`) | PASS: measured `start: 002-cod.md` for Cod and `start: 003-opencode.md` for OpenCode; serial lanes stay separate | WARN: OpenCode packages start, but Cod packages cannot be taken unless `OPENCODE-SOLO` exists and Cod heartbeat is stale |
| `tools/watchdog.py` | WARN/FAIL:Cod package would start, but default free CLI is OpenCode (`tools/watchdog.py:62`) and default route uses `free_cmd` for free/T1/T2 (`tools/model_route.py:170-188`) | PASS with caveat: watchdog starts Cod; OpenCode wake is separate and heartbeat-gated (`tools/watchdog.py:550-608`) | WARN/FAIL: dry-run “would wake opencode (1 waiting, heartbeat 60 min old)”, but Cod packages are outside its lane |
| `tools/orchestrate.py` | FAIL if roadmap has `[OpenCode]` rows: measured it creates an OpenCode package even in A | PASS: measured one Cod package and one OpenCode package | FAIL: measured it creates two Cod packages from `[Cod]` and `[Claude]` rows (`tools/orchestrate.py:395-407`) |
| `tools/model_route.py` | WARN: default worker and lab path are Cod/Claude (`tools/model_route.py:64,109,217-223`) | PASS: route is per call; watchdog gives Cod CLI and OpenCode CLI separately (`tools/watchdog.py:786-788,605-608`) | WARN: route itself is worker-neutral when caller supplies worker, but default is Cod |
| Budget gate `tools/budget_governor.py`, `tools/budget_decide.py` | PASS: worker-neutral (`tools/budget_governor.py:110-117`) | PASS | PASS |
| Console pages / queue depth | WARN: OpenCode card is red while idle; Cod alert appears even with no Cod work (`project-template/Claude/hooks/architecture_data.py:451-472`) | PASS with two workers; alert text is still Cod-centric | WARN: Cod card red and Cod alert persist; page text says “Claude Code is working on it” |
| Doctor / health (`kit_doctor.py`, parity/lint) | WARN: doctor checks files, not worker availability; no warning that OpenCode is absent | WARN: no check that both workers are actually installed | WARN: no OpenCode-only setup check |
| Docs / installer text | FAIL clarity: README does not mention OpenCode; setup is Claude-only | WARN: only `docs/OPENCODE-INTEGRATION.md` explains the second worker | FAIL clarity: no documented OpenCode-only setup |

## Measured scenario tests

Fixtures were temporary `A/B/C` labs with `test.uefnproject`, `Claude/docs/ROADMAP.md` rows `[Cod]`, `[OpenCode]`, `[Claude]`, one package per scenario, fresh Cod heartbeat in A/B, fresh OpenCode heartbeat in B, stale OpenCode heartbeat mtime in C. Commands were wrapped with `tools/progress_beat.py --wrap`; no long command ran bare.

| Scenario | Test | Observed |
|---|---|---|
| A | `relay_plan.py --worker cod` / `--worker opencode` | Cod: `run_now: 001-cod-only.md`. OpenCode: no start, `other_workers: {cod: 1}` |
| A | `watchdog.py --dry-run` | `would start 001-cod-only | cod=idle` |
| A | `orchestrate.py --dry-run` | Created Cod T-001, OpenCode T-002, Cod T-003; no worker-capability filter |
| A | `queue_depth.py`, `worker_alerts()` | OpenCode level `red`; alert only for Cod: “Cod has no recorded activity while 3 tasks are open” |
| B | `relay_plan.py --worker cod` / `--worker opencode` | Cod: `start: 002-cod.md`. OpenCode: `start: 003-opencode.md` |
| B | `watchdog.py --dry-run` | `would start 002-cod | cod=idle`; OpenCode wake is heartbeat-gated and not exercised in dry-run |
| B | `orchestrate.py --dry-run` | Created one Cod package and one OpenCode package |
| B | `queue_depth.py` | Both levels `orange`, one ready package each |
| C | `relay_plan.py --worker opencode` | `run_now: 004-opencode-only.md`; Cod worker saw no start |
| C | `watchdog.py --dry-run` | `IDLE (inbox empty); would wake opencode (1 waiting, heartbeat 60 min old) | cod=idle` |
| C | `orchestrate.py --dry-run` | Created Cod T-001, OpenCode T-002, Cod T-003; `[Claude]` rows are reassigned to Cod |
| C | `queue_depth.py`, `worker_alerts()` | Cod level `red`; OpenCode level `orange`; alert still only says Cod has no activity |
| All | `kit_doctor.py --project <temp>/project` | Worker-neutral file checks; no worker availability finding |
| A | `kit_install.py --dry-run` | `dry-run: 288 file(s) would be copied ... (nothing written)`; no worker choice in output |

## Failing points and hard-codes (file:line)

1. `user-level-hooks/kit_install.py:121-145`: no `--worker` or OpenCode profile path; dry-run still calls `os.makedirs(content)`.
2. `user-level-hooks/kit-sync-global.py:2-4,60-69`: global hook lives in `~/.claude/hooks`; first-run uses Claude-only `AskUserQuestion` and tells the session to read `SETUP-INSTRUCTIONS.md`.
3. `project-template/Claude/SETUP-INSTRUCTIONS.md:1,16-18,21-25`: instructions are “for you, Claude”; setup must run as `claude` from `Content/`.
4. `docs/manual/quick-start.md:10,21-22,26,29,33,37-38`: “Let UEFN talk to Claude”, copies only to `~/.claude`, `claude mcp add`, `claude mcp list`, and `start claude`.
5. `docs/manual/install.md:12-13,58`: table says the user starts `claude`; phase 1 “registers it with Claude”; phase 2 “start `claude`”.
6. `README.md:6,10,43,60`: badge says “Claude Code kit”; intro says “Claude Code kit”; “you do not use Claude Code” is stated as a reason not to need the kit; pilot says “open Claude Code in its Content folder”.
7. `project-template/Claude/hooks/relay_plan.py:52,122-132,145-147,248`: default worker is cod; solo mode for OpenCode depends on `OPENCODE-SOLO` plus stale Cod heartbeat; CLI default worker is cod.
8. `docs/OPENCODE-INTEGRATION.md:3,19`: OpenCode is “first-class” and solo mode is conditional; no statement that Cod is the master and OpenCode is optional.
9. `tools/watchdog.py:61-62,170-188,786-812`: default free CLI is `opencode run`; free route uses `free_cmd`, so A has no Cod-only free command unless caller overrides it.
10. `tools/watchdog.py:550-608,831-835`: OpenCode wake only checks `worker: opencode` packages and heartbeat; no “OpenCode disabled” state in A.
11. `tools/orchestrate.py:321-343,395-407,553-555`: creates both worker lanes; `[Claude]` rows become Cod packages; unknown worker defaults to cod.
12. `tools/model_route.py:64,109,170-188,217-223`: default worker cod; lab fallback `CLAUDE_PROJECT_DIR/Claude`; free/T1/T2 route uses the caller’s `free_cmd`.
13. `tools/budget_governor.py:19-20,110-117`: budget mode is worker-neutral and cannot express “only Cod” or “only OpenCode”.
14. `project-template/Claude/hooks/architecture_data.py:451-472`: Cod alert is raised from `logs/cod-activity.jsonl`; OpenCode uses a separate heartbeat alert; no worker-capability concept.
15. `project-template/Claude/hooks/queue_depth.py:2-7,24,153`: console always has exactly `("cod", "opencode")` workers.
16. `project-template/Claude/hooks/agent-console-docs.html:1329,1358,1489,1497-1498`: user-facing status says “Cod is working”, “when Claude Code marks it”, and “Claude Code is working on it”.
17. `project-template/Claude/hooks/agent-console-flow.html:504,542-544,670`: flow has free/OpenCode nodes but tells the owner to “Close and reopen Claude Code on this project”.
18. `project-template/Claude/relay/RELAY-README.md:1,11,24,104`: mailbox is described as planner to “Claude Code next to the editor”; Cod heartbeat is the default; OpenCode is downstream.
19. `project-template/Claude/relay/OPENCODE-WORKER.md:2,13,25,36`: OpenCode is “the second worker”; feedback goes to `FEEDBACK-FROM-COD.md` with a prefix; solo mode repeats the stale-Cod-heartbeat rule.
20. `docs/RELEASE-POLICY.md:3,6`: presents Cod and OpenCode as peers and sends both to `FEEDBACK-FROM-COD.md`.
21. `docs/START-COD.md:1-10`, `docs/HOW-TO-HYBRID.md:21-24`: Cod/Claude CLI flags and Models box are correct for Cod but say nothing about OpenCode-only owners.

## Sentences presenting OpenCode as required or Cod as optional

- `[measured]` Focused searches over README, SETUP-GUIDE, `docs/`, `project-template/`, console HTML and Python sources found no sentence with the meaning “OpenCode is required” or “Cod is optional”.
- `[measured]` Unrelated “optional/not required” matches were about the second brain, API key, UI kit, Fab checks or the `caveman` plugin; they are not worker statements.
- `[static]` The opposite problem exists: README omits OpenCode entirely; setup/docs and console copy default to Claude Code/Cod; `docs/OPENCODE-INTEGRATION.md` calls OpenCode “first-class” but never says it is optional.
- `[static]` Worker hierarchy is encoded instead of documented: Cod is default in `relay_plan.py:52,248`, `watchdog.py:61-62,892`, `model_route.py:64,109,223` and `orchestrate.py:553-555`; OpenCode is an optional second lane in `OPENCODE-WORKER.md:2` and `OPENCODE-INTEGRATION.md:19`.

## Exact wording changes proposed

These are proposals only; no kit file was edited.

| File:line | Current idea | Proposed replacement |
|---|---|---|
| `README.md:6` | Badge label “Claude Code kit” | `![Claude Code + OpenCode kit]` (keep the existing badge URL unchanged) |
| `README.md:10` | “free, open-source Claude Code kit” | “free, open-source kit for Claude Code and OpenCode. Cod (Claude Code) is the default worker; OpenCode is optional.” |
| `README.md:43` | “You do not use Claude Code...” | “You do not use Claude Code or OpenCode, or you want no extra files in your project.” |
| `README.md:60` | “open Claude Code in its Content folder” | “open a Cod session in its Content folder; OpenCode-only owners must first create the mailbox with Cod (see OpenCode integration)” |
| `docs/manual/quick-start.md:10` | “Let UEFN talk to Claude.” | “Let UEFN talk to your worker (Cod by default, OpenCode optional).” |
| `docs/manual/quick-start.md:21-22` | Copy only into `~/.claude/...` | “For Cod, copy ... into `~/.claude/...`. For OpenCode-only setups, follow OpenCode integration for the worker profile; the project files are the same.” |
| `docs/manual/quick-start.md:26,29` | `claude mcp add` / `claude mcp list` | “For Cod, run `claude mcp add ...` and check with `claude mcp list`; for OpenCode, register the same server with your worker before continuing.” |
| `docs/manual/quick-start.md:33,37-38` | “open a session” / “start `claude`” | “start a Cod session with `claude`; OpenCode-only owners use the manual setup in OpenCode integration” |
| `docs/manual/install.md:9-13` | “You start `claude` from” / “registers it with Claude” | “You start Cod (Claude Code) from” / “registers the server with Cod; OpenCode can join the same mailbox later” |
| `docs/manual/install.md:17` | Phase 1 steps apply to all | Add: “These steps install Cod. OpenCode is optional and is added after the project mailbox exists: see `docs/OPENCODE-INTEGRATION.md`.” |
| `docs/manual/install.md:58` | “start `claude` and say: ...” | “start Cod with `claude` and say: ...” |
| `SETUP-GUIDE.md:6` | “start a session in a project” | “start a Cod session in a project” |
| `project-template/Claude/SETUP-INSTRUCTIONS.md:1` | “for you, Claude, to read and execute” | “for you, Cod (Claude Code), to read and execute; OpenCode is optional and starts after this setup” |
| `docs/OPENCODE-INTEGRATION.md:3` | “OpenCode is a first-class relay worker” | “OpenCode is an optional relay worker. Cod is the default worker; OpenCode takes only packages marked `worker: opencode`.” |
| `docs/OPENCODE-INTEGRATION.md:19` | Solo mode rule | Add: “OpenCode-only projects must still be installed once with Cod, then keep Cod idle so the marker can let OpenCode take Cod’s parallel packages.” |
| `project-template/Claude/relay/RELAY-README.md:1` | “between the planner ... and the worker (Claude Code next to the editor)” | “between the planner and the primary worker Cod (Claude Code next to the editor); optional OpenCode workers use the same mailbox” |
| `project-template/Claude/relay/OPENCODE-WORKER.md:2` | “You are the second worker...” | “You are the optional second worker...” |
| `docs/RELEASE-POLICY.md:3,6` | “Cod and OpenCode work fast and alone” | “Cod is the default worker and OpenCode is optional; both work fast and alone. Both write lines to `FEEDBACK-FROM-COD.md`, with OpenCode-prefixed lines when OpenCode writes.” |
| `docs/START-COD.md:10` | “Other arguments are passed on to claude.” | “Other arguments are passed on to the Cod CLI (currently `claude`).” |
| `docs/HOW-TO-HYBRID.md:21-24` | Models page box “How Cod works” | Keep, and add: “These modes control Cod. OpenCode model choice is separate and is recorded in OpenCode telemetry.” |
| `docs/manual/the-console.md:38` | “Cod and OpenCode cards each show...” | “When OpenCode is installed, its card shows...; otherwise the OpenCode card is hidden or marked off.” |
| `project-template/Claude/hooks/agent-console-docs.html:1358,1489,1497-1498` | “Claude Code is working on it” / “waiting for Claude Code” | “Cod is working on it” / “waiting for Cod” |
| `project-template/Claude/hooks/agent-console-flow.html:670` | “Close and reopen Claude Code on this project...” | “Close and reopen your worker session on this project (Cod: Claude Code; OpenCode: `opencode run`)...” |
| `project-template/Claude/hooks/architecture_data.py:460` | “Cod has no recorded activity while %d tasks are open” | “Cod has no recorded activity while %d Cod tasks are open (OpenCode tasks are listed on the OpenCode card)” |

## Proposed scenario tests per case

1. **A, Cod only.** Add a worker-capability setting (proposal only, not implemented): `cod: up`, `opencode: off`. Expected: `relay_plan --worker cod` starts Cod packages; watchdog uses a Cod-capable free command (`claude -p ...` through the router, not bare `opencode run`); orchestrate creates no `[OpenCode]` packages; console hides or marks OpenCode off; doctor reports `opencode=off`. Proof: repeat A with `--dry-run`; watch for no “would wake opencode” and no OpenCode package creation.
2. **B, both.** Expected: B already passes measured relay_plan/orchestrate/queue checks. Add one regression: install dry-run plus `docs/OPENCODE-INTEGRATION.md` wording must say OpenCode is optional and Cod is default. Proof: relay_plan returns one Cod and one OpenCode start; queue_depth shows both orange; console has no false Cod alert when Cod activity is fresh.
3. **C, OpenCode only.** Expected: first-run can be completed without `claude`, or the docs state the one-time Cod setup explicitly; orchestrate creates no Cod packages when `cod: off`; watchdog does not try `claude`; console hides or marks Cod off. Proof: repeat C with `cod: off`; relay_plan opencode starts the package; watchdog wake says “would wake opencode”; no Cod package is created and no Cod alert is shown.

## Verification

- `[measured]` Temp fixtures and scenario harness ran only under the approved temporary folder; no real relay mailbox file was touched.
- `[measured]` `git status --short` in `C:/UEFNDreamTeamBot/.par/482` was clean before the report was written.
- `[measured]` No tools, hooks, config, tests, installer, docs, README, watchdog, orchestrate or pipeline guardian file was edited.
- `[measured]` Privacy scan run before commit; personal identifiers were anonymized in all written artifacts.
