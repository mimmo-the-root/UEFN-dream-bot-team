# REVIEW.md: how to review this repository

For the intent and compliance reviewers, and for anyone reviewing a change to the kit.

## What the worst failures are here

Look for these first. Any one of them is a FAIL.

1. The open UEFN editor is stopped, closed or killed.
2. A key or token is printed, logged or committed.
3. The owner's data is lost: a file deleted or overwritten without a backup or a park in `_to_delete/`.
4. A number that a first install shows (limits, caps, budgets, counts, defaults) changes without a CHANGELOG line that says so.

## How to report

- A claim about behaviour needs a file and a line (`path:line`). Without one, write it as a question.
- A pattern is reported as a pattern: "this looks like X". Do not call it a proven bug.
- Skip lockfiles and generated files (built manual pages, wiki pages, stats and news files). Check the source and the build step.
- Do not repeat what the test suite and the privacy scan already check. Say which of them you relied on.
- Style and naming are **Nit**. Report at most 5 of them.
