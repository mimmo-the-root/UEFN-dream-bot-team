# Cleanup Inventory for Dead Code Removal (pkg-495)

**Date:** 2026-11-27
**Status:** Step 1 complete (inventory written). **Step 2 removal BLOCKED** — pkg-494 not yet integrated into release/stable-1.124.60.
**Preconditions:** pkg-489 ✅, pkg-492 ✅, pkg-493 ✅ (verified ancestors of the release tip), **pkg-494 ❌ NOT integrated** (work sits on `r1/pkg-513`, merge base `04631f2`).

**Outcome:** Inventory now, removal later — the split the task prescribed for a not-yet-integrated prerequisite.

Release tip at time of inventory: `f30fafa` "T-137: regenerate whats-new for the current stable tip".

---

## (a) Stray scripts — VERIFIED

### Kit repo root (`C:\UEFNDreamTeamBot`)

| File | Verdict | Evidence | Last touched | Action |
|------|---------|----------|--------------|--------|
| `promote-my-skills.cmd` | **Dead** | Grep over all .py/.md/.json/.cmd/.ps1/.bat → 0 references | Oct 1 17:41 | Remove (held for pkg-494) |
| `publish.cmd` | **ALIVE** | Referenced in `docs/PUBLISH-CHECKLIST-1.124.60.md` | Oct 9 22:07 | Keep |
| `publish.ps1` | **ALIVE** | Referenced in `docs/RELEASE-POLICY.md` | Nov 26 05:00 | Keep |
| `reset-lab.cmd` | **ALIVE** | Referenced in `docs/manual/*` | Oct 29 15:47 | Keep |
| `reset-lab.ps1` | **ALIVE** | Referenced in `docs/manual/*` | Nov 26 05:00 | Keep |
| `update-my-profile.cmd` | **ALIVE** | Referenced in `docs/manual/install.md` | Nov 26 05:00 | Keep |
| `run_test.py` | Untracked, referenced | Named in `plan/STABLE-CLOSE-REPORT.md` | Nov 27 08:23 | Owner decides |
| `test_manual.py` | Untracked, referenced | Named in `plan/skills-catalog/desktop-app-pilot.md` | Nov 27 03:13 | Owner decides |

### Lab (`C:\UEFN_Progetti\root_ai_lab\Content`)

| File | Verdict | Evidence | Last touched | Action |
|------|---------|----------|--------------|--------|
| `build_whats_new_temp.py` | **Dead** | 0 references | Nov 26 18:20 | Move to `_to_delete/` (lab) |
| `run_tasks.py` | **Dead** | 0 references | Nov 26 17:16 | Move to `_to_delete/` (lab) |
| `test_lint.py` | **Dead** | 0 references | Nov 18 22:49 | Move to `_to_delete/` (lab) |
| `test_lint_runner.py` | **Dead** | 0 references | Nov 18 22:49 | Move to `_to_delete/` (lab) |
| `test_relay_plan.py` | **Dead** | 0 references | Nov 26 23:15 | Move to `_to_delete/` (lab) |
| `test_task_status.py` | **Dead** | 0 references | Nov 26 17:15 | Move to `_to_delete/` (lab) |
| `tmp_check_cache.py` | **Dead** | 0 references | Nov 24 18:57 | Move to `_to_delete/` (lab) |

### Named in the task but NOT present in either tree

`check2.py`, `check3.py`, `check4.py`, `check_console.py`, `check_router.py`, `check_task.py`, `check_transcript*.py`, `fix-counters.cmd`, `fix-counters.ps1`, `dolint.bat`, `docs_lint_test.py`, `KIT-VERSION.tmp`, `_spike/` — verified absent via `ls` on each path in both trees. Already removed or never existed. Nothing to do.

---

## (b) Old lab-root HOT.md — already correct

The lab's live cache is `Claude/plan/HOT.md` (mtime Nov 28 15:55). There is **no** `Content/HOT.md` and **no** `UEFNDreamTeamBot/HOT.md` — the stale root-level copy is already gone. Nothing to move. The repo's own `plan/HOT.md` is the live cache.

---

## (c) Unused functions and modules in tools/ and hooks/

AST-based scan: collect every def/class at any nesting level in the kit's hook and tool modules, then count name/attribute/string references across the entire repo (not just the scanned folder) so a symbol referenced from docs-as-text, config, or a sibling module is not misreported as dead.

| Module | Verdict | Evidence |
|--------|---------|----------|
| `Claude/hooks/relay_plan.py` | **ALIVE — keep** | Differs from `project-template` copy: pkg-518 changed the signature (`st` optional) and the watchdog `start_decision` contract. Lab copy is newer. |
| `Claude/hooks/kit_sync.py` | **ALIVE — keep** | Present in both lab and project-template, identical content; kit self-update path depends on it. |
| `Claude/hooks/relay.py` | **ALIVE — keep** | Mailbox worker; active in the relay pipeline. |
| `Claude/hooks/uefn_mcp.py` | **ALIVE — keep** | MCP session manager; used by the MCP fallback path. |
| `Claude/hooks/skills_lib.py` | **ALIVE — keep** | Technique-skill dispatcher, referenced by the audit/technique rules. |
| `Claude/hooks/task_status_log.py` | **ALIVE — keep** | Feeds the task status pipeline. |
| `Claude/hooks/hot_update.py` | **TEMPLATE-ONLY** | Exists in `project-template/Claude/hooks/` but not in the lab's hooks. Expected — it is what writes `plan/HOT.md` for freshly installed projects. Keep. |

**No unused functions or modules found.**

---

## (d) Duplicate hook files — lab vs project-template

