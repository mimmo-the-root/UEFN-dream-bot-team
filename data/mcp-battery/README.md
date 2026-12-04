# MCP battery manifests

Offline fixtures for the four waves. Built from data/mcp-tool-class.json (807 tools), the 2026-11-26 read-only battery, mcp-known-tools.json, recipes.json, data/mcp-golden.json, tools/mcp_probe_params.py output, docs/MCP-OPEN-TESTS.md, BUGS.md and DEEP-TESTS.md (parsed from UEFN_MCP_DEEP_TESTS when supplied). No editor call was made.

| Wave | Tools | What it does |
|---|---:|---|
| 1 | 72 | Broken or changed tools (failed earlier runs, renamed/retyped arguments, schema changed, open items) |
| 2 | 316 | New tools, inquiry only (read-only list/get/find/describe/query) |
| 3 | 425 | Modifying tools on a scratch level, stage then test then read-back then cleanup |
| 4 | 45 | Left over (dangerous or unknown class): listed with a reason, never run |

Fixed order: WAVE 1 broken or changed tools first; WAVE 2 new read-only tools, inquiry only; WAVE 3 modifying tools on a scratch level only; WAVE 4 dangerous or unknown tools, listed with a reason and NOT run. When a modifying or reading tool needs an asset or actor, WAVE 3 stages the fixture first, then tests the read, then removes it.

Every row carries tool, class, arguments, fixture_needs, expected_shape and reason. A WAVE 3 row also carries scratch_level, staged_fixture_first and explicit stage -> test -> read_back -> cleanup steps. A write row without cleanup is refused by tools/validate_mcp_battery.py. WAVE 4 rows carry not_run: true.

Arguments come from data/mcp-golden.json for golden tools, then from the recorded probes of tools/mcp_probe_params.py, then from recipes.json. Unrecorded schemas keep an empty object and say so in arguments_source: they must be probed before a live run. The golden set is never altered: validator checks its arguments and expected shape.

DEEP-TESTS.md rows marked rejected are treated as alive tools that only received made-up arguments, so they stay in WAVE 2 with a probe-first reason; only no_answer rows are broken and go to WAVE 1. No plan/telemetry/mcp-diff-*.json exists in this checkout, so 'schema hash changed in mcp-diff' is recorded only as a possible reason when another source actually marks the tool broken; no tool is put in WAVE 1 on a guessed diff.

Run offline validation: `python tools/validate_mcp_battery.py`. Run one wave through the existing runner with `python tools/mcp_battery.py --manifest data/mcp-battery/wave-N.json --out DIR --runner FIXTURE.py` (add `--scratch-level` only for WAVE 3, never for WAVE 4).
