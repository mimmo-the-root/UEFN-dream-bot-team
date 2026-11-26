# Catalogo sorgente — installazione locale di applicazione desktop (anonimizzato)

## Origine e metodo

- Origine: cartella locale fornita dal proprietario; percorso e identificativi omessi su richiesta.
- Analisi in sola lettura; nessun file sorgente modificato.
- Data analisi: 2026-11-20. Ramo kit: `r1/oc-skills`.
- Natura: dati installati di un'app desktop con skill pack first-party, plugin UEFN/3D/media/account, cache, DB locale, versioni parziali e webview.
- Duplicati ignorati: 10 `SKILL.md` duplicati nelle versioni parziali, non inventariati.
- Conteggi: `uefn_plugins/` con 122 `SKILL.md` in 11 plugin; totale `SKILL.md` utili: 124.

## Licenze e provenienza

- Licenza source-available first-party per i pack ufficiali, anche quando il codice del plugin è MIT.
- MIT di terzi per un pack di minimalismo, 93 skill di modellazione 3D e script vendored.
- GPL-3.0-or-later per un tool di authoring 3D e per un add-on vendored.
- Proprietario per il plugin account, con redistribuzione negata.
- Servizi esterni a pagamento per due generatori 3D.
- Nomi di progetti, autori, aziende e URL omessi su richiesta. Nessun testo o struttura copiata.

## Valutazione

- Duplicati diretti con il kit: tabelle dati, level design, materiali, AI NPC, PCG, log editor, Verse e VFX.
- Parziali: NPC conversazionali, impostazioni sessione, modellazione, fisica, test, dispositivi piazzati, motore UE5 generico, input pointer, playtest, media kit.
- Nuovi: animazione, localizzazione, MetaHuman, entità Scene Graph, input touch, authoring 3D, ottimizzazione asset, export Unreal, impostazioni isola e test harness.
- Il pack di modellazione 3D offre soprattutto workflow, export, materiali, UV, texture e QA; la profondità artistica resta fuori scope.

## Decisione e skill create

Sì per 12 skill, No per 3. Le 12 skill sono state riscritte da zero in inglese, adattate a UEFN/Verse/Fortnite, con frontmatter solo `name`/`description`, sezioni Result / When to use / When not to use / Workflow / Errors / See also e un commit ciascuna.

| Skill creata | Commit |
|---|---|
| `scenegraph` | `bb2370f` |
| `virtualpointer` | `47ac729` |
| `localization` | `c66e562` |
| `animation` | `afafc48` |
| `playtester` | `5d1b60d` |
| `asset-authoring` | `ce81206` |
| `blender` | `ed88bdd` |
| `asset-optimization` | `9fb3d5f` |
| `unreal-export` | `78fa78f` |
| `islandsettings` | `e588251` |
| `metahuman` | `e668624` |
| `tester` | `b2bdf46` |

Non ricreate su richiesta: automazione browser, giudice tipizzato e disciplina di minimalismo codice. I duplicati già presenti nel kit non sono stati riscritti.

- `validate_skills`: 79 skill, 0 errori. `privacy_scan`: clean.
- Manuale, stats e wiki kit ricostruiti; 23 capitoli, skills 67.
- Suite finale: 188/189 passi, solo `token_budget` FAIL come previsto.
- Log, telemetria e ledger ripristinati; nessun push.

## Growth / token budget

`skill entry points 244002 chars (~61000 tokens), baseline 195729`: limite +10% = 215302. Con le 5 skill della tornata precedente l'occupazione era 211871; le 12 nuove aggiungono 32131 char. Baseline NON aggiornata: il fallimento di `token_budget.py` è atteso e registrato come crescita deliberata, non risolto alzando il numero.

Lavorazione completata; nessuna delle skill rifiutate è stata creata.
