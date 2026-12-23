<!-- i18n: lang=it source=docs/manual/skill-catalog.md reviewed=no srcsha=9ed598475138 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traduzione automatica, correzioni benvenute. Testo inglese di origine (versione 1.124.139).</em></p>

# Catalogo delle skill

Le skill sono piccole cartelle di conoscenza che Claude legge solo quando il compito le richiede. Ognuna ha una breve descrizione (così Claude sa quando è pertinente senza caricarla), un corpo denso e una cartella `references/` per i dettagli che vengono caricati su richiesta. Questo mantiene le tue sessioni economiche. Per le skill che imparano dalle tue mappe, leggi [Skills and lessons](ch:skills-and-lessons).

## Costruire la mappa

| Skill | Cosa ti offre |
|---|---|
| `verse-patterns` | Idiomi Verse riutilizzabili: macchine a stati, autorità multiplayer, logging e timer centralizzati, pool di oggetti, progressione dei round. Il coder legge il file corrispondente prima di scrivere un pattern comune da zero. |
| `uefn-device-gotchas` | Particolarità dei singoli tipi di dispositivo: dimensioni e orientamento di DemoDisplay, tempistiche di Elimination Manager e Item Granter, posizionamento di Storm Controller e Player Spawner. |
| `uefn-lessons` | Errori in Verse, UEFN e MCP riscontrati in tutti i tuoi progetti. Da leggere prima di scrivere o eseguire il debug di Verse, e da espandere quando viene trovato qualcosa di non ovvio. |
| `mcp-tool-contracts` | Una tabella unica di "cosa voglio fare tramite il server MCP" e "lo strumento esatto che funziona per questo". Il coder, il QA e gli agenti di bootstrap la usano tutti invece di descrivere il controllo con parole proprie. |
| `performance-uefn-checklist` | La breve lista di controllo che il bootstrap esegue nella sua revisione statica e che il QA usa quando monitora il frame rate. |
| `brand-collections-uefn` | Riconosce su quale collezione ufficiale Fortnite (TMNT, LEGO, Fall Guys e altre) è costruito un progetto e come registrare i marker per una nuova. |
| `game-ui-designer` | Una guida di stile per schermate in-game come negozi, missioni o teletrasporti. Ancora una bozza che cresce man mano che aggiungi esempi di riferimento. |
| `ui-motion-decisions` | Decide se un momento dell'interfaccia in-game debba animarsi, quindi ne stabilisce lo scopo, la frequenza, le proprietà, la curva e la durata prima che venga costruito qualsiasi movimento. |
| `motion-review` | Revisiona il movimento dell'interfaccia esistente e restituisce risultati classificati, correzioni concrete e un verdetto di BLOCK, APPROVE WITH CHANGES o APPROVE. |
| `motion-performance` | Diagnostica i movimenti dell'interfaccia UEFN scattosi nominando la causa, la correzione più piccola e la misurazione che lo dimostra sull'hardware target. |
| `motion-audit-plan` | Controlla il movimento dell'interfaccia in un progetto UEFN e scrive piani di correzione prioritari e autonomi senza toccare i file sorgente. |
| `ui-stress-test` | Inserisce dati realistici "worst-case" in una schermata UEFN, espone uno switch demo/worst solo per dev e segnala cosa si rompe prima di correggerlo. |
| `motion-vocabulary` | Trasforma una descrizione vaga di un effetto di movimento nel termine preciso, alternative vicine e la probabile superficie di implementazione in UEFN. |
| `verse-ui-kit` | Come costruire e collegare schermate con il Verse UI Kit gratuito di Epic: focus, gamepad, Back, eventi click condivisi e cosa fare quando Epic aggiorna la sua guida. Ancora una bozza. |
| `console-ui` | Come costruire o modificare qualsiasi pagina della console dai colori e dai pezzi condivisi del kit, in modo che ogni pagina appaia e pulsi allo stesso modo. `Claude/hooks/ui_lint.py` lo controlla. |
| `dream-illustration` | Lo stile dei disegni a mano del README, del manifesto e della filosofia, con lo script che li disegna, così le nuove immagini corrispondono a quelle vecchie. |
| `project-scoring` | Come la pagina Score della console misura il progetto rispetto al suo piano: cosa conta ogni criterio, come i task sono collegati ai criteri e come viene proposto e approvato un nuovo criterio. |
| `fab-product` | Prepara un prodotto Fab: controlla il pacchetto rispetto alle regole di Epic, crea i testi Documentation e FabListing dal codice e scrive uno zip pulito. |
| `economy-sim` | Pianifica l'economia di un tycoon o di un'arena con i numeri: quanto tempo richiede ogni milestone, quale generatore non vale mai la pena acquistare. Pura aritmetica, nessun editor necessario. |
| `genre` | Le tue skill di genere, riempite dalle tue mappe reali. Vedi [Skills and lessons](ch:skills-and-lessons). |
| `uefn-disciplines` | Un indice: tu nomini un concetto (feedback, layout, camera, nemici, ondate, negozio, quest) o un genere e ti dice quale skill o ricetta leggere. |
| `game-feel-uefn` | Feedback a strati con suoni, effetti e testo su schermo, in proporzione all'importanza di ogni evento. |
| `uefn-pcg` | Disperdi oggetti, alberi e rocce su un'area con un grafo PCG creato tramite MCP: l'ordine, la trappola di posizionamento, cosa chiedere al proprietario. |
| `uefn-profiling` | Misura le prestazioni tramite MCP: metriche e hotspot dello Spatial Profiler, tracce Insights e snapshot di memoria, e cosa segnalare. |
| `uefn-asset-budget` | Il cancello per un oggetto generato o importato: banda dei triangoli, un materiale, collisione semplice, dimensione della texture, scala in centimetri, un test nell'editor e un record. |
| `uefn-quests` | Quest personalizzate con la Verse Progression API che UEFN 43.00 ti permette di pubblicare: pezzi, workflow, errori di compilazione e le loro correzioni, un esempio minimo. |
| `uefn-version-upgrade` | La routine per ogni nuova release UEFN (circa ogni 15 giorni): confronta la Verse API e gli strumenti, aggiorna i pochi punti del kit che contengono fatti di versione e controlla un progetto prima di una pubblicazione. Note per ogni release, prima la 43.00. |
| `uefn-epic-skills` | Quando leggere le skill dell'editor di Epic servite dall'MCP (PCG, Sequencer, MetaSound, illuminazione, media generati) e quale skill vince quando si applicano sia quella di Epic che quella del kit. |
| `level-design-uefn` | Blockout per primo, dimensioni misurate con il personaggio reale, un ritmo di tensione e riposo, cancelli che insegnano prima di testare, nessun vicolo cieco. |
| `camera-audio-uefn` | Quando cambiare la telecamera e come restituirla, e un mix audio che rimanga leggibile. |
| `game-ai-uefn` | Ruoli, conteggi e pressione per nemici e creature, e come mantenere la mappa veloce. |

