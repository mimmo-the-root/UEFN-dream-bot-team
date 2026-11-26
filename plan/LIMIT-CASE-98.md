# T-239: the 98% window case (pkg-432)

Test: tests/test_limit_case_98.py (temp folders, fake clock, nothing live). Reset at 01:00.

| Clock | Input | Mode | Action | Reason logged | Cod (T3) | OpenCode (T1) |
|---|---|---|---|---|---|---|
| 00:30 | 50% | plan | none | (nothing) | paid | free |
| 00:50 | 90% | plan -> free | throttle | throttle_pct | - | free |
| 00:52 | 98% | free | block | block_pct (action change logged) | - | free |
| 00:54 | limit hit, reset 01:00 | free | block | limit | parked, not failed | free, never the paid plan |
| 00:59:59 | same | free | block | limit | parked | free |
| 01:00:00 | window edge, stale 98% | free -> plan | none | reset | paid again | free |

Holes fixed: no fake clock in decision/flip (now= added); the flip log had no reason; action changes inside one mode were not
logged; the way back did not remember the previous mode (a hand-set free would have been flipped to plan; now prev_mode is
kept in routing.json under governor and only that mode is restored). auto and safe stay the owner's.
