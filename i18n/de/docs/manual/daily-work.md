<!-- i18n: lang=de source=docs/manual/daily-work.md reviewed=no srcsha=bb9195e5483f -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Maschinell übersetzt, Korrekturen willkommen. Englischer Ausgangstext (Version 1.124.140).</em></p>

# Ein Arbeitstag

Wie du mit dem Team sprichst, wie eine Aufgabe von der Idee zur Erledigung kommt und was nach einem Playtest von selbst läuft.

## Einen Agenten rufen

Innerhalb einer Sitzung, die im `Content/`-Ordner des Projekts geöffnet wurde, kannst du:

- in einfachen Worten fragen: *use the coder agent to implement the respawn checkpoint*;
- den Agenten beim Namen nennen, um sicher zu sein, dass er derjenige ist, der antwortet: `@"coder (agent)" implement the respawn checkpoint`;
- oder einfach die Aufgabe beschreiben und Claude den Agenten aus der jeweiligen Beschreibung auswählen lassen.

## Ein neues Spiel beginnen: von der Idee

Möchtest du zuerst den ganzen Weg sehen? Führe `/demo` (mit dir) oder `/demo --auto` (ohne Fragen) in einem neuen, leeren Testprojekt aus (niemals in deiner echten Map): Es baut ein fertiges Beispiel, Chicken Roundup, und stoppt die Zeit. Die Details stehen unter *From an idea to a playable game*.

Ein neues Spiel beginnt mit einer Idee, deiner oder Claudes. Du brauchst kein Design-Dokument: ein paar Sätze genügen.

1. **Erstelle ein neues, leeres UEFN-Projekt.** Öffne eine Sitzung aus dessen `Content`-Ordner. Das Kit fragt, ob es eine Map oder ein Fab-Produkt ist; antworte mit **map**, gib dein Ja und warte, bis das Setup abgeschlossen ist.
2. **Gib Claude die Idee.** Es gibt zwei Wege, und du kannst sie mischen.
   - *Du hast eine Idee.* Sage sie in einfachen Worten: was der Spieler tut, wo und warum es Spaß macht. Zum Beispiel: "a 4-player race through a collapsing temple, last one standing wins, rounds of three minutes".
   - *Du hast noch keine.* Frage nach welchen: "give me 5 game ideas for UEFN that two people can finish in 4 days", und füge hinzu, was dir wichtig ist (ein Genre, ein Thema, Solo oder Team, mobil oder nicht). Claude verwendet die Genre-Skills und das Wissen des Kits über Retention und darüber, was UEFN wirklich leisten kann. Nimm nicht die erste Antwort: Frage nach Variationen, nach einer kleineren Version oder nach einer Mischung aus zwei.
