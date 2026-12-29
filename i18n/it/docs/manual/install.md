<!-- i18n: lang=it source=docs/manual/install.md reviewed=no srcsha=cf5932ad5bb4 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traduzione automatica: correzioni benvenute. Testo di riferimento in inglese: <a href="../../../../docs/manual/install.md">docs/manual/install.md</a>.</em></p>

# Installazione completa

La [guida rapida](ch:quick-start) è il percorso breve. Questo capitolo aggiunge tutto ciò che lascia fuori: il plugin di skill per Unreal Engine, l'aggiornamento di un'installazione vecchia, le aggiunte facoltative, che cosa fa la prima sessione, e come aggiornare un progetto senza perdere nulla.

## Due fasi, due cartelle

Confondere le fasi è la fonte più comune di confusione, quindi tieni a mente questa tabella.

| | Fase 1: ambiente | Fase 2: progetto |
|---|---|---|
| Con che frequenza | Una volta per computer | Una volta per progetto UEFN |
| Avvii `claude` da | La cartella di **installazione** di UEFN (su Windows di solito `C:\Program Files\Epic Games\Fortnite`) | La cartella `Content/` del progetto |
| Che cosa fa | Avvia il server MCP e lo registra in Claude | Installa lo scheletro del progetto e lo collega a quel progetto |

## La fase 1 nel dettaglio

I passaggi della [guida rapida](ch:quick-start) (il file `.mcp.json`, *Auto Start Server*, la copia di agenti e skill, la registrazione del server) fanno parte della fase 1. Qui ci sono le parti che non ripete.

### Verificare che il server sia in ascolto

La porta predefinita è 8000. Su Windows esegui `netstat -ano | findstr :8000`; su macOS o Linux esegui `lsof -i :8000`. Una riga che indica la porta in ascolto vuol dire che ha funzionato. Nessun output significa che non ha funzionato: controlla che `.mcp.json` sia nella cartella giusta, che UEFN sia stato riavviato **dopo** la creazione del file, e che *Auto Start Server* sia davvero attivo.

### Aggiornare da un kit vecchio: elimina gli agenti ritirati

Copiare `user-level-agents/` dentro `~/.claude/agents/` aggiunge o sostituisce soltanto i file. Lascia fuori `mcp-build.md`, `mcp-level.md` e `mcp-material-vfx.md`: servono solo per il laboratorio di esplorazione. Un agente che il kit nel frattempo ha rinominato o ritirato resta sul disco e può ancora essere chiamato per abitudine. Nella console compare come un agente che non è nell'elenco. Prima di copiare una nuova versione, confronta l'elenco dei file con ciò che c'è in `~/.claude/agents/` ed elimina tutto ciò che non è uno dei 35 agenti elencati in [Il tuo team](ch:your-team).

### Installare il plugin di skill Unreal Engine di Anthropic

