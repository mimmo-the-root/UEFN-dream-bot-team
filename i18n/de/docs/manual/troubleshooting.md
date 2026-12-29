<!-- i18n: lang=de source=docs/manual/troubleshooting.md reviewed=no srcsha=f2946edc0e91 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Maschinell übersetzt, Korrekturen willkommen. Englischer Ausgangstext (Version 1.124.140).</em></p>

# Troubleshooting

Updates, der Doctor und die Probleme, denen Leute am häufigsten begegnen.

## Das Kit auf dem neuesten Stand halten

Jedes Mal, wenn du `claude` in einem Projekt startest, vergleicht das Kit die Dateien des Projekts mit der Kopie in `~/.claude/kit-template/` und aktualisiert, was alt ist oder fehlt. Die vorherige Version einer ersetzten Datei wird in `Claude/logs/kit-backup/` gespeichert. Deine eigenen Daten werden niemals angefasst: `Claude/docs/`, `Claude/logs/` und deine `CLAUDE.md` außerhalb der Kit-Blöcke.

> **Hinweis** Kits älter als v1.108.3 aktualisieren sich nicht von selbst: Führe einmal `/kit-update --fetch` aus (siehe [Installing](ch:install)).

Die Kopie in `~/.claude/` aktualisiert sich ebenfalls: Höchstens alle 6 Stunden prüft der Sitzungsstart im Hintergrund GitHub und lädt, falls eine neuere Version existiert, diese herunter, ohne die Sitzung zu verlangsamen. Das Projekt aktualisiert sich dann beim nächsten Sitzungsstart. Das Update lädt die Release-Datei `kit.zip` herunter; GitHub zählt diese Downloads, wodurch der Autor ungefähr weiß, wie viele Rechner welche Version verwenden (von deinem Computer wird nichts gesendet). Die Prüfung protokolliert eine Zeile in `~/.claude/kit-auto-update.log`. Um sie auszuschalten, erstelle eine leere Datei `~/.claude/kit-auto-update.off`. Sowohl der Projekt-Hook als auch der globale Hook starten die Prüfung. Führe beim allerersten Mal `/kit-update --fetch` (oder `update-my-profile.cmd`) einmal aus, damit die neuen Dateien vorhanden sind.

- `/kit-update` aktualisiert das aktuelle Projekt sofort.
- `/kit-update --fetch` lädt zuerst die neueste Version von GitHub in `~/.claude/kit-template/` herunter und aktualisiert dann das Projekt.
- Öffne nach einem Update eine **neue Sitzung** (Regeln, Agenten und Hooks werden beim Start gelesen) und lade die Konsolenseite neu.
- Beim ersten Start nach einem Update zeigt dir das Kit, was sich geändert hat, in Zahlen: zum Beispiel "Updated to v1.119.0. Got 8 features, 4 fixes and 1 other change", gezählt über jede Version seit der, die du hattest, mit bis zu drei Highlights. Die Zahlen stammen aus den Release-Notes (`CHANGELOG.md`); eine Notiz, die mit `[feature]`, `[fix]` oder `[other]` beginnt, wird als solche gezählt, andere werden nach ihrem Wortlaut sortiert.

## Der Doctor

`/kit-doctor` prüft die Gesundheit des Projekts: Versionen, Hooks, Backups und die **fünf Bedürfnisse** eines Projekts, jedes markiert als kritisch oder empfohlen mit der Abhilfe in einfachen Worten: Anweisungen (die Projektregeln sind vorhanden), Status (eine Aufgabenliste und eine Statusseite nicht älter als 14 Tage), Überprüfung (ein Playtest oder eine Audit-Liste, sobald etwas Done ist), Umfang (jede Aufgabe sagt, woher wir wissen, dass sie funktioniert) und Übergabe (kein Befehl halb fertig gelassen, eine Übergabenotiz). Es sagt dir in wenigen Zeilen, was in Ordnung ist, was falsch ist und was zu tun ist. `/kit-doctor --fix` repariert die häufigsten Probleme.

