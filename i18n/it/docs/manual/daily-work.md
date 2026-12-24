<!-- i18n: lang=it source=docs/manual/daily-work.md reviewed=no srcsha=bb9195e5483f -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traduzione automatica: correzioni benvenute. Testo di riferimento in inglese: <a href="../../../../docs/manual/daily-work.md">docs/manual/daily-work.md</a>.</em></p>

# Una giornata di lavoro

Come parlare con il team, come un task passa da idea a completato, e che cosa parte da solo dopo un playtest.

## Chiamare un agente

In una sessione aperta nella cartella `Content/` del progetto puoi:

- chiedere con parole semplici: *usa l'agente coder per implementare il checkpoint di respawn*;
- nominare l'agente per essere sicuro che risponda lui: `@"coder (agent)" implement the respawn checkpoint`;
- oppure descrivere semplicemente il task e lasciare che Claude scelga l'agente in base alla descrizione di ciascuno.

## Iniziare un nuovo gioco: dall'idea

Vuoi vedere prima tutto il percorso? Esegui `/demo` (con te) o `/demo --auto` (senza domande) in un progetto di prova nuovo e vuoto (mai nella tua mappa reale): costruisce un esempio completo, Chicken Roundup, e ne misura i tempi. I dettagli sono in *Dall'idea a un gioco giocabile*.

Un nuovo gioco parte da un'idea, tua o di Claude. Non ti serve un documento di design: bastano poche frasi.

1. **Crea un nuovo progetto UEFN vuoto.** Apri una sessione dalla sua cartella `Content`. Il kit chiede se è una mappa o un prodotto Fab; rispondi **mappa**, conferma, e aspetta che la configurazione finisca.
2. **Dai a Claude l'idea.** Ci sono due modi, e puoi combinarli.
   - *Hai già un'idea.* Dilla con parole semplici: che cosa fa il giocatore, dove, e perché è divertente. Per esempio: "una corsa a 4 giocatori attraverso un tempio che crolla, vince l'ultimo in piedi, round di tre minuti".
   - *Non ne hai ancora una.* Chiedine alcune: "dammi 5 idee di gioco per UEFN che due persone possano finire in 4 giorni", e aggiungi ciò che ti interessa (un genere, un tema, da soli o in squadra, mobile o no). Claude usa le skill di genere e ciò che il kit sa su retention e su ciò che UEFN sa fare davvero. Non accettare la prima risposta così com'è: chiedi varianti, una versione più piccola, o un mix di due idee.