È un plugin separato, mantenuto da Anthropic, che completa questo kit. Richiede Git sul tuo computer ([Git for Windows](https://gitforwindows.org/) su Windows).

> **Attenzione** Se Claude Code era già in esecuzione in PowerShell quando hai installato Git, quella finestra non vede il nuovo comando `git`. Chiudi la finestra e aprine una nuova prima di continuare, altrimenti l'installazione del plugin fallisce con "Git is missing".

Poi esegui questo dentro Claude Code:

```
/plugin install unreal-engine-skills-for-claude-code@claude-plugins-official
```

### Facoltativo: un second brain in Obsidian

Una wiki separata, fuori da ogni progetto, tenuta dall'agente `second-brain-librarian`. Meccaniche riutilizzabili, lezioni e la knowledge propria del kit vengono scritte lì una volta sola e ritrovate in ogni progetto. È disattivata finché non le dai una cartella: se salti questo passaggio il kit funziona, ma ogni mappa parte da zero. [Come ragiona il kit](ch:how-the-kit-thinks) spiega che cosa contiene e come lo usano gli aiutanti.

1. Crea un vault in un punto qualsiasi del computer (non dentro un progetto UEFN) con le cartelle `raw/`, `wiki/` e `output/`, e copia `second-brain-template/CLAUDE.md` nella radice del vault.
2. Controlla il nome del file da un terminale (`dir CLAUDE*` su Windows, `ls CLAUDE*` altrove). Deve essere esattamente `CLAUDE.md`.
3. Copia `second-brain-template/wiki/kit/` nella cartella `wiki/` del vault e aggiungi una riga per essa in `wiki/index.md`. Contiene il manuale del kit come pagine wiki, così gli aiutanti possono rispondere a "come fa il kit questo?" dal second brain.
4. Apri `~/.claude/CLAUDE.md` e imposta il percorso completo del vault come "Second brain path" nella regola 11. Dalla sessione successiva un hook stampa `wiki/hot.md` e il numero di fonti grezze ancora da importare, e un altro esegue i controlli gratuiti (link rotti, citazioni non trovate in `raw/`) dopo ogni pagina scritta dal bibliotecario.

> **Attenzione** Esplora file nasconde le estensioni note, quindi un file può essere salvato come `CLAUDE.MD.md` e sembrare identico al nome giusto. Solo il terminale dice la verità.

### Facoltativo: risposte più brevi

Il plugin di terze parti `caveman` rende le risposte di Claude molto più corte e fa risparmiare token in uscita. Non fa parte del kit e non è necessario. Le regole di costo del kit (model economici, dimensionamento dei task piccolo/medio/grande, accorciamento della cronologia) fanno già gran parte del risparmio.

## La fase 2 nel dettaglio

Prima della prima sessione, in UEFN, apri **Project Settings** per questo progetto e attiva *Python Editor Scripting* e *UEFN MCP Toolsets*. Vale per ogni progetto e non si può saltare.

Copia il **contenuto** di `project-template/` nella cartella `Content/` del progetto, apri lì un terminale, avvia `claude` e scrivi: *Read Claude/SETUP-INSTRUCTIONS.md and set up this project.* Poi l'agente:

1. legge il nome reale del progetto dalla cartella sopra `Content/` e lo scrive in `CLAUDE.md`;
2. controlla che la connessione MCP risponda davvero da questa cartella;
3. ti chiede che cos'è il progetto, di che tipo è e quali convenzioni usa;
4. elenca gli strumenti MCP disponibili e configura l'hook dopo il playtest;
5. controlla che il progetto aperto in UEFN sia quello giusto;
6. solo allora esegue `project-bootstrap` per la prima analisi.

Dopo puoi lasciare `SETUP-INSTRUCTIONS.md` dov'è; non fa danni.

> **Nota** Il server MCP serve sempre il progetto che è **aperto in UEFN**, non la cartella da cui hai avviato Claude. Apri prima il progetto in UEFN, poi avvia la sessione. Ogni agente che usa il server lo controlla prima di toccare qualsiasi cosa.

## Aggiornare un progetto

> **Nota** Se hai installato il kit **prima della v1.108.3**, aggiornalo a mano una volta: esegui `/kit-update --fetch` in una sessione (oppure `update-my-profile.cmd` dalla cartella del repository), poi apri una nuova sessione. I kit più vecchi non controllano mai GitHub, quindi da soli non trovano la nuova versione. Dalla v1.108.3 in poi, un controllo in background all'avvio della sessione (al massimo ogni 6 ore) scarica da solo le nuove release, e ogni progetto si aggiorna alla sua sessione successiva. Per disattivarlo, crea un file vuoto `~/.claude/kit-auto-update.off`.

Il modo semplice è descritto in [Risoluzione dei problemi](ch:troubleshooting): con `~/.claude/kit-template/` al suo posto, ogni sessione aggiorna i file del kit del progetto che apri. Se preferisci farlo a mano, questa è la regola.

**Sicuro da sovrascrivere in qualsiasi momento:** `Claude/hooks/` (la console, il suo server e ogni hook), `Claude/reference/`, `Claude/community/`, `Claude/SETUP-INSTRUCTIONS.md`, e `.claude/settings.json` (confrontalo prima se hai modificato il matcher di un hook).

**Mai da copiare sopra:** `Claude/docs/` (SPEC, STATUS, ROADMAP, BUGS: tutta la storia del progetto), il tuo `CLAUDE.md`, e `Claude/logs/`. Sono i dati propri del progetto. La memoria per progetto degli agenti sta del tutto fuori dalla cartella e in nessun caso viene toccata.

Dopo un aggiornamento, ricarica con forza la scheda della console. La vecchia pagina potrebbe essere ancora nel browser.

### L'aggiornamento aggiunge regole di protezione

Dalla v1.124.157 l'aggiornamento del kit aggiunge anche regole di protezione al `.claude/settings.json` del progetto, in `permissions.deny`. Una regola deny è qualcosa che a Claude non è permesso fare. L'elenco è nel file del kit `Claude/config/protection-rules.json` del template, e oggi contiene una sola regola: `Edit(tests/acceptance/**)`, quindi Claude non può modificare i file in `tests/acceptance/` (i controlli che dicono se il lavoro è finito). Una nuova installazione riceve la stessa regola.

- Vengono aggiunte solo regole deny. L'aggiornamento non aggiunge mai una regola allow o ask, e non rimuove né riordina mai le tue.
- Prima viene salvato il file precedente in `Claude/logs/kit-backup/`.
- Il messaggio di avvio della sessione nomina ogni regola aggiunta.
- Se rimuovi una regola, non viene aggiunta di nuovo. Il progetto lo ricorda in `Claude/config/kit-protection-state.json`; conserva quel file.

## Un progetto su un secondo computer

La registrazione del server MCP è salvata per computer, quindi un progetto configurato sul computer A non mostra strumenti MCP la prima volta che lo apri sul computer B. Non vuol dire che serva una nuova configurazione. Fai la fase 1 sul computer B una volta; gli agenti registrano il server da soli quando si accorgono che manca.

## Due file chiamati settings.json

Il tuo computer ha due cartelle chiamate `.claude`, ciascuna con il proprio `settings.json`, e non vengono mai unite a mano.

| | `~/.claude/settings.json` | `<project>/.claude/settings.json` |
|---|---|---|
| Dove | Nella tua cartella utente, uno per computer | In ogni progetto, uno per progetto |
| Creato da | Claude Code stesso | Il kit, copiato da `project-template/` |
| Contiene | Le tue preferenze personali (tema, canale di aggiornamento) | L'hook dopo il playtest e i permessi di quel progetto |
| Che cosa fare | Non toccarlo | Copialo insieme al resto di `project-template/` |

Claude Code legge entrambi e sovrappone quello del progetto al tuo.