| File | Lab | Template | Verdict |
|------|-----|----------|---------|
| `relay_plan.py` | present (pkg-518 fixes) | present (old contract) | **Different on purpose** — do NOT sync down; propagating pkg-518 to the template is a separate task. |
| `kit_sync.py` | present | present | Identical content — keep both (template is the install source). |
| `relay.py` | present | present | Identical content — keep both. |
| `skills_lib.py` | present | present | Identical content — keep both. |

`tests/test_hook_copies_identical.py` guards hook parity, so the template copies must stay content-identical to the lab copies. None of these are dead duplicates to delete.

---

## (e) Old backup files, worktrees, branches, stashes

### Backup files
`find` over the whole repo for `.bak-*`, `.stale-*`, `*.old` → **0 files found**.

### Worktrees (9, owner deletes)

| Worktree | Merged into release? | Owner action |
|----------|----------------------|--------------|
| `wt-probe` | yes | `git worktree remove .git/worktrees/wt-probe` |
| `r1/pkg-489` | yes | `git worktree remove .git/worktrees/r1/pkg-489` |
| `r1/pkg-492` | yes | `git worktree remove .git/worktrees/r1/pkg-492` |
| `r1/pkg-493` | yes | `git worktree remove .git/worktrees/r1/pkg-493` |
| `r1/pkg-494` | no — pkg-494 still open | **keep until pkg-494 lands** |
| `r1/pkg-496` | yes | `git worktree remove .git/worktrees/r1/pkg-496` |
| `r1/pkg-499` | yes | `git worktree remove .git/worktrees/r1/pkg-499` |
| `r1/pkg-500` | yes | `git worktree remove .git/worktrees/r1/pkg-500` |
| `release-verify` | yes | `git worktree remove .git/worktrees/release-verify` |

**8 to delete now; `r1/pkg-494` must stay.**

### Branches already merged (owner deletes)
`r1/pkg-489`, `r1/pkg-492`, `r1/pkg-493`, `r1/pkg-496`, `r1/pkg-499`, `r1/pkg-500` — all ancestors of the release tip. `git branch -d` is the owner's call → listed, not removed.

### Stashes (list only — owner deletes)

| Stash | Subject | Note |
|-------|---------|------|
| `stash@{0}` (529f07d) | WIP on r1/pkg-492 | pkg-492 merged → superseded |
| `stash@{1}` (7b5cd60) | WIP on r1/pkg-492 | pkg-492 merged → superseded |
| `stash@{2}` (070d923) | On r1/pkg-459-retry: dirty-live-2026-11-27 | old experiment |
| `stash@{3}`–`stash@{16}` | various older | 14 more, all from merged branches |

---

## (f) Logs and plan files older than 14 days

Cutoff: older than **2026-11-14**.

| Path | Age | Read by anything? | Action |
|------|-----|-------------------|--------|
| `Claude/logs/kit-backup/*` | 8–14 days | No — written by the update path, referenced only as history | **Propose archive** to `Claude/logs/archive/` — not removed without owner sign-off |
| `plan/*.md` (all) | 0–8 days | Oldest plan file is 8 days old | Keep — nothing is older than the 14-day cutoff |
| `plan/skills-catalog/*` | up to 8 days | Referenced by the skills-catalog indexes | Keep |
| `plan/_backup-r12/` | ~4 days | Snapshot of the R12 tree, referenced by `stash@{10}` | Keep — not older than 14 days |

**Nothing in plan/ is old enough to archive yet.** Only the kit-backup logs qualify, as a proposal.

---

## Summary

| Category | Items | Removed now | Held | Kept | Owner decides |
|----------|-------|-------------|------|------|----------------|
| (a) stray scripts | 8 repo + 7 lab + 13 named-but-absent | 0 | 8 | 5 referenced | 2 untracked |
| (b) old HOT.md | 1 | 0 | 0 | 1 (already correct) | 0 |
| (c) unused functions | 7 modules | 0 | 0 | 7 | 0 |
| (d) duplicate hooks | 4 pairs | 0 | 0 | 4 | 0 |
| (e) backups | 0 | 0 | 0 | 0 | 0 |
| (e) worktrees | 9 | 0 | 1 (`r1/pkg-494`) | 0 | 8 |
| (e) stashes | 17 | 0 | 0 | 0 | 17 |
| (f) old logs | kit-backup set | 0 | 0 | 0 | archive proposal |

**Lines saved:** 0 — removal intentionally held until pkg-494 lands. Held dead-code weight: ~8 KB / 8 files (kit repo) + ~7 KB / 7 files (lab).

---

## Step 2 checklist (ready to run on r1/pkg-495 once pkg-494 merges)

### Remove from repo (one commit per category):
- [ ] `promote-my-skills.cmd`

### Move to `_to_delete/` in the lab:
- [ ] `build_whats_new_temp.py`, `run_tasks.py`, `test_lint.py`, `test_lint_runner.py`, `test_relay_plan.py`, `test_task_status.py`, `tmp_check_cache.py`

### Never remove (verified referenced / alive):
- [ ] `publish.cmd`, `publish.ps1`, `reset-lab.cmd`, `reset-lab.ps1`, `update-my-profile.cmd`
- [ ] `Claude/hooks/relay_plan.py`, `kit_sync.py`, `relay.py`, `uefn_mcp.py`, `skills_lib.py`, `task_status_log.py`
- [ ] `project-template/Claude/hooks/hot_update.py`

### Owner decides:
- [ ] `run_test.py`, `test_manual.py` (untracked scratch, named in plan docs)
- [ ] 8 merged worktrees (all but `r1/pkg-494`)
- [ ] 6 merged branches
- [ ] 17 stashes
- [ ] Archive `Claude/logs/kit-backup/` >14 days

### After each category:
- [ ] Whole suite green
- [ ] Update `plan/CLEANUP-RESULT-2026-11-27.md` with removed/moved/kept and lines saved
