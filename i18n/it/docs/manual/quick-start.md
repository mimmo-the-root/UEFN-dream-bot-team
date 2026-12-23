<!-- i18n: lang=it source=docs/manual/quick-start.md reviewed=no srcsha=82b66ac950d3 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traduzione automatica: correzioni benvenute. Testo di riferimento in inglese: <a href="../../../docs/manual/quick-start.md">docs/manual/quick-start.md</a>.</em></p>

# Avvio rapido

Dal nulla a una prima sessione di lavoro. Fai la parte A una volta per computer e la parte B una volta per progetto.

Questa pagina è il percorso breve. [Installazione completa](ch:install) contiene la versione lunga, con ogni passo facoltativo.

## Parte A: una volta per computer

1. **Scarica il kit** dal [repo GitHub](https://github.com/mimmo-the-root/UEFN-dream-bot-team) (pulsante verde Code, poi Download ZIP) e decomprimilo in una cartella che ricorderai.
2. **Fai parlare UEFN con Claude.** Nella cartella di installazione di UEFN (su Windows di solito `C:\Program Files\Epic Games\Fortnite`), crea un file chiamato `.mcp.json` con questo contenuto, poi avvia UEFN.

```
{
  "mcpServers": {
    "unreal-mcp": { "type": "http", "url": "http://127.0.0.1:8000/mcp" }
  }
}
```

3. **Accendi il server** in UEFN: Edit, Editor Preferences, Model Context Protocol, poi attiva *Auto Start Server*.
4. **Installa gli agenti e le skill.** Copia tutto ciò che si trova nella cartella `user-level-agents/` del kit dentro `~/.claude/agents/` (su Windows `%USERPROFILE%\.claude\agents\`). Copia ogni cartella dentro `user-level-skills/` in `~/.claude/skills/`. Copia `user-level-memory/CLAUDE.md` in `~/.claude/CLAUDE.md`, oppure incollalo in fondo al tuo se ne hai già uno.
5. **Tieni una copia per gli aggiornamenti automatici.** Copia l'intera cartella `project-template/` in `~/.claude/kit-template/`. Da quel momento ogni nuova sessione aggiorna i file del kit del progetto in cui ti trovi.
6. **Registra il server UEFN una volta sola** eseguendo questo in un terminale:

```
claude mcp add --transport http unreal-mcp --scope user http://127.0.0.1:8000/mcp
```

> **Verifica** `claude mcp list` mostra `unreal-mcp` con scope user.

## Parte B: una volta per progetto

> **Scorciatoia** Se il progetto non ha ancora il kit, apri una sessione dalla sua cartella `Content/`: il kit chiede se si tratta di una mappa o di un prodotto Fab e, per una mappa, si offre di fare per te i passi da 2 a 4 (vedi *Un progetto mappa UEFN* e *Un progetto prodotto Fab*). I passi qui sotto sono il modo manuale.

1. In UEFN, apri **Project Settings** e attiva *Python Editor Scripting* e *UEFN MCP Toolsets* per questo progetto.
2. Copia il **contenuto** della cartella `project-template/` del kit nella cartella `Content/` del progetto.
3. Apri un terminale **dentro quella cartella `Content/`** e avvia `claude`.
4. Digli: *Leggi Claude/SETUP-INSTRUCTIONS.md e prepara questo progetto.* Controlla la connessione, chiede che cos'è il progetto e configura il resto.
5. Alla prima sessione, chiedi **project-bootstrap**. Con codice già esistente mappa il progetto e scrive una prima specifica e una lista di bug. Con un progetto vuoto ti fa domande invece di inventare nulla.

> **Verifica** Apri `http://127.0.0.1:8765/` nel browser. La console è in esecuzione e mostra 35 agenti, tutti fermi.

> **Suggerimento** Apri la console con questo indirizzo web, non come file del disco, altrimenti non può parlare con il server locale.

## La tua prima idea

Un gioco nuovo parte da un'idea. Dì a Claude che cosa vuoi creare, oppure chiedigli idee ("dammi 5 idee di gioco che posso finire in pochi giorni"), poi valutale con `/concept-card` e chiedi **project-bootstrap** di trasformare la migliore in un piano. I passi sono in [Una giornata di lavoro](ch:daily-work), sezione "Iniziare un nuovo gioco: dall'idea"; per il concorso, vedi [il capitolo sulla jam](ch:epic-ai-megajam).

## E poi

Lavora come al solito. Chiedi all'agente coder una funzione, lascia girare i controlli e chiedi al planner di aggiornare `STATUS.md` prima di chiudere. Il capitolo successivo, [La tua squadra](ch:your-team), spiega chi fa cosa.
