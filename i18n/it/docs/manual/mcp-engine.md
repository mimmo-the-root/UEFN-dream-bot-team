<!-- i18n: lang=it source=docs/manual/mcp-engine.md reviewed=no srcsha=599c8cba683a -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; Portugu&#234;s (BR) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; Deutsch &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; &#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081; &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md)
<!-- /langs -->

<p><em>Traduzione automatica: correzioni benvenute. Testo di riferimento in inglese: <a href="../../../docs/manual/mcp-engine.md">docs/manual/mcp-engine.md</a>.</em></p>

# Il motore MCP

Il server MCP di UEFN è il modo in cui gli agenti leggono e modificano ciò che si trova dentro UEFN: device nel livello, widget, file Verse, asset, perfino una sessione in esecuzione. È il motore sotto quasi tutto ciò che fa il kit, e cresce in fretta.

## Perché il kit lo mappa

Epic aggiunge strumenti all'MCP più in fretta di quanto li annunci. Uno strumento che nessuno conosce è uno strumento che nessuno usa. Sulla prima mappa completa, fatta su UEFN 42.40, il server offriva **28 toolset e 388 strumenti**, mentre i contratti sugli strumenti del kit ne documentavano **6**. Cioè meno del 2%.

Quindi il kit fa due cose: prende una mappa completa dell'MCP e, da quel momento in poi, ti dice che cosa è cambiato.

## Cosa c'è oggi

Queste famiglie sono state viste nella prima mappa. L'uso in sola lettura va sempre bene; tutto ciò che scrive, salva, compila o avvia una sessione ti chiede prima il permesso.

| Famiglia | Cosa può fare |
|---|---|
| Devices | Legge e imposta le proprietà dei device, i collegamenti e gli eventi; posiziona i device. |
| Widget (UMG, campi Verse, collegamenti di vista, animazioni) | Legge gli alberi e i campi dei widget, crea e modifica i widget blueprint. |
| Verse | Elenca e scrive i file Verse, compila il progetto. |
| Sessioni | Avvia una sessione, invia le modifiche, legge i log dei client. |
| Scene graph | Entità e relativi componenti. |
| Editor | Acquisisce il viewport, legge i log, esegue lotti di chiamate. |
| Asset | Materiali, Niagara, fisica, tabelle di dati e di curve, texture, mesh. |

Gran parte di questo **non è ancora usato dal kit**. La lettura degli alberi dei widget ha funzionato al primo test; la scrittura è disponibile ma deve ancora essere provata. Avviare una sessione, leggere i log dei client e acquisire il viewport sembrano la strada verso playtest e screenshot automatici, ma è un'ipotesi basata sui nomi degli strumenti, non qualcosa di dimostrato.

## Il kit la mappa da solo

Tu non fai nulla. All'inizio di ogni sessione il kit controlla, in una frazione di secondo, se l'MCP di UEFN risponde. Se risponde, e l'ultima mappa completa ha più di sei ore, mappa l'intero MCP in background e prova gli strumenti sicuri. Tra una mappa completa e l'altra fa un controllo più leggero (solo l'elenco degli strumenti, al massimo ogni dieci minuti) e confronta un'impronta di tutto il catalogo con quella salvata: se Epic ha cambiato qualcosa senza una versione o un numero di release, la mappa completa parte subito. Non costa token di IA e non ritarda mai la sessione. Se UEFN è chiuso resta in silenzio e riprova la volta successiva.

