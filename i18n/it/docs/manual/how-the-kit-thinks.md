<!-- i18n: lang=it source=docs/manual/how-the-kit-thinks.md reviewed=no srcsha=8ed073c6872a -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traduzione automatica: correzioni benvenute. Testo di riferimento in inglese: <a href="../../../../docs/manual/how-the-kit-thinks.md">docs/manual/how-the-kit-thinks.md</a>.</em></p>

# Come ragiona il kit

**Non rendere migliore la domanda. Rendi migliore il contesto che la circonda.**

![Raccontagli il tuo sogno](images/01-tell-it-your-dream.png)

*Hacking*, nel suo primo e miglior significato, è rendere un sistema migliore, ancora e ancora, finché è silenziosamente perfetto. Trovi la piccola modifica intelligente che fa sparire un'intera famiglia di problemi. Dream Bot Team è questo, puntato su una sola domanda:

**Come può un'AI costruire una vera mappa Fortnite, ed essere affidabile per farlo?**

Questa pagina è la risposta completa. La puoi leggere in cinque minuti.

---

## 1. Quattro passi, dal desiderio a un laboratorio che impara

La maggior parte dei setup AI "a guida autonoma" nasconde un segreto: **sei tu il ciclo.** Lei scrive, tu leggi. Lei dice "fatto", tu controlli. Si rompe qualcosa, lo spieghi tu. Poi digiti di nuovo.

Il kit sposta quel lavoro, passo dopo passo, da te al sistema. Ci sono quattro passi, e ognuno esiste perché il precedente si rompe in un modo prevedibile.

