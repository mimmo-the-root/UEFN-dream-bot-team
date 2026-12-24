<!-- i18n: lang=it source=docs/manual/from-idea-to-game.md reviewed=no srcsha=fff83aa9cc5f -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traduzione automatica: correzioni benvenute. Testo di riferimento in inglese: <a href="../../../../docs/manual/from-idea-to-game.md">docs/manual/from-idea-to-game.md</a>.</em></p>

# Dall'idea a un gioco giocabile

Tutto il percorso di un nuovo gioco nel kit, passo per passo: che cosa scrivi, che cosa scrive Claude, che cosa decidi, e che cosa vedi nella pagina Docs. È lo stesso percorso in un progetto normale e in una game jam.

## Il percorso in breve

| Passo | Tu scrivi | Claude scrive | Tu decidi | La pagina Docs mostra |
|---|---|---|---|---|
| 1. Idea e genere | `/spec "a farm game: round up the chickens"` | la scheda dell'idea, tre varianti con un punteggio | il genere, la variante | scheda **Idea**, con il punteggio e l'etichetta del genere |
| 2. Specifica | (stesso comando) | `GAME-SPEC.md`: loop in cinque righe, storie, criteri di successo, rischi | un'unica approvazione per specifica e punteggio insieme | scheda **Spec**, con le storie e i livelli di rischio |
| 3. Principi e piano | `/game-plan` | `CONSTITUTION.md` e `PLAN.md` | un'approvazione del piano | scheda **Plan**, un blocco per storia |
| 4. Task | `/task-list` | la tabella Tasks in `ROADMAP.md` | nulla, a meno che tu non voglia riordinare | scheda **Roadmap**, il prossimo task in cima |
| 5. Controllo | `/consistency` | un report in sola lettura, da CRITICAL a LOW | che cosa correggere per primo | il banner della prossima azione |
| 6. Ambiente | `/environment` | una lettura in sola lettura, poi le correzioni sicure | chiudere o riaprire UEFN, i passaggi che puoi fare solo tu | scheda **Status** |
| 7. Build e playtest | `/environment --playtest`, poi il coder | `PLAYTEST.md`, task di regressione | che cosa è un bug, che cosa va bene | schede **Bugs** e **Roadmap** |
| 8. Audit | `/audit` | `AUDIT.md`: i bug minori corretti da soli, il resto elencato | ogni problema serio | scheda **Bugs** |
| 9. Consegna | `/delivery` | `DELIVERY-GATE.md` | spunti ogni casella, scrivi la % di memoria, pubblichi in privato | scheda **Status** |

Puoi fermarti dopo ogni passo. Ogni file è testo semplice in `Claude/docs/`, quindi puoi leggerlo o modificarlo con qualsiasi editor.

## Passi 1 e 2: `/spec`

`/spec` parte da un'idea: la tua, oppure tre che Claude propone a partire dalle skill di genere e, in una jam, dal tema. **Prima di proporre qualsiasi cosa studia**: il second brain, le lezioni di genere che il kit ha appreso, le skill di retention e di concorrenti, le skill di fattibilità (trabocchetti dei device, device di livello, contratti MCP) e le ricette collaudate. Ciò che trova viene scritto sotto *Sources consulted* nella specifica; "none found" è una risposta onesta e il controllo avvisa quando la sezione è vuota.

Poi chiede il minimo (idea, **quanti giocatori**, durata del round, tema, giorni rimasti), ti chiede di confermare il genere, assegna un punteggio a tre varianti (i 70 punti di giudizio più 30 di realizzabilità) e scrive il loop: **Action, Rule, Reward, End, Replay**. La specifica dice che cosa e perché, mai come. La lista di qualità, `spec_check.py`, è il suo test: una prima storia che è l'intero loop con una prova che puoi fare in gioco, criteri di successo misurabili, una tabella dei rischi, nessuna domanda aperta. Sotto 60 punti puoi comunque andare avanti: lo forzi, ed è scritto.

