<!-- i18n: lang=it source=docs/manual/commands.md reviewed=no srcsha=ac2551dad030 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traduzione automatica: correzioni benvenute. Testo di riferimento in inglese: <a href="../../../../docs/manual/commands.md">docs/manual/commands.md</a>.</em></p>

# Tutti i comandi

Scrivi un comando nella chat di Claude Code. Un comando non parte mai da solo: lo scrivi tu, e ogni modifica aspetta comunque la tua approvazione. Questo elenco è scritto a partire dai file dei comandi, quindi è sempre quello reale.

## Dall'idea al gioco, in ordine

| Comando | Che cosa fa | Quando |
|---|---|---|
| `/spec [idea or material] [--new-idea] [--improve N] [--jam] [--days N] [--theme "..."]` | Avvia un gioco da un'idea, oppure itera la sua specifica: genere, idea con punteggio, loop in 5 righe, spec v0, rischi tecnici, un'approvazione | Hai un'idea, o nessuna: parti da qui. |
| `/mechanic find WORDS | show ID | check ID ID ...` | Cerca una meccanica di gioco (di che cosa ha bisogno, i suoi parametri, i casi limite, i bug, come la fa UEFN) oppure controlla un insieme di meccaniche prima di costruirle | Stai scegliendo che cosa fa il gioco: cerca una meccanica, oppure controlla un insieme prima di costruire. |
| `/game-plan [--jam]` | Trasforma la specifica approvata nei principi (CONSTITUTION.md) e nel piano tecnico (PLAN.md), con un'approvazione | La specifica è approvata. |
| `/task-list` | Divide il piano approvato in task (T-xxx) con criteri verificabili, storie, dipendenze e segni di parallelismo, pronti per il coder | Il piano è approvato. |
| `/consistency` | Controllo di coerenza in sola lettura di specifica, piano e task, con una gravità per ogni problema, prima di costruire o dopo una modifica | Prima di costruire: specifica, piano e task sono d'accordo? |
| `/environment [--playtest]` | Controlla l'ambiente del gioco pianificato (in sola lettura), sistema le cose sicure, elenca ciò che solo il proprietario può fare, poi la checklist del playtest | Prima di costruire e prima del playtest. |
| `/audit [fix]` | Controlla il gioco finito alla ricerca di bug: corregge da solo quelli minori entro i limiti, elenca quelli gravi per il proprietario | Una build è pronta: verificala rispetto alle regole, alla conformità Fab e dell'island. |
| `/delivery` | Prima della consegna: l'elenco di ciò che solo il proprietario può fare, la release privata, il controllo della memoria con i flag del proprietario, poi il playtest | Prima della release privata. |

## Guarda il kit al lavoro

| Comando | Che cosa fa | Quando |
|---|---|---|
| `/demo [--auto]` | L'intero flusso del kit su un gioco pilota, dall'idea al playtest, con i tempi: /demo con te, /demo --auto senza una sola domanda | Vuoi vedere l'intero flusso su un gioco pilota, in un progetto di prova nuovo e vuoto. |

## Fab e jam

