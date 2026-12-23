<!-- i18n: lang=it source=docs/manual/the-second-brain.md reviewed=no srcsha=c57e00169212 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traduzione automatica: correzioni benvenute. Testo di riferimento in inglese: <a href="../../../docs/manual/the-second-brain.md">docs/manual/the-second-brain.md</a>.</em></p>

# Il second brain

Una cartella di file di testo semplice che ogni progetto legge e che gli aiutanti tengono aggiornata. La sessione successiva parte da dove si era fermata la precedente.

![The second brain](images/13-the-second-brain.png)

Ogni nuova chat parte vuota. Piani, decisioni e ciò che ha funzionato la settimana scorsa sono spariti, a meno che non stiano in un posto che gli aiutanti possono leggere. Il second brain è quel posto. Sta **fuori da ogni progetto**, quindi ciò che insegna una mappa è il punto di partenza della mappa successiva. È disattivato finché non gli dai una cartella, e il kit funziona anche senza. Con esso, ogni mappa parte da ciò che il kit sa già.

## Che cosa contiene

| Parte | Che cosa contiene | Chi lo scrive |
| --- | --- | --- |
| `raw/` | Fonti: la specifica e i bug di un progetto, un frammento Verse, note. Si legge, non viene mai modificata | Tu, oppure un progetto finito |
| `wiki/` | Pagine collegate tra loro: una pagina per meccanica, device, lezione o capitolo del kit | Un solo aiutante, il bibliotecario (`second-brain-librarian`) |
| `wiki/hot.md` | Una dozzina di righe: su che cosa stai lavorando, che cosa è cambiato per ultimo, che cosa è aperto | Il bibliotecario, dopo ogni compilazione |
| `wiki/kit/` | Questo manuale, scritto come pagine wiki, così il kit può rispondere a "come fa il kit questo?" | Costruito dal kit a ogni release |
| `output/` | Risposte e bozze che si possono buttare via | Qualsiasi aiutante |
| `CLAUDE.md` | Le regole del vault: formato delle pagine, la regola di aggiornamento sul posto, i flussi di lavoro | Tu, una volta (il kit ti dà il model) |

Le prime cose che contiene sono **meccaniche** che hanno funzionato (un pickup, un timer di round, un pannello punteggio in Verse), ciò che **non** ha funzionato (conservato come prova contraria), le **lezioni** di ogni mappa, e la **knowledge propria del kit**. Una meccanica ha una sola pagina, non una pagina per progetto: quando si costruisce qualcosa di meglio, la vecchia versione passa in uno storico datato, e un approccio diverso ma valido resta come variante.

## Attivarlo

Cinque passaggi, una volta sola. Sono anche in [Installazione](ch:install).

1. Crea una cartella in un punto qualsiasi fuori dai tuoi progetti UEFN, per esempio `C:\UEFN_Progetti\second-brain`, con dentro `raw`, `wiki` e `output`.
2. Copia `second-brain-template/CLAUDE.md` del kit nella radice di quella cartella. Controlla il nome reale del file da un terminale (`dir CLAUDE*`): deve essere esattamente `CLAUDE.md`.
3. Copia `second-brain-template/wiki/kit/` nella cartella `wiki/` del vault, e crea `wiki/index.md` con una riga per essa.
4. Esegui `update-my-profile.cmd` del kit, poi metti il percorso completo del vault nella regola 11 ("Second brain path") di `~/.claude/CLAUDE.md`. L'aggiornamento aggiunge anche la regola 15, la regola breve che dice a ogni sessione come usarlo.
5. Riavvia la sessione di Claude, poi esegui `/kit-doctor`. Dice se il vault viene trovato e che cosa manca ancora (di solito solo `wiki/hot.md`, che il bibliotecario scrive dopo la prima compilazione).

> **Suggerimento** Puoi chiedere a Cod di fare tutto: il comando relay "turn the second brain on" esegue i cinque passaggi e dimostra ciascuno con un output reale.

## Che cosa succede in una sessione

