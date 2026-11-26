# Catalogo sorgente — applicazione desktop pilota (anonimizzato)

## Origine e metodo

- Origine: cartella locale fornita dal proprietario; percorso, nome del progetto e identificativi omessi su richiesta.
- Analisi in sola lettura; nessun file sorgente modificato.
- Natura: applicazione desktop per costruire isole UEFN con agenti specializzati, plugin installabili, listener Python, bridge MCP, UI e pipeline di rilascio.
- Licenza sorgente: source-available con restrizioni di redistribuzione; alcune parti terze MIT/GPL. Nessun testo, struttura, nome di file o provenienza copiata nel kit.

## Famiglie esaminate

- Guide all'app e reference di plugin: setup, recovery, gruppi e lane di scrittura, storage, publishing, testing, sandbox, template Verse, ricerca web.
- Agenti e profili: specialisti Verse, livello, materiali, VFX, modellazione 3D, UI, audio, QA, producer e reviewer.
- Comandi e modalità: agent/plan/ask, obiettivi collegati alla chat, cattura schermo.
- Pipeline e template: immagine, modello 3D, sprite sheet, PBR, game-ready, personaggi, localizzazione, PDF, playtest, pubblicazione privata, verifica in sandbox.
- Protocolli e regole: diagnosi → fix → verify, dimensione delle foglie, `Done.when` verificabile, regole sempre attive, gerarchia MCP prima e Python solo come rimedio.
- Bridge e routing: tool sempre attivi contro opzionali, serializzazione dei comandi, gateway editor unico, attesa del log atteso, lock dell'isola, delimitazione di testo non fidato.
- Build, test e rilascio: firma, packaging, policy CI, misurazione della findability delle skill, estrazione di lezioni dagli errori di compilazione.

## Cosa è stato assimilato

Cinque skill originali, riscritte da zero in inglese e adattate a UEFN/Fortnite/Verse:

| Skill | Commit | Validazione |
|---|---|---|
| `uefn-editor-dispatch` | `1237344` | 0 errori |
| `uefn-plan-verify` | `9010c9a` | 0 errori |
| `uefn-private-publish` | `c2c995c` | 0 errori |
| `uefn-safe-verification` | `0edfbd0` | 0 errori |
| `uefn-agent-discipline` | `ee36e4a` | 0 errori |

- Validazione finale: 67 skill, 0 errori, 80 warning attesi.
- Suite `python tests/run_all.py`: 189/189 passi dopo le fix Windows.
- Fix Windows applicate nel tempo: percorso assoluto di `sys.executable` accettato via basename, test con `sys.executable` invece di `python3`, `pid_alive` senza `os.kill` su Windows, gestione timeout/KeyboardInterrupt e CRLF nei test del manuale.
- Verifiche mirate: `privacy_scan.py`, `validate_skills.py`, `token_budget.py`, `build_manual.py --check`, `test_manual.py`.
- Baseline token: 195729 → 211871 char (+8,25%), sotto la tolleranza 10%; baseline non alzata.
- Indice, manuale HTML, stats e wiki kit ricostruiti; telemetria e ledger ripristinati dopo i test.

Nessuna provenienza, url o nome di progetto è riportato in questo catalogo.
