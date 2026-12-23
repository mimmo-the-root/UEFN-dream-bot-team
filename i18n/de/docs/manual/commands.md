<!-- i18n: lang=de source=docs/manual/commands.md reviewed=no srcsha=ac2551dad030 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Maschinell übersetzt, Korrekturen willkommen. Englischer Ausgangstext (Version 1.124.140).</em></p>

# Alle Befehle

Gib einen Befehl in den Chat von Claude Code ein. Ein Befehl wird nie von alleine ausgeführt: Du gibst ihn ein, und jede Änderung wartet weiterhin auf deine Zustimmung. Diese Liste wird aus den Befehlsdateien erstellt, daher ist sie immer auf dem aktuellen Stand.

## Von der Idee zum Spiel, der Reihe nach

| Befehl | Was er tut | Wann |
|---|---|---|
| `/spec [idea or material] [--new-idea] [--improve N] [--jam] [--days N] [--theme "..."]` | Starte ein Spiel basierend auf einer Idee oder überarbeite dessen Spezifikation: Genre, bewertete Idee, 5-Zeilen-Loop, Spezifikation v0, technische Risiken, eine Zustimmung | Du hast eine Idee oder keine: fange hier an. |
| `/mechanic find WORDS | show ID | check ID ID ...` | Suche nach einer Spielmechanik (was sie benötigt, ihre Parameter, Grenzfälle, Fehler, wie UEFN sie umsetzt) oder prüfe eine Reihe von Mechaniken, bevor du sie erstellst | Du entscheidest, was das Spiel tut: suche eine Mechanik oder prüfe eine Reihe vor dem Erstellen. |
| `/game-plan [--jam]` | Wandle die genehmigte Spielspezifikation in die Prinzipien (CONSTITUTION.md) und den technischen Plan (PLAN.md) um, mit einer Zustimmung | Die Spezifikation ist genehmigt. |
| `/task-list` | Unterteile den genehmigten Plan in Aufgaben (T-xxx) mit überprüfbaren Kriterien, Stories, Abhängigkeiten und Markierungen für parallele Aufgaben, bereit für den Coder | Der Plan ist genehmigt. |
| `/consistency` | Nur-Lese-Kohärenzprüfung von Spezifikation, Plan und Aufgaben mit einem Schweregrad pro Befund, vor dem Erstellen oder nach einer Änderung | Vor dem Erstellen: Stimmen Spezifikation, Plan und Aufgaben überein? |
| `/environment [--playtest]` | Überprüfe die Umgebung für das geplante Spiel (nur lesen), repariere sichere Dinge, liste auf, was nur der Besitzer tun kann, dann die Playtest-Checkliste | Vor dem Erstellen und vor dem Playtest. |
| `/audit [fix]` | Prüfe das fertige Spiel auf Fehler: Behebe kleinere Fehler selbst innerhalb der Grenzen, liste die schwerwiegenden für den Besitzer auf | Ein Build ist fertig: Prüfe ihn gegen die Regeln, Fab und die Insel-Compliance. |
| `/delivery` | Vor der Auslieferung: die Liste dessen, was nur der Besitzer tun kann, das private Release, die Speicherprüfung mit den Flags des Besitzers, dann der Playtest | Vor dem privaten Release. |

## Dem Kit bei der Arbeit zusehen

| Befehl | Was er tut | Wann |
|---|---|---|
| `/demo [--auto]` | Der gesamte Kit-Ablauf an einem Pilotspiel, von der Idee bis zum Playtest, zeitgesteuert: /demo mit dir, /demo --auto ohne eine einzige Frage | Du möchtest den gesamten Ablauf an einem Pilotspiel in einem neuen, leeren Testprojekt beobachten. |

## Fab und Jam

| Befehl | Was er tut | Wann |
|---|---|---|
| `/fab-check` | Führe alle Fab-Prüfungen für dieses Produkt aus, schlage dann eine Lösung für jedes Problem vor und wende die vom Besitzer gewählten an |  |
| `/concept-card` | Bewerte eine Spielidee nach Epics sieben Jam-Kriterien sowie Machbarkeit und Umfang (von 100) und schreibe die Konzeptkarte |  |
| `/jam-check` | Überprüfe einen Jam-Beitrag vor dem Einreichen (Verse-Header, Asset-Namen und Pfadlänge, Dev Log, Konzeptkarte) plus die manuelle Liste |  |
| `/devlog` | Schreibe das Jam-Entwicklerprotokoll (was wurde Tag für Tag gebaut und wie wurde KI verwendet) aus den Protokollen des Kits |  |
| `/text-scan` | Scanne Publikationstexte auf Emojis, dekorative Unicode-Zeichen und unsichtbare Zeichen |  |
| `/ui-kit-check` | Prüfe, ob das Verse UI Kit von Epic und dessen AGENTS.md installiert sind und ob Epic den Leitfaden geändert hat |  |

