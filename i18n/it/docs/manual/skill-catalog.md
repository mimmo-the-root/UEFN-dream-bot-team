<!-- i18n: lang=it source=docs/manual/skill-catalog.md reviewed=no srcsha=9ed598475138 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; Portugu&#234;s (BR) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; Deutsch &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; &#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081; &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md)
<!-- /langs -->

<p><em>Traduzione automatica: correzioni benvenute. Testo di riferimento in inglese: <a href="../../../docs/manual/skill-catalog.md">docs/manual/skill-catalog.md</a>.</em></p>

# Catalogo delle skill

Le skill sono piccole cartelle di conoscenza che Claude legge solo quando il compito lo richiede. Ognuna ha una breve descrizione (così Claude sa quando è pertinente senza caricarla), un corpo denso e una cartella `references/` per i dettagli, caricata su richiesta. Così le tue sessioni restano economiche. Per le skill che imparano dalle tue mappe, leggi [Skill e lezioni](ch:skills-and-lessons).

## Costruire la mappa

| Skill | Cosa ti dà |
|---|---|
| `verse-patterns` | Idiomi Verse riutilizzabili: macchine a stati, autorità multiplayer, log centralizzato e timer, pool di oggetti, avanzamento dei round. Il coder legge il file corrispondente prima di scrivere da zero un pattern comune. |
| `uefn-device-gotchas` | Stranezze di singoli tipi di device: dimensione e orientamento di DemoDisplay, tempistiche di Elimination Manager e Item Granter, posizionamento di Storm Controller e Player Spawner. |
| `uefn-lessons` | Errori di Verse, UEFN e MCP visti in tutti i tuoi progetti. Si legge prima di scrivere o correggere Verse, e si amplia quando si trova qualcosa di non ovvio. |
| `mcp-tool-contracts` | Una tabella di "cosa voglio fare tramite il server MCP" e "lo strumento esatto che funziona per farlo". Coder, QA e agenti di bootstrap la usano tutti invece di descrivere ciascuno il controllo con parole proprie. |
| `performance-uefn-checklist` | La breve checklist che il bootstrap esegue nella sua revisione statica e che il QA usa quando controlla il frame rate. |
| `brand-collections-uefn` | Riconosce su quale collezione ufficiale di Fortnite (TMNT, LEGO, Fall Guys e altre) è costruito un progetto, e come registrare i marcatori per una nuova. |
| `game-ui-designer` | Una guida di stile per le schermate di gioco come negozi, missioni o teletrasporti. È ancora una bozza che cresce man mano che aggiungi esempi di riferimento. |
| `ui-motion-decisions` | Decide se un momento dell'interfaccia di gioco deve animarsi, poi fissa scopo, frequenza, proprietà, curva e durata prima che venga costruito qualsiasi movimento. |
| `motion-review` | Esamina il movimento dell'interfaccia esistente e restituisce risultati in ordine di priorità, correzioni concrete e un verdetto BLOCK, APPROVE WITH CHANGES o APPROVE. |
| `motion-performance` | Diagnostica il movimento UI di UEFN a scatti indicando la causa, la correzione più piccola e la misura che lo dimostra sull'hardware di riferimento. |
| `motion-audit-plan` | Controlla il movimento UI in un progetto UEFN e scrive piani di correzione con priorità, autonomi, senza toccare i file sorgente. |
| `ui-stress-test` | Inserisce dati realistici nel caso peggiore in una schermata UEFN, espone un interruttore demo/peggiore solo per lo sviluppo e segnala cosa si rompe prima di correggerlo. |
| `motion-vocabulary` | Trasforma una descrizione vaga di un effetto di movimento nel termine preciso, nelle alternative vicine e nella probabile superficie di implementazione in UEFN. |
| `verse-ui-kit` | Come costruire e collegare le schermate con il Verse UI Kit gratuito di Epic: focus, gamepad, Indietro, eventi di clic condivisi, e cosa fare quando Epic aggiorna la sua guida. È ancora una bozza. |
| `console-ui` | Come costruire o modificare una pagina della console con i colori e i pezzi condivisi del kit, così ogni pagina ha lo stesso aspetto e lo stesso ritmo. `Claude/hooks/ui_lint.py` la controlla. |
| `dream-illustration` | Lo stile dei disegni a mano del README, del manifesto e della filosofia, con lo script che li disegna, così le nuove immagini combaciano con le vecchie. |
| `project-scoring` | Come la pagina Score della console misura il progetto rispetto al suo piano: cosa conta ogni criterio, come i task sono collegati ai criteri e come un nuovo criterio viene proposto e approvato. |
| `fab-product` | Prepara un prodotto Fab: controlla il pacchetto con le regole di Epic, crea i testi Documentation e FabListing a partire dal codice, e scrive uno zip pulito. |
| `economy-sim` | Pianifica con i numeri un'economia tycoon o arena: quanto dura ogni traguardo, quale generatore non vale mai la pena di comprare. Solo aritmetica, non serve l'editor. |
| `genre` | Le tue skill di genere, compilate dalle tue mappe reali. Vedi [Skill e lezioni](ch:skills-and-lessons). |
| `uefn-disciplines` | Un indice: indichi un concetto (feedback, layout, camera, nemici, ondate, negozio, quest) o un genere e dice quale skill o ricetta leggere. |
| `game-feel-uefn` | Feedback a più strati con suono, effetti e testo a schermo, in proporzione a quanto è importante ogni evento. |
| `uefn-pcg` | Dispone oggetti di scena, alberi e rocce su un'area con un grafo PCG creato tramite l'MCP: l'ordine, la trappola del posizionamento, cosa chiedere al proprietario. |
| `uefn-profiling` | Misura le prestazioni tramite l'MCP: metriche e hotspot dello Spatial Profiler, tracce di Insights e snapshot di memoria, e cosa segnalare. |
| `uefn-asset-budget` | Il controllo per un oggetto di scena generato o importato: fascia di triangoli, un solo materiale, collisione semplice, dimensione delle texture, scala in centimetri, un test nell'editor e una registrazione. |
| `uefn-quests` | Quest personalizzate con la Verse Progression API che UEFN 43.00 ti permette di pubblicare: componenti, flusso di lavoro, errori di compilazione e relative correzioni, un esempio minimo. |
| `uefn-version-upgrade` | La routine per ogni nuova release di UEFN (circa ogni 15 giorni): confronta la API di Verse e gli strumenti, aggiorna i pochi punti del kit che contengono dati di versione, e controlla un progetto prima di pubblicarlo. Note per release, prima 43.00. |
| `uefn-epic-skills` | Quando leggere le skill dell'editor di Epic fornite dall'MCP (PCG, Sequencer, MetaSound, illuminazione, media generati) e quale skill prevale quando si applicano sia quella di Epic sia quella del kit. |
| `level-design-uefn` | Prima il blockout, dimensioni misurate con il personaggio reale, un ritmo di tensione e riposo, cancelli che insegnano prima di mettere alla prova, nessun vicolo cieco. |
| `camera-audio-uefn` | Quando cambiare la camera e come restituirla, e un mix audio che resti leggibile. |
| `game-ai-uefn` | Ruoli, numeri e pressione per nemici e creature, e come tenere veloce la mappa. |

