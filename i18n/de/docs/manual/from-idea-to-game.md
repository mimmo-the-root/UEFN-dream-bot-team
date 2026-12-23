<!-- i18n: lang=de source=docs/manual/from-idea-to-game.md reviewed=no srcsha=fff83aa9cc5f -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Maschinell übersetzt, Korrekturen willkommen. Englischer Ausgangstext (Version 1.124.140).</em></p>

# Von einer Idee zu einem spielbaren Spiel

Der gesamte Weg eines neuen Spiels im Kit, Schritt für Schritt: was du tippst, was Claude schreibt, was du entscheidest und was du auf der Docs-Seite siehst. Es ist der gleiche Weg in einem normalen Projekt und in einem Game Jam.

## Der Weg auf einen Blick

| Schritt | Du tippst | Claude schreibt | Du entscheidest | Die Docs-Seite zeigt |
|---|---|---|---|---|
| 1. Idee und Genre | `/spec "ein Farm-Spiel: treibe die Hühner zusammen"` | die Ideenkarte, drei Varianten mit einer Punktzahl | das Genre, die Variante | Tab **Idea**, mit der Punktzahl und dem Genre-Badge |
| 2. Spec | (gleicher Befehl) | `GAME-SPEC.md`: Loop in fünf Zeilen, Geschichten, Erfolgskriterien, Risiken | eine Genehmigung für Spec und Punktzahl zusammen | Tab **Spec**, mit den Geschichten und den Risikostufen |
| 3. Prinzipien und Plan | `/game-plan` | `CONSTITUTION.md` und `PLAN.md` | eine Genehmigung des Plans | Tab **Plan**, ein Block pro Geschichte |
| 4. Aufgaben | `/task-list` | die Aufgaben-Tabelle in `ROADMAP.md` | nichts, außer du möchtest neu sortieren | Tab **Roadmap**, die nächste Aufgabe ganz oben |
| 5. Prüfung | `/consistency` | ein schreibgeschützter Bericht, von CRITICAL bis LOW | was zuerst behoben werden muss | das Banner für die nächste Aktion |
| 6. Umgebung | `/environment` | ein schreibgeschützter Bericht, dann die sicheren Korrekturen | Schließen oder erneutes Öffnen von UEFN, die Schritte, die nur du tun kannst | Tab **Status** |
| 7. Build und Playtest | `/environment --playtest`, dann der Coder | `PLAYTEST.md`, Regression-Aufgaben | was ein Bug ist, was in Ordnung ist | Tab **Bugs** und **Roadmap** |
| 8. Audit | `/audit` | `AUDIT.md`: kleinere Bugs alleine behoben, der Rest aufgelistet | jedes schwerwiegende Ergebnis | Tab **Bugs** |
| 9. Bereitstellung | `/delivery` | `DELIVERY-GATE.md` | du hakst jedes Kästchen ab, schreibst die Speicher-% auf, veröffentlichst privat | Tab **Status** |

Du kannst nach jedem Schritt aufhören. Jede Datei ist reiner Text in `Claude/docs/`, du kannst sie also mit jedem Editor lesen oder bearbeiten.

## Schritt 1 und 2: `/spec`

`/spec` startet mit einer Idee: deiner eigenen oder drei, die Claude basierend auf den Genre-Skills und, bei einem Jam, basierend auf dem Thema vorschlägt. **Bevor es irgendetwas vorschlägt, studiert es**: das zweite Gehirn, die Genre-Lektionen, die das Kit gelernt hat, die Retention- und Konkurrenz-Skills, die Machbarkeits-Skills (Device-Fallen, Level-Devices, MCP-Verträge) und die bewährten Rezepte. Was es gefunden hat, steht unter *Sources consulted* in der Spec; "none found" ist eine ehrliche Antwort und die Prüfung warnt, wenn der Abschnitt leer ist.

Dann fragt es das Minimum ab (Idee, **wie viele Spieler**, Rundenlänge, Thema, verbleibende Tage), bittet dich, das Genre zu bestätigen, bewertet drei Varianten (die 70 Bewertungspunkte plus 30 für die Umsetzbarkeit) und schreibt den Loop: **Action, Rule, Reward, End, Replay**. Die Spec sagt was und warum, niemals wie. Die Qualitätsliste, `spec_check.py`, ist der Test dafür: eine erste Geschichte, die der gesamte Loop mit einem Test ist, den du im Spiel machen kannst, messbare Erfolgskriterien, eine Risikotabelle, keine offene Frage. Unter 60 Punkten kannst du trotzdem weitermachen: du erzwingst es, und es wird notiert.

![Idea tab](images/shot-docs-idea.png)

![Spec tab](images/shot-docs-spec.png)

