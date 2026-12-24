<!-- i18n: lang=it source=docs/manual/fab-product-project.md reviewed=no srcsha=a26631848833 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traduzione automatica: correzioni benvenute. Testo di riferimento in inglese: <a href="../../../../docs/manual/fab-product-project.md">docs/manual/fab-product-project.md</a>.</em></p>

# Un progetto di prodotto Fab

Un **prodotto Fab** è un piccolo progetto UEFN i cui componenti il cliente aggiunge al proprio progetto. Questo cambia ciò che il kit può mettere al suo interno.

## La regola: il kit non installa nulla

I file propri del kit (`Claude/`, `.claude/`, `CLAUDE.md`) non devono mai stare dentro un prodotto Fab. Le regole di Epic per un upload "UEFN Source" non ammettono script Python (`.py`) nell'archivio, e gli hook del kit sono in Python. Anche senza quella regola, il cliente deve ricevere i tuoi componenti, non i nostri strumenti.

Quindi, in un progetto nuovo, rispondi **prodotto Fab** quando il kit lo chiede. Non installa nulla e ricorda la tua risposta sul computer (fuori dal progetto), quindi lo chiede una sola volta.

## Che cosa funziona e che cosa no

Funziona: gli agenti, le skill e il collegamento con l'editor aperto, perché stanno nel tuo profilo utente, non nel progetto.