![Idea tab](images/shot-docs-idea.png)

![Spec tab](images/shot-docs-spec.png)

## Passo 3: `/game-plan`

Solo con una specifica approvata (`python spec_check.py --gate`). Scrive la **costituzione** (principi con il loro motivo e la fonte, parole vietate, nomi e budget, e il blocco **Self-healing**: quali piccoli bug il kit può correggere da solo, con 3 tentativi per bug e 10 correzioni per sessione) e il **piano**: per ogni storia i device (una ricetta collaudata, una skill documentata, oppure "explore": provali prima), i file Verse, gli asset (presenti, da importare, da creare), i passaggi manuali che puoi fare solo tu, l'ordine di costruzione in due passaggi con un campione provato prima da solo, e il primo task che riduce ciascun rischio. Anche qui lo studio viene prima.

![Plan tab](images/shot-docs-plan.png)

## Passi 4 e 5: `/task-list` e `/consistency`

`/task-list` trasforma il piano in task, ciascuno con una prova che puoi fare in gioco, la storia che serve, ciò che aspetta e ciò che può andare in parallelo. I primi tre task coprono i rischi alti. `/consistency` si può eseguire in qualsiasi momento: non cambia mai un file, e elenca ciò che non torna (una storia senza task, un task senza prova, una parola che la costituzione vieta). Un conflitto con la costituzione è sempre CRITICAL.

![Roadmap tab](images/shot-docs-road.png)

## Passi 6 e 7: `/environment` e il playtest

`/environment` legge il piano e ti dice, senza toccare nulla, quali asset sono ancora da importare o creare e che cosa puoi fare solo tu (Beta Access, scripting Python, il toolset MCP). Lo scenario della mappa (la tabella `## Environment` del piano: terreno, cielo e luce, props, suono, confine) fa parte del gioco: dopo la lettura viene costruito nella mappa riga per riga e ogni riga viene segnata `built` solo dopo averla riletta. Un checkpoint Lore viene salvato prima del primo playtest. `/environment --playtest` scrive `PLAYTEST.md` a partire dalla specifica: per ogni storia ciò che ti aspetti e ciò che osservi, per ogni criterio di successo una casella. Una riga fallita diventa un task di regressione; un bug minore segue il blocco Self-healing.

## Giocatori e impostazioni dell'island

Il numero dei giocatori viene chiesto al passo 1 e scritto nella specifica (`Players:`, `Teams:`): un gioco multigiocatore non si può sistemare dopo. `/game-plan` poi scrive una tabella **Island settings** (giocatori massimi, giocatori minimi per iniziare, squadre, round, respawn, unirsi a partita in corso). La maggior parte si imposta a mano in UEFN Island Settings: `/environment` te le legge una per una, e la checklist del playtest contiene i casi con 1 giocatore e con tutti. Il controllo blocca un piano il cui massimo di giocatori è inferiore a quello della specifica.

## Revisione dopo ogni passo

Ogni passo viene controllato dal suo script e poi riletto con occhi nuovi da un secondo agente (`intent-reviewer`, `qa-regression`) prima che tu decida. Tutto ciò che richiede una decisione arriva a te come domanda. Se cambi la specifica, il piano e i task vengono elencati come da rifare.

## Passi 8 e 9: `/audit` e `/delivery`