## Mantenere basso l'uso dei token

| Skill | Cosa ti offre |
|---|---|
| `token-aware-coding` | Abitudini per qualsiasi agente: ricerca mirata invece di leggere un intero file, menzioni precise dei file, non rileggere ciò che è già nel contesto. |
| `docs-librarian` | Regola a passaggio singolo per le modifiche ai documenti: classifica ciò che è cambiato, aggiorna ogni file toccato (console, manuale, CHANGELOG, testi di rilascio), ricostruisci e controlla una volta, poi riporta in cinque righe. |
| `second-brain-query` | Regole per interrogare il secondo cervello in modo mirato, affinché una risposta rimanga breve, e i suoi controlli gratuiti (`status`, `done`, `quotes`, `links`, `hot`) che non costano token. |
| `discover-retention` | I fatti sui segnali usati da Discover (frequenza di rimbalzo, QPTR e altri) più un registro delle idee di fidelizzazione provate e cosa è successo. |

## Far crescere la mappa

Queste otto skill riguardano ciò che accade una volta che la mappa esiste: essere trovata, cliccata, giocata più a lungo e visitata di nuovo. Non hai bisogno di conoscere i loro nomi. Parla con **growth-manager** in parole povere (*aiutami a pianificare il lancio*, *perché il mio CTR è basso*, *scrivi una miniatura per questa mappa*) e lui sceglierà una skill o ne concatenarà diverse in un ordine sensato. Puoi anche nominare una skill tu stesso: *usa la skill fortnite-thumbnail-pro per questo*.