Funziona anche: **l'apprendimento**. Una cartella il cui nome contiene FAB come parola (per esempio `root_FAB_rainbow`) è di per sé un prodotto Fab, senza domande. Premi *Learn from this product* nella pagina Knowledge: l'agente propone lezioni (per lo più come si fanno le cose, non solo gli errori) e prepara le ricette dei tuoi device e delle tue meccaniche, e le approvi in *To approve*. Le ricette Fab contano subito come confermate, perché le controlli nell'editor. Il kit non installa nulla nel progetto, quindi registra il tuo lavoro nell'editor nel tuo profilo (`~/.claude/fab-lab/<Product>/`): ogni chiamata MCP, riuscita o fallita, come in una mappa. `fab_lab.py status <project>` mostra che cosa è stato registrato, `fab_lab.py card <project>` scrive una scheda di chiusura in bozza per un materiale o una meccanica finita (che cosa è cambiato, che cosa è fallito, TODO per la ricetta finale e per gli asset di terze parti), e `fab_lab.py console <project> --foreground` apre la Agent Console su questi dati (porta 8766, così non va in conflitto con una console di mappa; eseguilo nella tua finestra PowerShell e lasciala aperta, chiudila per fermare la console). La console mostra anche gli agenti (per esempio `materials-expert`) mentre lavorano. Una scheda diventa una skill o una ricetta solo con il tuo sì. Nella pagina Knowledge della console Fab, la sezione **FAB LAB** ha un pulsante "Learn from this product": raccoglie candidati dalle chiamate fallite e chiede all'agente (alla fine della sua prossima risposta) delle lezioni; lì le modifichi, le approvi o le rifiuti, e quelle approvate vengono lette da ogni prodotto Fab all'avvio. Le ricette salvate da un prodotto Fab contano subito come confermate. Oltre ai materiali esiste un tipo di ricetta **mechanics** per i device indipendenti, le meccaniche di gioco e interi model di mappa: `fab_lab.py draft-recipe <project> "<name>"` ne prepara una bozza a partire dal prodotto (i file Verse con il loro codice, le chiamate all'editor che hanno funzionato), l'agente compila device, impostazioni, collegamenti, asset e come verificare, e la salva con `skills_lib.py recipe-add mechanics`. Per ricostruirne una, chiedila per nome oppure esegui `skills_lib.py recipes mechanics <keyword>`. Il kit prepara da solo queste ricette a partire dal codice Verse (per un prodotto Fab quando la console lo legge, per una mappa a ogni avvio di sessione). Nella pagina Knowledge ogni ricetta appresa ha **Share in the kit** oppure **Keep private**: solo quelle che condividi vengono raccolte da `publish.ps1` (`tools/collect_recipes.py`, con controllo della privacy) nelle ricette ufficiali del kit, così ogni utente le riceve con il prossimo aggiornamento. Una ricetta condivisa è pubblica, con il suo codice Verse, sotto la licenza MIT del kit. Le ricette viaggiano anche attraverso la community come le lezioni: **Send to the community** apre una proposta su GitHub che completi tu; ciò che altri hanno condiviso arriva con un aggiornamento del kit in una casella nella pagina Knowledge, viene controllato di nuovo, e viene usato solo dopo la tua approvazione. Serve l'aggiornamento del profilo (`update-my-profile.cmd`) e una nuova sessione.

Non funziona: i comandi che arrivano con lo scheletro del progetto (`/verse-check`, `/handoff`, `/devlog`, `/jam-check`, `/concept-card`) e la memoria `Claude/docs/` tra una sessione e l'altra. Quelli appartengono a una mappa.

## Nomi dentro gli asset

L'editor ricorda da dove è stato importato un file, quindi una texture può contenere un nome utente di Windows o il nome di un altro tuo progetto. Prima di ogni `check` e `zip` il kit sostituisce quei nomi con asterischi della stessa lunghezza (la dimensione del file non cambia), conserva l'originale nel tuo profilo fuori dal progetto, e dice che cosa ha pulito; nei suoi report il nome è scritto `***anonymized***`. Nient'altro in un asset viene toccato.

**Regola sulla privacy (GDPR).** Il Regolamento (UE) 2016/679 (il GDPR, in vigore nell'Unione europea) chiede di trattare solo i dati personali necessari (minimizzazione dei dati, articolo 5, paragrafo 1, lettera c); un nome utente di Windows, un indirizzo email o un percorso di cartella personale in un file che condividi sono dati personali. In ogni testo che il kit scrive (report, elenchi, documenti, log, messaggi di commit) un identificativo personale è scritto `***anonymized***`. Negli asset binari tuoi, dove la lunghezza del testo non può cambiare, il nome viene sovrascritto con asterischi della stessa lunghezza (il file mantiene la sua dimensione). La regola vale SOLO per i tuoi file: gli asset creati da Epic (librerie, template, contenuti di Fortnite e dell'Engine) non vengono mai toccati, per evitare problemi con l'editor e con la validazione di Epic. I dati anonimizzati sono fuori dall'ambito del GDPR (considerando 26). Questa non è una consulenza legale.

## Che cosa chiede Epic per un upload su Fab

Dalla documentazione Fab di Epic: nessuno script Python nell'archivio; nomi di asset e cartelle con solo lettere, cifre e underscore; percorsi non più lunghi di 140 caratteri, contando la cartella principale del progetto; nessuna cartella `Saved` o `Intermediate`; prova il pacchetto in un progetto pulito; software e asset di terze parti dichiarati nella scheda; un titolo di circa 30 caratteri o meno. Epic non indica le dimensioni delle immagini per la scheda, quindi controlla le pagine Fab attuali prima di fare le immagini.

## Struttura delle cartelle che l'agente deve seguire

Dentro `Content/<Product>/` ogni tipo di asset ha la sua cartella, e il kit lo controlla da solo (stazione 1, senza spunte a mano). Esempio da un prodotto finito:

```
CurrencySystem/
  Documentation/  FabListing/
  Material/  (CustomizableMaterial, Glint, MaterialInstance, UI_C, ui_Font)
  Texture/  Widget_ui/  Player_ui/  Verse_device/  custom_popups/  Custom_mat/
```

- **Nessun asset sciolto** nella cartella del prodotto, e **nessuna cartella mescola tipi** (un widget tra i materiali). Il tipo si legge dal prefisso Epic: `M_`, `MI_`, `MF_` materiali, `WBP_` widget, `T_` texture, `SM_` mesh, `BP_` blueprint. I nomi senza un prefisso noto non vengono giudicati.
- **Ogni spostamento o rinominazione lascia un redirector.** L'agente esegue *Fix Up Redirectors* sulla cartella del prodotto subito dopo. Il kit trova i residui nei file e fallisce "No redirectors left in the folders", indicandone ciascuno.
- Entrambe le regole sono anche nel testo di avvio sessione dell'agente e nella skill `fab-product` (regole 12 e 13).

## Documenti: mappa e Fab affiancati

| | Progetto mappa | Prodotto Fab |
|---|---|---|
| Kit installato nel progetto | Sì | **No, mai** |
| Documenti del progetto | `Claude/docs/` (specifica, stato, roadmap, bug, mappa, handoff, diario di sviluppo) | `Documentation/` e `FabListing/` (creati da `fab_pack.py docs`) |
| Per chi sono i documenti | Per te e per gli agenti | Per il cliente e per la scheda Fab |
| Intestazioni Verse | Riepilogo, data, versione; le modifiche nel log | Stessa regola per il codice che scrivi |
| File Python e del kit nel pacchetto | Innocui | **Vietati** |

## La pagina Status di un prodotto Fab (1.123)

In un prodotto Fab la pagina Docs non mostra il percorso di una mappa. Le sue frecce sono le otto stazioni della checklist qui sotto, ciascuna con quanti controlli sono verdi; la barra sotto di esse è il verdetto (percentuale, superati, falliti, da fare, i tuoi controlli); un clic su una stazione elenca i suoi controlli con lo stato, chi li fa, la prova e che cosa fare. Un controllo fallito colora di rosso la sua stazione. Per spuntare un controllo tuo o incollare la validazione UEFN, usa la pagina Checklist.

## La pagina Checklist

Nella console di un prodotto Fab compare una scheda **Checklist** (gli altri progetti non ce l'hanno). Raggruppa ogni controllo in otto stazioni: Project, Content, Build (build Verse, validazione UEFN e le prestazioni misurate con `/performance` in una sessione di gioco), Listing, Docs (README, AUTHOR, SETTINGS, dichiarazione di scheda e di terze parti, ciascuna con il suo conteggio di TODO), Extra (calcolo della memoria e una release privata, un altro giro di validazione), Zip e Submit. Le texture vengono lette dal kit dall'editor aperto; i controlli che non si applicano (audio senza suono, device e loop di gioco senza codice Verse) si saltano da soli. Ogni riga dice che cosa ha guardato il kit e che cosa fare; l'etichetta dice chi lo controlla: il kit, l'editor (una registrazione da UEFN), tu, oppure "extra" (un controllo aggiunto dopo un rifiuto). Il verdetto mostra NOT READY finché qualcosa blocca l'upload, con una barra e la percentuale di controlli superati.

Le righe che solo tu puoi giudicare hanno una casella: spuntala quando hai fatto il controllo. Per la validazione UEFN, eseguila in UEFN con **Skip Fix-up**, copia l'output e incollalo nella casella della stazione 3; il kit conta errori e avvisi e conserva la registrazione. Avvia la pagina con `fab_lab.py console <project>`, come per le lezioni. Nel progetto non viene scritto nulla.

![Checklist](images/shot-fab.png)

## L'helper Fab (versione 1.109)

Chiedi in chat la skill **fab-product**, oppure esegui tu l'helper. Sta nel tuo profilo (`~/.claude/hooks/fab_pack.py`), mai nel progetto, e non richiede il kit nel progetto.

| Comando | Che cosa fa |
|---|---|
| `python fab_pack.py check "<project>"` | Controlla il pacchetto secondo le regole di Epic ed elenca ciò che blocca l'upload, gli avvisi e le note. I percorsi sono contati come `<ProjectName>/Content/<path>`. |
| `python fab_pack.py docs "<project>"` | Mostra quali documenti creerebbe. Aggiungi `--apply` per scriverli. |
| `python fab_pack.py grid "<images folder>" [out.png]` | Mette le immagini di una cartella (le catture per la scheda) in una griglia panoramica su sfondo neutro. Opzioni `--cols`, `--size`, `--bg`. Richiede Pillow. |
| `python fab_pack.py zip "<project>"` | Scrive `<ProjectName>.zip` accanto al progetto, con una sola cartella principale, senza `.py`, `Saved`, `Intermediate` o file del kit. Si rifiuta finché nomi o percorsi sono sbagliati. |

### Stile dei file Verse

In un prodotto Fab ogni file Verse inizia con un'intestazione manuale (che cosa fa, perché è utile, configurazione rapida, da sapere, versione e data) e chiude l'intestazione con il tuo blocco firma: autore, ASCII art e link. Salva il blocco una volta da un file finito con `python fab_pack.py signature save <file>` (viene conservato nel tuo profilo, mai in un progetto); `python fab_pack.py header <Name>` stampa una nuova intestazione con esso, e `check` avvisa quando un'intestazione manca di una parte o della firma. Questo vale solo per i prodotti Fab, non per le mappe.

### Dove vanno i file

Fab vuole il **progetto intero compresso**, quindi ogni file generato sta dentro `Content`, nella cartella che contiene gli asset del prodotto (`Content/<Product>/`). L'helper sceglie la cartella Content con più file (mai `Collections`, `Developers` o una libreria di terze parti come `VerseUIKit`); usa `--product NAME` per sceglierne un'altra. Se una versione precedente ha lasciato `Documentation/` o `FabListing/` accanto a `Content`, `docs --apply` li sposta dentro (nulla viene sovrascritto) e rinomina `third-party.md` in `third_party.md`, perché i nomi dentro l'archivio non possono contenere un trattino.

### Le due cartelle

- **`Documentation/`** (dentro `Content/<Product>/`, viaggia con il prodotto): `README.md` (configurazione e uso, con campi TODO per te), `SETTINGS.md` (generato dalle impostazioni `@editable`, dai loro valori predefiniti e dalla nota `#` sopra ciascuna, più il Summary di ogni file Verse; viene rigenerato solo finché porta ancora il marcatore di generazione, così le tue modifiche a mano restano).
- **`FabListing/`** (anch'essa dentro `Content/<Product>/`: Fab prende l'intero progetto, quindi i testi della scheda viaggiano nell'archivio; copiali nel portale): `listing.md` (titolo, descrizione, tag, dettagli tecnici), `third_party.md` (asset e librerie da dichiarare, per esempio Verse UI Kit di Epic). Le immagini della scheda si fanno a mano.

I documenti esistenti non vengono mai sovrascritti. Nulla viene scritto senza `--apply`.

### Immagini per la scheda

Fai le catture nell'editor (la skill usa le ricette, collaudate su una versione precedente di UEFN, e la protezione del lab), salvale come PNG in `FabListing/images/`, poi esegui `grid` per creare l'immagine panoramica. Epic non indica le dimensioni delle immagini: controlla le pagine Fab attuali prima di scegliere `--size`.

### Non fa parte del kit

Accorciare i percorsi troppo lunghi e controllare le licenze di terze parti si fanno a mano: `check` elenca i percorsi oltre il limite e i contenuti di terze parti, e decidi tu che cosa rinominare o dichiarare.
