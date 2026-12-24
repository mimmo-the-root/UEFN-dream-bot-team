<!-- i18n: lang=de source=README.md reviewed=no srcsha=29957bda1ecc -->
<!-- langs -->
**Languages:** [English](../../README.md) &#183; [Italiano](../it/README.md) &#183; [Espa&#241;ol](../es-419/README.md) &#183; [Portugu&#234;s (BR)](../pt-BR/README.md) &#183; [Fran&#231;ais](../fr/README.md) &#183; [Deutsch](README.md) &#183; [&#26085;&#26412;&#35486;](../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../ko/README.md)
<!-- /langs -->

<p><em>Maschinell übersetzt, Korrekturen willkommen. Englischer Ausgangstext (Version 1.124.140).</em></p>

<p align="center"><img src="../../docs/images/logo.jpg" alt="Dream Bot Team for UEFN: AI agents for Fortnite maps" width="640"></p>

# UEFN Dream Bot Team: KI-Agenten und MCP-Tools für Fortnite-Maps

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg?style=flat-square)](LICENSE) [![Latest release](https://img.shields.io/github/v/release/mimmo-the-root/UEFN-dream-bot-team?style=flat-square)](https://github.com/mimmo-the-root/UEFN-dream-bot-team/releases) [![Tests](https://img.shields.io/github/actions/workflow/status/mimmo-the-root/UEFN-dream-bot-team/tests.yml?branch=main&label=tests&style=flat-square)](https://github.com/mimmo-the-root/UEFN-dream-bot-team/actions/workflows/tests.yml) [![GitHub stars](https://img.shields.io/github/stars/mimmo-the-root/UEFN-dream-bot-team?style=flat-square)](https://github.com/mimmo-the-root/UEFN-dream-bot-team/stargazers)
![UEFN: Unreal Editor for Fortnite](https://img.shields.io/badge/UEFN-Unreal_Editor_for_Fortnite-blueviolet?style=flat-square&logo=fortnite&logoColor=white) ![Verse code](https://img.shields.io/badge/Verse-code-informational?style=flat-square) ![format: Agent Skills](https://img.shields.io/badge/format-Agent_Skills-0A7BBF?style=flat-square) ![last commit](https://img.shields.io/github/last-commit/mimmo-the-root/UEFN-dream-bot-team?style=flat-square) ![Claude Code kit](https://img.shields.io/badge/Claude_Code-kit-orange?style=flat-square) ![Fortnite maps](https://img.shields.io/badge/Fortnite-maps-blue?style=flat-square) [![Sitemap](https://img.shields.io/badge/sitemap-xml-lightgrey?style=flat-square)](https://mimmo-the-root.github.io/UEFN-dream-bot-team/sitemap.xml) [![Downloads](https://img.shields.io/github/downloads/mimmo-the-root/UEFN-dream-bot-team/total?style=flat-square&label=kit%20downloads&color=success)](https://github.com/mimmo-the-root/UEFN-dream-bot-team/releases)
![UEFN MCP tools mapped](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.mcp_tools&label=UEFN%20MCP%20tools%20known%20%2843.00%20list%29&color=informational&style=flat-square) ![proven UEFN MCP recipes](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.recipes_earlier_uefn&label=MCP%20recipes%20proven%20on%20an%20earlier%20UEFN&color=informational&style=flat-square) ![AI agents](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.agents&label=AI%20agents&color=success&style=flat-square) ![skills](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.skills&label=skills&color=informational&style=flat-square) ![lessons](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.lessons&label=genre%20lessons&color=success&style=flat-square)


**Dream Bot Team** ist ein kostenloses Open-Source-Claude Code-Kit, das UEFN (Unreal Editor for Fortnite)-Maps mit einem Team von KI-Agenten erstellt, testet und verbessert. Du beschreibst das Spiel; das Team plant es, baut es über das UEFN MCP, schreibt den Verse-Code, überprüft seine eigene Arbeit mit zwei unabhängigen Prüfern und hält an, um dich zu fragen, wann immer ein Schritt an dir ist. Nichts wird hinter deinem Rücken gelöscht und nichts wird veröffentlicht, bis du es sagst.

**[Die Idee dahinter](docs/PHILOSOPHY.md)** (fünf Minuten) | **[Die Geschichte](docs/MANIFESTO.md)** | **[Das Handbuch](https://mimmo-the-root.github.io/UEFN-dream-bot-team/)**

v1.114 ist der **erste Meilenstein**, nicht das Ende: der gesamte Kreislauf von einer Idee bis zu einem spielbaren MVP und eine Basis für weitere Verbesserungen. Wir hören hier nicht auf.

## Was du bekommst

- **Fünfunddreißig Agenten, jeweils ein Auftrag** (zwanzig Team-Agenten, fünf UEFN MCP-Sub-Agenten für das Labor und zehn Bereichs-Agenten, die jeweils einen Teil der Editor-Tools verwalten). Derjenige, der den Code schreibt, überprüft ihn niemals.
- **Ein "Plan-zuerst"-Kreislauf.** Idee, Spezifikation, Plan, Aufgaben, Umgebung, Build, Audit, Bereitstellung. Eine Aufgabe ist erst erledigt, wenn zwei unabhängige Prüfer zustimmen, und ein Schritt, der dir gehört, wird als "du bist dran" angezeigt, niemals als grün.
- **Das gesamte UEFN MCP erfasst und verfolgt.** 109 Toolsets und 1676 Tools auf UEFN 6.0.0 (668 lesen, 905 schreiben, 103 ausführen, wie vom Server gemeldet; 807 auf 43.00, 388 auf 42.40), selbst gefunden und verglichen, sodass ein stilles Update oder ein umbenanntes Tool bemerkt wird; jedes Tool befindet sich in einem von fünf Zuständen (bewährt auf diesem UEFN, bewährt auf einem früheren UEFN und hier neu abspielbar, beantwortet, nicht versucht, neu abzuspielen) und bekannte Editor-Abstürze werden abgelehnt.
- **Ein Free-Model-Keeper, standardmäßig aktiviert.** Ein kleiner Hintergrundhelfer prüft nur kostenlose Modelle (eine Runde alle 10 Minuten, höchstens 100 Aufrufe am Tag, niemals ein kostenpflichtiges Modell, in jedem Router-Modus). Um ihn auszuschalten, verwende den Keeper-Schalter auf der Models-Seite der Konsole oder erstelle die Datei `Claude/KEEPER-STOP`; es kostet nichts.
- **Ein Katalog von 223 Spielmechaniken** (`/mechanic`): was jede benötigt, ihre Grenzfälle und üblichen Fehler und wie UEFN das macht.
- **Eine Agent Console.** Ein lokales Dashboard: wer arbeitet, wo das Spiel steht, was dich braucht, was es gekostet hat und eine Score-Seite, die das Spiel mit seinem eigenen Plan vergleicht.
- **Es lernt von deinen Maps** und behält deine Daten auf deinem Computer. Das Teilen von Lektionen ist optional und standardmäßig privat.
- **Ein Fab-Modus** für Produkte, die du verkaufst: Das Kit prüft das Paket gegen die Regeln von Epic und schreibt den Eintrag sowie das Benutzerhandbuch und installiert nichts in das Produkt.
- **Kostenlos, MIT-lizenziert**, für eine Insel oder fünfzig.

## Was bewiesen ist und was nicht

Wir trennen das, was in einem echten Editor lief, von dem, was nur offline geprüft wurde. Jedes Release wiederholt diese Tabelle.

| Teil | Status |
|---|---|
| UEFN MCP recipes (599 von 614) | Jedes einzelne wurde in einem Live-Editor einer früheren UEFN (43.00 und früher) ausgeführt und ausgelesen. Keines ist bisher auf dem aktuellen UEFN Build (6.0.0) bewiesen: Der Beweis zählt erst, wenn der UEFN Build damit aufgezeichnet wurde, daher werden sie als bewiesen auf einer früheren UEFN angezeigt, um sie hier erneut abzuspielen |
| Chicken Roundup Pilot-Map (durch das MCP erstellt, Verse kompiliert, Referenzen ausgelesen) | Erstellt und aus einem echten Editor ausgelesen; eine vollständige Runde mit Spielern wird validiert und diese Zeile ändert sich, sobald sie gespielt wurde |
| Konsolen-Seiten, Design-Regeln, Kit-Tests | Offline durch Tests und `ui_lint.py` geprüft; `tools/shoot_consoles.py` öffnet jede Seite in einem echten Browser |
| Fab-Checks, Wirtschafts-Simulator, Jam-Checks, statischer Verse-Check | Offline an Beispielprojekten geprüft |

## Wann du dieses Kit NICHT brauchst

- Du änderst ein Gerät oder eine Zeile Verse. Frag Claude Code direkt; der Plan, die Überprüfung und die Dokumente des Kits sind für eine Zehn-Minuten-Korrektur zu viel Aufwand.
- Du schreibst Verse bereits flüssig und ein Assistent reicht dir. Das Kit lohnt sich, wenn du viele Maps verwaltest oder einen Prüfpfad benötigst.
- Dein Projekt ist nicht UEFN. Die Rezepte, die MCP-Map und die Agents drehen sich komplett um Unreal Editor for Fortnite.
- Du nutzt kein Claude Code oder möchtest keine zusätzlichen Dateien in deinem Projekt. Ein Map-Projekt erhält einen `Claude/` Ordner und Projektregeln (ein Fab-Produkt erhält keine).
- Du willst den günstigstmöglichen Token-Verbrauch. Zwei Reviewer und lebendige Dokumente kosten absichtlich Token.

## Von der Idee zum spielbaren Spiel

| Schritt | Du tippst | Claude schreibt | Du entscheidest |
|---|---|---|---|
| Idee, Genre, Spezifikation | `/spec "deine Idee"` | `GAME-SPEC.md` (Loop in 5 Zeilen, Stories, Erfolgskriterien, Risiken, Quellen) | das Genre, eine Freigabe |
| Prinzipien und Plan | `/game-plan` | `CONSTITUTION.md`, `PLAN.md` | eine Freigabe |
| Aufgaben | `/task-list` | die Aufgaben-Tabelle in `ROADMAP.md` | nichts |
| Check | `/consistency` | ein schreibgeschützter Bericht | was zuerst behoben werden muss |
| Umgebung und Playtest | `/environment`, `/environment --playtest` | die Umgebungs-Ausgabe, `PLAYTEST.md` | die Schritte, die nur du tun kannst |
| Audit | `/audit` | `AUDIT.md`: kleine Bugs behoben, schwerwiegende aufgelistet | was mit jedem schwerwiegenden Fehler zu tun ist |
| Auslieferung | `/delivery` | `DELIVERY-GATE.md` | hake jedes Kästchen selbst ab, erstelle das private Release |

### Probiere die Pilot-Demo aus

Das Kit enthält Chicken Roundup: Spezifikation, Plan, Aufgaben und eine Playtest-Checkliste. **Verwende nicht deine echte Map.** Erstelle ein neues leeres UEFN-Projekt, öffne Claude Code im entsprechenden `Content`-Ordner, führe `/kit-update` aus, dann `/demo` (mit dir) oder `/demo --auto` (die KI genehmigt jeden Schritt). Eine Stoppuhr auf der Docs-Seite misst die Laufzeit. Wenn sie bei Rot anhält, tue nur das, was dort steht, und fahre fort.

## Die Agent Console

Ein Design-System für jede Seite: Farbe bedeutet Status (Grün erledigt, Gelb du bist dran, Rot blockiert, Cyan läuft, Grau nicht gestartet), nur einfache Animationen, lesbarer Kontrast, klare Worte. Siehe [console design](docs/console/DESIGN.md) und [console product](docs/console/PRODUCT.md).

**Console**, das Team bei der Arbeit (Demodaten):

![Agent Console](docs/images/agent-console.png)

**Docs**, von der Idee bis zur Auslieferung, mit der nächsten Aktion und wer gerade dran ist:

![Docs page, Plan tab](docs/images/agent-console-docs-plan.png)

**Skills**, was auf dich wartet und was das Kit gelernt hat:

![Knowledge page](docs/images/agent-console-skills.png)

**Flow**, die Pipeline als Board, mit Token pro Agent:

![Flow page](docs/images/agent-console-flow-of-flows.png)

Außerdem: **Stats** (Zeit und Token), **Score** (das Spiel gegen seinen Plan, Kriterium für Kriterium), **News** (was sich im Kit geändert hat), **Models** (freies Routing und Keys) und **Fab** (ist das Produktpaket bereit).

## Was gibt es Neues (v1.108 - v1.124.150)

- **v1.124.108 bis v1.124.150**: Die automatische Pipeline hat einen Ein/Aus-Schalter und einen Schalter pro Aufgabe oder Release, bereinigt sich selbst und rotiert ihre Protokolle; die Problems-Seite listet nur das auf, was noch nicht in Ordnung ist; die Flow-Seite zeigt immer, was die Pipeline gerade tut; die Konsole und das Handbuch sind in mehr Sprachen verfügbar (`i18n/`).
- **v1.124.107**: Die Watchdog-Tests bestehen auf einem Rechner ohne installiertes Claude Code oder OpenCode (GitHub runners).
- **v1.124.95**: Das Kit agiert nur in UEFN-Projekten und stoppt nur die Konsole, die es selbst gestartet hat, niemals ein Programm, das lediglich den Port belegt.
- **v1.124.94**: Die automatische Pipeline startet ihren eigenen Worker (Claude Code headless oder OpenCode, je nachdem, was installiert ist; Einstellung `pipeline.worker`) und meldet klar, wenn ein Worker-Programm fehlt.
- **v1.124.92**: Cod beansprucht jedes Relay-Paket per Skript (laufender Ordner, Live-Lease, HEARTBEAT, ROADMAP.md-Aufgabe), sodass die Tasks-Seite stimmt, während es arbeitet.
- **v1.124.68**: Die What's new-Seite entfernt die Game-Jam-Karte und die Liste der geparkten Dateien startet selbstständig einen erneuten Versuch.
- **v1.124.67**: `exit` schließt den Konsolenserver und den Pipeline-Guardian, und der Stop-Hook-Fehler nach einem Kit-Update ist behoben.
- **v1.124.66**: Die Release-Prüfungen bestehen auf GitHub: Ein hängender Test lässt den Runner nicht mehr abstürzen, der Windows-spezifische reset-lab-Test wird andernorts übersprungen.

- **v1.124.61**: Sicherheitsfixes im Router: Header-Werte können keine Antwort mehr aufteilen, das Verkleinern von Transkripten liest den Text in einem Durchgang, die Origin-Prüfung verweigert einen abschließenden Zeilenumbruch.

- **v1.124.60**: Drei Kostenmodi (bezahlt/gemischt/kostenlos), die Fortschritts-Sonde behält gestartete Pakete bei, Model Keeper ohne Obergrenze, Hot-Cache pro Worker, Guardian/Watchdog repariert, Entscheidungsweg für ein einzelnes Modell.

- **v1.119, ein Agent pro Bereich.** Zehn Agenten besitzen jeweils einen Teil der 807 Editor-Tools (Reads, Level und PCG, Assets, Devices, Scene Graph, Verse und Sessions, UI, Effekte und Audio, Profiling, Sequencer); der Guard hält jeden in seinem eigenen Bereich.
- **v1.118, Mechaniken.** Ein Katalog von 223 Mechaniken mit `/mechanic find`, `show` und `check`; 90 Referenzlektionen für neun Genres; Barrierefreiheitsprüfungen im Delivery-Gate; "Approve all" für Lektionspakete; die Knowledge-Nummern folgen dem Lab.
- **v1.117, UEFN 43.00.** Neue Tool-Namen, automatische Erkennung neuer, umbenannter und entfernter Tools, Epic's Skills, `uefn-version-upgrade` für jedes Release, Quests, Profiling- und PCG-Skills, die Loop-Leiste jedes Releases auf der Docs-Seite, und die Konsole sieht die Skripte des Workers.
- **v1.116, ehrliche Prüfungen.** Eine Prüfung, die nicht nachsehen konnte, wird als nicht bewertet und niemals als bestanden gemeldet (Delivery-Gate, Score, `/kit-doctor`), und ein Dokument über 40 KB wird in Teilen gelesen, nicht als Ganzes.
- **v1.115, Genre-Guides und Design-Regeln.** Start-Guides für Strategie (Tower Defense), Shooter, Deathrun und Platformer, Adventure und RPG, Simulation und Tycoon sowie Survival und Roguelike; sieben Mechanik-Rezepte (Lootbox, Wellen, Shop, Levels, Bedürfnisse, geordnete Schritte, Checkpoints); kurze Design-Regeln für Spielgefühl, Layout, Kamera und Sound sowie Gegner; der Motion-Button und das Licht am oberen Rand funktionieren wieder.
- **v1.114, Studium und Design.** `/spec` und `/game-plan` starten vom Wissen des Kits aus und schreiben ihre Quellen; `/environment` listet auf, was nur du tun kannst; ein Design-System für alle Konsolenseiten (`console-ui` Skill und `ui_lint.py`), hellere Impulse, ausgerichtete Zahlen, keine Seitenstreifen; die Idee und Philosophie in Wort und Bild.
- **v1.113, von SPEC.md zu Aufgaben.** `/game-plan`, `/task-list`, `/consistency`.
- **v1.112, starte mit einer Idee.** `/spec` mit Genre, drei Varianten und messbaren Kriterien.
- **v1.111, ein Workflow für alles, was du teilst.** Lektionen, Rezepte, Skills und MCP-Proof teilen Zustände und Buttons.
- **v1.110, Knowledge-Seite nach Tabs, LEARN, Fab-Checkliste.**
- **v1.109, Fab-Produkte, Wirtschafts-Simulator, sicheres Editieren** (Editor-Sperre, Undo-Plan, statische Verse-Prüfung).
- **v1.108, bereit für den Jam und die Score-Seite**; das Kit aktualisiert sich selbst von GitHub.

Jede Version befindet sich in [CHANGELOG.md](CHANGELOG.md).

## Erste Schritte

Lies **[das Handbuch](https://mimmo-the-root.github.io/UEFN-dream-bot-team/)**: ein 15-minütiger Schnelleinstieg, das vollständige Setup (einmal pro Maschine, dann einmal pro Projekt), das Team, die Konsolenseite für Seite und Fehlerbehebung. Dasselbe Handbuch läuft innerhalb des Kits unter `http://127.0.0.1:8765/manual/`, während der Konsolenserver aktiv ist. Das Setup enthält absichtlich einige manuelle Schritte, damit du siehst, was installiert wird.

## Repo-Struktur

```
project-template/       Files copied into each map project's Content/ folder (hooks, document
                         templates, the Agent Console, the project rules)
user-level-agents/       The 35 agent definitions, installed once into ~/.claude/agents/
user-level-memory/       Base rules loaded in every session
user-level-skills/       Shared skills, installed once into ~/.claude/skills/
second-brain-template/   Optional Obsidian vault for reusable mechanics
docs/                    The manual, the console design, the philosophy and manifesto, decisions
CHANGELOG.md             Version history
```

## Mitwirken

Issues und Pull Requests sind willkommen, siehe [`CONTRIBUTING.md`](CONTRIBUTING.md). Wenn du einen Fehler im Kit selbst findest, öffne ein Issue mit dem betroffenen Agenten oder Hook und beschreibe, was du erwartet hast im Vergleich zu dem, was passiert ist. Bitte befolge den [Code of Conduct](CODE_OF_CONDUCT.md); melde Sicherheitsprobleme privat wie in [`SECURITY.md`](.github/SECURITY.md) beschrieben. Designideen für die Skills-Mechaniken sind aus einem Drittprojekt angepasst (MIT, siehe `THIRD-PARTY-NOTICES.md`).

## Lizenz

MIT, siehe [`LICENSE`](LICENSE). Nutze es, fork es, liefere es im Setup deines eigenen Teams aus.