## Das Kit selbst prüfen

Die offizielle Prüfung ist `python tests/run_all.py`, ausgeführt vom Stammverzeichnis des Kit-Repositorys. Sie führt jede Testdatei in einem eigenen Prozess aus, dann die Datenschutz-, Skill- und Token-Prüfungen und endet mit einer Zeile wie `247/247 steps passed`. Nutze diese Zahl, um zu sagen, ob eine Änderung sicher ist. Ein Schritt, der besteht, hinterlässt keine temporären Dateien und ein grüner Lauf behält nur seine Zusammenfassung; nach einem Fehler sagt das Log in `_private/test-runs/`, welcher temporäre Ordner behalten wurde.

Verwende nicht das einfache `pytest tests` als Prüfung für das gesamte Kit. Mehrere ältere eigenständige Testdateien rufen `sys.exit()` auf, während sie importiert werden, daher stoppt pytest während der Sammlung mit `INTERNALERROR`. Eine Testdatei mit pytest zu benennen, ist während der Arbeit an dieser Datei immer noch in Ordnung; die Release-Prüfung ist immer `python tests/run_all.py`.

## Die Konsole bewegt sich nicht

Windows hat eine Einstellung: Animationseffekte (Einstellungen, Barrierefreiheit, Visuelle Effekte). Wenn diese aus ist, weist dein Browser die Seite an, Bewegungen zu reduzieren, und die Konsole stoppt die sich bewegenden Dinge: das Licht oben, das Anheben der Panels, den Glanz auf den Balken. Das Atmen der Panels, die pulsierenden Punkte und die Pixelwelle bleiben. Drücke **Motion** im Header, um trotzdem alles zu sehen. Um die Würfelwelle einzeln auszuschalten, führe `localStorage.setItem("kit-pixel-wave","off")` in der Browser-Konsole der Seite aus.

## Wiederherstellungspunkte

`/restore-point` erstellt einen Schnappschuss deines Verse-Codes und deiner Dokumente, zeigt, was sich seitdem geändert hat, oder macht eine Änderung rückgängig. Führe es ohne Argumente aus, um zu sehen, was sich geändert hat. Eine Wiederherstellung zeigt immer, was sich ändern würde, bevor sie etwas tut, und löscht niemals Dateien.

## Was die Agenten im Editor geändert haben

`/editor-changes` listet auf, was die Agenten in den geöffneten Editor geschrieben haben, Sitzung für Sitzung (erstellt, gesetzt, verschoben, gelöscht; Leseaufrufe werden weggelassen). `/editor-changes undo-plan` druckt die Schritte, die die neueste Sitzung rückgängig machen würden. Es fasst den Editor niemals an: Eine Erstellung kann durch Löschen dessen, was erstellt wurde, rückgängig gemacht werden, aber ein geänderter Wert, eine Verschiebung oder eine Umbenennung kann das nicht, weil der alte Wert nicht aufgezeichnet wurde. Für diese sagt es "manual": Nutze das Undo des Editors oder einen Wiederherstellungspunkt für den Verse-Code. Das Löschen in einem echten Projekt wartet immer auf dein Ja.

Nur eine Sitzung darf gleichzeitig in den Editor schreiben. Wenn eine zweite Claude-Sitzung es versucht, wird ihr Schreibzugriff mit einer Nachricht verweigert, die die erste Sitzung nennt; das Lesen wird niemals blockiert. Die Sperre wird nach zehn Minuten ohne Schreibvorgang veraltet. `python Claude/hooks/editor_lock.py status` zeigt, wer sie hält, `release` entfernt sie und `UEFN_KIT_LOCK=0` schaltet sie für eine Sitzung aus.

## Ein Lesevorgang wurde verweigert