3. **Führe `/spec` aus.** Es beginnt bei deiner Idee (oder schlägt drei vor), fragt nach dem Minimum (Idee, Spieler, Rundenlänge, Thema, verbleibende Tage) und gibt dir das Genre zur Bestätigung: Das Genre ist deine Entscheidung, und bei einem Jam wird es vom Thema vorgeschlagen. Dann bewertet es drei Varianten auf einer Skala von 100 mit der concept card (sieben Qualitätskriterien sowie die Frage, ob UEFN das umsetzen kann und ob es in deine Zeit passt). Unter 60 sagt es dir, wie du die Punktzahl erhöhen kannst; du kannst trotzdem weitermachen, das ist deine Entscheidung.
4. **Schreibe den Loop und bestätige die Spec.** Mit dem Gewinner schreibt `/spec` den spielbaren Loop in fünf Zeilen (Aktion, Regel, Belohnung, Ende, warum man wieder spielt), dann `Claude/docs/GAME-SPEC.md`: eine erste Geschichte, die der ganze Loop ist, drei bis fünf messbare Erfolgskriterien, jede Entscheidung, die für dich getroffen wurde (Annahmen), was gestrichen wird, und eine Tabelle mit technischen Risiken (was die API nicht kann, Schritte, die du von Hand machen musst, wie `@editable` Referenzen, Assets, Performance). `python Claude/hooks/spec_check.py` ist die Testliste der Spec: Sie muss *Spec is ready* sagen. Du bestätigst einmal, Spec und Score zusammen. Eine neue Mechanik später ist eine neue Geschichte, und eine Änderung an einer bestätigten Spec fragt dich erneut.
5. **Führe `/game-plan` aus.** Nur mit einer bestätigten Spec. Es schreibt `CONSTITUTION.md` (die Regeln, die sich nie ändern: Namen, Budget, was verboten ist, welche kleinen Bugs das Kit selbst beheben kann) und `PLAN.md`: ein Abschnitt pro Geschichte mit den Devices (ein bewährtes Rezept, ein dokumentierter Skill oder etwas, das man zuerst in einem Testprojekt ausprobieren muss), den Assets, die wirklich existieren, den Schritten, die nur du machen kannst, und der Baureihenfolge in zwei Durchgängen. Du bestätigst einmal.
6. **Führe `/task-list` aus.** Es zerlegt den Plan in Aufgaben in `ROADMAP.md`, jede mit einem Test, den du beim Spielen machen kannst, der Geschichte, zu der sie gehört, worauf sie wartet und was parallel laufen kann. Die ersten drei Aufgaben reduzieren die riskantesten Teile. `/consistency` ist der schreibgeschützte Check von Spec, Plan und Aufgaben zu jeder Zeit; eine Aufgabe oder ein Plan, der gegen die Constitution verstößt, ist ein KRITISCHER Befund und wird niemals wegdiskutiert.
7. **Führe `/environment` vor dem Bauen aus.** Es liest den Plan und sagt dir, ohne etwas zu ändern, welche Assets noch importiert oder erstellt werden müssen, welche manuellen Schritte deine sind und was nur du tun kannst (Beta Access, Python Scripting, das MCP Toolset). Sichere Fixes werden sofort erledigt; das Schließen oder erneute Öffnen von UEFN wird zuerst gefragt, und ein Lore-Checkpoint wird vor dem ersten Playtest gespeichert.
8. **Baue die erste spielbare Version, dann mache den Playtest.** Frage den coder nach der ersten Aufgabe des Plans und lass die Checks laufen (`/verse-check`). `/environment --playtest` schreibt `PLAYTEST.md` aus der Spec: pro Geschichte, was du erwartest und was du beobachtest, pro Erfolgskriterium ein Kästchen. Eine fehlgeschlagene Zeile wird zu einer Regression-Aufgabe; kleinere Bugs folgen dem Self-healing-Block der Constitution. Dann übernimmt der normale Ablauf unten.

Wenn du deine Meinung änderst, sag es im Chat und bitte den Planer, `ROADMAP.md` zu aktualisieren: Der Plan folgt dir, nicht umgekehrt.

## Die erste Sitzung in einem Projekt

Frage nach **project-bootstrap**. Wenn schon Code vorhanden ist, schreibt es in wenigen Minuten eine Übersicht des Projekts (`SPEC.md`), eine Liste der Bugs mit einer Reihenfolge für die Behebung (`BUGS.md`) und Retention-Ideen (`RETENTION-NOTES.md`). Bei einem leeren Projekt stellt es dir Fragen und schreibt die Antworten in `ROADMAP.md` und `STATUS.md`. Es erfindet niemals etwas, das du nicht gesagt hast. Benutze es einmal; spätere Sitzungen nutzen den normalen Ablauf unten.

## Der normale Ablauf

1. Öffne das Projekt in UEFN, starte dann `claude` in dessen `Content/`-Ordner.
2. Frage den **coder** nach dem, was du brauchst.
3. Lass **qa-regression** die Logs prüfen oder lass es nach einem Playtest von selbst laufen.
4. Bevor du schließt, bitte **planner-docs**, `STATUS.md` zu aktualisieren.
5. Das nächste Mal sagst du *read the project status* und Claude weiß, wo du aufgehört hast.

## Erst planen: ROADMAP und STATUS

Das gesamte Team folgt einer Reihenfolge: **Anfrage, Aufgabe eröffnet, Code, Überprüfung, Aufgabe geschlossen.** Niemand schreibt Code, bevor es keine Aufgabe gibt.

Die `Tasks`-Tabelle in `ROADMAP.md` ist die einzige Quelle der Wahrheit.

