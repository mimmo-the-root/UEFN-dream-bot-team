# Catalogo progetti — analisi3

## Origine e metodo

- Origine: `Downloads/analisi3/`, 5 progetti, analisi in sola lettura; nessun file sorgente modificato.
- `SKILL.md` trovati: 101 totali = 74 nel template Studiogame + 26 in Impeccable (22 distribuiti + 4 fixture di test) + 1 in Unslop; Dataset e Toolbelt non ne contengono.
- Il filtro richiesto è “solo skill utili per il game”: sono escluse skill web/UI generiche, processi repo-specifici, orchestrazione team pesante e tutto ciò che duplica il kit.

## 1. Claude-Code-Game-Studios — MIT

- `Downloads/analisi3/Claude-Code-Game-Studios-main/Claude-Code-Game-Studios-main/`: template di “studio” con 49 agenti, 74 skill, 14 rule, 70 template, 18 hook; MIT, Copyright 2026 Donchitos.
- Nessun contenuto UEFN/Fortnite/Verse: motori coperti Godot 4, Unity, UE5 C++/Blueprint. Utile come banca di discipline di produzione, non come codice da copiare.
- 74 skill. Duplici o quasi con il kit: `design-review` (vs `game-design-review`), `localize` (vs `localization`), `perf-profile` (vs `uefn-profiling`), `ux-design`/`ux-review` (vs `game-ui-designer` + `game-design-review`), `smoke-check`/`qa-plan`/`regression-suite` (vs `tester` + `uefn-session-regression`), `release-checklist`/`launch-checklist`/`milestone-review` (vs gate del kit), `setup-engine` (vs version upgrade), `skill-test`/`skill-improve` (riguardano le skill stesse).
- Esclusi anche i team orchestrator (`team-audio`, `team-combat`, `team-level`, `team-live-ops`, `team-narrative`, `team-polish`, `team-qa`, `team-release`, `team-ui`) perché presuppongono una struttura di studio non installabile nel kit.

## 2. Impeccable — Apache-2.0

- `Downloads/analisi3/impeccable-main/impeccable-main/`: guida di design frontend per agenti coding; 1 skill, 24 comandi, 62 regole deterministiche per UI web/nativa. Apache-2.0, Copyright 2025 Paul Bakaus; NOTE cita parti MIT di terzi.
- 26 `SKILL.md`: 22 copie harness-specific di `impeccable` (`plugin/`, `cursor-plugin/` e 20 dotfolder) più 4 fixture sotto `tests/oracle/workspaces/ctx-pin/`; non sono 22 skill distinte.
- `plugin` e `cursor-plugin` non sono byte-identici: differiscono per frontmatter e sintassi del base dir.
- **Non selezionata**: è UI web/nativa, non game; le idee trasferibili (stati widget, contrasto, ritmo spaziatura, un solo momento di motion, evitare cliché) sono già coperte o assorbibili da `game-ui-designer` senza importare la skill.

## 3. Open Game Mechanics Dataset — CC0 / MIT

- `Downloads/analisi3/open-game-mechanics-dataset-main/open-game-mechanics-dataset-main/`: dataset engine-agnostic di meccaniche; 223 JSON in 26 categorie, 534 relazioni tipizzate, 671 riferimenti a giochi, 178 meccaniche con grafo, ~1,48 MiB di JSON; dataset CC0-1.0, tool MIT.
- Nessun `SKILL.md`. Non è una skill: è materiale di lookup con `required_systems`, parametri con range, edge case, bug comuni, note di bilanciamento, accessibilità e pattern multiplayer/server-authority.
- Utilità reale per il game: alta, se trasformata in una skill che insegna a consultare il dataset e tradurre una meccanica in termini UEFN/Verse. Non copiare il dataset nel kit.

## 4. UEFN-TOOLBELT — AGPL-3.0 + credito obbligatorio

- `Downloads/analisi3/UEFN-TOOLBELT-main (1)/UEFN-TOOLBELT-main/`: 362 tool Python per UEFN, dashboard Qt, ponte MCP, 79 moduli tool, 147 file Python. Licenza AGPL-3.0 con obbligo di credito visibile a Ocean Bennett; non è pip-installabile, si copia dentro `Content/Python`.
- Nessun `SKILL.md`. Materiale molto UEFN-specifico: `docs/UEFN_QUIRKS.md`, `DEVICE_API_MAP.md`, registry, tool di level health, arena/procedurali, Verse bridge.
- Rischio: AGPL-copyleft, credito obbligatorio, path Windows/versione dipendenti, bridge rimosso/riconfigurato, alcune docs obsolete. Se ne ricavi una skill, deve essere originale, senza copiare testo/codice, e deve dichiarare il credito richiesto.

