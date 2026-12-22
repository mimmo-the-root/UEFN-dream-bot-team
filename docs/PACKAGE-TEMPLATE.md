# Package template — T-026 work-package contract

A work-package command file (`package-template`) is the single source of truth for one piece of
kit work shipped through a mailbox command. This document fixes its shape so every package can be
created, validated, and answered the same way.

## Command template fields

Every package command file MUST list exactly these seven fields (in this order):

- `id:`          the package id, e.g. `pkg-216`
- `title:`       one-line human-readable title for the work
- `risk:`        `low | medium | high` — shipping risk of the change
- `needs_owner:` `yes | no` — whether the package requires an owner decision before it can run
- `needs_mcp:`   `yes | no` — whether the package requires a live UEFN MCP editor connection
- `do:`          the imperative instruction text describing what to do (goal, files to read (V/wiki/hot.md first),
                 output path, acceptance command, max attempts, tier, token estimate, after)
- `report:`      what the result report must contain (e.g. "max 2 lines: output path, acceptance
                 result, PASS gate")

These optional fields follow:
- `approved:`    `yes | no` — whether the owner has approved this package to run
- `parallel:`    `yes | no` — whether this package may run in parallel with others
- `after:`       comma-separated list of package ids that must run before this one (empty allowed); a real wait also names the crossing artifact in `artifact:` on the producer and `needs:` on this package, otherwise `tools/check_edges.py` reports a false wait
- `agent:`      which agent type should carry the package out
- `lane:`       for an MCP lane package, exactly one of `L-assets`, `L-level`, `L-material`, `L-verse-ui`, `L-seq-anim`, `L-misc`
- `toolsets:`   comma-separated toolsets owned only by this package while it runs
- `model:`      provider/model pinned by `router_select`, then kept for the package
- `output:`     manifest or classification file; never a recipe write


## Output path

A package's command template lives in `Claude/relay/inbox/<pkg-id>-<task-id>-work-package.md`
relative to the lab project. The validator (`tools/check_template.py`) checks the exact file given
to it.

## NOFIT answer format

When a package cannot be fitted (it cannot run as requested), the answer MUST be exactly:

```
NOFIT
<one-line reason>
```

No other framing is allowed. A package that can run never emits `NOFIT`.

## Risky packages: acceptance tests first

A package with `risk: medium` or `risk: high` is built in this order:

1. The acceptance tests of done are written FIRST, in `tests/acceptance/test_<task>_done.py`, one test per point of done.
2. They are run and shown failing: the report carries that output. A test that already passes proves nothing about the change.
3. Only then the code is written, until they pass.

After they are committed the worker may not edit them: `tests/acceptance/` has a deny Edit rule in the worker's settings. A wrong
acceptance test is the planner's to change. `python tests/run_all.py` runs the folder with all the other tests.

## Acceptance

A package command file is accepted when `python tools/check_template.py <file>` exits 0.
Run `python tests/run_all.py` to run every acceptance test once.