## Verse und der Editor

| Befehl | Was er tut | Wann |
|---|---|---|
| `/verse-check` | Fordere das geöffnete UEFN auf, das Verse-Projekt zu bauen und Fehlerfreiheit / Fehler / nicht analysiert zu melden |  |
| `/verse-map` | Erstelle oder aktualisiere die Verse-Map (Index, Komponentenkarten, Symbole, Verkabelung), damit nichts neu gelesen werden muss |  |
| `/editor-changes` | Was die Agents im geöffneten Editor geändert haben, Sitzung für Sitzung, und ein Plan, um die neueste Sitzung rückgängig zu machen |  |
| `/mcp-snapshot` | Mappe UEFN's MCP jetzt (das Kit macht es auch von selbst) und zeige, was neu ist |  |
| `/learn-map` | Lerne jetzt aus dem Verse-Code, den Projektdokumenten und den Geräten im Level, ein Slice nach dem anderen mit einem frischen Agent pro Slice; stelle Skill-Vorschläge in die Warteschlange; melde, wo Dokumente dem Code widersprechen |  |
| `/performance [memory | spatial | trace]` | Messe die geöffnete Map mit dem Profiler während einer Spielsitzung und schreibe Claude/docs/PERFORMANCE.md (Metriken gegen Budget, schlechteste Bereiche, Korrekturen); ändert niemals die Map | Die Map verzögert oder ist schwer: Messe sie in einer Spielsitzung (neu, noch nicht auf einer echten Map ausprobiert). |

## Sicherheit und Kontinuität

| Befehl | Was er tut | Wann |
|---|---|---|
| `/restore-point` | Wiederherstellungspunkte für Verse-Code und Dokumente: erstelle einen, sieh nach, was sich seitdem geändert hat, oder mache Änderungen rückgängig |  |
| `/handoff` | Schreibe eine kurze HANDOFF.md, damit eine neue Sitzung (oder ein anderes Modell) fortfahren kann, ohne alles neu zu lesen |  |

## Das Kit selbst

| Befehl | Was er tut | Wann |
|---|---|---|
| `/kit-update` | Aktualisiere dieses Projekt jetzt auf die neueste Kit-Version; mit --fetch lade zuerst das neueste Release von GitHub herunter |  |
| `/kit-doctor` | Überprüfe den Zustand des Kits dieses Projekts und repariere häufige Probleme (Versionen, Hooks, .verse-Backups, Second-Brain-Pfad) |  |
| `/riavvia-server` | Starte den Agent Console-Server dieses Projekts neu (nach einem Kit-Update oder wenn eine Seite meldet, dass der Server noch keine Route hat) |  |

## Sonstiges

| Befehl | Was er tut |
|---|---|
| `/learn-slice` | Ein Slice des Lernprozesses (Genre, ein Batch Code, ein Batch Dokumente, die Geräte oder der Blueprint); wird durch /learn-map ausgeführt, ein frischer Agent pro Slice |
| `/pieces` | Zerschneide eine große Aufgabe in kleine Stücke, die jeweils in einer frischen, kurzen Sitzung ausgeführt werden; Fehler werden erneut geschnitten oder auf anderen Modellen wiederholt, niemals ein Stopp |
| `/relay` | Sei der Arbeiter des Postfachs: frage Claude/relay/inbox ab, führe bis zu 5 Befehle parallel aus (relay_plan.py), antworte im Postausgang (oder zeige den Status mit `status`) |
| `/release-run` | Führe ein Release von Anfang bis Ende basierend auf ROADMAP-Zeilen aus: erstelle Relay-Pakete, pm_routine/integrate/gate/task_status-Schleife, stoppe mit Zusammenfassung |
| `/verse-test` | Verse-In-Game-Test-Workflow — schreibe Tests, führe sie in einer Sitzung aus, lies die Ergebnisse |

## Zwei Wege, um den Ablauf in Aktion zu sehen

- `/demo`: die komplette Runde für ein Pilotspiel (Idee, Spezifikation, Plan, Aufgaben, Umgebung, Build, Audit, Auslieferung), bei der du nach jedem Schritt um Bestätigung gefragt wirst.
- `/demo --auto`: dieselbe Runde, keine Fragen: Die KI bestätigt für dich und schreibt alles mit. Die Dokumentationsseite zeigt die Uhrzeit.
