# 0004 - Plan-first flow arrows

**Status:** accepted 2026-11-24 (P0-R12 T-125).

## Context

The kit says `intent-gate → coder → intent-reviewer PASS → compliance-reviewer PASS → planner-docs marks Done`, but no page explained why each arrow exists. Without that, a failed check can turn into a full restart: passed reviewers are asked to work again, and a closed task is reopened.

## Decision

The graph has five fixed nodes and seven fixed arrows. The Python mirror is `tools/flow_graph.py`; this page is the reason for each arrow.

| From | To | Why |
|---|---|---|
| intent-gate | coder | No code without a task row and an accepted contract; the coder gets a bounded job. |
| coder | intent-reviewer | Code alone is not done: the coder must hand back read-back evidence that matches the accepted intent. |
| intent-reviewer | compliance-reviewer | An intent PASS freezes the artifact hash; compliance checks the same bytes, not a silent edit. |
| intent-reviewer | coder | An intent FAIL gives expected / saw / dead ends back to the coder; only that node reruns. |
| compliance-reviewer | planner-docs | A compliance PASS freezes the artifact hash; only planner-docs may close the task. |
| compliance-reviewer | coder | A compliance FAIL sends only the coder back; passed reviewers are not reopened. |
| planner-docs | intent-gate | A closed task opens the next task row; the same work is never sent around the loop again. |

A PASS record is read-only: `freeze_pass()` refuses to replace a PASSed artifact hash. A failure produces only the failing node in `rerun_nodes()`, so upstream passes stay valid and downstream work is not guessed.

## Rejected

- A single "run the whole pipeline again" recovery: it pays twice for checks that already passed.
- Letting a reviewer close a task: compliance PASS is evidence, planner-docs owns the Done row.
- Editing a PASSed artifact without invalidating the graph: the hash makes the silent edit impossible.