3. **Esegui `/spec`.** Parte dalla tua idea (o ne propone tre), chiede il minimo indispensabile (idea, giocatori, durata del round, tema, giorni rimasti), e ti propone il genere da confermare: il genere è una tua decisione, e in una jam viene proposto a partire dal tema. Poi assegna un punteggio su 100 a tre varianti con la concept card (sette criteri di qualità, più se UEFN lo sa fare e se rientra nel tempo che hai). Sotto 60 indica come alzare il punteggio; puoi comunque andare avanti, ed è una tua scelta.
4. **Scrivi il loop e approva la specifica.** Con la variante vincitrice `/spec` scrive il loop giocabile in cinque righe (azione, regola, ricompensa, fine, perché giochi di nuovo), poi `Claude/docs/GAME-SPEC.md`: una prima storia che è il loop completo, da tre a cinque criteri di successo misurabili, ogni scelta che ha fatto al posto tuo (ipotesi), che cosa viene tagliato, e una tabella dei rischi tecnici (ciò che l'API non sa fare, passaggi che devi fare a mano come i riferimenti `@editable`, gli asset, le prestazioni). `python Claude/hooks/spec_check.py` è la lista di test della specifica: deve dire *Spec is ready*. Approvi una sola volta, specifica e punteggio insieme. Una nuova meccanica in seguito è una nuova storia, e una modifica a una specifica approvata ti chiede di nuovo conferma.
5. **Esegui `/game-plan`.** Solo con una specifica approvata. Scrive `CONSTITUTION.md` (le regole che non cambiano mai: nomi, budget, che cosa è vietato, quali piccoli bug il kit può correggere da solo) e `PLAN.md`: una sezione per ogni storia con i device (una ricetta collaudata, una skill documentata, oppure qualcosa da provare prima in un progetto di prova), gli asset che esistono davvero, i passaggi che puoi fare solo tu, e l'ordine di costruzione in due passaggi. Approvi una sola volta.
6. **Esegui `/task-list`.** Divide il piano in task dentro `ROADMAP.md`, ciascuno con una prova che puoi fare in gioco, la storia a cui appartiene, ciò che aspetta, e ciò che può andare in parallelo. I primi tre task riducono le parti più rischiose. `/consistency` è il controllo in sola lettura di specifica, piano e task, da fare in qualsiasi momento; un task o un piano che va contro la costituzione è un problema CRITICAL e non viene mai aggirato.
7. **Esegui `/environment` prima di costruire.** Legge il piano e ti dice, senza cambiare nulla, quali asset sono ancora da importare o creare, quali passaggi manuali sono tuoi, e che cosa puoi fare solo tu (Beta Access, scripting Python, il toolset MCP). Le correzioni sicure vengono fatte subito; la chiusura o la riapertura di UEFN viene chiesta prima, e un checkpoint Lore viene salvato prima del primo playtest.
8. **Costruisci la prima versione giocabile, poi fai il playtest.** Chiedi al coder il primo task del piano, e lascia girare i controlli (`/verse-check`). `/environment --playtest` scrive `PLAYTEST.md` a partire dalla specifica: per ogni storia ciò che ti aspetti e ciò che osservi, per ogni criterio di successo una casella. Una riga fallita diventa un task di regressione; i bug minori seguono il blocco Self-healing della costituzione. Poi prende il sopravvento il flusso normale qui sotto.

Se cambi idea, dillo in chat e chiedi al planner di aggiornare `ROADMAP.md`: è il piano che segue te, non il contrario.

## La prima sessione su un progetto

Chiedi **project-bootstrap**. Se nel progetto c'è già del codice, in pochi minuti scrive una mappa del progetto (`SPEC.md`), una lista di bug con un ordine di correzione (`BUGS.md`) e idee di retention (`RETENTION-NOTES.md`). Con un progetto vuoto ti fa domande e scrive le risposte in `ROADMAP.md` e `STATUS.md`. Non inventa mai ciò che non hai detto. Usalo una sola volta; le sessioni successive usano il flusso normale qui sotto.

## Il flusso normale

1. Apri il progetto in UEFN, poi avvia `claude` nella sua cartella `Content/`.
2. Chiedi al **coder** ciò che ti serve.
3. Lascia che **qa-regression** controlli i log, oppure lascialo girare da solo dopo un playtest.
4. Prima di chiudere, chiedi a **planner-docs** di aggiornare `STATUS.md`.
5. La volta dopo, di' *leggi lo stato del progetto* e Claude sa da dove avevi lasciato.

## Prima il piano: ROADMAP e STATUS

Tutto il team segue un ordine: **richiesta, task aperto, codice, revisione, task chiuso.** Nessuno scrive codice prima che esista un task.

La tabella `Tasks` in `ROADMAP.md` è l'unica fonte di verità.

| ID | Funzionalità | Status | Criteri di accettazione | Priorità |
|---|---|---|---|---|
| T-014 | Doppio salto | Done | Il giocatore può saltare una seconda volta in aria, una volta per caduta | MVP |
| T-015 | Restringimento tempesta, fase 2 | In progress | Il raggio della tempesta è al 50% al minuto 3 | MVP |
| T-016 | UI della classifica | To do | I primi 5 giocatori mostrati a fine round | Later |

Solo **planner-docs** aggiunge una riga, la modifica o la segna **Done**, e solo dopo che il coder ha ricevuto due verdetti PASS. Il coder può spostare una riga tra To do, In progress e Blocked, e nient'altro.

Una richiesta di funzionalità, passo per passo:

1. Tu dici *aggiungi un doppio salto*. Ancora nessun task corrisponde.
2. Il coder si ferma e chiede una riga di criteri di accettazione invece di indovinare.
3. Il planner apre il task T-014.
4. Il coder lo segna In progress e chiede a **intent-gate** se i criteri sono abbastanza concreti. Se no, la domanda arriva a te, non alla migliore ipotesi del coder.
5. Il coder scrive il codice e lo compila.
6. **intent-reviewer** verifica che il risultato corrisponda ai criteri, poi **compliance-reviewer** verifica le regole meccaniche del kit. Uno dei due può rimandare indietro il lavoro.
7. Il planner segna il task Done e aggiorna `STATUS.md`. Prima di una release, **release-gate** controlla che ogni task MVP sia Done.

> **Nota** `growth-manager`, `second-brain-librarian` e le piccole correzioni che stanno in `BUGS.md` non richiedono un task. La regola 13 in `~/.claude/CLAUDE.md` traccia il confine esatto.

## Le regole di base

Alcune regole stanno in `~/.claude/CLAUDE.md` e valgono per ogni progetto senza essere ripetute in ciascuno:

- **Nomi:** i nuovi contenuti nelle cartelle `custom_*`, le cartelle dell'Outliner con il nome delle aree della mappa, i device chiamati `<DeviceType>_<Function>`.
- **Un solo logger:** un unico schema `DebugLoggingEnabled`. Quando i log non bastano, la prima mossa è aggiungere log, non tirare a indovinare.
- **Sempre multigiocatore:** il coder e l'agente QA ragionano su autorità e più giocatori, non solo sull'anteprima in solitaria.
- **Prestazioni:** il bootstrap segnala il lavoro per tick, i cicli senza limite e le chiamate API deprecate; QA segnala i cali di FPS durante il playtest.
- **State machine** per la logica a fasi.
- **Un commento di intestazione** in ogni file Verse, con una descrizione aggiornata in inglese, la data reale e la versione. Non contiene uno storico delle modifiche: ogni modifica è scritta come una riga in `Claude/logs/verse-changes.jsonl` (che cosa è cambiato, perché, l'esito), accanto a `verse-errors.jsonl`. Alla prima sessione dopo l'aggiornamento il kit sposta le vecchie righe di storico dalle intestazioni esistenti in `Claude/docs/archive/`; il codice non viene mai toccato.
- **Uno stand DemoDisplay** per ogni device Verse personalizzato, con i suoi device sistemati sopra. I device la cui posizione conta per il gioco restano dove sono.
- **Un file che non si può cancellare viene parcheggiato, non forzato:** quando un file deve essere tolto (sostituito in un aggiornamento, obsoleto, un residuo di test) e al team non è consentito cancellarlo, viene spostato in una cartella `_to_delete` nella radice del progetto, in una sottocartella datata, e te lo segnala. Svuoti quella cartella quando sei sicuro. Lo stesso vale per il kit quando si aggiorna.
- **Device di supporto fuori dall'area di gioco,** raggruppati sul loro stand, così i giocatori non li vedono né li raggiungono mai.

## Dopo ogni playtest

Claude Code ha degli hook: comandi che partono quando succede un evento. Il kit ne usa uno che scatta quando un playtest finisce. Il server MCP espone un unico strumento generico, quindi l'hook non può distinguere uno stop dal suo nome da qualsiasi altra chiamata. Uno script piccolo legge la chiamata e agisce solo quando è davvero uno stop del gioco. Poi, da solo:

1. **qa-regression** legge i log e aggiunge ogni problema a `BUGS.md`, sotto "Newly reported";
2. **planner-docs** aggiorna `STATUS.md` e ordina i nuovi bug;
3. tutto viene scritto anche in `Claude/logs/`.

Qualsiasi altra chiamata MCP esce subito e non costa nulla.

> **Suggerimento** Una volta per progetto, fai un playtest e controlla che un log compaia in `Claude/logs/` solo quando lo **fermi**. Per le prime settimane leggi ogni tanto `BUGS.md` e i log, così puoi correggere una segnalazione sbagliata.

## Sessioni lunghe e passaggi di consegna

Una sessione lunga rallenta e costa di più perché la conversazione si riempie. Tre abitudini la mantengono sana:

- **`/handoff`** scrive una nota breve, `Claude/docs/HANDOFF.md` (obiettivo, cosa è fatto e verificato, file toccati, cosa non ha funzionato, passi successivi). Poi esegui `/clear` (o cambia model con `/model`) e avvia la nuova sessione con "leggi Claude/docs/HANDOFF.md e continua". La nuova sessione legge una pagina, non tutta la vecchia conversazione.
- **`/compact` con istruzioni**, per esempio `/compact keep the plan, the failing builds and the files we changed; drop the exploration`. Senza istruzioni, il riassunto tiene ciò che indovina sia importante.
- **`/rewind`** (o premi Esc due volte) torna a un punto precedente, nel codice, nella conversazione o in entrambi. Annulla solo le modifiche che Claude ha fatto con i suoi strumenti per i file: le modifiche fatte tramite comandi della shell, dagli agenti di supporto, o da te fuori da Claude Code non vengono annullate. A coprire questi casi ci pensano i punti di ripristino del progetto (`/restore-point`) e Git.

Se lasci una sessione in funzione di notte con UEFN aperto, Claude Code può aspettare che passino gli errori "overloaded" invece di fermarsi. Imposta `CLAUDE_CODE_RETRY_WATCHDOG=1` (serve una Claude Code recente, 2.1.186 o successiva) e, per limitare l'attesa, `CLAUDE_CODE_RETRY_WATCHDOG_MAX_WAIT_MS=1800000` (30 minuti; 2.1.295 o successiva). Il computer e UEFN devono restare accesi e aperti, e un errore sul limite di spesa blocca comunque l'esecuzione.

## Modifiche rischiose: i test di completamento vengono prima del codice

Per una modifica che può rompere qualcosa, chiedi i test di "fatto" prima del codice: vengono scritti in `tests/acceptance/`, eseguiti una volta e mostrati mentre falliscono, e solo allora inizia il lavoro. Il worker non può modificarli dopo (una regola di divieto), quindi non può far passare la modifica cambiando che cosa significa "passare". Un test sbagliato viene cambiato dal planner, non da chi fa il lavoro.

Per verificare il risultato facendo girare davvero il kit, usa la skill `verify`: un clone nuovo, un'installazione in una cartella usa e getta, la console avviata, ogni pagina caricata e due casi che devono fallire.

## Un pacchetto è finito solo quando il suo file è in `relay/done`

I worker su model gratuiti possono dimenticare che cosa hanno fatto. Il kit dà a ogni worker le stesse quattro righe: scrivi pacchetto, obiettivo e passi rimasti in cima al log notturno; spunta commit, risultato in `relay/outbox`, sposta in `relay/done`, riga di roadmap Done, in quest'ordine; scrivi `STOPPED AT <step>` prima di fermarti; all'inizio leggi per primi le ultime 20 righe del log notturno e `relay/running`. Il watchdog rafforza tutto questo: un pacchetto in esecuzione che ha già risultato e commit viene chiuso, non riavviato; con un risultato ma senza commit viene trattenuto e registrato finché non lo guardano tu o Cod.

## Consultare una meccanica prima di costruirla

Prima che il coder scriva una meccanica, `/mechanic find WORDS` e `/mechanic show ID` stampano la sua scheda: di che cosa ha bisogno, gli intervalli di parametri tipici, i casi limite, i bug che la gente incontra, le note su bilanciamento e accessibilità, e la riga su come la fa UEFN (un device, Verse, o nessun modo diretto; ogni riga dice se è stata verificata nell'editor). `/mechanic check ID ID ...` prende l'insieme che hai scelto ed elenca ciò che hai dimenticato (una meccanica che ne richiede un'altra), ciò che va in conflitto, i sistemi che costruisci una volta sola per più meccaniche, un costo approssimativo e la prima fetta da costruire. Il catalogo contiene 223 meccaniche da un dataset aperto (di pubblico dominio) e una colonna UEFN che cresce man mano che i device vengono verificati.

## Quando Epic rilascia una nuova versione di UEFN

Circa ogni 15 giorni. La skill `uefn-version-upgrade` è la procedura: salva i digest Verse prima di aggiornare, confrontali dopo (`digest_diff.py`), leggi ciò che gli strumenti hanno imparato da soli (Knowledge, *Editor tools*: strumenti nuovi, rinominati, riformulati e rimossi, anche dagli aggiornamenti silenziosi), dalle note di rilascio tieni solo ciò che riguarda il kit, e scrivi un file breve per ogni release. Un progetto fatto con una versione più vecchia va prima compilato, e si legge il primo errore, non l'ultimo.

## Comandi che girano senza chiedere

I nuovi progetti arrivano con una breve lista di comandi già approvati in `.claude/settings.json`: i controlli in sola lettura del kit (`verse_check`, `verse_map`, `text_scan`, `agent_cost`, e `ui_kit_check` con `--check` o `--diff`, eseguiti con `py -3`, `python` o `python3`) e i comandi Git in sola lettura `git status`, `git diff` e `git log`. Tutto ciò che scrive, elimina o pubblica ti chiede ancora conferma. I progetti fatti prima della 1.105.0 mantengono intatte le proprie impostazioni: per avere la stessa comodità, copia la lista `allow` da `project-template/.claude/settings.json` del kit nel file del tuo progetto, oppure aggiungi le regole una per una con `/permissions`.

## Molti progetti insieme

Il `STATUS.md` di ogni progetto ha lo stesso formato, quindi un breve script può esaminare tutte le cartelle dei tuoi progetti e costruire una sola tabella con l'ultimo aggiornamento, il passo successivo e i problemi aperti. Il kit non lo include perché dipende da come organizzi il disco.