Wenn ein Agent versucht, ein ganzes Dokument über 40 KB zu lesen (ein langes Changelog, eine große Handbuchseite, ein großes JSON), verweigert das Kit dies und antwortet mit den Überschriften oder Schlüsseln und den Zeilennummern. Der Agent liest dann einen Teil. Dies spart Tokens und ist kein Fehler. Um eine Datei absichtlich ganz zu lesen, setze `UEFN_KIT_READ_KB` auf eine größere Zahl oder `UEFN_KIT_READ_GUARD=0`, um den Schutz auszuschalten.

## Ein Schreibzugriff wurde durch den Path Guard verweigert

Windows hat keine Sandbox für Claude Code, daher hält ein Hook (`Claude/hooks/path_guard.py`) die Agents innerhalb des Kits und des Projekts. Er verweigert – mit Exit-Code 2 und einer Meldung, die den Pfad nennt – ein Write, Edit oder MultiEdit, dessen Ziel außerhalb der erlaubten Ordner liegt: dieses Projekt und der UEFN Projekt-Ordner um `Content` herum, das Kit-Repo, der Second-Brain-Vault und die vom Kit verwalteten Dateien in `~/.claude`. Er verweigert auch einen neuen Ordner oder eine Kopie eines Projekts innerhalb des UEFN Projekt-Ordners sowie jede Datei in Temp oder Downloads. Die erlaubten Ordner stehen in einer Datei, `Claude/config/path-roots.json` (Tokens, keine Maschinenpfade); um einen weiteren Ordner zu erlauben, füge ihn zu `permissions.additionalDirectories` in `.claude/settings.json` hinzu. Schalte ihn für eine Sitzung mit `UEFN_KIT_PATH_GUARD=0` aus.

**Dies ist ein Best-Effort-Verfahren für Bash.** Eine Bash-Regel sieht nur den Text des Befehls. Der Hook prüft Umleitungen (`>`, `>>`, `2>`), `cp`, `mv`, `copy`, `xcopy`, `robocopy`, `tee`, `touch`, `mkdir`, `sed -i`, `curl -o`, `wget -O`, `unzip -d`, `tar -C`, `git clone` und die PowerShell-Befehle `Copy-Item`, `Move-Item`, `Out-File`, `Set-Content`. Er kann keinen Pfad sehen, der aus einer Variablen erstellt wurde, keine Datei, die von einem Skript geschrieben wurde (`python -c`, eine `.py`-Datei), oder irgendetwas, das ein Programm entscheidet zu schreiben; ein Ziel, das er aus dem Text nicht ermitteln kann, wird durchgelassen. Es ist ein starkes Netz für ehrliche Fehler, keine Mauer gegen einen entschlossenen Angriff. Wenn der Hook ausfällt, geht der Aufruf durch (er blockiert niemals die Arbeit durch einen Fehler). Der Kit Doctor zeigt eine Zeile "Path guard is on". Die Prüfung selbst dauert unter 1 ms; der Großteil der etwa 60 ms, die ein Aufruf im Hook verbringt, entfällt auf den Python-Start.

## Das Gate sagt "not assessed"

`Claude/hooks/release_gate.py` endet mit der Zeile `NOT ASSESSED` und dem Code 2, wenn er einen Teil des Projekts nicht prüfen konnte: der Scan des Pakets wurde nie ausgeführt, es gibt kein Audit, oder eine Playtest-Zeile wurde nicht beobachtet. Es ist kein Fehler und kein Bestehen: führe `/audit` aus, fülle `PLAYTEST.md` durch Spielen aus und prüfe dann erneut. Dasselbe Wort erscheint auf der Score-Seite für ein Kriterium, das keine Aufgabe misst, und in `/kit-doctor` für eine Prüfung, die nicht laufen konnte.

## Überprüfung von Verse vor einem Build