## Tenere basso l'uso dei token

| Skill | Cosa ti dà |
|---|---|
| `token-aware-coding` | Abitudini per ogni agente: ricerca mirata invece di leggere un intero file, riferimenti precisi ai file, niente rilettura di ciò che è già nel contesto. |
| `docs-librarian` | Regola in un solo passaggio per le modifiche alla documentazione: classifica cosa è cambiato, aggiorna ogni file toccato (console, manuale, CHANGELOG, testi di release), ricostruisce e controlla una volta, poi riferisce in cinque righe. |
| `second-brain-query` | Regole per chiedere al second brain in modo mirato, così la risposta resta breve, e i suoi controlli gratuiti (`status`, `done`, `quotes`, `links`, `hot`) che non consumano token. |
| `discover-retention` | I dati sui segnali che usa Discover (bounce rate, QPTR e altri) più un registro delle idee di retention provate e di cosa è successo. |

## Far crescere la mappa

Queste otto skill riguardano ciò che succede una volta che la mappa esiste: essere trovata, cliccata, giocata più a lungo e visitata di nuovo. Non serve che tu ne conosca i nomi. Parla con **growth-manager** con parole semplici (*aiutami a pianificare il lancio*, *perché il mio CTR è basso*, *scrivi una miniatura per questa mappa*) e sceglie una skill o ne concatena più d'una in un ordine sensato. Puoi anche nominare tu una skill: *usa la skill fortnite-thumbnail-pro per questo*.

