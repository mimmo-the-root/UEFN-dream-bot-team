<!-- i18n: lang=de source=docs/manual/install.md reviewed=no srcsha=cf5932ad5bb4 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Maschinell übersetzt, Korrekturen willkommen. Englischer Ausgangstext (Version 1.124.140).</em></p>

# Vollständige Installation

Der [Schnellstart](ch:quick-start) ist der kurze Weg. Dieses Kapitel ergänzt alles, was dort ausgelassen wurde: das Unreal Engine Skills Plugin, das Upgrade einer alten Installation, die optionalen Extras, was die erste Sitzung bewirkt und wie man ein Projekt aktualisiert, ohne etwas zu verlieren.

## Zwei Phasen, zwei Ordner

Das Verwechseln der Phasen ist die häufigste Ursache für Verwirrung, also präge dir diese Tabelle ein.

| | Phase 1: Umgebung | Phase 2: Projekt |
|---|---|---|
| Häufigkeit | Einmal pro Computer | Einmal pro UEFN-Projekt |
| Du startest `claude` von | Dem UEFN **Installationsordner** (unter Windows normalerweise `C:\Program Files\Epic Games\Fortnite`) | Dem eigenen `Content/`-Ordner des Projekts |
| Was es bewirkt | Bringt den MCP-Server zum Laufen und registriert ihn bei Claude | Installiert das Projektgerüst und verbindet es mit diesem Projekt |

## Phase 1 im Detail

Die Schritte des [Schnellstarts](ch:quick-start) (die `.mcp.json`-Datei, *Auto Start Server*, das Kopieren von Agenten und Skills, das Registrieren des Servers) sind Phase 1. Dies sind die Teile, die hier nicht wiederholt werden.

### Prüfen, ob der Server auf Anfragen wartet

Der Standard-Port ist 8000. Führe unter Windows `netstat -ano | findstr :8000` aus; unter macOS oder Linux führe `lsof -i :8000` aus. Eine Zeile, die den Port als "listening" (horchend) anzeigt, bedeutet, dass es funktioniert hat. Wenn gar keine Ausgabe erfolgt, bedeutet das, dass es nicht funktioniert hat: Prüfe, ob `.mcp.json` im richtigen Ordner liegt, ob UEFN **nach** dem Erstellen der Datei neu gestartet wurde und ob *Auto Start Server* wirklich aktiviert ist.

### Upgrade von einem älteren Kit: Lösche die ausgemusterten Agenten

Das Kopieren von `user-level-agents/` nach `~/.claude/agents/` fügt nur Dateien hinzu oder ersetzt sie. Lass `mcp-build.md`, `mcp-level.md` und `mcp-material-vfx.md` weg: sie sind nur für das Experimentierlabor. Ein Agent, den das Kit inzwischen umbenannt oder ausgemustert hat, bleibt auf der Festplatte und kann weiterhin aus Gewohnheit aufgerufen werden. In der Konsole erscheint er als ein Agent, der nicht in der Liste steht. Bevor du eine neue Version kopierst, vergleiche die Dateiliste mit dem, was sich in `~/.claude/agents/` befindet, und lösche alles, was nicht einer der 35 Agenten ist, die unter [Dein Team](ch:your-team) aufgelistet sind.

### Installiere das Unreal Engine Skills Plugin von Anthropic

