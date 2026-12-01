# Reconcile report: packages 494..525

Stable branch: `release/stable-1.124.60`

| pkg | where | lease | attempt | calls | result file | result branch+commit | git log --grep (newest, +others) | ancestor of stable | only on side branch |
|---|---|---|---|---|---|---|---|---|---|
| 494 | done | running | 3 | 1 | yes | r1/pkg-494-integrated 04631f2 | 562d420 (+19) | yes | no |
| 495 | abandoned | abandoned | 3 | 235 | no | - | 8b3454f (+3) | no | yes: pkg-511-relay-after,r1/pkg-495-cleanup |
| 496 | done | running | 3 | 55 | yes | r1/pkg-496 a689819 | 1e2cf5a (+1) | yes | no |
| 497 | done | claimed | 1 | 0 | yes | - | - | - | - |
| 498 | done | running | 2 | 133 | yes | r1/pkg-498 0f1cc4a | 0f1cc4a (+0) | no | yes: r1/pkg-498 |
| 499 | done | running | 1 | 4 | yes | r1/pkg-499 796bda3 | 3278d5b (+0) | yes | no |
| 500 | done | running | 1 | 1560 | yes | r1/pkg-500 1fb1270 | 1fb1270 (+2) | yes | no |
| 501 | done | claimed | 1 | 0 | yes | - | - | - | - |
| 502 | none | - | - | - | no | - | - | - | - |
| 503 | later+abandoned | claimed | 3 | 0 | no | - | d090547 (+0) | no | yes: c1-implement |
| 504 | abandoned | abandoned | 3 | 69 | no | - | - | - | - |
| 505 | done | running | 1 | 1 | no | - | 73c61f8 (+0) | no | yes: r1/pkg-505,r1/pkg-506 |
| 506 | later | running | 2 | 152 | no | - | - | - | - |
| 507 | later | running | 1 | 42 | no | - | - | - | - |
| 508 | later | running | 1 | 8 | no | - | - | - | - |
| 509 | inbox | - | - | - | no | - | - | - | - |
| 510 | abandoned | abandoned | 3 | 0 | no | - | - | - | - |
| 511 | none | claimed | 3 | 0 | yes | - | - | - | - |
| 512 | done | requeued | 1 | ? | yes | r1/pkg-512 4a867b5 | 4a867b5 (+0) | no | yes: r1/pkg-512 |
| 513 | done | - | - | - | yes | r1/pkg-513 cb3c224 | - | no | yes: r1/pkg-513 |
| 514 | inbox | - | - | - | no | - | - | - | - |
| 515 | abandoned | abandoned | 3 | 0 | no | - | - | - | - |
| 516 | later | - | - | - | no | - | - | - | - |
| 517 | abandoned | abandoned | 3 | 0 | no | - | - | - | - |
| 518 | done | - | - | - | yes | - | c188fdb (+0) | yes | no |
| 519 | abandoned | abandoned | 3 | 0 | no | - | 053c540 (+1) | yes | no |
| 520 | abandoned | abandoned | 3 | 0 | no | - | - | - | - |
| 521 | later | - | - | - | no | - | - | - | - |
| 522 | inbox | - | - | - | no | - | - | - | - |
| 523 | later | - | - | - | no | - | - | - | - |
| 524 | later | - | - | - | no | - | - | - | - |
| 525 | running | claimed | 2 | 0 | no | - | - | - | - |
