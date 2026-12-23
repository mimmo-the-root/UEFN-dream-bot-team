<!-- i18n: lang=it source=docs/manual/the-console.md reviewed=no srcsha=5d746fdad412 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; Portugu&#234;s (BR) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; Deutsch &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; &#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081; &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md)
<!-- /langs -->

<p><em>Traduzione automatica: correzioni benvenute. Testo di riferimento in inglese: <a href="../../../docs/manual/the-console.md">docs/manual/the-console.md</a>.</em></p>

# La console

Una pagina web locale che mostra cosa sta facendo il tuo team, cosa ha imparato il kit e cosa è cambiato.

La console gira sul tuo computer. Si avvia da sola quando apri una sessione in un progetto, all'indirizzo `http://127.0.0.1:8765/`. Niente di ciò che contiene viene inviato da nessuna parte. Sette pagine condividono un unico menu in alto.

> **Tip** Aprila come indirizzo web, non come file dal disco, e ricarica la pagina dopo un aggiornamento del kit.

## Console

La vista dal vivo, disegnata come un piccolo sistema solare. Il capo di gabinetto, cioè la tua sessione principale di Claude, è il sole. Sei **pianeti** gli orbitano intorno, uno per gruppo: BUILD (coder), CONTROL (intent-reviewer), RELEASE (release-gate), MEMORY (il Vault di Obsidian), UEFN MCP (il server MCP) e UEFN AREAS (i dieci agenti che possiedono ciascuno un'area degli strumenti dell'editor, vedi [Il tuo team](ch:your-team)). Gli altri agenti sono le **lune** del loro pianeta: girano intorno ad esso in senso opposto e più lentamente. Un agente si accende mentre lavora, e un impulso passa da uno all'altro quando consegna il lavoro. Tu sei il piccolo cartellino rosso vicino al sole. Il server MCP pulsa a ogni chiamata all'editor, che arrivi da una sessione o da uno script che passa dal wrapper del lab (l'impulso porta il nome di chi chiama: il capo di gabinetto, `cod`, oppure un agente di area), e le linee tra l'agente che lavora, il suo pianeta e il sole si muovono mentre lavora. Un agente che aspetta te ha un distintivo giallo.

- **Sessione attiva da** e **token di questa sessione** in un'unica riga compatta in alto, così tutto il sistema resta visibile senza scorrere. Il conteggio dei token è una stima, sommata dalla trascrizione della sessione; i dettagli (in, out, cache) stanno accanto al totale. Quando un fornitore di modelli non invia i conteggi della cache, il dettaglio della cache dice "non riportato da questo fornitore" invece di mostrare uno zero fuorviante.
- **Riga di riepilogo** (1.114): una riga sotto il menu dice a che punto è il lavoro (task completati, cosa sta costruendo Claude, cosa è costruito e aspetta la tua prova in gioco, bug aperti) e, quando puoi muoverti solo tu, la frase gialla "Tocca a te: gioca un round e racconta a Claude cosa hai visto". È letta dalla roadmap e dall'elenco dei bug del progetto, mai scritta a mano.
- **Aspetto e dimensione dello schermo.** L'aspetto predefinito è indaco profondo con un accento viola; i cubi Aura offrono comunque gli altri cinque colori. Ogni pagina sta su un telefono (390px) e su un tablet (820px): l'intestazione va a capo, la barra delle schede scorre al suo interno e le tabelle scorrono nella loro scatola.
- **I numeri del kit** (1.114): nella scheda accanto ai token, distintivi per **agenti AI**, **skill**, **lezioni di genere** e **ricette già provate su un UEFN precedente**, con sotto lo stato degli agenti (fermo, al lavoro, guasto, in attesa). Sotto le schede, una fascia di distintivi mostra gli **strumenti UEFN MCP mappati** e i distintivi pubblici del kit (licenza, release, download, stelle, UEFN, Verse, Claude Code, mappe Fortnite). I numeri sono letti dal kit, non scritti a mano: se la fascia manca, ricarica la pagina dopo aver riavviato il server della console. Un distintivo con l'icona di cervello mostra la [second brain](ch:the-second-brain): `off` in grigio, oppure il numero di pagine del wiki in ambra, con quante fonti grezze aspettano ancora di essere acquisite.
- La **guida a cinque stadi** segue il task corrente dall'intent-gate al planner-docs.
- Il **registro attività** a destra elenca ciò che ogni agente ha avviato e concluso.
- Un arco colorato attorno a tutto il sistema, uno per gruppo, lungo quanto i token che quel gruppo ha usato (ultimi 30 giorni). I numeri sugli archi sono quei token.
- Una piccola luce su ogni scheda: grigia quando è ferma, verde mentre lavora, gialla mentre aspetta un aiutante, rossa quando è in funzione da un tempo sospettosamente lungo.

Sotto le schede, **Token per agente (ultimi 30 giorni)** apre una tabella con, per ogni agente, quante volte è stato eseguito e quanti token ha usato (input, output, lettura cache, scrittura cache, totale) e con quale modello. È letta dalle trascrizioni che Claude Code conserva per ogni aiutante, quindi mostra solo ciò che esiste su questo computer: se non trova nulla, scrive "non disponibile" invece di zero. Conta i token, non i soldi, perché i prezzi cambiano, ed esclude la tua sessione principale, che il riquadro sopra già mostra. La prima apertura può richiedere qualche secondo, mentre si leggono le esecuzioni più vecchie.

Sotto la mappa c'è una fila di sei interruttori rotondi. Ognuno mostra o nasconde una cosa, e la scelta viene ricordata in questo browser:

- **Token**: gli archi colorati attorno al sistema.
- **Coda**: un'etichetta rossa `⏳ n` su un gruppo quando alcuni dei suoi agenti aspettano un aiutante.
- **Catena**: i numeri 1, 2, 3 sulle linee degli agenti che lavorano, nell'ordine in cui sono partiti.
- **Dettaglio**: clicca una scheda qualsiasi per vedere cosa sta facendo, quante volte è stata eseguita in questa sessione e i suoi token, in una scheda sotto la mappa.
- **Fissa**: premi Fissa in quella scheda e l'agente resta in una fila di schede piccole sotto la mappa.
- **Ti serve**: una linea rossa sotto la mappa quando un agente aspetta la tua approvazione.

La spiegazione lunga di ogni animazione è raccolta sotto **Come leggere questa pagina**.

**Perché c'è.** Per rispondere a una domanda senza leggere un log: il mio team sta lavorando, su cosa, e qualcosa è bloccato? L'anello mostra chi è occupato, la guida mostra a che punto è arrivato il task, e la luce rossa avvisa di un agente in funzione da un tempo sospettosamente lungo.

![La pagina Console mentre un task è in corso (dati dimostrativi)](images/shot-console.png)
- **Profondità della coda** (1.124.60): le schede Cod e OpenCode mostrano ciascuna quanti comandi aspettano, quanti girano, quanti sono pronti a partire e quanti sono finiti oggi. Quando i comandi aspettano e nulla gira, la scheda dice anche da quando, così una coda bloccata si vede a colpo d'occhio.
- **Arretrato nella riga di riepilogo** (1.124.60): quando il riepilogo conta l'intero piano, i task già finiti che stanno nell'Arretrato sono contati come `+N in Backlog` invece di sparire dal totale.

## Statistiche

I numeri reali dei dati pubblici di Epic sulla tua isola: partite, giocatori unici, minuti giocati, minuti per giocatore, preferiti, consigli, picco di giocatori e ritenzione del giorno 1 e del giorno 7, negli ultimi 7 giorni. Ogni riquadro ha un piccolo chip con la variazione rispetto al giorno prima (`+26.3%`, verde se sale, rosso se scende). Clicca un riquadro per vedere il suo grafico: una barra spessa a gradiente per giorno, con il giorno migliore più chiaro. Un giorno senza dati da Epic è un punto, mai una barra inventata.

Epic di solito mostra i numeri solo dopo che la mappa è pubblicata e ha avuto visitatori, quindi una mappa nuova mostra un solo messaggio invece di riquadri vuoti. La pagina richiede che il codice dell'isola sia salvato nel progetto.

**Perché c'è.** I numeri di Epic ti dicono se le persone arrivano, restano e tornano. La ritenzione del giorno 1 e del giorno 7 è quella da tenere d'occhio: mostra se i primi minuti funzionano e se la mappa vale un ritorno. L'analytics coach lavora sugli stessi numeri quando propone modifiche.

![La pagina Statistiche (dati dimostrativi)](images/shot-stats.png)

## Documenti

I documenti del progetto, letti da `Claude/docs/`: l'idea di gioco, la spec e il piano, la roadmap, i bug, lo stato e la prontezza al rilascio. È una vista di sola lettura di ciò che gli agenti tengono aggiornato. Il percorso completo di un gioco è nel capitolo *Dalla idea a un gioco giocabile*.

**Cosa vedi**

- Tre barre di avanzamento in alto: **Avanzamento roadmap**, **Avanzamento correzione bug** e **Stato del rilascio**.
- **Prossima azione** (1.114): la scheda ha un ordine fisso: **Trovato** (dove siamo), **Consiglio** (cosa fa Claude), **Poi**, e in fondo, in un riquadro ambra, la **Domanda per te**. Ha un pulsante **Copia testo**: non parte nulla da solo, incolli il testo in Claude Code e ogni modifica aspetta comunque la tua approvazione. Un task costruito che aspetta solo la tua prova in gioco è mostrato come "Tocca a te", mai come "Claude sta costruendo". Il nome del progetto compare accanto e nella riga di connessione (per un progetto UEFN, il nome della cartella sopra `Content`).
- **La barra del ciclo** (1.117): sotto i passaggi Task fino a Gioca e conferma, una barra mostra i task della release in corso (per esempio `P1-R1: 6/11 task`). Quei passaggi si ripetono per ogni release, quindi hanno un colore proprio. Quando confermi la release in *Gioca e conferma*, la barra passa alla release successiva della colonna Release di `ROADMAP.md`; *Più avanti* è l'arretrato e non viene contato. Lo stesso passaggio mostra un contatore dei task completati.
- **In corso vuol dire In lavorazione** (1.124.117): appena un worker prende un pacchetto, ogni task che esso copre mostra **In lavorazione**; se il pacchetto viene restituito, ogni task torna al suo stato precedente.
- **Un interruttore per task, per intera release o sezione, e Correggi tutto** (1.124.116): ogni release, e le sezioni Task, Bug, Audit e Prestazioni, hanno **Metti in pipeline** e **Togli**. Funzionano come l'interruttore, una volta per task, dopo un elenco di cosa verrà messo in coda e di cosa viene saltato (già fatto, in attesa di te, già in coda, in esecuzione). **Correggi tutto** sposta anche i task che attiva nella release attiva di `ROADMAP.md` (la release più bassa con un task in corso), conservando una copia del file in `Claude/backup`. Ogni riga di task aperta ha un interruttore, *in pipeline* oppure *off*. Chiede prima, poi mette in coda solo quel task: il suo pacchetto in attesa torna in coda, oppure viene creato un comando da un testo fisso. Off toglie un task solo finché non è partito: il pacchetto torna in attesa e le routine del pianificatore lo lasciano lì, oppure un comando creato dall'interruttore viene parcheggiato in `Claude/relay/withdrawn`. Un task in esecuzione, o messo in coda in un comando condiviso con altri task, ha l'interruttore bloccato su acceso, con il motivo. Il banner e la colonna di stato mostrano **Programmato**, poi **In lavorazione**, poi **Fatto**. La scheda Audit mostra, per ogni rilievo, il task e la release che lo portano (la colonna Source di `ROADMAP.md`: `AUDIT #4`). Se nessuna sessione di Claude Code controlla la casella postale, il banner dice **Nessuno ascolta**; dalla 1.121.6 una sessione nuova avvia `/relay` da sola (per spegnerlo, crea un file vuoto `Claude/relay/NO-AUTOSTART`).
- **La colonna Pipeline** (1.124.119): nelle tabelle dei task l'interruttore sta in una colonna sua, subito dopo l'ID. La parola accanto è lo stato reale: **running** (un worker sta lavorando al task adesso), **blocked**, **no worker** (il suo pacchetto è preso ma nessun worker è attivo su di esso), **shared command**, **in pipeline** (in coda) oppure **off**.
- **La scheda Roadmap** (1.122): le release in corso o in coda stanno in una griglia di al massimo quattro per riga, quelle finite sono una sottile linea ciascuna sotto di essa: niente barra di scorrimento orizzontale. Ogni lavoro è un task con un *Kind* (feature, bug, audit, perf) e una *Source* (`B-033`, `AUDIT #7`, `PERF #2`).
- **Schede Audit e Prestazioni** (1.117): nella seconda riga di schede, accanto a Bug, Stato e Documenti, *Audit* mostra l'ultimo audit (bug per gravità, cosa è stato verificato e cosa no) e *Prestazioni* mostra `PERFORMANCE.md` (metriche rispetto al budget, memoria in MB, le aree peggiori). La seconda riga ha lo stesso aspetto del menu in alto.
- **Il flusso come frecce** (1.114): Idea, Spec, Piano, Task, Ambiente, Build, Audit, Consegna. La freccia del passaggio in corso è accesa e pulsa; un passaggio finito diventa interamente verde; quelli non iniziati sono grigi. Quando un passaggio finisce, la pagina apre da sola il successivo, così mentre Claude Code lavora non devi cliccare: Build mostra ogni riga di task che si accende quando cambia, Ambiente ogni riga di scenario. Dopo Consegna arriva un nono passaggio, **Tocca a te**: tutto ciò che resta per te (task bloccati su di te, rilievi dell'audit, ciò che Claude non può fare). Un task bloccato su qualcosa che solo tu puoi fare rende rossa la freccia Build e il flusso si ferma lì finché non agisci. Bug, Stato e Documenti sono le schede piccole qui sotto. Ogni passaggio mostra la sua pagina anche prima che ci siano dati (grigia, con il comando che la riempie), così vedi cosa sta arrivando.
- **Tocca a te e Gioca e conferma** (1.115): due passaggi in cui agisci solo tu. Il passaggio 8 "Tocca a te" elenca ciò che la build aspetta (un campo di un dispositivo che gli strumenti non possono riempire, una scelta), ognuno con un pulsante **Fatto**; l'agente aspetta e va avanti da solo quando tutto è fatto. L'ultimo passaggio elenca le cose principali che fa il giocatore (dal loop di gioco); tu giochi, e premi **Gioco funziona: conferma** solo se l'hai visto funzionare. Ciò che l'agente ha controllato da solo durante la build è mostrato nel pannello Build, non ti viene chiesto di nuovo.
- **Idee** (passaggio Idea): una scheda per idea, fino a 5, ognuna con il suo punteggio, il verdetto, i punti deboli e la storia dei punteggi, più una scheda **Confronta**. Con `/spec --improve N` rielabori un'idea per alzarne il punteggio; `/spec --new-idea` ne aggiunge un'altra. Se hai materiale tuo (appunti, una spec a metà) dallo a `/spec`: è il punto di partenza; senza nulla, Claude Code propone tre idee e lavora con te.
- **Una mappa nuova** mostra altro di proposito: le tre schede in alto diventano il percorso (0 di 8 passaggi), i bug 0 e la release non iniziata, e la scheda Stato offre solo due strade: il tuo gioco (`/spec`) o la demo (`/demo`, `/demo --auto`), ciascuna con un pulsante di copia.
- **L'orologio della demo** è un riquadro sempre visibile accanto alla prossima azione: ore, minuti e secondi in riquadri, fermo su 00:00:00 finché non parte una demo. Mentre gira mostra la fase in corso; quando è finita dice "Ultima demo finita in ..." con la data, così una vecchia esecuzione non viene scambiata per una attuale.
- **La stessa intestazione su ogni pagina**: la striscia dell'isola (con una nota finché la mappa non è pubblicata), poi il dettaglio della pagina. La sessione, i token e le schede del progetto restano solo nella pagina Console, così le altre pagine hanno più spazio per i dati. Sotto la striscia una riga mostra i comandi utili in quella pagina, e il piè di pagina di ogni pagina rimanda a **Tutti i comandi**, l'elenco di ogni comando del kit (capitolo `/commands`, scritto dai file dei comandi, quindi è sempre quello reale).
- **Demo pilota** (scheda Documenti): i due pulsanti **Copia /demo** (interattivo) e **Copia /demo --auto** (senza domande) fanno girare l'esempio completo Chicken Roundup in un progetto di prova; il **Timer della demo** mostra il tempo totale in alto e, più piccola sotto, la fase in corso con il suo tempo; si ferma quando tutto è pronto.
- **File parcheggiati per la pulizia** (pagina Novità): il kit non cancella mai i tuoi file; quelli sostituiti o vecchi aspettano nella cartella `_to_delete` del progetto. **Apri la cartella per controllare** la mostra nel gestore file; **Elimina tutto** o **Elimina questo** (una cartella parcheggiata alla volta, con un secondo clic per confermare) la pulisce quando decidi tu. I progetti vecchi vengono migrati automaticamente con `/kit-update`: la vecchia cartella della copia demo viene spostata lì.
- **Roadmap, task aperti per release**: cosa resta da fare, raggruppato per la release a cui appartiene.
- **Bug aperti, ordinati per gravità**: i peggiori per primi, con lo stato.
- **Stato recente**: le priorità e le azioni che aspettano te, prese da `STATUS.md`.
- **Documentazione**: una scheda per documento (`GAME-SPEC`, `CONSTITUTION`, `PLAN`, `STATUS`, `ROADMAP`, `SPEC`, `BUGS`, `RETENTION-NOTES`, `RELEASE-READINESS`; i primi tre hanno un distintivo NEW). Clicca una per leggerla, resa oppure come testo grezzo. Un documento che non esiste ancora dice "non ancora creato" invece di dare errore all'apertura.
- **Dal vivo, chi sta lavorando ora**: gli agenti attivi in questo momento.

La pagina segue i file: quando un agente salva un documento, la pagina si ridisegna entro circa cinque secondi, così puoi tenere aperta la scheda.

**Perché c'è.** Per vedere a che punto è il progetto senza aprire file, e controllare ciò che hanno scritto gli agenti. `planner-docs` è l'unico che modifica la roadmap e lo stato; tu leggi, e approvi ciò che chiede una decisione.

![La pagina Documenti, scheda Roadmap (dati dimostrativi)](images/shot-docs-road.png)

![La pagina Documenti, scheda Idea](images/shot-docs-idea.png)

## Flusso

La pipeline come una tavola a U: ogni stazione che un task attraversa, in ordine. L'ingresso scorre sul lato sinistro, build e gate lungo il fondo, la consegna risale sul lato destro.

**Cosa vedi**

- **Dodici stazioni**, ognuna con una scheda: il suo numero, il suo nome, il suo stato (fatto, al lavoro, in attesa o fermo), l'agente che la gestisce, due cifre e due barre. L'icona dell'agente sta sul percorso nella sua stazione, così vedi chi è dove. La stazione che lavora porta un'etichetta con l'ID del task.
- **Le due cifre** sono i token dell'agente e, mentre lavora, da quanto tempo ci sta lavorando; quando non lavora, il suo ultimo verdetto. Le barre mostrano la quota dell'agente su tutti i token dei sotto-agenti (**tok**) e la quota dei suoi verdetti che sono passati (**pass**).
- **Quattro barre in alto**, una per zona (ingresso, build, gate, consegna), che si riempiono man mano che le stazioni sono fatte.
- **Al centro**, la **Torre di controllo** (il capo di gabinetto e il misuratore dei token, lo stesso conteggio della pagina Console) con gli **esiti dei gate** (pass, reject, bloccato e ti ha chiesto) e sotto di essa il **Battito della pipeline**: sei anelli per la percentuale di gate superati, i token della sessione, le volte che il team ti ha chiesto qualcosa, il livello di modello più usato, le esecuzioni degli agenti e le decisioni.
- **Sotto il percorso**: il registro delle decisioni, i livelli dei modelli, il costo delle domande a te, l'elenco degli agenti e l'attività recente.

Alcuni passaggi (ingresso del task, lettura del contesto, abbinamento delle skill, pre-controllo, posizionamento MCP, sigillato) non sono agenti e non scrivono eventi. Mostrano "fatto" solo quando una stazione successiva sta lavorando, e non hanno cifre. Un dato che il kit non riesce a leggere è mostrato come trattino, mai inventato.

**Perché c'è.** Per vedere dove si trova un task, quanto costa e perché aspetta. Se i token si accumulano in una stazione, lì c'è il costo. Un reject a un gate spiega perché un task torna al coder. L'anello "ti ha chiesto" conta quante volte il team ha dovuto fermarsi e aspettare te, che è il numero da far scendere.

![La pagina Flusso (dati dimostrativi)](images/shot-flow.png)

## Skills

Ciò che il kit ha imparato, e cosa aspetta te. In alto, quattro schede (cosa aspetta te, lezioni, ricette, i progetti da cui il kit impara), ognuna con un anello, e un blocco **LEARN** con un pulsante: *Impara da questa mappa* oppure *Impara da questo prodotto*. Sotto, le schede:

- **Da approvare**: lezioni dal tuo lavoro, pacchetti di lezioni e ricette che sono tornati dalla community, e le lezioni di un prodotto Fab. Un elenco unico, cinque per pagina, con *Approva tutto*. Ciò che approvi esce dall'elenco.
- **Da condividere**: tutto ciò che può lasciare il tuo computer (lezioni, ricette, la prova MCP di UEFN) in un unico elenco, con il suo stato (raccolto, pronto, condiviso, privato) e un pulsante **Tieni privato**. Sul computer del manutentore gli elementi pronti partono con la release successiva; la scheda Community ha un interruttore *Vista* (Manutentore / Collaboratore) per vedere cosa vede un utente.
- **Lezioni**, **Ricette**, **Skills**: tutto ciò che il kit conosce, con filtri e una ricerca.
- **Mappe e prodotti**: ogni progetto da cui il kit impara, con una barra di quanto è stato appreso.
- **Questa mappa** (o **Questo prodotto** in un prodotto Fab): genere e tipo, i passaggi dell'apprendimento, il blueprint e le ricette del progetto in cui sei.
- **Strumenti dell'editor** (prima della 43.00: UEFN MCP): l'intero set di strumenti negli stessi cinque stati, per strumenti e per ricette: **provato su questo UEFN** (la chiamata esatta ha funzionato mentre si lavorava davvero, sulla build di UEFN aperta adesso), **provato su un UEFN precedente, riproduci qui** (ha funzionato prima, con la 43.00 o una precedente, oppure la build non era registrata (righe prima della 1.124.76): non provato qui finché una chiamata della stessa forma non funziona su questa build), **ha risposto** (lo strumento ha risposto una volta), **non provato** e **da riprodurre** (una chiamata fallita, oppure uno strumento che Epic ha cambiato, i cui argomenti sono stati rinominati o che è stato rimosso). La riga *Per area* è chiusa di default (dice quante aree ci sono, quante hanno uno strumento provato e le tre più grandi); aprila per una barra con gli stessi quattro colori per area, su due colonne. La pagina ricorda se l'hai lasciata aperta, e un nome d'area lungo viene accorciato con un suggerimento che mostra il nome completo. Accanto, *Rilevamento automatico* mostra ciò che è stato trovato da solo (strumenti nuovi, rinominati, riformulati, rimossi; date della prima volta; le skill di Epic) e un elenco compatto *Non ancora nel kit*. Sotto la riga delle ricette, *Verificato contro gli strumenti dell'editor* dice quante ricette sono invariate, rinominate (nuovo nome), con argomenti cambiati, con lo strumento scomparso o ambigue, e quante usano uno strumento che il server marca come scrittura o esecuzione. La riga *Validazione* conta ogni strumento come **ok** (ha risposto), **fallito** (una chiamata che ha dato errore, in rosso, solo quando c'è) oppure **non provato** (nessuno l'ha ancora chiamato, in grigio): uno strumento mai chiamato non viene mai contato come fallito. I numeri seguono il laboratorio: ogni chiamata andata a buon fine nel suo registro porta uno strumento a *ha risposto*. Si riempie da solo, vedi [Il motore MCP](ch:mcp-engine).
- **Community**: l'interruttore per condividere, spiegato in [Community](ch:community).

In un prodotto Fab la console ha anche una scheda **Checklist** (vedi [Un progetto di prodotto Fab](ch:fab-product-project)).

Le schede hanno piccoli contatori con numeri reali, nascosti a zero: **Skills** mostra le lezioni o gli aggiornamenti di pacchetto che aspettano il tuo sì (più un genere da confermare), **Documenti** mostra i task che aspettano te (la tua prova in gioco o la tua decisione). La scheda corrente è una pillola piena con un gradiente morbido. Altro in [Skills e lezioni](ch:skills-and-lessons).

**Perché c'è.** Il kit impara dalle tue mappe, e decidi tu cosa tiene. Questa pagina è dove approvi o rifiuti una lezione, vedi quanto del set di strumenti di UEFN il kit usa davvero, e scegli se condividere qualcosa con la community.

![La pagina Knowledge (dati dimostrativi)](images/shot-skills.png)

## Novità

L'ultima release in parole semplici, le skill che sono migliorate, i principali collaboratori, i ringraziamenti e un link per segnalare un problema su GitHub. Subito sotto i numeri, una piccola scheda ti chiede di mettere una stella al repo e di seguire gli aggiornamenti su X. Mostra anche la tua parte: se la condivisione è attiva, quante lezioni hai condiviso e se la tua mappa è pubblicata.

**Perché c'è.** Dopo un aggiornamento, per sapere cosa è cambiato e se ti riguarda, e per vedere la parte che ha avuto la community.

![La pagina Novità (dati dimostrativi)](images/shot-news.png)

## Modelli

Il routing gratuito acceso o spento, come lavora Cod (Free, Paid (plan), Mixed (plan then free), Safe), le chiavi dei provider con **Test keys**, il Keeper, i modelli usati nelle ultime 72 ore e gli ultimi errori. Serve il router gratuito in esecuzione: vedi [Modelli gratuiti e 24/7](ch:free-models).

## Punteggio

Quanto è avanti il progetto rispetto al suo piano, release per release. Un grafico mostra il piano, ciò che è costruito e ciò che è provato, con una previsione al ritmo attuale. Sotto, ogni criterio ha un semaforo (rosso agisci ora, giallo osserva, verde va bene) e un numero che dice da dove lavorare per primo. I criteri principali sono i criteri di qualità del concorso o del genere (70 punti); quelli aggiuntivi sono nostri (fattibilità, portata, ritenzione, prontezza alla pubblicazione, documentazione; 30 punti); una pista bonus è mostrata ma non conteggiata.

Niente è scritto a mano. La pagina legge ROADMAP, BUGS e il verdetto di prontezza al rilascio del progetto, quindi chiudere un task o un bug nei documenti sposta il punteggio da sola. I task che la pagina non riesce a collegare a un criterio sono elencati, e li classifica il team. I nuovi criteri vengono proposti nella pagina Knowledge e richiedono la tua approvazione.

**Prontezza** (1.114): sotto le quattro schede, un numero onesto su 100. Conta solo il lavoro provato (i bug aperti abbassano già il numero); un criterio alimentato da un solo task conta a metà, perché un campione piccolo prova poco; un task segnato come Fatto senza prova scritta dopo la parola conta a metà, e la pagina lo nomina. Il criterio **Portata** confronta il piano con il numero di task quando il lavoro è iniziato: mentre il piano è ancora in scrittura non conta come allargamento della portata.

**Perché c'è.** Per vedere a colpo d'occhio cosa manca in un progetto avanzato, e per confrontare una release con la precedente.

![La pagina Punteggio (dati dimostrativi)](images/shot-score.png)

## L'intestazione, su ogni pagina

Logo, titolo e versione, il menu, poi una riga sotto il titolo: **Aura** (sei piccoli cubi che cambiano il colore d'accento), **Drift** (il colore sfuma da solo da uno al successivo) e **Motion** (mostra sempre il movimento, anche quando il tuo sistema ha gli effetti di animazione spenti). Poi **♪ Music** e un piccolo cursore del volume: musica di sottofondo mentre lavori (vedi sotto). Sotto il menu, la striscia dell'isola: il progetto, il codice dell'isola (`0000-0000-0000` finché la mappa non è pubblicata, così la striscia non si sposta) e il chip del genere.

## Musica di sottofondo

**♪ Music** nell'intestazione riproduce i file audio di `Claude/music` nel tuo progetto uno dopo l'altro, in ciclo (mp3, m4a, mp4, ogg, wav; ordine alfabetico, quindi inizia i nomi con `01 `, `02 `... per scegliere l'ordine). Il cursore accanto imposta il volume. L'interruttore, il volume, la traccia e la posizione sono conservati dal browser, quindi un'altra pagina della console continua la musica; dopo un cambio pagina un browser può chiedere un clic: il pulsante dice allora **Riprendi**. Il kit include una sola traccia, `Nocturnal Focus.mp3`, una volta sola: eliminala o aggiungi la tua, un aggiornamento del kit non tocca più quella cartella. Le istruzioni sono anche in `Claude/music/README.md`.

## Come si presentano e si muovono le pagine (1.114)

Ogni pagina è costruita con gli stessi pezzi, così impari una pagina e le conosci tutte.

- **Il colore indica lo stato**: il verde è fatto e provato, l'ambra è il tuo turno, il rosso è bloccato, il ciano è in corso ora, il grigio è non iniziato. Una forma a punto o una parola accompagna sempre il colore.
- **Il movimento mostra che c'è vita, e costa quasi nulla**: un anello attorno a ciò che gira, un respiro lento su ciò che aspetta, una luce che scorre sul passaggio in corso. Nulla si muove quando nulla gira. Se il tuo sistema chiede il movimento ridotto, ogni animazione si ferma.
- **I numeri sono allineati** nelle tabelle e nei contatori, e le righe di testo restano abbastanza corte da leggere.
- **I pannelli respirano**, ognuno con il suo ritmo (da 3 a 6 secondi), e la scheda principale di una pagina è un po' più forte. Una luce sottile attraversa la parte alta della pagina ogni pochi secondi, i punti "dal vivo" pulsano, e un numero che cambia dà un piccolo scatto.
- **Onda di pixel**: quando i dati dentro un pannello cambiano davvero, passa un'onda breve di piccoli cubi traslucidi, veloce o lenta, in una direzione casuale. Al massimo un'onda per pannello ogni 8 secondi. Per spegnerla, esegui `localStorage.setItem("kit-pixel-wave","off")` nella console del browser della pagina.
- **Aura**: sei piccoli cubi sotto il titolo (Ciano, Blu, Viola, Magenta, Verde acqua, Ghiaccio) cambiano il colore d'accento del bagliore, dell'onda di pixel e del titolo. I colori di stato (verde, ambra, rosso) non cambiano mai con il tema. I cubi pulsano uno dopo l'altro, ognuno alla sua velocità. La tua scelta resta salvata in questo browser.
- **Aura Auto**: il pulsante `Drift` accanto ai cubi lascia che l'aura vada da sola, sfumando il gradiente da un colore al successivo (da 3 a 8 secondi), poi riposa per un tempo irregolare (uno o due secondi, oppure fino a 15). Clicca un cubo per riprendere il controllo.
- **Barre e anelli**: una barra di avanzamento scivola alla sua nuova larghezza (e la prima volta cresce da zero), una luce corre lungo le barre piene, gli anelli si riempiono con una curva morbida e le percentuali salgono contando.
- **Movimento**: il pulsante accanto a Drift. Off segue il tuo sistema; acceso (illuminato) mostra sempre il movimento, anche quando Windows ha "Effetti di animazione" spenti.
- **Passaggio del mouse**: ogni riquadro si alza un po' quando il mouse ci passa sopra e avvia la sua animazione: un'onda di cubi, barre che ricrescono da zero, anelli che si riempiono di nuovo e percentuali che contano. Funziona allo stesso modo su ogni pagina, anche su Skills.
- **Movimento ridotto**: se Windows ha "Effetti di animazione" spenti, la pagina ferma tutto ciò che si muove (la luce in alto, lo scatto, l'alzarsi al passaggio del mouse); il respiro e i punti, che cambiano solo luminosità, restano.
- **La scheda selezionata ha una sottolineatura**, non una barra colorata sul lato.
- **Tastiera**: ogni pulsante e ogni campo mostra un contorno chiaro quando lo raggiungi con il tasto Tab.

Le regole e le ragioni sono in [il design della console](https://github.com/mimmo-the-root/UEFN-dream-bot-team/blob/main/docs/console/DESIGN.md) e a cosa serve ogni pagina in [le note di prodotto della console](https://github.com/mimmo-the-root/UEFN-dream-bot-team/blob/main/docs/console/PRODUCT.md). Se aggiungi o cambi una pagina, esegui `python Claude/hooks/ui_lint.py`: deve stampare `ui_lint: ok`.

Quando il tuo computer ha una versione del kit più recente del progetto in cui sei, la console lo dice. Esegui `/kit-update`, apri una nuova sessione e ricarica la pagina.

## Testo della pagina nella tua lingua

Il testo della pagina marcato per la traduzione segue la lingua della console nella pagina Impostazioni. Le pagine in inglese vengono servite così come sono, e un testo senza traduzione resta in inglese. Come viene marcato un testo è spiegato in `i18n/README.md` del kit. La schermata di revisione è la prima pagina il cui testo intero, compreso quello che mostra il suo script, viene dai file di lingua.

## L'interruttore on/off della pipeline automatica

Un interruttore accende e spegne la pipeline automatica. La sua posizione mostra cosa gira davvero: **on**, **off**, oppure **in arresto** mentre il ciclo in corso finisce (clicca di nuovo per annullare l'arresto). Spegnerlo chiede una conferma.

L'interruttore **Lock** accanto tiene il blocco della pipeline apposta, così non ne parte uno nuovo (quello in corso continua a girare). Spegnerlo rimuove un blocco impostato a mano o lasciato da un processo che non c'è più. Per un processo che non ha finito un ciclo da più di 30 minuti chiede prima, e non uccide mai il processo. La riga sotto mostra chi tiene il blocco, la sua età e la cartella del progetto che la console sta leggendo.

Accenderlo costruisce da solo il comando di guardiano (`python tools/pipeline_guardian.py supervise --lab <lab>`) partendo dal Python in uso e dalla vera cartella del lab. Un file di avvio `plan/START-KIT-GUARDIAN-LOOP.cmd` scritto a mano viene ignorato. Se nessun guardiano compare entro 8 secondi, il pulsante mostra il motivo (l'ultima riga del log del guardiano) invece di restare rosso. `/kit-doctor` elenca un vecchio file di avvio che punta a una cartella inesistente.

## Il kit si pulisce da solo

Dopo giorni o settimane di assenza, i vecchi residui non devono bloccare la pipeline. All'avvio di ogni kit, e una volta al giorno mentre la pipeline gira, il kit mette in ordine il progetto:

- le concessioni scadute, e i pacchetti il cui task è già Fatto o Fuori portata, vengono messi da parte;
- un blocco il cui proprietario non esiste più viene rimosso (un blocco impostato a mano non viene mai rimosso);
- un freno per un solo worker (`relay/STOP-cod`) che aspetta una versione che hai già pubblicato viene messo da parte;
- un task lasciato **In lavorazione** senza nessuno che ci lavori torna **Da fare**;
- un `after:` che punta a un task finito conta come soddisfatto.

Nulla di tuo viene cancellato. I file spostati restano in `Claude/relay/archive/self-clean/` per 30 giorni (impostazione `pipeline.archive_retention_days`, 0 li conserva per sempre), poi vengono cancellati solo i file che la pulizia vi ha messo. La pagina Problemi mostra cosa ha fatto l'ultima pulizia. `Claude/logs/self-clean.log` dice cosa è successo. I tuoi file `STOP` non vengono mai toccati. Per vedere cosa farebbe senza cambiare nulla: `python tools/cleanup.py --self-clean --lab <lab>`.

La pagina Impostazioni ha anche l'interruttore "Sotto-agenti" (acceso di default) e il numero "Max sotto-agenti" (da 1 a 5): i worker a pagamento possono avviare aiutanti su un pacchetto; i modelli gratuiti non lo fanno mai.

La pipeline inoltre non si ferma più da sola: un errore in un ciclo viene segnalato e il ciclo successivo parte, e dopo un aggiornamento del kit riparte da sola con la nuova versione.

## Impostazioni

Settings, ultima voce del menu, apre le impostazioni del kit per argomento, con una casella di ricerca, **reset** e **undo** per le modifiche ed **Export debug bundle**. Un'impostazione rischiosa chiede conferma.

## La pagina Problemi

La pagina elenca solo ciò che è ancora sbagliato. Messaggi uguali sono una sola riga; le righe con più eventi vengono per prime, una pagina alla volta, con **Precedente** e **Successivo**.

Non c'è nulla da spuntare. A ogni ciclo della pipeline un problema risolto viene rimosso: il pacchetto è finito, il ramo bloccato è unito, il file mancante è tornato, il worker è di nuovo attivo. Un pacchetto parcheggiato resta finché non lo dividi, lo sistemi o lo elimini. I messaggi che il kit non riesce a verificare vengono rimossi dopo 7 giorni (`console.problems_retention_days` nelle impostazioni).

Un pacchetto che aspetta solo il suo turno non viene segnalato come problema.

## Quale worker avvia la pipeline automatica

La pipeline automatica avvia un programma worker per ogni pacchetto in attesa. Ce ne sono due, e nessuno è obbligatorio: **Cod** (Claude Code eseguito senza interfaccia, `claude -p`, attraverso lo stesso router e gli stessi modelli gratuiti del Cod con cui parli) e **OpenCode**. L'impostazione è `pipeline.worker` in `Claude/config/kit-settings.json`:

- `auto` (il predefinito) usa ciò che è installato. Un pacchetto va al worker indicato nella sua riga di intestazione `worker:` (senza riga vale Cod). Con solo Claude Code installato, i pacchetti OpenCode semplicemente aspettano.
- `cod` oppure `opencode` forza un worker.

Il kit costruisce il comando dal programma che trova, quindi non c'è nessun percorso da scrivere a mano. Un worker non installato non è mai un errore dell'intera pipeline: viene detto una volta in `logs/watchdog.log` e nel riquadro della pipeline ("opencode: non installato, 0 pacchetti coinvolti", "cod: pronto"), e solo i suoi pacchetti aspettano. Quando non si trova nessun programma worker, il riquadro dice "Nessun programma worker trovato: installa Claude Code oppure imposta pipeline.worker". `pipeline.max_parallel` (predefinito 5) limita quanti pacchetti Cod girano insieme. Il watchdog tratta la tua sessione interattiva, la pipeline e OpenCode come tre corsie separate (T-838): l'attività recente di una sessione interattiva non blocca più la pipeline dal far partire il pacchetto successivo; aspetta ancora quando ogni slot contiene un pacchetto in `relay/running`, oppure dopo un recente limite di utilizzo o blocco.

Il kit tocca solo progetti UEFN e solo la propria console. Una cartella con la stessa struttura `Claude/` ma senza file `.uefnproject` (accanto o sopra) e senza un marcatore di installazione viene lasciata intatta dalla sincronizzazione. Riavviare la console ferma solo il server che questo progetto ha avviato, verificato dal suo progetto, dall'id del kit, dal numero di processo e dalla riga di comando; un programma che tiene solo la porta della console, o la console di un altro progetto, non viene mai fermato.
