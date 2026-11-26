# Closing note: stable baseline 1.124.58 (pkg-424, T-231, row T-137)

Date: 2026-11-26. No tag, no push, no version change.

## Release tips (read with git rev-parse)
- release/stable-1.124.58 = d7bb3a1
- release/stable-1.124.59 = 07d171e
- release/stable-1.124.60 = 2b29bee
- local main = ba0d435, which does NOT contain release/stable-1.124.58 (merge-base --is-ancestor: no)
- tags: only stable-1.124.58-candidate exists; stable-1.124.58 does not

## Evidence for the dependencies of T-137 (git merge-base --is-ancestor, sha vs release branch)
| Row | Sha | .58 | .59 | .60 | Decision |
|---|---|---|---|---|---|
| T-128 | 61fb005 | yes | yes | yes | Done, verified |
| T-129 | 4225abc | yes | yes | yes | Done, verified |
| T-130 | 08c6b81 | NO | yes | yes | Done, in .59 (left to 1.124.59) |
| T-131 | baa4495 | yes | yes | yes | Done, verified |
| T-132 | b005c2e, cf117cc | yes | yes | yes | In progress: commits are in .58, but the row still waits for a green suite item and the T-034 owner-only note |
| T-133 | 18db10c | NO | yes | yes | Done, in .59 (left to 1.124.59) |
| T-134 | - | - | - | - | Planned, carried to R14 (owner Windows PC) |
| T-135 | 0e50eed | yes | yes | yes | Done, verified |
| T-136 | b5410aa | yes | yes | yes | Done, verified |

## What 1.124.58 contains
T-128, T-129, T-131, T-135, T-136 and the two tool cherry-picks of T-132 (b005c2e, cf117cc).
Left to 1.124.59: T-130 (08c6b81) and T-133 (18db10c). Left to R14: T-134.

## Why T-137 stays To do
- T-137 requires: main equal to the stable branch, tag stable-1.124.58, regenerated whats-new, closing report. This package may not tag or move main.
- T-132 is still In progress and T-134 is carried over, so its start condition is not met.
- The branch of the evidence (1.124.58) is in a release, but T-130 and T-133 only reach 1.124.59, so the baseline has to be closed on a later tip.
- Related: r1/pkg-422 (1c06512, suite 291/291) is not yet in release/stable-1.124.60.
