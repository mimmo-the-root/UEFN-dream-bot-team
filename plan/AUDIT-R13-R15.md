# Independent audit of R13, R14, R15 (pkg-382, T-155)

Auditor: fresh agent, did not build R13/R14/R15. Tree: branch r1/pkg-382 at 8b81637 (contains release/stable-1.124.59). Builders' reports were not trusted; each line says VERIFIED (command run here) or CLAIMED.

## Commands run and results
| Command | Result |
|---|---|
| `python tests/run_all.py` | VERIFIED 267/267 steps passed |
| `python tools/check_done_reachable.py --branch r1/pkg-382 --roadmap <Lab ROADMAP>` | VERIFIED FAIL: 1 of 147 Done rows unreachable (T-130); 38+ WARN no sha |
| same with `--branch release/stable-1.124.59` | VERIFIED same single FAIL (T-130) |
| `python tools/check_parity.py` | VERIFIED PARITY OK: SHARED 121, KIT-ONLY 90, LAB-ONLY none |
| `python tools/check_tiers.py` | VERIFIED PASS 133/133 covered, 35 agents |
| `python project-template/Claude/hooks/docs_lint.py` | VERIFIED docs format OK |
| existence/diff checks of R13/R14/R15 deliverables | VERIFIED (below) |

## Findings
- F1 (medium): ROADMAP row T-130 cites sha 97e1061, which is only on r1/pkg-320. The same change exists as 08c6b81 (same title), an ancestor of HEAD, and the four telemetry hooks (telemetry_run, check_runs, _tokcount, token_fix_audit) are in project-template/Claude/hooks. Content is integrated; the recorded sha is wrong. Fix: planner corrects the sha to 08c6b81. Needs a bug row.
- F2 (medium): Roadmap rows are stale against the tree. T-146, T-147, T-156 say "In progress, integration failed 245/248 / 248/251", but the suite is now 267/267 green; T-138/T-141/T-143/T-145 still "To do" while the 97 SKILL.md of r1/oc-skills are all present in user-level-skills (no MISSING in a per-file check) and plan/SKILLS-OVERLAP-2026-11-25.md exists. Planner should reconcile status. Needs a bug row.
- F3 (medium): R15 measures only half the model. plan/robustness.json (2026-11-25) has 3 of 6 numbers "unknown" (context_losses_per_package, first_pass_acceptance_free, owner_interventions_per_day) and the events counters owner_intervention/blocked_window/context_loss are all 0, so blocked_windows_per_day 1.0 sits exactly on target without events behind it. REALUSE-LOG has one row only (T-153 first row). The new telemetry events (T-149) are not yet producing data in real use. Needs a bug row; T-047 should not rely on these numbers yet.
- F4 (low): R13 close not done. No tag stable-1.124.58 (only stable-1.124.58-candidate); T-137 is To do; T-134 (Windows suite on the owner PC) Planned, not run. Check_done_reachable has 38+ Done rows with no sha (cannot be verified).
- F5 (info): check_done_reachable needs --branch and a --roadmap path; no default for the Lab roadmap, so a plain run exits with usage error.

## Verified present (R13/R14/R15 deliverables)
check_done_reachable, check_parity, check_tiers, check_safety_samples (T-132), tools/tier_inventory.py, tests/test_skills_integrity.py, tests/test_gate_rules.py, tests/test_resilience_scenarios.py, tools/robustness_report.py, tools/realuse_log.py, data/robustness-targets.json (six targets), docs/RELEASE-CONTRACT.md, docs/RELEASE-POLICY.md, plan/BRANCH-LEDGER.md, the 8 Lab-only hooks ported (parity clean).

## Not verified / manual
- Owner-PC items: T-134 Windows suite on release/stable, T-143 skills count in the user profile, T-151 owner confirms targets, T-146 real use through MCP (needs the editor).
- Bug ids for F1-F3: not registered by this audit (audit writes only this file); planner must open BUGS rows before T-047.
