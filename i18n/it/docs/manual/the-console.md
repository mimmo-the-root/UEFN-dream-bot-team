<!-- i18n: lang=it source=docs/manual/the-console.md reviewed=no srcsha=c14787c90493 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traduzione automatica, correzioni benvenute. Testo inglese di origine (versione 1.124.139).</em></p>

# The console

Una pagina web locale che mostra cosa sta facendo il tuo team, cosa ha imparato il kit e cosa è cambiato.

La console viene eseguita sul tuo computer. Si avvia da sola quando apri una sessione in un progetto, all'indirizzo `http://127.0.0.1:8765/`. Nulla di ciò che contiene viene inviato da nessuna parte. Il menu in alto presenta Console, Stats, Roadmap, Flow, Knowledge, What's new, Score and Models, e poi Problems and Settings. Un prodotto Fab ha anche Checklist.

> **Suggerimento** Aprila a quell'indirizzo web, non come file dal tuo disco, e ricarica la pagina dopo un aggiornamento del kit.

## Console

La visualizzazione in tempo reale, disegnata come un piccolo sistema solare. Il capo del personale, che è la tua sessione principale di Claude, è il sole. Sei **pianeti** gli orbitano attorno, uno per gruppo: BUILD (coder), CONTROL (intent-reviewer), RELEASE (release-gate), MEMORY (l'Obsidian Vault), UEFN MCP (il server MCP) e UEFN AREAS (i dieci agenti che possiedono ciascuno un'area degli strumenti dell'editor, vedi [Your team](ch:your-team)). Gli altri agenti sono le **lune** del loro pianeta: ruotano attorno ad esso in direzione opposta e più lentamente. Un agente si illumina mentre lavora e un impulso viaggia da uno all'altro durante un passaggio di consegne. Tu sei la piccola carta rossa vicino al sole. Il server MCP pulsa a ogni chiamata all'editor, sia che provenga da una sessione o da uno script che passa attraverso il lab wrapper (l'impulso porta il nome del chiamante: il capo del personale, `cod`, o un agente d'area), e le linee tra l'agente che lavora, il suo pianeta e il sole si muovono mentre è in funzione. Un agente che ti sta aspettando ha un badge giallo.

- **Session running for** e **tokens this session** in una riga compatta in alto, così l'intero sistema rimane visibile senza scorrere. Il conteggio dei token è un'approssimazione, sommata dalla trascrizione della sessione; i suoi dettagli (in, out, cache) si trovano accanto al totale. Quando un fornitore di modelli non invia i conteggi della cache, il dettaglio della cache dice "not reported by this provider" invece di mostrare uno zero fuorviante.
- **Summary line** (1.114): una riga sotto il menu dice a che punto è il lavoro (attività completate, cosa sta costruendo Claude, cosa è costruito e aspetta il tuo playtest, bug aperti) e, quando solo tu puoi procedere, la frase color ambra "Your turn: play one round and tell Claude what you saw". Viene letta dalla roadmap del progetto e dalla lista dei bug, mai digitata.
- **Look and screen size.** L'aspetto predefinito è indaco intenso con un accento violetto; i cubi Aura offrono ancora gli altri cinque colori. Ogni pagina si adatta a un telefono (390px) e a un tablet (820px): l'intestazione va a capo, la barra delle schede scorre all'interno di se stessa e le tabelle scorrono all'interno del proprio riquadro.
- **The kit's numbers** (1.114): nella scheda accanto ai token, badge per **AI agents**, **skills**, **genre lessons** e **recipes proven on an earlier UEFN**, con lo stato degli agenti (idle, working, broken, waiting) sotto di essi. Sotto le schede, una striscia di badge mostra gli **UEFN MCP tools mapped** e i badge pubblici del kit (licence, release, downloads, stars, UEFN, Verse, Claude Code, Fortnite maps). I numeri vengono letti dal kit, non digitati a mano: se la striscia manca, ricarica la pagina dopo aver riavviato il server della console. Un badge con l'icona di un cervello mostra il [second brain](ch:the-second-brain): `off` in grigio, o il suo numero di pagine wiki, in ambra con quante fonti grezze attendono ancora di essere ingerite.
- Il **five-stage rail** segue l'attività corrente dall'intent-gate al planner-docs.
- L'**activity log** sulla destra elenca ciò che ogni agente ha iniziato e terminato.
- Un arco colorato attorno all'intero sistema, uno per gruppo, lungo quanto i token che quel gruppo ha utilizzato (ultimi 30 giorni). I numeri sugli archi sono quei token.
- Una piccola luce su ogni scheda: grigia quando è inattiva, verde mentre lavora, gialla mentre aspetta un aiutante, rossa quando è in funzione da un tempo sospetto.

Sotto le schede, **Tokens per agent (last 30 days)** apre una tabella con, per ogni agente, quante volte è stato eseguito e quanti token ha utilizzato (input, output, cache read, cache write, total) e su quale modello. Viene letta dalle trascrizioni che Claude Code conserva per ogni aiutante, quindi mostra solo ciò che esiste su questo computer: se non viene trovato nulla, dice "not available" invece di zero. Conta i token, non il denaro, perché i prezzi cambiano, ed esclude la tua sessione principale, che il riquadro sopra mostra già. La prima apertura può richiedere alcuni secondi mentre vengono lette le esecuzioni precedenti.

Sotto la mappa c'è una riga di sei interruttori rotondi. Ognuno mostra o nasconde qualcosa e la scelta viene ricordata in questo browser:

- **Token**: gli archi colorati attorno al sistema.
- **Queue**: un'etichetta rossa `⏳ n` su un gruppo quando alcuni dei suoi agenti sono in attesa di un aiutante.
- **Chain**: numeri 1, 2, 3 sulle linee degli agenti che stanno lavorando, nell'ordine in cui hanno iniziato.
- **Detail**: clicca su qualsiasi scheda per vedere cosa sta facendo, quanto spesso è stata eseguita in questa sessione e i suoi token, in una scheda sotto la mappa.
- **Pins**: premi Pin in quella scheda e l'agente rimane in una riga di piccole schede sotto la mappa.
- **Needs you**: una linea rossa sotto la mappa quando un agente è in attesa della tua approvazione.

La lunga spiegazione di ogni animazione è ripiegata sotto **How to read this page**.

**Why it is there.** Per rispondere a una domanda senza leggere un log: il mio team sta lavorando, su cosa, e c'è qualcosa di bloccato? L'anello mostra chi è occupato, il rail mostra a che punto è arrivata l'attività e la luce rossa avverte di un agente che è in funzione da un tempo sospetto.

![The Console page while a task runs (demo data)](images/shot-console.png)

Il riquadro **Your turn** elenca i passaggi che solo tu puoi compiere.

- **Queue depth** (1.124.60): le schede Cod e OpenCode mostrano ciascuna quanti comandi sono in attesa, quanti sono in esecuzione, quanti sono pronti per iniziare e quanti sono terminati oggi. Quando i comandi sono in attesa e nulla è in esecuzione, la scheda dice anche da quando, così una coda bloccata è visibile a colpo d'occhio.
- **Backlog in the summary line** (1.124.60): quando il riepilogo conta l'intero piano, le attività già terminate che si trovano nel Backlog vengono contate come `+N in Backlog` invece di essere perse dal totale.

## Stats

Numeri reali dai dati pubblici di Epic sulla tua isola: plays, unique players, minutes played, minutes per player, favorites, recommends, peak players e retention a day-1 e day-7, negli ultimi 7 giorni. Ogni riquadro ha un piccolo chip con la variazione rispetto al giorno precedente (`+26.3%`, verde per l'aumento, rosso per la diminuzione). Clicca su un riquadro per vedere il suo grafico: una barra sfumata spessa per giorno, il giorno migliore più chiaro. Un giorno senza dati da Epic è un punto, mai una barra inventata.

Epic solitamente mostra i numeri solo dopo che la mappa è stata pubblicata e ha avuto visitatori, quindi una nuova mappa mostra un messaggio invece di riquadri vuoti. La pagina richiede che il codice dell'isola sia salvato nel progetto.

**Why it is there.** I numeri di Epic ti dicono se le persone arrivano, rimangono e ritornano. La retention day-1 e day-7 sono quelle da tenere d'occhio: mostrano se i primi minuti funzionano e se vale la pena ritornare sulla mappa. L'analytics coach lavora sugli stessi numeri quando propone dei cambiamenti.

![The Stats page (demo data)](images/shot-stats.png)
## Roadmap

I documenti del progetto, letti da `Claude/docs/`: l'idea di gioco, le specifiche e il piano, la roadmap, i bug, lo stato e la prontezza al rilascio. È una vista di sola lettura di ciò che gli agenti mantengono aggiornato. Il percorso completo di un gioco si trova nel capitolo *From an idea to a playable game*.

**Cosa vedi**

- Tre barre di avanzamento in alto: **Roadmap progress**, **Bug fixing progress** e **Release status**.
- **Next action** (1.114): la scheda ha un ordine fisso: **Found** (dove siamo), **Advice** (cosa fa Claude), **Then** e infine, in una casella ambra, la **Question for you**. Ha un pulsante **Copy text**: nulla viene eseguito da solo, incolli il testo in Claude Code e ogni modifica attende comunque la tua approvazione. Un'attività che è completata e attende solo il tuo playtest viene mostrata come "Your turn", mai come "Claude is building". Il nome del progetto viene visualizzato accanto e nella linea di connessione (per un progetto UEFN il nome della cartella sopra `Content`).
- **The loop bar** (1.117): sotto i passaggi Release to Play and confirm, una barra mostra le attività del rilascio in corso (ad esempio `P1-R1: 6/11 tasks`). Quei passaggi si ripetono per ogni rilascio, quindi hanno il loro colore. Quando confermi il rilascio in *Play and confirm*, la barra si sposta al rilascio successivo della colonna Release di `ROADMAP.md`; *Later* è il backlog e non viene conteggiato. Lo stesso passaggio mostra un contatore delle attività completate.
- **Running means In progress** (1.124.117): non appena un worker prende un pacchetto, ogni attività che copre mostra **In progress**; se il pacchetto viene restituito, ogni attività riottiene il suo stato precedente.
- **A switch per task, a whole release or section, and Fix all** (1.124.116): ogni rilascio, e le sezioni Tasks, Bugs, Audit e Performance, hanno **Put in pipeline** e **Take out**. Funzionano come l'interruttore, una volta per attività, dopo un elenco di ciò che verrà messo in coda e ciò che viene saltato (fatto, in attesa di te, già in coda, in esecuzione). **Fix all** sposta anche le attività che attiva nel rilascio attivo in `ROADMAP.md` (il rilascio più basso con un'attività in corso), mantenendo una copia del file in `Claude/backup`. Ogni riga di attività aperta ha un interruttore, *in the pipeline* o *off*. On chiede prima, poi mette in coda solo quell'attività: il suo pacchetto in attesa viene spostato nuovamente nella coda, oppure viene creato un comando da un testo fisso. Off rimuove un'attività solo finché non è iniziata: il pacchetto torna in attesa e le routine del planner lo lasciano lì, oppure un comando creato dall'interruttore viene parcheggiato in `Claude/relay/withdrawn`. Un'attività in esecuzione, o una accodata in un comando condiviso con altre attività, ha l'interruttore bloccato su on con la relativa motivazione. Il banner e la colonna di stato mostrano **Scheduled**, **In progress**, poi **Done**. La scheda Audit mostra, per ogni risultato, l'attività e il rilascio che la portano (la colonna Source di `ROADMAP.md`: `AUDIT #4`). Se nessuna sessione di Claude Code sta monitorando la casella di posta, il banner dice **Nobody is listening**; dal 1.121.6 una nuova sessione avvia `/relay` da sola (spegnila con un file vuoto `Claude/relay/NO-AUTOSTART`).
- **The Pipeline column** (1.124.119): nelle tabelle delle attività l'interruttore si trova nella sua colonna subito dopo l'ID. La parola accanto è lo stato reale: **running** (un worker sta lavorando all'attività ora), **blocked**, **no worker** (il suo pacchetto è reclamato ma nessun worker è attivo su di esso), **shared command**, **in pipeline** (in coda) o **off**.
- **The Roadmap tab** (1.122): i rilasci in corso o in coda si trovano in una griglia di massimo quattro per riga, quelli terminati sono una riga sottile ciascuno sotto di essa: nessuna barra di scorrimento orizzontale. Ogni lavoro è un'attività con un *Kind* (feature, bug, audit, perf) e una *Source* (`B-033`, `AUDIT #7`, `PERF #2`).
- **Audit and Performance tabs** (1.117): nella seconda riga di schede (Roadmap, Tasks, Bugs, Audit, Performance, Documents), *Audit* mostra l'ultimo audit (bug per gravità, cosa è stato verificato e cosa no) e *Performance* mostra `PERFORMANCE.md` (metriche rispetto al budget, memoria in MB, le aree peggiori). La seconda riga ha lo stesso aspetto del menu in alto.
- **The workflow as arrows** (1.114): Idea, Spec, Genre, Plan, Release, Environment, Build, Your turn, Learn, Audit, Delivery, Play and confirm. La freccia del passaggio in corso è accesa e pulsa; un passaggio terminato diventa completamente verde; quelli non iniziati sono grigi. Quando un passaggio termina, la pagina apre il successivo da sola, quindi mentre Claude Code lavora non devi cliccare: Build mostra ogni riga di attività illuminarsi mentre cambia, Environment ogni riga di scenario. Un'attività bloccata su qualcosa che solo tu puoi fare rende la freccia Build rossa e il flusso si interrompe lì finché non agisci. Roadmap, Tasks, Bugs, Audit, Performance e Documents sono le piccole schede sottostanti. Ogni passaggio mostra la sua pagina anche prima che ci siano dati (grigia, con il comando che la riempie), così puoi vedere cosa sta arrivando.
- **Your turn and Play and confirm** (1.115): due passaggi in cui agisci solo tu. Il passaggio "Your turn" elenca ciò che la build attende (un campo dispositivo che gli strumenti non possono riempire, una scelta), ciascuno con un pulsante **Done**; l'agente attende e procede da solo quando tutto è fatto. L'ultimo passaggio elenca le cose principali che fa il giocatore (dal loop di gioco); tu giochi e premi **Gameplay works: confirm** solo se hai visto che funziona. Ciò che l'agente ha controllato da solo durante la build viene mostrato nel pannello Build, non ti viene chiesto di nuovo.
- **Ideas** (Idea step): una scheda per idea, fino a 5, ciascuna con il suo punteggio, verdetto, punti deboli e cronologia dei punteggi, e una scheda **Compare**. Con `/spec --improve N` rielabori un'idea per aumentarne il punteggio; `/spec --new-idea` ne aggiunge un'altra. Se hai materiale tuo (appunti, una specifica scritta a metà) dallo a `/spec`: è il punto di partenza; senza nulla, Claude Code propone tre idee e lavora con te.
- **A new map** mostra qualcos'altro apposta: le tre schede in alto diventano il viaggio (0 di 8 passaggi), i bug 0 e il rilascio non iniziato, e la scheda della prossima azione offre solo due ingressi: il tuo gioco (`/spec`) o la demo (`/demo`, `/demo --auto`), ciascuna con un pulsante di copia.
- **The demo clock** è una casella accanto alla prossima azione, visibile a meno che non premi **Hide next action and demo**: ore, minuti e secondi in riquadri, a 00:00:00 finché non inizia una demo. Mentre è in esecuzione mostra la fase in corso; quando ha finito dice "Last demo finished in ..." con la data, così una vecchia esecuzione non viene mai scambiata per una attuale.
- **The same header on every page**: la striscia dell'isola (con una nota mentre la mappa non è pubblicata), poi il dettaglio della pagina. La sessione, i token e le schede del progetto rimangono solo sulla pagina Console, così le altre pagine mantengono il loro spazio per i dati. Sotto la striscia una riga mostra i comandi utili su quella pagina, e il piè di pagina di ogni pagina collega a **All commands**, l'elenco di ogni comando del kit (capitolo `/commands`, scritto dai file di comando, quindi è sempre quello reale).
- **Pilot demo** (la casella demo sopra i passaggi): **Copy text** accanto a `/demo` (con te) e `/demo --auto` (da sola). Eseguono l'esempio completo Chicken Roundup in un progetto di test; il **Demo timer** mostra il tempo totale in alto e, più piccolo sotto, la fase in corso con il suo tempo; si ferma quando tutto è pronto.
- **Files parked for cleaning** (pagine What's new e Models): il kit non elimina mai i tuoi file; quelli sostituiti o vecchi attendono nella cartella `_to_delete` del progetto. **Open the folder to inspect** la mostra nel file manager; **Delete everything** o **Delete this one** (una cartella parcheggiata alla volta, con un secondo clic per confermare) la pulisce quando decidi. I vecchi progetti vengono migrati automaticamente su `/kit-update`: la vecchia cartella di copia della demo viene spostata lì.
- **Roadmap, open tasks by release**: cosa resta da fare, raggruppato per il rilascio a cui appartiene.
- **Open bugs, sorted by severity**: i peggiori per primi, con lo stato.
- **Recent status**: le priorità e le azioni che attendono te, prese da `STATUS.md`.
- **Documentation**: una scheda per documento (`GAME-SPEC`, `CONSTITUTION`, `PLAN`, `STATUS`, `ROADMAP`, `SPEC`, `BUGS`, `RETENTION-NOTES`, `RELEASE-READINESS`; i primi tre portano un badge NEW). Cliccane una per leggerla, renderizzata o come testo grezzo. Un documento che non esiste ancora dice "not created yet" invece di non aprirsi.
- **Live, who is working now**: gli agenti attivi in questo momento.

La pagina segue i file: quando un agente salva un documento, la pagina si ridisegna entro circa cinque secondi, così puoi tenere la scheda aperta.

**Why it is there.** Così puoi vedere a che punto è il progetto senza aprire i file, e controllare cosa hanno scritto gli agenti. `planner-docs` è l'unico che modifica la roadmap e lo stato; tu leggi e approvi ciò che richiede la tua decisione.

![The Roadmap page, Roadmap tab (demo data)](images/shot-docs-road.png)

![The Roadmap page, Idea tab](images/shot-docs-idea.png)
## Flow

Una mappa in tempo reale di come funziona il kit, in sei colonne: Actors, Control, Hooks and guards, Orchestration, Router and skills, e MCP, UEFN and kit.

**Cosa vedi**

- Numeri in alto: tracce attive, relay, roadmap, agenti e attività completate.
- Una timeline (15 min, 1 h, 6 h, 24 h, **Live**) per rivedere il passato.
- Sulla destra, Tracce parallele, Flussi (selezionane uno e il suo percorso si illumina) e Passaggi.
- Le schede in basso elencano agenti, skill, hook, MCP, provider, comandi e il secondo cervello.

**Perché è lì.** Per vedere dove si trova un'attività, cosa sta facendo e perché è in attesa.

![La pagina Flow (dati demo)](images/shot-flow.png)

**Cosa è in esecuzione ora.** Ogni pacchetto che un worker possiede ha la sua riga: chi lo ha, l'attività, il sotto-agente (dal momento in cui inizia), il modello e se sta lavorando, se è in attesa del modello, in pausa perché i modelli gratuiti sono occupati, bloccato o interrotto, con il relativo motivo. Un triangolo rosso su una casella mostra cosa non ha funzionato lì: un guardian della pipeline in stallo, un passaggio fallito, una roadmap bloccata o un lease scaduto. Un worker che sta solo aspettando non illumina la mappa.

## Knowledge

**Knowledge** mostra ciò che il kit ha imparato e cosa ti aspetta. In alto, quattro schede (cosa ti aspetta, lezioni, ricette, i progetti da cui il kit impara), ciascuna con un anello e un blocco **LEARN** con un pulsante: *Learn from this map* o *Learn from this product*. Sotto di essi, le schede:

- **To approve**: lezioni dal tuo lavoro, pacchetti di lezioni e ricette che sono tornate dalla community e le lezioni di un prodotto Fab. Un unico elenco, cinque per pagina, con *Approve all*. Ciò che approvi lascia l'elenco.
- **To share**: tutto ciò che può lasciare il tuo computer (lezioni, ricette, la prova MCP UEFN) in un unico elenco, con il suo stato (raccolto, pronto, condiviso, privato) e un pulsante **Keep private**. Sul computer del responsabile, gli elementi pronti vengono rilasciati con la versione successiva; la scheda Community ha un interruttore *View* (Maintainer / Contributor) per vedere ciò che vede un utente.
- **Lessons**, **Recipes**, **Skills**: tutto ciò che il kit sa, con filtri e una ricerca.
- **Maps & products**: ogni progetto da cui il kit impara, con una barra per indicare quanto è stato appreso.
- **This map** (o **This product** in un prodotto Fab): il genere e il tipo, i passaggi dell'apprendimento, il blueprint e le ricette del progetto in cui ti trovi.
- **Editor tools** (prima della 43.00: UEFN MCP): l'intero set di strumenti nei medesimi cinque stati, per strumenti e per ricette: **proven on this UEFN** (la chiamata esatta ha funzionato mentre si svolgeva un lavoro reale, sulla build UEFN attualmente aperta), **proven on an earlier UEFN, replay here** (ha funzionato prima, sulla 43.00 o versioni precedenti, oppure la build non è stata registrata (righe prima della 1.124.76): non provato qui finché una chiamata della stessa forma non funziona su questa build), **answered** (lo strumento ha risposto una volta), **not tried** e **to replay** (una chiamata fallita, o uno strumento che Epic ha modificato, rinominato i suoi argomenti o rimosso). La riga *By area* è chiusa per impostazione predefinita (indica quante aree ci sono, quante hanno uno strumento provato e le tre più grandi); aprila per vedere una barra con gli stessi quattro colori per area, in due colonne. La pagina ricorda se l'hai lasciata aperta e un nome di area lungo viene accorciato con un tooltip che mostra il nome completo. Accanto, *Autodiscovery* mostra ciò che è stato trovato automaticamente (strumenti nuovi, rinominati, riformulati, rimossi; date di primo avvistamento; skill di Epic) e un elenco compatto *Not in the kit yet*. Sotto la riga delle ricette, *Checked against the editor tools* indica quante ricette sono invariate, rinominate (nuovo nome), hanno argomenti modificati, hanno il loro strumento rimosso o sono ambigue, e quante usano uno strumento che il server contrassegna come scrittura o esecuzione. La riga *Validation* conta ogni strumento come **ok** (ha risposto), **failed** (una chiamata che ha dato errore, in rosso, solo quando ce n'è una) o **not tried** (nessuno l'ha ancora chiamato, in grigio): uno strumento mai chiamato non viene mai conteggiato come fallito. I numeri seguono il laboratorio: ogni chiamata con risposta nel suo registro sposta uno strumento in *answered*. Si riempie da solo, vedi [The MCP engine](ch:mcp-engine).
- **Community**: l'interruttore per condividere, trattato in [Community](ch:community).

In un prodotto Fab la console ha anche una scheda **Checklist** (vedi [A Fab product project](ch:fab-product-project)).

Le schede riportano piccoli contatori con numeri reali, nascosti allo zero: **Knowledge** mostra le lezioni o gli aggiornamenti dei pacchetti in attesa del tuo sì (più un genere da confermare), **Roadmap** mostra le attività che ti attendono (il tuo playtest o la tua decisione). La scheda corrente è una pillola piena con una sfumatura morbida. Altro in [Skills and lessons](ch:skills-and-lessons).

**Perché è lì.** Il kit impara dalle tue mappe e tu decidi cosa conservare. Questa pagina è dove approvi o rifiuti una lezione, vedi quanto del set di strumenti di UEFN il kit utilizza realmente e scegli se condividere qualcosa con la community.

![La pagina Knowledge (dati demo)](images/shot-skills.png)

## What's new

L'ultima versione spiegata in modo semplice, le skill migliorate, i principali contributori, i ringraziamenti e un link per inviare un problema su GitHub. Subito sotto i numeri, una piccola scheda ti chiede di mettere una stella sul repository e di seguirci per gli aggiornamenti su X. Mostra anche la tua parte: se la condivisione è attiva, quante lezioni hai condiviso e se la tua mappa è pubblicata.

**Perché è lì.** Dopo un aggiornamento, per sapere cosa è cambiato e se ti riguarda, e per vedere il contributo della community.

![La pagina What's new (dati demo)](images/shot-news.png)

## Models

Routing libero attivo o disattivato, come funziona Cod (Free, Paid (plan), Mixed (plan then free), Safe), le tue chiavi provider con **Test keys**, il Keeper, i modelli utilizzati nelle ultime 72 ore e gli ultimi errori. È necessario che il router gratuito sia in esecuzione: vedi [Free models and 24/7](ch:free-models).

**Perché è lì.** Così puoi scegliere quanto costa una sessione e vedere quali modelli gratuiti rispondono davvero.

![La pagina Models (dati di esempio)](images/shot-models.png)

## Score

Quanto è avanzato il progetto rispetto al suo piano, rilascio dopo rilascio. Un grafico mostra il piano, ciò che è costruito e ciò che è provato, con una previsione basata sul ritmo attuale. Sotto di esso, ogni criterio ha un semaforo (rosso agisci ora, giallo attenzione, verde tutto bene) e un numero che indica dove lavorare per primo. I criteri primari sono i criteri di qualità del concorso o del genere (70 punti); quelli aggiuntivi sono i nostri (fattibilità, portata, fidelizzazione, prontezza alla pubblicazione, documentazione; 30 punti); una traccia bonus è mostrata ma non conteggiata.

Nulla viene digitato a mano. La pagina legge ROADMAP, BUGS e il verdetto di prontezza al rilascio del progetto, quindi chiudere un'attività o un bug nei documenti sposta il punteggio da solo. Le attività che la pagina non può collegare a un criterio vengono elencate e il team le classifica. Nuovi criteri vengono proposti nella pagina Knowledge e richiedono la tua approvazione.

**Readiness** (1.114): sotto le quattro tessere, un numero onesto su 100. Conta solo il lavoro provato (i bug aperti lo abbassano già); un criterio alimentato da una singola attività conta la metà, perché un campione piccolo prova poco; un'attività contrassegnata come Done senza una prova scritta dopo la parola conta la metà, e la pagina lo specifica. Il criterio **Scope** confronta il piano con il numero di attività all'inizio del lavoro: mentre il piano è ancora in fase di scrittura, non conta come ampliamento dell'ambito (scope creep).

**Perché è lì.** Per vedere a colpo d'occhio cosa manca in un progetto avanzato e per confrontare un rilascio con il precedente.

![La pagina Score (dati demo)](images/shot-score.png)

## L'intestazione, in ogni pagina

Logo, titolo e versione, il menu, poi una riga sotto il titolo: **Aura** (sei piccoli cubi che cambiano il colore d'accento), **Drift** (il colore sfuma da solo da uno all'altro) e **Motion** (mostra sempre il movimento, anche quando il tuo sistema ha gli effetti di animazione disattivati). Poi **♪ Music** e un piccolo cursore del volume: musica di sottofondo mentre lavori (vedi sotto). Sotto il menu, la striscia dell'isola: il progetto, il codice dell'isola (`0000-0000-0000` finché la mappa non viene pubblicata, così la striscia non si muove) e il chip del genere.

## Musica di sottofondo

**♪ Music** nell'intestazione riproduce i file audio di `Claude/music` nel tuo progetto uno dopo l'altro, in loop (mp3, m4a, mp4, ogg, wav; ordine alfabetico, quindi inizia i nomi con `01 `, `02 `... per sceglierlo). Il cursore accanto imposta il volume. L'interruttore, il volume, la traccia e la posizione vengono mantenuti dal tuo browser, quindi un'altra pagina della console continua la musica; dopo un cambio pagina il browser potrebbe richiedere un clic: il pulsante dice quindi **Resume**. Il kit include una traccia, `Nocturnal Focus.mp3`, una volta: eliminala o aggiungi la tua, un aggiornamento del kit non toccherà mai più quella cartella. Le istruzioni sono anche in `Claude/music/README.md`.
## Aspetto e movimento delle pagine (1.114)

Ogni pagina è costruita con gli stessi elementi, così impari una pagina e le conosci tutte.

- **Il colore indica lo stato**: verde è completato e verificato, ambra è il tuo turno, rosso è bloccato, ciano è in esecuzione, grigio non è iniziato. Una forma a punto o una parola accompagnano sempre il colore.
- **Il movimento mostra vita, e costa quasi zero**: un anello attorno a ciò che è in esecuzione, un respiro lento su ciò che attende, una luce che scorre sul passaggio in corso. Nulla si muove quando nulla è in esecuzione. Se il tuo sistema richiede una riduzione del movimento, ogni animazione si ferma.
- **I numeri si allineano** nelle tabelle e nei contatori, e le righe di testo rimangono abbastanza brevi da essere lette.
- **I pannelli respirano**, ognuno con il proprio ritmo (da 3 a 6 secondi), la scheda singola di una pagina è leggermente più intensa. Una luce sottile attraversa la parte superiore della pagina ogni pochi secondi, i punti "live" pulsano e un numero che cambia emette un leggero ticchettio.
- **Onda di pixel**: quando i dati all'interno di un pannello cambiano davvero, una breve onda di piccoli cubi traslucidi vi scorre sopra, veloce o lenta, in una direzione casuale. Al massimo un'onda per pannello ogni 8 secondi. Per disattivarla, esegui `localStorage.setItem("kit-pixel-wave","off")` nella console del browser della pagina.
- **Aura**: sei piccoli cubi sotto il titolo (Ciano, Blu, Viola, Magenta, Verde acqua, Ghiaccio) cambiano il colore d'accento del bagliore, dell'onda di pixel e del titolo. I colori di stato (verde, ambra, rosso) non hanno mai un tema. I cubi pulsano uno dopo l'altro, ognuno alla propria velocità. La tua scelta viene mantenuta in questo browser.
- **Aura Auto**: il pulsante `Drift` accanto ai cubi permette all'aura di muoversi da sola, sfumando il gradiente da un colore all'altro (da 3 a 8 secondi), per poi riposare per un tempo irregolare (uno o due secondi, o fino a 15). Clicca un cubo per riprendere il controllo.
- **Barre e anelli**: una barra di avanzamento si adatta alla sua nuova larghezza (e cresce da zero la prima volta), una luce scorre lungo le barre piene, gli anelli si riempiono con una curva morbida e le percentuali contano in avanti.
- **Movimento**: il pulsante accanto a Drift. Off segue il tuo sistema; on (illuminato) mostra sempre il movimento, anche quando Windows ha "Effetti di animazione" disattivati.
- **Hover**: ogni riquadro si solleva leggermente quando il mouse ci passa sopra e avvia la sua animazione: un'onda di cubi, barre che crescono di nuovo da zero, anelli che si riempiono di nuovo e percentuali che contano in avanti. Funziona allo stesso modo su ogni pagina, incluse le Skills.
- **Movimento ridotto**: se Windows ha "Effetti di animazione" disattivati, la pagina ferma tutto ciò che si muove (la luce in alto, il ticchettio, il sollevamento al passaggio del mouse); il respiro e i punti, che cambiano solo luminosità, rimangono.
- **La scheda selezionata ha una sottolineatura**, non una barra colorata di lato.
- **Tastiera**: ogni pulsante e campo mostra un contorno chiaro quando lo raggiungi con il tasto Tab.

Le regole e le motivazioni sono nel [design della console](https://github.com/mimmo-the-root/UEFN-dream-bot-team/blob/main/docs/console/DESIGN.md) e lo scopo di ogni pagina è nelle [note sul prodotto della console](https://github.com/mimmo-the-root/UEFN-dream-bot-team/blob/main/docs/console/PRODUCT.md). Se aggiungi o modifichi una pagina, esegui `python Claude/hooks/ui_lint.py`: deve stampare `ui_lint: ok`.

**Banner di aggiornamento.** Quando il tuo computer possiede una versione del kit più recente rispetto al progetto in cui ti trovi, la console lo segnala. Esegui `/kit-update`, apri una nuova sessione e ricarica la pagina.

## Testo della pagina nella tua lingua

Il testo della pagina contrassegnato per la traduzione segue la lingua della console impostata nella pagina Impostazioni. Le pagine in inglese vengono presentate così come sono, e un testo senza traduzione rimane in inglese. Il modo in cui un testo viene contrassegnato si trova nel `i18n/README.md` del kit. La schermata di revisione è la prima pagina il cui intero testo, inclusi i testi mostrati dallo script, proviene dai file di lingua. Il controllo `python tools/i18n_lint.py` elenca i testi delle pagine della console che sono ancora scritti in inglese senza un marcatore; emette solo un avviso.

## L'interruttore on/off della pipeline automatica

Gli interruttori si trovano nella pagina Roadmap, accanto alle frecce del flusso di lavoro.

Un interruttore accende e spegne la pipeline automatica. La sua posizione mostra cosa è realmente in esecuzione: **on**, **off**, o **stopping** mentre il ciclo corrente termina (cliccalo di nuovo per annullare l'arresto). Spegnerlo ti chiede di confermare.

L'interruttore **Lock** accanto ad esso mantiene il blocco della pipeline di proposito, in modo che non ne inizi una nuova (quella in esecuzione continua a girare). Spegnerlo rimuove un blocco impostato manualmente o lasciato da un processo che non c'è più. Per un processo che non completa un ciclo da oltre 30 minuti, chiede prima conferma e non termina mai il processo. La riga sottostante mostra chi detiene il blocco, la sua età e la cartella del progetto che la console sta leggendo.

Accenderlo costruisce il comando di protezione stesso (`python tools/pipeline_guardian.py supervise --lab <lab>`) partendo dal Python in uso e dalla cartella reale del lab. Un file `plan/START-KIT-GUARDIAN-LOOP.cmd` scritto a mano viene ignorato. Se nessun guardiano appare entro 8 secondi, il pulsante mostra il motivo (l'ultima riga del log del guardiano) invece di rimanere rosso. `/kit-doctor` elenca un vecchio file di avvio che punta a una cartella mancante.

Per eseguire la pipeline senza aprire la console, fai doppio clic su `Claude/start-pipeline.cmd` (Windows). Avvia in background la pipeline e il router dei modelli gratuiti: nessuna pagina della console, nessun browser, nessun UEFN. Se lo avvii due volte resta una sola pipeline per progetto. Con l'interruttore **Lock** acceso non avvia nessuna pipeline e dice come sbloccarla.

## Il kit si pulisce da solo

Dopo giorni o settimane di assenza, i vecchi residui non devono bloccare la pipeline. Ad ogni avvio del kit, e una volta al giorno mentre la pipeline è in esecuzione, il kit riordina il progetto:

- i lease scaduti e i pacchetti la cui attività è già Done o Out of scope vengono spostati altrove;
- un blocco il cui proprietario non c'è più viene rimosso (un blocco che hai impostato a mano non lo è mai);
- un freno per un worker (`relay/STOP-cod`) che attende una versione che hai già pubblicato viene spostato altrove;
- un'attività lasciata **In progress** senza nessuno che ci lavori torna a **To do**;
- un `after:` che punta a un'attività terminata viene considerato soddisfatto.

Nulla di tuo viene eliminato. I file spostati rimangono in `Claude/relay/archive/self-clean/` per 30 giorni (impostazione `pipeline.archive_retention_days`, 0 li mantiene per sempre), dopodiché vengono eliminati solo i file che vi ha inserito la pulizia. La pagina Problemi mostra cosa ha fatto l'ultima pulizia. `Claude/logs/self-clean.log` racconta cosa è successo. I tuoi file `STOP` non vengono mai toccati. Per vedere cosa farebbe senza cambiare nulla: `python tools/cleanup.py --self-clean --lab <lab>`.

I log vengono ruotati una volta al giorno e all'avvio del kit quando un giorno è stato saltato. Le righe dei giorni passati si spostano da ogni log in `logs/archive/` come file `.gz` compressi, uno per log e per giorno. Gli archivi dei log di testo (`*.log`) più vecchi di 7 giorni vengono cancellati (impostazione `logs.keep_days`). Gli archivi dei registri `.jsonl` non vengono mai cancellati: la console li legge insieme al file corrente, quindi i suoi numeri non cambiano. Vale per `Claude/logs` del progetto, per i log del kit e per quelli del router. I file di dati (registro dei token, salute dei modelli, ricette, mappa MCP) non si toccano mai. Un log tenuto aperto da un altro programma viene ritentato e lasciato alla volta successiva.

La pagina Impostazioni ha anche l'interruttore "Sub-agents" (attivo per impostazione predefinita) e il numero "Max sub-agents" (da 1 a 5): i worker a pagamento possono avviare degli aiutanti su un pacchetto; i modelli gratuiti non lo fanno mai.

La pipeline inoltre non termina più da sola: un errore in un ciclo viene segnalato e il ciclo successivo viene eseguito, e dopo un aggiornamento del kit avvia da sola la sua nuova versione.

## Impostazioni

Impostazioni, l'ultima nel menu, apre le impostazioni del kit per argomento su due colonne, con una casella di ricerca, un elenco delle **lingue** e un solo pulsante **Ripristina tutto** che ti chiede di confermare. Le impostazioni dei modelli sono nella pagina Models; l'accensione e lo spegnimento della pipeline sono nella pagina Roadmap.

![Settings](images/shot-settings.png)

## La pagina Problemi

La pagina elenca solo ciò che non va ancora. I messaggi uguali formano una riga; le righe con il maggior numero di eventi appaiono per prime, una pagina alla volta, con **Previous** e **Next**.

Nulla deve essere spuntato. Ad ogni ciclo della pipeline un problema risolto viene rimosso: il pacchetto è finito, il ramo bloccato è unito, il file mancante è tornato, il worker è di nuovo attivo. Un pacchetto parcheggiato rimane finché non lo dividi, lo correggi o lo scarti. I messaggi che il kit non può verificare vengono rimossi dopo 7 giorni (`console.problems_retention_days` nelle impostazioni).

Un pacchetto che attende solo il suo turno non viene segnalato come un problema.

![La pagina Problems (dati di esempio)](images/shot-problems.png)
## Quale worker avvia la pipeline automatica

La pipeline automatica avvia un programma worker per ogni pacchetto in attesa. Ce ne sono due e nessuno dei due è obbligatorio: **Cod** (Claude Code eseguito in modalità headless, `claude -p`, tramite lo stesso router e i modelli gratuiti del Cod con cui parli) e **OpenCode**. L'impostazione è `pipeline.worker` in `Claude/config/kit-settings.json`:

- `auto` (l'impostazione predefinita) utilizza ciò che è installato. Un pacchetto va al worker indicato nella sua riga di intestazione `worker:` (nessuna riga significa Cod). Con il solo Claude Code installato, i pacchetti OpenCode semplicemente attendono.
- `cod` o `opencode` forza un determinato worker.

Il kit costruisce il comando dal programma che trova, quindi non c'è alcun percorso da scrivere a mano. Un worker che non è installato non è mai un errore dell'intera pipeline: viene segnalato una volta in `logs/watchdog.log` e nel box della pipeline ("opencode: not installed, 0 packages affected", "cod: ready"), e solo i suoi pacchetti attendono. Quando non viene trovato alcun programma, il box dice "No worker program found: install Claude Code or set pipeline.worker". `pipeline.max_parallel` (predefinito 5) limita quanti pacchetti Cod vengono eseguiti contemporaneamente. Il watchdog tratta la tua sessione interattiva, la pipeline e OpenCode come tre corsie separate (T-838): l'attività recente di una sessione interattiva non impedisce più alla pipeline di avviare il suo pacchetto successivo; attende comunque quando ogni slot contiene un pacchetto in `relay/running`, o dopo un limite di utilizzo o un blocco recente.

Il kit tocca solo i progetti UEFN e solo la sua console. Una cartella con lo stesso layout `Claude/` ma senza un file `.uefnproject` (accanto o sopra di esso) e senza un marcatore di installazione viene lasciata intatta dalla sincronizzazione. Riavviare la console interrompe solo il server che questo progetto ha avviato, verificato tramite il suo progetto, kit id, numero di processo e riga di comando; un programma che occupa semplicemente la porta della console, o la console di un altro progetto, non viene mai interrotto.
