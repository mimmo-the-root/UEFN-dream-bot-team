<!-- i18n: lang=it source=docs/manual/troubleshooting.md reviewed=no srcsha=2885dc8f5f41 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traduzione automatica: correzioni benvenute. Testo di riferimento in inglese: <a href="../../../../docs/manual/troubleshooting.md">docs/manual/troubleshooting.md</a>.</em></p>

# Risoluzione dei problemi

Aggiornamenti, il doctor e i problemi che la gente incontra più spesso.

## Tieni il kit aggiornato

Ogni volta che avvii `claude` in un progetto, il kit confronta i file di quel progetto con la copia in `~/.claude/kit-template/` e aggiorna ciò che è vecchio o manca. La versione precedente di un file sostituito viene salvata in `Claude/logs/kit-backup/`. I tuoi dati non vengono mai toccati: `Claude/docs/`, `Claude/logs/` e il tuo `CLAUDE.md` fuori dai blocchi del kit.

> **Nota** I kit più vecchi della v1.108.3 non si aggiornano da soli: esegui `/kit-update --fetch` una volta (vedi [Installazione](ch:install)).

Anche la copia in `~/.claude/` si aggiorna da sola: al massimo una volta ogni 6 ore, all'avvio della sessione il controllo interroga GitHub in background e, se esiste una release più recente, la scarica senza rallentare la sessione. Il progetto si aggiorna poi al suo prossimo avvio di sessione. L'aggiornamento scarica il file di release `kit.zip`; GitHub conta questi download, ed è così che l'autore sa più o meno quante macchine usano ogni versione (dal tuo computer non viene inviato nulla). Il controllo scrive una riga in `~/.claude/kit-auto-update.log`. Per disattivarlo, crea un file vuoto `~/.claude/kit-auto-update.off`. Sia l'hook del progetto sia quello globale avviano il controllo. La primissima volta, esegui `/kit-update --fetch` (oppure `update-my-profile.cmd`) una volta, così i file nuovi sono al loro posto.