Quando la build è finita, `/audit` cerca i bug. I piccoli bug nella lista della costituzione vengono corretti dal kit (3 tentativi per bug, 10 per audit, con un punto di ripristino); un bug che rompe un criterio di successo o tocca la specifica **mai** viene corretto da solo: arriva a te con una raccomandazione. `/delivery` scrive `DELIVERY-GATE.md`: che cosa Claude non può fare (Beta Access, scripting Python, Island settings, i passaggi manuali), la release privata, e la memoria che leggi da UEFN: `Memory used: NNN MB` (UEFN 43.00 la controlla a ogni cook, limite 300 MB) oppure la vecchia percentuale. **Solo tu spunti le caselle.** Al limite blocca, all'85% del limite avvisa. Il gate ha una sesta sezione con dieci controlli semplici di accessibilità (testo leggibile, nulla solo tramite il colore, nessun lampeggio rapido, nessuna azione solo con pressione lunga, tempo sufficiente, un inizio indulgente, e così via). `/performance` misura prima la mappa aperta con il profiler, e scrive `PERFORMANCE.md`. Dopo un buon playtest il gioco viene consegnato e il ciclo ricomincia: nuove idee, `/spec`, `/game-plan`, `/task-list`.

## Leggere la pagina Docs

La pagina conserva la sua intestazione e i tre anelli di avanzamento (Roadmap, Bug fixing, Release status). Sotto di essi:

- **Next action**: l'unica cosa da fare ora, in un ordine fisso (Found, Advice, Then, e per ultima la Question per te), con un pulsante **Copy command** (incollalo in chat). Quando tutto ciò che Claude poteva costruire è costruito e aspetta solo il tuo playtest, dice "Your turn".
- **Schede** Idea, Spec, Plan, poi Roadmap, Bugs, Status, Documents. Un puntino dice a che punto è ogni passo: grigio = non iniziato, ambra = questo ora, verde = fatto. I vecchi progetti che hanno già task e nessuna specifica di gioco non vedono le prime tre schede.
- **Documents** ha una scheda per file; i file nuovi hanno l'etichetta NEW, e un file che non esiste ancora dice "not created yet".
- La pagina segue i file e si ridisegna entro circa cinque secondi.

![Documents tab with the pilot demo card](images/shot-docs-docs.png)

## La demo pilota: Chicken Roundup

La demo è tutto il kit al lavoro, su un piccolo gioco costruito dall'esempio di fattoria di Epic. Fa il **giro completo**: idea, specifica (con prima chiesto il numero di giocatori), piano con le Island settings, task, il controllo dell'ambiente, la mappa costruita in UEFN task per task, l'audit con la scansione di conformità Fab e island, la lista di consegna e la checklist del playtest. Si ferma prima della release privata e della pubblicazione, che sono cose tue.

Ci sono due modi per eseguirla e il lavoro è esattamente lo stesso: **`/demo`** ti chiede a ogni approvazione, **`/demo --auto`** non si ferma mai a chiedere (l'AI approva ogni punto per tuo conto e lo scrive accanto all'approvazione). Un cronometro parte dall'inizio fino al momento in cui tutto è pronto; la pagina Docs mostra il totale in grande e, più piccola, la fase in corso con il suo tempo. Comodo per misurare i tempi di un video promozionale.

**Non eseguirla nella tua mappa reale.** La demo ha bisogno di un progetto di prova:

1. In UEFN crea un **nuovo progetto vuoto** solo per i test (Fortnite > Create).
2. Apri Claude Code nella sua cartella `Content` e installa il kit (`/kit-update`).
3. Nella pagina Docs, scheda **Documents**, premi **Copy /demo** o **Copy /demo --auto** e incollalo in chat. Tutto qui.


La demo si rifiuta quando il progetto ha già una tua specifica, un piano o dei task, e non sovrascrive mai un file. Per rieseguirla nello stesso progetto di prova, basta rilanciarla: i file della demo precedente vengono spostati in `_to_delete`. Non avvia mai UEFN e non cancella mai nulla.

## Quando qualcosa non è chiaro

- La specifica dice "not ready": esegui `python spec_check.py` da `Claude/hooks` e leggi le righe BLOCK.
- `/game-plan` si ferma al gate: la specifica non ha un'approvazione, oppure ha una domanda aperta. Sistemala con `/spec`.
- Manca una scheda: il progetto ha dei task e nessun `GAME-SPEC.md`; esegui `/spec` o la demo in un progetto di prova.