| ID | Feature | Status | Akzeptanzkriterien | Priorität |
|---|---|---|---|---|
| T-014 | Doppelsprung | Erledigt | Spieler kann ein zweites Mal in der Luft springen, einmal pro Fall | MVP |
| T-015 | Sturm-Schrumpfphase 2 | In Arbeit | Sturmdurchmesser beträgt 50 % bei der 3-Minuten-Marke | MVP |
| T-016 | Bestenliste UI | Zu erledigen | Top 5 Spieler werden am Rundenende angezeigt | Später |

Nur **planner-docs** fügt eine Zeile hinzu, bearbeitet sie oder markiert sie als **Erledigt**, und zwar erst, nachdem der Coder zwei PASS-Urteile erhalten hat. Der Coder darf eine Zeile zwischen Zu erledigen, In Arbeit und Blockiert verschieben, mehr nicht.

Eine Feature-Anfrage, Schritt für Schritt:

1. Du sagst *einen Doppelsprung hinzufügen*. Es gibt noch keine passende Aufgabe.
2. Der Coder hält inne und bittet um eine Zeile mit Akzeptanzkriterien, anstatt zu raten.
3. Der Planner eröffnet die Aufgabe T-014.
4. Der Coder markiert sie als In Arbeit und fragt **intent-gate**, ob die Kriterien konkret genug sind. Falls nicht, geht die Frage an dich, nicht an die beste Vermutung des Coders.
5. Der Coder schreibt den Code und kompiliert ihn.
6. **intent-reviewer** prüft, ob das Ergebnis den Kriterien entspricht, dann prüft **compliance-reviewer** die mechanischen Regeln des Kits. Beide können die Arbeit zurücksenden.
7. Der Planner markiert die Aufgabe als Erledigt und aktualisiert `STATUS.md`. Vor einer Veröffentlichung prüft **release-gate**, dass jede MVP-Aufgabe Erledigt ist.

> **Hinweis** `growth-manager`, `second-brain-librarian` und kleine Korrekturen, die in `BUGS.md` stehen, benötigen keine Aufgabe. Regel 13 in `~/.claude/CLAUDE.md` zieht die genaue Grenze.

## Die Basisregeln

Einige Regeln stehen in `~/.claude/CLAUDE.md` und gelten für jedes Projekt, ohne dass sie in jedem wiederholt werden müssen:

- **Benennung:** neuer Inhalt in `custom_*`-Ordnern, Outliner-Ordner benannt nach den Bereichen der Karte, Geräte benannt als `<DeviceType>_<Function>`.
- **Ein Logger:** ein einheitliches `DebugLoggingEnabled`-Muster. Wenn Logs nicht ausreichen, ist der erste Schritt, Logging hinzuzufügen, nicht zu raten.
- **Immer Multiplayer:** der Coder und der QA-Agent denken über Autorität und mehrere Spieler nach, nicht nur über Solo-Vorschau.
- **Performance:** der Bootstrap markiert pro Tick Arbeit, unbeschränkte Schleifen und veraltete API-Aufrufe; QA markiert Frame-Drops beim Playtest.
- **Zustandsmaschinen** für phasenbasierte Logik.
- **Ein Header-Kommentar** in jeder Verse-Datei mit einer aktuellen Beschreibung auf Englisch, dem echten Datum und der Version. Er enthält keine Änderungshistorie: jede Änderung wird als eine Zeile in `Claude/logs/verse-changes.jsonl` geschrieben (was hat sich geändert, warum, das Ergebnis), neben `verse-errors.jsonl`. In der ersten Sitzung nach dem Update verschiebt das Kit alle alten Historienzeilen aus bestehenden Headern nach `Claude/docs/archive/`; der Code wird nie angefasst.
- **Ein DemoDisplay-Stand** für jedes benutzerdefinierte Verse-Gerät, auf dem seine Geräte platziert sind. Geräte, deren Position für das Gameplay wichtig ist, bleiben, wo sie sind.
- **Eine Datei, die nicht gelöscht werden kann, wird geparkt, nicht erzwungen:** wenn eine Datei weg muss (durch ein Update ersetzt, obsolet, ein Test-Überbleibsel) und das Team sie nicht löschen darf, wird sie in einen `_to_delete`-Ordner im Projektstammverzeichnis in einem datierten Unterordner verschoben und dir mitgeteilt. Du leerst diesen Ordner, wenn du sicher bist. Dasselbe gilt für das Kit, wenn es aktualisiert wird.
- **Unterstützungsgeräte außerhalb des Spielbereichs,** gruppiert auf ihrem Stand, damit Spieler sie nie sehen oder erreichen.

