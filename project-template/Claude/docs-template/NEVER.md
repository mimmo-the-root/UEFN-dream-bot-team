# NEVER — durable dead ends

This file is executable: `Claude/hooks/learn_nudge.py` reads the active rows. Add a row only after the same failure repeats; this is not a wish list. Keep every row to one line.

| ID | Dead end | Trigger | Do instead | Added |
| --- | --- | --- | --- | --- |
| N-001 | Do not retry the same failed check unchanged | the same expected / seen result returns twice | stop, report the dead end in one line and ask for a decision | 2026-11-24 |
| N-002 | Do not start a second relay run while a package is running | inbox has a package and outbox has no result for it | close real results first, then claim one package | 2026-11-24 |
| N-003 | Do not restart a passed gate after a later node fails | a frozen PASS hash exists | rerun only the failing node | 2026-11-24 |

Weekly check: once every 7 days, learn_nudge asks for one line of review. Add a row only for a repeated, proven failure.