## Schritt 3: `/game-plan`

Nur mit einer genehmigten Spec (`python spec_check.py --gate`). Es schreibt die **Constitution** (Prinzipien mit Grund und Quelle, verbotene Wörter, Namen und Budget sowie den **Self-healing**-Block: welche kleinen Bugs das Kit selbst beheben darf, mit 3 Versuchen pro Bug und 10 Korrekturen pro Sitzung) und den **Plan**: pro Geschichte die Devices (ein bewährtes Rezept, ein dokumentierter Skill oder "explore": probiere es zuerst aus), die Verse-Dateien, die Assets (vorhanden, importieren, erstellen), die manuellen Schritte, die nur du machen kannst, die Build-Reihenfolge in zwei Durchgängen mit einem zuerst alleine ausprobierten Beispiel und die erste Aufgabe, die jedes Risiko reduziert. Das Studium steht auch hier an erster Stelle.

![Plan tab](images/shot-docs-plan.png)

## Schritt 4 und 5: `/task-list` und `/consistency`

`/task-list` verwandelt den Plan in Aufgaben, jede mit einem Test, den du im Spiel machen kannst, der Geschichte, die sie bedient, worauf sie wartet und was parallel laufen kann. Die ersten drei Aufgaben decken die hohen Risiken ab. `/consistency` kann jederzeit ausgeführt werden: es ändert niemals eine Datei, es listet auf, was nicht zusammenpasst (eine Geschichte ohne Aufgabe, eine Aufgabe ohne Test, ein Wort, das die Constitution verbietet). Ein Konflikt mit der Constitution ist immer CRITICAL.

![Roadmap tab](images/shot-docs-road.png)

## Schritt 6 und 7: `/environment` und der Playtest

`/environment` liest den Plan und sagt dir, ohne etwas zu verändern, welche Assets noch importiert oder erstellt werden müssen und was nur du tun kannst (Beta Access, Python-Skripting, das MCP-Toolset). Die Szenerie der Map (die `## Environment`-Tabelle des Plans: Boden, Himmel und Licht, Props, Sound, Begrenzung) ist Teil des Spiels: nach dem Auslesen wird sie in der Map Zeile für Zeile gebaut und jede Zeile wird erst nach dem erneuten Einlesen als `built` markiert. Ein Lore-Checkpoint wird vor dem ersten Playtest gespeichert. `/environment --playtest` schreibt `PLAYTEST.md` aus der Spec: pro Geschichte was du erwartest und was du beobachtest, pro Erfolgskriterium ein Kästchen. Eine fehlgeschlagene Zeile wird zu einer Regression-Aufgabe; ein kleiner Bug folgt dem Self-healing-Block.

## Spieler- und Island-Einstellungen

Die Anzahl der Spieler wird in Schritt 1 abgefragt und in der Spec notiert (`Players:`, `Teams:`): ein Multiplayer-Spiel kann später nicht mehr korrigiert werden. `/game-plan` schreibt dann eine **Island settings**-Tabelle (max. Spieler, min. Spieler zum Starten, Teams, Runde, Respawn, Join in Progress). Die meisten davon werden von Hand in den UEFN Island Settings eingestellt: `/environment` liest sie dir nacheinander vor, und die Playtest-Checkliste enthält die Fälle mit 1 Spieler und mit allen Spielern. Die Prüfung blockiert einen Plan, dessen max. Spieleranzahl niedriger ist als in der Spec.

## Überprüfung nach jedem Schritt

Jeder Schritt wird von seinem Skript überprüft und dann von einem zweiten Agenten (`intent-reviewer`, `qa-regression`) mit frischen Augen gelesen, bevor du entscheidest. Alles, was eine Entscheidung erfordert, kommt als Frage zu dir. Wenn du die Spec änderst, werden der Plan und die Aufgaben als zu wiederholen markiert.

## Schritt 8 und 9: `/audit` und `/delivery`

Wenn der Build fertig ist, sucht `/audit` nach Fehlern. Kleine Fehler auf der Liste der Verfassung werden vom Kit behoben (3 Versuche pro Fehler, 10 pro Audit, mit einem Wiederherstellungspunkt); ein Fehler, der ein Erfolgskriterium verletzt oder die Spezifikation betrifft, wird **niemals** allein behoben: Er kommt mit einer Empfehlung zu dir. `/delivery` schreibt `DELIVERY-GATE.md`: was Claude nicht kann (Beta Access, Python Scripting, Island Einstellungen, die manuellen Schritte), das private Release und den Speicher, den du aus UEFN liest: `Memory used: NNN MB` (UEFN 43.00 prüft dies bei jedem Cook, Limit 300 MB) oder den älteren Prozentsatz. **Nur du hakst die Boxen ab.** Am Limit blockiert es, bei 85 % davon warnt es. Das Gate hat einen sechsten Abschnitt mit zehn einfachen Barrierefreiheitsprüfungen (lesbarer Text, nichts nur durch Farbe, kein schnelles Flackern, keine „Nur-langes-Drücken“-Aktion, genug Zeit, ein nachsichtiger Start und so weiter). `/performance` misst zuerst die offene Map mit dem Profiler und schreibt `PERFORMANCE.md`. Nach einem guten Playtest wird das Spiel ausgeliefert und der Zyklus beginnt von vorn: neue Ideen, `/spec`, `/game-plan`, `/task-list`.