| Passo | Cosa dà | Cosa si rompe, quindi serve il passo successivo |
|---|---|---|
| 1. Prompt | Un tentativo: chiedi, risponde. Sei tu l'intero programma | Sei il collo di bottiglia: leggi, controlli, spieghi |
| 2. Loop | Provi, controlli, riprovi. Un test che può fallire, scritto prima del lavoro; e un feedback che dice "mi aspettavo questo, ho visto quello, questo è già stato provato" | Ogni controllo è giusto, ma l'aiutante non ha un posto sicuro dove lavorare e nulla da ricordare |
| 3. Harness | Il sistema attorno all'aiutante. **Mani** (ogni strumento dell'editor), **memoria** (piano, appunti e decisioni sono file, più una **second brain**: un wiki condiviso da ogni progetto, con ciò che ha funzionato, le lezioni e la conoscenza del kit stesso), **muri** (limiti che tengono anche quando l'aiutante sbaglia), **forma** (il lavoro come un percorso con i pezzi affiancati) e **gate** (il lavoro approvato è congelato; intervieni solo dove annullare è impossibile) | Lo stesso errore torna la settimana dopo |
| 4. Impara | Un errore diventa una regola, nel passo giusto. Ciò che ha funzionato viene scritto una volta nella second brain. Lo stesso errore non torna più | Niente: è il passo che tiene onesti gli altri tre |

Sotto, una persona svolge tranquillamente tre compiti che il sistema dovrebbe fare: *dare un posto dove lavorare* (l'harness), *dire se ha fatto bene* (il loop) e *decidere cosa succede dopo* (il grafo). Nell'immagine il terzo passo contiene il posto di lavoro e ciò che viene dopo.

Un desiderio è "per favore non toccare quel file". Un **muro** è un permesso che l'aiutante non ha. Noi costruiamo muri.

Il controllo è l'idea più forte del passo Loop. Ordina ogni prova per quanto è difficile da falsificare: una build che passa e un valore letto di nuovo dall'editor sono forti; "sono sicuro" è il più debole. E un controllo che già passa prima del lavoro non prova nulla: devi vederlo fallire almeno una volta. Se non sai dire cosa significa "verde", scriverlo *è* la specifica.

![Quattro passi verso la magia](images/06-four-steps-to-magic.png)

### Dove si trova Dream Bot Team, onestamente

- **1. Prompt:** è dove inizia ogni mappa, mai dove finisce. `/spec` trasforma un desiderio semplice in una specifica, e nulla di ciò che viene dopo dipende dal fatto che tu digiti di nuovo.
- **2. Loop:** forte sui controlli (build, rilettura dall'editor, scansioni, due revisori). In crescita sul feedback: un fallimento dovrebbe dire cosa era atteso, cosa si è visto e cosa è già stato provato, e lo stesso fallimento due volte significa fermarsi e chiederti. Entrambi i revisori leggono `REVIEW.md` quando il progetto ne ha uno, e `tools/learn_from_runs.py` (nel repository del kit) prepara proposte dai fallimenti che si ripetono, senza cambiare nessuna regola.
- **3. Harness:** forte. Ogni strumento dell'editor è mappato; piano, appunti e decisioni sono file; nulla viene mai cancellato; una casella postale separa il pianificatore dal worker; il percorso dall'idea alla consegna è già un grafo con un unico gate umano. Prossimo passo: più lavoro affiancato, e gate dimensionati dal prezzo dell'annullamento (vedi sotto).
- **4. Impara:** le lezioni vengono proposte, approvate da te e conservate. Prossimo passo: ogni lezione dice quale passo corregge.

**Una nuova domanda cambia un tentativo. Un laboratorio migliore cambia ogni tentativo.**

---

## 2. Da dove viene: il loop della startup Lean UX

Le startup hanno un problema che conosciamo bene: nessuno sa ancora cosa vogliono davvero le persone. Nel corso degli anni sono state sovrapposte quattro idee per affrontarlo. Ognuna risponde a una domanda, e insieme formano un loop.

- **Capire (Design Thinking).** Parti da una persona reale e da un dolore reale, prima di qualsiasi soluzione. Chiedi, osservi, annoti cosa fa male. *Per chi è? Cosa dà fastidio?*
- **Provare in piccolo (Lean UX e Lean Startup).** Tratta ogni idea come un'ipotesi. Costruisci la cosa più piccola che può dimostrare giusta o sbagliata l'idea (il *minimum viable product*, l'MVP), mettila davanti a persone vere e guarda cosa fanno, non cosa dicono. Eric Ries lo chiamava *build, measure, learn*; Jeff Gothelf e Josh Seiden lo chiamano *think, make, check*. Se la risposta è "no", cambi direzione (un *pivot*) invece di difendere l'idea.
- **Passi brevi (Agile).** Lavori in cicli brevi, così qualcosa di utilizzabile esiste sempre e ogni ciclo è un po' meglio del precedente.
- **Crescere (Growth hacking).** Quando funziona, guardi come le persone lo trovano, lo provano, tornano, lo sostengono e lo raccontano agli amici (le "pirate metrics", AARRR), e migliori quei numeri uno alla volta.

![Il loop che abbiamo preso in prestito](images/11-the-loop-we-borrowed.png)

Questo è il loop. Non è una linea retta: torna indietro, ogni volta con qualcosa di imparato.

### Cosa ne abbiamo fatto

Non abbiamo copiato un metodo. Per quattro mesi abbiamo letto, studiato e confrontato altri progetti e metodi, provato le idee su mappe vere, misurato cosa è successo, buttato ciò che non funzionava e adattato ciò che funzionava. Molti pezzi vengono dal buon lavoro di altri; dove abbiamo adattato qualcosa direttamente, le note di terze parti lo dicono. Ciò che è nostro è l'adattamento: il loop qui sopra, rifatto per un lavoro molto preciso, **costruire una mappa Fortnite con l'AI ed essere in grado di fidarsene**. Ogni passo del loop ha uno strumento, un controllo e un posto dove dici sì. Per quanto ne sappiamo, nient'altro mette l'intero loop in un unico posto per le mappe UEFN.

---

## 3. Cosa ti dà il kit, dall'idea all'MVP e oltre

![Cosa ti dà il kit](images/12-from-idea-to-mvp-and-beyond.png)

| Fase | Cosa fa il kit | Cosa fai tu |
|---|---|---|
| **1. Idea** (capire) | `/spec` propone tre idee (o parte dalla tua), le valuta, chiede il minimo, scrive il loop del gioco in cinque righe e i criteri misurabili. Le lezioni di genere delle mappe precedenti, e la tua second brain se ne tieni una, guidano le domande. | Scegli l'idea, conferma il genere, un'approvazione |
| **2. Piano** (provare in piccolo, su carta) | `/game-plan` scrive i principi e il piano, `/task-list` lo taglia in piccoli task che portano ciascuno un controllo, `/consistency` trova le contraddizioni prima che esista qualsiasi codice. | Un'approvazione |
| **3. Build** (provare in piccolo, per davvero) | Un aiutante scrive il codice, due cercano di romperlo. Ogni strumento dell'editor è mappato e le ricette sono state provate su un editor vivo di un UEFN precedente; nessuna è ancora provata sulla build attuale, quindi vengono riprodotte qui. `/environment` costruisce lo scenario ed elenca ciò che solo una persona può fare. | Collega le poche cose che gli strumenti non raggiungono |
| **4. Gioco: l'MVP** (controllo) | `/demo` percorre l'intero cammino su un gioco pilota. La checklist di playtest viene dalla tua specifica, con una parte "Rompi il gioco" (nessuno nel round, un giocatore che esce, un pareggio, l'ultimo secondo). `/delivery` è l'ultimo gate. | Gioca un round, dì cosa hai visto, spunta il gate tu stesso |
| **5. Migliorare** (passi brevi, ancora e ancora) | `/audit` corregge da solo i bug piccoli e ti porta quelli seri. La pagina Punteggio confronta il gioco con il suo piano e finisce in un numero onesto, la Prontezza. `/kit-doctor` controlla i cinque bisogni del progetto. Ogni errore diventa una lezione che approvi, e ciò che ha funzionato va nella second brain. | Decidi sui rilievi seri, approva le lezioni |
| **6. Crescere** | Skill per ciò che viene dopo il lancio: analytics, ritenzione e game design, concorrenti, titoli e descrizioni, miniature, note di aggiornamento, trailer, un piano di lancio. La pagina Statistiche legge i dati pubblici una volta pubblicata la mappa. Una modalità Fab controlla e documenta i prodotti che vendi. | Pubblica, e decidi cosa cambiare dopo |

I passi da 1 a 4 sono la strada verso l'MVP. I passi 5 e 6 sono il loop che gira di nuovo, tante volte quante il gioco merita.

> **Questo è il primo traguardo, non la fine.** Oggi il kit porta un'idea a un MVP giocabile e ti dà ciò che serve per continuare a migliorarlo. Non ci fermiamo qui: ogni mappa insegna qualcosa al kit, ogni release dice cosa è stato davvero eseguito su un editor vivo e cosa è stato solo controllato offline, e continuiamo a migliorarlo.

---

## 4. L'idea intera in un'immagine

1. **Tu** porti il sogno, le scelte e ciò che solo una persona può fare.
2. **Il piano** dice cosa significa "fatto", scritto per primo.
3. **Il team** di 35 aiutanti fa il lavoro, un compito ciascuno.
4. **L'editor** è il posto dove ogni strumento è noto e ogni trucco è stato provato davvero.
5. **La prova** viene dall'editor: costruito, riletto, controllato, giocato.
6. **Il tuo sì**: solo tu spunti la casella.
7. **Le lezioni** vengono conservate per la mappa successiva, e il piano successivo parte da lì.

In una frase: **tu dici cosa significa "fatto", il team costruisce, l'editor lo prova, tu dici sì, e il kit ricorda.**

![Incontra la tua squadra dei sogni](images/02-meet-your-dream-team.png)

---

## 5. Le scelte, e perché ognuna è semplice

Ogni scelta qui sotto rimuove un problema. Non si limita a gestirlo.

### "Fatto" va mostrato, non detto

Un aiutante può dire "finito" ed essere in errore. Quindi nulla conta come fatto finché l'editor stesso non lo mostra: il codice si compila, il valore viene riletto, il controllo non trova nulla di sbagliato. Il team propone. L'editor decide.

![Fatto non è prova](images/08-done-is-not-proof.png)

### Chi costruisce non controlla mai

L'aiutante che scrive il lavoro non lo revisiona mai. Altri due cercano di trovare ciò che non va. Il controllo è un tentativo onesto di rompere il lavoro, non un secondo sguardo amichevole.

### Sei tu al comando, solo dove conta

Il gate dipende dal **prezzo dell'annullamento**, non da quanto l'aiutante si sente sicuro. Leggere è gratuito. Cambiare ti viene mostrato. Pubblicare richiede il tuo sì. Cancellare non accade mai: le cose vengono parcheggiate in una cartella sicura, e decidi tu. La tabella è la regola:

| Prezzo dell'annullamento | Condizione per la consegna | Prova |
|---|---|---|
| Un clic | bastano i controlli verdi | PASS dell'accettazione e rilettura del file modificato |
| Serve una pulizia | controlli verdi, più traccia e un secondo parere | atteso / visto / vicoli ciechi, hash congelato dell'artefatto, PASS di un revisore indipendente |
| Nessun annullamento (pubblicare, cancellare, inviare, denaro) | solo decisione del proprietario | un sì esplicito registrato in DECISIONS.md o nella casella in uscita della relay |

Tu sei la parte più lenta e più preziosa del sistema, quindi ti mettiamo solo dove un errore non si può riprendere indietro.

![Sei tu al comando](images/09-you-stay-in-charge.png)

### Tutto è un file

Il piano, gli appunti, la checklist, le decisioni sono file di testo semplice. Puoi aprirne ognuno. Non c'è nessuna memoria nascosta e nulla di importante vive solo in una chat. Ciò che il team sa, lo puoi leggere. Ciò che spunti, il team lo legge.

![Tutto è un file](images/07-everything-is-a-file.png)

### Una casella postale tra due posti

Il pianificatore può stare lontano. Il worker sta accanto all'editor. In mezzo c'è una cartella, come una casella postale: un lato lascia una lettera, l'altro risponde. È la cosa più semplice che funziona attraverso una rete, un portatile e un telefono.

![Una casella postale tra due mondi](images/10-a-mailbox-between-two-worlds.png)

### Lo stesso errore mai due volte

Quando qualcosa va storto, il kit propone una lezione. Tu la approvi. Resta privata di default. Una risposta corretta aiuta una sola esecuzione. Un sistema corretto aiuta ogni esecuzione.

![Cresce con te](images/05-it-grows-with-you.png)

### La second brain: dove il kit conserva ciò che sa

Ogni nuova chat parte da zero. La risposta del kit è una **second brain**: una cartella di file di testo semplice, fuori da qualsiasi progetto, che gli aiutanti leggono e anche scrivono. La sessione successiva, e la mappa successiva, ripartono da dove si era fermata l'ultima.

![La second brain](images/13-the-second-brain.png)

Contiene ciò che ha funzionato (un pickup, un timer del round, un pannello del punteggio in Verse), ciò che non ha funzionato (conservato come prova contraria), le lezioni di ogni mappa e **la conoscenza del kit stesso**, quindi la second brain che legge Cod già sa come funziona il kit. Un hook mette la breve cache `wiki/hot.md` davanti agli aiutanti all'inizio di una sessione; leggono in un ordine fisso (hot, indice, argomento, pagina) e mai per una semplice domanda di codice; e script semplici, che non costano token, controllano ogni pagina: link rotti, fonti modificate dopo essere state acquisite, e ogni affermazione citata deve esistere parola per parola nella sua fonte. Quei controlli provano che una pagina copia la sua fonte, non che la fonte sia giusta, quindi i disaccordi vengono scritti invece di essere smussati. È spenta finché non le dai una cartella, e il kit funziona anche senza. La storia completa, con i cinque passi per attivarla e i controlli gratuiti, è in [La second brain](ch:the-second-brain).

### Lo schermo è vivo

Uno schermo fermo non ti dice se il sistema funziona o è bloccato. Quindi gli schermi *pulsano*. Ogni aiutante si accende mentre lavora, le frecce respirano, un passo finito diventa verde da solo. Ti fidi di ciò che vedi vivere. L'impulso è leggero ed economico: per chi chiede meno movimento, tutto ciò che si muove si ferma e resta solo la luce, e un interruttore nell'intestazione riporta il movimento.

![Un sistema che respira](images/03-a-system-that-breathes.png)

---

## 6. Il nostro modo di lavorare

Non scriviamo un piano gigantesco e costruiamo per mesi. Lavoriamo in brevi cicli su una mappa vera, e lasciamo che la mappa insegni al kit.

1. **Fallo girare su una mappa vera.** La mappa della fattoria è il nostro esperimento.
2. **Osserva dove fa male.** Se il proprietario non riesce a capire come si gioca, il gioco ha un difetto. Se il proprietario legge una parola che non capisce, il kit ha un difetto.
3. **Correggi il laboratorio, non il sintomo.** La correzione diventa una regola, un controllo o una lezione, così non può tornare.
4. **Tienilo piccolo.** Ciò che non si guadagna più il suo posto se ne va. Il laboratorio migliore è quello più piccolo che chiude il divario tra ciò che volevi e ciò che è stato provato.

Questo è *lean*, un livello più in alto. Lean Startup costruisce, misura e impara sul **prodotto**. Qui lo stesso loop gira sulla **fabbrica che costruisce il prodotto**: ogni mappa è un esperimento sul laboratorio. Dalla linea Toyota teniamo l'abitudine di fermarsi al primo difetto e costruire la qualità dentro, invece di controllare alla fine. Dal mondo degli hacker teniamo il gusto: una buona correzione è piccola, chiara, e uccide un'intera famiglia di problemi.

Una demo è la prova onesta più piccola: un giro pulito attraverso ogni fase, senza nulla che tu debba riparare.

---

### Un controllo che non poteva guardare non è un superamento

Ogni gate, punteggio e revisione del kit ha una terza risposta accanto a "superato" e "fallito": **non valutato**. Vuol dire che il controllo non ha potuto girare (nessuna scansione, nessun input, nulla che lo misuri), e vale più di un superamento, perché una parte che nessuno ha guardato non è stata dimostrata buona. Un passo saltato lo dice nell'output, un valore mancante non diventa mai quello comodo, e un'affermazione che il kit non riesce a documentare viene scritta come lacuna e non riempita dalla memoria. La stessa idea sta dietro a "Fatto non è prova" e a "costruito, non giocato".

## 7. Cosa siamo, e cosa non siamo

Altri hanno preso una fetta di questa idea e l'hanno approfondita: uno strato che scrive le proprie skill dalle sessioni reali, un metodo che misura prima di semplificare un team di agenti, una libreria di gusto di design trasformata in skill. Buon lavoro. Abbiamo imparato da tutto questo.

Dream Bot Team è **l'intero loop, in un unico posto, con una persona dentro il loop**: concordare cosa significa fatto, costruire, dimostrare, chiederti, imparare. Per le mappe Fortnite.

Siamo anche onesti sui limiti. Non si valuta ancora su un insieme fisso di test. L'apprendimento richiede la tua approvazione. Alcune impostazioni dell'editor non sono raggiungibili dagli strumenti, quindi una persona le imposta a mano. Ogni release dice cosa è stato davvero eseguito su un editor vivo e cosa è stato solo controllato offline.

---

## 8. Dove andare dopo

- **Leggi la storia:** [il manifesto](https://github.com/mimmo-the-root/UEFN-dream-bot-team/blob/main/docs/MANIFESTO.md).
- **Provalo in dieci minuti:** [avvio rapido](ch:quick-start).
- **Dall'idea a un gioco giocabile:** [il percorso guidato](ch:from-idea-to-game).
- **Guardalo lavorare:** [la console](ch:the-console).
- **Come impara:** [skill e lezioni](ch:skills-and-lessons).
- **Perché esiste una regola:** [le decisioni registrate](https://github.com/mimmo-the-root/UEFN-dream-bot-team/tree/main/docs/adr).

**Questo è il primo traguardo, non la fine.** Il kit cresce con ogni mappa, e noi con lui. Continuiamo a migliorarlo.

L'obiettivo non è mai stato un sistema che non ha bisogno di te. È un sistema che ha bisogno di te una volta, nel posto giusto.

*Il modello porta l'intelligenza. Il laboratorio porta la struttura. Insieme costruiscono mappe di cui ti puoi fidare.*