| Skill | Quando viene usata |
|---|---|
| `fortnite-analytics-coach` | Incolli i numeri del Creator Portal (CTR, tempo di gioco, ritenzione al giorno 1 e 7, CCU) o chiedi una lettura delle prestazioni. Restituisce un piano prioritario. |
| `fortnite-competitor-analyzer` | Chiedi cosa funziona nel tuo genere. Studia le migliori mappe dai tracker pubblici e trova dove puoi distinguerti. |
| `fortnite-marketing-launch` | Stai per lanciare, o vuoi spingere una mappa live. Un piano pre-lancio, lancio e post-lancio con un calendario dei contenuti. |
| `fortnite-retention-gamedesign` | I giocatori se ne vanno troppo presto. Correzioni a livello di design per l'onboarding, il loop principale, la progressione e il ritmo. |
| `fortnite-social-trailer` | Script di trailer, hook per video brevi e didascalie costruite attorno a un primo secondo forte. |
| `fortnite-thumbnail-pro` | Concetti di miniature e prompt di generazione che rispettano le regole di Epic (1920x1080, niente clickbait). |
| `fortnite-title-description` | L'intero pacchetto di pubblicazione: titolo, descrizione, genere, quattro tag e tre righe su come giocare, con conteggio dei caratteri controllato, più un testo per il blog della community. |
| `fortnite-update-writer` | Patch note, versioni brevi per Discord e annunci che fanno venire voglia ai giocatori di tornare. |
| `fortnite-growth-lessons` | Il registro condiviso di ciò che ha realmente funzionato o fallito nel lavoro di crescita. Da leggere prima delle otto precedenti, e da espandere quando si conosce un risultato reale. |

> **Nota** `growth-manager` non tocca Verse o i dispositivi e non scrive mai `STATUS.md`, `ROADMAP.md` o `BUGS.md`.
## Competenze MCP di UEFN

Quattordici competenze costruite a partire dai 388 strumenti dell'MCP di Epic, testate in un progetto di laboratorio. Dettagli per area, ricette (ognuna con uno stato `verified` o `unverified`) e il report di copertura risiedono nei riferimenti di `mcp-tool-contracts`.

