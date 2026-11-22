# Phone digest: only the owner's steps

`tools/phone_digest.py` builds a short local note with owner steps only: what is done, what is blocked, and what needs the owner. Agent tasks never appear.

## Build a digest

1. Run `python tools/phone_digest.py --project <project folder> --state <local state file>`.
2. Add `--out <local file>` to save it locally instead of printing it.
3. Repeat `--project` or `--state` to combine more than one source.

## Inputs (read-only)

- `OWNER-STEPS.md` under `Claude/docs` or `Content/Claude/docs`: only the `Setup` and `Gameplay` checkboxes are read, with the parser from `project-template/Claude/hooks/owner_steps.py` lines 41-51. A ticked box becomes `done`, an unticked one becomes `needs owner`. The file is never written to.
- A local JSON state file: `{"steps": [{"title": "...", "status": "done|blocked|needs owner", "note": "..."}]}`. Rows with another status are ignored.

## Privacy

Keys, tokens, passwords, user folder paths and email addresses in titles or notes are replaced with `***anonymized***` before the digest is built. `tests/test_phone_digest.py` checks this with a deliberately fake key and a fake Windows user path.

## Limits

Local only: no sending channel, no keys, no network, no editor. Who sends the digest and where is an owner decision; this tool never sends anything.
