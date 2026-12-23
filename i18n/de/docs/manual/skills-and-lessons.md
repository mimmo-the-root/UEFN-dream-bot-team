<!-- i18n: lang=de source=docs/manual/skills-and-lessons.md reviewed=no srcsha=ddc6b9267594 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Maschinell übersetzt, Korrekturen willkommen. Englischer Ausgangstext (Version 1.124.140).</em></p>

# Skills und Lektionen

Jede Map, an der du arbeitest, bringt dem Kit etwas bei. Du bestätigst, was es behält.

Ein **Genre-Skill** ist das Gedächtnis des Kits für eine bestimmte Art von Spiel: Survival, Party Games, Roguelike und so weiter, unter Verwendung der offiziellen Discover-Genres von Epic. Er enthält Muster, die funktioniert haben, und der Coder liest sie, bevor er Code schreibt. Früher blieben Skills leer, bis du Lektionen von Hand geschrieben hast. Jetzt füllen sie sich aus deinen echten Maps.

## Was es liest

Bei der ersten Nachricht einer Sitzung, noch vor der Antwort, liest das Kit drei Dinge – und nur das, was sich seit dem letzten Mal geändert hat:

1. Deinen **Verse code**, durch eine Map des Projekts, die von einem Skript ohne KI-Kosten erstellt wurde.
2. Deine **Projekt-Dokumente**, verglichen mit dem Code. Wo sie sich widersprechen, korrigiert das Kit das Dokument, mit einem Backup, niemals stillschweigend.
3. Die **in der Ebene platzierten Geräte**, ihre Verkabelung und Einstellungen sowie die Insel-Konfiguration über die UEFN-Verbindung. Dies erfordert ein geöffnetes UEFN; andernfalls wartet es auf das nächste Mal.

Es befragt dich niemals zu deiner Map. Wenn eine Sitzung mittendrin abbricht, macht die nächste dort weiter, wo sie aufgehört hat. Das Lernen erfolgt in Slices (1.122): `/learn-map` koordiniert nur, und ein frischer `learn-slicer` Agent übernimmt jeden Slice (Genre, eine Charge Code, eine Charge Dokumente, die Geräte, der Blueprint), sodass eine große Map keinem Agenten mehr abverlangt, seine gesamte Historie bei jedem Fortsetzen neu zu lesen; der Fortschritt liegt in den Dateien, nicht im Gedächtnis von jemandem. Du kannst es mit `/learn-map` erzwingen und nur die Verse Map mit `/verse-map` neu erstellen.

## Überprüfung, ob der Code baut

`/verse-check` weist dein offenes UEFN an, das gesamte Verse Projekt zu bauen, der gleiche Build-Vorgang wie bei "Build Verse Code" in Visual Studio Code, und antwortet mit einem von drei Zuständen: **clean** (gebaut, keine Fehler), **errors** (mit dem Build-Log: Datei, Zeile, Nachricht) oder **not analyzed** (UEFN ist nicht erreichbar, daher wurde nichts überprüft). Der Coder führt dies aus, bevor er eine Aufgabe als Done markiert, und das Release-Gate führt es vor einem Urteil aus; "not analyzed" wird niemals als "compiles" gemeldet. Es ändert nichts in deinem Projekt.

Wenn ein Build mit Fehlern endet, notiert das Kit dies in `Claude/logs/verse-errors.jsonl` (Zeit, Fehlercodes, ein kurzer Auszug ohne Dateipfade). Wenn derselbe Fehler in zwei verschiedenen Builds auftaucht, sagt dir der Coder in einer Zeile, was er war und was ihn behoben hat, und fragt, ob er zu den Verse Lektionen hinzugefügt werden soll. Es schreibt die Lektion erst, nachdem du mit Ja geantwortet hast. Änderungen an Verse Dateien werden auf die gleiche Weise in `Claude/logs/verse-changes.jsonl` protokolliert (Datei, Zeit, Zusammenfassung, Grund, Ergebnis), anstatt im Datei-Header; `python Claude/hooks/verse_changes.py list` zeigt die neuesten an.

## Screens bauen mit Epics Verse UI Kit