## 5. Unslop — CC BY 4.0

- `Downloads/analisi3/unslop-main/unslop-main/`: skill di visual polishing per UI web generata con AI; 1 `SKILL.md`, 5 reference, 2 script; CC BY 4.0 con attribuzione obbligatoria a Damir Sokolovsky.
- **Non selezionata**: non è una skill di gioco e non c'è nulla di Verse/UEFN. Processi riutilizzabili (audit → direzione → approvazione → passi ordinati, catalogo segno→fix, “non cambiare una buona schermata solo per cambiarla”) sono già vicini a `game-design-review` e `game-ui-designer`.

## Shortlist — 12 candidati da valutare

| # | Candidato | Sorgente | Perché è utile al game |
|---|---|---|---|
| 1 | `balance-check` | Studiogame (MIT) | Trova outlier di potenza, progressioni rotte, strategie degeneri e disequilibri economici prima del playtest. |
| 2 | `art-bible` | Studiogame (MIT) | Fissa silhouette, palette, tono e regole di produzione artistica prima di generare asset. |
| 3 | `asset-audit` | Studiogame (MIT) | Controlla naming, budget, formati, reference orfani e asset mancanti a livello di progetto. |
| 4 | `content-audit` | Studiogame (MIT) | Confronta quantità promesse nel design con contenuto realmente implementato. |
| 5 | `playtest-report` | Studiogame (MIT) | Trasforma note di playtest in report strutturato con evidenze e severity. |
| 6 | `soak-test` | Studiogame (MIT) | Protocollo di gioco prolungato per leak, stanchezza, edge case tardivi e sessioni lunghe. |
| 7 | `security-audit` | Studiogame (MIT) | Controlla cheats, manipolazione salvataggi, exploit di rete ed esposizione dati in multiplayer. |
| 8 | `vertical-slice` | Studiogame (MIT) | Validazione end-to-end del loop completo prima di espandere la produzione. |
| 9 | `review-all-gdds` | Studiogame (MIT) | Trova contraddizioni tra documenti, strategie dominanti e derive dai pilastri di design. |
| 10 | `prototype` | Studiogame (MIT) | Prototipo usa e getta con esito PROCEED / PIVOT / KILL, utile prima di costruire nel lab. |
| 11 | `mechanic-lookup` | Dataset (CC0/MIT) | Insegna a cercare meccaniche per ID, dipendenze, conflitti, parametri, edge case e pattern server-authority, traducendoli in UEFN. |
| 12 | `uefn-toolbelt-guide` | Toolbelt (AGPL) | Mappa le capacità Toolbelt utili (level health, arena, Verse bridge, quirks) senza importarne codice; credito obbligatorio. |

**Decisioni:** Sì a 11 candidati; No a `mechanic-lookup` (il dataset resta materiale di consultazione, non skill importata nel kit).

## Skill create

Tutte riscritte da zero in inglese, con frontmatter solo `name`/`description`, sezioni obbligatorie, adattamento UEFN/Fortnite/Verse, riga in `docs/manual/skill-catalog.md` e commit dedicato:

| Skill | Commit |
|---|---|
| `balance-check` | `c8a8ebf` |
| `art-bible` | `ae33289` |
| `asset-audit` | `f4cd135` |
| `content-audit` | `ed1ef3d` |
| `playtest-report` | `8c40341` |
| `soak-test` | `a65d68b` |
| `security-audit` | `1dac832` |
| `vertical-slice` | `8537a96` |
| `review-all-gdds` | `d14ea0b` |
| `prototype` | `3a372f9` |
| `uefn-toolbelt-guide` | `1238b57` |

`uefn-toolbelt-guide` dichiara il credito obbligatorio a Ocean Bennett e non copia codice/docs AGPL. Le fonti esterne non sono state modificate.

## Esiti finali

- `python tool/validate_skills.py`: 91 skill, 0 errori; warning solo `last_reviewed`, `sources` e soft cap su alcune skill.
- `python tool/privacy_scan.py`: clean.
- Rigenerati manuale, `docs/kit-stats.json`, community stats e wiki kit: 23 capitoli, 22 pagine, `skills: 79`.
- `python tool/token_budget.py`: `skill entry points 281172 chars (~70293 tokens), baseline 195729` → OVER atteso; baseline non alzata.
- `python tests/run_all.py`: `188/189 steps passed`; unico FAIL `token_budget`.
- Telemetry/ledger ripristinati dopo la suite; nessun push.