## Nach jedem Playtest

Claude Code hat Hooks: Befehle, die ausgeführt werden, wenn ein Ereignis eintritt. Das Kit verwendet einen, der nach Ende eines Playtests ausgelöst wird. Der MCP-Server stellt ein einzelnes generisches Tool bereit, daher kann der Hook einen Stopp nicht von jedem anderen Aufruf durch seinen Namen unterscheiden. Ein kleines Skript liest den Aufruf und handelt nur, wenn es wirklich ein Spielstopp ist. Dann, von selbst:

1. **qa-regression** liest die Logs und fügt jedes Problem zu `BUGS.md` hinzu, unter "Newly reported";
2. **planner-docs** aktualisiert `STATUS.md` und sortiert die neuen Fehler;
3. alles wird auch in `Claude/logs/` geschrieben.

Jeder andere MCP-Aufruf wird sofort beendet und kostet nichts.

> **Tipp** Führe einmal pro Projekt einen Playtest durch und prüfe, dass nur dann ein Log in `Claude/logs/` erscheint, wenn du ihn **stoppst**. Lese in den ersten Wochen hin und wieder `BUGS.md` und die Logs, damit du einen Bericht korrigieren kannst, der falsch war.

## Lange Sitzungen und Übergabe

Eine lange Sitzung wird langsam und teuer, weil sich die Unterhaltung füllt. Drei Gewohnheiten halten sie gesund:

- **`/handoff`** schreibt eine kurze Notiz, `Claude/docs/HANDOFF.md` (Ziel, was erledigt und verifiziert wurde, geänderte Dateien, was fehlgeschlagen ist, nächste Schritte). Führe dann `/clear` aus (oder wechsle das Modell mit `/model`) und starte die neue Sitzung mit "read Claude/docs/HANDOFF.md and continue". Die neue Sitzung liest eine Seite, nicht die ganze alte Unterhaltung.
- **`/compact` mit Anweisungen**, zum Beispiel `/compact keep the plan, the failing builds and the files we changed; drop the exploration`. Ohne Anweisungen behält die Zusammenfassung alles, von dem sie glaubt, dass es wichtig ist.
- **`/rewind`** (oder drücke Esc zweimal) geht zurück zu einem früheren Punkt, im Code, in der Unterhaltung oder beidem. Es macht nur Bearbeitungen rückgängig, die Claude mit seinen eigenen Dateitools vorgenommen hat: Änderungen durch Shell-Befehle, durch Hilfs-Agents oder durch dich außerhalb von Claude Code werden nicht rückgängig gemacht. Die Wiederherstellungspunkte (`/restore-point`) deines Projekts und Git decken diese ab.

Wenn du eine Sitzung über Nacht mit UEFN offen lässt, kann Claude Code "overloaded"-Fehler abwarten, anstatt zu stoppen. Setze `CLAUDE_CODE_RETRY_WATCHDOG=1` (benötigt ein aktuelles Claude Code, 2.1.186 oder neuer) und, um die Wartezeit zu begrenzen, `CLAUDE_CODE_RETRY_WATCHDOG_MAX_WAIT_MS=1800000` (30 Minuten; 2.1.295 oder neuer). Der Computer und UEFN müssen wach und offen bleiben, und ein Fehler bezüglich eines Ausgabenlimits stoppt den Vorgang dennoch.

## Riskante Änderungen: Die Tests für „erledigt“ kommen vor dem Code

Für eine Änderung, die etwas kaputt machen kann, verlange die Tests für „erledigt“ vor dem Code: Sie werden in `tests/acceptance/` geschrieben, einmal ausgeführt und als fehlerhaft angezeigt, und erst dann beginnt die Arbeit. Der Bearbeiter darf sie nachträglich nicht bearbeiten (eine „Deny“-Regel), damit er die Änderung nicht dadurch als bestanden markieren kann, dass er die Bedeutung von „bestanden“ ändert. Ein falscher Test wird vom Planer geändert, nicht von der Person, die die Arbeit ausführt.

