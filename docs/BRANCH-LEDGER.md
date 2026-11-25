# Branch ledger (T-133)

Base for this snapshot: `34b1a48d844139d061bcdf46148718433215d198` (live `release/stable-1.124.59` when the ledger was generated). The worktree started at `de739b5`; the release branch advanced during the run with T-149 (`0e1a7a2`) and T-154 (`34b1a48`), so the pinned head is used for every count and cherry check below.

`commits not in release` = `git rev-list --count <base>..<branch>`. The `+ / -` pair = counts of `+` / `-` lines from `git cherry <base> <branch>`: `+` is a commit whose patch is not on the release branch, `-` is the same change already there. `integrated` means the row has zero `+` lines (0 commits, or all patch-equivalent). Every other row is a handoff: the worker does not cherry-pick, tag, merge, delete or push (see `docs/RELEASE-POLICY.md`), so the planned archive tags and the pending decisions are for the planner. Nothing is deleted.

| Branch | Commits not in release | cherry + / - | Head sha | Decision | Planned tag / one-line reason |
| --- | ---: | ---: | --- | --- | --- |
| `docs/code-scanning-lessons` | 0 | 0 / 0 | `b836799` | integrated | already on release, no + lines |
| `feature/free-routing` | 58 | 58 / 0 | `248e359` | planned archive tag `archive/feature-free-routing` | 58 v1.124.0-53 release-history commits; router and Models page already on 1.124.59 (mcp_slots.py present) |
| `fix/skills-lib-hardening` | 0 | 0 / 0 | `595c0b2` | integrated | already on release, no + lines |
| `main` | 0 | 0 / 0 | `ba0d435` | integrated | already on release, no + lines |
| `pkg-304-release` | 1 | 1 / 0 | `2b6fb99` | planned archive tag `archive/pkg-304-release` | one-off 304 log and telemetry analysis data, not release code |
| `pkg-306-release` | 0 | 0 / 0 | `f42fe6a` | integrated | already on release, no + lines |
| `pkg-308-release` | 2 | 2 / 0 | `9d73bc4` | planned archive tag `archive/pkg-308-release` | one-off airforce provider-scan results, not release code |
| `pkg-309-release` | 2 | 2 / 0 | `dc0a667` | planned archive tag `archive/pkg-309-release` | one-off orcarouter provider-scan results, not release code |
| `pkg-t070-win` | 0 | 0 / 0 | `90b1158` | integrated | already on release, no + lines |
| `r1/T-023` | 1 | 1 / 0 | `ffdc9d6` | planned archive tag `archive/r1-T-023` | older roadmap-slider console tweak superseded by later console work on release |
| `r1/console-header-unify` | 0 | 0 / 0 | `8ae1371` | integrated | already on release, no + lines |
| `r1/fix-model-history-dst` | 0 | 0 / 0 | `9f851f7` | integrated | already on release, no + lines |
| `r1/oc-run` | 0 | 0 / 0 | `6b257f3` | integrated | already on release, no + lines |
| `r1/oc-skills` | 48 | 48 / 0 | `9f83ff0` | deferred to P0-R14 | P0-R14 owns this branch; no action in T-133 |
| `r1/oc-skills-pilot` | 0 | 0 / 0 | `f22eb71` | integrated | already on release, no + lines |
| `r1/p0-r12-snapshot` | 0 | 0 / 0 | `461f202` | integrated | already on release, no + lines |
| `r1/par-a` | 0 | 0 / 0 | `5d662a2` | integrated | already on release, no + lines |
| `r1/par-b` | 0 | 0 / 0 | `b8efb8c` | integrated | already on release, no + lines |
| `r1/par-c` | 0 | 0 / 0 | `f3cd19d` | integrated | already on release, no + lines |
| `r1/par-d` | 0 | 0 / 0 | `c411a30` | integrated | already on release, no + lines |
| `r1/par-e` | 0 | 0 / 0 | `62cc129` | integrated | already on release, no + lines |
| `r1/par-f` | 0 | 0 / 0 | `68e7e7b` | integrated | already on release, no + lines |
| `r1/pkg-013-oc` | 0 | 0 / 0 | `f92f473` | integrated | already on release, no + lines |
| `r1/pkg-015-oc` | 0 | 0 / 0 | `a326ffc` | integrated | already on release, no + lines |
| `r1/pkg-021-oc` | 0 | 0 / 0 | `7bb352b` | integrated | already on release, no + lines |
| `r1/pkg-031-oc` | 0 | 0 / 0 | `1eb8fa0` | integrated | already on release, no + lines |
| `r1/pkg-033-oc` | 0 | 0 / 0 | `de1f9b8` | integrated | already on release, no + lines |
| `r1/pkg-036-oc` | 0 | 0 / 0 | `2c0996b` | integrated | already on release, no + lines |
| `r1/pkg-037-oc` | 0 | 0 / 0 | `27a2524` | integrated | already on release, no + lines |
| `r1/pkg-039-oc` | 0 | 0 / 0 | `344010e` | integrated | already on release, no + lines |
| `r1/pkg-041-oc` | 0 | 0 / 0 | `df18ff1` | integrated | already on release, no + lines |
| `r1/pkg-042-oc` | 0 | 0 / 0 | `99c2ecb` | integrated | already on release, no + lines |
| `r1/pkg-043-oc` | 0 | 0 / 0 | `393b4ff` | integrated | already on release, no + lines |
| `r1/pkg-045-oc` | 0 | 0 / 0 | `fa3ccd5` | integrated | already on release, no + lines |
| `r1/pkg-071-oc` | 0 | 0 / 0 | `3c83832` | integrated | already on release, no + lines |
| `r1/pkg-099-oc` | 0 | 0 / 0 | `f11f70a` | integrated | already on release, no + lines |
| `r1/pkg-100-oc` | 0 | 0 / 0 | `a6217bd` | integrated | already on release, no + lines |
| `r1/pkg-104-oc` | 0 | 0 / 0 | `db7c214` | integrated | already on release, no + lines |
| `r1/pkg-115-oc` | 0 | 0 / 0 | `4ea09a0` | integrated | already on release, no + lines |
| `r1/pkg-132` | 0 | 0 / 0 | `cf117cc` | integrated | already on release, no + lines |
| `r1/pkg-210` | 0 | 0 / 0 | `5b7688a` | integrated | already on release, no + lines |
| `r1/pkg-211` | 0 | 0 / 0 | `e20d259` | integrated | already on release, no + lines |
| `r1/pkg-212` | 0 | 0 / 0 | `5a5e7a7` | integrated | already on release, no + lines |
| `r1/pkg-213` | 0 | 0 / 0 | `1f259d5` | integrated | already on release, no + lines |
| `r1/pkg-214` | 0 | 0 / 0 | `b84445d` | integrated | already on release, no + lines |
| `r1/pkg-216` | 0 | 0 / 0 | `394ffeb` | integrated | already on release, no + lines |
| `r1/pkg-217` | 0 | 0 / 0 | `5c221a7` | integrated | already on release, no + lines |
| `r1/pkg-224` | 0 | 0 / 0 | `f2366ca` | integrated | already on release, no + lines |
| `r1/pkg-225` | 0 | 0 / 0 | `554850e` | integrated | already on release, no + lines |
| `r1/pkg-226` | 0 | 0 / 0 | `f461b80` | integrated | already on release, no + lines |
| `r1/pkg-229` | 0 | 0 / 0 | `04401da` | integrated | already on release, no + lines |
| `r1/pkg-231` | 0 | 0 / 0 | `fefac8e` | integrated | already on release, no + lines |
| `r1/pkg-281` | 1 | 1 / 0 | `3e7046c` | planned archive tag `archive/r1-pkg-281` | ibrido-0 test-run commit superseded by stable 1.124.59 |
| `r1/pkg-290` | 0 | 0 / 0 | `7221451` | integrated | already on release, no + lines |
| `r1/pkg-291` | 0 | 0 / 0 | `7d19aa6` | integrated | already on release, no + lines |
| `r1/pkg-292` | 0 | 0 / 0 | `782002b` | integrated | already on release, no + lines |
| `r1/pkg-293` | 0 | 0 / 0 | `fefac8e` | integrated | already on release, no + lines |
| `r1/pkg-293-oc` | 0 | 0 / 0 | `0b533e3` | integrated | already on release, no + lines |
| `r1/pkg-299` | 0 | 0 / 0 | `6940802` | integrated | already on release, no + lines |
| `r1/pkg-300` | 1 | 0 / 1 | `62640c8` | integrated | patch-equivalent on release, no + lines |
| `r1/pkg-300r-oc` | 0 | 0 / 0 | `d871f87` | integrated | already on release, no + lines |
| `r1/pkg-303` | 0 | 0 / 0 | `cd1e1f3` | integrated | already on release, no + lines |
| `r1/pkg-304` | 0 | 0 / 0 | `fefac8e` | integrated | already on release, no + lines |
| `r1/pkg-304-308-309` | 0 | 0 / 0 | `55022f9` | integrated | already on release, no + lines |
| `r1/pkg-305` | 0 | 0 / 0 | `fefac8e` | integrated | already on release, no + lines |
| `r1/pkg-305-oc` | 0 | 0 / 0 | `2217841` | integrated | already on release, no + lines |
| `r1/pkg-306` | 0 | 0 / 0 | `fefac8e` | integrated | already on release, no + lines |
| `r1/pkg-306-oc` | 0 | 0 / 0 | `bb4c7f5` | integrated | already on release, no + lines |
| `r1/pkg-307` | 1 | 0 / 1 | `05f040a` | integrated | patch-equivalent on release, no + lines |
| `r1/pkg-307r-oc` | 0 | 0 / 0 | `6b257f3` | integrated | already on release, no + lines |
| `r1/pkg-310` | 0 | 0 / 0 | `1ce972f` | integrated | already on release, no + lines |
| `r1/pkg-311` | 0 | 0 / 0 | `598896d` | integrated | already on release, no + lines |
| `r1/pkg-312` | 3 | 2 / 1 | `1f57842` | planned archive tag `archive/r1-pkg-312` | only feedback-file commits, no code left to integrate |
| `r1/pkg-313` | 1 | 0 / 1 | `d1a1e76` | integrated | patch-equivalent on release, no + lines |
| `r1/pkg-314` | 1 | 0 / 1 | `7781623` | integrated | patch-equivalent on release, no + lines |
| `r1/pkg-315` | 1 | 0 / 1 | `09e7443` | integrated | patch-equivalent on release, no + lines |
| `r1/pkg-316` | 2 | 2 / 0 | `7f8e701` | planned archive tag `archive/r1-pkg-316` | T-131 console and planner hooks already on release as baa4495 |
| `r1/pkg-317` | 0 | 0 / 0 | `d7bb3a1` | integrated | already on release, no + lines |
| `r1/pkg-320` | 1 | 1 / 0 | `97e1061` | planned archive tag `archive/r1-pkg-320` | T-130 telemetry hooks already on release as 08c6b81 |
| `r1/pkg-321` | 3 | 3 / 0 | `511659a` | planned archive tag `archive/r1-pkg-321` | T-157 release gate already on release as e33a8ea and 7ab1b8d |
| `r1/pkg-322` | 3 | 0 / 3 | `07b2662` | integrated | patch-equivalent on release, no + lines |
| `r1/pkg-323` | 2 | 2 / 0 | `ed4b443` | planned archive tag `archive/r1-pkg-323` | T-159 routed-call logging already on release as f969836 |
| `r1/pkg-324` | 2 | 2 / 0 | `202f68c` | planned archive tag `archive/r1-pkg-324` | T-160 skill-read logging already on release as de739b5 |
| `r1/pkg-325` | 2 | 2 / 0 | `2f21f3d` | planner decision pending | T-149 landed on release during this run as 0e1a7a2; branch records still show +, planner decides cherry-pick or archive |
| `r1/pkg-326` | 2 | 1 / 1 | `0407f2d` | planner decision pending | T-154 landed on release during this run as 34b1a48; only the feedback commit shows +, planner decides cherry-pick or archive |
| `r1/pkg-327` | 0 | 0 / 0 | `de739b5` | integrated | already on release, no + lines |
| `r1/pkg-328` | 0 | 0 / 0 | `de739b5` | integrated | already on release, no + lines |
| `r1/pkg-329` | 0 | 0 / 0 | `de739b5` | integrated | already on release, no + lines |
| `r1/pkg-330` | 0 | 0 / 0 | `de739b5` | integrated | already on release, no + lines |
| `r1/pkg-t070-win` | 0 | 0 / 0 | `4927c0c` | integrated | already on release, no + lines |
| `r1/planner-t023` | 0 | 0 / 0 | `e41ec76` | integrated | already on release, no + lines |
| `r1/post-update-guardian-install` | 1 | 0 / 1 | `ae475e5` | integrated | patch-equivalent on release, no + lines |
| `r1/relay-workers` | 0 | 0 / 0 | `d2d6fab` | integrated | already on release, no + lines |
| `r2/par-aa` | 0 | 0 / 0 | `4a757f6` | integrated | already on release, no + lines |
| `r2/par-ab` | 0 | 0 / 0 | `6bded39` | integrated | already on release, no + lines |
| `r2/par-ac` | 0 | 0 / 0 | `9899751` | integrated | already on release, no + lines |
| `r2/par-ad` | 0 | 0 / 0 | `f4633d6` | integrated | already on release, no + lines |
| `r2/par-ae` | 0 | 0 / 0 | `6bce729` | integrated | already on release, no + lines |
| `r2/par-af` | 0 | 0 / 0 | `4db1535` | integrated | already on release, no + lines |
| `r2/par-ag` | 0 | 0 / 0 | `f64fe67` | integrated | already on release, no + lines |
| `r2/par-ah` | 0 | 0 / 0 | `5a56f75` | integrated | already on release, no + lines |
| `r2/par-ai` | 0 | 0 / 0 | `93dff13` | integrated | already on release, no + lines |
| `r2/par-aj` | 0 | 0 / 0 | `364e1df` | integrated | already on release, no + lines |
| `r2/par-ak` | 0 | 0 / 0 | `8a57266` | integrated | already on release, no + lines |
| `r2/par-al` | 0 | 0 / 0 | `56957a0` | integrated | already on release, no + lines |
| `r2/par-am` | 0 | 0 / 0 | `b0fa9be` | integrated | already on release, no + lines |
| `r2/par-an` | 0 | 0 / 0 | `8cc8ddf` | integrated | already on release, no + lines |
| `r2/par-ao` | 0 | 0 / 0 | `4b4529c` | integrated | already on release, no + lines |
| `r2/par-ap` | 0 | 0 / 0 | `dff7a64` | integrated | already on release, no + lines |
| `r2/par-g` | 0 | 0 / 0 | `758d277` | integrated | already on release, no + lines |
| `r2/par-h` | 0 | 0 / 0 | `f4da04c` | integrated | already on release, no + lines |
| `r2/par-i` | 0 | 0 / 0 | `9ce2ee7` | integrated | already on release, no + lines |
| `r2/par-j` | 0 | 0 / 0 | `200dab0` | integrated | already on release, no + lines |
| `r2/par-k` | 0 | 0 / 0 | `9d1970d` | integrated | already on release, no + lines |
| `r2/par-l` | 0 | 0 / 0 | `0086a32` | integrated | already on release, no + lines |
| `r2/par-m` | 0 | 0 / 0 | `b12ed70` | integrated | already on release, no + lines |
| `r2/par-n` | 0 | 0 / 0 | `769bc63` | integrated | already on release, no + lines |
| `r2/par-o` | 0 | 0 / 0 | `193e717` | integrated | already on release, no + lines |
| `r2/par-p` | 0 | 0 / 0 | `6165c71` | integrated | already on release, no + lines |
| `r2/par-q` | 0 | 0 / 0 | `a320832` | integrated | already on release, no + lines |
| `r2/par-r` | 0 | 0 / 0 | `b1a1f6e` | integrated | already on release, no + lines |
| `r2/par-s` | 0 | 0 / 0 | `375460b` | integrated | already on release, no + lines |
| `r2/par-t` | 0 | 0 / 0 | `1e13989` | integrated | already on release, no + lines |
| `r2/par-u` | 0 | 0 / 0 | `b257f5f` | integrated | already on release, no + lines |
| `r2/par-v` | 0 | 0 / 0 | `b05dcbf` | integrated | already on release, no + lines |
| `r2/par-w` | 0 | 0 / 0 | `176a61f` | integrated | already on release, no + lines |
| `r2/par-x` | 0 | 0 / 0 | `7dccc0c` | integrated | already on release, no + lines |
| `r2/par-y` | 0 | 0 / 0 | `63c1ffa` | integrated | already on release, no + lines |
| `r2/par-z` | 0 | 0 / 0 | `47e4abe` | integrated | already on release, no + lines |
| `release/ibrido-0` | 0 | 0 / 0 | `8f792d3` | integrated | already on release, no + lines |
| `release/p0-r12-evidence-first` | 0 | 0 / 0 | `fefac8e` | integrated | already on release, no + lines |
| `release/stable-1.124.58` | 0 | 0 / 0 | `d7bb3a1` | integrated | already on release, no + lines |
| `release/stable-1.124.59` | 0 | 0 / 0 | `34b1a48` | integrated | already on release, no + lines |
| `wip/lab-fixes-2026-11-18` | 0 | 0 / 0 | `a4db37a` | integrated | already on release, no + lines |
| `origin/kit-1.123.13-asset-budget` | 0 | 0 / 0 | `3d11d75` | integrated | already on release, no + lines |
| `origin/main` | 0 | 0 / 0 | `00efc70` | integrated | already on release, no + lines |
| `origin/release/ibrido-0` | 0 | 0 / 0 | `9d0d342` | integrated | already on release, no + lines |

