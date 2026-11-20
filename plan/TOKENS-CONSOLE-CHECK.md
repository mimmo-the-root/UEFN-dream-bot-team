# Console Token Count Check (T-034)

## Q1: What is the Console's `/tokens` endpoint supposed to return?
The Console's `/tokens` endpoint reads `Claude/logs/agent-console-tokens.json` and returns a JSON object with:
- `input`: total input_tokens
- `output`: total output_tokens
- `cache_read`: total cache_read_input_tokens
- `cache_creation`: total cache_creation_input_tokens
- `total`: sum of all four fields

This file is written by `agent-console-tokens.sh` / `agent-console-tokens.ps1` (PostToolUse hooks) which incrementally parse the session transcript and sum the usage object on each assistant message.

## Q2: Where does the Router get its numbers from?
The Dream Router (`user-level-hooks/dream_router.py`) writes monthly totals to `usage.json` and 72-hour rolling totals to `usage-72h.json`. Its `/router/state` endpoint returns aggregated per-model totals from `usage.json` (line 1889). The router's `record_usage` combines `cache_read_input_tokens` + `cache_creation_input_tokens` into `input` (line 1850):
```python
record_usage("claude-plan", model, 
    use.get("input_tokens", 0) + use.get("cache_read_input_tokens", 0) + use.get("cache_creation_input_tokens", 0),
    use.get("output_tokens", 0))
```

## Q3: How do the two differ?
- **Console**: tracks 4 separate counters (input, output, cache_read, cache_creation). `total = input + output + cache_read + cache_creation`
- **Router**: combines cache_read + cache_creation INTO `input`. Router's `input` already includes cache tokens; its `output` is just output_tokens.
- **Mismatch**: If you compare Console `total` vs Router `input + output`, they differ by the cache tokens being double-counted (Console adds them separately, Router already folded them into input).

## Q4: What would a "check" look like in code?
A check script that:
1. Reads Console's `agent-console-tokens.json`
2. Fetches Router's `/router/state` 
3. Computes expected router totals: `expected_input = console.input + console.cache_read + console.cache_creation`, `expected_output = console.output`
4. Compares with actual router totals (summed across all models)
5. Returns pass/fail within a small tolerance (e.g., 50 tokens for rounding/timing)

## Q5: Where should this check run?
- As a standalone test in `tests/test_console_token_check.py` (runs via `python tests/run_all.py`)
- Optionally: as a periodic background check in the console server (like the token ledger polling)
- Not as a hook (hooks must never block tool calls)

The kit bug: Console's `total` field includes cache_read + cache_creation separately from input, but the Router already merged them into input. The fix is ensuring the check compares correctly: console_total ≈ router_total_input + router_total_output, where router_total_input already contains cache tokens.

## DECISION
Implemented `tools/console_token_check.py` + `tests/test_console_token_check.py`. Tests pass. The check correctly accounts for the router combining cache tokens into input.
