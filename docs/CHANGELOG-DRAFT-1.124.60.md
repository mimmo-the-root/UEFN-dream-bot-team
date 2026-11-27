# Changelog draft for 1.124.60

Draft for the planner and the owner. No version bump: CHANGELOG.md, KIT-VERSION and whats-new.json are untouched (tests pin them to 1.124.59). Move the block below to the top of CHANGELOG.md at publish time, then run build_whats_new. Only what is merged into release/stable-1.124.60 is listed; things still on a branch are under "Next".

## v1.124.60 - Free models kept healthy, queue and watchdog you can read

- [feature] Three cost modes on the Models page: PAID (plan, then free beyond the block percentage; Tier 3 parked), MIXED (free models, paid plan only for safety check), FREE (free only) (pkg-492).
- [feature] Model health table: one record per free model (working, failing, not tested), why it failed, when it is tested next; the Models page shows it and Test keys writes to it (T-216, T-228).
- [feature] Model keeper: slow free-only probes, one per run, spaced per provider and capped per day; a paid or unknown-price model is refused before any request; a provider catalog lists the allowed free providers (T-217, T-226, pkg-441, pkg-489).
- [feature] Packages are routed to a model by tier and health; parallel runs rotate over healthy providers; the paid plan is only for the hardest tier and a package at the limit is parked, not failed (T-218).
- [feature] Queue depth: the console shows waiting, running, ready and done-today counts for Cod and OpenCode and since when a queue is stuck (T-247).
- [feature] Backlog line: the console summary counts finished tasks that sit in the Backlog as `+N in Backlog` (T-234).
- [feature] Architecture end to end: the page follows a package from the relay through the router and worker to the gate, from package events (T-219).
- [feature] Watchdog and OpenCode wake: decisions are written one per line; the wake has a pid and cursor lease, a dead wake is replaced and the package goes back to the queue; guardian heartbeat and watchdog lease are consistent (pkg-302, pkg-436, pkg-493, pkg-500).
- [feature] The queue refills from the active roadmap releases, so the inbox no longer stays empty overnight; one docs package is created at release close (T-225, pkg-418).
- [feature] MCP jobs from free models run through one ordered queue with restart recovery, built from manifests (pkg-419).
- [feature] Integration merges up to N branches in one worktree and runs the suite once, splitting a red batch to find the bad branch (`integrate.py --batch N`; documented in HOW-THE-RELEASE-RUNS).
- [feature] Progress probe reports running work health only; it does not requeue packages that have already started (pkg-499).
- [feature] Hot cache rebuilt on every pipeline cycle instead of once, so model health and package state are current when the PM picks the next package (pkg-496).
- [feature] Single model decision point: one place chooses the model for a package (tier + health + mode), instead of separate choices scattered in the PM, the router and the worker (pkg-472).
- [feature] kit-doctor reports supervisor processes and leftover temporary worktrees (pkg-437).
- [fix] Flaky tests hardened: private temp folder in the preflight replay test, one retry on a connection reset in the mode endpoint helper (T-227, T-229).
- [docs] Manual chapters The console and Free models and HOW-THE-RELEASE-RUNS describe the new queue depth, Backlog line, model health and keeper, routing and watchdog lines. Close notes for R16 (MCP preflight, scripts: chapter Spending fewer tokens with MCP, docs/R16-MCP-TOKENS-REPORT.md) and R17 (discovery and read-only battery: chapter on MCP discovery, docs/R17-REPORT.md, draft docs/CHANGELOG-DRAFT-1.126.0.md).

### Next (not in the release yet)

- Trial branch: `integrate.py --trial` is on r1/pkg-444 and not merged.
- Free routing and the never-paid guarantee are on r1/pkg-431 and not merged.
- The write half of the MCP battery and the live check of the five scripts run after 1.124.60 closes.