Um das Ergebnis durch tatsächliches Ausführen des Kits zu prüfen, verwende den Skill `verify`: ein frischer Klon, eine Installation in einem Wegwerf-Ordner, die Konsole gestartet, jede Seite geladen und zwei Fälle, die fehlschlagen müssen.

## Ein Paket ist erst fertig, wenn seine Datei in `relay/done` liegt

Bearbeiter von freien Modellen können vergessen, was sie getan haben. Das Kit gibt jedem Bearbeiter dieselben vier Zeilen: Schreibe Paket, Ziel und verbleibende Schritte oben in das Nacht-Log; hake Commit ab, Ergebnis in `relay/outbox`, verschiebe nach `relay/done`, Roadmap-Zeile Done, in dieser Reihenfolge; schreibe `STOPPED AT <step>` vor dem Stoppen; lies zu Beginn die letzten 20 Zeilen des Nacht-Logs und zuerst `relay/running`. Der Watchdog sichert dies ab: Ein laufendes Paket, das bereits sein Ergebnis und einen Commit hat, wird geschlossen, nicht neu gestartet; mit Ergebnis, aber ohne Commit wird es angehalten und protokolliert, bis du oder Cod nachsiehst.

## Nachschlagen einer Mechanik, bevor du sie baust

Bevor der Coder eine Mechanik schreibt, geben `/mechanic find WORDS` und `/mechanic show ID` deren Karte aus: was sie benötigt, die üblichen Parameterbereiche, die Grenzfälle, die Bugs, auf die Leute stoßen, Notizen zur Balance und Barrierefreiheit sowie die Zeile darüber, wie UEFN es handhabt (ein Gerät, Verse oder kein direkter Weg; jede Zeile gibt an, ob es im Editor geprüft wurde). `/mechanic check ID ID ...` nimmt die von dir gewählte Menge und listet auf, was du vergessen hast (eine Mechanik, die eine andere benötigt), was sich beißt, die Systeme, die du einmal für mehrere Mechaniken baust, einen groben Aufwand und das erste Stück zum Bauen. Der Katalog enthält 223 Mechaniken aus einem offenen Datensatz (Public Domain) und eine UEFN-Spalte, die wächst, während Geräte geprüft werden.

## Wenn Epic ein neues UEFN ausliefert

Etwa alle 15 Tage. Der Skill `uefn-version-upgrade` ist die Routine: Speichere die Verse Digests vor dem Update, vergleiche sie danach (`digest_diff.py`), lies, was die Tools von selbst gelernt haben (Knowledge, *Editor tools*: neue, umbenannte, neu formulierte und entfernte Tools, auch aus stillen Updates), behalte aus den Release Notes nur das, was das Kit betrifft, und schreibe eine kurze Datei pro Release. Ein Projekt, das auf einer älteren Version erstellt wurde, wird zuerst gebaut, und der erste Fehler wird gelesen, nicht der letzte.

## Befehle, die ohne Nachfragen ausgeführt werden

Neue Projekte kommen mit einer kurzen Liste vorab genehmigter Befehle in `.claude/settings.json`: die schreibgeschützten Prüfungen des Kits (`verse_check`, `verse_map`, `text_scan`, `agent_cost` und `ui_kit_check` mit `--check` oder `--diff`, ausgeführt mit `py -3`, `python` oder `python3`) und die schreibgeschützten Git-Befehle `git status`, `git diff` und `git log`. Alles, was schreibt, löscht oder veröffentlicht, fragt dich weiterhin. Projekte, die vor 1.105.0 erstellt wurden, behalten ihre eigenen Einstellungen unverändert: Um denselben Komfort zu erhalten, kopiere die `allow`-Liste aus `project-template/.claude/settings.json` des Kits in die Datei deines Projekts oder füge die Regeln einzeln mit `/permissions` hinzu.

## Viele Projekte gleichzeitig

Jede `STATUS.md` eines Projekts hat das gleiche Format, sodass ein kurzes Skript all deine Projektordner scannen und eine Tabelle mit dem letzten Update, dem nächsten Schritt und den offenen Problemen erstellen kann. Das Kit liefert es nicht mit, da es davon abhängt, wie du deine Festplatte organisierst.
