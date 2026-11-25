# Kit license review

This is the review page for the kit itself. It records what the repo already says about third-party material, what is shipped, and what a package must do before adding anything new. It does not change the top-level MIT license.

## Evidence used

- `LICENSE`: the kit's own MIT license.
- `THIRD-PARTY-NOTICES.md`: notices for adapted code and ideas.
- `docs/SOURCE-AUDIT.md`: audit of external analysis sources, using neutral labels only.
- `docs/manual/about.md`: the public acknowledgements page built into the manual.

## Findings

1. The kit stays MIT. `LICENSE` is present at the root and the manual links to it. No package changes the license or adds a second license file.
2. Adapted code is acknowledged in `THIRD-PARTY-NOTICES.md`: autoharness (redaction rules adapted in `skills_lib.py`), uefn-mcp-server (editor-state detection ideas in `uefn_session.py` and `win_procs.py`), and three MIT projects behind the router design. Their notices name the projects and keep the required permission text.
3. Ideas-only sources are labelled as such: RouteLLM (Apache-2.0) and free-claude-code (AGPL-3.0). `docs/SOURCE-AUDIT.md` says no code or documentation was copied from them. The controlling notice is `THIRD-PARTY-NOTICES.md`, so the public pages use neutral labels and do not quote private analysis notes.
4. The audit records two gaps honestly: Source B is named Apache-2.0 in a private catalog but the full licence text is not in the repo, and Sources C/E have no licence claim because nothing was copied from them. These are not blockers while the material stays ideas-only and no source code or skill text ships.
5. The Fab UI guide is referenced as a source of UI ideas in `docs/manual/fab-product-project.md`; it is not copied into the kit. If a future package copies text or images from it, that package must add a notice before shipping.

## Checklist for every new package

1. If the package only writes original kit code and docs: no notice is needed; say so in the final report.
2. If the package adapts code, rules, text or images from outside the kit: add a row to `THIRD-PARTY-NOTICES.md` with the source, the exact shipped path, the licence name and the required text, and update `docs/SOURCE-AUDIT.md` if the source was previously only an idea.
3. If the licence is unknown or AGPL/Apache-2.0: stop and ask the owner before copying anything; an idea-only note is not enough once code or documentation is copied.
4. Run `python tests/run_all.py` after any notice change so the generated manual and kit wiki stay in step.

## Decision for T-198

This review is added as a plan page; no files under `LICENSE`, `THIRD-PARTY-NOTICES.md` or `docs/SOURCE-AUDIT.md` change in this package.