**Cosa mostra la pagina Knowledge (strumenti dell'Editor).** Un riquadro Autodiscovery conta ciò che è stato trovato dalla prima mappa: appena scoperti (7 e 30 giorni), riformulati, e gli ultimi strumenti nuovi con il giorno in cui sono stati visti per la prima volta. Uno strumento che ha solo cambiato nome non è nuovo: viene abbinato a quello vecchio (stessa descrizione, stessi argomenti, o la tabella dei nomi 43.00 distribuita) e conserva il suo giorno di prima visione.

**Gli strumenti rinominati sono ancora validi?** Uno strumento rinominato con la stessa descrizione e gli stessi argomenti è lo stesso strumento: le sue ricette restano valide e non vengono rimandate in riproduzione. Il kit non ripete l'intera batteria a ogni release: gli strumenti sicuri in sola lettura vengono richiamati a ogni mappa completa (è poco oneroso), gli strumenti riformulati o con argomenti cambiati vengono segnati per essere riprodotti prima di essere considerati affidabili, i nuovi strumenti partono come mai provati, e gli strumenti di scrittura non vengono mai chiamati in blocco; diventano provati quando un lavoro reale li usa.

Il kit salva:

- la **mappa**, un catalogo leggibile raggruppato per toolset, con una stima di lettura o scrittura per ogni strumento, se è stato testato, e un segno su quelli che il kit già usa;
- le **novità**: gli strumenti aggiunti, rimossi o modificati dall'ultima mappa, con una riga su cosa fa ogni strumento nuovo;
- la **cronologia**: la mappa precedente, e una riga in un registro delle modifiche per ogni modifica, con la data e la versione di UEFN.

Funziona da sola, che sia pubblicata o no una nuova release del kit: legge il tuo UEFN, non il repository del kit.

L'MCP appartiene a UEFN, non a un progetto, quindi c'è **una sola mappa per tutti i tuoi progetti**. Sta in `.claude\skills\mcp-tool-contracts\references\map\` nella tua cartella utente. Le descrizioni al suo interno sono il testo di Epic, quindi questa cartella resta sul tuo computer e non viene mai pubblicata o copiata in un progetto.

## I test

Il kit testa anche l'MCP, in modo sicuro. Chiama solo strumenti in sola lettura (lo dice il server, oppure il nome inizia con get, list, find, describe, query, search, count, is o has) e che non richiedono argomenti. Gli strumenti di scrittura non vengono mai chiamati. Ogni risultato viene registrato, e uno strumento che funzionava l'ultima volta e ora fallisce viene segnalato come **smesso di funzionare**: così ti accorgi di un aggiornamento di UEFN che ha rotto qualcosa prima che rompa la tua sessione.

Puoi vedere i numeri nella pagina **Skills** della console, nella sezione UEFN MCP: quanti strumenti hanno una ricetta sul totale, e quante di queste sono provate (ricalcolato a ogni mappa, così lo vedi crescere man mano che si aggiungono ricette), che cosa hanno trovato i test e le ultime novità.

## Come lo usano gli agenti

Al coder, all'agente QA e all'agente di bootstrap viene detto: prima di fare qualcosa tramite UEFN, cerca nella mappa (`mcp_map.py --find` seguito da alcune parole) e preferisci uno strumento fatto apposta a una soluzione alternativa. Non indovinano mai il nome di uno strumento. Quando la mappa trova novità all'inizio di una sessione, l'agente ti dice in due righe cosa è nuovo e cosa potrebbe fare per le tue mappe, e si limita a proporlo.

## Accorgersi di cosa è cambiato

La mappa si aggiorna da sola, quindi le novità arrivano la volta successiva che apri una sessione dopo che UEFN è stato aperto. `/mcp-snapshot` fa lo stesso subito, se non vuoi aspettare. `/kit-doctor` aggiunge una nota quando non c'è ancora una mappa, o quando UEFN non è stato aperto per un mese. È una nota, mai un problema.

## Ricette dopo un nuovo UEFN

Quando UEFN cambia uno strumento, le ricette che lo usano non sono più provate. `python Claude/hooks/recipes_status.py --stale` elenca le ricette il cui strumento è cambiato o è stato rimosso dall'ultimo nuovo test, dalla cronologia delle mappe salvata. Riproducile con la guardia del lab, poi esegui `--retested` per datarle a oggi: da quel momento in poi vengono elencate solo le modifiche più recenti.

## Cosa succede con le novità

1. L'agente ti dice cosa è nuovo e a cosa potrebbe servire. Nulla cambia a causa di ciò senza il tuo sì.
2. Quando uno strumento si rivela utile, entra nei contratti sugli strumenti del kit, così ogni agente usa lo stesso e allo stesso modo.
3. Gli strumenti su cui si appoggia il kit sono elencati in `Claude/reference/mcp-known-tools.json`; su questo si basa il conteggio «usati dal kit».

> **Attenzione** Gli strumenti di scrittura modificano il tuo progetto. Salva solo i percorsi che hai modificato: una lista vuota salva ogni asset non salvato del progetto, incluso il lavoro che non volevi salvare. Agli agenti viene detto, ed è utile saperlo anche tu.

> **Nota** Se UEFN è chiuso o l'MCP non è raggiungibile, la mappa non viene fatta e nulla viene indovinato. Una mappa vecchia è meglio di una inventata.

## Il lab di esplorazione

Per capire cosa fa davvero uno strumento, il kit ha un modulo lab (`Claude/hooks/mcp_lab.py`). Un agente lo usa per chiamare qualsiasi strumento MCP; ogni chiamata viene scritta in `Claude/logs/explore-ledger.jsonl`, e le regole di sicurezza stanno nel codice, non in una richiesta.

- **In un progetto reale** il lab scrive solo dentro una cartella `KitTest`, richiede un interruttore per gli strumenti di livello e di sessione di gioco, e non elimina mai nulla.
- **In un progetto di laboratorio** (un progetto pulito che puoi buttare via) imposti `LAB_AGGRESSIVE=1` e `LAB_ROOT=/<project name>` e crei il file `Claude/LAB-PROJECT.txt`. Il lab parte solo se quel file esiste e il livello aperto è davvero dentro quel progetto. Poi può eliminare, posizionare device, avviare sessioni di gioco, modificare Verse ed eseguire Python. Non chiude né riavvia mai l'editor e non tocca mai un percorso del disco fuori dal progetto.

Ciò che un'esplorazione trova viene scritto una volta sola, per area, nel kit (`mcp-tool-contracts/references/areas/`), così nessuno ripete il lavoro. La missione da dare all'esploratore è in `mcp-tool-contracts/references/exploration-mission.md`.

## Le chiamate che il kit rifiuta

Si sa che due letture sono enormi: `find_assets` senza filtro (circa 120 MB, la connessione con l'editor si chiude) e `GetLogEntries` con `maxEntries` 0 e nessun pattern (circa 2,4 MB). Un hook (`mcp_heavy_guard.py`) le rifiuta prima che arrivino all'editor e dice cosa passare al loro posto: un `folder_path` più un `name`, un `asset_type` o `tags`, oppure un `pattern`. Non costa nulla e non si può convincerlo del contrario; il proprietario può disattivarlo con `UEFN_KIT_GUARD=0`.

## Batterie lunghe

In un progetto di laboratorio il kit può testare l'intero toolset senza che nessuno scriva un test per ogni strumento. `Claude/hooks/mcp_cover.py` legge lo schema di input e di output di ogni strumento, nota quali strumenti producono quale tipo di oggetto (uno strumento che restituisce un widget blueprint può creare il fixture di cui ha bisogno un altro strumento), costruisce quei fixture e chiama ogni strumento, in più passaggi. Gli strumenti distruttivi girano per ultimi, e gli strumenti di elenco sono limitati a una cartella di test, così non possono restituire l'intero motore. Il risultato è `Claude/docs/mcp/COVERAGE.md`: quanti strumenti hanno risposto, quanti sono vivi ma hanno ancora bisogno di una ricetta, e quali tipi di oggetto non sappiamo ancora creare.

Altre tre suite ripetono le operazioni per trovare ciò che una singola chiamata nasconde: `soak` ripete creazione, modifica, compilazione, salvataggio ed eliminazione molte volte e avvisa se l'editor rallenta; `session` esegue più volte il ciclo della sessione di gioco con i tempi e chiude sempre la sessione; `mapcheck` conferma che la mappa salvata corrisponde ancora al server.

`Claude/hooks/mcp_queue.py` le esegue una dopo l'altra. Avviala in un secondo terminale: aspetta, senza consumare token, che l'esplorazione finisca, poi esegue le quattro suite e scrive `QUEUE-REPORT.md`.

## Quanto è sicura una ricetta?

Ogni ricetta in `recipes.json` ha uno di tre stati nel file (la console aggiunge sopra, più sotto, la build di UEFN). **Non verificata** vuol dire che nessuno l'ha chiamata. **Strumento ha risposto** (`tool-ok`) vuol dire che lo strumento ha risposto una volta, ma quella esatta chiamata non è stata ripetuta mentre si lavorava. **Provata** vuol dire che quel tipo esatto di chiamata (stesso strumento, stessi nomi di argomento, stessi interruttori on/off; il testo e i numeri non contano) ha funzionato mentre qualcuno stava lavorando davvero. Contano solo le chiamate fatte durante un lavoro reale (l'hook le segna come `work`). Le chiamate fatte esplorando nel lab o con le batterie lunghe non contano mai come prova.

**Provata su quale UEFN?** Una prova vale solo per il UEFN su cui è stata fatta. La console mostra *provata su questo UEFN* solo quando una chiamata della stessa forma ha funzionato sulla build aperta ora, e *provata su un UEFN precedente, da riprodurre qui* per il resto. Le righe scritte prima della 1.124.76 non conservavano la build di UEFN, quindi ogni prova fatta fino ad allora conta come precedente, incluse le ricette provate su 43.00. Gli stati scritti in `recipes.json` non cambiano: cambiano solo i conteggi e le parole. Dalla 1.124.76 ogni riga del registro di lavoro riporta la build di UEFN (`uefn`, letta dalla mappa salvata; vuota quando non c'è una mappa), quindi la prima chiamata riuscita nella forma esatta di una ricetta sulla build aperta la porta a *provata su questo UEFN*.

Non devi fare nulla. Ogni chiamata che i tuoi agenti fanno a UEFN durante un lavoro reale viene annotata da un piccolo hook (`Claude/hooks/mcp_work_log.py`) in `Claude/logs/explore-ledger.jsonl`, solo sul tuo computer, e la prova si accumula da sola. La prova è conservata anche nel tuo profilo (`~/.claude/mcp-evidence.json`, solo i nomi dei campi degli argomenti), quindi eliminare un progetto dal disco non la fa perdere. Per vedere a che punto sei, esegui `python Claude/hooks/recipes_status.py --report`: legge e stampa soltanto, non scrive nulla. La scheda Knowledge mostra lo stesso conteggio nella scheda degli strumenti UEFN MCP: quattro anelli con la percentuale di ricette (provate, strumento ha risposto, non verificate, fallite), una barra per area per vedere dove manca la prova, e una piccola riga con le ricette provate delle ultime settimane.

![The Editor tools card: tools by state, validation (ok, failed, not tried) and the closed By area line](images/shot-mcp-map.png)

![The same card with By area open: two columns, short names, the full name in a tooltip](images/shot-mcp-map-areas.png)

Per condividere ciò che hai provato, apri la scheda Knowledge (Contribute to the community è attivo di default) e premi **Contribute** accanto a *UEFN MCP evidence* in *To share*. Nella scheda *UEFN MCP* il riquadro *Not in the kit yet* elenca le ricette che il tuo lavoro ha provato con il loro stato e gli stessi pulsanti **Keep private** / **Promote all**. Vedi il JSON esatto, poi completi su GitHub con il tuo account; nulla viene inviato dal kit. (Da un terminale, `recipes_status.py --export out.json` crea lo stesso file.) Il file contiene solo un conteggio per ricetta (quante volte ha funzionato, quante sono fallite, l'ultimo breve errore). Non contiene argomenti, percorsi né nomi di progetto, quindi non può rivelare i tuoi island. Il manutentore unisce i conteggi di molte persone e, con `--apply --write`, segna le ricette come provate nella release successiva. La batteria successiva salta le ricette già provate, e una ricetta che riproduce con i propri argomenti e che funziona diventa provata anche lei.

Puoi anche saltare del tutto le batterie lunghe: se abbastanza persone condividono ciò che hanno provato, le ricette diventano provate (sull'UEFN su cui sono state fatte le prove) release dopo release. Le batterie rendono solo il processo più veloce. A ogni release solo una prova di validazione fatta tramite il wrapper protetto (`mcp_lab.py`) sulla build di UEFN che la mappa in quel momento può rendere provata per tutti; una chiamata fatta durante il lavoro normale non lo fa mai, quindi *provata su questo UEFN* resta a 0 finché non esegui i test con il GO del planner.

## Quando UEFN si chiude o va in crash

`Claude/hooks/uefn_session.py` dice cosa sta facendo UEFN e, solo dopo un crash, può riavviarlo. Segue un'idea di un ponte per l'editor open-source; il riconoscimento della licenza è nelle note di terze parti del kit.

- `python Claude/hooks/uefn_session.py status` si limita a guardare, non cambia mai nulla. Legge il log dell'editor, i programmi in esecuzione e le due porte, e risponde con uno di questi stati: non in esecuzione, in avvio, hub (la schermata iniziale), in apertura, progetto aperto, in chiusura, un altro progetto aperto, apertura fallita, finestra di crash.
- `python Claude/hooks/uefn_session.py recover` avvia di nuovo il progetto. Si rifiuta a meno che non siano tutte vere queste condizioni: nessun editor in esecuzione, l'ultima esecuzione è finita con un crash, l'hai attivato (`auto-recover: yes` in `Claude/LAB-PROJECT.txt`, oppure `UEFN_AUTO_RECOVER=1`; è disattivato di default), è lo stesso progetto, e non ha già provato due volte negli ultimi 30 minuti. `--wait 180` aspetta che il progetto sia di nuovo aperto (circa un minuto in pratica).
- Una chiusura normale non è un crash. Un editor terminato è un crash. Anche la finestra di crash del reporter di Epic accanto a un editor sano non è un crash.
- **Un editor in esecuzione non viene mai chiuso o terminato da un agente.** Se UEFN si ferma sulla schermata iniziale, l'agente te lo dice e tu apri il progetto. Per evitarlo, imposta UEFN perché apra l'ultimo progetto all'avvio: `python Claude/hooks/uefn_session.py set-load-on-startup LastProject` (solo mentre UEFN è chiuso; mantiene una copia di backup).

## UEFN 43.00: 807 strumenti, con un nome ciascuno

Prima che esista la prima mappa (una installazione nuova), la scheda degli strumenti dell'Editor lo dice: l'elenco degli strumenti distribuito con il kit è la base 43.00 e l'elenco del tuo UEFN viene letto dal gateway alla prima connessione.

Oggi il server di UEFN 6.0.0 offre **109 toolset e 1676 strumenti** (668 in lettura, 905 in scrittura e 103 in esecuzione secondo la accessMode del server); provati su questo UEFN: 0. Questa sezione racconta la storia di 43.00.

Su 43.00 il server offre **807 strumenti in 24 toolset**. Ogni strumento ha un proprio nome per Claude Code (`mcp__unreal-mcp__<Toolset>_<Tool>`) invece di un unico `call_tool` generico; gli script sono asincroni (`async def run()` con `await execute_tool(...)`); i nomi degli argomenti sono in camelCase e il filtro di `FindAssets` è annidato. Le protezioni del kit, la console e le ricette leggono sia la forma vecchia sia quella nuova, e una tabella distribuita (`mcp-names-43.json`) collega i vecchi nomi degli strumenti a quelli nuovi, così una ricetta o una prova non va persa quando uno strumento viene solo rinominato. UEFN è anche il contenitore di altri strumenti di Unreal Editor (MetaSound, Niagara, PCG, Sequencer, MetaHuman e altri): compaiono come toolset dello stesso server e sono coperti come gli altri.

**Un aggiornamento silenzioso viene notato.** Il server 43.00 non dichiara alcuna versione, quindi il kit confronta un'impronta di tutto il catalogo e trova i rinomini (stessa descrizione, o stesso nome con maiuscole o underscore diversi), strumenti nuovi con la data di prima visione, strumenti riformulati e strumenti rimossi, anche tra due release di UEFN. Un controllo leggero dell'elenco degli strumenti gira al massimo ogni dieci minuti; la mappa completa e i test solo quando l'impronta è cambiata.

**Devo ritestare tutto dopo un rinomino?** No. Uno strumento solo rinominato, con la stessa descrizione e gli stessi nomi di argomento, conserva la sua prova. Una ricetta torna *da riprodurre* solo quando il suo strumento è cambiato, ha perso un nome di argomento che invia, o è scomparso. Vengono ritentati solo gli strumenti nuovi e quelli falliti; il lab conserva un elenco di ciò che è già validato.

**Strumenti che fermano l'editor.** Uno strumento che ha chiuso la connessione o mandato in crash l'editor finisce in un elenco da evitare (`mcp-avoid.json`, più un elenco che la mappa impara sul tuo computer). La guardia lo rifiuta, i test sicuri lo saltano, e solo tu puoi toglierlo dopo averlo provato in un progetto usa e getta. Anche gli strumenti che aspettano che tu agisca nel viewport (come il disegno della spline PCG) sono nell'elenco. `tests/test_guard_names.py` verifica, offline e sulla mappa salvata, che ogni nome di strumento nell'elenco da evitare, nei suggerimenti di rifiuto e nelle ricette esista ancora; un nome scomparso viene eliminato dai file della guardia, oppure elencato con una motivazione in `guard-names-allowlist.json`. `kit_doctor` mostra il risultato in una riga.

**Gli argomenti obbligatori arrivano dal server (1.124.86).** Prima di una chiamata il kit controlla gli argomenti che lo schema di input del server stesso indica come obbligatori, per i nomi degli strumenti attuali (UEFN 6.0.0: 1676 strumenti, 1427 con argomenti obbligatori; `python tools/build_required_args.py <schemas.json>` ricostruisce la tabella). Uno mancante viene rifiutato con una riga che dice cosa aggiungere. Uno strumento il cui schema il kit non conosce viene lasciato passare e annotato una volta al giorno in `Claude/logs/mcp-preflight-ledger.jsonl`. Anche l'elenco da evitare ha i nomi 6.0.0: dove lo strumento vecchio non esiste più, i suoi strumenti 6.0.0 più simili sono bloccati finché non li provi in un progetto usa e getta.

**Un agente per area.** Dieci agenti possiedono ciascuno una fetta del toolset (letture dell'editor, livello e PCG, asset, device, entità di Scene Graph, Verse e sessioni, UI, effetti e audio, profilazione, Sequencer), così due di loro non scrivono nell'editor nello stesso momento. `python Claude/hooks/mcp_owner.py Toolset/Tool` dice chi possiede uno strumento; uno strumento che Epic aggiunge domani appartiene alla sessione principale finché una regola non ne nomina il proprietario.

**Le skill proprie di Epic.** Il server elenca una trentina di skill sue. Il kit non le copia: `uefn-epic-skills` dice quando leggerne una per prima e cosa aggiunge il kit (cosa decidere e cosa provare).

## Trappole note di UEFN 43.00

- Una level sequence creata tramite l'MCP non viene salvata da sola; un riavvio dell'editor la fa perdere. Salvala, oppure ricostruiscila.
- Alcuni strumenti fermano l'editor se chiamati con argomenti inventati, e gli argomenti di esempio di una mappa sono inventati. Chiama uno strumento con argomenti reali, presi da una lettura, o su un fixture creato apposta per lui.
- Le posizioni sono mostrate in LUF ma gli strumenti vogliono XYZ del motore.
- Il filtro delle classi del progetto rifiuta alcune classi (un semplice attore mesh statica, per esempio); usa un attore semplice con un componente.
- Un preset o un builder che legge un asset fuori dal progetto viene rifiutato dalla guardia del lab: copia prima l'asset nel lab.
- Le funzioni sperimentali (la pipeline di salute e danno, gli NPC model, `timer`, `playable`, Gaussian splat) rendono un island che non può essere pubblicato.

## Trappole note di UEFN 42.20

Sono scritte anche nelle skill, così gli agenti le evitano.

- **Lettori di mesh statiche che mandano in crash l'editor:** `get_lod_count`, `get_number_verts`, `get_num_triangles`, `get_num_sections` e `agg_geom.export_text()`. Non chiamarli.
- **Schema di input dinamico:** `GetDynamicInputSchema` una volta ha mandato in crash l'editor con un input che non era dinamico. Usalo solo su un input dinamico verificato.
- **Componenti UI:** `AddUIComponent` accetta solo le classi che il progetto consente; qualsiasi altra classe risponde "is not permitted in this project".
- **"Overwrite Existing Object":** creare un asset con un nome che esiste già apre una finestra che aspetta un clic e blocca l'MCP. Scegli un nome nuovo, oppure controlla prima che non esista.
- **Strumenti marcati `[experimental]`:** chiedi al proprietario prima di usarli; la mappa li mostra come "ask the owner first".
- **Editor in background:** alcune chiamate aspettano che la finestra di UEFN sia in primo piano. Se una chiamata si blocca, dillo invece di riprovare in un ciclo.
- **Revision Control disconnesso:** `StartSession` fallisce con "Validation failed" e l'MCP può bloccarsi. Riconnettilo prima.
- **Una chiamata che cambia qualcosa e va in timeout:** potrebbe aver funzionato. L'agente legge lo stato dell'editor prima di riprovare, così non crea un secondo device, entità, file o sessione.
- **`save_assets` senza elenco di asset** salverebbe ogni asset non salvato del progetto. La guardia del kit lo rifiuta; l'agente indica gli asset che ha modificato.
- **Numeri delle mesh senza il crash:** leggi il tag dell'asset registry `Triangles`, `static_materials`, il bounding box o le impostazioni di Nanite invece dei lettori che mandano in crash.
- **Altre chiamate che mandano in crash l'editor:** il comando console `EDIT COPY` senza contesto del mondo, e aprire un editor di asset da Python.
- **Chiamate che hanno bisogno di un pannello:** una chiamata come `SelectAssets` può andare in timeout quando il pannello di cui ha bisogno (il Content Browser) non è aperto o non è pronto. Altri strumenti danno la colpa all'impostazione 'Use Less CPU when in Background'; nel nostro test la chiamata ha risposto in 1,4 s con un'altra app in primo piano, quindi controlla prima il pannello.
- **Rotazioni:** passa un rotatore per nome (roll, pitch, yaw), mai per posizione; l'ordine (roll, pitch, yaw) gira un attore nel verso sbagliato.
- **UEFN 42.40 pone due nuove domande** che bloccano l'editor finché non rispondi: una richiesta di fiducia quando si apre un progetto e un avviso per abilitare Python Editor Scripting.

## Scoperta e batteria di test (R17)

Il kit non si limita a mappare gli strumenti: li prova. La prima mappa completa del server attivo conteneva **807 strumenti in 24 toolset**, e una seconda mappa successiva ha trovato gli stessi 807 strumenti, quindi quel giorno non serviva alcuna riparazione.

- **Batteria in sola lettura.** Tutti i 358 strumenti in sola lettura sono stati chiamati una volta con argomenti vuoti: 69 hanno risposto, 253 hanno chiesto argomenti, 10 sono falliti senza una sequenza aperta o una sessione, 20 sono stati saltati di proposito e 6 non erano nell'elenco attivo. Il controllo che esegue le 30 chiamate standard del kit ha dato lo stesso risultato prima e dopo (21 su 30 superate).
- **Gli script fanno risparmiare letture.** Lo stesso lavoro fatto con 5 script invece di 52 chiamate dirette ha restituito 9,658 caratteri invece di 185,086 (-94.8%).
- **Le ricette si riparano da sole.** Quando uno strumento cambia un nome di argomento, lo strumento di riparazione associa la vecchia ricetta al nuovo nome, mette in coda un nuovo controllo dal vivo e segna come non funzionante una ricetta che non può essere salvata, così non viene mai più inviata. Sulle ricette reali questo non è ancora stato eseguito: non misurato.
- **Non ancora testato.** I 411 strumenti di scrittura (richiedono un livello di prova e asset di test) e i 253 strumenti che richiedono argomenti reali. I 38 strumenti pericolosi restano intatti. L'elenco con il motivo per ciascuno è in `docs/R17-REPORT.md` e `docs/MCP-OPEN-TESTS.md`.

## La forma gateway (MCP-1A)

Alcune build di UEFN mostrano solo quattro strumenti (`call_tool`, `describe_tools`, `describe_toolsets`, `list_toolsets`) e tengono gli strumenti veri nei toolset: misurati 109 toolset e 1676 strumenti. La mappa li legge con `list_toolsets` e `describe_toolsets` (al plurale, una lista di nomi, 12 per richiesta) e salva ogni strumento con il nome del toolset e il nome dello strumento separati, perché `call_tool` prende `toolset_name` e `tool_name` separatamente e risponde "not found" per un nome preceduto dal suo toolset. Vengono fatte solo letture.

Lettura, scrittura ed esecuzione vengono dalla `accessMode` del server; il nome dello strumento si usa solo quando il server non ne dà uno. Se il nome e il server non concordano, lo strumento conta come scrittura e il kit non lo chiama mai. `python Claude/hooks/mcp_map.py --contrasts` elenca questi strumenti (toolset, strumento, cosa dice il nome, cosa dice il server) in `Claude/logs/mcp-access-contrasts.md`. La pagina degli strumenti dell'Editor mostra lettura, scrittura ed esecuzione separatamente.

## Ricette e gateway (MCP-1B)

`python Claude/hooks/recipes_map.py --report` controlla ogni ricetta sulla mappa salvata senza eseguire nulla: il suo strumento c'è (nome del toolset più nome dello strumento), quale accessMode dichiara il server per esso, e i nomi di argomento che la ricetta invia sono ancora quelli dello strumento (gli schemi arrivano da `describe_tools`, solo per gli strumenti usati dalle ricette). Una ricetta il cui strumento ha solo cambiato nome di toolset è *rinominata*; una il cui argomenti sono cambiati, il cui strumento è sparito o la cui corrispondenza non è unica è elencata in `Claude/logs/recipes-to-replay.md` e conta come da riprodurre nella pagina degli strumenti dell'Editor. `--apply` prima copia le ricette e il registro delle chiamate provate in `Claude/logs/recipes-backup-<time>/`, poi dà alle ricette rinominate il loro nuovo nome. Non modifica mai il registro e non segna mai una ricetta come provata: lo fa solo una chiamata riuscita in un lavoro reale. Se non è stato possibile leggere uno schema, non viene scritto nulla.
