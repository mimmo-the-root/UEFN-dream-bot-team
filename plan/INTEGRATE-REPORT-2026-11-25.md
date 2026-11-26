# Integrazione r1/* -> release/stable-1.124.59 (2026-11-26)

Esito: 57 rami uniti, 15 falliti, 10 saltati (incluso `r1/pkg-302`, richiesto dal pacchetto anche se non è più un ref locale).

## Conta roadmap

Prima (conteggio `rg -c` usato dal pacchetto): In progress 21, To do 38, Done 168.
Dopo (stesso conteggio): In progress 30, To do 38, Done 164.
Conteggio rigoroso sulle righe tabella dopo: In progress 24, To do 33, Done 146, Blocked 3. Ogni riga In progress restante ha già una ragione in una riga nel campo stato; non servono nuove righe.

## Verifica

- `git log release/stable-1.124.59` mostra i merge qui sotto; gli ultimi sono `3271b6a` (pkg-380), `59542fa` (pkg-391), `170163a` (pkg-387).
- Ogni ramo unito ha superato `python tests/run_all.py` nel worktree temporaneo creato da `integrate.py`.
- `python tools/pm_routine.py C:/UEFN_Progetti/root_ai_lab/Content/Claude --apply` eseguito: `applied: true`, `moved: []`.
- Nota tecnica: `pm_routine.py --apply` sposta solo i pacchetti da `later` a `inbox`; gli stati dei task sono già stati aggiornati da `integrate.py` durante i merge.

## Dettaglio rami

