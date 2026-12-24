<!-- i18n: lang=it source=docs/manual/free-models.md reviewed=no srcsha=79143896eef6 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traduzione automatica: correzioni benvenute. Testo di riferimento in inglese: <a href="../../../../docs/manual/free-models.md">docs/manual/free-models.md</a>.</em></p>

# Modelli gratuiti e 24/7

Il Dream Router è un piccolo programma sul tuo PC che permette a Cod di lavorare con modelli AI gratuiti: sempre, oppure solo quando il tuo piano Claude è al limite. Si avvia e si ferma insieme a Cod da solo, e un guardiano lo riavvia se mai si ferma.

## Le quattro modalità

Scegline una nella pagina della console **Modelli**. Vale per la prossima sessione di Cod, comunque la avvii.

| Modalità | Cosa succede | Il tuo piano Claude |
|---|---|---|
| **Mixed (plan then free)** (predefinita) | Cod lavora con il tuo piano; al limite passa ai modelli gratuiti nella stessa sessione. I task di livello 3 aspettano (in pausa) | Usato per primo; il router passa a Claude la richiesta e il login di Claude Code senza modifiche |
| **Paid (plan)** | Solo il tuo piano Claude; nessun modello gratuito | Sempre usato |
| **Safe** | Lavoro su modelli gratuiti; solo il controllo di sicurezza usa il tuo piano, altrimenti un verdetto locale | Solo per il controllo di sicurezza |
| **Free** | Solo modelli gratuiti | Mai usato |