## Die Docs-Seite lesen

Die Seite behält ihren Header und die drei Fortschrittsringe (Roadmap, Bug fixing, Release status). Darunter:

- **Next action**: die eine Sache, die jetzt zu tun ist, in einer festen Reihenfolge (Found, Advice, Then und zuletzt die Frage an dich), mit einem **Copy command**-Button (füge ihn in den Chat ein). Wenn alles, was Claude bauen konnte, gebaut ist und nur auf deinen Playtest wartet, steht dort „Your turn“.
- **Tabs** Idea, Spec, Plan, dann Roadmap, Bugs, Status, Documents. Ein Punkt zeigt, wo sich jeder Schritt befindet: grau = nicht gestartet, bernsteinfarben = jetzt dran, grün = erledigt. Alte Projekte, die bereits Aufgaben und keine Spielspezifikation haben, sehen die ersten drei Tabs nicht.
- **Documents** hat eine Karte pro Datei; die neuen Dateien tragen ein NEW-Abzeichen, und eine Datei, die noch nicht existiert, zeigt „not created yet“.
- Die Seite folgt den Dateien und zeichnet sich innerhalb von etwa fünf Sekunden neu.

![Documents tab with the pilot demo card](images/shot-docs-docs.png)

## Die Pilot-Demo: Chicken Roundup

Die Demo ist das gesamte Kit bei der Arbeit, an einem kleinen Spiel, das auf dem Epic-Farm-Beispiel basiert. Sie führt die **komplette Runde** durch: Idee, Spezifikation (mit der zuerst abgefragten Spieleranzahl), Plan mit den Island Einstellungen, Aufgaben, die Umgebungsprüfung, die Map in UEFN Schritt für Schritt gebaut, das Audit mit dem Fab- und Island-Compliance-Scan, die Lieferliste und die Checkliste für den Playtest. Sie stoppt vor dem privaten Release und dem Veröffentlichen, die bei dir liegen.

Es gibt zwei Möglichkeiten, sie auszuführen, und die Arbeit ist exakt dieselbe: **`/demo`** fragt dich bei jeder Genehmigung, **`/demo --auto`** stoppt niemals zum Fragen (die KI genehmigt jeden Punkt in deinem Namen und schreibt ihn neben die Genehmigung). Eine Stoppuhr läuft vom Start bis zu dem Moment, in dem alles bereit ist; die Docs-Seite zeigt die gesamte Zeit groß und kleiner die Phase, die gerade läuft, mit ihrer eigenen Zeit. Praktisch, um ein Promo-Video zu timen.

**Führe sie nicht in deiner echten Map aus.** Die Demo benötigt ein Testprojekt:

1. Erstelle in UEFN ein **neues leeres Projekt** nur für Tests (Fortnite > Create).
2. Öffne Claude Code in dessen `Content`-Ordner und antworte mit **map**, wenn das Kit die Installation abfragt.
3. Drücke auf der Docs-Seite im Tab **Documents** auf **Copy /demo** oder **Copy /demo --auto** und füge es in den Chat ein. Das ist alles.

Die Demo verweigert den Dienst, wenn das Projekt bereits deine eigene Spezifikation, einen Plan oder Aufgaben hat, und sie überschreibt niemals eine Datei. Um sie erneut im selben Testprojekt auszuführen, führe sie einfach erneut aus: die Dateien der früheren Demo werden nach `_to_delete` verschoben. Sie startet niemals UEFN und löscht niemals etwas.

## Wenn etwas nicht klar ist

- Die Spezifikation sagt „not ready“: führe `python spec_check.py` aus `Claude/hooks` aus und lies die BLOCK-Zeilen.
- `/game-plan` stoppt am Gate: die Spezifikation hat keine Genehmigung oder eine offene Frage. Behebe es mit `/spec`.
- Ein Tab fehlt: das Projekt hat Aufgaben und keine `GAME-SPEC.md`; führe `/spec` oder die Demo in einem Testprojekt aus.