| Competenza | Cosa ti offre |
|---|---|
| `uefn-mcp-lab-guard` | Come un agente prova gli strumenti MCP in sicurezza nel progetto di laboratorio: formato del percorso GUID, cosa rifiuta la guardia e perché, non aggirare mai un rifiuto. |
| `uefn-validation-failure-diagnosis` | Cosa fare quando `StartSession` fallisce con `Validation failed` (ad esempio un attore TargetPoint fuori posto) e come leggere il log di validazione. |
| `uefn-create-use-remove-one-script` | Crea, usa e rimuovi un oggetto di test in UNA chiamata di script, così un fallimento non lascia mai disordine nel livello. |
| `uefn-mcp-heavy-calls` | Limiti di costo per letture e scritture MCP pesanti: quali chiamate sono lente o grandi, e come raggrupparle o filtrarle. Le due peggiori sono anche rifiutate da un hook. |
| `uefn-ui-widgets` | Widget Blueprints tramite MCP: albero dei widget, testo, campi Verse, binding MVVM, animazioni. |
| `uefn-assets-data` | Crea, trova, copia, sposta ed elimina asset e tabelle dati tramite MCP. |
| `uefn-editor-logs` | Leggi solo le NUOVE righe di log dell'editor dopo un'azione; filtri di log e limiti dei client-log. |
| `uefn-level-devices` | Posiziona e modifica attori e dispositivi, tag, cartelle, binding di eventi, entità e proprietà dei dispositivi. |
| `uefn-editor-dispatch` | Un'unica porta controllata per le scritture dell'editor: controlla l'isola, dai un nome alla risorsa toccata, serializza i conflitti, leggi il risultato. |
| `uefn-plan-verify` | Piccoli compiti che partono con un controllo Done.when scritto, poi Diagnostica, Risolvi, Verifica con prove indipendenti. |
| `uefn-private-publish` | Carica una build di un'isola privata, conserva il codice di accesso e verificalo su un client prima di definirlo pubblicabile. |
| `uefn-safe-verification` | Verifica una build o uno script in uno stato usa e getta; leggi il risultato e non lasciare traccia nel progetto del proprietario. |
| `uefn-agent-discipline` | Regole di efficienza e prove: letture in batch, cerca una volta, resta nel tuo ambito, usa prima gli strumenti mappati, dimostra il risultato. |
| `uefn-verse-build` | Leggi, scrivi, compila e correggi Verse tramite MCP: scrittura, BuildAll, lettura errori, ciclo di correzione. |
| `uefn-session-regression` | Smoke test Play-in-editor: StartSession, prontezza di StartGame, verdetto del log, StopGame, StopSession. |
| `uefn-scripting-batch` | Esegui cinque o più chiamate MCP in uno script lato server, e le insidie (nessun rollback, la guardia è cieca all'interno degli script). |
| `uefn-materials` | Materiali e istanze di materiale: crea, parametri, genitore, flag di utilizzo. |
| `uefn-vfx-niagara` | Sistemi ed emettitori Niagara: crea, aggiungi e imposta moduli, leggi e ripristina. |
| `uefn-physics-mesh` | Mesh statiche e scheletriche, asset fisici e texture tramite MCP, con gli strumenti noti per essere rifiutati o inclini a crash. |
| `scenegraph` | Entità, componenti ed Entity Prefabs del Scene Graph da Verse: spawn, query, assegnazione inventario, telecamere e lettura sotto l'autorità del server. |
| `virtualpointer` | Input del puntatore cross-platform: TouchMapping, PointerSelect/PointerZoom, gesti di tap e swipe, de-proiezione dello schermo e tracce nel mondo. |
| `localization` | Localizzazione del progetto, esportazione PO, traduzione automatica e manuale revisionata, asset L10N e testo localizzabile Verse o UMG. |
| `animation` | Importa, ri-targetizza, esegui il bake e riproduci animazioni scheletriche: Mixamo/FBX, IK Rig, AnimSequence, dispositivo Animated Mesh e controller di animazione del giocatore. |
| `playtester` | Brevi playtest osservati con script di passaggi, prove per ogni passaggio e tester simultanei per giudicare ciò che i giocatori vedono e fanno realmente. |
| `asset-authoring` | Percorso di authoring 3D integrato: modella, scolpisci, UV, PBR, rigga e fai QA di un asset, poi controllalo rispetto al budget di UEFN ed esportalo. |
| `blender` | Blender via MCP: ispeziona la scena, esegui modifiche bpy, pulisci UV, materiali e collisioni, esporta con assi e scala espliciti per UEFN. |
| `asset-optimization` | Gate di budget pre-importazione: triangoli, un materiale, collisione semplice, dimensione texture, scala in centimetri, LOD e verdetto dell'editor. |
| `unreal-export` | Esportazione da Blender a UEFN: nomi delle collisioni UCX, trasformazioni applicate, socket e ossa stabili, LOD, slot materiale e controlli post-importazione. |
| `islandsettings` | Configurazione base della sessione: MaxPlayers, classe di partenza, squadre e regole di spawn, con un Player Spawn Pad per slot e un controllo dell'intera lobby. |
| `metahuman` | Pipeline MetaHuman per UEFN: Creator, Mesh to MetaHuman, esportazione UEFN, cablaggio NPC Spawner, animazione viso/corpo e budget groom. |
| `tester` | Test UEFN ripetibili: simulazione del grafo dei dispositivi, asserzioni dell'harness Verse e sonde di sessione con pulizia e verdetti registrati. |
| `game-design-review` | Triage di design interdisciplinare: trasforma feedback piatti, lenti o ingiusti in tre correzioni prioritarie con competenze del proprietario e prove. |
| `balance-check` | Trova opzioni troppo potenti, progressioni interrotte e strategie dominanti, poi restituisce correzioni a manopola singola con controlli ripetibili. |
| `art-bible` | Contratto visivo di una pagina per un'isola: lettura del gameplay, linguaggio delle forme, palette, superfici, tono dell'interfaccia utente e criteri di accettazione. |
| `asset-audit` | Inventario asset dell'intero progetto: deriva dei nomi, duplicati, orfani, riferimenti mancanti e un piano di pulizia classificato e revisionabile. |
| `content-audit` | Tabella del divario tra design e isola: funzionalità promesse vs consegnate, parziali, segnaposto o non documentate, classificate per impatto sul giocatore. |
| `playtest-report` | Prove di playtest strutturate: risultato per passaggio, gravità, sistema, una correzione e un passaggio di prova per l'esecuzione successiva. |
| `soak-test` | Protocollo UEFN per sessioni lunghe per perdite, decadimento FPS, bug di spawn ripetuti, partecipanti in ritardo e fatica da loop. |
| `security-audit` | Revisione dei percorsi di abuso per ricompense, inventari e stato nascosto: fiducia del client, trigger ripetuti, autorità e correzioni di validazione. |
| `vertical-slice` | Isola giocabile completa più piccola: un loop, un'area, un incontro, una ricompensa e un chiaro verdetto di procedere/correggere/fermare. |
| `review-all-gdds` | Matrice di conflitto tra documenti: regole opposte, strategie dominanti, lacune di dipendenza e deriva dei pilastri con decisioni del proprietario. |
| `prototype` | Test usa e getta più economico di un'ipotesi di design con un segnale pre-scritto e un verdetto PROCEED / PIVOT / KILL. |
| `uefn-editor-automation` | Mappa sicura dell'automazione Python dell'editor installata: modifiche di massa, integrità del livello, arene, bridge Verse e stranezze, con MCP ufficiale per primo. |
## Revisione del design, testing, arte e movimento

| Skill | Cosa ti offre |
|---|---|
| `art-bible` | Definisce le regole visive per un'isola UEFN o Fortnite prima della produzione degli asset: silhouette, palette, linguaggio delle forme, trattamento delle superfici, tono dell'UI e criteri di accettazione. |
| `asset-audit` | Controlla l'inventario degli asset di un progetto UEFN per individuare derive nei nomi, contenuti duplicati o orfani, riferimenti mancanti, cartelle errate e dipendenze interrotte. |
| `asset-authoring` | Crea e distribuisce asset 3D con un motore di authoring integrato basato su Blender: hard-surface, sculpt, retopo, UV, PBR, rig, animazione, QA ed esportazione verso UEFN, UE, Unity, Godot, Roblox o stampa. |
| `asset-optimization` | Verifica un prop o un materiale rispetto al budget UEFN prima dell'importazione: banda dei triangoli, materiale singolo, collisione semplice, dimensione della texture, scala in centimetri, LOD e un test nell'editor. |
| `balance-check` | Trova errori di bilanciamento in un gioco UEFN o Fortnite — opzioni troppo potenti o inutili, progressioni interrotte, strategie dominanti e ricompense ingiuste — e restituisce una breve lista classificata di correzioni con un controllo ripetibile. |
| `blender` | Gestisce Blender tramite MCP per il lavoro sugli asset UEFN: ispeziona la scena, esegue operazioni bpy, importa ed esporta FBX o glTF, imposta materiali, UV e collisioni, e indirizza le molte sottoskills artistiche che dipendono da una scena Blender pulita. |
| `content-audit` | Confronta ciò che promette un documento di game design con ciò che contiene effettivamente un progetto UEFN, trovando modalità, livelli, personaggi, oggetti o meccaniche annunciati che mancano o sono costruiti solo parzialmente. |
| `game-design-review` | Esegue una revisione interdisciplinare di un'idea, prototipo o documento di design di un gioco UEFN o Fortnite e trasforma feedback vaghi come "piatto", "lento" o "ingiusto" in una breve lista prioritaria di correzioni. |
| `islandsettings` | Imposta il nucleo della sessione dell'isola UEFN: MaxPlayers, classe iniziale, squadre e regole di spawn, con l'abbinamento rigido di un Player Spawn Pad per slot giocatore. |
| `localization` | Localizza le isole UEFN: impostazioni di progetto, esportazione file PO di localizzazione, traduzione automatica e manuale, cartelle asset L10N e testo Verse o UMG che può effettivamente essere tradotto. |
| `metahuman` | Crea e assembla personaggi MetaHuman per UEFN: MetaHuman Creator, Mesh to MetaHuman, esportazione UEFN, collegamento NPC Spawner, animazione di corpo e volto, e performance del groom. |
| `motion-audit-plan` | Controlla tutto il movimento dell'UI in un progetto UEFN e scrive piani di correzione prioritari e autonomi senza modificare i file sorgente. |
| `motion-performance` | Diagnostica il movimento dell'UI scattoso o con cali di frame in UEFN e restituisce la causa nominata, una correzione limitata e la misurazione che la dimostra. |
| `motion-review` | Esamina il movimento dell'UI esistente nei progetti UEFN e restituisce risultati classificati, correzioni concrete e un verdetto chiaro. |
| `motion-vocabulary` | Trasforma una descrizione vaga di un effetto di movimento nel termine preciso e in alternative vicine, poi la mappa su una superficie di implementazione UEFN. |
| `playtest-report` | Trasforma appunti, registrazioni o osservazioni di playtest grezzi in un report UEFN strutturato con prove passo-passo, gravità, principio interessato, correzione concreta e un passaggio di verifica per la prossima esecuzione. |
| `playtester` | Esegue playtest reali e osservabili con uno o più tester: uno script a passi brevi, un'azione ogni secondo circa e reazioni registrate da build Fortnite, UEFN, UE o Godot. |
| `prototype` | Testa un'idea di gioco con la build usa e getta più economica in grado di rispondere a una domanda di design, poi restituisce un verdetto esplicito: PROCEED, PIVOT o KILL. |
| `review-all-gdds` | Controlla incrociando diversi documenti di design UEFN alla ricerca di contraddizioni, regole in conflitto, strategie dominanti, lacune nelle dipendenze e deviazioni dai pilastri fondamentali dell'isola. |
| `scenegraph` | Crea e collega entità, componenti ed Entity Prefabs di Scene Graph UEFN da Verse, con letture di ritorno e controlli di autorità. |
| `security-audit` | Esamina un'isola UEFN per cheat, fiducia lato client, percorsi di exploit, manipolazione di salvataggi o punteggi e fughe di informazioni tra giocatori, con correzioni basate sull'autorità del server. |
| `soak-test` | Esegue una sessione UEFN più lunga per trovare errori che un breve smoke test non rileva: crescita della memoria, calo di FPS, bug di spawn ripetuto, fatica nel loop e casi limite di fine sessione. |
| `tester` | Esegue la suite di test UEFN: simulazione del grafo dei dispositivi, asserzioni dell'harness Verse e probe di sessione che verificano dispositivi e logica senza un playtest manuale. |
| `uefn-editor-automation` | Mappa un pacchetto di automazione Python installato per UEFN su compiti sicuri di creazione del gioco — integrità del livello, arene procedurali, organizzazione degli asset, un ponte Verse e stranezze dell'editor documentate — mantenendo sempre l'MCP ufficiale di Epic come priorità. |
| `ui-motion-decisions` | Decide se un momento dell'UI in gioco debba animarsi o meno, quindi ne corregge scopo, frequenza, proprietà, curva e durata per gli schermi UEFN. |
| `ui-stress-test` | Sottopone a stress-test gli schermi dell'interfaccia UEFN con dati realistici nel caso peggiore e segnala ogni rottura prima di correggere qualsiasi cosa. |
| `unreal-export` | Esporta asset Blender verso Unreal e UEFN con i dettagli di compatibilità che contano: nomi delle collisioni UCX, LOD, socket, skeletal mesh, slot dei materiali e un controllo post-importazione. |
| `vertical-slice` | Costruisce la fetta giocabile completa più piccola di un'isola UEFN — loop principale, un'area, un incontro, UI minima e una ricompensa — in modo che il team possa giudicare il gioco reale prima di espandere i contenuti. |
| `virtualpointer` | Aggiunge l'input del puntatore multipiattaforma a UEFN con Verse Enhanced Input: TouchMapping, PointerSelect, PointerZoom, gesti di scorrimento e tocco, deproiezione dello schermo e tracciamenti del mondo. |

## Dove si trovano

Le skill a livello utente sono installate in `~/.claude/skills/<name>/`. Il kit non elimina le skill che hai aggiunto tu stesso. Un progetto può sovrascrivere qualsiasi agente inserendo un agente con lo stesso nome nella propria cartella `.claude/agents/`; la versione del progetto vince, solo lì.