- `/kit-update` aggiorna il progetto corrente adesso.
- `/kit-update --fetch` scarica prima l'ultima release da GitHub in `~/.claude/kit-template/`, poi aggiorna il progetto.
- Dopo un aggiornamento, **apri una nuova sessione** (regole, agenti e hook vengono letti all'avvio) e ricarica la pagina della console.
- Al primo avvio dopo un aggiornamento il kit ti dice cosa è cambiato, in numeri: per esempio "Aggiornato alla v1.119.0. Ottenute 8 funzionalità, 4 correzioni e 1 altra modifica", conteggiate su ogni release dalla tua, con fino a tre punti salienti. I numeri vengono dalle note di release (`CHANGELOG.md`); una nota che inizia con `[feature]`, `[fix]` o `[other]` viene contata come quel tipo, le altre vengono ordinate in base al loro testo.

## Il doctor

`/kit-doctor` controlla la salute del progetto: versioni, hook, backup e i **cinque bisogni** di un progetto, ciascuno marcato come critico o consigliato, con il rimedio spiegato in parole semplici: istruzioni (le regole del progetto sono al loro posto), stato (una lista di task e una pagina di stato non più vecchie di 14 giorni), verifica (una lista di playtest o di audit una volta che qualcosa è Fatto), ambito (ogni task dice come sappiamo che funziona) e passaggio di consegne (nessun comando lasciato a metà, una nota di passaggio). In poche righe ti dice cosa va bene, cosa è sbagliato e cosa fare. `/kit-doctor --fix` ripara i problemi più comuni.

## Controllare il kit stesso

Il controllo ufficiale è `python tests/run_all.py`, eseguito dalla radice del repository del kit. Esegue ogni file di test nel suo processo, poi i controlli di privacy, skill e token, e termina con una riga come `247/247 steps passed`. Usa quel numero per dire se una modifica è sicura. Un passo superato non lascia file temporanei e un'esecuzione verde conserva solo il suo riepilogo; dopo un errore il log in `_private/test-runs/` dice quale cartella temporanea è stata conservata.

Non usare un semplice `pytest tests` come controllo di tutto il kit. Diversi file di test più vecchi e autonomi chiamano `sys.exit()` mentre vengono importati, quindi pytest si ferma durante la raccolta con `INTERNALERROR`. Indicare un solo file di test con pytest va bene mentre lavori su quel file; il controllo di rilascio è sempre `python tests/run_all.py`.

## La console non si muove

Windows ha un'impostazione, Effetti di animazione (Impostazioni, Accessibilità, Effetti visivi). Quando è spenta, il browser dice alla pagina di ridurre il movimento e la console smette le cose che si muovono: la luce in cima, il sollevarsi dei pannelli, il bagliore sulle barre. Restano il respiro dei pannelli, i punti che pulsano e l'onda di pixel. Premi **Movimento** nell'intestazione per vedere tutto comunque. Per spegnere da sola l'onda dei cubi, esegui `localStorage.setItem("kit-pixel-wave","off")` nella console del browser della pagina.

## Punti di ripristino

`/restore-point` crea una copia del tuo codice Verse e dei documenti, mostra cosa è cambiato da allora, oppure annulla una modifica. Eseguilo senza argomenti per vedere cosa è cambiato. Un ripristino mostra sempre cosa cambierebbe prima di fare qualsiasi cosa, e non cancella mai file.

## Cosa hanno cambiato gli agenti nell'editor

`/editor-changes` elenca ciò che gli agenti hanno scritto nell'editor aperto, sessione per sessione (creato, impostato, spostato, cancellato; le letture sono escluse). `/editor-changes undo-plan` stampa i passi che annullerebbero la sessione più recente. Non tocca mai l'editor: una creazione si può annullare cancellando ciò che ha creato, ma un valore cambiato, uno spostamento o una rinomina no, perché il vecchio valore non è stato registrato. Per quelli dice "manuale": usa Annulla dell'editor, oppure un punto di ripristino per il codice Verse. Cancellare in un progetto reale aspetta sempre il tuo sì.

Solo una sessione alla volta può scrivere nell'editor. Se una seconda sessione di Claude ci prova, la sua scrittura viene rifiutata con un messaggio che nomina la prima sessione; la lettura non viene mai bloccata. Il blocco diventa vecchio dopo dieci minuti senza scritture. `python Claude/hooks/editor_lock.py status` mostra chi lo tiene, `release` lo rimuove, e `UEFN_KIT_LOCK=0` lo disattiva per una sessione.

## Una lettura è stata rifiutata

Se un agente prova a leggere un intero documento più grande di 40 KB (un lungo changelog, una grande pagina del manuale, un json enorme), il kit rifiuta e risponde con i titoli o le chiavi e i numeri di riga. L'agente allora legge una parte. Questo fa risparmiare token e non è un errore. Per leggere un file intero di proposito, imposta `UEFN_KIT_READ_KB` a un numero più grande, oppure `UEFN_KIT_READ_GUARD=0` per disattivare il controllo.

## Una scrittura è stata rifiutata dal controllo dei percorsi

Windows non ha una sandbox per Claude Code, quindi un hook (`Claude/hooks/path_guard.py`) tiene gli agenti dentro il kit e il progetto. Rifiuta, con uscita 2 e un messaggio che nomina il percorso, una Write, Edit o MultiEdit il cui bersaglio è fuori dalle cartelle consentite: questo progetto e la cartella del progetto UEFN attorno a `Content`, il repository del kit, il vault della second brain e i file gestiti dal kit in `~/.claude`. Rifiuta anche una nuova cartella o una copia di un progetto dentro la cartella dei progetti UEFN, e qualsiasi file in Temp o Downloads. Le cartelle consentite stanno in un solo file, `Claude/config/path-roots.json` (token, senza percorsi della macchina); per consentirne un'altra, aggiungila a `permissions.additionalDirectories` in `.claude/settings.json`. Disattivalo per una sessione con `UEFN_KIT_PATH_GUARD=0`.

**Per Bash è una protezione best effort.** Una regola Bash vede solo il testo del comando. L'hook controlla i reindirizzamenti (`>`, `>>`, `2>`), `cp`, `mv`, `copy`, `xcopy`, `robocopy`, `tee`, `touch`, `mkdir`, `sed -i`, `curl -o`, `wget -O`, `unzip -d`, `tar -C`, `git clone` e i comandi PowerShell `Copy-Item`, `Move-Item`, `Out-File`, `Set-Content`. Non può vedere un percorso costruito da una variabile, un file scritto da uno script (`python -c`, un file `.py`) o qualsiasi cosa che un programma decida di scrivere, e un bersaglio che non riesce a ricavare dal testo viene lasciato passare. È una rete forte contro gli errori involontari, non un muro contro chi è determinato. Se l'hook si rompe, la chiamata passa (non blocca mai il lavoro per un suo errore). Il controllo del doctor del kit mostra una riga "Path guard is on". Il controllo in sé richiede meno di 1 ms; la maggior parte dei circa 60 ms che una chiamata passa nell'hook è l'avvio di Python.

## Il gate dice "non valutato"

`Claude/hooks/release_gate.py` termina con una riga `NOT ASSESSED` e il codice 2 quando non è riuscito a guardare una parte del progetto: la scansione del pacchetto non è mai girata, non c'è un audit, oppure una riga di playtest non è stata osservata. Non è un fallimento né un superamento: esegui `/audit`, compila `PLAYTEST.md` giocando, poi controlla di nuovo. La stessa parola compare nella pagina Punteggio per un criterio che nessun task misura, e in `/kit-doctor` per un controllo che non è potuto girare.

## Controllare Verse prima di una build

`python Claude/hooks/verse_static.py` legge i file Verse senza l'editor e segnala gli errori che sono certi dal testo: parentesi non bilanciate, tabulazioni e spazi mescolati, `@editable` su una `var`, `OnBegin` senza `<override>`, la stessa classe definita in due file, e import mancanti (un avviso). Un risultato pulito non significa che il codice si compili: solo `/verse-check` (richiede l'editor aperto) lo dice.