**La modalità scelta resta (1.124.97).** Il router conserva l'ultima modalità valida in `last-mode.json`, accanto a `routing.json`. Se `routing.json` manca, è vuoto, scritto a metà o occupato per un momento, oppure il router si riavvia, la modalità che hai scelto resta; solo un'installazione completamente nuova parte da quella predefinita. Ogni cambio di modalità e ogni ripiego viene scritto, una riga per volta, in `mode-changes.jsonl` nella cartella del router (ora, vecchia, nuova, motivo, chi l'ha chiesto; mai una chiave o un prompt).

Il router scrive la modalità scelta nell'`env` delle impostazioni di Claude Code (`%USERPROFILE%\.claude\settings.json`): solo i valori che gli servono, una copia viene conservata come `settings.json.dream-router.bak`, e ciò che hai impostato tu resta intatto.

**Mixed (plan then free)** manda il login del tuo piano attraverso un programma sul tuo PC. I termini del piano di Claude limitano l'uso delle sue credenziali fuori dalle app di Anthropic: la scelta è tua.

## Cosa ti serve

1. Account gratuiti presso alcuni fornitori. Ognuno ti dà una **chiave API**: una lunga password che il router usa per chiamare i loro modelli gratuiti. Nessun abbonamento, nessuna carta.

| Fornitore | Dove prendere la chiave | Note |
|---|---|---|
| Google Gemini | https://aistudio.google.com/apikey | la chiave inizia con `AIza`; una quota giornaliera |
| Z.ai | https://z.ai/manage-apikey/apikey-list | si usano solo i modelli GLM Flash gratuiti |
| NVIDIA | https://build.nvidia.com/settings/api-keys | la chiave inizia con `nvapi-`; l'uso gratuito è per valutazione; lento con richieste grandi |
| OpenRouter | https://openrouter.ai/keys | modelli `:free`, 50 richieste al giorno |
| Kilo Gateway | nessuna chiave necessaria | modelli gratuiti; i prompt possono essere registrati |
| LLM7.io | https://dash.llm7.io (token gratuito, richiesto dal 2026) | |
| DeepSeek (a pagamento, economico) | https://platform.deepseek.com/api_keys | non gratuito: circa 0,30 USD per milione di token in ingresso; non è nella catena gratuita, quindi le modalità gratuite non lo usano mai |
| Groq | https://console.groq.com/keys | solo richieste piccole rientrano nel suo limite gratuito |
| Ollama Cloud | https://ollama.com/settings/keys | ultimo nell'ordine: il suo piano gratuito ha risposto "add credits" per ogni modello nel nostro test |
| Cohere | https://dashboard.cohere.com/api-keys | chiave di prova: circa 20 richieste al minuto e 1.000 al mese; solo modelli Command |
| Cloudflare Workers AI | https://dash.cloudflare.com/profile/api-tokens | basta il token da solo (l'account viene trovato da solo); anche `ACCOUNT_ID:TOKEN` funziona |
| api.airforce | https://api.airforce/ | solo i suoi modelli `:free` |
| OrcaRouter | https://www.orcarouter.ai/ | solo `orcarouter/free` |
| ZenMux (a pagamento) | https://zenmux.ai | pay-as-you-go a token; non è nella catena gratuita, come DeepSeek |

2. Esegui `update-my-profile.cmd` una volta (e dopo ogni aggiornamento del kit), così il router entra nel tuo profilo.

## Avvialo

Niente da avviare a mano: quando parte Cod, il kit avvia il **guardiano** del router, che avvia il router, lo riavvia se si ferma e sostituisce una versione più vecchia dopo un aggiornamento. Quando chiudi l'ultima sessione di Cod, anche il router si ferma. `dream-router.cmd` (in `%USERPROFILE%\.claude\hooks`) lo riavvia a mano se mai ne hai bisogno.

Apri la console, pagina **Modelli**, incolla ogni chiave nella sua casella e premi **Salva** (le chiavi vengono salvate solo su questo PC, in `%USERPROFILE%\.dream-router\keys.env`, mostrate con gli ultimi 4 caratteri). Il router verifica ogni chiave quando parte, ogni 30 minuti e dopo che ne salvi una; **Verifica chiavi** le verifica subito. Un fornitore è verde quando la sua chiave funziona, grigio mentre viene controllata, rosso con il motivo quando non funziona.

## La pagina Modelli

- **Modelli gratuiti**: accende o spegne il router. **Come lavora Cod**: le quattro modalità qui sopra.
- **Fornitori e chiavi**: quali fornitori sono pronti, in pausa (e quando tornano) o non funzionanti, il modello che ognuno usa e le caselle delle chiavi. **Kilo Gateway è sempre la prima scheda** (i conteggi dei modelli di ogni scheda sono sui modelli che il fornitore elenca adesso: funzionanti, non funzionanti e non testati si sommano al numero elencato; un modello uscito dall'elenco non viene conteggiato), con un bordo ciano e l'etichetta "Nessuna chiave necessaria - inizia qui": funziona senza chiave e i suoi modelli gratuiti vengono trovati da soli; finché nessun altro fornitore ha una chiave, la scheda dice anche "Aggiungi una chiave di fornitore per sbloccare altri modelli."
- **Modelli usati nelle ultime 72 ore** (8 per pagina): ogni modello compare mentre lavora, con una barra dei suoi token, i più usati per primi. Il tuo piano appare come `claude-plan`. Se l'elenco resta vuoto anche se Cod ha girato, il file `usage-72h.json` del router potrebbe essere danneggiato (dopo un'interruzione di corrente): dalla 1.124.85 il router lo mette da parte come `usage-72h.json.bad-<ora>` e ne avvia uno nuovo da solo (riavvia il router una volta per caricarlo).
- **Dove vanno i token**: per ogni richiesta di Claude Code, quanto sono istruzioni, strumenti e conversazione, e per l'ultima richiesta quanti strumenti UEFN sono stati inviati e quali ha caricato la ricerca degli strumenti.
- **Ultimi errori**: quale fornitore e modello hanno fallito, il messaggio del fornitore e quanto era grande la richiesta.
- **Salute dei modelli** (1.124.60): una tabella con una riga per modello gratuito: funzionante, in errore o non ancora testato, perché è fallito (limite raggiunto, non gratuito, sparito, problema del server, troppo lento), quando viene testato la prossima volta e con quale frequenza risponde bene. **Verifica chiavi** registra qui anche i suoi risultati. Un modello che si scopre a pagamento viene segnato come permanente e non viene mai più provato.
- **I totali** (1.124.120): i chip sopra la tabella sommano il numero di modelli offerti nella riga in alto: funzionanti + in errore + a pagamento + serve chiave + non testati. Si conta solo ciò che i fornitori mostrati elencano oggi (i vecchi record restano sul disco); un modello elencato mai testato conta come non testato. **Test in ritardo** dice quanti aspettano il custode, che fa un numero limitato di chiamate al giorno.

Un piccolo aiutante, il **custode dei modelli**, controlla i modelli gratuiti lentamente in background, uno alla volta, con pause tra i fornitori. Rifiuta un modello a pagamento o a prezzo sconosciuto prima che parta qualsiasi richiesta, quindi il controllo non costa mai denaro. L'elenco dei fornitori gratuiti ammessi (indirizzi e prezzi) sta in un file catalogo. Quando il team invia lavoro a un modello gratuito, ne sceglie uno sano e distribuisce i lavori paralleli su fornitori diversi, così non finiscono tutti contro lo stesso limite.

### Il custode funziona da solo (1.124.77)

L'interruttore **Custode** in cima a *Fornitori e chiavi* accende o spegne il custode dei modelli. È **acceso di default**, in ogni modalità del router (gratis, misto e a pagamento), e usa solo modelli gratuiti. Quando è acceso, un piccolo processo separato (`python tools/model_keeper.py loop --lab <cartella Claude>`) controlla un modello gratuito ogni 10 minuti, e basta: nessun pacchetto, nessuna pipeline, nessun lavoro, quindi continua a girare anche quando la pipeline è ferma. La riga accanto all'interruttore dice se è in esecuzione, quando ha girato l'ultima volta, quando gira la prossima e quante chiamate ha fatto oggi su 100.

Cosa non farà mai: chiamare un fornitore a pagamento o un modello non gratuito (`is_free` e l'elenco dei fornitori a pagamento decidono prima di qualsiasi richiesta), fare più di 100 chiamate al giorno (il numero è nel codice; il comando può solo abbassarlo), chiamare due volte lo stesso fornitore entro 2 minuti, o continuare a chiamare un fornitore che ha smesso di rispondere. Non aspetta che i tuoi agenti siano fermi. Gira in ogni modalità del router (a pagamento, misto, gratis), perché chiama solo modelli gratuiti, e ignora `Claude/STOP`, che appartiene alla pipeline: solo `Claude/KEEPER-STOP` lo ferma (l'interruttore crea e rimuove quel file). All'avvio cancella anche le voci di `lockout.json` e `pauses.json` il cui tempo è già passato. Un solo custode alla volta gira per progetto (un file di lock in `Claude/logs`).

**Per spegnerlo:** premi l'interruttore Custode nella pagina Modelli, oppure crea il file `Claude/KEEPER-STOP` (ferma il ciclo entro pochi secondi; cancella il file e riparte alla prossima sessione). **Quanto costa:** niente; fa solo sonde gratuite, un giro ogni 10 minuti e al massimo 100 chiamate al giorno. Il custode è **acceso di default** (1.124.79): un progetto senza l'impostazione conta come acceso, e solo un `false` esplicito (interruttore spento) oppure `Claude/KEEPER-STOP` lo ferma. L'interruttore è salvato come `model_keeper.enabled` in `Claude/config/kit-settings.json`. Ad ogni avvio di sessione `ensure-keeper.ps1` avvia il ciclo. Trova lo script in `~/.claude/kit-template/tools`, dove `update-my-profile.cmd` mette `model_keeper.py` e i moduli di cui ha bisogno; `model_keeper.script` serve solo per una posizione personalizzata.

**Trova da solo i modelli gratuiti** (1.124.81): una volta al giorno, e all'avvio quando nulla funziona, il custode legge l'elenco dei modelli di ogni fornitore utilizzabile (Kilo non richiede chiave; gli altri una volta che la loro chiave è in `keys.env`, e una chiave che aggiungi viene presa al giro successivo). Legge solo l'elenco, non chiama mai un modello per questo, e rispetta il limite di 100 chiamate al giorno. Un modello viene aggiunto come "mai testato" solo se è gratuito (prezzo zero, un nome `:free`, oppure una regola gratuita nel catalogo) e l'elenco dice che risponde solo in testo. Se un elenco non dice cosa produce un modello, il modello viene lasciato fuori. Anche un modello la cui lista si contraddice (prezzo zero ma segnato come non gratuito, o il contrario) viene lasciato fuori, a meno che il nome finisca con `:free` o il catalogo abbia una regola gratuita per lui. La pagina Modelli mostra "Scopro modelli gratuiti: X di Y controllati, Z funzionanti", e "Aggiungi una chiave di fornitore per trovarne di più" quando non hai ancora nessuna chiave.

**Quale modello prova dopo** (1.124.79): prima quelli mai testati, poi quelli funzionanti da aggiornare (dal più vecchio), poi quelli falliti. Un modello trovato dalla scansione viene chiamato all'indirizzo del suo fornitore come qualsiasi modello del catalogo. Un modello fallito aspetta 1 ora, raddoppiata a ogni fallimento di fila, fino a 24 ore. Un modello che risponde "non trovato" (404 o 410) tre volte di fila viene messo da parte finché la scansione non lo elenca di nuovo. **Gratuito o a pagamento** viene stabilito ogni volta dal catalogo e dall'elenco del fornitore, mai da un flag salvato; un modello senza informazioni sul prezzo è sconosciuto e non viene chiamato.

**La catena gratuita** (1.124.77): DeepSeek e ZenMux (pagamento a token) non sono più nella catena dei fornitori gratuiti del router, e le modalità gratuite non li usano mai; restano definiti per la modalità a pagamento. La catena ora sono i dodici fornitori gratuiti.

## Come il router risparmia token e tiene Cod al lavoro

- **Quando ogni modello gratuito è occupato insieme** (tutte le quote usate per un po'), il router non si arrende: tiene la richiesta e riprova ogni fornitore ogni 3 minuti (prima quando la pausa di uno finisce). Se Claude Code si arrende comunque dopo i suoi tentativi, un hook scrive ogni 3 minuti una breve "continue" nella sessione finché un modello risponde: Cod non si ferma mai ad aspettarti.
- **Un modello fissato è solo la prima scelta.** Un lavoro fissato a un modello (`--model dream:provider/model`) passa al modello gratuito successivo quando quello è in pausa o fallisce, e mai a uno a pagamento. Per usare il modello fissato e nient'altro, imposta `"pin_strict": true` in `routing.json`.
- **Un lavoro fermato da modelli occupati viene ritentato.** La pipeline aspetta 2, 4, 8 ... fino a 30 minuti e fa ripartire lo stesso lavoro; quei tentativi non vengono conteggiati contro di esso.
- Quando un fornitore è al limite, lento o rifiuta una richiesta, il router passa da solo al successivo. Un modello che non è gratuito per il tuo account viene messo da parte per 6 ore, anche tra un riavvio e l'altro.
- **Mixed (plan then free)** manda il login del tuo piano attraverso un programma sul tuo PC. I termini del piano di Claude limitano l'uso delle sue credenziali fuori dalle app di Anthropic: la scelta è tua.
- Gli output degli strumenti inviati a un modello gratuito vengono ridotti sempre allo stesso modo: colori e righe ripetute tolti, output molto lunghi tenuti come inizio e fine con una nota. Le richieste sul tuo piano passano invariate, così la cache dei prompt di Claude continua a funzionare.
- **Pulisci i vecchi risultati degli strumenti** (attivo di default): in una conversazione lunga il router sostituisce i risultati degli strumenti più vecchi degli ultimi 5 con una nota di una riga (il nome dello strumento e quanto è stato tagliato), e conserva solo l'ultima copia di un testo lungo che compare due volte. Ciò che hai scritto non viene mai toccato, e il lavoro recente resta intero. La pagina Modelli mostra quanto è stato risparmiato.
- Gli strumenti UEFN arrivano ai modelli gratuiti: il router li carica come fa Claude, solo quando la ricerca degli strumenti li chiede, e accorcia i nomi degli strumenti più lunghi di quanto accettano i fornitori gratuiti (64 caratteri), poi restituisce il nome reale.
- **Distribuisci il carico** (attivo di default): i fornitori che hanno risposto negli ultimi 30 minuti si alternano, così nessuna quota gratuita si esaurisce per prima. Con questa opzione spenta, viene provato per primo il fornitore che ha risposto per ultimo. Un fornitore che si blocca o ha esaurito la quota giornaliera viene lasciato in pace per 10 minuti (ricordato anche tra i riavvii); un modello che si blocca due volte di fila viene messo da parte per 30 minuti.
- La modalità di permesso automatica funziona sui modelli gratuiti: il suo controllo di sicurezza viene inviato come una normale richiesta attraverso il router. Quel controllo rinvia tutta la sessione per ogni azione (circa 45k token): con **Controllo di sicurezza sui modelli gratuiti: Breve** (predefinito) il router invia solo i tuoi messaggi e la parte recente della sessione, una frazione dei token. Completo invia tutto, come farebbe Claude.
- **Accetta le modifiche sui modelli gratuiti** (spento di default): con la modalità Free, Cod parte in modalità di permesso "accetta modifiche", quindi quel controllo di sicurezza non gira mai, ma Cod chiede prima di ogni comando che non è già consentito. Spento, Cod resta in modalità automatica e il controllo di sicurezza viene inviato in forma breve. Il tuo modo di permesso torna quando esci da la modalità Free.

## Quando si usa il tuo piano Claude

Non scrivi mai quanto del piano hai usato: il router registra ciò che dicono le risposte del piano stesso (`plan-state.json` nella cartella del router): quando si raggiunge il limite conserva l'ora esatta del reset, e dopo quell'ora la richiesta reale successiva riprova il piano. Non vengono fatte chiamate di sonda. Una percentuale di utilizzo viene mostrata solo quando le risposte del piano la riportano, ed è dimenticata al reset della finestra o dopo un giorno. Quando non si sa nulla, decide la modalità.

| Modalità | Quando si usa il piano |
|---|---|
| Free | Mai |
| Safe | Solo per il controllo di sicurezza |
| Mixed (plan then free) | Finché il piano non è fermato e il suo utilizzo riportato è sotto la percentuale di blocco nelle impostazioni (95% se non cambiata) |
| Paid (plan) | Sempre; il rifiuto del piano stesso è lo stop |

La pagina Modelli mostra la modalità, lo stato e l'utilizzo del piano, da dove arrivano, quanto sono vecchi e chi ha servito l'ultima richiesta. Un'impostazione vecchia `weekly_used_pct` o un `budget.json` scritto a mano vengono ignorati.

## Grandi compiti: piccoli pezzi

Una sessione lunga rilegge tutta la sua conversazione a ogni richiesta, ed è la maggior parte dei token (e dei minuti sui modelli gratuiti). Per un grande compito usa `/pieces <task>` (agente `piece-orchestrator`): il compito viene tagliato in 2-6 pezzi piccoli, ognuno eseguito in una sessione breve nuova che riceve solo il suo brief e gli appunti dei pezzi precedenti. Quando un pezzo fallisce era troppo grande: viene tagliato di nuovo in pezzi più piccoli (fino a 3 livelli). Un pezzo che fallisce ancora viene provato su almeno 10 altri modelli gratuiti, uno dopo l'altro, e solo allora saltato; i pezzi successivi vengono avvisati e aggirano il problema. L'esecuzione non si ferma mai su un fallimento e completa quanti pezzi può (`python Claude/hooks/pieces.py status <task>` mostra l'albero). Gli strumenti UEFN che leggono solo il livello girano senza chiedere permesso, quindi una sessione senza sorveglianza non si ferma lì; gli strumenti che cambiano la mappa chiedono ancora.

## Cosa aspettarsi

I modelli gratuiti sono più deboli di Claude in Verse e negli strumenti dell'editor: aspettati più giri di correzione. I revisori del kit e la regola "lo stesso errore due volte: fermati e chiedi" restano attivi. I fornitori gratuiti possono usare ciò che invii per addestrare i loro modelli. Le quote gratuite finiscono durante la giornata: con solo poche chiavi, Cod può trovare ogni fornitore in pausa per un po'.

## Storia dei modelli

Il router conserva una storia giornaliera di ogni modello gratuito che usa, e una pagina riassuntiva settimanale nella second brain.

### File JSONL giornalieri

- **Posizione**: `%USERPROFILE%\.dream-router\history\YYYY-MM.jsonl` (un file per mese)
- **Scritto**: alla prima richiesta dopo la mezzanotte, e all'uscita del router (`/router/quit`)
- **Una riga per modello al giorno** — mai duplicati. Ogni riga ha:
  - `date` (YYYY-MM-DD)
  - `provider` (gemini, openrouter, nvidia, ecc.)
  - `model` (per esempio `gemini-flash-latest`, `qwen/qwen3-coder:free`)
  - `requests` (richieste totali del giorno)
  - `failures` (richieste fallite del giorno)
  - `tokens_in`, `tokens_out` (totali del giorno)
  - `median_ms` (tempo mediano di risposta da `perf.json`)
- I file più vecchi di 12 mesi vengono lasciati stare (nessuna cancellazione automatica).

### Pagina riassuntiva settimanale nella second brain

- **Quando**: il lunedì, alla prima partenza del router della settimana.
- **Dove**: `<vault>/wiki/kit/modelli-gratuiti.md` (percorso del vault dalla regola 11 di `~/.claude/CLAUDE.md`; saltato quando è il segnaposto `C:\SecondBrainOssidian`).
- **Cosa contiene**: Markdown con il frontmatter del vault, che dichiara che è scritto dal router (non da second-brain-librarian). Si sostituisce ogni settimana.
- **Indice**: aggiunge una riga in `wiki/indice.md` se manca.
- **Registro**: una riga in `wiki/log.md`.

### Riepilogo da riga di comando

```bash
python %USERPROFILE%\.claude\hooks\model_history.py summary [--weeks 4]
```
Stampa Markdown con:
- I modelli migliori (hanno risposto / falliti / tempo medio)
- I fornitori che hanno funzionato
- I modelli che hanno smesso di funzionare (avevano richieste ma 0 nell'ultima settimana)

### Link alla storia nella pagina Modelli

Un piccolo link **"storia"** accanto al chip **appreso** nella pagina Modelli apre `GET /router/history` (stesso riepilogo come testo sicuro per HTML).

## Quando qualcosa va storto

| Cosa vedi | Cosa fare |
|---|---|
| `cod.cmd --plan` usa ancora modelli gratuiti | Corretto nella 1.124.21: aggiorna il tuo profilo (`update-my-profile.cmd`) |
| Cod: "Connection refused" | Il router non è in esecuzione: esegui `dream-router.cmd`; da quel momento il guardiano lo tiene in esecuzione. Controlla `%USERPROFILE%\.dream-router\guardian.log` e `router.log` |
| Un fornitore è rosso | Leggi il motivo accanto: una chiave sbagliata, un firewall, un modello non gratuito. Incolla una chiave nuova oppure lascia stare |
| LLM7 mostra "no key" | LLM7 ora richiede un token gratuito da dash.llm7.io: incollalo, oppure lascia fuori LLM7 |
| Tutti i fornitori in pausa | Le quote gratuite sono esaurite; tornano da sole (la pagina dice quando) |
| In Piano, poi gratis, una riga rossa dice che il login del tuo piano non raggiunge il router | Il tuo piano non può passare attraverso il router su questo PC: scegli Solo piano o Solo gratis |
