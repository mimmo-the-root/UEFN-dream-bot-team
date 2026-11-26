# R17 close report: MCP discovery, test battery and recipe repair (T-189)

Release R17 (P0-R17). Numbers come from the relay results and the battery files named in each line. A number nobody measured says `not measured` and why. Nothing here is an estimate. Version bump and publication are not part of this report.

## Coverage

| What | Number | Source |
|---|---|---|
| Tools the live server lists | 807 in 24 toolsets (358 read-only, 355 write by name in the first map) | relay 007, 019 |
| Discovery runs | 3 tried: 007 first snapshot (ok), 019 remap with argument names (ok, same 807 tools, fingerprint unchanged), 005 blocked (output folder outside the project) | relay 005, 007, 019 |
| Tools the kit used by name | 340 of 807 (42.1%) after the remap; 11 (1.4%) at the first snapshot | relay 019, 007 |
| Read-only battery (T-186, branch r1/pkg-386) | 358 tools called with `{}`: 69 ok, 253 need arguments, 10 error, 20 skipped, 6 not in the live list (sum 358) | plan/telemetry/mcp-battery-2026-11-26/_index.json |
| Golden set after the battery | 21 of 30 pass, identical to the baseline (the 10 known rejects remain) | relay 386, 381 |
| Write tools on a scratch level (386b) | not measured: not run, the live package is split off | relay 386 |
| Read tools with valid arguments (386a) | not measured: not run, the server cuts its schemas at about 200 characters so the arguments must come from the editor tool list | relay 386 |
| Earlier family validation rows (Nov 4) | per family only (for example animation 154 rows: 95 answered, 28 needs-fixture, 8 shape, 23 refused); one kit-wide total not measured because the families overlap the battery | relay 036 to 048 |
| Recipes repaired by the repair tool (T-182, branch r1/pkg-397) | 5 in the test fixture (renamed arguments mapped and queued), 1 hopeless marked not working, a rerun sends nothing; 0 real recipes repaired: not measured, the two real maps had the same 807 tools so there was no diff to repair | relay 397, 019 |
| Token effect of scripts (T-178 A/B, branch r1/pkg-385) | 52 calls / 185,086 answer characters down to 5 calls / 9,658 (-94.8%); golden set 3,070,008 down to 33,574 characters (-98.9%); tokens are characters/4 estimates | relay 385 |
| Pre-flight check (T-173) and agent rules (T-176) effect | not measured: not built and merged when the A/B ran | relay 385 |

## Tools not tested, with the reason

Totals: 807 tools = 358 read-only + 411 write or scratch + 38 dangerous (relay 386).

1. 253 read-only tools: need arguments (the missing input is named in each battery file). Next: package 386a with schemas from the editor tool list.
2. 10 read-only tools: error without an open sequence or a running session (animation outliner, insights targets).
3. 20 read-only tools: skipped on purpose (heavy answers or names that change state).
4. 6 tools in the map but not in the live list: names differ in this editor build.
5. 411 write or scratch tools: not run, they need the scratch level and fixtures F1 to F10 (docs/MCP-OPEN-TESTS.md). Next: package 386b.
6. 38 dangerous tools: left untouched on purpose (crash the editor, open a blocking window or wait for the user; for example PCG DrawSpline and the SceneCapture calls).
7. Fixture-bound families from the Nov 4 validation: static and skeletal mesh tools need a mesh inside the lab (22 tools), MVVM and UI component tools need a view model asset, sequencer tools need a section and a binding. All listed in docs/MCP-OPEN-TESTS.md.

## Predecessors at the time of writing

T-172 and T-178 are In progress in the roadmap, T-186 finished Partial, T-173 and T-176 are not measured. This report closes R17 for what is measured; the planner decides whether the open parts become a new release.

## Still manual

1. Run the live fixtures package (F1 to F10), then 386a and 386b with the editor open.
2. Run `tools/repair_recipes.py --write` on a real before/after tool list the next time Epic changes the MCP.
3. Mali compiler path (OT-09, owner step in docs/MCP-OPEN-TESTS.md).
