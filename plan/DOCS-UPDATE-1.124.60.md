# Docs update for release 1.124.60 (pkg-454, T-256)

Evidence: merges release/stable-1.124.59..release/stable-1.124.60, roadmap rows R13-R19, relay results. Merged check: `git merge-base --is-ancestor`. Not in the release (so only under "Next"): r1/pkg-444 trial branch, r1/pkg-431 free routing and never-paid, r1/pkg-434 publish checklist.

| File | What changed | Check |
|---|---|---|
| docs/CHANGELOG-DRAFT-1.124.60.md | new: notes for 1.124.60 plus a Next block | fixed (new) |
| CHANGELOG.md | top entry stays 1.124.59 (tests pin it); notes are in the draft | left (version rule) |
| project-template/Claude/reference/whats-new.json | generated from CHANGELOG.md, stays 1.124.59 | left (version rule) |
| KIT-VERSION | stays 1.124.59 | left (version rule) |
| README.md | no per-release text; discovery already named | current |
| docs/manual/the-console.md (+ wiki page + html) | queue depth and Backlog line added | fixed |
| docs/manual/free-models.md (+ wiki page + html) | model health table and model keeper added | fixed |
| docs/HOW-THE-RELEASE-RUNS.md | batch merge, queue refill, routing by tier and health, watchdog lines and lease, MCP queue, Architecture end to end | fixed |
| docs/manual/mcp-engine.md, spending-fewer-tokens-with-mcp.md | discovery, battery, preflight and scripts already in (R16/R17 closes) | current |
| docs/R16-MCP-TOKENS-REPORT.md, docs/R17-REPORT.md, docs/CHANGELOG-DRAFT-1.126.0.md | written by the R16/R17 close tasks | current |
| docs/RELEASE-CONTRACT.md | contract of 1.124.59 (R13/R14), checked by check_contract; no 1.124.60 contract defined | left (needs planner contract) |
| docs/RELEASE-POLICY.md, docs/MCP-PARALLEL-FREE.md | already describe policy, keeper and model health | current |
| tools/reboot_test.py + tests/test_reboot_test.py | new tool for reboot test fixtures (pkg-456/T-258) | added |
| tests/test_integrate_trial.py | trial integration test for pkg-444 | added |
| tests/test_flow_dots_default.py | dots default on even with prefers-reduced-motion | added |
| project-template/.claude/commands/kit-doctor.md | kit-doctor command doc (checks versions, hooks, backups, second brain) | added |
| docs/PUBLISH-CHECKLIST-1.124.60.md | only on r1/pkg-434 b172ff3, not in the release | left (not merged) |
| second-brain-template/wiki/kit | rebuilt with tools/build_kit_wiki.py | fixed |
| console help texts (Docs page) | queue depth already added by T-247 itself | current |
| budget governor, limit-to-free | governor already in HOW-TO-HYBRID and the contract; limit-to-free not in the release | current / left |
