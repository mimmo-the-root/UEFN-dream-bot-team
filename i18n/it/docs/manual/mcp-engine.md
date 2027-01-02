<!-- i18n: lang=it source=docs/manual/mcp-engine.md reviewed=no srcsha=59ec5c500414 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traduzione automatica, correzioni benvenute. Testo inglese di origine (versione 1.124.139).</em></p>

# Il motore MCP

Il server MCP di UEFN è il modo in cui gli agenti leggono e modificano ciò che si trova all'interno di UEFN: dispositivi nel livello, widget, file Verse, asset, persino una sessione in esecuzione. È il motore alla base di quasi tutto ciò che il kit fa, e cresce rapidamente.

## Perché il kit lo mappa

Epic aggiunge strumenti all'MCP più velocemente di quanto li annunci. Uno strumento di cui nessuno sa nulla è uno strumento che nessuno usa. Sulla prima mappa completa, realizzata su UEFN 42.40, il server offriva **28 set di strumenti e 388 strumenti**, mentre i contratti degli strumenti del kit ne documentavano **6**. È meno del 2%.

Quindi il kit fa due cose: crea una mappa completa dell'MCP e da quel momento in poi ti comunica cosa è cambiato.

## Cosa contiene oggi

Queste famiglie sono state viste nella prima mappa. L'uso in sola lettura va sempre bene; qualsiasi cosa che scriva, salvi, compili o avvii una sessione te lo chiede prima.

| Famiglia | Cosa può fare |
|---|---|
| Devices | Leggere e impostare proprietà, collegamenti ed eventi dei dispositivi; posizionare dispositivi. |
| Widgets (UMG, Verse fields, view bindings, animations) | Leggere alberi e campi dei widget, creare e modificare blueprint dei widget. |
| Verse | Elencare e scrivere file Verse, compilare il progetto. |
| Sessions | Avviare una sessione, inviare modifiche, leggere i log del client. |
| Scene graph | Entità e i loro componenti. |
| Editor | Catturare il viewport, leggere i log, eseguire batch di chiamate. |
| Assets | Materiali, Niagara, fisica, tabelle di dati e curve, texture, mesh. |

Gran parte di questo **non è ancora usato dal kit**. La lettura degli alberi dei widget ha funzionato al primo test; la scrittura è esposta ma deve ancora essere provata. Avviare una sessione, leggere i log del client e catturare il viewport sembrano essere la strada verso playtest e screenshot automatici, ma è una supposizione basata sui nomi degli strumenti, non qualcosa di dimostrato.

## Il kit lo mappa da solo