| Skill | Quando si usa |
|---|---|
| `fortnite-analytics-coach` | Incolli i numeri del Creator Portal (CTR, tempo di gioco, retention del giorno 1 e del giorno 7, CCU) o chiedi una lettura delle prestazioni. Restituisce un piano con priorità. |
| `fortnite-competitor-analyzer` | Chiedi cosa funziona nel tuo genere. Studia le mappe più in vista dai tracker pubblici e trova dove puoi distinguerti. |
| `fortnite-marketing-launch` | Stai per lanciare, o vuoi spingere una mappa già online. Un piano di pre-lancio, lancio e post-lancio con un calendario dei contenuti. |
| `fortnite-retention-gamedesign` | I giocatori se ne vanno troppo presto. Correzioni a livello di design per onboarding, ciclo di gioco principale, progressione e ritmo. |
| `fortnite-social-trailer` | Script di trailer, hook per video brevi e didascalie costruiti attorno a un primo secondo efficace. |
| `fortnite-thumbnail-pro` | Concept di miniature e prompt di generazione che rispettano le regole di Epic (1920x1080, niente clickbait). |
| `fortnite-title-description` | L'intero pacchetto di pubblicazione: titolo, descrizione, genere, quattro tag e tre righe su come giocare, con i conteggi dei caratteri controllati, più un testo per il blog della community. |
| `fortnite-update-writer` | Note di patch, versioni brevi per Discord e annunci che fanno venire voglia ai giocatori di tornare. |
| `fortnite-growth-lessons` | Il registro condiviso di ciò che ha davvero funzionato o non ha funzionato nel lavoro di crescita. Si legge prima degli otto sopra, e si amplia quando si conosce un risultato reale. |

> **Nota** `growth-manager` non tocca Verse né i device e non scrive mai `STATUS.md`, `ROADMAP.md` o `BUGS.md`.

## Skill dell'MCP di UEFN

Quattordici skill costruite sui 388 strumenti dell'MCP di Epic, testate in un progetto lab. Il dettaglio per area, le ricette (ognuna con stato `verified` o `unverified`) e il rapporto di copertura stanno nei riferimenti di `mcp-tool-contracts`.

