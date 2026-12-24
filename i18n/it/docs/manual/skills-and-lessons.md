<!-- i18n: lang=it source=docs/manual/skills-and-lessons.md reviewed=no srcsha=ddc6b9267594 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traduzione automatica: correzioni benvenute. Testo di riferimento in inglese: <a href="../../../../docs/manual/skills-and-lessons.md">docs/manual/skills-and-lessons.md</a>.</em></p>

# Skill e lezioni

Ogni mappa su cui lavori insegna qualcosa al kit. Tu approvi ciò che il kit conserva.

Una **skill di genere** è la memoria del kit su un tipo di gioco: survival, party game, roguelike e così via, usando i generi Discover di Epic. Contiene schemi che hanno funzionato, e il coder li legge prima di scrivere codice. Prima le skill restavano vuote finché non scrivevi le lezioni a mano. Ora si riempiono con le tue mappe reali.

## Che cosa legge

Al primo messaggio di una sessione, prima di rispondere, il kit legge tre cose, e solo ciò che è cambiato dall'ultima volta:

1. Il tuo **codice Verse**, tramite una mappa del progetto costruita da uno script senza costi di AI.
2. I tuoi **documenti di progetto**, confrontati con il codice. Dove non coincidono, il kit corregge il documento, con una copia di sicurezza, mai in silenzio.
3. I **device piazzati nel livello**, i loro collegamenti e le impostazioni, e la configurazione dell'island, tramite il collegamento con UEFN. Serve UEFN aperto; altrimenti aspetta la volta successiva.

Non ti intervista mai sulla tua mappa. Se una sessione si ferma a metà, la successiva riprende da dove si era fermata. L'apprendimento procede a fette (1.122): `/learn-map` si limita a coordinare e un agente `learn-slicer` nuovo fa ogni fetta (genere, un blocco di codice, un blocco di documenti, i device, il blueprint), così una mappa grande non fa più rileggere tutta la storia a un solo agente a ogni ripresa; l'avanzamento sta nei file, non nella memoria di qualcuno. Puoi forzarlo con `/learn-map`, e ricostruire solo la mappa Verse con `/verse-map`.

## Controllare che il codice si compili

`/verse-check` chiede al tuo UEFN aperto di compilare l'intero progetto Verse, la stessa build di "Build Verse Code" in Visual Studio Code, e risponde con uno di tre stati: **clean** (compilato, nessun errore), **errors** (con il log di build: file, riga, messaggio) oppure **not analyzed** (UEFN non è raggiungibile, quindi non è stato controllato nulla). Il coder lo esegue prima di dichiarare un task Done e il release gate lo esegue prima di un verdetto; "not analyzed" non viene mai riportato come "compila". Non cambia nulla nel tuo progetto.

Quando una build finisce con errori, il kit lo annota in `Claude/logs/verse-errors.jsonl` (ora, codici di errore, un breve estratto senza percorsi di file). Se lo stesso errore compare in due build diverse, il coder ti dice in una riga che cos'era e che cosa lo ha risolto, e chiede se aggiungerlo alle lezioni Verse. Scrive la lezione solo dopo il tuo sì. Le modifiche ai file Verse vengono registrate allo stesso modo in `Claude/logs/verse-changes.jsonl` (file, ora, riepilogo, motivo, esito) invece che nell'intestazione del file; `python Claude/hooks/verse_changes.py list` mostra le ultime.

## Building screens with Epic's Verse UI Kit

