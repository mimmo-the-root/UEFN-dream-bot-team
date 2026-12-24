<!-- i18n: lang=it source=docs/manual/glossary.md reviewed=no srcsha=d761d39a07a4 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traduzione automatica: correzioni benvenute. Testo di riferimento in inglese: <a href="../../../../docs/manual/glossary.md">docs/manual/glossary.md</a>.</em></p>

# Glossario

Brevi definizioni delle parole che questo manuale usa.

## ***anonymized***
La parola che il kit scrive al posto di un identificativo personale (un nome utente di Windows, un'email, un percorso di cartella personale) in report, documenti e log, secondo il principio di minimizzazione dei dati del GDPR (Regolamento (UE) 2016/679). Negli asset binari il nome viene sovrascritto con asterischi della stessa lunghezza. Vale solo per i tuoi file, mai per gli asset creati da Epic.

## Agente
Un aiutante con un solo compito preciso e le proprie istruzioni, per esempio il coder o l'agente QA. Gli agenti sono file in `~/.claude/agents/`. Vedi [Il tuo team](ch:your-team).

## Aura
Il colore d'accento della console (sei scelte, selezionate con piccoli cubi sotto il titolo). I colori di stato non ne fanno mai parte.

## Blueprint
Ciò che il kit ha imparato su come si costruisce una mappa del tuo tipo: struttura, loop di gioco, device e i loro collegamenti, regole con i numeri osservati, ordine di costruzione. Conservato dentro la skill di genere e riscritto quando cambia la tua mappa.

## Console
La pagina web locale, su `http://127.0.0.1:8765/`, che mostra gli agenti al lavoro. Vedi [La console](ch:the-console).

## Costituzione (Constitution)
Le regole di una pagina per un gioco, scritte da `/game-plan` in `CONSTITUTION.md`: principi con il loro motivo, parole vietate, nomi e budget, e il blocco Self-healing. Un piano o un task che la viola è un problema CRITICAL. Vedi [Dall'idea a un gioco giocabile](ch:from-idea-to-game).

## Cartella Content
La cartella `Content/` di un progetto UEFN. Claude Code si avvia qui, e i file di progetto del kit stanno al suo interno.

## Curatore
Un passaggio della pipeline della community che propone quali lezioni promuovere. Il maintainer convalida ogni proposta prima di una release. Vedi [Community](ch:community).

## Doctor
`/kit-doctor`, un comando che controlla lo stato dei file del kit di un progetto.

## Drift
Il pulsante della console che fa sfumare da solo l'Aura da un colore all'altro.

## Cinque esigenze
Ciò che `/kit-doctor` controlla in un progetto: istruzioni, stato, verifica, ambito e passaggio di consegne.

## Specifica di gioco
`GAME-SPEC.md`, scritto da `/spec`: l'idea, il loop, le storie, i criteri di successo e i rischi. Dice che cos'è il gioco e perché, mai come è costruito. Non è lo stesso di `SPEC.md`, che viene dedotto dal codice esistente.

## Genere
Uno dei generi Discover ufficiali di Epic. Il kit ti chiede di confermare il genere e il tipo di mappa prima di salvare qualsiasi cosa.

## Hook
Un comando che Claude Code esegue da solo quando succede un evento, come la fine di un playtest.

## Kit
Tutto questo pacchetto: agenti, skill, regole, scheletro del progetto e console.

## Lezione
Una cosa breve e generale imparata da una mappa, con un livello di fiducia. Approvi, modifichi o rifiuti ciascuna. Vedi [Skill e lezioni](ch:skills-and-lessons).

## Loop (MVP)
Il gioco giocabile minimo in cinque righe: Action, Rule, Reward, End, Replay (perché giochi di nuovo). La prima storia della specifica è il loop stesso.

## Tipo di mappa
Un nome libero per il tipo di mappa dentro un genere, come pillars o checkpoint-race.

## MCP
Model Context Protocol, il modo in cui Claude parla con un editor UEFN in esecuzione. Il server ascolta sulla porta 8000. Vedi [Il motore MCP](ch:mcp-engine).

## Demo pilota
Chicken Roundup, un esempio completo (specifica, costituzione, piano, task, checklist del playtest) incluso nel kit. `/demo` (o `/demo --auto`) la esegue in un nuovo progetto di prova vuoto, mai nella tua mappa reale.

## Pixel wave
Una breve ondata di piccoli cubi traslucidi che passa su un pannello quando cambiano i suoi dati.

## Piano
`PLAN.md`, scritto da `/game-plan`: per ogni storia i device, i file Verse, gli asset, i passaggi manuali, l'ordine di costruzione e il task che riduce ciascun rischio.

## Piano prima di tutto
La regola per cui nessun codice viene scritto prima che sia aperto in `ROADMAP.md` un task con criteri di accettazione.

## Mappa pubblicata
Una mappa che ha un codice island dal lato di Epic. Solo le lezioni di una mappa pubblicata possono essere condivise con la community.

## Readiness
Un unico numero onesto su 100 nella pagina Score: conta solo il lavoro provato.

## Ricetta
Come ricostruire qualcosa (un device, una meccanica, un template di mappa, un materiale), passo per passo, con il suo codice Verse. Non è la stessa cosa di una lezione: una lezione è una regola breve. Vedi [Community](ch:community).

## Punto di ripristino
Un'istantanea del tuo codice Verse e dei tuoi documenti, creata con `/restore-point`.

## Second brain
Una cartella di file di testo semplice (un vault Obsidian) fuori da ogni progetto, tenuta da `second-brain-librarian`. Contiene ciò che ha funzionato, ciò che non ha funzionato, le lezioni e la knowledge propria del kit, e ogni progetto la legge. È disattivata finché non le dai una cartella. Vedi [Il second brain](ch:the-second-brain).

## Hot cache
`wiki/hot.md` nel second brain: una dozzina di righe su che cosa stai lavorando, che cosa è cambiato per ultimo e che cosa è ancora aperto. È la prima cosa letta in ogni sessione.

## Self-healing
Il kit corregge da solo i piccoli bug, solo quelli nell'elenco chiuso della costituzione (3 tentativi per bug, 10 per sessione, con un punto di ripristino e un annullamento). Tutto ciò che è più grande viene chiesto prima.

## Skill
Una cartella di knowledge che Claude legge solo quando un task ne ha bisogno. Vedi [Catalogo delle skill](ch:skill-catalog).

## Fonti consultate
La sezione della specifica e del piano che elenca ciò che il passo di studio ha usato (second brain, lezioni di genere, skill, ricette). "None found" è una risposta onesta.

## UEFN
Unreal Editor for Fortnite.

## Verse
Il linguaggio di programmazione di UEFN.