Es ist ein separates Plugin, das von Anthropic gewartet wird und dieses Kit ergänzt. Es benötigt Git auf deinem Computer ([Git for Windows](https://gitforwindows.org/) unter Windows).

> **Warnung** Wenn Claude Code bereits in PowerShell lief, als du Git installiert hast, sieht dieses Fenster den neuen `git`-Befehl nicht. Schließe das Fenster und öffne ein neues, bevor du fortfährst, sonst schlägt die Plugin-Installation mit der Meldung "Git is missing" fehl.

Führe dann dies innerhalb von Claude Code aus:

```
/plugin install unreal-engine-skills-for-claude-code@claude-plugins-official
```

### Optional: ein zweites Gehirn in Obsidian

Ein separates Wiki, außerhalb jedes Projekts, gepflegt durch den `second-brain-librarian`-Agenten. Wiederverwendbare Mechaniken, Lektionen und das Wissen des Kits selbst werden dort einmal geschrieben und in jedem Projekt wiedergefunden. Es ist deaktiviert, bis du ihm einen Ordner zuweist: Überspringst du diesen Schritt, funktioniert das Kit trotzdem, aber jede Map beginnt bei Null. [Wie das Kit denkt](ch:how-the-kit-thinks) erklärt, was es enthält und wie die Helfer es nutzen.

1. Erstelle einen Vault an einer beliebigen Stelle auf deinem Computer (nicht innerhalb eines UEFN-Projekts) mit den Ordnern `raw/`, `wiki/` und `output/` und kopiere `second-brain-template/CLAUDE.md` in das Stammverzeichnis des Vaults.
2. Prüfe den Dateinamen über ein Terminal (`dir CLAUDE*` unter Windows, `ls CLAUDE*` anderswo). Er muss exakt `CLAUDE.md` lauten.
3. Kopiere `second-brain-template/wiki/kit/` in den `wiki/`-Ordner des Vaults und füge eine Zeile dafür in `wiki/index.md` hinzu. Er enthält das Kit-Handbuch als Wiki-Seiten, sodass die Helfer Fragen wie "Wie macht das Kit das?" aus dem zweiten Gehirn beantworten können.
4. Öffne `~/.claude/CLAUDE.md` und lege den vollständigen Pfad des Vaults als "Second brain path" in Regel 11 fest. Ab der nächsten Sitzung gibt ein Hook `wiki/hot.md` und die Anzahl der noch aufzunehmenden Rohquellen aus, und ein weiterer führt die kostenlosen Prüfungen (kaputte Links, in `raw/` nicht gefundene Zitate) nach jeder Seite aus, die der Bibliothekar schreibt.

> **Warnung** Der Datei-Explorer blendet bekannte Erweiterungen aus, sodass eine Datei als `CLAUDE.MD.md` gespeichert werden kann und identisch mit dem richtigen Namen aussieht. Nur das Terminal sagt dir die Wahrheit.

### Optional: kürzere Antworten

Das Drittanbieter-Plugin `caveman` macht Claudes Antworten deutlich kürzer und spart Output-Token. Es ist nicht Teil des Kits und nicht erforderlich. Die eigenen Kostenregeln des Kits (günstige Modelle, kleine/mittlere/große Aufgaben-Dimensionierung, Historien-Kürzung) erledigen bereits den Großteil der Einsparungen.

## Phase 2 im Detail

Öffne vor der ersten Sitzung in UEFN die **Projekteinstellungen** für dieses Projekt und aktiviere *Python Editor Scripting* und *UEFN MCP Toolsets*. Dies gilt pro Projekt und kann nicht übersprungen werden.

Kopiere die **Inhalte** von `project-template/` in den `Content/`-Ordner des Projekts, öffne dort ein Terminal, starte `claude` und sage: *Read Claude/SETUP-INSTRUCTIONS.md and set up this project.* Der Agent macht dann Folgendes:

1. liest den echten Projektnamen aus dem Ordner über `Content/` und schreibt ihn in `CLAUDE.md`;
2. prüft, ob die MCP-Verbindung tatsächlich von diesem Ordner aus antwortet;
3. fragt dich, was das Projekt ist, welchen Typ es hat und ob es Konventionen gibt;
4. listet die verfügbaren MCP-Tools auf und richtet den Post-Playtest-Hook ein;
5. prüft, ob das in UEFN geöffnete Projekt das richtige ist;
6. führt erst dann `project-bootstrap` für die erste Analyse aus.

Du kannst `SETUP-INSTRUCTIONS.md` danach an seinem Platz lassen; es schadet nicht.

> **Hinweis** Der MCP-Server bedient immer das Projekt, das **in UEFN geöffnet** ist, nicht den Ordner, in dem du Claude gestartet hast. Öffne zuerst das Projekt in UEFN, dann starte die Sitzung. Jeder Agent, der den Server verwendet, prüft dies, bevor er irgendetwas anfasst.

## Ein Projekt aktualisieren

> **Hinweis** Wenn du das Kit **vor v1.108.3** installiert hast, aktualisiere es einmal von Hand: Führe `/kit-update --fetch` in einer Session aus (oder `update-my-profile.cmd` aus dem Repository-Ordner) und öffne dann eine neue Session. Ältere Kits schauen nie auf GitHub, daher können sie die neue Version nicht allein finden. Ab v1.108.3 lädt eine Hintergrundprüfung beim Start der Session (höchstens alle 6 Stunden) neue Releases von selbst herunter, und jedes Projekt folgt bei seiner nächsten Session. Um dies auszuschalten, erstelle eine leere Datei `~/.claude/kit-auto-update.off`.

Der einfache Weg ist unter [Troubleshooting](ch:troubleshooting) beschrieben: Wenn `~/.claude/kit-template/` vorhanden ist, aktualisiert jede Session die Kit-Dateien des Projekts, das du öffnest. Wenn du es lieber von Hand machst, gilt diese Regel.

**Jederzeit sicher zu überschreiben:** `Claude/hooks/` (die Konsole, ihr Server und jeder Hook), `Claude/reference/`, `Claude/community/`, `Claude/SETUP-INSTRUCTIONS.md` und `.claude/settings.json` (erstelle zuerst ein Diff, falls du einen Hook-Matcher bearbeitet hast).

**Niemals überschreiben:** `Claude/docs/` (SPEC, STATUS, ROADMAP, BUGS: die gesamte Historie des Projekts), deine `CLAUDE.md` und `Claude/logs/`. Dies sind die eigenen Daten des Projekts. Der projektbezogene Speicher der Agents befindet sich vollständig außerhalb des Ordners und wird so oder so nicht berührt.

Führe nach einem Update einen Hard-Refresh des Konsolen-Tabs durch. Die alte Seite könnte sich noch im Browser befinden.

### Das Update fügt Schutzregeln hinzu

Seit v1.124.157 fügt das Kit-Update auch Schutzregeln zur `.claude/settings.json` des Projekts hinzu, unter `permissions.deny`. Eine Deny-Regel ist etwas, das Claude nicht tun darf. Die Liste steht in der Kit-Datei `Claude/config/protection-rules.json` der Vorlage und enthält heute eine Regel: `Edit(tests/acceptance/**)`, sodass Claude die Dateien in `tests/acceptance/` nicht bearbeiten kann (die Prüfungen, die sagen, ob die Arbeit erledigt ist). Eine Neuinstallation erhält dieselbe Regel.

- Es werden nur Deny-Regeln hinzugefügt. Das Update fügt niemals eine Allow- oder Ask-Regel hinzu und entfernt deine Regeln niemals und ordnet sie nie um.
- Die vorherige Datei wird zuerst unter `Claude/logs/kit-backup/` gespeichert.
- Die Meldung beim Sitzungsstart nennt jede Regel, die hinzugefügt wurde.
- Wenn du eine Regel entfernst, wird sie nicht erneut hinzugefügt. Das Projekt merkt sich das in `Claude/config/kit-protection-state.json`; behalte diese Datei.

## Ein Projekt auf einem zweiten Computer

Die Registrierung des MCP Servers wird pro Computer gespeichert. Ein Projekt, das du auf Computer A eingerichtet hast, zeigt daher keine MCP Tools, wenn du es zum ersten Mal auf Computer B öffnest. Das bedeutet nicht, dass es eine neue Einrichtung benötigt. Führe Phase 1 einmal auf Computer B durch; die Agents registrieren den Server selbst, wenn sie merken, dass er fehlt.

## Zwei Dateien namens settings.json

Dein Computer hat zwei Ordner namens `.claude`, jeder mit seiner eigenen `settings.json`, und sie werden nie von Hand zusammengeführt.

| | `~/.claude/settings.json` | `<project>/.claude/settings.json` |
|---|---|---|
| Ort | In deinem Benutzerordner, einer pro Computer | In jedem Projekt, einer pro Projekt |
| Erstellt von | Claude Code selbst | Dem Kit, kopiert aus `project-template/` |
| Enthält | Deine persönlichen Einstellungen (Theme, Update-Kanal) | Den Post-Playtest-Hook und die Berechtigungen dieses Projekts |
| Was ist zu tun | Nicht anfassen | Mit dem Rest von `project-template/` kopieren |

Claude Code liest beide und legt die des Projekts über deine.