| Comando | Che cosa fa | Quando |
|---|---|---|
| `/fab-check` | Esegui tutti i controlli Fab su questo prodotto, poi proponi una correzione per ogni problema e applica quelle scelte dal proprietario |  |
| `/concept-card` | Assegna un punteggio a un'idea di gioco sui sette criteri della jam di Epic più fattibilità e ambito (su 100) e scrivi la concept card |  |
| `/jam-check` | Controlla una candidatura alla jam prima di consegnarla (intestazioni Verse, nomi degli asset e lunghezza dei percorsi, diario di sviluppo, concept card) più l'elenco manuale |  |
| `/devlog` | Scrivi il diario di sviluppo della jam (che cosa è stato costruito, giorno per giorno, e come è stata usata l'AI) dai log del kit |  |
| `/text-scan` | Controlla i testi di pubblicazione alla ricerca di emoji, Unicode decorativo e caratteri invisibili |  |
| `/ui-kit-check` | Controlla che il Verse UI Kit di Epic e il suo AGENTS.md siano installati, e se Epic ha cambiato la guida |  |

## Verse e l'editor

| Comando | Che cosa fa | Quando |
|---|---|---|
| `/verse-check` | Chiedi a UEFN aperto di compilare il progetto Verse e segnala clean / errors / not analyzed |  |
| `/verse-map` | Costruisci o aggiorna la mappa Verse (indice, schede dei componenti, simboli, collegamenti) così nulla deve essere riletto |  |
| `/editor-changes` | Che cosa hanno cambiato gli agenti nell'editor aperto, sessione per sessione, e un piano per annullare la sessione più recente |  |
| `/mcp-snapshot` | Mappa ora l'MCP di UEFN (il kit lo fa anche da solo) e mostra ciò che è nuovo |  |
| `/learn-map` | Impara subito dal codice Verse, dai documenti di progetto e dai device nel livello, una fetta alla volta con un agente nuovo per ogni fetta; accoda le proposte di skill; segnala dove i documenti non concordano con il codice |  |
| `/performance [memory | spatial | trace]` | Misura la mappa aperta con il profiler durante una sessione di gioco e scrive Claude/docs/PERFORMANCE.md (metriche rispetto al budget, aree peggiori, correzioni); non cambia mai la mappa | La mappa rallenta o è pesante: misurala in una sessione di gioco (nuovo, non ancora provato su una mappa reale). |

## Sicurezza e continuità

| Comando | Che cosa fa | Quando |
|---|---|---|
| `/restore-point` | Punti di ripristino per il codice Verse e i documenti: creane uno, vedi che cosa è cambiato da allora, oppure annulla |  |
| `/handoff` | Scrivi un breve HANDOFF.md così una sessione nuova (o un altro model) può continuare senza rileggere tutto |  |

## Il kit stesso

| Comando | Che cosa fa | Quando |
|---|---|---|
| `/kit-update` | Aggiorna questo progetto all'ultima versione del kit ora; con --fetch scarica prima l'ultima release da GitHub |  |
| `/kit-doctor` | Controlla lo stato del kit di questo progetto e ripara i problemi comuni (versioni, hook, backup .verse, percorso del second brain) |  |
| `/riavvia-server` | Riavvia il server della Agent Console di questo progetto (dopo un aggiornamento del kit, o quando una pagina dice che il server non ha ancora una route) |  |

## Altri

| Comando | Che cosa fa |
|---|---|
| `/learn-slice` | Una fetta dell'apprendimento (genere, un blocco di codice, un blocco di documenti, i device o il blueprint); eseguita da /learn-map, un agente nuovo per fetta |
| `/pieces` | Divide un task grande in piccoli pezzi, ciascuno eseguito in una sessione breve nuova; i fallimenti vengono di nuovo divisi o ritentati su altri model, mai un arresto |
| `/relay` | Fai da worker della mailbox: controlla Claude/relay/inbox, esegui fino a 5 comandi in parallelo (relay_plan.py), rispondi in outbox (oppure mostra lo stato con `status`) |
| `/release-run` | Esegui una release dall'inizio alla fine dalle righe di ROADMAP: crea i pacchetti relay, il ciclo pm_routine/integrate/gate/task_status, fermati con il digest |
| `/verse-test` | Flusso di test Verse in gioco — scrivi i test, eseguili in una sessione, leggi i risultati |

## Due modi per vedere il flusso in azione

- `/demo`: il giro completo su un gioco pilota (idea, specifica, piano, task, ambiente, build, audit, consegna), chiedendoti a ogni approvazione.
- `/demo --auto`: lo stesso giro, senza domande: l'AI approva per te e lo annota. La pagina Docs mostra il cronometro.