## La console mostra uno stato rosso

La pagina non riesce a raggiungere il suo server locale. In quest'ordine:

1. Apri la console come `http://127.0.0.1:8765/`, non come file dal disco.
2. Avvia il server a mano in un terminale aperto nel progetto:

```
powershell -ExecutionPolicy Bypass -File Claude\hooks\agent-console-server.ps1
```

oppure, su qualsiasi sistema con Python 3:

```
python3 Claude/hooks/agent-console-server.py
```

3. Ricarica la pagina. Se hai appena aggiornato il kit mentre il server era in esecuzione, riavvialo: non si accorge da solo delle modifiche ai file. Aprire una nuova sessione lo fa per te.

## La console è silenziosa mentre gli agenti lavorano

Non compare nulla finché un agente non gira davvero. Se gli agenti girano e la pagina resta vuota, controlla che il `.claude/settings.json` del progetto contenga ancora gli hook del kit, cosa che `/kit-doctor` fa per te. Dopo un aggiornamento di Claude Code che rinomina il suo strumento interno di smistamento, la console resta muta allo stesso modo finché gli hook non vengono aggiornati da un aggiornamento del kit.

## Il round parte con 0 partecipanti dopo che ho cambiato dei riferimenti

Un riferimento (da dispositivo a dispositivo, widget, asset) oppure una lista di riferimenti è stato impostato tramite MCP e il game manager ha perso il collegamento: le sue impostazioni sembrano a posto ma nessuno partecipa. L'editor non segnala alcun errore. Apri il dispositivo e controlla i campi dei riferimenti; ripristinali a mano oppure da un punto di ripristino (`/restore-point`). Da ora in poi gli agenti leggono un riferimento prima e dopo averlo cambiato, e si fermano se è diverso (skill `mcp-tool-contracts`). Se non hai chiesto tu la modifica, chiedi all'agente di elencare ogni riferimento che ha scritto (`/editor-changes`).

