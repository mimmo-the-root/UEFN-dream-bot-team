# Reboot test 2026-11-26

Samples: 2. Fixture data supplied with --samples, not a live run. No process was stopped, moved or deleted.

## Worker idle with ready work > 10 min

- none

## Red rows without a reason

- none

## Done count over time

- 42 -> 43

## Refills

- 2026-11-26 12:00:00 | refill: created 460-a worker=cod T-460
- 2026-11-26 12:02:00 | refill: created 461-o worker=opencode T-461

## Integrations

- 2026-11-26 12:01:00 | integrate: ok
- 2026-11-26 12:03:00 | integrate: ok

## PASS/FAIL criteria

- PASS: idle (max idle 9 min with ready 2)
- PASS: red rows (0 unexplained)
- PASS: done count (42 -> 43)
- PASS: refills (2)
- PASS: integrations (2 ok)

RESULT PASS 5/5