Tu non fai nulla. A ogni avvio di sessione, il kit controlla, in una frazione di secondo, se l'MCP di UEFN risponde. Se risponde, e l'ultima mappa completa risale a più di sei ore fa, mappa l'intero MCP in background e testa gli strumenti sicuri. Tra una mappa completa e l'altra esegue un controllo più leggero (solo l'elenco degli strumenti, al massimo ogni dieci minuti) e confronta un'impronta digitale dell'intero catalogo con quella salvata: se Epic ha cambiato qualcosa senza un rilascio o un numero di versione, la mappa completa viene eseguita immediatamente. Non costa token AI e non ritarda mai la sessione. Se UEFN è chiuso, rimane silenzioso e riprova la volta successiva.

**Cosa mostra la pagina Knowledge (strumenti Editor).** Un riquadro Autodiscovery conta ciò che è stato trovato dalla prima mappa: appena scoperti (7 e 30 giorni), riformulati e gli ultimi nuovi strumenti con il giorno in cui sono stati visti per la prima volta. Uno strumento che ha cambiato solo il suo nome non è nuovo: viene associato a quello vecchio (stessa descrizione, stessi argomenti o la tabella dei nomi rilasciata nella 43.00) e mantiene il suo giorno di prima apparizione.

**Gli strumenti rinominati sono ancora validi?** Uno strumento rinominato con la stessa descrizione e gli stessi argomenti è lo stesso strumento: le sue ricette restano valide. Un aggiornamento non chiede di ritestare tutto. Solo una ricetta che invia un argomento che lo strumento non ha più, o il cui strumento è sparito, risulta **does not work**. Gli strumenti nuovi partono come **not tried yet** e quelli che scrivono non vengono mai chiamati in blocco.

Il kit salva:

- la **map**, un catalogo leggibile raggruppato per set di strumenti, con una stima di lettura o scrittura per ogni strumento, se è stato testato e un segno su quelli che il kit utilizza già;
- le **news**: gli strumenti aggiunti, rimossi o modificati dall'ultima mappa, con una riga su ciò che ogni nuovo strumento fa;
- la **history**: la mappa precedente e una riga in un registro delle modifiche per ogni variazione, con la data e la versione di UEFN.

Questo funziona da solo, indipendentemente dal fatto che sia stato pubblicato o meno un nuovo rilascio del kit: legge il tuo UEFN, non il repository del kit.

L'MCP appartiene a UEFN, non a un progetto, quindi c'è **una mappa per tutti i tuoi progetti**. Si trova in `.claude\skills\mcp-tool-contracts\references\map\` nella tua cartella utente. Le descrizioni in essa contenute sono il testo di Epic, quindi questa cartella rimane sul tuo computer e non viene mai pubblicata o copiata in un progetto.

## I test

Il kit testa anche l'MCP, in modo sicuro. Chiama solo strumenti in sola lettura (il server lo dice, o il nome inizia con get, list, find, describe, query, search, count, is o has) e che non necessitano di argomenti. Gli strumenti di scrittura non vengono mai chiamati. Ogni risultato viene registrato e uno strumento che ha funzionato l'ultima volta e ora fallisce viene segnalato come **stopped working**: è così che noti un aggiornamento di UEFN che ha rotto qualcosa prima che rompa la tua sessione.

Puoi vedere i numeri sulla pagina **Knowledge** della console, nella sezione UEFN MCP: quanti strumenti hanno una ricetta sul totale e quanti di questi sono provati (ricompilati a ogni mappa, quindi li vedrai crescere man mano che vengono aggiunte ricette), cosa hanno trovato i test e le ultime notizie.

## Come gli agenti lo usano

Al coder, all'agente QA e all'agente bootstrap viene detto: prima di fare qualcosa tramite UEFN, cerca nella mappa (`mcp_map.py --find` seguito da alcune parole) e preferisci uno strumento appositamente creato a una soluzione alternativa. Non indovinano mai il nome di uno strumento. Quando la mappa trova novità all'avvio di una sessione, l'agente ti dice in due righe cosa c'è di nuovo e cosa potrebbe fare per le tue mappe, e ti propone solo.

## Notare cosa è cambiato

La mappa si aggiorna da sola, quindi le novità arrivano la prossima volta che apri una sessione dopo che UEFN è stato aperto. `/mcp-snapshot` fa lo stesso immediatamente se non vuoi aspettare. `/kit-doctor` aggiunge una nota quando non c'è ancora una mappa o quando UEFN non è stato aperto per un mese. È una nota, mai un problema.

## Ricette dopo un nuovo UEFN

Quando UEFN cambia uno strumento, le ricette che lo usano restano come sono finché una chiamata reale non dice il contrario. `python Claude/hooks/recipes_status.py --stale` elenca ancora le ricette il cui strumento è cambiato o è stato rimosso, dalla cronologia della mappa salvata, per chi vuole riprodurle con la lab guard.

## Cosa succede con le novità

1. L'agente ti dice cosa c'è di nuovo e per cosa potrebbe essere usato. Nulla cambia a causa di ciò senza il tuo sì.
2. Quando uno strumento si rivela utile, entra nei contratti degli strumenti del kit, così ogni agente usa lo stesso strumento e nello stesso modo.
3. Gli strumenti su cui il kit si affida sono elencati in `Claude/reference/mcp-known-tools.json`; è su questo che si basa il conteggio "kit uses".

> **Warning** Gli strumenti di scrittura cambiano il tuo progetto. Salva solo i percorsi che hai modificato: un elenco vuoto salva ogni asset non salvato nel progetto, incluso il lavoro che non intendevi salvare. Agli agenti viene detto questo, ed è bene che lo sappia anche tu.

> **Note** Se UEFN è chiuso o l'MCP non è raggiungibile, la mappa non viene creata e nulla viene indovinato. Una vecchia mappa è meglio di una inventata.

## Il laboratorio di esplorazione

Per imparare cosa fa realmente uno strumento, il kit ha un modulo di laboratorio (`Claude/hooks/mcp_lab.py`). Un agente lo usa per chiamare qualsiasi strumento MCP; ogni chiamata viene scritta su `Claude/logs/explore-ledger.jsonl` e le regole di sicurezza risiedono nel codice, non in una richiesta.

- **In un progetto reale** il laboratorio scrive solo all'interno di una cartella `KitTest`, necessita di un interruttore per gli strumenti di livello e sessione di gioco, e non elimina mai nulla.
- **In un progetto di laboratorio** (un progetto pulito che puoi buttare via) imposti `LAB_AGGRESSIVE=1` e `LAB_ROOT=/<project name>` e crei il file `Claude/LAB-PROJECT.txt`. Il laboratorio si avvia solo se quel file esiste e il livello aperto si trova effettivamente all'interno di quel progetto. Quindi può eliminare, posizionare dispositivi, eseguire sessioni di gioco, modificare Verse ed eseguire Python. Non esce mai, non riavvia mai l'editor e non tocca mai un percorso del disco al di fuori del progetto.

Ciò che un'esplorazione trova viene scritto una volta, per area, nel kit (`mcp-tool-contracts/references/areas/`), così nessuno ripete il lavoro. La missione da affidare all'esploratore è in `mcp-tool-contracts/references/exploration-mission.md`.

## Chiamate che il kit rifiuta

Due letture sono note per essere enormi: `find_assets` senza filtro (circa 120 MB, la connessione all'editor si chiude) e `GetLogEntries` con `maxEntries` 0 e nessun pattern (circa 2.4 MB). Un hook (`mcp_heavy_guard.py`) le rifiuta prima che raggiungano l'editor e dice cosa passare invece: un `folder_path` più un `name`, un `asset_type` o `tags`, o un `pattern`. Non costa nulla e non si può discutere: il proprietario può disattivarlo con `UEFN_KIT_GUARD=0`.
## Long batteries

In un progetto di laboratorio il kit può testare l'intero toolset senza che nessuno scriva un test per ogni tool. `Claude/hooks/mcp_cover.py` legge lo schema di input e output di ogni tool, nota quali tool producono quale tipo di oggetto (un tool che restituisce un widget blueprint può creare la fixture di cui un altro tool ha bisogno), costruisce quelle fixture e chiama ogni tool, in diversi passaggi. I tool distruttivi vengono eseguiti per ultimi e i tool di listing sono limitati a una cartella di test, così non possono restituire l'intero engine. Il risultato è `Claude/docs/mcp/COVERAGE.md`: quanti tool hanno risposto, quanti sono attivi ma hanno ancora bisogno di una ricetta e quali tipi di oggetto non siamo ancora in grado di creare.

Altre tre suite ripetono le operazioni per scoprire ciò che una singola chiamata nasconde: `soak` ripete creazione, modifica, compilazione, salvataggio e cancellazione molte volte e avvisa se l'editor diventa più lento; `session` esegue il loop della game-session diverse volte con tempistiche e interrompe sempre la sessione; `mapcheck` conferma che la mappa salvata corrisponda ancora al server.

`Claude/hooks/mcp_queue.py` le esegue una dopo l'altra. Avvialo in un secondo terminale e rimarrà in attesa, senza consumare token, finché l'esplorazione non sarà terminata, quindi eseguirà le quattro suite e scriverà `QUEUE-REPORT.md`.

## Quanto è sicura una ricetta?

Ogni strumento e ogni ricetta è in uno di tre stati: **works**, **does not work** o **not tried yet**. Una ricetta funziona quando quel preciso tipo di chiamata (stesso strumento, stessi nomi di argomento, stessi interruttori; testo e numeri non contano) è riuscito mentre qualcuno lavorava davvero. Le chiamate fatte esplorando nel laboratorio o dalle prove lunghe non contano.

**Una prova scade?** No. Uno strumento o una ricetta è in uno di tre stati: **works**, **does not work** o **not tried yet**. Un aggiornamento di UEFN o del kit non cambia lo stato e non richiede alcun ritest. Una successiva chiamata reale che fallisce lo porta a *does not work*; un successivo successo reale lo riporta indietro. La build di UEFN di ogni chiamata viene ancora scritta nel registro di lavoro, solo come dato.

Non devi fare nulla. Ogni chiamata dei tuoi agenti a UEFN durante il lavoro reale viene annotata da un piccolo hook (`Claude/hooks/mcp_work_log.py`) in `Claude/logs/explore-ledger.jsonl`, solo sul tuo computer. La prova è conservata anche nel tuo profilo (`~/.claude/mcp-evidence.json`, solo i nomi dei campi argomento), quindi eliminare un progetto non la perde. `python Claude/hooks/recipes_status.py --report` mostra a che punto sei e non scrive nulla. La scheda Knowledge mostra lo stesso nel riquadro degli strumenti UEFN MCP. Una prova fatta in un progetto vale anche in tutti gli altri progetti dello stesso computer, purché la versione di UEFN sia la stessa.

Per condividere ciò che hai provato, apri la scheda Knowledge (Contribute to the community è attivo di default) e premi **Contribute** accanto a *UEFN MCP evidence* in *To share*. Il riquadro *Ricette nuove da rilasciare*, in *Editor tools*, elenca le ricette che il tuo lavoro ha provato, con il loro stato e i pulsanti **Keep private** / **Promote all**. Vedi il JSON esatto, poi concludi su GitHub con il tuo account; nulla viene inviato dal kit. (Da un terminale, `recipes_status.py --export out.json` crea lo stesso file.) Il file contiene solo un conteggio per ricetta (quante volte ha funzionato, quante ha fallito, l'ultimo errore breve). Non ha argomenti, non ha percorsi e non ha nomi di progetto, quindi non può rivelare le tue isole. Il responsabile unisce i conteggi di molte persone e, con `--apply --write`, contrassegna le ricette come provate nella release successiva. La batteria successiva salta le ricette che sono già provate, e una ricetta che riproduce con i propri argomenti e che funziona diventa provata anch'essa.

Puoi anche saltare completamente le long batteries: se abbastanza persone condividono ciò che hanno provato, le ricette diventano provate release dopo release. Le batterie lo rendono solo più veloce. A ogni release solo un'esecuzione di validazione fatta tramite il wrapper protetto (`mcp_lab.py`) sulla build di UEFN che il kit mappa in quel momento può rendere una ricetta provata per tutti; una chiamata fatta durante il lavoro ordinario non lo fa mai.

## Come viene fatta una chiamata e cosa succede se fallisce

**Gli argomenti vengono dal server.** Prima di una chiamata il kit confronta i nomi degli argomenti con lo schema pubblicato dal server. Un nome mancante o sbagliato riceve risposta sul tuo computer, con una riga che dice come correggerlo: non parte nulla e non torna un lungo errore.

**Una chiamata fallita non viene ripetuta così com'è.** Dopo un rifiuto la stessa chiamata con gli stessi argomenti resta bloccata per 24 ore (il freno dei tentativi): cambia gli argomenti o risolvi la causa. Compilare non viene mai bloccato (il risultato dipende dai tuoi file, non dagli argomenti) e riprovare una chiamata bloccata non fa ripartire le 24 ore.

**Una cosa si sistema da sola.** Nel laboratorio, se una lettura è rifiutata perché prima va aperto qualcosa (per esempio una sequenza), il wrapper la apre, ripete la lettura una volta e ricorda il passaggio. Le scritture non vengono mai ripetute da sole.

**Cosa viene annotato.** Una chiamata del lavoro reale che arriva all'editor finisce in un registro locale come riuscita o rifiutata. Il wrapper di laboratorio annota anche le chiamate che rifiuta lui e quelle senza risposta, con il motivo. Una chiamata fermata dalla protezione prima di partire non viene inviata: il motivo compare subito. `Claude/hooks/mcp_lessons.py` elenca gli errori che si ripetono.

**Ultima prova reale (UEFN 6.0.0, 28 dicembre 2026).** Nell'ultimo giro sugli strumenti non ancora provati, 41 sono rimasti senza una chiamata riuscita. Le cause: un oggetto che UEFN non permette, un oggetto che l'editor non vede se passato per nome, un rischio noto di chiusura dell'editor, oppure un passaggio che deve fare una persona nell'editor.

| Toolset | Strumenti senza una chiamata riuscita |
|---|---|
| ControlRigSequencerEditorLibrary | 10 |
| SequencerAnimToolsEditorLibrary | 6 |
| MovieSceneSectionExtensions | 4 |
| MovieSceneSequenceExtensions | 3 |
| WidgetBlueprintEditorSubsystem | 3 |
| LevelSequenceEditorSubsystem | 3 |
| SessionToolset | 2 |
| PCGToolset | 2 |
| PCGEditorSubsystem | 2 |
| MetaSoundAuthoringToolset | 1 |
| MovieScenePropertyTrackExtensions | 1 |
| VerseFieldsToolset | 1 |
| ProfilerToolset | 1 |
| CanvasToolset | 1 |
| MVVMToolset | 1 |

## Quando UEFN si chiude o va in crash

`Claude/hooks/uefn_session.py` dice cosa sta facendo UEFN e, solo dopo un crash, può avviarlo di nuovo. Segue un'idea di bridge per editor open-source; il credito della licenza è nelle avvertenze di terze parti del kit.

- `python Claude/hooks/uefn_session.py status` guarda soltanto, non cambia mai nulla. Legge il log dell'editor, i programmi in esecuzione e le due porte, e risponde a una di queste: not running, starting, hub (la schermata iniziale), opening, project open, closing, another project open, open failed, crash dialog.
- `python Claude/hooks/uefn_session.py recover` avvia di nuovo il progetto. Rifiuta a meno che tutto questo non sia vero: nessun editor è in esecuzione, l'ultima esecuzione è terminata con un crash, l'hai attivato (`auto-recover: yes` in `Claude/LAB-PROJECT.txt`, o `UEFN_AUTO_RECOVER=1`; è spento di default), è lo stesso progetto e non ci ha già provato due volte negli ultimi 30 minuti. `--wait 180` attende finché il progetto non è di nuovo aperto (circa un minuto nella pratica).
- Una chiusura normale non è un crash. Un editor killato è un crash. La finestra di crash dal reporter di Epic accanto a un editor sano non è nemmeno un crash.
- **Un editor in esecuzione non viene mai chiuso o killato da un agente.** Se UEFN si ferma sulla schermata iniziale, l'agente te lo dice e tu apri il progetto. Per evitare ciò, imposta UEFN per aprire l'ultimo progetto all'avvio: `python Claude/hooks/uefn_session.py set-load-on-startup LastProject` (solo mentre UEFN è chiuso; mantiene un backup).
## UEFN 43.00: 807 strumenti, nominati uno per uno

Prima che esista la prima mappa (un'installazione pulita), la scheda degli strumenti dell'Editor lo segnala: l'elenco degli strumenti fornito con il kit è la base di riferimento 43.00 e l'elenco del tuo UEFN viene letto dal gateway alla prima connessione.

Oggi il server di UEFN 6.0.0 offre **109 set di strumenti e 1676 strumenti** (668 in lettura, 905 in scrittura e 103 in esecuzione secondo l'accessMode del server). Questa sezione è la storia della 43.00.

Nella 43.00 il server offre **807 strumenti in 24 set di strumenti**. Ogni strumento ha il proprio nome per Claude Code (`mcp__unreal-mcp__<Toolset>_<Tool>`) invece di un generico `call_tool`; gli script sono asincroni (`async def run()` con `await execute_tool(...)`); i nomi degli argomenti sono camelCase e il filtro di `FindAssets` è nidificato. Le protezioni del kit, la console e le ricette leggono sia la vecchia che la nuova forma, e una tabella fornita (`mcp-names-43.json`) unisce i vecchi nomi degli strumenti ai nuovi, così una ricetta o una prova non vanno perse quando uno strumento viene solo rinominato. UEFN è anche il contenitore di altri strumenti di Unreal Editor (MetaSound, Niagara, PCG, Sequencer, MetaHuman e altri): appaiono come set di strumenti dello stesso server e sono coperti come il resto.

**Viene notato un aggiornamento silenzioso.** Il server 43.00 non riporta alcuna versione, quindi il kit confronta un'impronta digitale dell'intero catalogo e trova ridenominazioni (stessa descrizione, o lo stesso nome con maiuscole/minuscole diverse o trattini bassi), nuovi strumenti con la loro data di prima apparizione, strumenti riformulati e strumenti rimossi, anche tra due versioni di UEFN. Un controllo rapido dell'elenco degli strumenti viene eseguito al massimo ogni dieci minuti; la mappa completa e i test solo quando l'impronta digitale è cambiata.

**Devo testare di nuovo tutto dopo una ridenominazione?** No. Uno strumento solo rinominato, con stessa descrizione e stessi nomi di argomento, mantiene la sua prova. Una ricetta risulta **does not work** solo quando è sparito un argomento che invia, o il suo strumento.

**Strumenti che bloccano l'editor.** Uno strumento che ha chiuso la connessione o ha mandato in crash l'editor finisce in una lista di esclusione (`mcp-avoid.json`, più un elenco che la mappa impara sul tuo computer). La protezione lo rifiuta, i test sicuri lo saltano e solo tu puoi rimuoverlo dopo averlo provato in un progetto usa e getta. Anche gli strumenti che attendono un tuo intervento nella viewport (come il disegno della spline PCG) sono nell'elenco. `tests/test_guard_names.py` controlla, offline rispetto alla mappa salvata, che ogni nome di strumento nell'elenco di esclusione, nei suggerimenti di rifiuto e nelle ricette esista ancora; un nome che non c'è più viene eliminato dai file di protezione, o elencato con un motivo in `guard-names-allowlist.json`. `kit_doctor` mostra il risultato in una riga.

**Gli argomenti obbligatori provengono dal server (1.124.86).** Prima di una chiamata, il kit controlla gli argomenti che lo schema di input del server contrassegna come obbligatori, per i nomi degli strumenti correnti (UEFN 6.0.0: 1676 strumenti, 1427 con argomenti obbligatori; `python tools/build_required_args.py <schemas.json>` ricostruisce la tabella). Uno mancante viene rifiutato con una riga che dice cosa aggiungere. Uno strumento di cui il kit non conosce lo schema viene lasciato passare e annotato una volta al giorno in `Claude/logs/mcp-preflight-ledger.jsonl`. Anche la lista di esclusione ha i nomi della 6.0.0: dove il vecchio strumento non esiste più, i suoi strumenti 6.0.0 più vicini vengono bloccati finché non li provi in un progetto usa e getta.

**Un agente per area.** Dieci agenti possiedono ciascuno una parte del set di strumenti (letture dell'editor, del livello e PCG, asset, dispositivi, entità di Scene Graph, Verse e sessioni, UI, effetti e audio, profilazione, Sequencer), così due di loro non scrivono sull'editor contemporaneamente. `python Claude/hooks/mcp_owner.py Toolset/Tool` dice chi possiede uno strumento; uno strumento che Epic aggiungerà domani appartiene alla sessione principale finché una regola non ne nomina il proprietario.

**Le competenze proprie di Epic.** Il server elenca circa trenta competenze proprie. Il kit non le copia: `uefn-epic-skills` dice quando leggerne una per prima e cosa aggiunge il kit (cosa decidere e provare).

## Trappole note di UEFN 43.00

- Una sequenza di livello creata tramite MCP non viene salvata da sola; un riavvio dell'editor la perde. Salvala, o ricostruiscila.
- Alcuni strumenti bloccano l'editor quando chiamati con argomenti inventati, e gli argomenti di esempio di una mappa sono inventati. Chiama uno strumento con quelli reali, da una lettura, o su un elemento creato per esso.
- Le posizioni sono mostrate in LUF ma gli strumenti prendono gli XYZ del motore.
- Il filtro di classe del progetto rifiuta alcune classi (un semplice static mesh actor, per esempio); usa un attore semplice con un componente.
- Un preset o un costruttore che legge un asset fuori dal progetto viene rifiutato dalla protezione del laboratorio: copia prima l'asset nel laboratorio.
- Le funzionalità sperimentali (la pipeline di salute e danno, gli NPC modello, `timer`, `playable`, Gaussian splat) creano un'isola che non può essere pubblicata.

## Trappole note di UEFN 42.20

Queste sono scritte anche nelle competenze, così gli agenti le evitano.

- **Lettori di mesh statiche che mandano in crash l'editor:** `get_lod_count`, `get_number_verts`, `get_num_triangles`, `get_num_sections` e `agg_geom.export_text()`. Non chiamarli.
- **Schema di input dinamico:** `GetDynamicInputSchema` ha mandato in crash l'editor una volta su un input che non era dinamico. Usalo solo su un input dinamico verificato.
- **Componenti UI:** `AddUIComponent` accetta solo le classi consentite dal progetto; qualsiasi altra classe risponde "is not permitted in this project".
- **"Overwrite Existing Object":** creare un asset con un nome già esistente apre una finestra che attende un clic e blocca l'MCP. Scegli un nuovo nome, o controlla prima che non esista.
- **Strumenti contrassegnati come `[experimental]`:** chiedi al proprietario prima di usarli; la mappa li mostra come "ask the owner first".
- **Editor in background:** alcune chiamate attendono finché la finestra di UEFN non è in primo piano. Se una chiamata si blocca, segnalalo invece di riprovare in un ciclo.
- **Revision Control disconnesso:** `StartSession` fallisce con "Validation failed" e l'MCP può bloccarsi. Riconnettilo prima.
- **Una chiamata che cambia qualcosa e va in timeout:** potrebbe aver funzionato. L'agente legge lo stato dell'editor prima di qualsiasi nuovo tentativo, così non crea un secondo dispositivo, entità, file o sessione.
- **`save_assets` senza un elenco di asset** salverebbe ogni asset non salvato del progetto. La protezione del kit la rifiuta; l'agente nomina gli asset che ha modificato.
- **Numeri delle mesh senza il crash:** leggi il tag dell'asset-registry `Triangles`, `static_materials`, il riquadro di delimitazione o le impostazioni di Nanite invece dei lettori che mandano in crash.
- **Altre chiamate che mandano in crash l'editor:** il comando della console `EDIT COPY` senza contesto del mondo, e l'apertura di un editor di asset da Python.
- **Chiamate che necessitano di un pannello:** una chiamata come `SelectAssets` può andare in timeout quando il pannello di cui ha bisogno (il Content Browser) non è aperto o non è pronto. Altri strumenti incolpano l'impostazione 'Use Less CPU when in Background'; nel nostro test la chiamata ha risposto in 1.4 s con un'altra app in primo piano, quindi controlla prima il pannello.
- **Rotazioni:** passa un rotatore per nome (roll, pitch, yaw), mai per posizione; l'ordine (roll, pitch, yaw) ruota un attore nella direzione sbagliata.
- **UEFN 42.40 pone due nuove domande** che bloccano l'editor finché non rispondi: una richiesta di fiducia quando si apre un progetto e un avviso per abilitare Python Editor Scripting.

## Scoperta e batteria di test (R17)

Il kit non mappa solo gli strumenti; li prova. La prima mappa completa del server live conteneva **807 strumenti in 24 set di strumenti**, e una seconda mappa successiva ha trovato gli stessi 807 strumenti, quindi quel giorno non c'era nulla da riparare.

- **Batteria di sola lettura.** Tutti i 358 strumenti di sola lettura sono stati chiamati una volta con argomenti vuoti: 69 hanno risposto, 253 hanno richiesto argomenti, 10 hanno fallito senza una sequenza aperta o una sessione, 20 sono stati saltati apposta e 6 non erano nell'elenco live. Il controllo che esegue le 30 chiamate standard del kit ha dato lo stesso risultato prima e dopo (21 su 30 superati).
- **Gli script salvano la lettura.** Lo stesso lavoro svolto come 5 script invece di 52 chiamate dirette ha restituito 9.658 caratteri invece di 185.086 (-94,8%).
- **Le ricette si riparano da sole.** Quando uno strumento cambia il nome di un argomento, lo strumento di riparazione mappa la vecchia ricetta sul nuovo nome, mette in coda un nuovo controllo live, e contrassegna una ricetta che non può essere salvata come non funzionante in modo che non venga mai più inviata. Sulle ricette reali questo non è ancora stato eseguito: non misurato.
- **Non ancora testato.** I 411 strumenti di scrittura (hanno bisogno di un livello di prova e asset di test) e i 253 strumenti che hanno bisogno di argomenti reali. I 38 strumenti pericolosi rimangono intoccati. L'elenco con il motivo per ciascuno è in `docs/R17-REPORT.md` e `docs/MCP-OPEN-TESTS.md`.
## The gateway form (MCP-1A)

Alcune build di UEFN mostrano solo quattro strumenti (`call_tool`, `describe_tools`, `describe_toolsets`, `list_toolsets`) e mantengono gli strumenti reali nei toolset: sono stati misurati 109 toolset e 1676 strumenti. La mappa li legge con `list_toolsets` e `describe_toolsets` (plurale, un elenco di nomi, 12 per richiesta) e salva ogni strumento con il suo nome di toolset e il nome dello strumento separatamente, perché `call_tool` richiede `toolset_name` e `tool_name` separatamente e risponde "not found" per un nome preceduto dal suo toolset. Vengono effettuate solo operazioni di lettura.

Lettura, scrittura ed esecuzione provengono dall'`accessMode` del server; il nome dello strumento viene utilizzato solo quando il server non ne fornisce alcuno. Se il nome e il server non concordano, lo strumento viene conteggiato come scrittura e il kit non lo chiama mai. `python Claude/hooks/mcp_map.py --contrasts` elenca quegli strumenti (toolset, strumento, cosa dice il nome, cosa dice il server) in `Claude/logs/mcp-access-contrasts.md`. La scheda degli strumenti dell'Editor mostra lettura, scrittura ed esecuzione separatamente.

## Ricette e gateway (MCP-1B)

`python Claude/hooks/recipes_map.py --report` controlla ogni ricetta sulla mappa salvata senza eseguire nulla: strumento presente, accessMode dichiarato, nomi degli argomenti invariati. Una ricetta il cui strumento ha cambiato solo toolset è *rinominata*; una che non corrisponde più è elencata in `Claude/logs/recipes-to-replay.md` e risulta **does not work**. `--apply` prima copia ricette e registro delle chiamate provate in `Claude/logs/recipes-backup-<time>/`, poi rinomina quelle rinominate. Non segna mai una ricetta come provata. Se uno schema non si legge, non scrive nulla. Il kit esegue `--apply` anche da solo quando l'elenco degli strumenti cambia, nell'aggiornamento in background all'avvio della sessione.
