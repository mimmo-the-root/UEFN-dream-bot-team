<!-- i18n: lang=it source=docs/manual/community.md reviewed=no srcsha=598b2c152be1 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traduzione automatica: correzioni benvenute. Testo di riferimento in inglese: <a href="../../../../docs/manual/community.md">docs/manual/community.md</a>.</em></p>

# Community

Condividi ciò che le tue mappe ti hanno insegnato, e ricevi ciò che hanno insegnato le mappe di tutti. Volontario, attivo di default (non si invia nulla finché non premi un pulsante), solo lezioni.

## Che cosa viene condiviso, e che cosa non lo è mai

Condiviso, una lezione alla volta e solo dopo che premi **Contribute**: il genere, il tipo di mappa, la sezione, e le tre righe della lezione (affermazione, condizione, azione). Il tuo nome GitHub compare nella pull request.

Mai condivisi: nomi delle mappe, codice Verse, device, blueprint, codici island, note, prove e ID dei task. Restano sul tuo computer. Il kit non invia nulla da solo.

## Solo lezioni da una mappa pubblicata

Una lezione può essere condivisa solo se è stata appresa da una mappa **pubblicata**. Il kit controlla che il progetto abbia un codice island e che Epic abbia dati pubblici per esso. Una lezione da una mappa non pubblicata resta sul tuo computer, e il pulsante Contribute dice il perché. Quando la mappa viene pubblicata, le lezioni diventano condivisibili. Il controllo è memorizzato per un giorno e viene eseguito all'avvio di una sessione; la pagina Knowledge e la pagina What's new mostrano la risposta e il motivo.

## Come contribuire

1. Nella pagina Knowledge, scheda **Community**, controlla che *Contribute to the community* sia attivo e salva il tuo nome GitHub una volta sola (finisce nel nome del file, quindi non rinomini mai nulla).
2. Apri la scheda **To share** e premi **Contribute** accanto a una lezione o a una ricetta che è *Ready*. Vedi il JSON esatto che uscirebbe dal tuo computer, e GitHub si apre con il nome del file, il titolo e la descrizione già compilati: devi solo cliccare. Ogni elemento passa dagli stessi stati: *Collected* (in attesa, il motivo è mostrato) → *Ready* → *Shared*; **Keep private** lo toglie in qualsiasi momento prima che venga condiviso (**Make shareable** lo riporta).
3. Premi **Open GitHub**. Si apre la pagina del nuovo file con la lezione già compilata. Su GitHub premi *Propose new file*. GitHub apre una pull request dal tuo account.

> **Nota** Proponendo il file accetti che la lezione anonimizzata entri a far parte del kit sotto la licenza del repository, e che il tuo nome utente venga citato.

## Che cosa succede dopo

Un controllo automatico legge la pull request: solo il tuo file di lezione, un formato valido, e una verifica contro tutto ciò che cerca di dare istruzioni a un assistente. Non viene cancellato nulla. Una lezione passa per quattro livelli: screened, hypothesis, confirmed, archived. Una singola lezione viene pubblicata come ipotesi, marcata "to verify". Due creatori diversi che inviano la stessa lezione, oppure la decisione del maintainer, la rendono confermata. Un agente curatore prepara una proposta settimanale, e il maintainer la convalida prima di una release.

Ricevi le lezioni e le ricette della community insieme agli aggiornamenti del kit. Aspettano nella scheda **To approve** della tua pagina Knowledge, come le tue: non viene usato nulla finché non le approvi, e un elemento approvato esce dalla lista. Una ricetta contiene codice Verse scritto da altre persone, quindi leggila prima di approvarla.

## Ricette

Una **ricetta** è come ricostruire qualcosa (un device, una meccanica, un template di mappa, un materiale), passo per passo, con il suo codice Verse. Il kit prepara da solo le tue ricette a partire dal codice Verse delle tue mappe e dei tuoi prodotti Fab. Una ricetta entra nel kit da sola (pubblica, con il suo codice, sotto la licenza del repository) a meno che tu non prema **Keep private** in **To share**. Una ricetta che hai condiviso può essere inviata alla community allo stesso modo di una lezione, e una che arriva dalla community viene controllata alla ricerca di link, segreti e di tutto ciò che dà istruzioni a un assistente.

## Per il maintainer

Il maintainer non invia le sue lezioni e ricette tramite GitHub. `publish.ps1` le prende direttamente dal suo profilo: le ricette che non ha tenuto private entrano nelle ricette ufficiali, e le lezioni che non ha tenuto private diventano pacchetti di community del repo (`genre/<skill>/community/`). Entrambi sono controllati sulla privacy, e un file con rilievi viene saltato e segnalato. Una tua skill che non è ancora nel kit entra per intero alla release (la scheda Knowledge la segna *new*); una che è già lì riceve solo le sue lezioni. Dopo la release, gli utenti le ricevono in **To approve**. Nella scheda Lessons la colonna *In the kit* e il filtro *Not in the kit yet* mostrano ciò che è già uscito.

## Reputazione

Il tuo nome utente compare sulle tue lezioni. Il punteggio cresce quando le tue lezioni vengono confermate (3 punti, e 1 in più per ogni altro creatore che ha inviato la stessa lezione) e cala quando una viene revocata (5 punti). I nuovi nomi utente partono da zero e ricevono i controlli più severi. Non ci sono livelli né badge, solo il punteggio.

## Segnalare una lezione sbagliata

Usa **Submit an issue** nella pagina What's new, oppure il modulo *Wrong community lesson* su GitHub. Una lezione sbagliata o non sicura viene revocata e lascia le skill di tutti al prossimo aggiornamento.

## Correggere una traduzione

Nella pagina Skills, sezione **Community**, **Correggi un testo** propone una frase migliore per un'etichetta dell'interfaccia o un testo del manuale, in qualsiasi lingua del kit. Vedi esattamente cosa viene inviato, poi apri GitHub con il tuo account; nulla parte da solo e il manutentore approva prima della pubblicazione.