- **All'avvio**, un hook stampa `wiki/hot.md`, l'ordine di lettura e quante fonti grezze aspettano di essere importate. Non costa token AI.
- **Prima di farti una domanda**, un aiutante cerca la risposta nel vault (e nelle lezioni di genere). Se la trova, la propone e chiede solo un sì.
- **L'ordine di lettura è sempre** `hot.md`, poi `wiki/index.md`, poi l'indice dell'argomento, poi la pagina. Un aiutante non legge mai il vault per una domanda generica di codice, e così resta economico.
- **Quando un aiutante costruisce qualcosa di riutilizzabile**, lo consegna al bibliotecario con un breve incarico. Il bibliotecario aggiorna l'unica pagina di quella meccanica e riscrive `hot.md`.
- **Dopo ogni pagina scritta sotto `wiki/`**, un hook esegue i controlli gratuiti qui sotto. Se un link è rotto o una citazione non è nella sua fonte, il problema torna nello stesso turno e la pagina viene corretta prima che il lavoro vada avanti.

## I controlli gratuiti

Sono script semplici (`vault_check.py` nella skill `second-brain-query`). Non c'è AI di mezzo, quindi non costano nulla e non si possono convincere ad approvare un errore.

| Comando | Che cosa ti dice |
| --- | --- |
| `status` | Quali file grezzi sono nuovi, modificati o cancellati dall'ultima importazione (per contenuto, non per data), e quali pagine sono diventate obsolete. Esempio: `status: 2 pending (1 new, 1 changed, 0 deleted)` |
| `done raw/<file> wiki/<page>...` | Registra che una fonte è stata importata in quelle pagine |
| `quotes` | Ogni affermazione citata `> "exact text" - raw/<file>` deve esistere parola per parola in quel file grezzo. Esempio: `quotes: 3 checked, 0 problem(s)` |
| `links` | Link rotti tra le pagine. Esempio: `links: 22 article file(s), 0 broken link(s)` |
| `stats`, `dups`, `names` | Campi o sezioni mancanti, possibili pagine duplicate, nomi delle cartelle (vanno bene sia i vault in inglese sia quelli in italiano) |
| `hot` | Stampa `wiki/hot.md` |

## Restare onesti

L'aiutante che scrive una pagina non deve essere l'unico a controllarla: un model che rivede il proprio lavoro tende a darsi ragione da solo. Per questo i controlli sono script. Un'affermazione forte porta con sé una riga di citazione, e lo script dimostra che la citazione è nella fonte. Una fonte modificata dopo essere stata importata viene segnalata, con le pagine che ne dipendono.

I controlli dimostrano che una pagina copia la sua fonte, non che la fonte sia giusta. Una fonte sbagliata produce una pagina fedelmente sbagliata. Quindi, quando le fonti non concordano, il bibliotecario scrive entrambe sotto *Counter-evidence* invece di appianare la questione, e il comando `audit` cerca contraddizioni, pagine orfane e pagine obsolete quando lo chiedi.

## Dove è debole

- **All'inizio è vuoto.** Con meno di una cinquantina di pagine si comporta come una buona ricerca. Si ripaga su molte mappe.
- **Le pagine invecchiano.** Esegui ogni tanto l'audit. Una wiki che cresce solo finisce per contraddirsi.
- **Vale quanto ciò che gli dai da leggere.** Tieni file privati, codici delle island e chiavi fuori da `raw/`. Ciò che gli aiutanti leggono viene inviato al model.
- **È tuo.** File semplici: aprili in Obsidian, modificali, spostali. Non c'è nulla di bloccato.

## Se qualcosa non funziona

| Vedi | Che cosa significa |
| --- | --- |
| `/kit-doctor`: "second brain: off (placeholder)" | La regola 11 ha ancora `<SECOND_BRAIN_PATH>`. Imposta il percorso (passaggio 4) |
| "not a valid vault" | La cartella deve avere `CLAUDE.md` e `wiki/` nella radice |
| "the kit's own knowledge is not in the vault yet" | Copia `wiki/kit/` (passaggio 3) |
| Nothing is printed at the start of a session | Il progetto non ha ancora l'hook `brain_brief.py`: esegui `/kit-update` e riavvia la sessione |
| A page keeps failing `quotes` | La citazione non è nel file grezzo parola per parola: copiala esattamente, oppure rimuovi la riga della citazione |
