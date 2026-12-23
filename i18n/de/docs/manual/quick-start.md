<!-- i18n: lang=de source=docs/manual/quick-start.md reviewed=no srcsha=42e987f83796 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Maschinell übersetzt, Korrekturen willkommen. Englischer Ausgangstext (Version 1.124.140).</em></p>

# Schnelleinstieg

Vom Nichts zur ersten funktionierenden Sitzung. Erledige Teil A einmal pro Computer und Teil B einmal pro Projekt.

Diese Seite ist der kurze Weg. [Full installation](ch:install) enthält die lange Version mit jedem optionalen Schritt.

## Teil A: einmal pro Computer

1. **Lade das Kit herunter** aus dem [GitHub repo](https://github.com/mimmo-the-root/UEFN-dream-bot-team) (grüner Code-Button, dann Download ZIP) und entpacke es an einen Ort, den du dir merken kannst.
2. **Lasse UEFN mit Claude kommunizieren.** Erstelle im UEFN-Installationsordner (unter Windows normalerweise `C:\Program Files\Epic Games\Fortnite`) eine Datei namens `.mcp.json` mit diesem Inhalt und starte dann UEFN.

```
{
  "mcpServers": {
    "unreal-mcp": { "type": "http", "url": "http://127.0.0.1:8000/mcp" }
  }
}
```

3. **Schalte den Server ein** in UEFN: Edit, Editor Preferences, Model Context Protocol, dann aktiviere *Auto Start Server*.
4. **Installiere die Agents, Commands, Skills und Hooks.** Mache einen Doppelklick auf `update-my-profile.cmd` im Kit-Ordner.
5. **Behalte eine Kopie für automatische Updates.** Kopiere den gesamten `project-template/`-Ordner nach `~/.claude/kit-template/`. Von da an aktualisiert jede neue Sitzung die Kit-Dateien des Projekts, in dem du dich befindest.
6. **Registriere den UEFN-Server einmal**, indem du dies in einem Terminal ausführst:

```
claude mcp add --transport http unreal-mcp --scope user http://127.0.0.1:8000/mcp
```

> **Checkpoint** `claude mcp list` zeigt `unreal-mcp` mit dem Scope user an.

## Teil B: einmal pro Projekt

> **Shortcut** Wenn das Projekt noch kein Kit hat, öffne eine Sitzung aus seinem `Content/`-Ordner: Das Kit fragt, ob es sich um eine Map oder ein Fab-Produkt handelt, und bietet bei einer Map an, die Schritte 2 bis 4 für dich zu erledigen (siehe *A UEFN map project* und *A Fab product project*). Die folgenden Schritte sind der manuelle Weg.

1. Öffne in UEFN die **Project Settings** und aktiviere *Python Editor Scripting* sowie *UEFN MCP Toolsets* für dieses Projekt.
2. Kopiere den **Inhalt** des `project-template/`-Ordners des Kits in den `Content/`-Ordner des Projekts.
3. Öffne ein Terminal **innerhalb dieses `Content/`-Ordners** und starte `claude`.
4. Sage ihm: *Read Claude/SETUP-INSTRUCTIONS.md and set up this project.* Es prüft die Verbindung, fragt, was das Projekt ist, und richtet den Rest ein.
5. Frage in der ersten Sitzung nach **project-bootstrap**. Bei vorhandenem Code bildet es das Projekt ab und schreibt eine erste SPEC.md sowie eine BUGS.md. Bei einem leeren Projekt stellt es dir Fragen, anstatt etwas zu erfinden.

> **Checkpoint** Öffne `http://127.0.0.1:8765/` in deinem Browser. Die Agent Console läuft und zeigt 35 Agents an, alle im Leerlauf.

> **Tipp** Öffne die Console über diese Webadresse, nicht als Datei von deiner Festplatte, da sie sonst nicht mit dem lokalen Server kommunizieren kann.

## Deine erste Idee

Ein neues Spiel beginnt mit einer Idee. Sage Claude, was du erstellen möchtest, oder frage nach Ideen ("give me 5 game ideas I can finish in a few days"), bewerte sie dann mit `/concept-card` und frage nach **project-bootstrap**, um die beste Idee in einen Plan zu verwandeln. Die Schritte stehen in [A working day](ch:daily-work), im Abschnitt "Starting a new game: from the idea"; für den Wettbewerb siehe [the jam chapter](ch:epic-ai-megajam).

## Und dann

Arbeite wie gewohnt. Frage den Coder-Agent nach einem Feature, lasse die Prüfungen laufen und bitte den Planner, die `STATUS.md` zu aktualisieren, bevor du schließt. Das nächste Kapitel, [Your team](ch:your-team), erklärt, wer was macht.
