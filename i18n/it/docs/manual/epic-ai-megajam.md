<!-- i18n: lang=it source=docs/manual/epic-ai-megajam.md reviewed=no srcsha=38138f06b6ff -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traduzione automatica: correzioni benvenute. Testo di riferimento in inglese: <a href="../../../../docs/manual/epic-ai-megajam.md">docs/manual/epic-ai-megajam.md</a>.</em></p>

# 2026 Epic AI MegaJam

Come il kit ti aiuta nella [2026 Epic AI MegaJam](https://itch.io/jam/2026-epic-ai-megajam), che cosa abbiamo aggiunto per essa nella versione 1.108, e che cosa chiedono le regole ufficiali di Epic a te. L'annuncio di Epic è su [unrealengine.com](https://www.unrealengine.com/news/2026-epic-ai-megajam). Questo capitolo riassume le Official Rules pubblicate il 22 ottobre 2026; sono le regole stesse a prevalere sempre, quindi leggile prima di iniziare.

## Le date, nel tuo fuso orario locale

Il contest va dalle 12:00 AM Eastern Time del 12 novembre 2026 alle 8:59 PM Eastern Time del 15 novembre 2026. A Roma sono dal 12 novembre alle 6:00 al 16 novembre alle 2:59. Il tema viene annunciato all'inizio, sulla diretta di Epic e su X. La pagina **What's new** della console ha un conto alla rovescia in tempo reale nel tuo fuso orario locale: prima fino all'inizio, poi fino alla scadenza. Le date sono una riga (`JAM`) in cima allo script di quella pagina.

## Che cosa dicono le regole sull'AI, e dove si inserisce il kit

L'AI è consentita, sia per costruire il gioco sia dentro il gioco. La regola importante riguarda i tempi:

- **Consentito prima della jam:** strumenti AI, configurazioni di agenti, impostazioni MCP, librerie di prompt e script. Questo è esattamente ciò che è il kit: installalo, impara a usarlo e provalo su una mappa di prova prima del 12 novembre.
- **Va fatto durante la jam:** tutti i contenuti del gioco, cioè gameplay, livelli e arte (gli asset di provenienza esterna, che dichiari, sono l'eccezione). Epic può chiedere i materiali AI che hai preparato o la cronologia delle versioni per verificarlo.
- **Invia una persona.** La candidatura deve essere inviata da un partecipante, non da un agente AI.
- **L'uso dell'AI non cambia il punteggio.** Quanta AI hai usato viene letto solo come contesto.

Quindi: inizia il gioco quando inizia la jam. Non portare una mappa esistente né il suo gameplay.

## In che cosa ti aiuta il kit

- **Un team di agenti** che pianificano prima, scrivono Verse e superano due revisioni prima che una modifica conti come fatta. Vedi *Il tuo team*.
- **L'MCP di UEFN, mappato, con ricette collaudate su una versione precedente di UEFN** (per ora nessuna sulla build attuale), con una protezione contro le chiamate che salvano o cancellano troppo. Vedi *Il motore MCP di UEFN*.
- **`/verse-check`** compila il progetto e segnala clean, errors o not analysed.
- **Memoria tra una sessione e l'altra** in `Claude/docs/`, e `/handoff` per una sessione nuova.
- **Skill** per Verse, device, UI, Niagara, materiali e retention. Vedi *Catalogo delle skill*.

## Che cosa abbiamo aggiunto per la jam (versione 1.108)

| Che cosa | Che cosa fa per te |
|---|---|
| Domanda sul nuovo progetto | Un progetto nuovo chiede: mappa o prodotto Fab? Una mappa riceve il kit in pochi clic. Vedi *Un progetto mappa UEFN* e *Un progetto di prodotto Fab*. |
| Intestazioni Verse senza storico | Ogni intestazione conserva un riepilogo aggiornato in inglese, la data reale e la versione. Le modifiche finiscono in un log. |
| `verse-changes.jsonl` | Una riga per modifica: file, riepilogo, motivo, esito. Alimenta il diario di sviluppo ed è una traccia di come il gioco è cresciuto durante la jam. |
| `/concept-card` | Assegna un punteggio a un'idea con i sette criteri di giudizio di Epic più fattibilità e ambito. Vedi sotto. |
| `/devlog` | Costruisce il diario di sviluppo dai log. È ciò che chiede il premio Glass Box. |
| `/jam-check` | Controlla intestazioni Verse, nomi degli asset, lunghezza dei percorsi, diario di sviluppo e concept card, poi elenca ciò che puoi confermare solo tu, ricavato dalle regole. |
| Conto alla rovescia della jam | Nella pagina What's new, nel tuo fuso orario locale, con un link alla pagina della jam. |

## Come giudicano i giudici, e come `/concept-card` lo segue

Le candidature ammesse vengono valutate su sette criteri, fino a 5 punti ciascuno: Ambition and Innovation, Use of Contest Theme, Fun Factor, Gameplay, Visuals, Level Design e Audio. Ambition and Innovation è giudicato sulla candidatura in sé, e la quantità di AI che dichiari non lo alza né lo abbassa. In caso di pareggio, le candidature in parità vengono rivalutate con Fun Factor che conta doppio.

`/concept-card` usa gli stessi sette, ciascuno con un punteggio da 1 a 5, come **70 dei suoi 100 punti**. Assegna il punteggio a ciò che l'idea può realisticamente raggiungere, non a un sogno. Il tema viene annunciato il 12 novembre, quindi prima di allora lo lasci fuori: la scheda riscala gli altri sei e dice che il tema non è ancora valutato. Un punteggio del tema di 1 significa che l'idea ignora il tema, cosa che le regole non permettono, quindi il verdetto è "scegline un'altra idea".

Gli altri **30 punti sono due controlli nostri**, 15 ciascuno: **fattibilità** (UEFN e Verse lo sanno fare davvero?) e **ambito** (5 significa piccolo, facile da finire nei giorni rimasti). I giudici non valutano questi, ma un'idea che non si può finire non vale nulla. Un 1 in uno dei due non dà mai un semplice "costruiscilo". Verdetto: 75 o più, costruiscilo; da 55 a 74, costruiscilo solo con un ambito più ridotto; sotto 55, scegline un'altra idea.

## I premi a cui puntare

Per categoria, un premio principale e un premio modificatore per candidatura. I premi principali UEFN sono $7,500, $5,000 e $2,500 per i primi tre posti. I premi modificatori da $2,500 ciascuno (Best Team $5,000) comprendono **Solo Driver** (miglior gioco di uno sviluppatore), **Best Team** (due o più), **Render Royalty** (migliori visual), **Pocket Powerhouse** (miglior gioco mobile), **Glass Box** (miglior diario di sviluppo, inviato con la candidatura) e **Walkie-Talkie** (miglior gioco UEFN narrativo con personaggi basati su LLM, realizzato con la funzione di conversazioni di UEFN). Contributi per la prosecuzione dello sviluppo fino a $50,000 possono essere offerti in seguito a discrezione di Epic e non sono premi del contest. I vincitori vengono avvisati intorno al 29 gennaio 2027.

## Che cosa consegnare, secondo le regole

- Un **codice versione privato** della tua island, creato durante il periodo del contest: la build finale che vuoi far giudicare. Non si accettano i codici dell'island live né i codici di playtest, e gli aggiornamenti successivi non vengono giudicati.
- Un **video** di 30-60 secondi di gameplay registrato, 1920x1080 o superiore.
- Tutto in **inglese**: testi di gioco, audio, il video e le informazioni della candidatura.
- Un gioco che **usa il tema**, adatto a giocatori di 13 anni e oltre (Teen), senza marchi o loghi tranne il logo Developed in Fortnite.
- Un **team da 1 a 5** persone, con nomi ed email e un referente di team, e una sola candidatura per team. I partecipanti devono avere 18 anni o più, un account Epic, e vivere in un paese ammissibile.
- **Asset di provenienza esterna (non originali)** indicati nella candidatura, con licenze che hai verificato tu stesso. Non vengono valutati, e i contenuti generati dall'AI non contano come di provenienza esterna.

## Le prime ore del giorno del tema

I passaggi sono quelli di *Una giornata di lavoro*, sezione "Iniziare un nuovo gioco: dall'idea", con in più le regole della jam.

1. **Prima del 12 novembre**: installa il kit e provalo su una mappa di prova usa e getta. Se crei il progetto vuoto che userai per la jam, tienilo vuoto: nessun gameplay, livello o arte, perché tutti i contenuti del gioco vanno fatti durante il contest. Se hai dubbi, leggi le regole.
2. **Quando viene annunciato il tema**, apri il progetto vuoto dalla sua cartella `Content`, rispondi **mappa** e lascia finire la configurazione.
3. **Chiedi idee** e dai a Claude il tema insieme a esse: o una tua ("a rhythm game inside a living museum") oppure "dammi 5 idee che usano il tema '...', abbastanza piccole per un team di due persone in tre giorni". Chiedi varianti finché due o tre ti sembrano giuste.
4. **Assegna loro un punteggio** con `/concept-card`. Ora il tema conta. Scegline una che ottenga 75 o più, oppure riduci la migliore finché non ci arriva.
5. **Fai il piano**: chiedi **project-bootstrap**, rispondi alle sue domande in poche righe, poi leggi `ROADMAP.md` e tieni solo ciò che serve alla prima versione giocabile. Metti gli extra sotto "out of scope".
6. **Costruisci**, con `/verse-check` spesso. Dedica al massimo un'ora ai passaggi da 3 a 5: i giorni che hai sono per il gioco.

## Un percorso suggerito attraverso la jam

1. **Prima del tema** (da ora fino all'11 novembre). Installa il kit, esegui `/kit-doctor`, provalo su una mappa di prova usa e getta così sai come si comportano gli agenti e la console. Non iniziare il gioco.
2. **Giorno del tema.** Esegui `/concept-card` su due o tre idee, ora con il tema valutato, e scegline una che ottenga 75 o più.
3. **Giorni di costruzione.** Pianifica in `ROADMAP`, costruisci, esegui `/verse-check` spesso. Ogni modifica finisce nel log senza lavoro extra.
4. **Prima di inviare.** Esegui `/devlog`, poi `/jam-check`, e scorri tu stesso la lista che stampa.

## Che cosa puoi confermare solo tu

Il kit controlla ciò che può vedere nei tuoi file. Non può sapere il codice versione privato, il video, le licenze o se la tua idea rispetta il tema, quindi `/jam-check` le elenca dalle regole perché tu le spunti. La parte "How AI was used" del diario di sviluppo è il tuo resoconto di ciò che hai deciso: il kit propone una bozza e tu la correggi.
