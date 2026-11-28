# Bug backlog and bug-fixing roadmap

## Bug-fixing roadmap (in priority order)
1. (empty)

## Backlog

<!-- FORMAT CONTRACT (the Agent Console reads exactly this; the format check runs after every edit):
     Table columns in this order: Title | Where | Severity | Probable cause | Status.
     The Title cell starts with the id: "B-<3 digits>: short title" (ids never reused). Severity: blocking / major /
     medium / minor. Status starts with Open / In progress / Fixed / Closed (a note may follow).
     New bugs are rows in THIS table (or the same-format table under "Newly reported"), never prose lists.
     EVERY bug is recorded here BEFORE it is fixed, whatever found it (owner, playtest, compiler, audit, reviewer).
     A fixed bug is never deleted: Status goes Fixed, then Closed after verification; if it comes back, reopen the same id.
     Put the related task and release in the Where cell when known (e.g. "T-012, P0-R1"). -->

| Title | Where | Severity | Probable cause | Status |
|---|---|---|---|---|
| B-001: CI and the tests use two different script folders | T-198, P0-R18 | major | `tool/` and `tools/` both existed on the same branch | Closed by T-198 (249/249); planner verifies |
| B-002: the island code hook had no test | T-198, P0-R18 | medium | the hook was shipped without a standalone check | Closed by T-198 (249/249); planner verifies |
| B-003: the kit had no bug backlog of its own | T-198, P0-R18 | minor | only the project template shipped a BUGS.md | Closed by T-198 (249/249); planner verifies |
| B-004: the license review was missing from the plan | T-198, P0-R18 | minor | notices and the source audit had no review page | Closed by T-198 (249/249); planner verifies |
| B-005: plain pytest ends in INTERNALERROR | T-198, P0-R18 | medium | older standalone tests call `sys.exit()` at import time | Closed by T-198 (249/249); official runner documented |
| B-006: a clean Lab restore could mirror a mismatched zip | T-198, P0-R18 | blocking | the file count was checked after `/MIR`, not before | Closed by T-198 (249/249); guard added before `/MIR` |
| B-007: Cod activity and lease renewal can belong to another session | T-310, P0-R21 | major | the activity hook falls back to the newest file in `relay/running` and renews every Cod package, so tool calls from another session keep a stale lease alive | In progress - B-007 |

## Newly reported (to be triaged)
(none)