Il Verse UI Kit di Epic è un download gratuito su Fab con widget già pronti (pulsanti, interruttori, slider, schede, toast, finestre di dialogo, menu) e il codice Verse che li pilota. È composto da due parti: il kit vero e proprio, che va in ogni progetto che lo usa, e un download separato nella stessa pagina Fab, una guida `AGENTS.md` per gli assistenti AI. La guida viene conservata una sola volta sul tuo computer per tutti i progetti, in `.claude\skills\verse-ui-kit\references\epic\` dentro la tua cartella utente, quindi non la copi in ogni progetto (`py -3 Claude/hooks/ui_kit_check.py --store <the downloaded file>` la mette lì).

`/ui-kit-check` ti dice a che punto sei, in una riga: **ok**, **package missing** (il kit è facoltativo; il coder costruisce la schermata senza di esso e segnala che il kit gratuito può far risparmiare tempo), **guide missing** (scarica l'`AGENTS.md` dalla pagina Fab e conservalo una volta) oppure **guide changed** (Epic l'ha aggiornata). Il coder lo esegue prima di ogni lavoro sulla UI e segue la skill `verse-ui-kit`, che contiene le regole per il focus, il gamepad, il collegamento di Back e dei click, più brevi frammenti di codice.

Il kit non contiene mai la guida di Epic: la licenza Fab non permette di passarla ad altri, quindi si conserva solo un'impronta della versione per cui è stata scritta. Quando Epic cambia la guida, il kit te lo dice e offre di analizzare che cosa è cambiato; nella skill non cambia nulla finché non dici di sì. I frammenti sono marcati "not compiled" finché `/verse-check` non li ha compilati in un progetto con il kit.

`/mcp-snapshot` mappa ogni strumento offerto dal server MCP di UEFN e, nelle esecuzioni successive, mostra ciò che è nuovo. Serve UEFN aperto. Vedi [Il motore MCP](ch:mcp-engine).

## Controllare i testi di pubblicazione

`/text-scan` controlla i testi che stai per pubblicare (titolo dell'island, descrizione, tag, note di aggiornamento, post social) alla ricerca di emoji, lettere in grassetto finto, frecce e simboli a riquadro, e caratteri invisibili come gli spazi a larghezza zero. Per impostazione predefinita legge la cartella `Claude/docs/publish/`, oppure i file che indichi. La skill di titolo e descrizione e lo scrittore di aggiornamenti vi salvano i loro testi ed eseguono il controllo. Funziona offline, si limita a segnalare e non modifica mai il tuo testo. Accenti normali, virgolette curve e trattini vanno bene.

## Sei tu a confermare il genere e il tipo di mappa

Il kit si limita a **proporre** il genere e il tipo di mappa (un nome libero come pillars, red-vs-blue o checkpoint-race). Finché non li confermi nella pagina Knowledge, non viene scritto nulla nelle tue skill. Confermando, vengono salvati da soli il blueprint e le lezioni in attesa.

> **Nota** Una mappa che è lo stesso gioco di base vestito per un'altra saga è un tipo dello stesso genere. Il kit legge la saga dai tuoi documenti; la base comune è di tipo `base`.

## Il blueprint

Ciò che ha imparato diventa un blueprint dentro la skill di genere: la struttura con i conteggi, il loop di gioco, i device e come sono collegati, le regole con i numeri osservati, e l'ordine di costruzione. Viene segnato come non aggiornato quando cambiano codice, documenti o device, e riscritto alla prima occasione. Ciò che non è riuscito a leggere resta segnato `unknown` e viene riprovato, mai inventato.

## Lezioni e quanto fidarsi

Ogni mappa analizzata accoda anche da tre a cinque lezioni generali. Le approvi, modifichi o rifiuti nella pagina Knowledge, oppure usi **Approve all**. Una lezione guadagna fiducia man mano che più tue mappe la confermano:

| Livello | Significato |
|---|---|
| Ipotesi | Una mappa. Solo un suggerimento; al coder viene detto che non è provato. |
| Confermata | Due mappe. |
| Provata | Tre o più mappe, oppure due più una metrica di retention. Una regola da seguire. |
| Riferimento | Indicazioni scritte che arrivano con il kit (la documentazione di Epic, le guide di design del kit, e i casi limite e i bug del catalogo delle meccaniche, dieci lezioni per ciascuno dei nove generi). Non ancora provate nelle tue mappe: è il punto di partenza, e le tue lezioni hanno la precedenza su di esse. |
| Contestata | Qualcosa la contraddice. |

## Guide di design incluse nel kit

Oltre a ciò che impari, il kit porta con sé delle guide di partenza, così un genere nuovo non è vuoto. Compaiono nella pagina Knowledge come una proposta per ciascun genere, e non cambia nulla finché non le approvi.

- **Guide di genere**: Strategy (difesa a torri e a ondate), Shooter, Deathrun & Platformer, Adventure & RPG (missioni e stanze di fuga), Simulation & Tycoon, più voci extra per Survival e Roguelike. Ognuna dà il loop, i sistemi che il genere richiede, i numeri da regolare e gli errori che emergono nel gioco.
- **Ricette di meccanica** nella skill `mechanics`: loot box ponderata, direttore delle ondate, valuta e negozio, livelli persistenti, fame e bisogni, obiettivi in ordine, checkpoint di percorso. Ognuna arriva con i passaggi, i device e il Verse. Una ricetta non ancora costruita in un editor lo dichiara, e `BuildAll` deve essere pulito prima che tu ci faccia affidamento.
- **Regole di design** per la sensazione di gioco, la struttura dei livelli, camera e suono, e nemici, trovate tramite l'indice `uefn-disciplines`.

## Che cosa resta sul tuo computer

I nomi delle tue mappe, gli ID dei task, le note e le prove restano in uno strato privato chiamato `local/` e non escono mai. Solo gli schemi generalizzati possono essere condivisi, dopo un controllo sulla privacy, e solo se lo scegli. Vedi [Community](ch:community).

## Dove trovarlo

Nella pagina **Skills** della [console](ch:the-console). La scheda Knowledge di ogni pagina della console mostra un contatore mentre lezioni o aggiornamenti di pacchetti aspettano il tuo sì, oppure una conferma di genere aspetta te.

![The Knowledge page (demo data)](images/shot-skills.png)

### Come è organizzata la pagina

In alto, quattro schede: che cosa **aspetta te** (due righe su cui puoi cliccare), le **lezioni**, le **ricette** e i **progetti** da cui il kit impara, ciascuno con un anello che dice quanto è affidabile, deciso o appreso. Sotto, il blocco **LEARN**, uguale per una mappa e per un prodotto Fab: un pulsante chiede all'agente di leggere il progetto e proporre lezioni, e la barra mostra quanto apprendimento è completato.

Poi le schede, a gruppi. **Code**: *To approve* (lezioni dal tuo lavoro, pacchetti di lezioni e ricette tornate dalla community, lezioni Fab; un unico elenco, cinque per pagina, con *Approve all*, che include i pacchetti di lezioni senza conflitti e chiede una sola volta; un pacchetto con un conflitto va rivisto a mano) e *To share* (ogni lezione, ricetta e la prova MCP di UEFN, con il loro stato). **Knowledge**: *Lessons*, *Recipes* e *Skills*. Ogni elenco ha la stessa colonna *State* e gli stessi pulsanti: un elemento è *Collected* (appreso, in attesa di qualcosa, il motivo è mostrato), *Ready*, *Shared* (inviato alla community, o rilasciato con il kit) oppure *Private*. **Keep private** toglie un elemento e **Make shareable** lo riporta; **Promote all** e **Keep all private** agiscono sull'elenco a schermo, e i filtri sono gli stati. Nessuno sceglie una sezione o decide ricetta per ricetta: una ricetta esce a meno che tu non la tenga privata. **Sources**: *Maps & products* (ogni progetto da cui il kit impara, con una barra) e *This map* o *This product*. **Engine**: *UEFN MCP*. **Settings**: *Community*. Un elemento che approvi o invii lascia la sua coda, e i numeri sulle schede corrispondono sempre agli elenchi.

Una **lezione** è una regola breve. Una **ricetta** è come ricostruire qualcosa, passo per passo, con il suo codice Verse. Sono cose diverse e hanno schede diverse.