`python Claude/hooks/verse_static.py` liest die Verse-Dateien ohne den Editor und meldet Fehler, die aus dem Text sicher erkennbar sind: unausgeglichene Klammern, gemischte Tabs und Leerzeichen, `@editable` bei einer `var`, `OnBegin` ohne `<override>`, dieselbe Klasse in zwei Dateien definiert und fehlende Imports (eine Warnung). Ein sauberes Ergebnis bedeutet nicht, dass der Code kompiliert: nur `/verse-check` (es benötigt den geöffneten Editor) bestätigt das.

## Die Konsole zeigt einen roten Status

Die Seite kann ihren lokalen Server nicht erreichen. In dieser Reihenfolge:

1. Öffne die Konsole als `http://127.0.0.1:8765/`, nicht als Datei von deiner Festplatte.
2. Starte den Server manuell in einem im Projekt geöffneten Terminal:

```
powershell -ExecutionPolicy Bypass -File Claude\hooks\agent-console-server.ps1
```

oder auf einem beliebigen System mit Python 3:

```
python3 Claude/hooks/agent-console-server.py
```

3. Lade die Seite neu. Wenn du das Kit gerade aktualisiert hast, während der Server lief, starte ihn neu: Er bemerkt Dateiänderungen nicht von selbst. Das Öffnen einer neuen Sitzung erledigt dies für dich.

## Die Konsole ist ruhig, während Agents arbeiten

Es wird nichts angezeigt, bis tatsächlich ein Agent läuft. Wenn Agents laufen und die Seite leer bleibt, prüfe, ob das `.claude/settings.json` des Projekts noch die Hooks des Kits enthält, was `/kit-doctor` für dich erledigt. Nach einem Update von Claude Code, das sein internes Dispatch-Tool umbenennt, bleibt die Konsole auf dieselbe Weise ruhig, bis die Hooks durch ein Kit-Update aktualisiert wurden.

## Die Runde startet mit 0 Teilnehmern, nachdem ich Referenzen geändert habe

Eine Referenz (Gerät zu Gerät, Widget, Asset) oder eine Liste von Referenzen wurde über das MCP gesetzt und der Game Manager hat die Verknüpfung verloren: Seine Einstellungen sehen in Ordnung aus, aber niemand nimmt teil. Der Editor meldet keinen Fehler. Öffne das Gerät und sieh dir die Referenzfelder an; stelle sie manuell oder über einen Wiederherstellungspunkt (`/restore-point`) wieder her. Ab jetzt lesen die Agents eine Referenz vor und nach dem Ändern und stoppen, wenn sie abweicht (Skill `mcp-tool-contracts`). Wenn du die Änderung nicht angefordert hast, bitte den Agent, jede Referenz aufzulisten, die er geschrieben hat (`/editor-changes`).

## Claude verliert UEFN

Der UEFN-Server lauscht standardmäßig auf `http://127.0.0.1:8000/mcp`.

**Das Kit holt es von selbst zurück (v1.124.54).** Wenn ein MCP-Aufruf fehlschlägt, weil der Server weg ist, wartet die Sitzung bis zu 8 Minuten darauf, dass UEFN wieder antwortet, und macht dann weiter; wenn die eigene Verbindung von Claude Code geschlossen bleibt, ruft es die Tools über `python Claude/hooks/uefn_mcp.py call` auf, jedes Mal eine neue Verbindung. Eine Sitzung, die versucht, ihren Zug zu beenden und wegen des MCP auf dich zu warten, wird zurück an die Arbeit geschickt (`uefn_mcp.py wait`, dann die Aufgaben, die den Editor nicht benötigen). Was passiert ist, steht in `Claude/logs/mcp-reconnect.log`. `python Claude/hooks/uefn_mcp.py status` sagt dir sofort, ob der Server antwortet.

Wenn er nicht antwortet, gehe in dieser Reihenfolge vor:

1. **Hört irgendetwas auf Port 8000?** In PowerShell: `Get-NetTCPConnection -LocalPort 8000 -State Listen`. Kein Ergebnis bedeutet, dass der Server aus ist.
2. **Lies das Output Log des Editors** für die Server-Startzeilen. Ein Port-Konflikt wird dort angezeigt.
3. **Er hört zu, aber antwortet nicht?** Führe `npx @modelcontextprotocol/inspector` aus und verbinde dich mit `http://127.0.0.1:8000/mcp` über den Streamable HTTP Transport. Wenn die Tools aufgelistet werden, ist der Server in Ordnung und das Problem liegt auf der Seite von Claude: Starte die Sitzung neu.
4. **Starte den Server manuell** über die Editor-Konsole: `ModelContextProtocol.StartServer`, optional mit einem Port, wie z.B. `ModelContextProtocol.StartServer 8000`.

## Es gibt zwei Dateien namens settings.json

Sie sind unterschiedlich und dürfen niemals manuell zusammengeführt werden. `~/.claude/settings.json` gehört dir: die eigenen Einstellungen von Claude Code. `<project>/.claude/settings.json` gehört zu diesem Projekt: die Hooks und Berechtigungen des Kits. Claude Code liest beide und kombiniert sie. Die vollständige Tabelle findest du unter [Full installation](ch:install#two-files-called-settings-json).

## Auto mode blockiert weiterhin die eigenen Skripte des Kits

Es gibt einen optionalen Block für den Auto mode. Nichts fügt ihn von selbst hinzu: Führe `python tools\auto_mode_block.py apply` aus, wenn du ihn willst. Er teilt der Sicherheitsprüfung von Claude Code mit, welche Ordner und Skripte dir gehören und dass Push- und Publish-Vorgänge dort blockiert bleiben. Er zeigt zuerst den Unterschied an und schreibt nur, wenn du GO eingibst; deine eigenen Einträge werden nicht geändert. Um auch einem Testprojekt zu vertrauen, setze `DREAM_KIT_LAB` auf dessen `Content`-Ordner, bevor du es ausführst. Sieh dir den Unterschied jederzeit mit `python tools\auto_mode_block.py show` an und entferne den Block mit `python tools\auto_mode_block.py remove`. Der Block vertraut Skripten, die Helfer bearbeiten können, also lies ihn, bevor du GO eingibst. `/kit-doctor` weist zudem auf Erlaubnisregeln hin, die zu breit gefasst oder veraltet sind, oder die einen Push zulassen.

## Die Wissens-Seite eines Fab-Produkts sieht alt aus oder hat keinen Checklist-Tab

Die Konsole, die du siehst, wurde vor dem letzten Update gestartet. Führe `update-my-profile.cmd` aus und starte die Konsole dann erneut mit `fab_lab.py console <project> --foreground`: Sie ersetzt nun von selbst eine ältere Konsole desselben Produkts. Drücke Strg+F5 im Browser.

## Die Konsole stoppt von selbst

Der SessionEnd-Hook (`Claude/hooks/agent-console-shutdown.ps1`) stoppt den Konsolen-Server und den Pipeline-Wächter nur dann, wenn die endende Sitzung die letzte interaktive Sitzung ist. Ein Headless-Worker (`claude -p` oder eine von einem Paket gestartete Sitzung) stoppt nichts, ebenso wenig wie eine interaktive Sitzung, während eine andere noch offen ist. Um zu sehen, was entschieden wurde, erstelle eine leere Datei `Claude/logs/shutdown-debug.on`, schließe eine Sitzung und lies dann `Claude/logs/shutdown.log`: Die Zeilen sagen `worker session: nothing stopped`, `left running: N other sessions` oder welcher Prozess gestoppt wurde. Wenn die Pipeline nach einem Neustart aus ist, enthält `Claude/plan/NIGHT-LOG-<date>.md` eine Zeile, die besagt, dass kein Wächter aktiv war und `Claude/STOP` geschrieben wurde: Schalte den Pipeline-Schalter auf der Roadmap-Seite ein.

## Eine Konsolenseite lädt nicht oder endet auf einer Fehlerseite

Seit v1.124.122 sendet die Konsole jede Seite in kleinen Stücken, da auf manchen Windows-PCs ein großes Stück, das an `127.0.0.1` gesendet wurde, abgeschnitten ankam und der Browser nach etwa 20 Sekunden aufgab. Sie weigert sich auch, einen zweiten Server auf einem Port zu starten, der bereits einen hat, und Seiten zeigen immer die Version in `Claude/KIT-VERSION`. Ein Server, der vor dem Update gestartet wurde, läuft noch mit dem alten Code: Starte ihn mit `python Claude/hooks/console_restart.py` neu und drücke dann Strg+F5.

## Die What's new-Seite ist leer

Sie zeigt die Zusammenfassung der letzten Version, die mit dem Kit ausgeliefert wurde. Führe nach einem Release `/kit-update --fetch` aus und öffne eine neue Sitzung. Abschnitte über Mitwirkende füllen sich erst, wenn Lektionen von anderen Erstellern eintreffen.

## Meine Map wird als "nicht veröffentlicht" angezeigt

Die Seite sagt warum. Die üblichen Gründe: Das Projekt hat keinen gespeicherten Island-Code, Epic hat noch keine öffentlichen Daten dafür, oder Epic konnte nicht erreicht werden. Siehe [Community](ch:community).

## Etwas stimmt mit einer Community-Lektion nicht

Verwende **Submit an issue** auf der What's new-Seite. Siehe [Community](ch:community).

## Die automatische Pipeline stoppt bei Editor-Werkzeugen

Eine Sitzung, der niemand zusieht (die Pipeline startet `claude -p`), stoppt beim ersten Editor-Aufruf, der deine Erlaubnis braucht, weil niemand antworten kann. In Builds mit nur einem Gateway-Werkzeug läuft jeder Editor-Aufruf, auch das Lesen, über `mcp__unreal-mcp__call_tool`.

Um ihn zuzulassen, ergänze Folgendes unter `permissions` einer Einstellungsdatei (füge die Zeile zur vorhandenen Liste hinzu, ersetze die Datei nicht):

```json
{ "permissions": { "allow": ["mcp__unreal-mcp__call_tool"] } }
```

- Nur ein Projekt: `<project>/Content/.claude/settings.local.json`
- Alle deine Projekte: `~/.claude/settings.json`

Wenn dein UEFN jedem Werkzeug einen eigenen Namen gibt (43.00), lautet die Regel für den ganzen Server `mcp__unreal-mcp`.

Statt die Datei zu bearbeiten, kannst du in Claude Code `/permissions` eingeben, Allow wählen, dieselbe Regel hinzufügen und Projekt oder Benutzereinstellungen auswählen.

**Risiko:** Mit dieser Regel laufen Aufrufe, die im Level etwas ändern oder löschen, ohne Rückfrage. Die Schutzregeln des Kits, die Aufrufe ablehnen, gelten in Projekten mit dem Kit weiter. Arbeite an einer Karte, die du wiederherstellen kannst.

**Rückgängig:** Zeile löschen (oder die Regel in `/permissions` entfernen) und eine neue Sitzung starten.

> **Note** Im interaktiven Claude Code gibt es diese Sperre nicht: Du bist da und beantwortest die Anfrage. Wenn du die Zeile nicht hinzufügen willst, erledige die Arbeit mit dem Editor interaktiv.

## Immer noch festgesteckt?

Eröffne ein Issue im [GitHub repo](https://github.com/mimmo-the-root/UEFN-dream-bot-team/issues/new/choose) oder frage auf dem [Discord](https://discord.gg/WXF9UgzvRX) des Erstellers. Nenne uns deine Kit-Version (oben auf jeder Konsolenseite angezeigt) und was `/kit-doctor` gesagt hat.
