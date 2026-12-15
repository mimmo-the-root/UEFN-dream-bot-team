<!-- Full text of the project rules "Lean subagent briefs" and "Progress updates". The short versions are in this project's AGENTS.md (KIT blocks subagent-briefs and progress-updates); kit_sync keeps this file current. -->

# Lean subagent briefs and live progress updates

Owner decisions recorded 2026-12-16 in the Reward project (`Claude/docs/DECISIONS.md`); adopted kit-wide.

## Lean subagent briefs
- The main session writes a short, self-contained brief: task id, exact file paths, device/field names, constraints, acceptance criteria and what to return. The subagent must not have to read the rule, skill or manual files to discover its job.
- A subagent reads a rule, skill or manual file only when that one step truly needs it, never all of them up front. Exact facts from the brief and already known rules come first.
- Timebox research to about 3 lookups (file, MCP, digest or web). Make the first concrete write or placement within the first few tool calls, then iterate with read-back and compiler feedback.
- After 3 failed attempts on the same blocker: record it in `Claude/docs/BUGS.md` (one row) and report it to the main session. Do not stall or probe indefinitely.
- Keep review briefs (`intent-gate`, `intent-reviewer`, `compliance-reviewer`, `qa-regression`) small too: point them at the task row and the files, not at the whole kit.

## Progress updates while a task runs
- Every running task keeps its ROADMAP status current at each milestone, using the deterministic writer only:
  `python Claude/hooks/task_status.py <T-id> "In progress" "<short note>" --pct <N>`
  (or `python Claude/hooks/task_status.py --batch <file>` for several updates).
- Milestones: 10 started; 30 scene/placement read back; 50 code written; 70 compile clean; 80 verification/read-back done; 90 docs and closing report prepared.
- Never set 100% or Done: 100 comes only with Done, after `intent-reviewer` and `compliance-reviewer` PASS and `planner-docs` sets it.
- The note says in a few words what was actually verified (item names, counts, build result), not "working on it".
- The main session also refreshes the bar when it observes real progress in the logs or files, and includes this rule in every subagent brief.
- Do not edit the Status cell of ROADMAP.md by hand: `task_status.py` keeps the row, logs the change and runs `docs_lint`.
