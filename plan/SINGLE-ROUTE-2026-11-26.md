# Single model decision point (T-274, pkg-472)

## What changed
- `tools/model_route.py` is now the one place that reads the mode files and the budget governor. `current_route()` returns one route, writes `logs/current-route.json` on every call, keeps the last route as `stale` if the decision fails, and never returns a paid id in a free route.
- `tools/watchdog.py` no longer reads mode files, calls the governor, or chooses a model itself. Both Cod starts and OpenCode wakes use the route's CLI and model, and each start log line carries `route.source=model_route` and `route.reason=...`.
- `tools/model_keeper.py` probes only the free model chosen by the route; it no longer decides its own run model.
- `tools/golden_nightly.py` can run from `--lab`, where the route supplies the free model and `--model` is refused instead of choosing a second route.
- `tools/free_tokens.py` reads `current-route.json` instead of the router home mode file, so free-provider names come from the same decision.
- The router serves `/router/current-route` and the Models and Architecture pages show the same route, including stale and reason.

## Before and after
| Place | Before | After |
|---|---|---|
| Cod start | watchdog read mode, governor and health, then chose CLI/model | `current_route()` result used as-is; parked and held are logged without a start |
| OpenCode wake | watchdog called the governor again and labelled its own provider | route CLI/model used as-is; wake log carries source and reason |
| Keeper | free-only guard picked its own probe model | probes the route's free model only |
| Golden nightly | required a hand-written `--model` list | `--lab` takes the route model; hand-written list is refused with `--lab` |
| Free token count | read the router home mode file | reads `current-route.json` |
| Console | showed router mode only | shows provider, model, mode, stale flag and reason from the route |

## Proof
- `python tests/test_model_route.py` covers free mode, governor flip and reset, paid mode, failing health, stale fallback and the single-reader grep check.
- `python tests/run_all.py` passed 310/310 steps on branch `r1/pkg-472`.