## Claude perde UEFN

Il server di UEFN ascolta su `http://127.0.0.1:8000/mcp` per impostazione predefinita.

**Il kit lo recupera da solo (v1.124.54).** Quando una chiamata MCP fallisce perché il server non c'è più, la sessione aspetta fino a 8 minuti che UEFN risponda di nuovo, poi va avanti; se la connessione di Claude Code resta chiusa, chiama gli strumenti tramite `python Claude/hooks/uefn_mcp.py call`, con una nuova connessione ogni volta. Una sessione che tenta di chiudere il suo turno aspettando te a causa dell'MCP viene rimandata al lavoro (`uefn_mcp.py wait`, poi i task che non richiedono l'editor). Cosa è successo è in `Claude/logs/mcp-reconnect.log`. `python Claude/hooks/uefn_mcp.py status` ti dice subito se il server risponde.

Se resta giù, segui quest'ordine:

1. **Qualcosa ascolta sulla porta 8000?** In PowerShell: `Get-NetTCPConnection -LocalPort 8000 -State Listen`. Nessun risultato vuol dire che il server è spento.
2. **Leggi l'Output Log dell'editor** per le righe di avvio del server. Un conflitto di porta compare lì.
3. **Ascolta ma non risponde?** Esegui `npx @modelcontextprotocol/inspector` e connettiti a `http://127.0.0.1:8000/mcp` con il trasporto Streamable HTTP. Se gli strumenti vengono elencati, il server è a posto e il problema è dal lato di Claude: riavvia la sessione.
4. **Riavvia il server a mano** dalla console dell'editor: `ModelContextProtocol.StartServer`, facoltativamente con una porta, per esempio `ModelContextProtocol.StartServer 8000`.

## Ci sono due file chiamati settings.json

Sono diversi e non devono mai essere uniti a mano. `~/.claude/settings.json` è tuo: le preferenze di Claude Code stesse. `<progetto>/.claude/settings.json` appartiene a quel progetto: gli hook e i permessi del kit. Claude Code legge entrambi e li combina. La tabella completa è in [Installazione completa](ch:install#two-files-called-settings-json).

## La modalità automatica continua a bloccare gli script del kit

C'è un blocco facoltativo per la modalità automatica. Nulla lo aggiunge da solo: esegui `python tools\auto_mode_block.py apply` se lo vuoi. Dice al controllo di sicurezza di Claude Code quali cartelle e script sono tuoi, e che push e pubblicazione restano bloccati lì. Mostra prima la differenza e scrive solo se digiti GO; le tue voci non vengono cambiate. Per fidarti anche di un progetto di prova, imposta `DREAM_KIT_LAB` alla sua cartella `Content` prima di eseguirlo. Vedi la differenza in qualsiasi momento con `python tools\auto_mode_block.py show`, e togli il blocco con `python tools\auto_mode_block.py remove`. Il blocco si fida di script che gli aiutanti possono modificare, quindi leggilo prima di digitare GO. `/kit-doctor` segnala anche le regole di permesso troppo ampie, obsolete o che lasciano passare un push.

## La pagina Knowledge di un prodotto Fab sembra vecchia, o non ha la scheda Checklist
La console che vedi è stata avviata prima dell'ultimo aggiornamento. Esegui `update-my-profile.cmd`, poi riavvia la console con `fab_lab.py console <project> --foreground`: ora sostituisce da sola una console più vecchia dello stesso prodotto. Premi Ctrl+F5 nel browser.

## La console si ferma da sola
L'hook SessionEnd (`Claude/hooks/agent-console-shutdown.ps1`) ferma il server della console e il guardiano della pipeline solo quando la sessione che termina è l'ultima interattiva. Un worker senza interfaccia (`claude -p`, oppure una sessione avviata da un pacchetto) non ferma nulla, e neanche una sessione interattiva finché un'altra è ancora aperta. Per vedere cosa ha deciso, crea un file vuoto `Claude/logs/shutdown-debug.on`, chiudi una sessione, poi leggi `Claude/logs/shutdown.log`: le righe dicono `worker session: nothing stopped`, `left running: N other sessions` oppure quale processo è stato fermato. Se la pipeline è spenta dopo un riavvio, `Claude/plan/NIGHT-LOG-<date>.md` ha una riga che dice che nessun guardiano era attivo e che `Claude/STOP` è stato scritto: accendi l'interruttore della pipeline nella pagina Roadmap.

## Una pagina della console non si carica, o finisce su una pagina di errore
Dalla v1.124.122 la console invia ogni pagina a pezzi piccoli, perché su alcuni PC Windows un unico pezzo grande inviato a `127.0.0.1` arrivava tagliato e il browser si arrendeva dopo circa 20 secondi. Inoltre rifiuta di avviare un secondo server su una porta che ne ha già uno, e le pagine mostrano sempre la versione in `Claude/KIT-VERSION`. Un server avviato prima dell'aggiornamento continua a girare con il vecchio codice: riavvialo con `python Claude/hooks/console_restart.py`, poi premi Ctrl+F5.

## La pagina Novità è vuota

Mostra il riepilogo dell'ultima release, incluso nel kit. Dopo una release, esegui `/kit-update --fetch` e apri una nuova sessione. Le sezioni sui collaboratori si riempiono solo quando arrivano lezioni da altri creatori.

## La mia mappa risulta "non pubblicata"

La pagina dice il motivo. I motivi più comuni: il progetto non ha un codice isola salvato, Epic non ha ancora dati pubblici per lei, oppure Epic non è stato raggiunto. Vedi [Community](ch:community).

## Qualcosa non va in una lezione della community

Usa **Segnala un problema** nella pagina Novità. Vedi [Community](ch:community).

## La pipeline automatica si ferma sugli strumenti dell'editor

Una sessione che nessuno guarda (la pipeline avvia `claude -p`) si ferma alla prima chiamata all'editor che richiede il tuo permesso, perché nessuno può rispondere. Nelle versioni in cui l'editor offre un solo strumento di passaggio, ogni chiamata, comprese le letture, passa da `mcp__unreal-mcp__call_tool`.

Per lasciarla passare, aggiungi questo ai `permissions` di un file di impostazioni (aggiungi la riga all'elenco che hai già, non sostituire il file):

```json
{ "permissions": { "allow": ["mcp__unreal-mcp__call_tool"] } }
```

- Un solo progetto: `<project>/Content/.claude/settings.local.json`
- Tutti i tuoi progetti: `~/.claude/settings.json`

Se la tua UEFN dà un nome a ogni strumento (43.00), la regola per l'intero server è `mcp__unreal-mcp`.

Invece di modificare il file puoi scrivere `/permissions` in Claude Code, scegliere Allow, aggiungere la stessa regola e indicare il progetto o le impostazioni utente.

**Rischio:** con questa regola le chiamate che modificano o cancellano nel livello partono senza chiedere. Le protezioni del kit che rifiutano una chiamata restano attive nei progetti con il kit. Lavora su una mappa che puoi ripristinare.

**Per annullare:** cancella la riga (o togli la regola in `/permissions`) e apri una nuova sessione.

> **Note** Con Claude Code interattivo questo blocco non c'è: sei presente e rispondi alla richiesta di permesso. Se non vuoi aggiungere la riga, fai in modalità interattiva il lavoro che usa l'editor.

## Ancora bloccato?

Apri una issue nel [repository GitHub](https://github.com/mimmo-the-root/UEFN-dream-bot-team/issues/new/choose), oppure chiedi sul [Discord](https://discord.gg/WXF9UgzvRX) del creatore. Dicci la versione del tuo kit (mostrata in cima a ogni pagina della console) e cosa ha detto `/kit-doctor`.