| Skill | Cosa ti dà |
|---|---|
| `uefn-mcp-lab-guard` | Come un agente prova in sicurezza gli strumenti MCP nel progetto lab: forma dei percorsi GUID, cosa rifiuta la guardia e perché, senza mai aggirare un rifiuto. |
| `uefn-validation-failure-diagnosis` | Cosa fare quando `StartSession` fallisce con `Validation failed` (per esempio un attore TargetPoint dimenticato) e come leggere il log di validazione. |
| `uefn-create-use-remove-one-script` | Crea, usa e rimuove un oggetto di test in UNA sola chiamata di script, così un fallimento non lascia mai disordine nel livello. |
| `uefn-mcp-heavy-calls` | Limiti di costo per letture e scritture MCP pesanti: quali chiamate sono lente o grandi, e come raggrupparle o filtrarle. Le peggiori due sono rifiutate anche da un hook. |
| `uefn-ui-widgets` | Widget Blueprint tramite l'MCP: albero dei widget, testo, campi Verse, collegamenti MVVM, animazioni. |
| `uefn-assets-data` | Crea, trova, copia, sposta ed elimina asset e tabelle di dati tramite l'MCP. |
| `uefn-editor-logs` | Leggi solo le NUOVE righe di log dell'editor dopo un'azione; filtri del log e limiti del log dei client. |
| `uefn-level-devices` | Posiziona e modifica attori e device, tag, cartelle, collegamenti di eventi, entità e proprietà dei device. |
| `uefn-editor-dispatch` | Un'unica porta controllata per le scritture nell'editor: controlla l'island, indica la risorsa toccata, mette in sequenza i conflitti, rilegge. |
| `uefn-plan-verify` | Piccole foglie di task con un controllo Done.when scritto, poi Diagnose, Fix, Verify con prove indipendenti. |
| `uefn-private-publish` | Carica una build privata dell'island, conserva il codice di accesso e verificala su un client prima di dire che è pubblicabile. |
| `uefn-safe-verification` | Verifica una build o uno script in uno stato usa e getta; rileggi il risultato e non lascia traccia nel progetto del proprietario. |
| `uefn-agent-discipline` | Regole di efficienza e di prova: letture in blocco, una sola ricerca, resta nella tua corsia, usa prima gli strumenti mappati, dimostra il risultato. |
| `uefn-verse-build` | Leggi, scrivi, compila e correggi Verse tramite l'MCP: la scrittura, BuildAll, la lettura degli errori, il ciclo di correzione. |
| `uefn-session-regression` | Test rapido di gioco nell'editor: StartSession, prontezza di StartGame, verdetto dal log, StopGame, StopSession. |
| `uefn-scripting-batch` | Esegui cinque o più chiamate MCP in un unico script lato server, e le trappole (nessun rollback, la guardia non vede dentro gli script). |
| `uefn-materials` | Materiali e istanze di materiale: crea, parametri, genitore, flag di utilizzo. |
| `uefn-vfx-niagara` | Sistemi ed emettitori Niagara: crea, aggiungi e imposta moduli, leggi e ripristina. |
| `uefn-physics-mesh` | Mesh statiche e scheletriche, asset di fisica e texture tramite l'MCP, con gli strumenti noti per essere rifiutati o soggetti a crash. |
| `scenegraph` | Entità, componenti ed Entity Prefab di Scene Graph da Verse: generazione, query, concessioni di inventario, camere e rilettura sotto l'autorità del server. |
| `virtualpointer` | Input del puntatore multipiattaforma: TouchMapping, PointerSelect/PointerZoom, gesti di tap e swipe, deproiezione sullo schermo e tracce nel mondo. |
| `localization` | Localizzazione del progetto, esportazione PO, traduzione automatica e manuale rivista, asset L10N e testi Verse o UMG localizzabili. |
| `animation` | Importa, reindirizza, bake e riproduce animazioni scheletriche: Mixamo/FBX, IK Rig, AnimSequence, device Animated Mesh e controller di animazione del giocatore. |
| `playtester` | Brevi playtest osservati con script a passi, prove per ogni passo e tester simultanei per giudicare cosa vedono e fanno davvero i giocatori. |
| `asset-authoring` | Percorso integrato di creazione 3D: modella, scolpisci, UV, PBR, rig e QA di un asset, poi controllalo rispetto al budget UEFN ed esporta. |
| `blender` | Blender tramite MCP: ispeziona la scena, esegui modifiche bpy, pulisci UV, materiali e collisioni, esporta con assi e scala espliciti per UEFN. |
| `asset-optimization` | Controllo del budget prima dell'importazione: triangoli, un solo materiale, collisione semplice, dimensione delle texture, scala in centimetri, LOD e un verdetto dell'editor. |
| `unreal-export` | Esportazione da Blender a UEFN: nomi delle collisioni UCX, trasformazioni applicate, socket e ossa stabili, LOD, slot dei materiali e controlli dopo l'importazione. |
| `islandsettings` | Impostazione del nucleo di sessione: MaxPlayers, classe iniziale, squadre e regole di spawn, con un Player Spawn Pad per slot e un controllo di lobby piena. |
| `metahuman` | Pipeline MetaHuman per UEFN: Creator, Mesh to MetaHuman, esportazione UEFN, collegamento di NPC Spawner, animazione di viso/corpo e budget del groom. |
| `tester` | Test ripetibili di UEFN: simulazione del grafo dei device, asserzioni del harness Verse e sonde di sessione con pulizia e verdetti registrati. |
| `game-design-review` | Triage del design interdisciplinare: trasforma feedback piatti, lenti o ingiusti in tre correzioni con priorità, con le skill del proprietario e le prove. |
| `balance-check` | Trova opzioni troppo potenti, progressioni rotte e strategie dominanti, poi restituisce correzioni con un solo parametro e controlli ripetibili. |
| `art-bible` | Contratto visivo di una pagina per un island: lettura del gameplay, linguaggio delle forme, palette, superfici, tono dell'interfaccia e criteri di accettazione. |
| `asset-audit` | Inventario degli asset a livello di progetto: deriva dei nomi, duplicati, orfani, riferimenti mancanti e un piano di pulizia ordinato e verificabile. |
| `content-audit` | Tabella dei divari tra design e island: funzioni promesse e consegnate, parziali, segnaposto o non documentate, in ordine di impatto sui giocatori. |
| `playtest-report` | Prove strutturate di un playtest: risultato per passo, gravità, sistema, una correzione e un passo di prova per la prossima esecuzione. |
| `soak-test` | Protocollo di sessione lunga di UEFN per perdite di memoria, calo degli FPS, bug di spawn ripetuto, giocatori che entrano tardi e stanchezza del ciclo. |
| `security-audit` | Revisione dei percorsi di abuso per ricompense, inventari e stato nascosto: fiducia nel client, trigger ripetuti, autorità e correzioni di validazione. |
| `vertical-slice` | L'island giocabile completo più piccolo: un ciclo, un'area, un incontro, una ricompensa e un verdetto chiaro procedi/correggi/fermati. |
| `review-all-gdds` | Matrice dei conflitti tra documenti: regole in contrasto, strategie dominanti, lacune di dipendenza e deriva dei pilastri, con le decisioni del proprietario. |
| `prototype` | Il test più economico e usa e getta di un'ipotesi di design, con un segnale scritto in anticipo e un verdetto PROCEED / PIVOT / KILL. |
| `uefn-editor-automation` | Mappa sicura dell'automazione Python installata per l'editor: modifiche in blocco, stato del livello, arene, ponte Verse e stranezze, con prima l'MCP ufficiale. |

