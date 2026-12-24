<!-- i18n: lang=it source=docs/manual/your-team.md reviewed=no srcsha=68ea7e0f12a8 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traduzione automatica: correzioni benvenute. Testo di riferimento in inglese: <a href="../../../../docs/manual/your-team.md">docs/manual/your-team.md</a>.</em></p>

# Il tuo team

Trentacinque agenti, ciascuno con un compito preciso, così che chi scrive non sia mai anche chi approva.

Non serve ricordarli tutti. Nel lavoro di tutti i giorni parli con Claude, che chiama l'agente giusto. Puoi anche chiederne uno per nome.

## Come chiamare un agente

- Con parole semplici: *usa l'agente coder per aggiungere il checkpoint di respawn*.
- Per nome, che garantisce il passaggio di consegne: `@"coder (agent)" add the respawn checkpoint`.
- Oppure descrivi semplicemente il task. Claude può scegliere l'agente in base alla descrizione di ciascuno.

## Il percorso di un task

Ogni modifica segue le stesse cinque fasi, mostrate in tempo reale sulla console:

1. **planner-docs** apre un task nella roadmap con i suoi criteri di accettazione.
2. **intent-gate** verifica che il task sia abbastanza concreto da costruirlo senza indovinare.
3. **coder** scrive il codice e lo compila.
4. **intent-reviewer** verifica, riga per riga, che il risultato corrisponda ai criteri di accettazione.
5. **compliance-reviewer** verifica le regole meccaniche del kit: log, nomi, autorità multigiocatore e così via. Solo allora **planner-docs** segna il task come Done.

> **Nota** Il coder non chiude mai il proprio task. Prima devono approvarlo due reviewer indipendenti.

## Gli agenti e i loro model

Il costo conta. Il kit mette il model più economico sul lavoro che è soprattutto controllo o registrazione, e quello più forte dove servono giudizio e codice.

| Agente | Modello | Che cosa fa |
|---|---|---|
| project-bootstrap | Sonnet | Si usa una volta, all'inizio di un progetto: mappa il codice esistente o fa le domande per uno nuovo. |
| planner-docs | Haiku | Gestisce la roadmap e lo stato. Apre e chiude i task. |
| intent-gate | Haiku | Verifica che il task sia chiaro prima che venga scritto del codice. |
| coder | Sonnet | Scrive e corregge il codice, in un ciclo di compilazione e correzione. |
| coder-prep | Sonnet | Aiutante interno: scrive in parallelo un'area di codice indipendente. |
| intent-reviewer | Sonnet | Primo controllo di revisione: fa ciò che il task chiedeva? |
| compliance-reviewer | Haiku | Secondo controllo di revisione: rispetta le regole del kit? |
| qa-regression | Sonnet | Trova regressioni e bug non ancora segnalati dopo modifiche e playtest. |
| release-gate | Sonnet | Via libera o stop prima di una release, in base ai documenti del progetto. |
| codebase-auditor | Sonnet | Audit indipendente di tutto il codice, su richiesta. |
| skill-reflector | Haiku | Propone lezioni per il tuo genere dopo un playtest reale. |
| piece-orchestrator | Sonnet | Divide un task grande in piccoli pezzi e fa girare ciascuno in una sessione breve e nuova (`/pieces`); un pezzo fallito viene diviso di nuovo (fino a 3 livelli), poi provato su almeno altri 10 model gratuiti, poi saltato: l'esecuzione non si ferma mai per un errore. |
| learn-slicer | Sonnet | Interno: esegue UNA fetta dell'apprendimento della mappa (un blocco di codice, un blocco di documenti, i device, il blueprint) con un contesto nuovo; viene avviato solo da `/learn-map`. |
| growth-manager | Sonnet | Tutto ciò che serve a far trovare e giocare la mappa: titoli, miniature, trailer, piani di lancio. |
| materials-expert | Sonnet | Controlla e riusa i materiali del progetto. |
| template-reader | Sonnet | Legge un template di Epic, solo in lettura. |
| second-brain-librarian | Sonnet | Facoltativo: mantiene un vault Obsidian condiviso di meccaniche riutilizzabili. |
| second-brain-trainer | Sonnet | Facoltativo: una scansione mirata del progetto per riempire quel vault. |
| Explore | Haiku | Ricerca e lettura in sola lettura: trova file, legge i log, elenca il contenuto di una cartella, riassume documenti lunghi. Usalo al posto di un agente generico (che gira sul model della sessione e costa circa dieci volte di più per la stessa lettura). Non modifica mai e non decide. |
| second-brain-scout | Haiku | Aiutante interno del trainer: analizza un'area, solo in lettura. |

Haiku è il model più leggero ed economico; Sonnet è quello più forte. Nessun agente usa Opus.

> **Suggerimento** Gli agenti che si limitano a controllare tengono i report corti di proposito: il loro report finisce nella sessione principale, il posto più costoso dove spendere parole.

## I cinque sotto-agenti MCP

Cinque dei trentacinque sono sotto-agenti (i tre segnati "Exploration lab" non vengono installati nel tuo profilo) che fanno il lavoro pratico tramite l'MCP di UEFN. Non li chiami tu: li chiama il `coder`, con un compito preciso ciascuno (circa 15 chiamate MCP, una risposta di 10 righe al massimo), e ne assembla il risultato. Ne scrive uno solo alla volta, perché l'editor è un'unica istanza condivisa.

