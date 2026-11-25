---
description: Run a release end-to-end from ROADMAP rows: create relay packages, pm_routine/integrate/gate/task_status loop, stop with digest
argument-hint: "<release> [--dry-run] [--json]"
allowed-tools: Bash(py:*), Bash(python:*), Bash(python3:*), Read
---

Input: `$ARGUMENTS`. Run from the kit/project repo root.

1. Read `docs/RELEASE-POLICY.md`.
2. Run: `python tools/release_run.py $ARGUMENTS` (add `--lab <lab>` / `--repo <repo>` / `--roadmap <path>` only when the user gives them; use `--dry-run` to preview).
3. Report the digest: created/existing packages, done, blocked, needs owner. If blocked, name the package and reason; never mark it Done.

Idempotent: a second run creates no duplicate package. Never push, publish, bump version, merge, tag, or delete.