# Catalogo progetti — analisi3 (anonimizzato)

## Origine e metodo

- Origine: cinque cartelle locali fornite dal proprietario; percorsi, nomi di progetto, autori, aziende e URL omessi su richiesta.
- Analisi in sola lettura; nessun file sorgente modificato.
- `SKILL.md` trovati: 101 totali = 74 in un template di studio + 26 in una guida UI web/nativa (22 distribuiti + 4 fixture di test) + 1 in una skill di visual polishing; dataset e toolkit non ne contengono.
- Il filtro richiesto è “solo skill utili per il game”: escluse skill web/UI generiche, processi repo-specifici, orchestrazione team pesante e duplicati del kit.

## Sorgenti

1. **Template di studio multi-agente (MIT):** 49 agenti, 74 skill, 14 rule, 70 template, 18 hook; motori coperti Godot 4, Unity e UE5 C++/Blueprint, nessun UEFN/Verse. Utile come banca di discipline di produzione, non come codice da copiare.
2. **Guida UI web/nativa (Apache-2.0):** 1 skill, 24 comandi, 62 regole deterministiche. Le 26 `SKILL.md` trovate sono 22 copie harness-specific più 4 fixture; non sono 22 skill distinte. Non selezionata: UI web/nativa, non game.
3. **Dataset di meccaniche (CC0, tool MIT):** 223 JSON in 26 categorie, 534 relazioni tipizzate, 671 riferimenti a giochi, 178 meccaniche con grafo, circa 1,48 MiB di JSON. Nessun `SKILL.md`; è materiale di lookup, non una skill da importare.
4. **Toolkit Python per editor UEFN (AGPL-3.0, credito obbligatorio nella fonte):** 362 tool, dashboard, ponte MCP, 79 moduli, 147 file Python. Nessun `SKILL.md`. Rischio copyleft, path Windows/versione dipendenti e docs parzialmente obsolete.
5. **Skill di visual polishing web (CC BY 4.0):** 1 `SKILL.md`, 5 reference, 2 script. Non selezionata: non è una skill di gioco e non contiene Verse/UEFN.

## Shortlist — 12 candidati valutati

| # | Candidato | Sorgente | Perché è utile al game |
|---|---|---|---|
| 1 | `balance-check` | A | Trova outlier di potenza, progressioni rotte, strategie degeneri e disequilibri economici prima del playtest. |
| 2 | `art-bible` | A | Fissa silhouette, palette, tono e regole di produzione artistica prima di generare asset. |
| 3 | `asset-audit` | A | Controlla naming, budget, formati, reference orfani e asset mancanti a livello di progetto. |
| 4 | `content-audit` | A | Confronta quantità promesse nel design con contenuto realmente implementato. |
| 5 | `playtest-report` | A | Trasforma note di playtest in report strutturato con evidenze e severity. |
| 6 | `soak-test` | A | Protocollo di gioco prolungato per leak, stanchezza, edge case tardivi e sessioni lunghe. |
| 7 | `security-audit` | A | Controlla cheats, manipolazione salvataggi, exploit di rete ed esposizione dati in multiplayer. |
| 8 | `vertical-slice` | A | Validazione end-to-end del loop completo prima di espandere la produzione. |
| 9 | `review-all-gdds` | A | Trova contraddizioni tra documenti, strategie dominanti e derive dai pilastri di design. |
| 10 | `prototype` | A | Prototipo usa e getta con esito PROCEED / PIVOT / KILL, utile prima di costruire nel lab. |
| 11 | `mechanic-lookup` | C | Insegna a cercare meccaniche per ID, dipendenze, conflitti, parametri, edge case e pattern server-authority, traducendoli in UEFN. |
| 12 | `uefn-editor-automation` | D | Mappa le capacità utili di automazione editor (level health, arene, ponte Verse, quirks) senza importare codice. |

**Decisioni:** Sì a 11 candidati; No a `mechanic-lookup`. Il dataset resta materiale di consultazione, non skill importata nel kit.

## Skill create

Tutte riscritte da zero in inglese, con frontmatter solo `name`/`description`, sezioni obbligatorie, adattamento UEFN/Fortnite/Verse, riga nell'indice e commit dedicato:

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
| `uefn-editor-automation` | `1238b57` |

Le fonti esterne non sono state modificate.

## Esiti finali

- `python tool/validate_skills.py`: 91 skill, 0 errori; warning solo `last_reviewed`, `sources` e soft cap su alcune skill.
- `python tool/privacy_scan.py`: clean.
- Rigenerati manuale, stats, community stats e wiki kit: 23 capitoli, 22 pagine, `skills: 79`.
- `python tool/token_budget.py`: `skill entry points 281172 chars (~70293 tokens), baseline 195729` → OVER atteso; baseline non alzata.
- `python tests/run_all.py`: `188/189 steps passed`; unico FAIL `token_budget`.
- Telemetry/ledger ripristinati dopo la suite; nessun push.