## Evidence (real command output)

- `git for-each-ref --format='%(refname:short)' refs/heads refs/remotes` minus `*/HEAD` and the non-branch `origin` ref: **137 branches**, 134 local and 3 remote; all 137 have a row above.
- `git rev-list --count <base>..<branch>`: **139** commits not in release in total; **15** branches have at least one; **128** of those commits are `+` in `git cherry`.
- Re-running `git cherry <base> <branch>` for all **122** rows marked `integrated` and counting lines starting with `+`: **0 plus lines** (verified after the file was written).
- Branches with `+` lines (count): `feature/free-routing` 58, `r1/oc-skills` 48, `pkg-308-release` 2, `pkg-309-release` 2, `r1/pkg-312` 2, `r1/pkg-316` 2, `r1/pkg-321` 3, `r1/pkg-323` 2, `r1/pkg-324` 2, `r1/pkg-325` 2, `r1/pkg-326` 1, `pkg-304-release` 1, `r1/T-023` 1, `r1/pkg-281` 1, `r1/pkg-320` 1.
- Patches already on release under a different commit id (`-` lines only): `r1/pkg-300`, `r1/pkg-307`, `r1/pkg-313`, `r1/pkg-314`, `r1/pkg-315`, `r1/pkg-322`, `r1/post-update-guardian-install`.
- `python tests/run_all.py` -> `225/225 steps passed` (baseline 217/217; no drop).
