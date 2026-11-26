# Roadmap reconcile 2026-11-26 (pkg-411, T-224)

Release tip: release/stable-1.124.60 @ 98c5ff5. Suite on that tip: run_all 290/291 steps; only test_mcp_preflight fails (reproduced alone twice: PermissionError on Windows temp file, belongs to T-173).
Done rows before: 150, after: 175 (25 closed). Evidence = merge commit in release (git merge-base --is-ancestor yes) plus the named test/command passing in the full run.

| Row | Decision | Evidence |
|---|---|---|
| T-152 | closed | pkg-409 merge 8b283e5 in release; test_console_robustness_card
 ok |
| T-161 | closed | pkg-357 merge 9e68fcd in release; test_architecture
 ok |
| T-164 | closed | pkg-380 merge 3271b6a in release; test_release_wiring+test_architecture
 ok |
| T-170 | closed | pkg-337 merge 609902f in release; test_mcp_cost_report
 ok |
| T-171 | closed | pkg-373 merge 454adce in release; test_mcp_golden+test_golden_set
 ok |
| T-172 | closed | pkg-381 merge bab5a8d in release; plan/telemetry/mcp-baseline-before.json (60 calls answered, 5 numbers, date)
 ok |
| T-174 | closed | pkg-396 merge 1a1692a in release; test_mcp_scripts
 ok |
| T-176 | closed | pkg-379 merge 6e39a70 in release; suite docs lint+agent rules in coder/project-bootstrap/qa-regression/project-template CLAUDE.md
 ok |
| T-180 | closed | pkg-347 merge c0a4a97 in release; test_mcp_probe_params
 ok |
| T-181 | closed | pkg-348 merge 91c2201 in release; test_mcp_discovery
 ok |
| T-182 | closed | pkg-397 merge bb267c3 in release; test_repair_recipes
 ok |
| T-183 | closed | pkg-358 merge 3b7e404 in release; test_mcp_tool_class
 ok |
| T-184 | closed | pkg-398 merge b365905 in release; docs/MCP-OPEN-TESTS.md present with source/toolset/risk columns
 ok |
| T-185 | closed | pkg-349 merge 6e71bad in release; test_mcp_battery
 ok |
| T-190 | closed | pkg-399 merge 3bf403b in release; test_goal_spec
 ok |
| T-191 | closed | pkg-350 merge 23601fa in release; test_stall_exit
 ok |
| T-192 | closed | pkg-400 merge 004c375 in release; test_reject_unit
 ok |
| T-193 | closed | pkg-351 merge cfb9f5b in release; test_release_lessons
 ok |
| T-195 | closed | pkg-401 merge 4b86a3a in release; test_verifier
 ok |
| T-196 | closed | pkg-402 merge 86f4e14 in release; test_review_screen
 ok |
| T-197 | closed | pkg-403 merge 6074693 in release; test_map_not_manual
 ok |
| T-198 | closed | pkg-353 merge 29a4e23 in release; test_island_code_capture+test_reset_lab+license review file
 ok |
| T-199 | closed | pkg-404 merge 76f9ba2 in release; test_provider_sla+test_provider_sla_ui
 ok |
| T-214 | closed | pkg-391 merge 59542fa in release; test_claim_follows_plan+test_watchdog_parallel
 ok |
| T-216 | closed | pkg-393 merge bd8a708 in release; test_model_health
 ok |
| T-100 | left (In progress) | no package found; token check in progress |
| T-132 | left (In progress) | cherry-picks in release, safety check exit 0; suite 290/291 and T-034 owner-only note missing |
| T-138 | left (In progress) | no package yet |
| T-146 | left (In progress) | merge bcad012 in release; 2 skill parts not run |
| T-147 | left (In progress) | merge 10a482a in release; check_contract 0 but check_done_reachable FAIL (T-130) and Partial |
| T-155 | left (In progress) | merge dc2420a in release; findings F1-F3 have no BUGS.md row |
| T-166 | left (In progress) | no package sha; waits for T-165 and T-167 |
| T-173 | left (In progress) | preflight in release; test_mcp_preflight fails (PermissionError, Windows temp), replay numbers not verified |
| T-178 | left (In progress) | merge 8b81637 in release; Partial, combined effect not measured |
| T-186 | left (In progress) | merge 9cc83fc in release; write tools not run (253 read tools need arguments) |
| T-187 | left (In progress) | no package yet |
| T-218 | left (In progress) | branch r1/pkg-408 not in release, no merge |
| T-274 | left (In progress) | branch r1/pkg-472; single route in tools/model_route.py, test_model_route.py plus full suite 310/310; plan/SINGLE-ROUTE-2026-11-26.md |
| T-220 | left (In progress) | merge 6626e12 in release; Partial, live router log clean-up is an owner step |
| T-044 | left (Blocked) | Blocked, owner |
| T-168 | left (Blocked) | Blocked, owner |
| T-169 | left (Blocked) | Blocked, owner |
| T-134 | left (Planned) | Planned, owner PC Windows suite |
| T-047 | left (To do) | owner post-update check |
| T-137 | left (To do) | no package yet; starts after R13 rows |
| T-141 | left (To do) | pkg-375 merged (bfc9f0c) but docs/SKILLS-AUDIT.md does not exist |
| T-143 | left (To do) | no package yet (needs owner PC) |
| T-145 | left (To do) | pkg-376 merged (95084cc) but result Partial (4 analysis sources without record) |
| T-150 | left (To do) | pkg-374 merged (19d6017) but DECISIONS.md has no dated line for the targets |
| T-151 | left (To do) | owner executor |
| T-177 | left (To do) | no package yet (live editor run) |
| T-179 | left (To do) | no package yet |
| T-188 | left (To do) | no package yet |
| T-189 | left (To do) | no package yet |
| T-202 | left (To do) | no package yet |
| T-203 | left (To do) | no package yet |
| T-207 | left (To do) | no package yet |
| T-219 | left (To do) | branch r1/pkg-395 (24c01ea) not in release, no merge |
