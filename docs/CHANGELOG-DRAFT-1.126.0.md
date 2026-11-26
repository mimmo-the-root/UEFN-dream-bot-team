# Changelog draft for 1.126.0 (R17)

Draft for the planner. No version bump: CHANGELOG.md is untouched and nothing here is published. Numbers are in docs/R17-REPORT.md.

## v1.126.0 - MCP discovery, test battery and recipe repair

- [feature] MCP map: 807 tools in 24 toolsets found by two discovery runs; the second run saw no change (T-172, T-174).
- [feature] Read-only test battery: 358 tools tried, 69 answered, 253 need arguments, 10 error, 20 skipped, 6 missing; the write half is not run yet (T-186).
- [feature] Script library and A/B: 52 direct calls (185,086 characters) became 5 script calls (9,658 characters) (T-174, T-178).
- [feature] Recipe repair after an MCP diff: renamed arguments are mapped by name, a live re-check is queued, a broken recipe is marked not working (T-182).
- [docs] Open MCP tests inventory with the order, risk and fixtures of the battery (T-184); manual chapter on discovery and the battery; close report with the untested tools and the reason (T-189).