| Sotto-agente | Modello | Compito |
|---|---|---|
| mcp-build | Haiku | Lab di esplorazione: scritture Verse, `BuildAll`, batch di script, in un progetto di lab usa e getta. Non serve a costruire il tuo gioco. |
| mcp-session | Sonnet | Test di fumo in gioco nell'editor e verdetto sui log. |
| mcp-level | Sonnet | Lab di esplorazione: attori, device, collegamenti di eventi, entità, mesh, asset di fisica, in un progetto di lab usa e getta. Non serve a costruire il tuo gioco. |
| mcp-ui-assets | Haiku | Widget Blueprint, asset e tabelle dati. |
| mcp-material-vfx | Haiku | Lab di esplorazione: materiali, istanze di materiale e Niagara, in un progetto di lab usa e getta. Non serve a costruire il tuo gioco. |

## I dieci agenti di area

Per il tuo gioco, altri dieci agenti gestiscono ciascuno un'area degli strumenti di UEFN. La sessione principale (o Cod come coordinatore) passa un passo a quello giusto; ciascuno rilegge ciò che ha cambiato e risponde in dieci righe. La protezione del kit rifiuta uno strumento che appartiene a un altro agente e dice chi ne è il proprietario, così due agenti non si contendono mai l'editor. Le letture del nucleo dell'editor sono aperte a tutti.

| Agente | Modello | Gestisce |
|---|---|---|
| scene-scout | Haiku | Letture della scena e degli asset; cattura della scena. Non cambia mai nulla. |
| env-builder | Sonnet | Attori, componenti, cartelle, data layer, camera, PCG, geometria, asset di fisica. |
| asset-builder | Sonnet | Materiali, texture, tabelle dati, collezioni, mesh, importazioni. |
| device-builder | Sonnet | Posiziona i device, proprietà, collegamenti di eventi, gameplay tag. |
| entity-builder | Sonnet | Entità di Scene Graph, componenti, prefab. |
| verse-dev | Sonnet | Build Verse, push, sessioni, log. |
| ui-builder | Sonnet | Widget, view model, animazioni dei widget. |
| fx-audio | Sonnet | Niagara e MetaSound. |
| perf-profiler | Sonnet | Misure con Spatial Profiler e Insights. |
| cinematics | Sonnet | Sequenze, tracce e keyframe di Sequencer. |

## Che cosa ti dicono i report

Gli agenti di audit (`qa-regression`, `release-gate`, `codebase-auditor`) chiudono ogni report con due righe: che cosa hanno **verificato** e che cosa **non** hanno verificato. Un esito positivo non tace mai su ciò che non ha controllato.

## Sostituire un agente per un solo progetto

Crea un agente con lo stesso nome nella cartella `.claude/agents/` di quel progetto. In quel progetto vince lui, e solo lì.

## Spendere meno token

La sessione che scrive resta su un solo model (Sonnet 5.5 con sforzo medio basta per il codice ben delimitato) e resta l'unica a scrivere nell'editor. Il risparmio viene da chi fa la lettura, non da un model più grande.

- **La lettura va a `Explore` (Haiku).** Trovare file, leggere log, elencare una cartella o il livello, riassumere documenti lunghi: chiedi `Explore`, non un agente generico. Leggere con Haiku costa circa un decimo che con Sonnet. `coder`, i reviewer e l'auditor mantengono i loro model.
- **Non impostare `CLAUDE_CODE_SUBAGENT_MODEL`.** A seconda della versione di Claude Code può far passare ogni agente, coder compreso, sul model piccolo senza avvisi.
- **L'apprendimento procede a fette** (`/learn-map`): un `learn-slicer` nuovo per ogni fetta. Il vecchio agente unico, ripreso più volte, rileggeva da 136k a 425k token a ogni ripresa ed era la voce di costo più grande del progetto misurato.
- **Tieni il primo messaggio di un task breve e preciso**, con i nomi dei file, così nessun agente deve scansionare il progetto.

### Misurare durante un lavoro reale

Prima di cambiare altro, prendi misure su un lavoro reale (una game jam va bene). Per ogni task finito, aggiungi una riga a `Claude/logs/token-notes.md`: data, ID del task, model e sforzo della sessione, quali sotto-agenti sono girati (tipo e model), e i numeri di `/usage` (e di `/context` all'inizio della sessione). Confronta solo task di dimensione uguale.

Che cosa provare dopo, una modifica alla volta, confrontando con quelle righe:
1. Task con un controllo automatico (`/verse-check`, i test, la checklist Fab): eseguili con sforzo basso e ripeti con sforzo alto solo se il controllo fallisce.
2. `learn-slicer` su Haiku invece che su Sonnet: lo teniamo solo se le proposte che accoda restano altrettanto buone.
3. `CLAUDE_CODE_SUBAGENT_EFFORT` (Claude Code 2.1.316 o successiva) per i sotto-agenti, prima in un progetto di lab.
4. Spostare le parti situazionali dei due file `CLAUDE.md` in riferimenti letti su richiesta, dopo che `/context` mostra quanto è grande davvero la parte fissa.
Un coordinatore che avvia agenti scrittori viene adottato solo se costa uguale o meno per task finito rispetto al singolo scrittore, con lo stesso controllo finale.