| Branch | Stato | Motivo |
| --- | --- | --- |
| r1/T-023 | skipped | ancora pending, non processato |
| r1/oc-skills | skipped | ancora pending, non processato |
| r1/pkg-281 | skipped | ancora pending, non processato |
| r1/pkg-299 | skipped | ancora pending, non processato |
| r1/pkg-300 | skipped | escluso dal pacchetto: lavoro in corso di altri worker |
| r1/pkg-302 | skipped | escluso dal pacchetto: lavoro in corso di altri worker |
| r1/pkg-300b | merged | sha d40da75af; unito da un driver ereditato prima dell'esclusione |
| r1/pkg-301 | merged | sha e24d2b71b |
| r1/pkg-303 | merged | gia nel rilascio prima di questa corsa |
| r1/pkg-304 | merged | gia nel rilascio prima di questa corsa |
| r1/pkg-305 | merged | sha d6f88e4c6 |
| r1/pkg-307 | merged | sha 7b682d230 |
| r1/pkg-312 | merged | sha 62888a2f5 |
| r1/pkg-313 | merged | sha 103c4e6ad |
| r1/pkg-314 | failed | conflitto di merge in project-template/Claude/hooks/docs_lint.py |
| r1/pkg-315 | merged | sha bdd845a51 |
| r1/pkg-316 | failed | conflitto add/add in project-template/Claude/hooks/open_tasks.py |
| r1/pkg-320 | failed | conflitti in docs/kit-stats.json e docs/manual/skill-catalog.md |
| r1/pkg-321 | failed | conflitto in CHANGELOG.md e whats-new.json |
| r1/pkg-322 | failed | conflitto in whats-new.json e test_watchdog.py |
| r1/pkg-323 | failed | conflitto in agent-console-flow.html e architecture_data.py |
| r1/pkg-324 | failed | conflitto in settings.json e agent-console-flow.html |
| r1/pkg-325 | failed | conflitto in telemetry_run.py |
| r1/pkg-326 | merged | sha 851ae163d |
| r1/pkg-327 | merged | sha 05d230653 |
| r1/pkg-328 | merged | sha eb61c0594 |
| r1/pkg-329 | merged | sha 58b2f49cd |
| r1/pkg-330 | failed | conflitto add/add in test_opencode_telemetry.py |
| r1/pkg-331 | merged | sha e5b85c630 |
| r1/pkg-332 | merged | sha f57ad7d51 |
| r1/pkg-333 | failed | conflitti in data/inventory.json e data/tiers.json |
| r1/pkg-334 | merged | sha 03803367f |
| r1/pkg-335 | failed | conflitti in kit-settings.json e agent-console-docs.html |
| r1/pkg-336 | failed | conflitto in tools/robustness_report.py |
| r1/pkg-337 | merged | gia nel rilascio prima di questa corsa |
| r1/pkg-338 | merged | gia nel rilascio prima di questa corsa |
| r1/pkg-339 | merged | gia nel rilascio prima di questa corsa |
| r1/pkg-340 | merged | gia nel rilascio prima di questa corsa |
| r1/pkg-341 | merged | gia nel rilascio prima di questa corsa |
| r1/pkg-342 | merged | gia nel rilascio prima di questa corsa |
| r1/pkg-343 | merged | gia nel rilascio prima di questa corsa |
| r1/pkg-344 | merged | gia nel rilascio prima di questa corsa |
| r1/pkg-345 | merged | gia nel rilascio prima di questa corsa |
| r1/pkg-346 | failed | test_mcp_preflight.py (253/254 passi) |
| r1/pkg-347 | merged | sha c0a4a9793 |
| r1/pkg-348 | merged | sha 91c220189 |
| r1/pkg-349 | merged | sha 6e71bad8a |
| r1/pkg-350 | merged | sha 23601fadc |
| r1/pkg-351 | merged | sha cfb9f5bf8 |
| r1/pkg-352 | failed | conflitto in hooks/relay_plan.py |
| r1/pkg-353 | merged | sha 29a4e23a4 |
| r1/pkg-356 | failed | conflitto in RELAY-README.md |
| r1/pkg-358 | merged | sha 3b7e404e1 |
| r1/pkg-363 | merged | sha bcad01297 |
| r1/pkg-364 | skipped | già fallito a questo tip |
| r1/pkg-370 | merged | sha bb2709a81 |
| r1/pkg-371 | merged | gia nel rilascio prima di questa corsa |
| r1/pkg-372 | merged | gia nel rilascio prima di questa corsa |
| r1/pkg-372b | merged | sha 7b8b16730 |
| r1/pkg-373 | merged | sha 454adce76 |
| r1/pkg-374 | merged | sha 19d6017a0 |
| r1/pkg-375 | merged | sha bfc9f0c99 |
| r1/pkg-376 | merged | sha 95084ccf4 |
| r1/pkg-377 | merged | gia nel rilascio prima di questa corsa |
| r1/pkg-379 | merged | gia nel rilascio prima di questa corsa |
| r1/pkg-380 | merged | gia nel rilascio prima di questa corsa |
| r1/pkg-381 | merged | gia nel rilascio prima di questa corsa |
| r1/pkg-382 | merged | sha dc2420a8d |
| r1/pkg-383 | merged | gia nel rilascio prima di questa corsa |
| r1/pkg-384 | skipped | già fallito a questo tip |
| r1/pkg-385 | merged | gia nel rilascio prima di questa corsa |
| r1/pkg-386 | merged | gia nel rilascio prima di questa corsa |
| r1/pkg-387 | merged | gia nel rilascio prima di questa corsa |
| r1/pkg-388 | merged | gia nel rilascio prima di questa corsa |
| r1/pkg-389 | skipped | già fallito a questo tip |
| r1/pkg-391 | merged | gia nel rilascio prima di questa corsa |
| r1/pkg-393 | merged | gia nel rilascio prima di questa corsa |
| r1/pkg-394 | merged | gia nel rilascio prima di questa corsa |
| r1/pkg-396 | merged | gia nel rilascio prima di questa corsa |
| r1/pkg-397 | merged | gia nel rilascio prima di questa corsa |
| r1/pkg-398 | merged | gia nel rilascio prima di questa corsa |
| r1/post-update-guardian-install | skipped | ancora pending, non processato |

## Ancora manuale

Risolvere i 15 conflitti/test falliti elencati sopra; nessun push, tag, bump, publish o delete è stato fatto.
