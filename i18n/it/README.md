<!-- i18n: lang=it source=README.md reviewed=no srcsha=29957bda1ecc -->
<!-- langs -->
**Languages:** [English](../../README.md) &#183; [Italiano](README.md) &#183; [Espa&#241;ol](../es-419/README.md) &#183; [Portugu&#234;s (BR)](../pt-BR/README.md) &#183; [Fran&#231;ais](../fr/README.md) &#183; [Deutsch](../de/README.md) &#183; [&#26085;&#26412;&#35486;](../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../ko/README.md)
<!-- /langs -->

<p><em>Traduzione automatica: correzioni benvenute. Testo di riferimento in inglese: <a href="../../README.md">README.md</a>.</em></p>

<p align="center"><img src="../../docs/images/logo.jpg" alt="Dream Bot Team for UEFN: AI agents for Fortnite maps" width="640"></p>

# UEFN Dream Bot Team: agenti AI e strumenti MCP per le mappe di Fortnite

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg?style=flat-square)](LICENSE) [![Latest release](https://img.shields.io/github/v/release/mimmo-the-root/UEFN-dream-bot-team?style=flat-square)](https://github.com/mimmo-the-root/UEFN-dream-bot-team/releases) [![Tests](https://img.shields.io/github/actions/workflow/status/mimmo-the-root/UEFN-dream-bot-team/tests.yml?branch=main&label=tests&style=flat-square)](https://github.com/mimmo-the-root/UEFN-dream-bot-team/actions/workflows/tests.yml) [![GitHub stars](https://img.shields.io/github/stars/mimmo-the-root/UEFN-dream-bot-team?style=flat-square)](https://github.com/mimmo-the-root/UEFN-dream-bot-team/stargazers)
![UEFN: Unreal Editor for Fortnite](https://img.shields.io/badge/UEFN-Unreal_Editor_for_Fortnite-blueviolet?style=flat-square&logo=fortnite&logoColor=white) ![Verse code](https://img.shields.io/badge/Verse-code-informational?style=flat-square) ![format: Agent Skills](https://img.shields.io/badge/format-Agent_Skills-0A7BBF?style=flat-square) ![last commit](https://img.shields.io/github/last-commit/mimmo-the-root/UEFN-dream-bot-team?style=flat-square) ![Claude Code kit](https://img.shields.io/badge/Claude_Code-kit-orange?style=flat-square) ![Fortnite maps](https://img.shields.io/badge/Fortnite-maps-blue?style=flat-square) [![Sitemap](https://img.shields.io/badge/sitemap-xml-lightgrey?style=flat-square)](https://mimmo-the-root.github.io/UEFN-dream-bot-team/sitemap.xml) [![Downloads](https://img.shields.io/github/downloads/mimmo-the-root/UEFN-dream-bot-team/total?style=flat-square&label=kit%20downloads&color=success)](https://github.com/mimmo-the-root/UEFN-dream-bot-team/releases)
![UEFN MCP tools mapped](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.mcp_tools&label=UEFN%20MCP%20tools%20known%20%2843.00%20list%29&color=informational&style=flat-square) ![proven UEFN MCP recipes](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.recipes_earlier_uefn&label=MCP%20recipes%20proven%20on%20an%20earlier%20UEFN&color=informational&style=flat-square) ![AI agents](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.agents&label=AI%20agents&color=success&style=flat-square) ![skills](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.skills&label=skills&color=informational&style=flat-square) ![lessons](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.lessons&label=genre%20lessons&color=success&style=flat-square)


**Dream Bot Team** è un kit gratuito e open source per Claude Code che costruisce, prova e migliora le mappe per **UEFN** (Unreal Editor for Fortnite) con una squadra di agenti AI. Tu descrivi il gioco; la squadra lo pianifica, lo costruisce tramite **UEFN MCP**, scrive il codice **Verse**, controlla il proprio lavoro con due revisori indipendenti e si ferma a chiederti quando un passo spetta a te. Non si cancella nulla alle tue spalle e non si pubblica nulla finché non lo dici tu.

**[L'idea alla base](docs/PHILOSOPHY.md)** (cinque minuti) | **[La storia](docs/MANIFESTO.md)** | **[Il manuale](https://mimmo-the-root.github.io/UEFN-dream-bot-team/)**

La v1.114 è la **prima tappa**, non la fine: l'intero percorso da un'idea a un MVP giocabile, e una base su cui continuare a migliorare. Non ci fermiamo qui.

## Cosa ottieni

- **Trentacinque agenti, ognuno con un solo compito** (venti agenti della squadra, cinque sotto-agenti UEFN MCP per il laboratorio e dieci agenti di area, ciascuno responsabile di una parte degli strumenti dell'editor). Chi scrive il codice non lo revisiona mai.
- **Un percorso che pianifica prima di agire.** Idea, specifica, piano, task, ambiente, build, audit, consegna. Un task è finito solo quando due revisori indipendenti sono d'accordo, e un passo che spetta a te appare come "tocca a te", mai come verde.
- **L'intero UEFN MCP mappato e seguito.** 109 toolset e 1676 strumenti su UEFN 6.0.0 (668 in lettura, 905 in scrittura, 103 in esecuzione, come li dichiara il server; 807 su 43.00, 388 su 42.40), trovati e confrontati da soli, così un aggiornamento silenzioso o uno strumento rinominato si nota; ogni strumento è in uno di cinque stati (provato su questo UEFN, provato su un UEFN precedente e da riprodurre qui, risposto, non provato, da riprodurre) e i noti strumenti che mandano in crash l'editor vengono rifiutati.
- **Un custode dei modelli gratuiti, attivo di default.** Un piccolo aiutante in background controlla solo i modelli gratuiti (un giro ogni 10 minuti, al massimo 100 chiamate al giorno, mai un modello a pagamento, in ogni modalità del router). Per spegnerlo, usa l'interruttore Custode sulla pagina Modelli della console oppure crea il file `Claude/KEEPER-STOP`; non costa nulla.
- **Un catalogo di 223 meccaniche di gioco** (`/mechanic`): cosa richiede ognuna, i suoi casi limite e i bug tipici, e come le gestisce UEFN.
- **Una Agent Console.** Una dashboard locale: chi lavora, a che punto è il gioco, cosa aspetta te, quanto è costato, e una pagina Score che confronta il gioco con il suo piano.
- **Impara dalle tue mappe** e tiene i tuoi dati sul tuo computer. Condividere le lezioni è facoltativo e privato di default.
- **Una modalità Fab** per i prodotti che vendi: il kit controlla il pacchetto secondo le regole di Epic e scrive la scheda di vendita e il manuale utente, e non installa nulla nel prodotto.
- **Gratuito, licenza MIT**, per un'isola o per cinquanta.

## Cosa è provato e cosa no

Separiamo ciò che è stato eseguito su un editor reale da ciò che è stato solo verificato offline. Ogni release ripete questa tabella.

| Parte | Stato |
|---|---|
| Ricette UEFN MCP (599 su 614) | Ognuna è stata eseguita e riletta su un editor reale di un UEFN precedente (43.00 e precedenti). Nessuna è ancora provata sulla build attuale di UEFN (6.0.0): la prova conta solo quando la build di UEFN è registrata insieme, quindi sono mostrate come provate su un UEFN precedente, da riprodurre qui |
| Mappa pilota Chicken Roundup (costruita tramite MCP, Verse compila, riferimenti riletti) | Costruita e riletta da un editor reale; un round completo con giocatori è in fase di validazione e questa riga cambia quando è stato giocato |
| Pagine della console, regole di design, test del kit | Verificati offline da test e da `ui_lint.py`; `tools/shoot_consoles.py` apre ogni pagina in un browser reale |
| Controlli Fab, simulatore di economia, controlli per le jam, controllo statico di Verse | Verificati offline su progetti di esempio |

## Quando NON ti serve questo kit

- Stai cambiando un dispositivo o una riga di Verse. Chiedi direttamente a Claude Code; il piano, la revisione e i documenti del kit sono un costo eccessivo per una correzione di dieci minuti.
- Scrivi già Verse con sicurezza e un assistente ti basta. Il kit ripaga quando segui molte mappe o vuoi una traccia di controllo.
- Il tuo progetto non è UEFN. Le ricette, la mappa MCP e gli agenti riguardano tutti Unreal Editor for Fortnite.
- Non usi Claude Code, oppure non vuoi file in più nel progetto. Una mappa riceve una cartella `Claude/` e le regole di progetto (un prodotto Fab non riceve nulla).
- Vuoi il consumo di token più basso possibile. Due revisori e documenti vivi costano token di proposito.

## Da un'idea a un gioco giocabile

| Passo | Tu digiti | Claude scrive | Decidi tu |
|---|---|---|---|
| Idea, genere, specifica | `/spec "la tua idea"` | `GAME-SPEC.md` (ciclo in 5 righe, storie, criteri di successo, rischi, fonti) | il genere, una approvazione |
| Principi e piano | `/game-plan` | `CONSTITUTION.md`, `PLAN.md` | una approvazione |
| Task | `/task-list` | la tabella Tasks di `ROADMAP.md` | niente |
| Controllo | `/consistency` | un report di sola lettura | cosa sistemare per primo |
| Ambiente e playtest | `/environment`, `/environment --playtest` | la lettura dell'ambiente, `PLAYTEST.md` | i passi che solo tu puoi fare |
| Audit | `/audit` | `AUDIT.md`: i bug piccoli corretti, quelli seri elencati | cosa fare di ciascuno di quelli seri |
| Consegna | `/delivery` | `DELIVERY-GATE.md` | spuntare ogni casella da solo, fare la release privata |

### Prova la demo pilota

Il kit include Chicken Roundup: specifica, piano, task e una checklist di playtest. **Non usare la tua mappa reale.** Crea un nuovo progetto UEFN vuoto, apri Claude Code nella sua cartella `Content`, esegui `/kit-update`, poi `/demo` (con te) oppure `/demo --auto` (l'AI approva ogni passo). Un cronometro nella pagina Docs misura la corsa. Se si ferma su rosso, fai solo ciò che dice e prosegui.

## La Agent Console

Un unico sistema di design per ogni pagina: il colore indica lo stato (verde fatto, ambra tocca a te, rosso bloccato, ciano in corso, grigio non iniziato), solo animazioni leggere, contrasto leggibile, parole semplici. Vedi [design della console](docs/console/DESIGN.md) e [prodotto della console](docs/console/PRODUCT.md).

**Console**, la squadra al lavoro (dati dimostrativi):

![Agent Console](docs/images/agent-console.png)

**Docs**, dall'idea alla consegna, con la prossima azione e ciò che tocca a te:

![Docs page, Plan tab](docs/images/agent-console-docs-plan.png)

**Skills**, ciò che aspetta te e ciò che il kit ha imparato:

![Knowledge page](docs/images/agent-console-skills.png)

**Flow**, la pipeline come lavagna, con i token per agente:

![Flow page](docs/images/agent-console-flow-of-flows.png)

Inoltre: **Stats** (tempo e token), **Score** (il gioco rispetto al suo piano, criterio per criterio), **News** (cosa è cambiato nel kit), **Models** (instradamento gratuito e chiavi) e **Fab** (il pacchetto del prodotto è pronto?).

## Novità (v1.108 - v1.124.150)

- **Da v1.124.108 a v1.124.150**: la pipeline automatica ha un interruttore di accensione e spegnimento e un interruttore per ogni task o release, si pulisce da sola e ruota i suoi log; la pagina Problemi elenca solo ciò che non va ancora; la pagina Flow mostra sempre cosa sta facendo la pipeline; la console e il manuale sono disponibili in altre lingue (`i18n/`).
- **v1.124.107**: i test del watchdog passano su una macchina senza Claude Code né OpenCode installati (runner di GitHub).
- **v1.124.95**: il kit agisce solo su progetti UEFN e ferma solo la console che ha avviato, mai un programma che tiene soltanto la porta.
- **v1.124.94**: la pipeline automatica avvia il proprio worker (Claude Code headless oppure OpenCode, quello installato; impostazione `pipeline.worker`), e dice chiaramente quando manca un programma worker.
- **v1.124.92**: Cod prenota ogni pacchetto del relay via script (cartella running, lease attivo, HEARTBEAT, task della roadmap), così la pagina Tasks è corretta mentre lavora.
- **v1.124.68**: la pagina Novità toglie la scheda della game jam e la lista dei file parcheggiati riprova da sola.
- **v1.124.67**: `exit` chiude il server della console e il guardiano della pipeline, e l'errore dell'hook Stop dopo un aggiornamento del kit è sparito.
- **v1.124.66**: i controlli di release passano su GitHub: un test bloccato non fa più crollare il runner, il test di reset-lab (solo Windows) viene saltato altrove.

- **v1.124.61**: correzioni di sicurezza nel router: i valori degli header non possono più spezzare una risposta, la riduzione del transcript legge il testo in un solo passaggio, il controllo Origin rifiuta un a capo finale.

- **v1.124.60**: tre modalità di costo (paid/mixed/free), la probe di avanzamento mantiene i pacchetti avviati, custode dei modelli senza limiti, cache calda per worker, guardiano/watchdog riparati, un unico percorso di decisione sui modelli.

- **v1.119, un agente per area.** Dieci agenti possiedono ciascuno una parte dei 807 strumenti dell'editor (letture, livelli e PCG, asset, dispositivi, Scene Graph, Verse e sessioni, UI, effetti e audio, profilazione, Sequencer); il guardiano tiene ciascuno nella propria area.
- **v1.118, meccaniche.** Un catalogo di 223 meccaniche con `/mechanic find`, `show` e `check`; 90 lezioni di riferimento per nove generi; controlli di accessibilità nel gate di consegna; "Approva tutto" per i pacchetti di lezioni; i numeri della Knowledge seguono il laboratorio.
- **v1.117, UEFN 43.00.** Nuovi nomi di strumenti, rilevamento automatico di strumenti nuovi, rinominati e rimossi, le skill di Epic, `uefn-version-upgrade` per ogni release, le skill di quest, profilazione e PCG, la barra del ciclo di ogni release nella pagina Docs, e la console vede gli script del worker.
- **v1.116, controlli onesti.** Un controllo che non ha potuto guardare viene segnalato come non valutato e mai come superato (gate di consegna, Score, `/kit-doctor`), e un documento oltre 40 KB viene letto a parti, non per intero.
- **v1.115, guide di genere e regole di design.** Guide di partenza per strategia (tower defense), sparatutto, deathrun e platform, avventura e RPG, simulazione e tycoon, più survival e roguelike; sette ricette di meccanica (loot box, ondate, negozio, livelli, bisogni, passi ordinati, checkpoint); brevi regole di design per sensazione, layout, camera e suono, e nemici; il pulsante Motion e la luce in alto funzionano di nuovo.
- **v1.114, studio e design.** `/spec` e `/game-plan` partono dalla conoscenza del kit e scrivono le loro fonti; `/environment` elenca ciò che solo tu puoi fare; un unico sistema di design per tutte le pagine della console (skill `console-ui` e `ui_lint.py`), pulsazioni più leggere, numeri allineati, niente strisce laterali; l'idea e la filosofia in parole e immagini.
- **v1.113, dalla specifica ai task.** `/game-plan`, `/task-list`, `/consistency`.
- **v1.112, parti da un'idea.** `/spec` con genere, tre varianti e criteri misurabili.
- **v1.111, un unico flusso per tutto ciò che condividi.** Lezioni, ricette, skill e prove MCP condividono stati e pulsanti.
- **v1.110, pagina Knowledge a schede, LEARN, Checklist Fab.**
- **v1.109, prodotti Fab, simulatore di economia, modifica sicura** (blocco dell'editor, piano di annullamento, controllo statico di Verse).
- **v1.108, pronto per la jam e pagina Score**; il kit si aggiorna da solo da GitHub.

Ogni versione è in [CHANGELOG.md](CHANGELOG.md).

## Per iniziare

Leggi **[il manuale](https://mimmo-the-root.github.io/UEFN-dream-bot-team/)**: una guida rapida di 15 minuti, l'installazione completa (una volta per macchina, poi una volta per progetto), la squadra, la console pagina per pagina e la risoluzione dei problemi. Lo stesso manuale è nel kit su `http://127.0.0.1:8765/manual/` mentre il server della console è acceso. L'installazione ha alcuni passi manuali di proposito, così vedi cosa viene installato.

## Struttura del repository

```
project-template/       Files copied into each map project's Content/ folder (hooks, document
                         templates, the Agent Console, the project rules)
user-level-agents/       The 35 agent definitions, installed once into ~/.claude/agents/
user-level-memory/       Base rules loaded in every session
user-level-skills/       Shared skills, installed once into ~/.claude/skills/
second-brain-template/   Optional Obsidian vault for reusable mechanics
docs/                    The manual, the console design, the philosophy and manifesto, decisions
CHANGELOG.md             Version history
```

## Contribuire

Issue e pull request sono benvenute, vedi [`CONTRIBUTING.md`](CONTRIBUTING.md). Se trovi un bug nel kit stesso, apri una issue indicando l'agente o l'hook coinvolto e cosa ti aspettavi rispetto a ciò che è successo. Segui il [Codice di condotta](CODE_OF_CONDUCT.md); segnala i problemi di sicurezza in privato come descritto in [`SECURITY.md`](.github/SECURITY.md). Le idee di design per le meccaniche delle Skill sono adattate da un progetto di terze parti (MIT, vedi `THIRD-PARTY-NOTICES.md`).

## Licenza

MIT, vedi [`LICENSE`](LICENSE). Usalo, fanne un fork, distribuiscilo nella configurazione del tuo team.