## Revisione del design, test, arte e movimento

| Skill | Cosa ti dà |
|---|---|
| `art-bible` | Definisce le regole visive per un island UEFN o Fortnite prima della produzione degli asset: silhouette, palette, linguaggio delle forme, trattamento delle superfici, tono dell'interfaccia e criteri di accettazione. |
| `asset-audit` | Controlla l'inventario degli asset di un progetto UEFN per deriva dei nomi, contenuti duplicati o orfani, riferimenti mancanti, cartelle sbagliate e dipendenze rotte. |
| `asset-authoring` | Crea e consegna asset 3D con un motore di creazione integrato basato su Blender: hard-surface, scultura, retopo, UV, PBR, rig, animazione, QA ed esportazione verso UEFN, UE, Unity, Godot, Roblox o stampa. |
| `asset-optimization` | Controlla un oggetto di scena o un materiale rispetto al budget UEFN prima dell'importazione: fascia di triangoli, un solo materiale, collisione semplice, dimensione delle texture, scala in centimetri, LOD e un test nell'editor. |
| `balance-check` | Trova errori di bilanciamento in un gioco UEFN o Fortnite — opzioni troppo potenti o inutili, progressioni rotte, strategie dominanti e ricompense ingiuste — e restituisce un breve elenco ordinato di correzioni con un controllo ripetibile. |
| `blender` | Guida Blender tramite MCP per il lavoro sugli asset UEFN: ispeziona la scena, esegue operazioni bpy, importa ed esporta FBX o glTF, imposta materiali, UV e collisioni, e indirizza le molte sotto-skill artistiche che dipendono da una scena Blender pulita. |
| `content-audit` | Confronta ciò che un documento di game design promette con ciò che un progetto UEFN contiene davvero, trovando modalità, livelli, personaggi, oggetti o meccaniche annunciati che mancano o sono solo in parte costruiti. |
| `game-design-review` | Esegue una revisione interdisciplinare di un'idea di gioco UEFN o Fortnite, di un prototipo o di un documento di design, e trasforma feedback vaghi come piatto, lento o ingiusto in un breve elenco di correzioni con priorità. |
| `islandsettings` | Imposta il nucleo di sessione dell'island UEFN: MaxPlayers, classe iniziale, squadre e regole di spawn, con l'abbinamento rigido di un Player Spawn Pad per slot di giocatore. |
| `localization` | Localizza gli island UEFN: impostazioni del progetto, file PO di Export Localization, traduzione automatica e manuale, cartelle degli asset L10N e testi Verse o UMG che si possono davvero tradurre. |
| `metahuman` | Crea e assembla personaggi MetaHuman per UEFN: MetaHuman Creator, Mesh to MetaHuman, esportazione UEFN, collegamento di NPC Spawner, animazione di viso e corpo, e prestazioni del groom. |
| `motion-audit-plan` | Controlla tutto il movimento UI di un progetto UEFN e scrive piani di correzione con priorità e autonomi, senza modificare i file sorgente. |
| `motion-performance` | Diagnostica il movimento UI a scatti o che fa cadere i frame in UEFN e restituisce la causa indicata, una correzione limitata e la misura che lo dimostra. |
| `motion-review` | Esamina il movimento UI esistente nei progetti UEFN e restituisce risultati in ordine di priorità, correzioni concrete e un verdetto chiaro. |
| `motion-vocabulary` | Trasforma una descrizione vaga di un effetto di movimento nel termine preciso e nelle alternative vicine, poi lo associa a una superficie di implementazione UEFN. |
| `playtest-report` | Trasforma appunti grezzi di playtest, registrazioni o osservazioni in un rapporto UEFN strutturato con prove per passo, gravità, principio coinvolto, correzione concreta e un passo di prova per la prossima esecuzione. |
| `playtester` | Esegue playtest reali e osservabili con uno o più tester: un breve script a passi, un'azione circa ogni secondo, e reazioni registrate dalle build di Fortnite, UEFN, UE o Godot. |
| `prototype` | Mette alla prova un'idea di gioco con la build usa e getta più economica in grado di rispondere a una domanda di design, poi restituisce un verdetto esplicito PROCEED, PIVOT o KILL. |
| `review-all-gdds` | Incrocia più documenti di design UEFN per contraddizioni, regole in conflitto, strategie dominanti, lacune di dipendenza e deriva dai pilastri portanti dell'island. |
| `scenegraph` | Crea e collega entità, componenti ed Entity Prefab di UEFN Scene Graph da Verse, con rilettura e controlli di autorità. |
| `security-audit` | Esamina un island UEFN per cheat, fiducia lato client, percorsi di exploit, manipolazione di salvataggi o punteggi e fughe di informazioni tra giocatori, con correzioni di autorità del server. |
| `soak-test` | Esegue una sessione UEFN più lunga per trovare guasti che un test rapido non vede: crescita della memoria, calo degli FPS, bug di spawn ripetuto, stanchezza nel ciclo e casi limite a fine sessione. |
| `tester` | Esegue la suite di test di UEFN: simulazione del grafo dei device, asserzioni del harness Verse e sonde di sessione che verificano device e logica senza un playtest manuale. |
| `uefn-editor-automation` | Mappa un pacchetto di automazione Python installato per UEFN verso compiti sicuri di creazione del gioco — stato del livello, arene procedurali, organizzazione degli asset, un ponte Verse e stranezze documentate dell'editor — mantenendo prima l'MCP ufficiale di Epic. |
| `ui-motion-decisions` | Decide se un momento dell'interfaccia di gioco debba animarsi, poi fissa scopo, frequenza, proprietà, curva e durata per le schermate UEFN. |
| `ui-stress-test` | Mette sotto stress le schermate dell'interfaccia UEFN con dati realistici nel caso peggiore e segnala ogni rottura prima di correggere qualsiasi cosa. |
| `unreal-export` | Esporta asset da Blender verso Unreal e UEFN con i dettagli di compatibilità che contano: nomi delle collisioni UCX, LOD, socket, mesh scheletriche, slot dei materiali e un controllo dopo l'importazione. |
| `vertical-slice` | Costruisce la porzione giocabile completa più piccola di un island UEFN — ciclo principale, un'area, un incontro, interfaccia minima e una ricompensa — così il team può giudicare il gioco reale prima di espandere i contenuti. |
| `virtualpointer` | Aggiunge input del puntatore multipiattaforma a UEFN con Verse Enhanced Input: TouchMapping, PointerSelect, PointerZoom, gesti di swipe e tap, deproiezione sullo schermo e tracce nel mondo. |

## Dove stanno

Le skill a livello utente sono installate in `~/.claude/skills/<name>/`. Il kit non elimina le skill che hai aggiunto tu. Un progetto può sostituire un agente qualsiasi mettendo nella propria cartella `.claude/agents/` un agente con lo stesso nome; vince la versione del progetto, e solo lì.