Epics Verse UI Kit ist ein kostenloser Fab-Download mit vorgefertigten Widgets (Buttons, Switches, Slider, Tabs, Toasts, Dialogs, Menüs) und dem Verse Code, der sie steuert. Es besteht aus zwei Teilen: dem Kit selbst, das in jedes Projekt kommt, das es verwendet, und einem separaten Download auf derselben Fab-Seite, einem `AGENTS.md` Guide für KI-Assistenten. Der Guide wird einmal auf deinem Computer für alle Projekte gespeichert, in `.claude\skills\verse-ui-kit\references\epic\` innerhalb deines Benutzerordners, damit du ihn nicht in jedes Projekt kopieren musst (`py -3 Claude/hooks/ui_kit_check.py --store <the downloaded file>` legt ihn dort ab).

`/ui-kit-check` zeigt dir in einer Zeile, wo du stehst: **ok**, **package missing** (das Kit ist optional; der Coder baut den Screen ohne es und erwähnt, dass das kostenlose Kit Zeit sparen kann), **guide missing** (lade die `AGENTS.md` von der Fab-Seite herunter und speichere sie einmalig) oder **guide changed** (Epic hat es aktualisiert). Der Coder führt es vor jeder UI-Arbeit aus und folgt dem `verse-ui-kit` Skill, der die Regeln für Fokus, Gamepad, Back- und Klick-Verkabelung sowie kurze Code-Snippets enthält.

Das Kit enthält niemals Epics Guide: Die Fab-Lizenz erlaubt keine Weitergabe, daher wird nur ein Fingerabdruck der Version gespeichert, für die er geschrieben wurde. Wenn Epic den Guide ändert, sagt dir das Kit Bescheid und bietet an zu analysieren, was sich geändert hat; nichts am Skill ändert sich, bis du mit Ja bestätigst. Die Snippets sind als "not compiled" markiert, bis `/verse-check` sie in einem Projekt mit dem Kit gebaut hat.

`/mcp-snapshot` bildet jedes Tool ab, das der MCP-Server von UEFN bietet, und zeigt bei späteren Durchläufen an, was neu ist. Es erfordert ein geöffnetes UEFN. Siehe [The MCP engine](ch:mcp-engine).

## Überprüfung von Veröffentlichungstexten

`/text-scan` durchsucht die Texte, die du veröffentlichen willst (Insel-Titel, Beschreibung, Tags, Update-Notizen, Social-Posts), nach Emojis, vorgetäuschten Fettschrift-Buchstaben, Pfeilen und Box-Symbolen sowie unsichtbaren Zeichen wie Zero-Width Spaces. Es liest standardmäßig den Ordner `Claude/docs/publish/` oder die von dir genannten Dateien. Der Titel- und Beschreibungs-Skill sowie der Update-Writer speichern ihre Texte dort und führen es aus. Es arbeitet offline, meldet nur und bearbeitet deinen Text niemals. Normale Akzente, typografische Anführungszeichen und Gedankenstriche sind in Ordnung.

## Du bestätigst das Genre und den Map-Typ

Das Kit **schlägt** das Genre und den Map-Typ nur **vor** (ein freier Name wie pillars, red-vs-blue oder checkpoint-race). Bis du sie auf der Knowledge-Seite bestätigst, wird nichts in deine Skills geschrieben. Die Bestätigung speichert den wartenden Blueprint und die Lektionen von selbst.

> **Note** Eine Map, die das gleiche Basisspiel in einem anderen Franchise-Gewand ist, ist ein Typ desselben Genres. Das Kit liest das Franchise aus deinen Dokumenten; die gemeinsame Basis hat den Typ `base`.

## Der Blueprint

Was gelernt wurde, wird zu einem Blueprint innerhalb des Genre-Skills: das Layout mit Anzahlen, der Spiel-Loop, die Geräte und wie sie verkabelt sind, die Regeln mit den beobachteten Zahlen und die Build-Reihenfolge. Er wird als veraltet markiert, wenn sich Code, Dokumente oder Geräte ändern, und bei nächster Gelegenheit neu geschrieben. Was nicht gelesen werden konnte, bleibt als `unknown` markiert und wird erneut versucht, niemals erfunden.

## Lektionen und wie sehr du ihnen vertrauen kannst

Jede analysierte Map stellt zusätzlich drei bis fünf allgemeine Lektionen in die Warteschlange. Du kannst sie auf der Knowledge-Seite genehmigen, bearbeiten oder ablehnen oder **Approve all** verwenden. Eine Lektion gewinnt an Vertrauen, je mehr deiner Maps sie bestätigen:

| Level | Bedeutung |
|---|---|
| Hypothesis | Eine Map. Nur ein Vorschlag; dem Coder wird mitgeteilt, dass sie unbestätigt ist. |
| Confirmed | Zwei Maps. |
| Proven | Drei oder mehr Maps oder zwei plus eine Bindungsmetrik. Eine Regel, der man folgen sollte. |
| Reference | Schriftliche Anleitung, die mit dem Kit geliefert wird (die Dokumentation von Epic, die eigenen Design-Guides des Kits sowie die Sonderfälle und Bugs des Mechanics-Katalogs, zehn Lektionen für jede von neun Genres). In deinen Maps noch nicht bewiesen: Es ist der Ausgangspunkt, und deine eigenen Lektionen haben Vorrang. |
| Contested | Etwas widerspricht ihr. |

## Design-Guides, die mit dem Kit geliefert werden

Neben dem, was du lernst, enthält das Kit Start-Guides, damit ein neues Genre nicht leer ist. Sie erscheinen auf der Knowledge-Seite als jeweils ein Vorschlag pro Genre, und nichts ändert sich, bis du es genehmigst.

- **Genre-Guides**: Strategy (Tower- und Wave-Defense), Shooter, Deathrun & Platformer, Adventure & RPG (Quests und Escape Rooms), Simulation & Tycoon, plus zusätzliche Elemente für Survival und Roguelike. Jeder Guide nennt den Spielablauf, die Systeme, die das Genre benötigt, die Werte zum Einstellen und die Fehler, die während des Spiels auftreten.
- **Mechanic recipes** im `mechanics`-Skill: Weighted Loot Box, Wave Director, Währung und Shop, persistente Level, Hunger und Bedürfnisse, geordnete Ziele, Kurs-Checkpoints. Jedes enthält die Schritte, die Geräte und den Verse-Code. Ein Rezept, das noch nicht in einem Editor erstellt wurde, weist darauf hin, und `BuildAll` muss sauber sein, bevor du dich darauf verlässt.
- **Design-Regeln** für das Spielgefühl, das Level-Layout, Kamera und Sound sowie Gegner, zu finden über den `uefn-disciplines`-Index.

## Was auf deinem Computer bleibt

Deine Map-Namen, Aufgaben-IDs, Notizen und Nachweise bleiben in einer privaten Ebene namens `local/` und verlassen diese niemals. Nur verallgemeinerte Muster können geteilt werden, nach einer Prüfung des Datenschutzes und nur, wenn du dich dafür entscheidest. Siehe [Community](ch:community).

## Wo du es findest

Auf der **Skills**-Seite der [console](ch:the-console). Der Knowledge-Tab jeder Console-Seite zeigt einen Zähler an, während Lektionen oder Pack-Updates auf dein Ja warten oder eine Genre-Bestätigung auf dich wartet.

![The Knowledge page (demo data)](images/shot-skills.png)

### Wie die Seite organisiert ist

Oben befinden sich vier Karten: was **auf dich wartet** (zwei Zeilen, die du anklicken kannst), die **Lektionen**, die **Rezepte** und die **Projekte**, von denen das Kit lernt, jeweils mit einem Ring, der angibt, wie viel zuverlässig, entschieden oder gelernt ist. Darunter befindet sich der **LEARN**-Block, der für eine Map und ein Fab-Produkt identisch ist: Ein Button fordert den Agenten auf, das Projekt zu lesen und Lektionen vorzuschlagen, und der Balken zeigt an, wie viel des Lernprozesses abgeschlossen ist.

Dann folgen die Tabs in Gruppen. **Queues**: *To approve* (Lektionen aus deiner Arbeit, Lektionspakete und Rezepte, die aus der Community zurückkamen, Fab-Lektionen; eine Liste, fünf pro Seite, mit *Approve all*, was die Lektionspakete ohne Konflikt einbezieht und einmal nachfragt; ein Paket mit einem Konflikt wird manuell überprüft) und *To share* (jede Lektion, jedes Rezept und der UEFN MCP-Nachweis mit ihrem Status). **Knowledge**: *Lessons*, *Recipes* und *Skills*. Jede Liste hat die gleiche *State*-Spalte und die gleichen Buttons: ein Element ist *Collected* (gelernt, wartet auf etwas, der Grund wird angezeigt), *Ready*, *Shared* (an die Community gesendet oder mit dem Kit veröffentlicht) oder *Private*. **Keep private** nimmt ein Element heraus und **Make shareable** bringt es zurück; **Promote all** und **Keep all private** wirken auf die Liste auf dem Bildschirm, und die Filter sind die Zustände. Niemand wählt einen Bereich aus oder entscheidet Rezept für Rezept: Ein Rezept geht raus, es sei denn, du hältst es privat. **Sources**: *Maps & products* (jedes Projekt, von dem das Kit lernt, mit einem Balken) und *This map* oder *This product*. **Engine**: *UEFN MCP*. **Settings**: *Community*. Ein Element, das du genehmigst oder sendest, verlässt seine Warteschlange, und die Zahlen auf den Tabs stimmen immer mit den Listen überein.

Eine **Lektion** ist eine kurze Regel. Ein **Rezept** ist eine Schritt-für-Schritt-Anleitung, wie man etwas mit seinem Verse-Code neu erstellt. Das sind verschiedene Dinge und sie haben verschiedene Tabs.
